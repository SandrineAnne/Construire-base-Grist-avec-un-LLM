# SPDX-License-Identifier: EUPL-1.2
"""Analyse des documents NON TABULAIRES (formulaires, fiches, rapports, mails, dossiers) pour en déduire les tables d'une base Grist.

Usage :
  python3 analyser_documents.py <fichiers ou dossiers> [--sans-valeurs] [--schema brouillon.json]
  python3 analyser_documents.py --arborescence <dossier | listing.txt> [--schema brouillon.json]

Documents lus : .docx (Word), .odt (LibreOffice Writer), .pdf (texte sélectionnable), .txt, .md, .eml (mails).
Le mieux : un FORMULAIRE VIERGE ou un modèle de fiche (aucune donnée ne circule) ; sinon un ou
deux exemplaires fictifs ou anonymisés. Le script repère :
- les RUBRIQUES « Libellé : valeur », « Libellé ........ », « Libellé ____ » et les tableaux Word
  à deux colonnes libellé / valeur  → colonnes ;
- les CASES À COCHER (☐ ☒ [ ] [x]) → listes de choix (ou case oui / non si une seule) ;
- les TABLEAUX À LIGNES RÉPÉTÉES (liste d'équipements, de constats…) → table « enfant » liée ;
- les TITRES de parties → regroupement des rubriques ;
- sur plusieurs documents : les types de documents (rubriques communes) → une table par type,
  avec une colonne pièce jointe pour ranger le document lui-même.

--arborescence : lit seulement les NOMS des dossiers et fichiers (pas leur contenu), sur un dossier
ou sur une liste collée (sortie de `tree /F`, `dir /s /b`, `find`). Ce qui varie à chaque niveau
(site, année, type…) devient une colonne.

--sans-valeurs : n'affiche que les libellés, aucune valeur des documents. À utiliser sur de vrais
documents, sur le poste, et ne transmettre que le rapport.
Nécessite : python-docx (pip install python-docx) pour Word, pypdf pour les PDF.
"""
import argparse
import json
import pathlib
import re
import sys
from collections import Counter, OrderedDict, defaultdict

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from analyser_structure import deviner, ident, norm  # noqa: E402  (mêmes règles de devinette que pour les tableurs)

CASES = r'[☐☑☒■□✓✔]|\[\s?[xX✓]?\s?\]'
RE_CASE = re.compile(r'(' + CASES + r')\s*([^☐☑☒■□\[\]]{2,60})')
RE_CHAMP = re.compile(r'^\s*([A-Za-zÀ-ÿ][^:]{1,60}?)\s*(?::|\.{3,}|_{3,}|…{2,})\s*(.*)$')
RE_CASE_SEULE = re.compile(r'^\s*(.{2,60}?)\s*:?\s*(' + CASES + r')\s*$')   # « Remis en service : ☐ »
RE_TITRE = re.compile(r'^\s*(?:\d+(?:\.\d+)*[.)]?\s+)?[A-ZÀ-Ý][A-ZÀ-Ý0-9 \'’,-]{3,60}$')


def lignes_docx(chemin):
    import docx
    d = docx.Document(chemin)
    lignes, tableaux = [], []
    for p in d.paragraphs:
        t = p.text.strip()
        if t:
            est_titre = bool(re.match(r'(?i)heading|titre', getattr(p.style, 'name', '') or ''))
            lignes.append(('#' if est_titre else '') + t)
    for tb in d.tables:
        rangs = [[c.text.strip() for c in r.cells] for r in tb.rows]
        tableaux.append(rangs)
    return lignes, tableaux


def lignes_pdf(chemin):
    from pypdf import PdfReader
    texte = '\n'.join((p.extract_text() or '') for p in PdfReader(chemin).pages)
    lignes = [l.rstrip() for l in texte.splitlines() if l.strip()]
    # tableaux grossiers : suites de 3 lignes ou plus découpées en 3 cellules ou plus (espaces multiples ou « | »)
    tableaux, bloc = [], []
    for l in lignes + ['']:
        cells = [c.strip() for c in re.split(r'\s{2,}|\s\|\s', l) if c.strip()]
        if len(cells) >= 3:
            bloc.append(cells)
        else:
            if len(bloc) >= 3:
                tableaux.append(bloc)
            bloc = []
    return lignes, tableaux


