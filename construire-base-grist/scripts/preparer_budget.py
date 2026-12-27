# SPDX-License-Identifier: EUPL-1.2
"""De l'extraction d'un logiciel financier à la base « Budget : suivi, DM et BP » remplie, pour n'importe quelle collectivité.

Lit un tableau (CSV ou Excel) où chaque ligne est une ligne de crédits, reconnaît ses colonnes, en tire les listes
(politiques, actions, natures, directions, thématiques), contrôle, puis crée la base ou met ses chiffres à jour.

1. Préparer, sans réseau ni clé (à faire d'abord) :
  python3 preparer_budget.py extraction.csv --annee 2027 --date 2027-04-30 --organisation "Ville de …" --type commune [--sortie mon-budget]
2. Créer la base remplie :        … mêmes options, plus  --serveur https://docs.getgrist.com --espace 12345
3. Mettre à jour les chiffres :   … mêmes options, plus  --serveur https://docs.getgrist.com --doc IDENTIFIANT   (essai à blanc : --simulation)
   Clé d'API dans la variable GRIST_API_KEY (Grist : Profil > Clé d'API), jamais dans la commande.

  --colonne champ="Titre dans le fichier"   si un titre n'est pas reconnu (à répéter). Champs : cle, sens, section, mouvement, chapitre, nature,
                 nature_libelle, action, action_libelle, fonction, politique, politique_libelle, direction, service, commission, descriptif,
                 bp, vote, engage, realise, propose, et bp_2026, vote_2026, realise_2025… pour les autres années
  --repartition repartition.csv   le fichier produit à l'étape 1, complété : commission, direction et thématique de chaque action
  --type         commune, interco, departement : le nom de l'assemblée
  --forcer       passe outre les refus de la mise à jour (moins de lignes que d'habitude, date plus ancienne)

Ce que produit l'étape 1 dans le dossier de sortie :
  budget-AAAA.json   la structure de la base pour cette année, avec les listes de la collectivité, sans aucun montant
  repartition.csv    à compléter dans un tableur : qui porte quoi, quelle commission, quelle thématique ; puis relancer avec --repartition
  import/            un CSV par table, pour importer sans clé d'API (reprise-donnees.md)
  controle.md        les totaux et les écarts : À GARDER SUR LE POSTE (il contient des montants)

Les messages affichés ne contiennent ni montant ni libellé : on peut les montrer à un assistant en ligne.
Règles : seuls les mouvements réels comptent (opérations d'ordre écartées) ; deux lignes de même clé sont additionnées et signalées ;
une ligne illisible n'est jamais perdue en silence. En mise à jour, seuls les montants changent : une commission, une direction ou un intitulé
corrigés dans la base sont gardés, les propositions ne sont jamais touchées, une clé disparue passe à zéro.
Bibliothèque standard Python (3.9+) ; openpyxl seulement pour lire un fichier Excel.
"""
import argparse
import csv
import datetime as dt
import io
import json
import os
import pathlib
import re
import subprocess
import sys
import unicodedata

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from creer_base_grist import Grist  # noqa: E402
from fabriquer_base import SITE  # noqa: E402

ICI = pathlib.Path(__file__).resolve().parent
MODELE = ICI.parent / 'assets' / 'bases-types' / 'budget-collectivite.json'
AN_MODELE = 2027
FONCTIONS = {'0': 'Services généraux', '1': 'Sécurité', '2': 'Enseignement et formation', '3': 'Culture, jeunesse, sports et loisirs', '4': 'Santé et action sociale', '5': 'Aménagement et habitat', '6': 'Action économique', '7': 'Environnement', '8': 'Transports', '9': 'Autres'}
ASSEMBLEES = {'commune': 'Conseil municipal', 'interco': 'Conseil communautaire', 'departement': 'Conseil départemental'}
ORDRE_CHAPITRES = {'040', '041', '042', '043', '021', '023', '40', '41', '42', '43'}                # Excel perd les zéros ; mais « 21 » et « 23 » sont des équipements, jamais des virements
# sans colonne « mouvement » ni « chapitre » : comptes qui ne sont jamais des mouvements réels (amortissements, cessions, virements entre sections)
ORDRE_NATURES = re.compile(r'(28|29|39|49|59|139|192|675|676|6811|7761|7768|7811|777|021|023|04[0-3])')
REFUS_LISTES = 'Aucune ligne de crédits lisible.'


def simple(s):
    s = unicodedata.normalize('NFD', str(s if s is not None else '')).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()


