#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Pose des droits d'accès simples et vérifiables sur une base Grist, d'après la description de ses tables.

    python3 scripts/poser_droits.py --base assets/bases-types/subventions.json --simulation        les règles, en clair, sans réseau
    python3 scripts/poser_droits.py --base … --serveur https://… --doc IDENTIFIANT --gestionnaire prenom.nom@exemple.fr

Sans clé ni commande : la page « Gérer la base » pose les mêmes règles en un clic. Ce script sert à les relire d'abord (--simulation),
à une base sans cette page, ou au service informatique.

Quatre profils, dans une table « Accès » que le gestionnaire remplit (une ligne par personne) :
- **Gestionnaire** : tient la base ; toutes les données, les listes, et qui a accès. « Propriétaire » dans Grist, il change aussi une colonne ou un écran ;
- **Responsable** : décide dans le métier ; toutes les données et les listes, mais pas les accès ;
- **Contributeur** : lit tout, saisit et corrige dans les tables d'activité, ne supprime que ce qu'il a créé ;
- **Lecteur** : lit ; **toute personne absente de la table** : rien, même si le document lui a été partagé.

Une clé « droits » dans le .json précise un cas particulier :
    "droits": { "lecture": ["Cles"],                                                  tables que seuls gestionnaires et responsables modifient
                "perimetre": { "table": "Directions", "colonnes": { "Propositions": "Direction" } },      un contributeur ne modifie que son périmètre
                                                                       (« aussi » : une seconde colonne qui le désigne)
                "fige": { "Propositions": { "colonne": "Etat", "valeurs": ["Arbitrée"] } },               ensuite, seuls les responsables modifient
                "reserve": { "Propositions": ["Ajustement_retenu"] },                                     colonnes que seuls les responsables modifient
                "cache": [ { "table": "Contacts", "a": ["Lecteur"] },                                     ce que certains ne lisent pas : une table entière
                           { "table": "Personnes", "colonnes": ["Telephone"] },                           une colonne
                           { "table": "Contacts", "quand": { "colonne": "Confidentiel", "valeurs": [true] } },              des lignes
                           { "table": "Aides", "colonnes": ["Suite"], "quand": { "colonne": "Statut", "valeurs": ["Refusée"] } } ] }     des cellules
« a » dit à qui : Contributeur et Lecteur si rien n'est écrit ; gestionnaires et responsables voient toujours. À la place de « quand » :
« hors_perimetre: true » (chacun son site, sa direction) ou « sauf_auteur: true » (chacun ses propres lignes).
Une formule lit toute la base : le script signale les colonnes calculées qui répéteraient ce qu'on cache. On les cache aussi, ou on dit
pourquoi on les laisse : « assume »: { "Aides.Commune": "suivi par commune, sans nom" }, ou « "Aides.*" » pour toute la table.
Le script s'arrête si la base a déjà des règles qu'il n'a pas posées. --retirer enlève les siennes ; la table « Accès » reste.
La clé d'API se lit dans la variable GRIST_API_KEY ; elle doit être celle d'un propriétaire.
"""
import argparse
import json
import os
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from creer_base_grist import Grist, TEINTES  # noqa: E402
from fabriquer_base import etendre  # noqa: E402

MARQUE = '[droits] '
PROFILS = ['Gestionnaire', 'Responsable', 'Contributeur', 'Lecteur']
TEINTE = {'Gestionnaire': 'orange', 'Responsable': 'bleu', 'Contributeur': 'vert', 'Lecteur': 'gris'}
# Le gestionnaire tient la base : accès, listes, entretien, évolutions. Le responsable décide dans le métier. Tous deux modifient toutes les données.
G = 'user.Access == OWNER or user.Agent.Profil == "Gestionnaire"'
R, CO = 'user.Access == OWNER or user.Agent.Profil in ["Gestionnaire", "Responsable"]', 'user.Agent.Profil == "Contributeur"'
TECHNIQUES = ('Imports', 'Modeles_dossier', 'Modeles_import')               # mémoire des imports du guichet, absente de certaines bases
A_PART = ('Acces', 'Entretien')                                             # règles écrites plus bas, pour elles seules


def liste(L):
    return '[' + ', '.join(json.dumps(x, ensure_ascii=False) for x in L) + ']'


def tables_saisies(b):
    """Tables d'activité, où un contributeur saisit : ni listes de réglage, ni suivi calculé, ni textes, ni tables mises en lecture."""
    hors = {*(b.get('droits') or {}).get('lecture', []), *A_PART}
    return [t['id'] for t in b['tables'] if t['role'] in ('objet', 'evenement', 'alerte') and t['id'] not in hors]