def lignes_odt(chemin):
    """Document LibreOffice Writer : titres, paragraphes et tableaux, lus dans content.xml."""
    import zipfile
    import xml.etree.ElementTree as ET
    T = '{urn:oasis:names:tc:opendocument:xmlns:text:1.0}'
    TB = '{urn:oasis:names:tc:opendocument:xmlns:table:1.0}'
    racine = ET.fromstring(zipfile.ZipFile(chemin).read('content.xml'))
    lignes, tableaux = [], []
    dans_tableau = set()
    for tb in racine.iter(TB + 'table'):
        rangs = []
        for r in tb.iter(TB + 'table-row'):
            rangs.append([' '.join(''.join(p.itertext()) for p in c.iter(T + 'p')).strip() for c in r.findall(TB + 'table-cell')])
            for p in r.iter(T + 'p'):
                dans_tableau.add(id(p))
        tableaux.append(rangs)
    for el in racine.iter():
        if el.tag in (T + 'h', T + 'p') and id(el) not in dans_tableau:
            t = ''.join(el.itertext()).strip()
            if t:
                lignes.append(('#' if el.tag == T + 'h' else '') + t)
    return lignes, tableaux


def lignes_texte(chemin):
    texte = pathlib.Path(chemin).read_text(encoding='utf-8', errors='replace')
    return [l.rstrip() for l in texte.splitlines() if l.strip()], []


def extraire(chemin: pathlib.Path):
    ext = chemin.suffix.lower()
    if ext == '.docx':
        lignes, tableaux = lignes_docx(chemin)
    elif ext == '.pdf':
        lignes, tableaux = lignes_pdf(chemin)
    elif ext == '.odt':
        lignes, tableaux = lignes_odt(chemin)
    else:
        lignes, tableaux = lignes_texte(chemin)
    champs, section, choix_en_cours = OrderedDict(), '', None
    sections = []
    for brut in lignes:
        titre_style = brut.startswith('#')
        l = brut.lstrip('#').strip()
        seule = RE_CASE_SEULE.match(l)
        if seule:
            lib = seule.group(1).strip(' :')
            champs.setdefault(lib, {'libelle': lib, 'valeurs': [], 'choix': ['Oui'], 'section': section, 'case_seule': True})
            continue
        cases = RE_CASE.findall(l)
        if cases:
            options = [o.strip(' :;,.') for _, o in cases]
            cible = choix_en_cours or (section or 'Choix')
            m = RE_CHAMP.match(l.split(cases[0][0])[0]) if l.split(cases[0][0])[0].strip() else None
            if m:
                cible = m.group(1).strip()
            c = champs.setdefault(cible, {'libelle': cible, 'valeurs': [], 'choix': [], 'section': section})
            c['choix'] += [o for o in options if o and o not in c['choix']]
            c['coche'] = c.get('coche', []) + [o.strip() for s, o in cases if re.search(r'[☑☒■✓✔xX]', s)]
            continue
        if titre_style or (RE_TITRE.match(l) and len(l.split()) <= 8 and not RE_CHAMP.match(l)):
            section = l.title() if l.isupper() else l
            sections.append(section)
            choix_en_cours = None
            continue
        m = RE_CHAMP.match(l)
        # une rubrique de formulaire : libellé court, commençant par une majuscule, sans virgule (sinon c'est de la prose)
        if m and len(m.group(1).split()) <= 6 and m.group(1)[0].isupper() and ',' not in m.group(1) and len(l) <= 160:
            lib, val = m.group(1).strip(' .'), m.group(2).strip(' ._…')
            c = champs.setdefault(lib, {'libelle': lib, 'valeurs': [], 'choix': [], 'section': section})
            if val:
                c['valeurs'].append(val)
            else:
                choix_en_cours = lib   # une liste de cases peut suivre sur les lignes d'après
    enfants = []
    for tb in tableaux:
        if not tb:
            continue
        if all(len(r) == 2 for r in tb) and sum(bool(re.match(r'^[A-Za-zÀ-ÿ]', r[0])) for r in tb) >= 0.7 * len(tb):
            for lib, val in tb:   # tableau libellé / valeur = formulaire
                lib = lib.strip(' :')
                if lib:
                    c = champs.setdefault(lib, {'libelle': lib, 'valeurs': [], 'choix': [], 'section': '(tableau libellé / valeur)'})
                    if val:
                        c['valeurs'].append(val)
        elif len(tb) >= 2 and len(tb[0]) >= 2:
            entete = [h for h in tb[0] if h]
            exemples = [r for r in tb[1:] if any(x.strip() for x in r)]
            enfants.append({'entete': entete, 'exemples': exemples[:3], 'lignes': len(tb) - 1})
    return {'fichier': chemin.name, 'champs': list(champs.values()), 'tableaux': enfants, 'sections': sections}


