# SPDX-License-Identifier: EUPL-1.2
"""Contrôle et remet en forme, SUR LE POSTE, les fichiers CSV à importer dans une base Grist, avant l'import.

Pour quoi faire : des données existantes ne sont presque jamais propres (dates en tous formats, « Réalisé »,
« realise » et « fait » pour la même chose, noms écrits de trois façons, lignes en double, cellules copiées
avec des espaces invisibles, accents abîmés…). Grist les importe quand même, mais en rouge, ou à côté.
Ce script les repère toutes AVANT l'import, corrige ce qui est sûr, et dit simplement quoi faire du reste.

Usage :
  python3 preparer_import.py modele.grist  Sites.csv  Equipements.csv  [--sortie import_pret]
          [--correspondances correspondances.csv] [--cle Equipements=Site+Repere] [--table fichier.csv=Table]

  modele.grist   le modèle installé, téléchargé (menu de partage > Télécharger) : il donne les colonnes,
                 leurs types, les listes de choix et les références. Il n'est jamais modifié.
  fichiers       un CSV par table, ou un dossier qui les contient (séparateur ; , ou tabulation ; UTF-8 ou
                 Windows). La table se déduit du nom du fichier (« Sites.csv », « modele_Sites.csv », « 2_Sites.csv ») ou de --table.
  --cle          colonnes qui, ensemble, désignent la même chose (à répéter par table) : doublons signalés.
                 Par défaut : la colonne affichée par les références vers cette table.
  --correspondances  le fichier rempli à la main (colonne « valeur retenue ») après un premier passage.

Produit, dans le dossier de sortie (import_pret/ par défaut) :
  - un CSV propre par table, dans l'ordre d'import, prêt pour « Importer depuis un fichier » de Grist
    (dates AAAA-MM-JJ, nombres avec un point, cases à cocher vrai/faux, valeurs des listes et des
    références écrites exactement comme dans la base) ;
  - rapport.md : ce qui a été corrigé seul, ce qui reste à décider, ligne par ligne, et quoi faire.
    Il ne contient AUCUNE valeur des données (seulement des comptes, des colonnes et des numéros de
    ligne) : on peut le montrer à un assistant en ligne ;
  - a_corriger.csv : le détail, AVEC les valeurs (à garder sur le poste, à supprimer après l'import) ;
  - correspondances.csv : chaque valeur inconnue d'une liste ou d'une référence, son nombre, une
    proposition ; remplir « valeur retenue » (ou laisser vide pour garder le problème), puis relancer
    avec --correspondances (les décisions déjà prises y restent : on relance autant de fois qu'il faut).

Rien n'est perdu : une valeur qu'on ne sait pas lire reste dans la ligne (Grist l'affichera en rouge)
et figure dans a_corriger.csv. Les fichiers d'origine ne sont jamais modifiés.
Code de sortie : 0 prêt à importer, 1 des points restent à décider, 2 erreur d'utilisation.
Bibliothèque standard Python uniquement (3.9+).
"""
import argparse
import csv
import datetime as dt
import difflib
import io
import json
import pathlib
import re
import sqlite3
import sys
import unicodedata
from collections import Counter, defaultdict

INVISIBLES = re.compile('[​‌‍⁠﻿­]')
ESPACES = re.compile('[   \t\r\n]+')
MOIS = {'janvier': 1, 'janv': 1, 'jan': 1, 'fevrier': 2, 'fevr': 2, 'fev': 2, 'mars': 3, 'mar': 3, 'avril': 4, 'avr': 4,
        'mai': 5, 'juin': 6, 'juillet': 7, 'juil': 7, 'aout': 8, 'septembre': 9, 'sept': 9, 'sep': 9, 'octobre': 10, 'oct': 10,
        'novembre': 11, 'nov': 11, 'decembre': 12, 'dec': 12}