def caches(b):
    """Ce que certains profils ne lisent pas. Rend [(table, colonnes ou None, profils, condition, en clair)] ; une règle qui cite la même table se rassemble plus bas."""
    d = b.get('droits') or {}; per = d.get('perimetre') or {}; T = {t['id']: t for t in b['tables']}; L = []
    nom = lambda t, c: next((x.get('libelle') or c for x in T[t]['colonnes'] if x['id'] == c), c)
    for x in d.get('cache', []):
        t, qui, C, S, dit = x['table'], x.get('a') or ['Contributeur', 'Lecteur'], x.get('colonnes'), [], []
        if x.get('quand'):
            q = x['quand']; S.append(f'rec.{q["colonne"]} in {liste(q["valeurs"])}'); dit.append(f'quand « {nom(t, q["colonne"])} » vaut ' + ' ou '.join('oui' if v is True else 'non' if v is False else str(v) for v in q['valeurs']))
        if x.get('hors_perimetre'):
            c = per['colonnes'][t]; S.append(f'user.Agent.Perimetre and rec.{c} != user.Agent.Perimetre'); dit.append('hors de son périmètre')
        if x.get('sauf_auteur'):
            S.append('rec.Cree_par != user.Email'); dit.append('sauf pour les lignes qu\'il a créées lui-même')
        quoi = ('la colonne ' if len(C or []) == 1 else 'les colonnes ') + ', '.join(f'« {nom(t, c)} »' for c in C) + f' de « {T[t].get("libelle") or t} »' if C else ('les lignes de ' if S else 'la table ') + f'« {T[t].get("libelle") or t} »'
        L.append((t, C, qui, S, 'ne voit pas ' + quoi + (', ' + ', '.join(dit) if dit else '') + '.'))
    if L and any(t['id'] == 'Controles_base' for t in b['tables']):                                              # un contrôle cite des lignes : il ne doit pas dire ce qu'on cache
        f = next((c.get('formule', '') for t in b['tables'] if t['id'] == 'Controles_base' for c in t['colonnes'] if c['id'] == 'Constat'), '')
        qui = [p for p in PROFILS[2:] if not any(t == 'Controles_base' and C is None and p in q for t, C, q, *_ in L) and any(p in q and re.search(rf'\b{t}\b', f) for t, _, q, *_ in L)]
        if qui:
            L.append(('Controles_base', ['Constat', 'Detail'], qui, [], 'voit combien de lignes clochent dans « Entretenir la base », mais pas lesquelles.'))
    return L


def fuites(b):
    """Une formule lit toute la base, quels que soient les droits : son résultat peut répéter ce qu'on cache, et une autre formule répéter ce résultat.
    Rend les colonnes à relire : [(table, colonne, ce qu'elle révèle, à qui)]. À cacher aussi, ou à laisser en le sachant (un total, par exemple)."""
    K = [k for k in caches(b) if k[0] != 'Controles_base']; T = {t['id']: t for t in b['tables']}; cle = {t: next((c['id'] for c in x['colonnes'] if c.get('cle')), None) for t, x in T.items()}
    liens = lambda t: {c['id'] for x in b['tables'] for c in x['colonnes'] if re.fullmatch(rf'Ref(?:List)?:{t}', c['type'])}; vue = lambda t, c, p: not any(k == t and p in q and not S and (C is None or c in C) for k, C, q, S, _ in K); L, suite = {}, list(K)
    while suite:
        t, C, qui, *_ = suite.pop(0)
        for x in b['tables']:
            for c in x['colonnes']:
                if x['id'] == 'Controles_base' or (x['id'] == t and (not C or c['id'] in C)):
                    continue
                f, vers = c.get('formule') or '', c['type'].endswith(':' + t); par_lien = re.search(rf'\b{t}\b', f) or any(re.search(rf'[$.]{n}\b', f) for n in liens(t))
                if C:
                    vu = [n for n in C if (re.search(rf'\${n}\b', f) if x['id'] == t else re.search(rf'\.{n}\b', f) and par_lien) or (vers and n == cle[t])]
                else:
                    vu = [''] if vers or par_lien else []
                a = [p for p in qui if vu and vue(x['id'], c['id'], p) and p not in L.get((x['id'], c['id']), ('', []))[1]]
                if a:
                    dit = L.setdefault((x['id'], c['id']), [t + ('.' + ', '.join(vu) if C else ''), []]); dit[1] += a; suite.append((x['id'], [c['id']], a, [], ''))
    su = (b.get('droits') or {}).get('assume') or {}
    return [(t, c, r, a) for (t, c), (r, a) in L.items() if f'{t}.{c}' not in su and f'{t}.*' not in su]