# titres reconnus, du plus précis au plus général (comparés sans accents, ponctuation ni majuscules)
TITRES = {
    'cle': ['cle d imputation', 'cle imputation', 'cle', 'imputation', 'code imputation', 'ligne budgetaire', 'code ligne', 'ligne de credit', 'ligne de credits'],
    'sens': ['sens', 'depense recette', 'd r', 'sens budgetaire'], 'section': ['section', 'section budgetaire', 'f i'],
    'mouvement': ['type de mouvement', 'mouvement', 'reel ordre', 'nature du mouvement', 'type mouvement'], 'chapitre': ['chapitre', 'code chapitre', 'chapitre code'],
    'nature': ['nature', 'code nature', 'nature code', 'compte', 'article', 'code article', 'article nature', 'compte par nature'],
    'nature_libelle': ['nature libelle', 'libelle nature', 'libelle de la nature', 'libelle compte', 'libelle article', 'article libelle'],
    'action': ['action', 'code action', 'action code', 'operation', 'code operation', 'programme', 'code programme'], 'action_libelle': ['action libelle', 'libelle action', 'libelle operation', 'operation libelle', 'libelle programme', 'programme libelle'],
    'fonction': ['fonction', 'code fonction', 'sous fonction', 'fonction code'], 'fonction_libelle': ['fonction libelle', 'libelle fonction'],
    'politique': ['politique', 'code politique', 'politique code', 'politique publique'], 'politique_libelle': ['politique libelle', 'libelle politique'],
    'direction': ['direction', 'direction gestionnaire', 'pole', 'gestionnaire', 'service gestionnaire', 'service destinataire'], 'service': ['service', 'code service', 'antenne'],
    'commission': ['commission'], 'descriptif': ['descriptif', 'ce que finance la ligne', 'libelle de la ligne', 'libelle ligne', 'libelle imputation', 'objet', 'designation', 'intitule', 'libelle'],
    'bp': ['bp', 'bp n', 'budget primitif'], 'vote': ['vote', 'vote n', 'budget total', 'credits ouverts', 'total budget', 'budget vote', 'credits votes', 'total vote', 'prevu', 'budgetise'],
    'engage': ['engage', 'engage n', 'total engage', 'montant engage', 'engagements'], 'realise': ['realise', 'realise n', 'mandate', 'paye', 'total realise', 'montant mandate', 'mandate titre', 'realisations', 'liquide'],
    'propose': ['propose', 'montant propose', 'projet', 'projet de bp', 'demande'],
}
ANNEES = [(r'(?:bp|budget primitif)', 'bp'), (r'(?:vote|budget|budget total|credits ouverts|total vote)', 'vote'), (r'(?:engage|total engage)', 'engage'), (r'(?:realise|mandate|paye|ca|cfu|compte administratif|reel|total realise)?', 'realise'), (r'(?:propose|projet|projet de bp|projet bp)', 'propose')]


def reconnaitre(titres, annee, imposees):
    """Titre du fichier → champ. Renvoie {champ: numéro de colonne} et les titres laissés de côté."""
    propres = [simple(t) for t in titres]; champs = {}
    for champ, titre in imposees.items():
        if simple(titre) not in propres:
            raise ValueError(f'--colonne {champ} : le titre « {titre} » n\'est pas dans le fichier.')
        champs[champ] = propres.index(simple(titre))
    pris = set(champs.values())
    for i, t in enumerate(propres):                                                  # montants avec leur année : « Voté 2027 », « CA 2025 », « 2024 »
        for motif, nom in ANNEES:
            m = re.fullmatch(motif + r' ?(20\d\d)', t)
            if m and i not in pris:
                an = int(m[1]); champ = nom if an == annee and nom != 'propose' else 'propose' if nom == 'propose' and an == annee + 1 else f'{nom}_{an}'
                if champ not in champs and an <= annee + 1:
                    champs[champ] = i; pris.add(i)
                break
    for champ, noms in TITRES.items():
        if champ in champs:
            continue
        i = next((propres.index(n) for n in noms if n in propres and propres.index(n) not in pris), None)
        if i is not None:
            champs[champ] = i; pris.add(i)
    return champs, [titres[i] for i in range(len(titres)) if i not in pris and str(titres[i] or '').strip()]


def lire_tableau(chemin):
    """Lignes d'un CSV (; , ou tabulation ; UTF-8 ou Windows) ou du premier onglet d'un classeur."""
    if chemin.suffix.lower() in ('.xlsx', '.xlsm'):
        try:
            import openpyxl
        except ImportError:
            raise ValueError('Lire un fichier Excel demande openpyxl (pip install openpyxl), ou enregistrer le tableau en CSV.')
        L = [list(r) for r in openpyxl.load_workbook(chemin, read_only=True, data_only=True).worksheets[0].iter_rows(values_only=True)]
    else:
        b = chemin.read_bytes()
        try:
            t = b.decode('utf-8-sig')
        except UnicodeDecodeError:
            t = b.decode('cp1252', 'replace')
        debut = '\n'.join(t.splitlines()[:40]); sep = max(';,\t', key=debut.count)
        L = list(csv.reader(io.StringIO(t), delimiter=sep))
    connus = {n for v in TITRES.values() for n in v}
    note = lambda r: sum(simple(x) in connus or bool(re.fullmatch(r'(?:[a-z ]+ )?20\d\d', simple(x))) for x in r)
    i = max(range(min(40, len(L))), key=lambda k: note(L[k]), default=None)
    if i is None or note(L[i]) < 3:
        raise ValueError('Ligne de titres introuvable : le tableau doit avoir une ligne avec le nom des colonnes (sens, nature, voté…).')
    return [str(x if x is not None else '').strip() for x in L[i]], [r for r in L[i + 1:] if any(str(x if x is not None else '').strip() for x in r)]