VRAI = {'vrai', 'true', 'oui', 'o', 'yes', 'y', '1', 'x', 'ok', 'fait'}
FAUX = {'faux', 'false', 'non', 'n', 'no', '0', '-'}
QUOI_FAIRE = {
    'date illisible': 'écrire la date en JJ/MM/AAAA dans le fichier d’origine, ou laisser vide si elle est inconnue',
    'date impossible': 'la date n’existe pas (31/02, 00/05…) : vérifier dans le dossier papier',
    'date improbable': 'date avant 1900 ou très loin dans le futur : souvent une faute de frappe sur l’année',
    'nombre illisible': 'garder seulement le nombre (sans unité ni texte) ; une précision va dans une colonne de commentaire',
    'case à cocher illisible': 'écrire oui ou non',
    'valeur hors liste': 'choisir la valeur retenue dans correspondances.csv, ou ajouter ce choix à la colonne dans Grist si c’est un vrai cas',
    'référence introuvable': 'la ligne visée n’existe pas dans la table de référence : choisir la bonne dans correspondances.csv, ou ajouter cette ligne au fichier de la table de référence',
    'référence ambiguë': 'plusieurs lignes de la table visée s’écrivent pareil : les rendre distinctes dans la table de référence',
    'doublon exact': 'ligne identique à une autre : retirée du fichier prêt à importer (rien à faire)',
    'doublon de clé': 'même chose enregistrée deux fois avec des détails différents : garder la bonne ligne dans le fichier d’origine',
    'libellé en double': 'deux lignes portent le même nom alors que d’autres tables y font référence : les distinguer (ajouter la commune, un numéro…)',
    'texte réparé': 'accents abîmés par un mauvais encodage, réparés automatiquement (vérifier quelques lignes)',
    'colonne inconnue': 'en-tête sans colonne correspondante dans la base : renommer l’en-tête comme dans le modèle, ou la colonne sera ignorée',
    'colonne calculée': 'colonne calculée par une formule dans la base : elle ne s’importe pas, rien à faire',
}
GRAVES = {'date illisible', 'date impossible', 'nombre illisible', 'case à cocher illisible', 'valeur hors liste',
          'référence introuvable', 'référence ambiguë', 'doublon de clé', 'libellé en double'}


def norm(v):
    s = unicodedata.normalize('NFD', str(v or ''))
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn').lower()
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()


def cle(v):
    return norm(v).replace(' ', '')


def nettoyer(v):
    """Espaces invisibles, insécables et en trop ; accents abîmés (UTF-8 lu comme Windows-1252)."""
    s = INVISIBLES.sub('', ESPACES.sub(' ', str(v or ''))).strip()
    s = re.sub(' {2,}', ' ', s)
    repare = False
    if re.search('Ã[\u0080-¿]|Ã[ ©¨ª«´®¯§¢£¤¹»¼]|â€', s):
        try:
            t = s.encode('cp1252').decode('utf-8')
            if t != s:
                s, repare = t, True
        except (UnicodeEncodeError, UnicodeDecodeError):
            pass
    return s, repare


def lire_csv(chemin):
    brut = pathlib.Path(chemin).read_bytes()
    for enc in ('utf-8-sig', 'cp1252', 'latin-1'):
        try:
            texte = brut.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    premiere = texte.splitlines()[0] if texte else ''
    sep = max([';', ',', '\t'], key=premiere.count)
    rows = list(csv.reader(io.StringIO(texte), delimiter=sep))
    return (rows[0] if rows else []), rows[1:]


def lire_date(v):
    """Renvoie (date | None, problème | None)."""
    s = v.strip()
    try:
        if re.fullmatch(r'\d{4,5}(\.0+)?', s) and 20000 <= float(s) <= 80000:          # numéro de série Excel
            return dt.date(1899, 12, 30) + dt.timedelta(days=int(float(s))), None
        m = re.fullmatch(r'(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})(?:[ T].*)?', s)
        if m:
            return dt.date(int(m[1]), int(m[2]), int(m[3])), None
        m = re.fullmatch(r'(\d{1,2})[-/. ](\d{1,2})[-/. ](\d{2}|\d{4})(?: .*)?', s)
        if m:
            a = int(m[3]); a = a + (2000 if a < 50 else 1900) if a < 100 else a
            return dt.date(a, int(m[2]), int(m[1])), None
        m = re.fullmatch(r'(?:(\d{1,2})(?:er)?\s+)?([a-zéûô.]+)\s+(\d{4}|\d{2})', norm(s))
        if m and m[2].rstrip('.') in MOIS:
            a = int(m[3]); a = a + 2000 if a < 100 else a
            return dt.date(a, MOIS[m[2].rstrip('.')], int(m[1] or 1)), None
    except ValueError:
        return None, 'date impossible'
    return None, 'date illisible'


