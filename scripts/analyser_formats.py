# SPDX-License-Identifier: EUPL-1.2
"""Analyse des autres formats de données pour préparer une base Grist : JSON, XML, SQL (structure), ODS (LibreOffice).

Usage : python3 analyser_formats.py <fichiers ou dossiers> [--sans-exemples] [--schema brouillon.json]

- JSON (export d'application, réponse d'API) : chaque liste d'objets devient une table ; une liste
  imbriquée dans un objet devient une table liée (une ligne par élément, référence vers le parent).
- XML (export de logiciel métier) : les éléments répétés deviennent des tables, leurs attributs et
  sous-éléments simples des colonnes ; un élément répété à l'intérieur d'un autre, une table liée.
- SQL : seulement la STRUCTURE (instructions CREATE TABLE d'un export de base) ; types et clés
  étrangères convertis en types Grist et en références.
- ODS : feuilles LibreOffice Calc, lues comme des tableurs (ligne d'en-tête, types, listes de choix).

Formats non lus directement : Excel ancien (.xls) et Access (.mdb, .accdb) → les enregistrer en
.xlsx ou exporter les tables en CSV, puis utiliser analyser_tableurs.py.
--sans-exemples : n'affiche aucune valeur. Sans dépendance externe (bibliothèque standard Python).
"""
import argparse
import json
import pathlib
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter, OrderedDict

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from analyser_structure import deviner, ident, norm  # noqa: E402


def type_valeurs(valeurs):
    v = [x for x in valeurs if x not in (None, '')]
    if not v:
        return 'Text'
    if all(isinstance(x, bool) for x in v):
        return 'Bool'
    if all(isinstance(x, int) and not isinstance(x, bool) for x in v):
        return 'Int'
    if all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in v):
        return 'Numeric'
    s = [str(x) for x in v]
    if all(re.fullmatch(r'\d{4}-\d{2}-\d{2}([T ].*)?|\d{1,2}/\d{1,2}/\d{2,4}', x) for x in s):
        return 'Date'
    if all(re.fullmatch(r'-?\d+([.,]\d+)?', x) for x in s):
        return 'Numeric'
    if all(x.lower() in ('true', 'false', 'oui', 'non', '0', '1') for x in s):
        return 'Bool'
    d = len(set(s))
    return 'Choice' if 1 < d <= 15 and len(s) >= 2 * d else 'Text'


class Collecte:
    """Accumule des tables : {nom: {'colonnes': OrderedDict(col -> [valeurs]), 'parent': nom, 'lignes': n}}"""
    def __init__(self):
        self.tables = OrderedDict()

    def table(self, nom, parent=None):
        return self.tables.setdefault(nom, {'colonnes': OrderedDict(), 'parent': parent, 'lignes': 0})

    def ajouter(self, nom, ligne: dict, parent=None):
        t = self.table(nom, parent)
        t['lignes'] += 1
        for k, v in ligne.items():
            t['colonnes'].setdefault(k, []).append(v)


def parcourir_json(c: Collecte, obj, nom, parent=None):
    if isinstance(obj, list):
        if obj and all(isinstance(x, dict) for x in obj):
            for x in obj:
                simple = {k: v for k, v in x.items() if not isinstance(v, (dict, list))}
                for k, v in x.items():
                    if isinstance(v, dict):   # objet imbriqué : ses champs simples rejoignent la ligne (préfixés)
                        simple.update({f'{k}_{kk}': vv for kk, vv in v.items() if not isinstance(vv, (dict, list))})
                c.ajouter(nom, simple, parent)
                for k, v in x.items():
                    if isinstance(v, list) and v and all(isinstance(e, dict) for e in v):
                        parcourir_json(c, v, k, nom)
                    elif isinstance(v, list) and v:
                        c.ajouter(f'{nom}_{k}', {'Valeur': None}, nom)   # liste de valeurs simples → table liée
        elif obj:
            for x in obj:
                c.ajouter(nom, {'Valeur': x}, parent)
    elif isinstance(obj, dict):
        listes = {k: v for k, v in obj.items() if isinstance(v, list)}
        if listes:
            for k, v in listes.items():
                parcourir_json(c, v, k, parent)
        else:
            c.ajouter(nom, {k: v for k, v in obj.items() if not isinstance(v, (dict, list))}, parent)


def local(tag):
    return tag.split('}')[-1]