def regles(b, techniques=()):
    """[(table, colonnes, [(condition, permissions, explication)])] : la première condition vraie l'emporte, puis on passe à la règle générale."""
    d, ids = b.get('droits') or {}, {t['id'] for t in b['tables']}; per, fige, reserve = d.get('perimetre') or {}, d.get('fige') or {}, dict(d.get('reserve') or {})
    if 'Evolutions' in ids:
        reserve['Evolutions'] = ['Etat', 'Suite']                              # chacun demande, un responsable ou un gestionnaire décide
    P = [('*', '*', [('user.Access != OWNER and not user.Agent.Profil', 'none', 'Personne absente de la table Accès : rien'),
                     ('user.Access == OWNER', 'all', 'Propriétaire : tout'),
                     (R, '+CRUD-S', 'Gestionnaire et responsable : toutes les données, pas la forme de la base'),
                     ('', '+R-CUDS', 'Les autres : lecture seule, sauf règles par table'), ])]
    # ce qui est caché passe avant tout le reste ; une colonne n'a qu'un seul jeu de règles dans Grist, on les rassemble donc
    tables, colonnes = {}, {}
    for t, C, qui, S, _ in caches(b):
        c = f'user.Access != OWNER and user.Agent.Profil in {liste(qui)}' + ''.join(' and ' + s for s in S)
        for n in C or ['']:
            (colonnes.setdefault((t, n), []) if C else tables.setdefault(t, [])).append((c, '-RU' if C else '-RUD' if S else '-CRUD', 'Caché à certains profils'))
    for t in tables_saisies(b):
        L, col = [*tables.pop(t, []), (R, '+CRUD', 'Gestionnaire et responsable')], (per.get('colonnes') or {}).get(t)
        if t in fige:
            c, v = fige[t]['colonne'], liste(fige[t]['valeurs']); L += [(f'{CO} and newRec.{c} in {v}', '-CU', 'Étape réservée aux responsables'), (f'{CO} and rec.{c} in {v}', '-UD', 'Étape passée : seuls les responsables modifient')]
        if col:
            ou = (per.get('aussi') or {}).get(t); hors = lambda x: f'{CO} and user.Agent.Perimetre and {x}.{col} != user.Agent.Perimetre' + (f' and {x}.{ou} != user.Agent.Perimetre' if ou else '')
            L += [(hors('newRec'), '-CU', 'Contributeur : dans son périmètre seulement'), (hors('rec'), '-UD', 'Contributeur : dans son périmètre seulement')]
        P.append((t, '*', L + [(f'{CO} and rec.Cree_par == user.Email', '+D', 'On ne supprime que ce qu\'on a créé'), (CO, '+CRU-D', 'Contributeur : lit, saisit, corrige')]))
    for t in [t for t in techniques if t not in tables_saisies(b)]:                         # mémoire des imports du guichet ; déjà réglée si la base la décrit comme une table
        P.append((t, '*', [(R + ' or ' + CO, '+CRUD', 'Mémoire des imports')]))
    for t, C in reserve.items():
        for c in C:
            colonnes.setdefault((t, c), []).extend([(R, '+RU', 'Colonnes des responsables'), ('', '-U', 'Colonnes des responsables')])
    if 'Entretien' in ids:
        colonnes.setdefault(('Entretien', 'Fait_le'), []).append((CO, '+RU', 'Chacun note le geste qu\'il a fait'))
        P.append(('Entretien', '*', [*tables.pop('Entretien', []), (R, '+CRUD', 'Gestionnaire et responsable'), (CO, '+R-CUD', 'Les gestes eux-mêmes ne changent pas')]))
    P += [(t, '*', L) for t, L in tables.items()]
    groupes = {}
    for (t, c), L in colonnes.items():
        groupes.setdefault((t, tuple(L)), []).append(c)
    P += [(t, ','.join(C), list(L)) for (t, L), C in groupes.items()]
    P.append(('Acces', '*', [(G, '+CRUD', 'Gestionnaire : qui a accès à quoi'), ('rec.Courriel == user.Email', '+R-CUD', 'Chacun ne voit que sa ligne'), ('', '-CRUD', 'Les autres lignes sont masquées')]))
    return P


