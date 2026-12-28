#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Pose des droits d'accès simples et vérifiables sur une base Grist, d'après la description de ses tables.

    python3 scripts/poser_droits.py --base assets/bases-types/subventions.json --simulation        les règles, en clair, sans réseau
    python3 scripts/poser_droits.py --base … --serveur https://… --doc IDENTIFIANT --responsable prenom.nom@exemple.fr

Quatre situations, et une table « Accès » que le propriétaire remplit (une ligne par personne) :
- **Propriétaire** : tout, structure et droits compris ;
- **Responsable** : lit, saisit, corrige, supprime ; tient les listes de réglage ;
- **Contributeur** : lit tout, saisit et corrige dans les tables d'activité, ne supprime que ce qu'il a créé ;
- **Lecteur** : lit ; **toute personne absente de la table** : rien, même si le document lui a été partagé.

Une clé « droits » dans le .json précise un cas particulier :
    "droits": { "lecture": ["Cles"],                                                  tables que seuls les responsables modifient
                "perimetre": { "table": "Directions", "colonnes": { "Propositions": "Direction" } },      un contributeur ne modifie que son périmètre
                                                                       (« aussi » : une seconde colonne qui le désigne)
                "fige": { "Propositions": { "colonne": "Etat", "valeurs": ["Arbitrée"] } },               ensuite, seuls les responsables modifient
                "reserve": { "Propositions": ["Ajustement_retenu"] } }                        colonnes réservées aux responsables
Le script s'arrête si la base a déjà des règles qu'il n'a pas posées. --retirer enlève les siennes ; la table « Accès » reste.
La clé d'API se lit dans la variable GRIST_API_KEY ; elle doit être celle d'un propriétaire.
"""
import argparse
import json
import os
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from creer_base_grist import Grist, TEINTES  # noqa: E402
from fabriquer_base import etendre  # noqa: E402

MARQUE = '[droits] '
PROFILS = ['Responsable', 'Contributeur', 'Lecteur']
R, CO = 'user.Access == OWNER or user.Agent.Profil == "Responsable"', 'user.Agent.Profil == "Contributeur"'


def liste(L):
    return '[' + ', '.join(json.dumps(x, ensure_ascii=False) for x in L) + ']'


def tables_saisies(b):
    """Tables d'activité, où un contributeur saisit : ni listes de réglage, ni suivi calculé, ni textes, ni tables mises en lecture."""
    hors = set((b.get('droits') or {}).get('lecture', []))
    return [t['id'] for t in b['tables'] if t['role'] in ('objet', 'evenement', 'alerte') and t['id'] not in hors]


def regles(b, techniques=()):
    """[(table, colonnes, [(condition, permissions, explication)])] : la première condition vraie l'emporte, puis on passe à la règle générale."""
    d = b.get('droits') or {}; per, fige, reserve = d.get('perimetre') or {}, d.get('fige') or {}, d.get('reserve') or {}
    P = [('*', '*', [('user.Access != OWNER and not user.Agent.Profil', 'none', 'Personne absente de la table Accès : rien'),
                     ('user.Access == OWNER', 'all', 'Propriétaire : tout'),
                     (R, '+CRUD-S', 'Responsable : toutes les données, pas la structure'),
                     ('', '+R-CUDS', 'Les autres : lecture seule, sauf règles par table'), ])]
    for t in tables_saisies(b):
        L, col = [(R, '+CRUD', 'Responsable')], (per.get('colonnes') or {}).get(t)
        if t in fige:
            c, v = fige[t]['colonne'], liste(fige[t]['valeurs']); L += [(f'{CO} and newRec.{c} in {v}', '-CU', 'Étape réservée aux responsables'), (f'{CO} and rec.{c} in {v}', '-UD', 'Étape passée : seuls les responsables modifient')]
        if col:
            ou = (per.get('aussi') or {}).get(t); hors = lambda x: f'{CO} and user.Agent.Perimetre and {x}.{col} != user.Agent.Perimetre' + (f' and {x}.{ou} != user.Agent.Perimetre' if ou else '')
            L += [(hors('newRec'), '-CU', 'Contributeur : dans son périmètre seulement'), (hors('rec'), '-UD', 'Contributeur : dans son périmètre seulement')]
        P.append((t, '*', L + [(f'{CO} and rec.Cree_par == user.Email', '+D', 'On ne supprime que ce qu\'on a créé'), (CO, '+CRU-D', 'Contributeur : lit, saisit, corrige')]))
    for t in [t for t in techniques if t not in tables_saisies(b)]:                         # mémoire des imports du guichet ; déjà réglée si la base la décrit comme une table
        P.append((t, '*', [(R + ' or ' + CO, '+CRUD', 'Mémoire des imports')]))
    for t, C in reserve.items():
        P.append((t, ','.join(C), [(R, '+RU', 'Colonnes des responsables'), ('', '-U', 'Colonnes des responsables')]))
    P.append(('Acces', '*', [('user.Access == OWNER', '+CRUD', 'Propriétaire : qui a accès à quoi'), ('rec.Courriel == user.Email', '+R-CUD', 'Chacun ne voit que sa ligne'), ('', '-CRUD', 'Les autres lignes sont masquées')]))
    return P