def parcourir_xml(c: Collecte, el, parent=None):
    enfants = list(el)
    noms = Counter(local(e.tag) for e in enfants)
    for nom, n in noms.items():
        groupe = [e for e in enfants if local(e.tag) == nom]
        complexes = [e for e in groupe if len(e) or e.attrib]
        if n >= 2 and complexes:   # élément répété → table
            for e in groupe:
                ligne = {f'@{k}' if False else local(k): v for k, v in e.attrib.items()}
                for s in e:
                    if not len(s) and not s.attrib:
                        ligne[local(s.tag)] = (s.text or '').strip()
                c.ajouter(nom, ligne, parent)
                parcourir_xml(c, e, nom)
        else:
            for e in groupe:
                parcourir_xml(c, e, parent)


TYPES_SQL = [(r'int|serial', 'Int'), (r'dec|num|real|float|double|money', 'Numeric'), (r'bool|bit', 'Bool'),
             (r'timestamp|datetime', 'DateTime'), (r'date', 'Date'), (r'blob|bytea|binary', 'Attachments')]


def lire_sql(texte: str):
    """CREATE TABLE … ( colonnes, FOREIGN KEY … REFERENCES … ) → [(table, [(col, type, ref)])]"""
    sortie = []
    for m in re.finditer(r'create\s+table\s+(?:if\s+not\s+exists\s+)?[`"\[]?([\w.]+)[`"\]]?\s*\((.*?)\)\s*(?:;|\Z|(?=\s*create\s+table))', texte, re.I | re.S):
        table, corps = m.group(1).split('.')[-1], m.group(2)
        cols, fks = [], {}
        morceaux, prof, cur = [], 0, ''
        for ch in corps:   # découpe sur les virgules de premier niveau
            prof += (ch == '(') - (ch == ')')
            if ch == ',' and prof == 0:
                morceaux.append(cur); cur = ''
            else:
                cur += ch
        morceaux.append(cur)
        for p in morceaux:
            p = p.strip()
            fk = re.match(r'(?:constraint\s+\w+\s+)?foreign\s+key\s*\(\s*[`"\[]?(\w+)[`"\]]?\s*\)\s*references\s+[`"\[]?([\w.]+)', p, re.I)
            if fk:
                fks[fk.group(1)] = fk.group(2).split('.')[-1]
                continue
            if re.match(r'(primary|unique|key|index|constraint|check)\b', p, re.I):
                continue
            mc = re.match(r'[`"\[]?(\w+)[`"\]]?\s+([\w ]+?(?:\([^)]*\))?)(\s|$)', p)
            if mc:
                ref = re.search(r'references\s+[`"\[]?([\w.]+)', p, re.I)
                typ = next((t for motif, t in TYPES_SQL if re.search(motif, mc.group(2), re.I)), 'Text')
                cols.append([mc.group(1), typ, ref.group(1).split('.')[-1] if ref else None, bool(re.search(r'primary\s+key', p, re.I))])
        for col in cols:
            if col[0] in fks:
                col[2] = fks[col[0]]
        sortie.append((table, cols))
    return sortie


