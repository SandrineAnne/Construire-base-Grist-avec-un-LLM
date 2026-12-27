# SPDX-License-Identifier: EUPL-1.2
"""Valide le schéma d'une base Grist (fichier JSON) et produit le plan de création.

Usage : python3 valider_schema.py schema.json [--plan plan_creation.json]

Format du schéma (voir assets/exemples/schema-exemple.json) :
{
  "base": "Nom du document",
  "tables": [
    {"id": "Sites", "role": "objet", "libelle": "Sites", "colonnes": [
       {"id": "Nom", "libelle": "Nom du site", "type": "Text", "cle": true},
       {"id": "Typologie", "type": "Choice", "choix": ["Collège", "Bureau"]},
       {"id": "Site", "type": "Ref:Sites"},
       {"id": "Statut", "type": "Choice", "choix": ["En retard", "À jour"], "formule": "...",
        "couleurs": {"En retard": "rouge", "À jour": "vert"}},
       {"id": "Section", "type": "Text", "defaut": "$Ligne.Section if $Ligne else value", "defaut_suit": ["Ligne"]}
    ]}
  ],
  "pages": [{"nom": "Échéances dépassées", "table": "Suivi", "affichage": "table"}]
}
« formule » : colonne calculée, jamais saisie. « defaut » : valeur proposée à la création d'une ligne, que l'on peut changer ;
« defaut_suit » la recalcule quand une de ces colonnes change ; "defaut_suit": "tout" la recalcule à chaque modification.
Rôles : referentiel, objet, evenement, suivi, alerte, document.
Types : Text, Numeric, Int, Bool, Date, DateTime, Choice, ChoiceList, Attachments, Ref:Table, RefList:Table.

Contrôles : identifiants valides pour Grist (sans accents ni espaces), types connus, références
vers des tables existantes, listes de choix renseignées, colonne d'affichage (clé) par table,
pièges hérités des tableurs (colonnes répétées par année, mêmes noms dans plusieurs tables,
tables isolées ou trop larges), une seule vue par page. Produit l'ordre de création (tables
référencées d'abord) et, avec --plan, les colonnes au format du connecteur (grist_create_table).
Code de sortie 1 s'il reste des erreurs.
"""
import argparse
import json
import pathlib
import re
import sys
from collections import defaultdict