def arborescence(source: str):
    """Liste de chemins relatifs (découpés) depuis un dossier réel ou une liste collée."""
    p = pathlib.Path(source)
    if p.is_dir():
        return [f.relative_to(p).parts for f in p.rglob('*') if f.is_file()]
    chemins = []
    pile = []
    texte = p.read_text(encoding='utf-8', errors='replace')
    arbre = bool(re.search(r'[├└│]|^\s*[|+]---', texte, re.M))   # sortie de « tree »
    for l in texte.splitlines():
        if not l.strip():
            continue
        if arbre:
            prof = len(re.match(r'^([\s│├└─|+\\-]*)', l).group(1)) // 4
            nom = re.sub(r'^[\s│├└─|+\\-]*', '', l).strip()
            pile = pile[:prof] + [nom]
            if re.search(r'\.[A-Za-z0-9]{2,5}$', nom):
                chemins.append(tuple(pile))
        else:
            parts = [x for x in re.split(r'[\\/]', l.strip()) if x and not re.match(r'^[A-Za-z]:$', x)]
            if parts:
                chemins.append(tuple(parts))
    return chemins


def dimensions_arbo(chemins):
    if not chemins:
        return [], Counter()
    commun = 0
    while all(len(c) > commun + 1 for c in chemins) and len({c[commun] for c in chemins}) == 1:
        commun += 1
    dims = []
    profondeur = max(len(c) for c in chemins) - 1
    for niv in range(commun, profondeur):
        valeurs = sorted({c[niv] for c in chemins if len(c) > niv + 1})
        if len(valeurs) >= 2:
            if all(re.fullmatch(r'(19|20)\d{2}', v) for v in valeurs):
                dims.append(('Annee', 'Année', valeurs))
            else:
                lettre = 'ABCDEFGHIJ'[min(niv - commun, 9)]
                dims.append((f'Niveau_{lettre}', f'Niveau {lettre} des dossiers (site, type, prestataire… ?)', valeurs))
    exts = Counter(pathlib.Path(c[-1]).suffix.lower() or '(sans extension)' for c in chemins)
    return dims, exts