def montant(v):
    """Nombre à la française ou à l'anglaise → float ; None si vide ; ValueError si illisible."""
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return round(float(v), 2)
    s = re.sub(r'[\s\u00a0\u202f€]', '', str(v)).replace('−', '-')
    if s in ('', '-'):
        return None
    if re.fullmatch(r'\(.*\)', s):
        s = '-' + s[1:-1]
    if ',' in s and '.' in s:
        s = s.replace('.', '').replace(',', '.') if s.rfind(',') > s.rfind('.') else s.replace(',', '')
    else:
        s = s.replace(',', '.')
    if not re.fullmatch(r'[+-]?\d+(\.\d+)?', s):
        raise ValueError(s)
    return round(float(s), 2)


def code(v):
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return re.split(r'\s+[-–:]\s+|\s{2,}', str(v if v is not None else '').strip())[0].strip()


def libelle(v):
    """« 6156 - Maintenance » → « Maintenance » ; un code seul → ''."""
    p = re.split(r'\s+[-–:]\s+', str(v if v is not None else '').strip(), maxsplit=1)
    return p[1].strip() if len(p) > 1 else ''


def sigles(noms):
    """Un code court et stable par direction, tiré de ses mots ; en entier si deux directions se ressemblent."""
    vides = {'de', 'du', 'des', 'la', 'le', 'les', 'et', 'l', 'd', 'direction', 'service', 'pole', 'aux', 'a'}
    court = lambda n: ''.join(m[:3] for m in simple(n).upper().split() if m.lower() not in vides)[:9] or 'TOUT'
    c = {n: court(n) for n in noms}
    return {n: x if list(c.values()).count(x) == 1 else re.sub(r'[^A-Z0-9]', '', simple(n).upper()) for n, x in c.items()}


def lire_budget(titres, lignes, champs, annee):
    """Lignes de crédits, listes, et compte rendu sans valeur."""
    faits = {'lues': len(lignes), 'ordre': 0, 'vides': 0, 'reunies': 0, 'montants_illisibles': [], 'sans_sens': [], 'sans_nature': 0}
    prend = lambda r, c: r[champs[c]] if c in champs and champs[c] < len(r) else None
    texte = lambda r, c: str(prend(r, c) if prend(r, c) is not None else '').strip()
    col_montants = [c for c in champs if re.fullmatch(r'(bp|vote|engage|realise|propose)(_20\d\d)?', c)]
    K, A, P, N = {}, {}, {}, {}
    qui = lambda r: texte(r, 'direction') or texte(r, 'service') or 'Toute la collectivité'
    sigle = sigles(sorted({qui(r) for r in lignes}))
    for num, r in enumerate(lignes, 1):
        nat, chap = code(prend(r, 'nature')), code(prend(r, 'chapitre'))
        mvt = simple(prend(r, 'mouvement'))
        if (mvt and mvt[0] != 'r') or (not mvt and (chap in ORDRE_CHAPITRES or nat in ('021', '023') if chap else ORDRE_NATURES.match(nat))):
            faits['ordre'] += 1; continue
        m = {}
        for c in col_montants:
            try:
                v = montant(prend(r, c))
            except ValueError:
                faits['montants_illisibles'].append(num); v = None
            if v is not None:
                m[c] = v
        if not any(m.values()):
            faits['vides'] += 1; continue
        s, sec = simple(prend(r, 'sens'))[:1], simple(prend(r, 'section'))[:1]
        sens = 'D' if s == 'd' else 'R' if s == 'r' else 'D' if nat[:1] == '6' else 'R' if nat[:1] == '7' else ''
        if not sens:
            faits['sans_sens'].append(num); continue
        section = 'F' if sec == 'f' else 'I' if sec == 'i' else 'F' if nat[:1] in '67' and nat or nat in ('002', '022') else 'I'
        faits['sans_nature'] += not nat
        # l'action, à défaut la fonction ; la politique, à défaut le premier chiffre de la fonction
        ac, acl = code(prend(r, 'action')), texte(r, 'action_libelle') or libelle(prend(r, 'action'))
        fo, fol = code(prend(r, 'fonction')), texte(r, 'fonction_libelle') or libelle(prend(r, 'fonction'))
        po, pol = code(prend(r, 'politique')), texte(r, 'politique_libelle') or libelle(prend(r, 'politique'))
        if not po and fo and (not ac or 'action' not in champs):
            po, pol = 'F' + fo[0], FONCTIONS.get(fo[0], '')
        elif not po:
            po = (ac[:3] if len(ac) > 3 else ac) or 'F0'; pol = pol or (FONCTIONS['0'] if po == 'F0' else '')
        if not ac:
            ac, acl = ('F' + fo, fol) if fo else (po, pol)
        if not ac.startswith(po):
            ac = po + '-' + ac
        direction = qui(r)
        cle = code(prend(r, 'cle')) or '-'.join(x for x in (sens + section, ac, nat, sigle[direction]) if x)
        natl = texte(r, 'nature_libelle') or libelle(prend(r, 'nature'))
        P[po] = P.get(po) or pol; A.setdefault(ac, {'politique': po, 'libelle': '', 'directions': {}})
        A[ac]['libelle'] = A[ac]['libelle'] or acl or pol; A[ac]['directions'].setdefault(direction, code(prend(r, 'commission')))
        if nat:
            N[nat] = N.get(nat) or natl
        k = K.get(cle)
        if k:
            faits['reunies'] += 1
            if (k['sens'], k['section']) != (sens, section):
                cle += '-' + sens + section; k = K.get(cle)                             # une même clé en dépense et en recette : deux lignes
        if not k:
            k = K[cle] = {'cle': cle, 'sens': sens, 'section': section, 'action': ac, 'nature': nat, 'direction': direction, 'service': texte(r, 'service') if 'direction' in champs else '',
                          'descriptif': texte(r, 'descriptif') or acl or natl or fol or pol, 'm': {}}
        for c, v in m.items():
            k['m'][c] = round(k['m'].get(c, 0) + v, 2)
    for k in K.values():
        if 'vote' not in champs and 'bp' in k['m']:
            k['m']['vote'] = k['m']['bp']
        if 'bp' not in champs and 'vote' in k['m']:
            k['m']['bp'] = k['m']['vote']
    return K, A, P, N, faits