def lire_ods(chemin):
    ns = {'table': 'urn:oasis:names:tc:opendocument:xmlns:table:1.0', 'text': 'urn:oasis:names:tc:opendocument:xmlns:text:1.0',
          'office': 'urn:oasis:names:tc:opendocument:xmlns:office:1.0'}
    racine = ET.fromstring(zipfile.ZipFile(chemin).read('content.xml'))
    feuilles = []
    for t in racine.iter(f"{{{ns['table']}}}table"):
        lignes = []
        for r in t.iter(f"{{{ns['table']}}}table-row"):
            ligne = []
            for cell in r.findall('table:table-cell', ns):
                rep = int(cell.get(f"{{{ns['table']}}}number-columns-repeated", '1'))
                val = cell.get(f"{{{ns['office']}}}value") or cell.get(f"{{{ns['office']}}}date-value") or ' '.join(''.join(p.itertext()) for p in cell.findall('text:p', ns))
                ligne += [val] * min(rep, 50)
            while ligne and ligne[-1] in ('', None):
                ligne.pop()
            if ligne:
                lignes.append(ligne)
        feuilles.append((t.get(f"{{{ns['table']}}}name"), lignes))
    return feuilles


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('chemins', nargs='+')
    ap.add_argument('--sans-exemples', action='store_true')
    ap.add_argument('--schema')
    a = ap.parse_args()
    c, sql_tables = Collecte(), []
    for ch in a.chemins:
        p = pathlib.Path(ch)
        for f in sorted(p.rglob('*') if p.is_dir() else [p]):
            ext = f.suffix.lower()
            try:
                if ext == '.json':
                    parcourir_json(c, json.loads(f.read_text(encoding='utf-8-sig')), ident(f.stem, True))
                elif ext == '.xml':
                    parcourir_xml(c, ET.parse(f).getroot())
                elif ext == '.sql':
                    sql_tables += lire_sql(f.read_text(encoding='utf-8', errors='replace'))
                elif ext == '.ods':
                    for nom, lignes in lire_ods(f):
                        if len(lignes) >= 2:
                            for l in lignes[1:]:
                                c.ajouter(ident(nom, True), {lignes[0][k] if k < len(lignes[0]) and lignes[0][k] else f'Colonne_{k + 1}': v for k, v in enumerate(l)})
                elif ext in ('.xls', '.mdb', '.accdb'):
                    print(f'! {f.name} : format non lu directement ; enregistrer en .xlsx ou exporter les tables en CSV, puis analyser_tableurs.py')
            except Exception as e:
                print(f'! {f.name} : lecture impossible ({e})')

    tables = OrderedDict()
    for nom, t in c.tables.items():
        if not t['colonnes']:
            continue
        tid = ident(nom, True)
        cols = []
        for col, valeurs in t['colonnes'].items():
            if col == 'Valeur' and all(v is None for v in valeurs):
                valeurs = []
            typ = type_valeurs(valeurs)
            typ_nom, ref = deviner(col, [])
            if typ == 'Text' and typ_nom != 'Text':
                typ = typ_nom
            cols.append({'nom': col, 'type': typ, 'ref': ref, 'exemples': [str(v)[:30] for v in valeurs[:3] if v not in (None, '')]})
        tables[tid] = {'source': nom, 'parent': ident(t['parent'], True) if t['parent'] else None, 'lignes': t['lignes'], 'colonnes': cols}
    for nom, cols in sql_tables:
        tables[ident(nom, True)] = {'source': f'SQL {nom}', 'parent': None, 'lignes': None,
                                     'colonnes': [{'nom': n, 'type': ('Ref:' + ident(r, True)) if r else t, 'ref': None, 'exemples': [], 'cle_primaire': pk} for n, t, r, pk in cols]}
    if not tables:
        print('Aucune donnée lue (formats : .json, .xml, .sql, .ods).')
        return 1
    for tid, t in tables.items():
        lien = f", liée à {t['parent']}" if t['parent'] else ''
        print(f"\n== Table {tid} ({t['source']}{lien}){'' if t['lignes'] is None else ' : ' + str(t['lignes']) + ' lignes'}")
        for col in t['colonnes']:
            ex = '' if a.sans_exemples or not col['exemples'] else f"  ex. {', '.join(col['exemples'])}"
            r = f"  → référence probable vers « {col['ref']} »" if col['ref'] else ''
            print(f"   - {col['nom'][:40]:<40} {col['type']:<12}{r}{ex}")

    if a.schema:
        sortie = OrderedDict()
        refs = {col['ref'] for t in tables.values() for col in t['colonnes'] if col['ref'] and col['ref'] not in tables}
        for r in refs:
            sortie[r] = {'id': r, 'role': 'referentiel', 'libelle': r, 'colonnes': [{'id': 'Nom', 'type': 'Text', 'cle': True}]}
        for tid, t in tables.items():
            colonnes = []
            if t['parent']:
                colonnes.append({'id': t['parent'], 'libelle': f"{t['parent']} d\u2019origine", 'type': 'Ref:' + t['parent']})
            for col in t['colonnes']:
                cid = ident(col['nom'])
                if cid.lower() in ('id', 'manualsort') or cid in {x['id'] for x in colonnes}:
                    cid = cid + '_source'
                if col.get('cle_primaire') and col['type'] == 'Int' and col['nom'].lower() in ('id', 'id_' + tid.lower()):
                    continue   # l'identifiant technique est remplacé par celui de Grist
                typ = col['type']
                if col['ref'] and not typ.startswith('Ref:'):
                    typ = 'Ref:' + col['ref']
                c2 = {'id': cid, 'libelle': col['nom'], 'type': typ}
                if typ == 'Choice':
                    c2['choix'] = ['À préciser']
                colonnes.append(c2)
            if not colonnes:
                colonnes = [{'id': 'Nom', 'type': 'Text'}]
            cle = next((x for x in colonnes if x['type'] == 'Text'), colonnes[0])
            cle['cle'] = True
            sortie[tid] = {'id': tid, 'role': 'objet', 'libelle': t['source'], 'colonnes': colonnes}
        # références vers des tables SQL dont l'identifiant a été retiré : pointer vers la table elle-même
        for t in sortie.values():
            for col in t['colonnes']:
                if col['type'].startswith('Ref:') and col['type'][4:] not in sortie:
                    col['type'] = 'Text'
        pathlib.Path(a.schema).write_text(json.dumps({'base': 'Brouillon à discuter', 'tables': list(sortie.values()), 'pages': []}, ensure_ascii=False, indent=1), encoding='utf-8')
        print(f'\nBrouillon de schéma : {a.schema} (à contrôler avec valider_schema.py, puis à discuter)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