def en_clair(b):
    d = b.get('droits') or {}; T = {t['id']: t.get('libelle') or t['id'] for t in b['tables']}; S = tables_saisies(b); per = d.get('perimetre') or {}
    L = ['Propriétaire : tout. Responsable : toutes les données, pas la structure. Lecteur : lecture. Absent de la table « Accès » : rien.',
         'Contributeur, saisie et correction : ' + (', '.join(T[t] for t in S) or 'aucune table') + '. Suppression : ses propres lignes.',
         'Contributeur, lecture seule : ' + (', '.join(T[t] for t in T if t not in S) or 'aucune table') + '.']
    L += [f'{T[t]} : un contributeur qui a un périmètre ({T[per["table"]]}) ne modifie que les lignes de ce périmètre.' for t in (per.get('colonnes') or {})]
    L += [f'{T[t]} : dès que « {f["colonne"]} » vaut {" ou ".join(f["valeurs"])}, seuls les responsables modifient.' for t, f in (d.get('fige') or {}).items()]
    L += [f'{T[t]} : colonnes réservées aux responsables : {", ".join(c)}.' for t, c in (d.get('reserve') or {}).items()]
    return L


def verifier(b):
    """Les tables et colonnes citées par « droits » existent."""
    C = {t['id']: {c['id'] for c in t['colonnes']} for t in b['tables']}; d = b.get('droits') or {}; e = [f'table « {t} » inconnue' for t in [*d.get('lecture', []), *(d.get('fige') or {}), *(d.get('reserve') or {}), *((d.get('perimetre') or {}).get('colonnes') or {})] if t not in C]
    per = d.get('perimetre') or {}
    if per and per.get('table') not in C:
        e.append(f'périmètre : table « {per.get("table")} » inconnue')
    e += [f'colonne « {t}.{c} » inconnue' for t, L in [*((t, [f['colonne']]) for t, f in (d.get('fige') or {}).items()), *(d.get('reserve') or {}).items(), *((t, [c]) for k in ('colonnes', 'aussi') for t, c in (per.get(k) or {}).items())] for c in L if t in C and c not in C[t]]
    return e


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--base', required=True, help='description .json de la base'); ap.add_argument('--serveur'); ap.add_argument('--doc')
    ap.add_argument('--responsable', nargs='*', default=[], help='adresses à inscrire comme responsables'); ap.add_argument('--simulation', action='store_true'); ap.add_argument('--retirer', action='store_true'); ap.add_argument('--cafile')
    a = ap.parse_args(); b = etendre(json.loads(pathlib.Path(a.base).read_text(encoding='utf-8'))); e = verifier(b)
    if e:
        print('Clé « droits » à corriger :\n- ' + '\n- '.join(e)); return 2
    print('Ce que chacun pourra faire :\n- ' + '\n- '.join(en_clair(b)))
    if a.simulation and not a.doc:
        return 0
    cle = os.environ.get('GRIST_API_KEY', '')
    if not (cle and a.serveur and a.doc):
        print('\nPour poser ces droits : --serveur, --doc et la variable GRIST_API_KEY (clé d\'un propriétaire).'); return 1
    g = Grist(a.serveur, cle, False, a.cafile); D = f'/docs/{a.doc}'
    lire = lambda t: [dict(x['fields'], id=x['id']) for x in g.appel('GET', f'{D}/tables/{t}/records')['records']]
    faire = lambda A: g.appel('POST', f'{D}/apply', A)
    T = {t['tableId'] for t in lire('_grist_Tables')}; manque = [t['id'] for t in b['tables'] if t['id'] not in T]
    if manque:
        print('\nCette base ne correspond pas à la description : table(s) absente(s) ' + ', '.join(manque) + '. Rien n\'a été écrit.'); return 2
    Z, G = lire('_grist_ACLResources'), lire('_grist_ACLRules'); nom = {z['id']: (z['tableId'], z['colIds']) for z in Z}
    autres = [r for r in G if nom.get(r['resource'], ('', ''))[0] and not str(r['memo'] or '').startswith(MARQUE)]; miennes = [r for r in G if str(r['memo'] or '').startswith(MARQUE)]
    if autres:
        print(f'\nCette base a déjà {len(autres)} règle(s) d\'accès posée(s) autrement. Rien n\'a été écrit : les relire dans « Permissions avancées ».'); return 2
    if a.retirer:
        if miennes and not a.simulation:
            faire([['RemoveRecord', '_grist_ACLRules', r['id']] for r in miennes])
        print(f'\n{len(miennes)} règle(s) {"à retirer" if a.simulation else "retirée(s)"} : la base est de nouveau ouverte selon les seuls partages du document.'); return 0
    saisies = tables_saisies(b); per = (b.get('droits') or {}).get('perimetre') or {}; techniques = sorted(T & {'Imports', 'Modeles_import', 'Modeles_dossier'})
    if a.simulation:
        print(f'\nEssai : {sum(len(x[2]) for x in regles(b, techniques)) + 1} règles, {len(miennes)} à remplacer ; rien n\'a été écrit.'); return 0
    if 'Acces' not in T:
        choix = {'choices': PROFILS, 'choiceOptions': {p: dict(zip(('fillColor', 'textColor'), TEINTES[c])) for p, c in zip(PROFILS, ('bleu', 'vert', 'gris'))}}
        C = [{'id': 'Courriel', 'type': 'Text', 'label': 'Adresse de connexion', 'isFormula': False}, {'id': 'Profil', 'type': 'Choice', 'label': 'Profil', 'isFormula': False, 'widgetOptions': json.dumps(choix, ensure_ascii=False)}]
        if per:
            C.append({'id': 'Perimetre', 'type': f'Ref:{per["table"]}', 'label': 'Périmètre (vide : tout)', 'isFormula': False})
        faire([['AddTable', 'Acces', C]])
        K = {c['colId']: c['id'] for c in lire('_grist_Tables_column') if c['parentId'] == next(t['id'] for t in lire('_grist_Tables') if t['tableId'] == 'Acces')}; suite = [['UpdateRecord', '_grist_Tables_column', K['Courriel'], {'formula': 'value.strip().lower()', 'recalcWhen': 0, 'recalcDeps': ['L', K['Courriel']]}]]
        if per:
            cle_ref = next((c['id'] for t in b['tables'] if t['id'] == per['table'] for c in t['colonnes'] if c.get('cle')), None); vue = next((c['id'] for c in lire('_grist_Tables_column') if c['colId'] == cle_ref and c['parentId'] == next(t['id'] for t in lire('_grist_Tables') if t['tableId'] == per['table'])), 0)
            suite += [['UpdateRecord', '_grist_Tables_column', K['Perimetre'], {'visibleCol': vue}], ['SetDisplayFormula', 'Acces', None, K['Perimetre'], f'$Perimetre.{cle_ref}']] if vue else []
        faire(suite)
    deja = {str(x.get('Courriel') or '').lower() for x in lire('Acces')}; nouveaux = [m.strip().lower() for m in a.responsable if m.strip().lower() not in deja]
    if nouveaux:
        faire([['BulkAddRecord', 'Acces', [None] * len(nouveaux), {'Courriel': nouveaux, 'Profil': ['Responsable'] * len(nouveaux)}]])
    ids = {t['tableId']: t['id'] for t in lire('_grist_Tables')}; cols = {(c['parentId'], c['colId']) for c in lire('_grist_Tables_column')}
    A = [['AddColumn', t, 'Cree_par', {'type': 'Text', 'label': 'Créé par', 'isFormula': False, 'formula': 'user.Email', 'recalcWhen': 0}] for t in [*saisies] if (ids[t], 'Cree_par') not in cols]
    if A:
        faire(A)
    # toutes les règles en une seule fois : la base n'est jamais à moitié protégée
    A, res, n, pos = [['RemoveRecord', '_grist_ACLRules', r['id']] for r in miennes], {v: k for k, v in nom.items()}, -1, max([r['rulePos'] or 0 for r in G if r not in miennes] + [0])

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
    print(f'\n{len(posees)} règle(s) posée(s) sur {attendu} attendues' + (f', {len(miennes)} remplacée(s)' if miennes else '') + f' ; {len(nouveaux)} responsable(s) ajouté(s).')
    if len(posees) != attendu:
        print('Compte différent : relire « Permissions avancées » avant d\'inviter qui que ce soit.'); return 1
    print('À faire maintenant :\n1. Remplir la table « Accès », une ligne par personne.\n2. Partager le document à ces personnes comme « éditeur » : sans ligne dans la table, elles ne verraient rien.\n'
          '3. Vérifier avec « Permissions avancées », bouton « Voir en tant que », un profil après l\'autre : lire, saisir, modifier, supprimer (references/droits.md).')
    return 0


if __name__ == '__main__':
    sys.exit(main())