# ---------- qui porte quoi : commission, direction, thématique de chaque action ----------
ENTETE = ['Politique', 'Libellé politique', 'Action', 'Libellé action', 'Direction dans le fichier', 'Commission', 'Direction', 'Thématique']


def repartir(A, P, fichier):
    """Une ligne par action et direction d'origine. Le fichier complété l'emporte ; ce qui n'y est pas garde une valeur simple."""
    dit = {}
    if fichier:
        t = pathlib.Path(fichier).read_bytes()
        try:
            t = t.decode('utf-8-sig')
        except UnicodeDecodeError:
            t = t.decode('cp1252', 'replace')
        L = list(csv.DictReader(io.StringIO(t), delimiter=max(';,\t', key=t.splitlines()[0].count)))
        if not L or set(ENTETE) - set(L[0]):
            raise ValueError('repartition.csv : garder les titres de colonnes tels que produits.')
        dit = {(l['Action'].strip(), l['Direction dans le fichier'].strip()): l for l in L}
    R, neuves = [], 0
    for ac, a in sorted(A.items()):
        for d, com in sorted(a['directions'].items()):
            l = dit.get((ac, d)); neuves += bool(dit) and l is None
            R.append(dict(zip(ENTETE, (a['politique'], P[a['politique']], ac, a['libelle'], d, com or 'A', d, P[a['politique']] or a['politique']))))
            if l:
                R[-1].update({c: l[c].strip() or R[-1][c] for c in ('Libellé politique', 'Libellé action', 'Commission', 'Direction', 'Thématique')})
    return R, neuves


def decaler(o, ecart):
    """Les années écrites dans la structure du modèle (colonnes, titres, formules) suivent l'année demandée."""
    return json.loads(re.sub(r'(?<!\d)20(?:19|2\d)(?!\d)', lambda m: str(int(m[0]) + ecart), json.dumps(o, ensure_ascii=False)))