def en_clair(b):
    """Les mêmes règles, en phrases : pour la simulation, l'écran « Gérer la base » et la fiche du gestionnaire. [(qui, quoi)]"""
    d = b.get('droits') or {}; T = {t['id']: t.get('libelle') or t['id'] for t in b['tables']}; S = tables_saisies(b); per = d.get('perimetre') or {}
    N = {(t['id'], c['id']): c.get('libelle') or c['id'] for t in b['tables'] for c in t['colonnes']}; citer = lambda t, C: ', '.join(f'« {N.get((t, c), c)} »' for c in C)
    rien = {t for t, C, q, s, _ in caches(b) if 'Contributeur' in q and C is None and not s}; S = [t for t in S if t not in rien]               # une table entière cachée n'est ni lue, ni saisie
    lus = [T[t] for t in T if t not in S and t not in rien and t not in (*A_PART, 'Controles_base')]
    L = [('Gestionnaire', 'modifie toutes les données et les listes, ouvre et ferme les accès. Pour inviter, ou changer une colonne, il est aussi « propriétaire » dans Grist.'),
         ('Responsable', 'modifie toutes les données et les listes. Il ne touche ni aux accès, ni à la forme de la base.'),
         ('Contributeur', 'saisit et corrige : ' + (', '.join(T[t] for t in S) or 'rien') + '. Il supprime ses propres lignes, et note les gestes d\'entretien qu\'il a faits.')]
    if lus:
        L.append(('Contributeur', 'lit sans modifier : ' + ', '.join(lus) + '.'))
    L += [('Contributeur', f'{T[t]} : s\'il a un périmètre ({T[per["table"]]}), il ne modifie que les lignes de ce périmètre.') for t in (per.get('colonnes') or {}) if t in S]
    L += [('Contributeur', f'{T[t]} : il ne modifie plus une ligne quand « {N.get((t, f["colonne"]), f["colonne"])} » vaut {" ou ".join(f["valeurs"])}.') for t, f in (d.get('fige') or {}).items()]
    L += [('Contributeur', f'{T[t]} : il ne change pas {citer(t, c)}.') for t, c in (d.get('reserve') or {}).items()]
    K = caches(b)
    L.append(('Lecteur', 'ne modifie rien. Il lit ' + ('le reste.' if any('Lecteur' in q for _, _, q, *_ in K) else 'tout.')))
    L += [(p, dit) for p in PROFILS[2:] for *_, q, _, dit in K if p in q]
    return L + [ ('Personne absente de la liste', 'ne voit rien, même si le document est partagé avec elle.')]


def matrice(b):
    """Une ligne par table : ce qu'y fait un contributeur, ce qu'y voit un lecteur. Pour relire les droits d'un coup d'œil. [(table, contributeur, lecteur)]"""
    S, K, L = tables_saisies(b), caches(b), []
    def voit(t, p):
        k = [(C, C2) for x, C, q, C2, _ in K if x == t and p in q]
        return 'ne voit pas' if any(C is None and not s for C, s in k) else 'en partie' if k else ''
    for t in b['tables']:
        if t['id'] in ('Acces', 'Controles_base', 'Entretien', 'Evolutions'):
            continue
        c, l = voit(t['id'], 'Contributeur'), voit(t['id'], 'Lecteur'); geste = 'saisit, corrige' if t['id'] in S else 'lit'
        L.append((t.get('libelle') or t['id'], c if c == 'ne voit pas' else geste + (', ' + c if c else ''), l if l == 'ne voit pas' else 'lit' + (', ' + l if l else '')))
    return L