TYPES = {'Any', 'Text', 'Numeric', 'Int', 'Bool', 'Date', 'DateTime', 'Choice', 'ChoiceList', 'Attachments'}
ROLES = {'referentiel', 'objet', 'evenement', 'suivi', 'alerte', 'document'}
COULEURS = ('rouge', 'orange', 'jaune', 'vert', 'bleu', 'gris')
RESERVES = {'id', 'manualSort', 'group', 'count'}
RE_TABLE = re.compile(r'^[A-Z][A-Za-z0-9_]*$')
RE_COLONNE = re.compile(r'^[A-Za-z][A-Za-z0-9_]*$')


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('schema')
    ap.add_argument('--plan')
    a = ap.parse_args()
    s = json.loads(pathlib.Path(a.schema).read_text(encoding='utf-8'))
    erreurs, alertes = [], []
    tables = {t['id']: t for t in s.get('tables', [])}
    if len(tables) != len(s.get('tables', [])):
        erreurs.append('Deux tables portent le même identifiant.')
    refs = defaultdict(set)
    colonnes_vues = defaultdict(list)

    for tid, t in tables.items():
        if not RE_TABLE.match(tid):
            erreurs.append(f'Table « {tid} » : identifiant invalide (lettre majuscule au début, puis lettres, chiffres ou _ ; pas d\'accent ni d\'espace).')
        if t.get('role') and t['role'] not in ROLES:
            alertes.append(f'Table {tid} : rôle « {t["role"]} » inconnu ({", ".join(sorted(ROLES))}).')
        cols = t.get('colonnes', [])
        if not cols:
            erreurs.append(f'Table {tid} : aucune colonne.')
        ids = [c.get('id', '') for c in cols]
        if len(ids) != len(set(ids)):
            erreurs.append(f'Table {tid} : deux colonnes ont le même identifiant.')
        if not any(c.get('cle') for c in cols):
            alertes.append(f'Table {tid} : aucune colonne « cle » (celle qui s\'affiche quand une autre table y fait référence) ; la première colonne texte sera utilisée.')
        cle = next((c for c in cols if c.get('cle')), None)
        if cle and cle.get('type', '') not in ('Text', 'Choice', 'Int', 'Numeric', 'Date'):
            alertes.append(f'Table {tid} : la colonne clé « {cle.get("id")} » est de type {cle.get("type")} ; les références vers cette table afficheraient mal. Ajouter une colonne texte lisible (formule, ex. site · catégorie · date) et en faire la clé.')
        if len(cols) > 30:
            alertes.append(f'Table {tid} : {len(cols)} colonnes ; envisager de la découper (référentiel, événements).')
        racines = defaultdict(list)
        for c in cols:
            cid, typ = c.get('id', ''), c.get('type', '')
            if not RE_COLONNE.match(cid) or cid in RESERVES:
                erreurs.append(f'{tid}.{cid} : identifiant de colonne invalide ou réservé.')
            base = typ.split(':')[0]
            if base in ('Ref', 'RefList'):
                cible = typ.split(':', 1)[1] if ':' in typ else ''
                if cible not in tables:
                    erreurs.append(f'{tid}.{cid} : référence vers la table inconnue « {cible} ».')
                elif cible != tid:
                    refs[tid].add(cible)
            elif typ not in TYPES:
                erreurs.append(f'{tid}.{cid} : type « {typ} » inconnu.')
            if c.get('defaut') and c.get('formule'):
                erreurs.append(f'{tid}.{cid} : « formule » et « defaut » s\'excluent (calculée, ou saisie avec une valeur proposée).')
            for x in c.get('defaut_suit') or [] if c.get('defaut_suit') != 'tout' else []:
                if x not in ids:
                    erreurs.append(f'{tid}.{cid} : « defaut_suit » cite la colonne inconnue « {x} ».')
            if c.get('defaut_suit') and not c.get('defaut'):
                erreurs.append(f'{tid}.{cid} : « defaut_suit » sans « defaut ».')
            if typ in ('Choice', 'ChoiceList') and not c.get('choix'):
                erreurs.append(f'{tid}.{cid} : liste de choix vide.')
            for v, teinte in (c.get('couleurs') or {}).items():
                if v not in (c.get('choix') or []) or teinte not in COULEURS:
                    erreurs.append(f'{tid}.{cid} : couleur « {v} : {teinte} » (valeur absente des choix, ou teinte inconnue : {", ".join(COULEURS)}).')
            m = re.match(r'^(.*?)_?((?:19|20)\d{2}|\d{1,2})$', cid)
            if m and m.group(1):
                racines[m.group(1)].append(cid)
            if not c.get('formule') and base not in ('Ref', 'RefList', 'Attachments'):
                colonnes_vues[cid.lower()].append(tid)
        for r, liste in racines.items():
            if len(liste) >= 2:
                alertes.append(f'Table {tid} : colonnes répétées {", ".join(liste)} : en faire une table d\'événements (une ligne par année ou par occurrence).')

    for cid, liste in colonnes_vues.items():
        if len(liste) >= 2 and cid not in ('nom', 'libelle', 'code', 'observations', 'commentaire', 'description', 'statut', 'date', 'type', 'etat'):
            alertes.append(f'La colonne « {cid} » est saisie dans plusieurs tables ({", ".join(liste)}) : la ranger dans une seule table et y faire référence.')
    for tid in tables:
        if not refs[tid] and not any(tid in v for v in refs.values()) and len(tables) > 1:
            alertes.append(f'Table {tid} : reliée à aucune autre table.')

    # Ordre de création : une table après celles qu'elle référence (tri topologique)
    ordre, en_cours, fait = [], set(), set()
    cycles = []

    def visiter(tid):
        if tid in fait:
            return
        if tid in en_cours:
            cycles.append(tid)
            return
        en_cours.add(tid)
        for cible in sorted(refs[tid]):
            visiter(cible)
        en_cours.discard(tid)
        fait.add(tid)
        ordre.append(tid)

    for tid in tables:
        visiter(tid)
    if cycles:
        alertes.append(f'Références croisées ({", ".join(sorted(set(cycles)))}) : créer d\'abord les tables, puis ajouter les colonnes de référence en second temps.')

    pages = s.get('pages', [])
    noms_pages = [p.get('nom') for p in pages]
    for p in pages:
        if p.get('table') and p['table'] not in tables:
            erreurs.append(f'Page « {p.get("nom")} » : table inconnue « {p["table"]} ».')
        if isinstance(p.get('affichage'), list) and len(p['affichage']) > 1:
            alertes.append(f'Page « {p.get("nom")} » : plusieurs affichages ; règle conseillée : un seul affichage par page (sélection intégrée au widget).')
    if len(noms_pages) != len(set(noms_pages)):
        alertes.append('Deux pages portent le même nom.')

    print(f'Base : {s.get("base", "(sans nom)")} — {len(tables)} tables, {len(pages) + len(s.get("widgets", []))} pages')
    print('Ordre de création : ' + ' → '.join(ordre))
    for e in erreurs:
        print('ERREUR  ' + e)
    for w in alertes:
        print('À VOIR  ' + w)
    if not erreurs and not alertes:
        print('Aucun problème relevé.')

    if a.plan:
        plan = []
        for tid in ordre:
            t = tables[tid]
            cle_par_table = {x: next((c['id'] for c in tables[x]['colonnes'] if c.get('cle')), next((c['id'] for c in tables[x]['colonnes'] if c.get('type') == 'Text'), tables[x]['colonnes'][0]['id'])) for x in tables}
            cols, differees = [], []
            plus_tard = set(ordre[ordre.index(tid) + 1:])
            for c in t['colonnes']:
                o = {'label': c.get('libelle', c['id'])}
                typ = c['type']
                if typ.startswith(('Ref:', 'RefList:')):
                    base, cible = typ.split(':', 1)
                    o.update({'type': base, 'reference_table_id': cible, 'reference_show_column_id': cle_par_table[cible]})
                else:
                    o['type'] = typ
                if c.get('choix'):
                    o['choices'] = c['choix']
                    if c.get('couleurs'):
                        o['couleurs'] = c['couleurs']
                if c.get('unite'):
                    o['unite'] = c['unite']
                if c.get('formule'):
                    o.update({'formula': c['formule'], 'formula_type': 'regular'})
                if c.get('description'):
                    o['description'] = c['description']
                if c.get('defaut'):
                    o['defaut'] = c['defaut']
                    if c.get('defaut_suit'):
                        o['defaut_suit'] = c['defaut_suit']
                # Une formule qui lit une table créée plus tard s'ajoute en second passage (grist_add_table_column)
                (differees if c.get('formule') and any(re.search(r'\b' + x + r'\b', c['formule']) for x in plus_tard) else cols).append({'id': c['id'], 'column_options': o})
            plan.append({'table_id': tid, 'cle': cle_par_table[tid], 'skip_page': t.get('role') == 'referentiel', 'columns': cols, 'colonnes_second_passage': differees})
        pathlib.Path(a.plan).write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding='utf-8')
        print(f'Plan de création (grist_create_table, dans l\'ordre) : {a.plan}')
    return 1 if erreurs else 0


if __name__ == '__main__':
    sys.exit(main())