def composer(K, A, P, N, R, o):
    """La structure de l'année avec les listes de la collectivité (sans montant), et les enregistrements des tables à remplir."""
    an = o.annee; base = json.loads(MODELE.read_text(encoding='utf-8')); F = base['donnees_fictives']
    base = {**decaler({k: v for k, v in base.items() if k not in ('donnees_fictives', 'nouveautes')}, an - AN_MODELE), 'nouveautes': base['nouveautes'],
            'adresse': f'{SITE}{MODELE.stem}/ecrans/' if an == AN_MODELE else ''}                     # une autre année a ses propres colonnes : les écrans publiés, ceux de l'année du modèle, ne lui vont pas
    base['base'] = f'Budget {an} · {o.organisation}'; base['resume'] = 'Chaque direction suit son budget et propose ses ajustements ; les finances arbitrent ; les synthèses et les rapports se mettent à jour seuls.'
    qui = {(l['Action'], l['Direction dans le fichier']): l for l in R}
    lcom = lambda t: re.split(r'\s*[·:–-]\s*', t, maxsplit=1)
    coms, themes, acts, pols = {}, {}, {}, {}
    for l in R:
        c = lcom(l['Commission']); coms[c[0]] = coms.get(c[0]) or (c[1] if len(c) > 1 else ''); acts[l['Action']] = acts.get(l['Action']) or l['Libellé action']; pols[l['Politique']] = pols.get(l['Politique']) or l['Libellé politique']
        themes.setdefault((c[0], l['Thématique']), []).append(l['Action'])
    def debuts(L, autres):
        """Une thématique qui réunit toute une politique se dit d'un mot ; sinon, ses actions une à une."""
        L = sorted(set(L)); p = {A[x]['politique'] for x in L}
        return ','.join(sorted(p)) if all(x in L or not any(x.startswith(q) for q in p) for x in autres) else ','.join(L)
    par_com = {}
    for (c, t), L in themes.items():
        par_com.setdefault(c, set()).update(L)
    listes = {'Organisation': [{'Nom': o.organisation, 'Assemblee': ASSEMBLEES[o.type], 'En_tete': o.organisation.upper(), 'Signataire': 'Prénom NOM'}],
              'Commissions': [{'Code': c, 'Nom': n or ('Toutes les politiques' if len(coms) == 1 else f'Commission {c}')} for c, n in sorted(coms.items())], 'Politiques': [{'Code': c, 'Libelle': n or c} for c, n in sorted(pols.items())],
              'Natures': [{'Code': c, 'Libelle': n or c} for c, n in sorted(N.items())], 'Directions': [{'Nom': d} for d in sorted({l['Direction'] for l in R})], 'Actions': [{'Code': c, 'Libelle': n or c, 'Politique': A[c]['politique']} for c, n in sorted(acts.items())],
              'Thematiques': [{'Code': f'{c}-{i:02}', 'Libelle': t or 'Autres', 'Commission': c, 'Perimetre': debuts(L, par_com[c])} for i, ((c, t), L) in enumerate(sorted(themes.items()), 1)]}
    base['donnees_fictives'] = listes
    cols = {c['id'] for t in base['tables'] if t['id'] == 'Cles' for c in t['colonnes']}; perdues = set(); cles = []
    noms = {'bp': f'BP_{an}', 'vote': f'Vote_{an}', 'engage': f'Engage_{an}', 'realise': f'Realise_{an}', 'propose': f'Propose_{an + 1}'}
    for k in K.values():
        l = qui[(k['action'], k['direction'])]
        x = {'Cle': k['cle'], 'Descriptif': k['descriptif'], 'Sens': k['sens'], 'Section': k['section'], 'Action': k['action'], 'Nature': k['nature'], 'Service': k['service'], 'Commission': lcom(l['Commission'])[0], 'Direction': l['Direction']}
        for c, v in k['m'].items():
            n = noms.get(c) or c[0].upper() + c[1:].replace('bp', 'BP') if '_' in c else noms[c]
            n = re.sub(r'^Bp_', 'BP_', n)
            if n in cols:
                x[n] = v
            else:
                perdues.add(n)
        cles.append({a: b for a, b in x.items() if b not in ('', None)})
    date = o.date
    tot = {}
    for x in cles:
        if x['Sens'] == 'D':
            t = tot.setdefault(x['Direction'], [0, 0, 0])
            for i, c in enumerate((f'Vote_{an}', f'Engage_{an}', f'Realise_{an}')):
                t[i] += x.get(c, 0)
    enreg = {'Cles': cles, 'Budgets': [{'Nom': f'BP {an}', 'Type': 'BP', 'Exercice': an, 'Etat': 'Voté'}, {'Nom': f'DM n° 1 {an}', 'Type': 'DM', 'Exercice': an, 'Etat': 'Ouvert aux propositions'}, {'Nom': f'BP {an + 1}', 'Type': 'BP', 'Exercice': an + 1, 'Etat': 'À venir'}],
             'Chargements': [{'Fichier': pathlib.Path(o.extraction).name, 'Date_arrete': date, 'Exercice': an, 'Etat': 'Réussi', 'Cles_chargees': len(cles), 'Total_vote_depenses': round(sum(x.get(f'Vote_{an}', 0) for x in cles if x['Sens'] == 'D'), 2)}],
             'Historique': [{'Direction': d, 'Date': date, 'Exercice': an, 'Vote': round(t[0], 2), 'Engage': round(t[1], 2), 'Realise': round(t[2], 2)} for d, t in sorted(tot.items())]}
    return base, enreg, sorted(perdues)


def rapport_local(enreg, an):
    """Totaux, à garder sur le poste."""
    K, s = enreg['Cles'], lambda c, **si: sum(k.get(c, 0) for k in enreg['Cles'] if all(k[a] == b for a, b in si.items()))
    e = lambda v: f'{v:,.2f} €'.replace(',', ' ').replace('.', ',')
    L = [f'# Contrôle du budget {an}', '', '**À garder sur le poste** : ce fichier contient des montants. Comparer ces totaux à ceux du logiciel financier (mouvements réels).', '', '| | Dépenses | Recettes | Écart |', '|---|---:|---:|---:|']
    for t, c in ((f'BP {an}', f'BP_{an}'), (f'Voté {an}', f'Vote_{an}'), (f'Engagé {an}', f'Engage_{an}'), (f'Payé, encaissé {an}', f'Realise_{an}'), *((f'Réalisé {y}', f'Realise_{y}') for y in range(an - 1, an - 9, -1))):
        d, r = s(c, Sens='D'), s(c, Sens='R')
        if d or r:
            L.append(f'| {t} | {e(d)} | {e(r)} | {e(r - d)} |')
    L += ['', '| Direction | Dépenses votées | Engagé | Payé |', '|---|---:|---:|---:|'] + [f'| {h["Direction"]} | {e(h["Vote"])} | {e(h["Engage"])} | {e(h["Realise"])} |' for h in enreg['Historique']]
    return '\n'.join(L) + '\n'