def lire_nombre(v, entier):
    s = v.strip().replace(' ', '').replace(' ', '').replace(' ', '')
    s = re.sub(r'(€|eur|euros?|%|ht|ttc|h|kg|m2|m²|m)$', '', s, flags=re.I)
    if re.fullmatch(r'-?\d{1,3}(\.\d{3})+(,\d+)?', s):                                   # 1.234,50
        s = s.replace('.', '').replace(',', '.')
    elif re.fullmatch(r'-?\d{1,3}(,\d{3})+(\.\d+)?', s):                                 # 1,234.50
        s = s.replace(',', '')
    else:
        s = s.replace(',', '.')
    if not re.fullmatch(r'[-+]?(\d+\.?\d*|\.\d+)', s):                                        # « nan », « inf » et « 1e5 » n'en sont pas
        return None, 'nombre illisible'
    x = float(s)
    if entier:
        if x != int(x):
            return None, 'nombre illisible'
        return str(int(x)), None
    return (str(int(x)) if x == int(x) else repr(x)), None


def proposer(valeur, possibles):
    """Valeur exacte de la base pour une valeur écrite autrement : sûre (casse, accents, espaces) ou proche."""
    k = cle(valeur)
    sures = [p for p in possibles if cle(p) == k]
    if len(sures) == 1:
        return sures[0], True
    if len(sures) > 1:
        return None, False
    proches = difflib.get_close_matches(norm(valeur), [norm(p) for p in possibles], n=1, cutoff=0.8)
    if proches:
        return next(p for p in possibles if norm(p) == proches[0]), False
    return None, False


def lire_modele(chemin):
    if not chemin.exists() or chemin.read_bytes()[:15] != b'SQLite format 3':
        sys.exit("Ce fichier n'est pas un document Grist (.grist). Téléchargez le modèle : menu de partage > Télécharger.")
    c = sqlite3.connect(f'file:{chemin}?mode=ro', uri=True)
    tables = {tid: ref for ref, tid in c.execute("select id, tableId from _grist_Tables where summarySourceTable = 0 and tableId not like 'GristHidden%'")}
    cols = defaultdict(list)
    for ref, parent, cid, label, typ, is_f, formula, wo, vis in c.execute(
            'select id, parentId, colId, label, type, isFormula, formula, widgetOptions, visibleCol from _grist_Tables_column order by parentPos'):
        try:
            wo = json.loads(wo or '{}')
        except ValueError:
            wo = {}
        cols[parent].append(dict(ref=ref, id=cid, label=label or cid, type=typ or 'Any', formule=bool(is_f and formula), choix=wo.get('choices') or [], vis=vis))
    par_ref = {x['ref']: x for lst in cols.values() for x in lst}
    struct = {}
    for t, ref in tables.items():
        cs = [x for x in cols.get(ref, []) if x['id'] != 'manualSort' and not x['id'].startswith('gristHelper') and x['type'] != 'ManualSortPos']
        for x in cs:
            if x['type'].startswith(('Ref:', 'RefList:')):
                x['cible'] = x['type'].split(':', 1)[1]
                x['cible_col'] = par_ref[x['vis']]['id'] if x['vis'] in par_ref else None
        struct[t] = cs
    existants = {}
    for t, cs in struct.items():
        try:
            existants[t] = {x['id']: [r[0] for r in c.execute(f'select "{x["id"]}" from "{t}"')] for x in cs if not x['formule']}
        except sqlite3.OperationalError:
            existants[t] = {}
    return struct, existants