def pour_ecran(b):
    """Tout ce que l'écran « Gérer la base » doit savoir : les règles, les mêmes en phrases, et le périmètre s'il y en a un."""
    propre = lambda s: s.replace("'", '’'); per = (b.get('droits') or {}).get('perimetre') or {}; T = {t['id']: t for t in b['tables']}
    vu = next((c['id'] for c in T[per['table']]['colonnes'] if c.get('cle')), T[per['table']]['colonnes'][0]['id']) if per else ''
    return {'regles': [[t, c, [[f, p, propre(m)] for f, p, m in L]] for t, c, L in regles(b, TECHNIQUES)], 'clair': [[q, propre(d)] for q, d in en_clair(b)], 'saisies': tables_saisies(b),
            'perimetre': {'table': per['table'], 'vu': vu, 'nom': per.get('dit') or 'Son périmètre (' + propre(T[per['table']].get('libelle', per['table'])).lower() + ')'} if per else None}


def verifier(b):
    """Les tables et colonnes citées par « droits » existent."""
    C = {t['id']: {c['id'] for c in t['colonnes']} for t in b['tables']}; d = b.get('droits') or {}; e = [f'table « {t} » inconnue' for t in [*d.get('lecture', []), *(d.get('fige') or {}), *(d.get('reserve') or {}), *((d.get('perimetre') or {}).get('colonnes') or {})] if t not in C]
    per = d.get('perimetre') or {}
    if per and per.get('table') not in C:
        e.append(f'périmètre : table « {per.get("table")} » inconnue')
    for x in d.get('cache', []):
        t, q = x.get('table'), x.get('quand') or {}
        if t not in C or t in A_PART or set(x.get('a') or []) - set(PROFILS[2:]):
            e.append(f'cache : table « {t} » inconnue, réservée, ou profil inconnu (« a » : Contributeur, Lecteur)'); continue
        e += [f'cache : colonne « {t}.{c} » inconnue' for c in [*(x.get('colonnes') or []), *([q['colonne']] if q else [])] if c not in C[t]]
        if x.get('hors_perimetre') and t not in (per.get('colonnes') or {}):
            e.append(f'cache : « {t} » n\'a pas de colonne de périmètre')
        if x.get('sauf_auteur') and t not in tables_saisies(b):
            e.append(f'cache : « {t} » n\'est pas une table de saisie, on ne sait pas qui a créé ses lignes')
    e += [f'colonne « {t}.{c} » inconnue' for t, L in [*((t, [f['colonne']]) for t, f in (d.get('fige') or {}).items()), *(d.get('reserve') or {}).items(), *((t, [c]) for k in ('colonnes', 'aussi') for t, c in (per.get(k) or {}).items())] for c in L if t in C and c not in C[t]]
    return e


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--base', required=True, help='description .json de la base'); ap.add_argument('--serveur'); ap.add_argument('--doc')
    ap.add_argument('--gestionnaire', nargs='*', default=[], help='adresses à inscrire comme gestionnaires (deux au moins)'); ap.add_argument('--responsable', nargs='*', default=[], help='adresses à inscrire comme responsables'); ap.add_argument('--simulation', action='store_true'); ap.add_argument('--retirer', action='store_true'); ap.add_argument('--cafile')
    a = ap.parse_args(); b = etendre(json.loads(pathlib.Path(a.base).read_text(encoding='utf-8')))
    if b.get('taille') == 'seul':
        print('Base pour une personne seule : aucun droit à poser. Avant de la partager, retirer « taille » de la description et ajouter la page « Gérer la base ».'); return 0
    e = verifier(b)
    if e:
        print('Clé « droits » à corriger :\n- ' + '\n- '.join(e)); return 2
    print('Ce que chacun pourra faire :\n- ' + '\n- '.join(f'{q} : {d}' for q, d in en_clair(b)))
    M = matrice(b); g = max(len(m[0]) for m in M) + 2; print('\n' + 'Table'.ljust(g) + 'Contributeur'.ljust(28) + 'Lecteur\n' + '\n'.join(m[0].ljust(g) + m[1].ljust(28) + m[2] for m in M))
    N = {(t['id'], c['id']): (t.get('libelle') or t['id'], c.get('libelle') or c['id']) for t in b['tables'] for c in t['colonnes']}; F = fuites(b)
    if F:
        print('\nÀ relire : ces colonnes répètent, en entier ou en partie, ce qui est caché. Les ajouter à « cache », ou dire dans « assume » pourquoi on les laisse.\n- ' + '\n- '.join(f'« {N[t, c][1]} » de « {N[t, c][0]} » ({t}.{c}), vue par {" et ".join(q)} : se sert de {r}' for t, c, r, q in F))
    if a.simulation and not a.doc:
        return 0
    cle = os.environ.get('GRIST_API_KEY', '')
    if not (cle and a.serveur and a.doc):
        print('\nPour poser ces droits : --serveur, --doc et la variable GRIST_API_KEY (clé d\'un propriétaire).'); return 1
    g = Grist(a.serveur, cle, False, a.cafile); D = f'/docs/{a.doc}'
    lire = lambda t: [dict(x['fields'], id=x['id']) for x in g.appel('GET', f'{D}/tables/{t}/records')['records']]
    faire = lambda A: g.appel('POST', f'{D}/apply', A)
    T = {t['tableId'] for t in lire('_grist_Tables')}; manque = [t['id'] for t in b['tables'] if t['id'] not in {*T, 'Acces', 'Evolutions'}]     # ces deux-là manquent à une base d'avant décembre 2026
    if manque:
        print('\nCette base ne correspond pas à la description : table(s) absente(s) ' + ', '.join(manque) + '. Rien n\'a été écrit.'); return 2
    b['tables'] = [t for t in b['tables'] if t['id'] in T]
    Z, H = lire('_grist_ACLResources'), lire('_grist_ACLRules'); nom = {z['id']: (z['tableId'], z['colIds']) for z in Z}
    autres = [r for r in H if nom.get(r['resource'], ('', ''))[0] and not str(r['memo'] or '').startswith(MARQUE)]; miennes = [r for r in H if str(r['memo'] or '').startswith(MARQUE)]
    if autres:
        print(f'\nCette base a déjà {len(autres)} règle(s) d\'accès posée(s) autrement. Rien n\'a été écrit : les relire dans « Permissions avancées ».'); return 2
    if a.retirer:
        if miennes and not a.simulation:
            faire([['RemoveRecord', '_grist_ACLRules', r['id']] for r in miennes])
        print(f'\n{len(miennes)} règle(s) {"à retirer" if a.simulation else "retirée(s)"} : la base est de nouveau ouverte selon les seuls partages du document.'); return 0
    saisies = tables_saisies(b); per = (b.get('droits') or {}).get('perimetre') or {}; techniques = sorted(T & {*TECHNIQUES})
    if a.simulation:
        print(f'\nEssai : {sum(len(x[2]) for x in regles(b, techniques)) + 1} règles, {len(miennes)} à remplacer ; rien n\'a été écrit.'); return 0
    choix = {'choices': PROFILS, 'choiceOptions': {p: dict(zip(('fillColor', 'textColor'), TEINTES[c])) for p, c in TEINTE.items()}}; regler = lambda k, v: ['UpdateRecord', '_grist_Tables_column', k, v]
    if 'Acces' not in T:
        C = [{'id': 'Courriel', 'type': 'Text', 'label': 'Adresse de connexion', 'isFormula': False}, {'id': 'Profil', 'type': 'Choice', 'label': 'Profil', 'isFormula': False, 'widgetOptions': json.dumps(choix, ensure_ascii=False)}]
        if per:
            C.append({'id': 'Perimetre', 'type': f'Ref:{per["table"]}', 'label': 'Périmètre (vide : tout)', 'isFormula': False})
        faire([['AddTable', 'Acces', C]])
        K = {c['colId']: c['id'] for c in lire('_grist_Tables_column') if c['parentId'] == next(t['id'] for t in lire('_grist_Tables') if t['tableId'] == 'Acces')}; suite = []
        if per:
            cle_ref = next((c['id'] for t in b['tables'] if t['id'] == per['table'] for c in t['colonnes'] if c.get('cle')), None); vue = next((c['id'] for c in lire('_grist_Tables_column') if c['colId'] == cle_ref and c['parentId'] == next(t['id'] for t in lire('_grist_Tables') if t['tableId'] == per['table'])), 0)
            suite += [regler(K['Perimetre'], {'visibleCol': vue}), ['SetDisplayFormula', 'Acces', None, K['Perimetre'], f'$Perimetre.{cle_ref}']] if vue else []
        if suite:
            faire(suite)
    tab = next(t['id'] for t in lire('_grist_Tables') if t['tableId'] == 'Acces'); K = {c['colId']: c for c in lire('_grist_Tables_column') if c['parentId'] == tab}
    faire([regler(K['Courriel']['id'], {'formula': 'value.strip().lower()', 'recalcWhen': 0, 'recalcDeps': ['L', K['Courriel']['id']]})]                             # une majuscule en trop fermerait la porte
          + ([] if 'Gestionnaire' in (K['Profil']['widgetOptions'] or '') else [regler(K['Profil']['id'], {'widgetOptions': json.dumps(choix, ensure_ascii=False)})])
          + [['UpdateRecord', 'Acces', x['id'], {'Courriel': x['Courriel'].strip().lower()}] for x in lire('Acces') if x['Courriel'] and x['Courriel'] != x['Courriel'].strip().lower()])
    deja = {str(x.get('Courriel') or '').lower() for x in lire('Acces')}; nouveaux = {m.strip().lower(): p for p, L in (('Responsable', a.responsable), ('Gestionnaire', a.gestionnaire)) for m in L if m.strip().lower() not in deja}
    if nouveaux:
        faire([['BulkAddRecord', 'Acces', [None] * len(nouveaux), {'Courriel': list(nouveaux), 'Profil': list(nouveaux.values())}]])
    ids = {t['tableId']: t['id'] for t in lire('_grist_Tables')}; cols = {(c['parentId'], c['colId']) for c in lire('_grist_Tables_column')}
    A = [['AddColumn', t, 'Cree_par', {'type': 'Text', 'label': 'Créé par', 'isFormula': False, 'formula': 'user.Email', 'recalcWhen': 0}] for t in [*saisies] if (ids[t], 'Cree_par') not in cols]
    if A:
        faire(A)
    # toutes les règles en une seule fois : la base n'est jamais à moitié protégée
    A, res, n, pos = [['RemoveRecord', '_grist_ACLRules', r['id']] for r in miennes], {v: k for k, v in nom.items()}, -1, max([r['rulePos'] or 0 for r in H if r not in miennes] + [0])

    def ressource(t, c):
        nonlocal n
        if (t, c) not in res:
            A.append(['AddRecord', '_grist_ACLResources', n, {'tableId': t, 'colIds': c}]); res[(t, c)] = n; n -= 1
        return res[(t, c)]
    P = regles(b, techniques); pos += 1
    A.append(['AddRecord', '_grist_ACLRules', None, {'resource': ressource('*', '*'), 'rulePos': pos, 'memo': MARQUE + 'Qui est la personne connectée', 'userAttributes': json.dumps({'name': 'Agent', 'tableId': 'Acces', 'lookupColId': 'Courriel', 'charId': 'Email'})}])
    for t, c, L in P:
        for f, p, m in L:
            pos += 1; A.append(['AddRecord', '_grist_ACLRules', None, {'resource': ressource(t, c), 'rulePos': pos, 'aclFormula': f, 'permissionsText': p, 'memo': MARQUE + m}])
    faire(A)
    posees = [r for r in lire('_grist_ACLRules') if str(r['memo'] or '').startswith(MARQUE)]; attendu = 1 + sum(len(x[2]) for x in P)
    print(f'\n{len(posees)} règle(s) posée(s) sur {attendu} attendues' + (f', {len(miennes)} remplacée(s)' if miennes else '') + f' ; {len(nouveaux)} personne(s) ajoutée(s).')
    if len(posees) != attendu:
        print('Compte différent : relire « Permissions avancées » avant d\'inviter qui que ce soit.'); return 1
    print('À faire maintenant :\n1. Page « Gérer la base » (à défaut, table « Accès ») : une ligne par personne, dont deux gestionnaires.\n2. Partager le document : les gestionnaires comme « propriétaire », les lecteurs comme « lecteur », les autres comme « éditeur ». Sans ligne dans la liste, ils ne verraient rien.\n'
          '3. Vérifier avec « Permissions avancées », bouton « Voir en tant que », un profil après l\'autre : lire, saisir, modifier, supprimer (references/droits.md).')
    return 0


if __name__ == '__main__':
    sys.exit(main())