# ---------- écriture dans Grist ----------
def secondes(d):
    return int(dt.datetime.fromisoformat(d).replace(tzinfo=dt.timezone.utc).timestamp())


def charger(g, doc, listes, enreg, o, premiere):
    """Montants à jour, listes complétées. Rien n'est écrit si un contrôle refuse."""
    lire = lambda t: g.appel('GET', f'/docs/{doc}/tables/{t}/records')['records']
    ecrire = lambda actions: [g.appel('POST', f'/docs/{doc}/apply', actions[i:i + 100]) for i in range(0, len(actions), 100)] if not o.simulation else None
    colonnes = {c['id'] for c in g.appel('GET', f'/docs/{doc}/tables/Cles/columns')['columns']}
    an = max([int(c[7:]) for c in colonnes if re.fullmatch(r'Engage_20\d\d', c)] or [0])
    if an != o.annee:
        raise ValueError(f'La base suit l\'année {an or "?"}, l\'extraction l\'année {o.annee} : rien n\'est écrit.')
    la = {r['fields']['Cle']: r for r in lire('Cles')}; passes = [r['fields'] for r in lire('Chargements') if r['fields'].get('Etat') != 'Refusé' and r['fields'].get('Date_arrete')]
    if la and not o.forcer:
        if len(enreg['Cles']) < 0.8 * sum(1 for r in la.values() if any(r['fields'].get(c) for c in (f'Vote_{an}', f'Engage_{an}', f'Realise_{an}'))):
            raise ValueError('L\'extraction a beaucoup moins de lignes que la base : fichier incomplet ? Rien n\'est écrit (--forcer pour passer outre).')
        if passes and secondes(o.date) < max(p['Date_arrete'] for p in passes):
            raise ValueError('L\'extraction est plus ancienne que les chiffres de la base : rien n\'est écrit (--forcer pour passer outre).')
    # listes : seulement ce qui manque ; une valeur corrigée dans la base est gardée
    ids, ajouts = {}, 0
    for t, c in (('Commissions', 'Code'), ('Politiques', 'Code'), ('Natures', 'Code'), ('Directions', 'Nom'), ('Actions', 'Code')):
        ids[t] = {r['fields'][c]: r['id'] for r in lire(t)}
        neufs = [x for x in listes[t] if x[c] not in ids[t]]; ajouts += len(neufs)
        if neufs and not o.simulation:
            F = [{**x, **({'Politique': ids['Politiques'].get(x['Politique'], 0)} if t == 'Actions' else {})} for x in neufs]
            r = g.appel('POST', f'/docs/{doc}/tables/{t}/records', {'records': [{'fields': f} for f in F]}); ids[t].update({x[c]: y['id'] for x, y in zip(neufs, r['records'])})
    if not premiere and ajouts and not o.simulation:                                    # une action nouvelle peut appeler une thématique nouvelle
        connus = [p.strip() for r in lire('Thematiques') for p in str(r['fields'].get('Perimetre') or '').split(',') if p.strip()]
        neufs = [{**t, 'Code': t['Code'] + '-' + o.date, 'Commission': ids['Commissions'].get(t['Commission'], 0)} for t in listes['Thematiques'] if not any(p.startswith(c) for p in t['Perimetre'].split(',') for c in connus)]
        if neufs:
            g.appel('POST', f'/docs/{doc}/tables/Thematiques/records', {'records': [{'fields': t} for t in neufs]})
    lien = {'Action': 'Actions', 'Nature': 'Natures', 'Commission': 'Commissions', 'Direction': 'Directions'}
    est_montant = lambda c: bool(re.fullmatch(r'(BP|Vote|Engage|Realise|Propose)_20\d\d', c)); actions, neuves, changees = [], 0, 0
    fournis = {c for x in enreg['Cles'] for c in x if est_montant(c)}
    vus = set()
    for x in enreg['Cles']:
        vus.add(x['Cle']); r = la.get(x['Cle'])
        if r is None:
            neuves += 1; actions.append(['AddRecord', 'Cles', None, {c: ids[lien[c]].get(v, 0) if c in lien else v for c, v in x.items()}])
        else:
            m = {c: x.get(c, 0) for c in fournis if abs((r['fields'].get(c) or 0) - x.get(c, 0)) > 0.004}
            if m:
                changees += 1; actions.append(['UpdateRecord', 'Cles', r['id'], m])
    parties = [r for c, r in la.items() if c not in vus and any(r['fields'].get(c2) for c2 in (f'BP_{an}', f'Vote_{an}', f'Engage_{an}', f'Realise_{an}'))]
    actions += [['UpdateRecord', 'Cles', r['id'], {c: 0 for c in (f'BP_{an}', f'Vote_{an}', f'Engage_{an}', f'Realise_{an}')}] for r in parties]
    ecrire(actions)
    print(f'  lignes de crédits : {neuves} nouvelle(s), {changees} modifiée(s), {len(parties)} disparue(s) mise(s) à zéro, {len(enreg["Cles"]) - neuves - changees} inchangée(s) ; listes : {ajouts} ajout(s)')
    if o.simulation:
        print('  essai à blanc : rien n\'a été écrit'); return
    if premiere:
        ecrire([['AddRecord', 'Budgets', None, b] for b in enreg['Budgets']])
    # contrôle : les totaux relus dans la base sont ceux de l'extraction ; seulement alors, le chargement est noté
    relu = lire('Cles'); S = lambda L, c, s: round(sum(x.get(c) or 0 for x in L if x['Sens'] == s), 2)
    for c in sorted(fournis & {f'BP_{an}', f'Vote_{an}', f'Engage_{an}', f'Realise_{an}'}):
        for s in 'DR':
            if abs(S([r['fields'] for r in relu], c, s) - S(enreg['Cles'], c, s)) > 0.01:
                raise ValueError(f'Contrôle après écriture : le total de {c} ({"dépenses" if s == "D" else "recettes"}) n\'est pas celui de l\'extraction. Revenir à la version précédente de la base (historique de Grist) et signaler le défaut.')
    deja = {(r['fields']['Direction'], r['fields']['Date']) for r in lire('Historique')}
    fil = {}                                                                            # d'après la base : une direction corrigée à la main compte où elle est
    for r in relu:
        if r['fields']['Sens'] == 'D' and r['fields'].get('Direction'):
            t = fil.setdefault(r['fields']['Direction'], [0, 0, 0])
            for i, c in enumerate((f'Vote_{an}', f'Engage_{an}', f'Realise_{an}')):
                t[i] += r['fields'].get(c) or 0
    ecrire([['AddRecord', 'Historique', None, {'Direction': d, 'Date': secondes(o.date), 'Exercice': an, 'Vote': round(t[0], 2), 'Engage': round(t[1], 2), 'Realise': round(t[2], 2)}] for d, t in sorted(fil.items()) if (d, secondes(o.date)) not in deja]
           + [['AddRecord', 'Chargements', None, {**x, 'Date_arrete': secondes(x['Date_arrete'])}] for x in enreg['Chargements']])
    print('  totaux relus dans la base : identiques à l\'extraction')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('extraction'); ap.add_argument('--annee', type=int, required=True); ap.add_argument('--date', help='date des chiffres, AAAA-MM-JJ (défaut : aujourd\'hui)')
    ap.add_argument('--organisation', default='Ma collectivité'); ap.add_argument('--type', choices=sorted(ASSEMBLEES), default='commune'); ap.add_argument('--colonne', action='append', default=[]); ap.add_argument('--repartition')
    ap.add_argument('--sortie', default='mon-budget'); ap.add_argument('--serveur'); ap.add_argument('--espace'); ap.add_argument('--doc'); ap.add_argument('--simulation', action='store_true'); ap.add_argument('--forcer', action='store_true'); ap.add_argument('--cafile')
    o = ap.parse_args(); o.date = o.date or dt.date.today().isoformat(); sortie = pathlib.Path(o.sortie)
    try:
        dt.date.fromisoformat(o.date)
        titres, lignes = lire_tableau(pathlib.Path(o.extraction))
        imposees = dict(c.split('=', 1) for c in o.colonne if '=' in c)
        champs, autres = reconnaitre(titres, o.annee, imposees)
        print('Colonnes reconnues : ' + ', '.join(f'{c} ← « {titres[i]} »' for c, i in champs.items()))
        if autres:
            print('Colonnes laissées de côté : ' + ', '.join(f'« {t} »' for t in autres))
        if not {'bp', 'vote'} & set(champs):
            raise ValueError(f'Aucune colonne de budget {o.annee} reconnue. La désigner : --colonne vote="Titre exact".')
        if not {'nature', 'sens'} & set(champs):
            raise ValueError('Ni nature ni sens : impossible de distinguer dépenses et recettes. --colonne nature="Titre exact".')
        K, A, P, N, faits = lire_budget(titres, lignes, champs, o.annee)
        if not K:
            raise ValueError(REFUS_LISTES)
        R, neuves = repartir(A, P, o.repartition)
        base, enreg, perdues = composer(K, A, P, N, R, o)
    except (ValueError, OSError) as e:
        print('ARRÊT  ' + str(e)); return 2
    an = o.annee
    print(f'{faits["lues"]} lignes lues : {len(K)} lignes de crédits, {faits["ordre"]} opération(s) d\'ordre écartée(s), {faits["vides"]} sans montant, {faits["reunies"]} réunie(s) à une ligne de même clé')
    print(f'{len(P)} politiques, {len(A)} actions, {len(N)} natures, {len({l["Direction"] for l in R})} directions, {len(base["donnees_fictives"]["Commissions"])} commission(s)')
    for quoi, L in (('montant illisible, compté pour zéro', faits['montants_illisibles']), ('ni sens ni nature de classe 6 ou 7 : ligne écartée', faits['sans_sens'])):
        if L:
            print(f'À VOIR  {len(L)} fois « {quoi} » : lignes {", ".join(map(str, L[:12]))}{"…" if len(L) > 12 else ""} du tableau')
    if faits['sans_nature']:
        print(f'À VOIR  {faits["sans_nature"]} ligne(s) sans nature')
    if perdues:
        print(f'À VOIR  colonnes hors de la base, laissées de côté : {", ".join(perdues)}')
    eq = {s: round(sum(k.get(f'BP_{an}', 0) for k in enreg['Cles'] if k['Sens'] == s), 2) for s in 'DR'}
    print('Budget équilibré : ' + ('oui' if eq['D'] == eq['R'] else 'non, voir controle.md (des reports, des opérations d\'ordre ou une section manquent peut-être)'))
    if not o.repartition:
        print('À FAIRE  compléter repartition.csv (commission, direction, thématique), puis relancer avec --repartition : c\'est ce qui rend les écrans parlants')
    elif neuves:
        print(f'À VOIR  {neuves} action(s) absente(s) de {pathlib.Path(o.repartition).name} : valeurs simples, à compléter dans le nouveau fichier')
    (sortie / 'import').mkdir(parents=True, exist_ok=True)
    structure = sortie / f'budget-{an}.json'
    for w in base['widgets']:
        m = w.get('modele') or w['ecran']
        if '/' in m:                                                             # les écrans propres à la base voyagent avec elle
            c = sortie / m; c.parent.mkdir(parents=True, exist_ok=True); c.write_bytes((MODELE.parent / m).read_bytes())
    structure.write_text(json.dumps(base, ensure_ascii=False, indent=1), encoding='utf-8')
    def ecrire_csv(f, titres_, L):
        with open(f, 'w', encoding='utf-8-sig', newline='') as h:
            w = csv.writer(h, delimiter=';'); w.writerow(titres_); w.writerows(L)
    ecrire_csv(sortie / 'repartition.csv', ENTETE, [[l[c] for c in ENTETE] for l in R])
    for t, L in {**base['donnees_fictives'], **enreg}.items():
        cols = [c for x in base['tables'] if x['id'] == t for c in x['colonnes'] if not c.get('formule') and any(c['id'] in l for l in L)]
        ecrire_csv(sortie / 'import' / f'{t}.csv', [c['libelle'] for c in cols], [[l.get(c['id'], '') for c in cols] for l in L])
    (sortie / 'controle.md').write_text(rapport_local(enreg, an), encoding='utf-8')
    r = subprocess.run([sys.executable, str(ICI / 'fabriquer_base.py'), str(structure), '--controle'], capture_output=True, text=True, encoding='utf-8', env=dict(os.environ, PYTHONIOENCODING='utf-8'))
    if r.returncode:
        print(r.stdout + r.stderr); return 2
    print(f'Fichiers prêts dans {sortie}/ (controle.md contient des montants : à garder sur le poste)')
    if not o.serveur:
        return 0
    cle = os.environ.get('GRIST_API_KEY', '')
    if not cle or bool(o.espace) == bool(o.doc):
        print('ARRÊT  il faut la variable GRIST_API_KEY, et soit --espace (créer la base), soit --doc (mettre à jour ses chiffres).'); return 2
    premiere, doc = bool(o.espace), o.doc
    if premiere:
        if o.simulation:
            print('Essai à blanc : la base n\'est pas créée.'); return 0
        r = subprocess.run([sys.executable, str(ICI / 'fabriquer_base.py'), str(structure), '--serveur', o.serveur, '--espace', o.espace, '--sans-donnees'] + (['--cafile', o.cafile] if o.cafile else []), capture_output=True, text=True, encoding='utf-8', env=dict(os.environ, PYTHONIOENCODING='utf-8'))
        m = re.search(r'Terminé : .*/doc/(\w+)', r.stdout)
        if r.returncode or not m:
            print(r.stdout[-1500:] + r.stderr[-1500:]); return 2
        doc = m[1]; print(f'Base créée : {o.serveur.rstrip("/")}/doc/{doc}')
    try:
        charger(Grist(o.serveur, cle, False, o.cafile), doc, base['donnees_fictives'], enreg, o, premiere)
    except ValueError as e:
        print('ARRÊT  ' + str(e)); return 2
    if not o.simulation:
        print('Terminé. Ouvrir la page « Suivre le budget ». Avant d\'inviter les directions : poser les droits (references/base-budget.md).')
    return 0


if __name__ == '__main__':
    sys.exit(main())