def regrouper(docs):
    """Regroupe les documents dont les rubriques se ressemblent (même type de document)."""
    groupes = []
    for d in docs:
        libs = {norm(c['libelle']) for c in d['champs']}
        for g in groupes:
            commun = len(libs & g['libs']) / max(1, min(len(libs), len(g['libs'])))
            if libs and commun >= 0.5:
                g['docs'].append(d)
                g['libs'] |= libs
                break
        else:
            groupes.append({'docs': [d], 'libs': set(libs)})
    return groupes


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('chemins', nargs='*')
    ap.add_argument('--arborescence')
    ap.add_argument('--sans-valeurs', action='store_true')
    ap.add_argument('--schema')
    a = ap.parse_args()

    docs = []
    for c in a.chemins:
        p = pathlib.Path(c)
        for f in sorted(p.rglob('*') if p.is_dir() else [p]):
            if f.suffix.lower() in ('.docx', '.odt', '.pdf', '.txt', '.md', '.eml') and not f.name.startswith('~$'):
                try:
                    docs.append(extraire(f))
                except Exception as e:
                    print(f'! {f.name} : lecture impossible ({e})')
    dims, exts = dimensions_arbo(arborescence(a.arborescence)) if a.arborescence else ([], Counter())

    for d in docs:
        print(f"\n== {d['fichier']} : {len(d['champs'])} rubriques, {len(d['tableaux'])} tableau(x) à lignes répétées")
        section = None
        for c in d['champs']:
            if c['section'] != section and c['section']:
                section = c['section']
                print(f'   [{section}]')
            typ, ref = deviner(c['libelle'], c['valeurs'])
            if c['choix']:
                typ, ref = ('Choice' if len(c['choix']) > 1 else 'Bool'), None
            info = f"{typ}" + (f" : {', '.join(c['choix'][:8])}" if c['choix'] else '')
            if ref:
                info += f'  → référence probable vers « {ref} »'
            val = '' if a.sans_valeurs or not c['valeurs'] else f"  ex. {c['valeurs'][0][:40]}"
            print(f"   - {c['libelle'][:45]:<45} {info}{val}")
        for t in d['tableaux']:
            print(f"   ⚠ tableau à lignes répétées ({t['lignes']} lignes) : {', '.join(t['entete'][:8])} → table liée (une ligne par élément)")
    if a.arborescence:
        print(f'\n== Arborescence : {sum(exts.values())} fichiers ({", ".join(f"{n} {e}" for e, n in exts.most_common(5))})')
        for cid, lib, valeurs in dims:
            print(f"   Niveau qui varie : {lib} ({len(valeurs)} valeurs : {', '.join(valeurs[:8])}{'…' if len(valeurs) > 8 else ''}) → en faire une colonne")
        if not dims:
            print('   Aucun niveau de dossier ne varie.')
    groupes = regrouper(docs)
    if len(docs) > 1:
        print('\n== Types de documents')
        for i, g in enumerate(groupes, 1):
            print(f"   Type {i} : {len(g['docs'])} document(s) ({', '.join(x['fichier'] for x in g['docs'][:5])})")

    if a.schema:
        tables = OrderedDict()
        refs = Counter()
        brouillons = []
        for i, g in enumerate(groupes, 1):
            n = len(g['docs'])
            presence = Counter(norm(c['libelle']) for d in g['docs'] for c in d['champs'])
            fusion = OrderedDict()
            for d in g['docs']:
                for c in d['champs']:
                    k = norm(c['libelle'])
                    if presence[k] >= max(1, n / 2) and k not in fusion:
                        fusion[k] = c
            nom_type = re.split(r'[_\-\s.]', g['docs'][0]['fichier'])[0] or f'Documents_{i}'
            tid = ident(nom_type, True)
            while tid in tables:
                tid += '_2'
            colonnes, cle = [], False
            for c in fusion.values():
                typ, ref = deviner(c['libelle'], c['valeurs'])
                col = {'id': ident(c['libelle']), 'libelle': c['libelle']}
                if c['choix']:
                    ref = None
                    col.update({'type': 'Choice' if len(c['choix']) > 1 else 'Bool'})
                    if len(c['choix']) > 1:
                        col['choix'] = c['choix'][:30]
                elif ref and ref != tid:
                    col['type'] = 'Ref:' + ref
                    refs[ref] += 1
                else:
                    col['type'] = typ if typ != 'Choice' else 'Choice'
                    if typ == 'Choice':
                        col['choix'] = ['À préciser']
                if not cle and col['type'] == 'Text':
                    col['cle'] = cle = True
                if col['id'] in {x['id'] for x in colonnes}:
                    col['id'] += '_2'
                colonnes.append(col)
            for cid, lib, valeurs in (dims if i == 1 else []):   # le rangement des dossiers concerne le type principal
                colonnes.append({'id': cid, 'libelle': lib, 'type': 'Choice', 'choix': valeurs[:30]})
            colonnes.append({'id': 'Document', 'libelle': 'Document (pièce jointe)', 'type': 'Attachments'})
            if not any(c.get('cle') for c in colonnes):
                colonnes[0]['cle'] = True
            brouillons.append((tid, g, colonnes))
        for ref in refs:
            tables[ref] = {'id': ref, 'role': 'referentiel', 'libelle': ref, 'colonnes': [{'id': 'Nom', 'type': 'Text', 'cle': True}]}
        for tid, g, colonnes in brouillons:
            tables[tid] = {'id': tid, 'role': 'evenement', 'libelle': f"{g['docs'][0]['fichier']} et similaires", 'colonnes': colonnes}
            vus = set()
            for d in g['docs']:
                for t in d['tableaux']:
                    sig = tuple(norm(h) for h in t['entete'])
                    if sig in vus or not t['entete']:
                        continue
                    vus.add(sig)
                    eid = tid + '_lignes' + ('' if len(vus) == 1 else f'_{len(vus)}')
                    cols = [{'id': tid, 'libelle': f'{tid} d\u2019origine', 'type': 'Ref:' + tid}]
                    for k, h in enumerate(t['entete']):
                        typ, ref = deviner(h, [r[k] for r in t['exemples'] if k < len(r)])
                        cid = ident(h)
                        if cid in {x['id'] for x in cols}:
                            cid += '_2'
                        col = {'id': cid, 'libelle': h, 'type': typ}
                        if typ == 'Choice':
                            col['choix'] = ['À préciser']
                        cols.append(col)
                    cols[1]['cle'] = True if len(cols) > 1 else None
                    tables[eid] = {'id': eid, 'role': 'evenement', 'libelle': f"Lignes du tableau « {', '.join(t['entete'][:3])}… »", 'colonnes': cols}
        if not tables and dims:
            tables['Documents'] = {'id': 'Documents', 'role': 'document', 'libelle': 'Documents rangés', 'colonnes':
                                   [{'id': 'Titre', 'type': 'Text', 'cle': True}] + [{'id': c, 'libelle': l, 'type': 'Choice', 'choix': v[:30]} for c, l, v in dims] +
                                   [{'id': 'Document', 'type': 'Attachments'}]}
        for t in tables.values():
            for c in t['colonnes']:
                if c.get('cle') is None:
                    c.pop('cle', None)
        pathlib.Path(a.schema).write_text(json.dumps({'base': 'Brouillon à discuter', 'tables': list(tables.values()), 'pages': []}, ensure_ascii=False, indent=1), encoding='utf-8')
        print(f'\nBrouillon de schéma : {a.schema} (à contrôler avec valider_schema.py, puis à discuter)')
    if not docs and not a.arborescence:
        print('Aucun document lu (formats : .docx, .odt, .pdf, .txt, .md, .eml).')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