def ordre_import(struct, tables):
    deps = {t: {x['cible'] for x in struct[t] if x.get('cible') and not x['formule']} - {t} for t in tables}
    ordre, fait = [], set()

    def visiter(t, pile=()):
        if t in fait or t in pile:
            return
        for d in sorted(deps.get(t, ())):
            if d in tables:
                visiter(d, pile + (t,))
        fait.add(t); ordre.append(t)
    for t in sorted(tables):
        visiter(t)
    return ordre


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('modele'); ap.add_argument('fichiers', nargs='+')
    ap.add_argument('--sortie', default='import_pret'); ap.add_argument('--correspondances')
    ap.add_argument('--cle', action='append', default=[]); ap.add_argument('--table', action='append', default=[])
    a = ap.parse_args()
    struct, existants = lire_modele(pathlib.Path(a.modele))
    noms = {cle(t): t for t in struct}
    force = dict(x.split('=', 1) for x in a.table)
    fichiers = {}
    liste = []
    for f in a.fichiers:                                   # un dossier : tous ses CSV (sauf ceux que ce script écrit)
        p = pathlib.Path(f)
        if p.is_dir():
            liste += [(x, True) for x in sorted(p.glob('*.csv')) if x.name not in ('correspondances.csv', 'a_corriger.csv')]
        else:
            liste.append((p, False))
    for p, du_dossier in liste:
        f = str(p)
        if not p.exists():
            sys.exit(f'Fichier introuvable : {f}')
        t = force.get(p.name) or force.get(f) or noms.get(cle(re.sub(r'^(modele_|\d+[_ -]*)', '', p.stem, flags=re.I)))
        if not t and du_dossier:
            print(f'Ignoré : « {p.name} » ne porte le nom d’aucune table du modèle ({", ".join(sorted(struct))}).')
            continue
        if not t:
            sys.exit(f'Table inconnue pour « {p.name} » : nommez le fichier comme la table (ex. Sites.csv) ou ajoutez --table {p.name}=Table.\n'
                     f'Tables du modèle : {", ".join(sorted(struct))}')
        fichiers[t] = p
    if not fichiers:
        sys.exit('Aucun fichier à contrôler : nommez chaque CSV comme sa table (ex. Sites.csv).')
    cles = {}
    for x in a.cle:
        t, cs = x.split('=', 1); cles[t] = cs.split('+')
    retenues = {}
    if a.correspondances:
        _, lignes = lire_csv(a.correspondances)
        for r in lignes:
            if len(r) >= 6 and r[5].strip():
                retenues[(r[0], r[1], cle(r[2]))] = r[5].strip()
    out = pathlib.Path(a.sortie); out.mkdir(parents=True, exist_ok=True)

    # libellés visés par des références : une table de référence qui sera importée fournit ses valeurs
    cibles_cols = defaultdict(set)
    for t, cs in struct.items():
        for x in cs:
            if x.get('cible') and x.get('cible_col'):
                cibles_cols[x['cible']].add(x['cible_col'])
    valeurs_ref = {}
    problemes, details, inconnues, appliquees = [], [], Counter(), Counter()
    comptes, auto = {}, Counter()
    ordre = ordre_import(struct, list(fichiers))
    for t in ordre:
        entetes, lignes = lire_csv(fichiers[t])
        cs = struct[t]
        par_entete = {}
        for j, h in enumerate(entetes):
            h2, _ = nettoyer(h)
            x = next((x for x in cs if cle(x['label']) == cle(h2) or cle(x['id']) == cle(h2)), None)
            if x is None:
                problemes.append((t, h2 or f'colonne {j + 1}', 'colonne inconnue', None)); continue
            if x['formule']:
                problemes.append((t, x['label'], 'colonne calculée', None)); continue
            par_entete[j] = x
        sortie, vus, n_vides = [], {}, 0
        cols_out = list(dict.fromkeys(x['id'] for x in par_entete.values()))
        for i, r in enumerate(lignes, start=2):
            if not any((c or '').strip() for c in r):
                n_vides += 1; continue
            rec = {}
            for j, x in par_entete.items():
                brut = r[j] if j < len(r) else ''
                v, repare = nettoyer(brut)
                if repare:
                    auto['texte réparé'] += 1; details.append((t, i, x['label'], brut, 'texte réparé', v))
                base = x['type'].split(':')[0]
                pb = prop = None
                if v == '':
                    rec[x['id']] = ''; continue
                if base in ('Date', 'DateTime'):
                    d, pb = lire_date(v)
                    if d and not (1900 <= d.year <= dt.date.today().year + 30):
                        pb = 'date improbable'
                    if d and pb is None:
                        if d.isoformat() != v:
                            auto['date remise au format'] += 1
                        v = d.isoformat()
                elif base in ('Int', 'Numeric'):
                    n, pb = lire_nombre(v, base == 'Int')
                    if n is not None:
                        if n != v:
                            auto['nombre remis au format'] += 1
                        v = n
                elif base == 'Bool':
                    n = norm(v)
                    if n in VRAI or n in FAUX:
                        v = 'true' if n in VRAI else 'false'
                    else:
                        pb = 'case à cocher illisible'
                elif base in ('Choice', 'ChoiceList') and x['choix']:
                    morceaux = [v] if base == 'Choice' else [m.strip() for m in re.split(r'[;,/|]', v) if m.strip()]
                    res = []
                    for m in morceaux:
                        if m in x['choix']:
                            res.append(m); continue
                        ret = retenues.get((t, x['label'], cle(m)))
                        p, sur = proposer(m, x['choix'])
                        if ret:
                            res.append(ret); auto['valeur choisie dans correspondances.csv'] += 1; appliquees[(t, x['label'], m, p or '', ret)] += 1
                        elif sur:
                            res.append(p); auto['valeur de liste réécrite exactement'] += 1
                        else:
                            res.append(m); pb = 'valeur hors liste'; prop = p
                            inconnues[(t, x['label'], m, p or '')] += 1
                    v = res[0] if base == 'Choice' else ','.join(res)
                elif base in ('Ref', 'RefList') and x.get('cible_col'):
                    possibles = valeurs_ref.get((x['cible'], x['cible_col']))
                    if possibles is None:
                        possibles = [str(p) for p in existants.get(x['cible'], {}).get(x['cible_col'], []) if p not in (None, '')]
                    morceaux = [v] if base == 'Ref' else [m.strip() for m in re.split(r'[;,|]', v) if m.strip()]
                    res = []
                    for m in morceaux:
                        if m in possibles and sum(cle(q) == cle(m) for q in possibles) == 1:
                            res.append(m); continue
                        ret = retenues.get((t, x['label'], cle(m)))
                        p, sur = proposer(m, possibles)
                        if ret:
                            res.append(ret); auto['valeur choisie dans correspondances.csv'] += 1; appliquees[(t, x['label'], m, p or '', ret)] += 1
                        elif sur:
                            res.append(p); auto['référence réécrite exactement'] += 1
                        else:
                            res.append(m)
                            pb = 'référence ambiguë' if [q for q in possibles if cle(q) == cle(m)] else 'référence introuvable'
                            prop = p; inconnues[(t, x['label'], m, p or '')] += 1
                    v = res[0] if base == 'Ref' else ','.join(res)
                if pb:
                    problemes.append((t, x['label'], pb, i)); details.append((t, i, x['label'], brut, pb, prop or ''))
                rec[x['id']] = v
            empreinte = tuple(cle(rec.get(c, '')) for c in cols_out)
            if empreinte in vus:
                problemes.append((t, '(ligne entière)', 'doublon exact', i)); details.append((t, i, '', '', 'doublon exact', f'identique à la ligne {vus[empreinte]}'))
                continue
            vus[empreinte] = i
            rec['_ligne'] = i
            sortie.append(rec)
        # doublons de clé, et libellés visés par des références qui doivent être uniques
        ccle = cles.get(t)
        if ccle:
            groupes = defaultdict(list)
            for rec in sortie:
                k = tuple(cle(rec.get(next((x['id'] for x in cs if cle(x['label']) == cle(c) or cle(x['id']) == cle(c)), c), '')) for c in ccle)
                if any(k):
                    groupes[k].append(rec['_ligne'])
            for k, ls in groupes.items():
                for l in ls[1:]:
                    problemes.append((t, '+'.join(ccle), 'doublon de clé', l)); details.append((t, l, '+'.join(ccle), '', 'doublon de clé', f'même chose qu’à la ligne {ls[0]}'))
        for col in cibles_cols.get(t, ()):
            vals = [rec.get(col, '') for rec in sortie]
            valeurs_ref[(t, col)] = [v for v in vals if v]
            c2 = Counter(cle(v) for v in vals if v)
            lab = next((x['label'] for x in cs if x['id'] == col), col)
            for rec in sortie:
                if rec.get(col) and c2[cle(rec[col])] > 1:
                    problemes.append((t, lab, 'libellé en double', rec['_ligne'])); details.append((t, rec['_ligne'], lab, rec[col], 'libellé en double', ''))
        with open(out / f'{t}.csv', 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.writer(f)
            w.writerow([next(x['label'] for x in cs if x['id'] == c) for c in cols_out])
            for rec in sortie:
                w.writerow([rec.get(c, '') for c in cols_out])
        comptes[t] = (len(lignes) - n_vides, len(sortie), n_vides)

    with open(out / 'a_corriger.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['table', 'ligne du fichier', 'colonne', 'valeur lue', 'problème', 'proposition ou remarque'])
        w.writerows(details)
    with open(out / 'correspondances.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['table', 'colonne', 'valeur trouvée', 'nombre de lignes', 'proposition', 'valeur retenue'])
        for (t, col, v, p), n in sorted(inconnues.items(), key=lambda z: (z[0][0], z[0][1], -z[1])):
            w.writerow([t, col, v, n, p, ''])
        for (t, col, v, p, ret), n in sorted(appliquees.items()):          # les décisions déjà prises restent dans le fichier
            w.writerow([t, col, v, n, p, ret])

    graves = [p for p in problemes if p[2] in GRAVES]
    par_type = defaultdict(lambda: defaultdict(list))
    for t, col, pb, ligne in problemes:
        par_type[(t, pb)][col].append(ligne)
    r = ['# Préparation de l’import', '',
         f'Modèle : `{pathlib.Path(a.modele).name}`. Ordre d’import : ' + ' → '.join(ordre) + '.', '',
         ('**Prêt à importer.** ' if not graves else f'**{len(graves)} point(s) à décider avant l’import.** ') +
         'Ce rapport ne contient aucune valeur des données : il peut être montré à un assistant en ligne. '
         'Le détail avec les valeurs est dans `a_corriger.csv`, à garder sur le poste.', '',
         '## Les fichiers', '', '| Table | Lignes lues | Lignes prêtes | Lignes vides ignorées |', '|---|---|---|---|']
    r += [f'| {t} | {comptes[t][0]} | {comptes[t][1]} | {comptes[t][2]} |' for t in ordre]
    if auto:
        r += ['', '## Corrigé automatiquement (rien à faire)', ''] + [f'- {k} : {n}' for k, n in auto.most_common()]
    if problemes:
        r += ['', '## À regarder', '']
        for t in ordre:
            for pb in QUOI_FAIRE:
                if (t, pb) not in par_type:
                    continue
                r.append(f'**{t} — {pb}**{" (bloquant)" if pb in GRAVES else ""} : {QUOI_FAIRE[pb]}.')
                for col, ls in par_type[(t, pb)].items():
                    nums = [str(x) for x in ls if x]
                    r.append(f'- {col}' + (f' : {len(nums)} ligne(s) — ' + ', '.join(nums[:15]) + (' …' if len(nums) > 15 else '') if nums else ''))
                r.append('')
    if inconnues:
        r += ['## Ensuite', '', f'1. Ouvrez `correspondances.csv` ({len(inconnues)} valeur(s) à décider) et remplissez la colonne « valeur retenue » '
              '(copiez la proposition si elle est juste ; laissez vide pour garder le problème).',
              f'2. Relancez avec `--correspondances {out / "correspondances.csv"}` : seuls les points vraiment nouveaux resteront.', '']
    r += ['## Importer', '', 'Dans Grist, table par table, dans l’ordre ci-dessus : Ajouter nouveau > Importer depuis un fichier > le CSV de ce dossier > '
          'destination : la table existante. Après chaque table : le nombre de lignes doit être celui de la colonne « Lignes prêtes », '
          'et aucune cellule ne doit être rouge dans les colonnes de référence.', '',
          'Après l’import : supprimez ce dossier (il contient vos données).']
    (out / 'rapport.md').write_text('\n'.join(r) + '\n', encoding='utf-8')
    print(f'Ordre d’import : {" → ".join(ordre)}')
    for t in ordre:
        print(f'  {t} : {comptes[t][1]} ligne(s) prête(s) sur {comptes[t][0]}')
    if auto:
        print('Corrigé automatiquement : ' + ', '.join(f'{k} {n}' for k, n in auto.most_common()))
    if graves:
        print(f'{len(graves)} point(s) à décider (aucune valeur affichée ici) : voir {out / "rapport.md"}')
        for (t, pb), d in sorted(par_type.items()):
            if pb in GRAVES:
                print(f'  {t} — {pb} : ' + ', '.join(f'{col} ({len(ls)})' for col, ls in d.items()))
        if inconnues:
            print(f'Puis remplissez {out / "correspondances.csv"} et relancez avec --correspondances.')
        return 1
    print(f'Prêt à importer : fichiers dans {out.resolve()}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
