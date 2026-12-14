# SPDX-License-Identifier: EUPL-1.2
"""Vérification rapide du dépôt : validation du schéma d'exemple, analyse de tableurs générés,
syntaxe et test des widgets modèles (si playwright et node sont installés).
Usage : python3 tests/verifier.py"""
import pathlib
import shutil
import subprocess
import sys
import tempfile

RACINE = pathlib.Path(__file__).resolve().parent.parent / 'construire-base-grist'
S, A = RACINE / 'scripts', RACINE / 'assets'
echecs = 0


def lancer(titre, cmd, attendu=0):
    global echecs
    r = subprocess.run([sys.executable] + cmd, capture_output=True, text=True)
    ok = r.returncode == attendu
    echecs += not ok
    print(('OK    ' if ok else 'ÉCHEC ') + titre)
    if not ok:
        print(r.stdout[-1500:], r.stderr[-1500:])
    return r


lancer('schéma d\'exemple valide', [str(S / 'valider_schema.py'), str(A / 'exemples' / 'schema-exemple.json'), '--plan', str(pathlib.Path(tempfile.mkdtemp()) / 'plan.json')])
d0 = pathlib.Path(tempfile.mkdtemp())
(d0 / 'structure.txt').write_text('suivi_Site-A_2024.xlsx :\nÉquipement\tType\tMainteneur\tDate contrôle\tRésultat\n\ninventaire.xlsx :\nSite;Équipement;Contrôle 2024;Contrôle 2025\n', encoding='utf-8')
(d0 / 'noms.txt').write_text('suivi_Site-A_2024.xlsx\nsuivi_Site-B_2024.xlsx\nsuivi_Site-A_2025.xlsx\n', encoding='utf-8')
r = lancer('structure collée et brouillon de schéma', [str(S / 'analyser_structure.py'), str(d0 / 'structure.txt'), '--noms', str(d0 / 'noms.txt'), '--schema', str(d0 / 'brouillon.json')])
if 'colonnes répétées' not in r.stdout or 'varie' not in r.stdout:
    echecs += 1
    print('ÉCHEC colonnes répétées ou noms de fichiers non détectés')
lancer('brouillon de schéma valide', [str(S / 'valider_schema.py'), str(d0 / 'brouillon.json')])
d2 = pathlib.Path(tempfile.mkdtemp())
(d2 / 'export.json').write_text('{"interventions": [{"numero": "I-1", "date": "2026-10-14", "site": "A", "constats": [{"repere": "P1", "gravite": "Critique"}]}, {"numero": "I-2", "date": "2026-11-02", "site": "B", "constats": []}]}', encoding='utf-8')
(d2 / 'base.sql').write_text('CREATE TABLE sites (id INTEGER PRIMARY KEY, nom VARCHAR(80));\nCREATE TABLE controles (id SERIAL PRIMARY KEY, site_id INTEGER, date_controle DATE, FOREIGN KEY (site_id) REFERENCES sites(id));', encoding='utf-8')
(d2 / 'export.xml').write_text('<racine><site code="S1"><equipement repere="P1"><type>Porte</type></equipement><equipement repere="P2"><type>Portail</type></equipement></site><site code="S2"><equipement repere="P3"><type>Porte</type></equipement></site></racine>', encoding='utf-8')
r = lancer('formats JSON, XML et SQL', [str(S / 'analyser_formats.py'), str(d2), '--schema', str(d2 / 'brouillon_formats.json')])
for attendu in ('liée à Interventions', 'Ref:Sites', 'Table Equipement'):
    if attendu not in r.stdout:
        echecs += 1
        print('ÉCHEC non détecté :', attendu)
lancer('brouillon issu des formats valide', [str(S / 'valider_schema.py'), str(d2 / 'brouillon_formats.json'), '--plan', str(d2 / 'plan.json')])
r = lancer('création par l\'API (simulation)', [str(S / 'creer_base_grist.py'), str(d2 / 'plan.json'), '--espace', '1', '--nom', 'Test', '--simulation'])
if 'RemoveTable' not in r.stdout:
    echecs += 1
    print('ÉCHEC simulation de création incomplète')
try:
    import docx
    d1 = pathlib.Path(tempfile.mkdtemp())
    fiche = docx.Document()
    fiche.add_heading("FICHE D'INTERVENTION", 0)
    for l in ['Site :', "Date d'intervention : ......", 'Intervenant : ____', 'Nature : ☐ Préventive ☐ Corrective', 'Remis en service : ☐']:
        fiche.add_paragraph(l)
    tb = fiche.add_table(rows=3, cols=3)
    for k, h in enumerate(['Repère', 'Constat', 'Gravité']):
        tb.cell(0, k).text = h
    fiche.save(d1 / 'fiche-modele.docx')
    (d1 / 'arbo.txt').write_text('Rapports\n├── Site-A\n│   ├── 2025\n│   │   └── r1.pdf\n│   └── 2026\n│       └── r2.pdf\n└── Site-B\n    └── 2026\n        └── r3.pdf\n', encoding='utf-8')
    r = lancer('documents non tabulaires et arborescence', [str(S / 'analyser_documents.py'), str(d1 / 'fiche-modele.docx'), '--arborescence', str(d1 / 'arbo.txt'), '--schema', str(d1 / 'brouillon_docs.json')])
    for attendu in ('Choice : Préventive, Corrective', 'Bool', 'tableau à lignes répétées', 'Année'):
        if attendu not in r.stdout:
            echecs += 1
            print('ÉCHEC non détecté :', attendu)
    lancer('brouillon issu des documents valide', [str(S / 'valider_schema.py'), str(d1 / 'brouillon_docs.json')])
except ImportError:
    print('SAUTÉ documents (python-docx absent)')
try:
    import openpyxl
    d = pathlib.Path(tempfile.mkdtemp())
    for annee in (2024, 2025):
        wb = openpyxl.Workbook(); ws = wb.active
        ws.append(['Équipement', 'Type', 'Date contrôle', 'Résultat'])
        for i in range(10):
            ws.append([f'P{i}', ['Porte', 'Portail'][i % 2], f'0{1 + i % 9}/03/{annee}', ['OK', 'NC'][i % 3 == 0]])
        wb.save(d / f'suivi_{annee}.xlsx')
    r = lancer('analyse de tableurs', [str(S / 'analyser_tableurs.py'), str(d), '--sans-exemples'])
    if 'même structure' not in r.stdout:
        echecs += 1
        print('ÉCHEC fichiers de même structure non détectés')
except ImportError:
    print('SAUTÉ analyse de tableurs (openpyxl absent)')
# 2.7.4 : recherche dans les listes déroulantes, recopiée telle quelle dans chaque modèle qui a des listes
_rl = (A / 'widgets-modeles' / 'recherche-listes.js').read_text(encoding='utf-8').replace('</script', '<\\/script')
for _w in sorted((A / 'widgets-modeles').glob('*.html')):
    _h = _w.read_text(encoding='utf-8')
    if '<select' in _h and _rl not in _h:
        echecs += 1
        print(f'ÉCHEC {_w.name} : listes déroulantes sans la recherche (recopier assets/widgets-modeles/recherche-listes.js tel quel)')
    elif '<select' in _h:
        print(f'OK   {_w.name} : recherche dans les listes, copie identique à la source')
# 2.9.0 : aide intégrée du guichet (tutoriel et assistant), recopiée telle quelle depuis assets/prise-en-main/
_g = (A / 'widgets-modeles' / 'guichet.html').read_text(encoding='utf-8')
for _f in ('prise-en-main.js', 'prise-en-main.css'):
    if (A / 'prise-en-main' / _f).read_text(encoding='utf-8') not in _g:
        echecs += 1
        print(f'ÉCHEC guichet.html : {_f} absent ou modifié (recopier assets/prise-en-main/{_f} tel quel)')
    else:
        print(f'OK   guichet.html : aide intégrée, {_f} identique à la source')
# 2.10.0 : reporter les évolutions d'une copie sans données vers la base en service (structure seulement)
import sqlite3  # noqa: E402
_d = pathlib.Path(tempfile.mkdtemp())
for _n, _cols in (('base', "(1,1,'Nom','Text',0,'','Nom')"), ('copie', "(1,1,'Nom','Text',0,'','Nom'),(2,1,'Echeance','Date',0,'','Échéance')")):
    _c = sqlite3.connect(_d / f'{_n}.grist')
    _c.executescript("create table _grist_DocInfo(id integer primary key, schemaVersion integer); insert into _grist_DocInfo values (1, 44);"
                     "create table _grist_Tables(id integer primary key, tableId text, summarySourceTable integer); insert into _grist_Tables values (1,'Sites',0);"
                     "create table _grist_Tables_column(id integer primary key, parentId integer, colId text, type text, isFormula integer, formula text, label text);"
                     f"insert into _grist_Tables_column values {_cols};")
    _c.close()
r = lancer('report des évolutions (copie sans données → base)', [str(S / 'reporter_evolutions.py'), str(_d / 'copie.grist'), '--base', str(_d / 'base.grist'), '--sortie', str(_d / 'evol')])
if 'Ajouter la colonne Sites.Echeance' not in r.stdout:
    echecs += 1
    print('ÉCHEC colonne nouvelle non vue par reporter_evolutions.py')
if shutil.which('node'):
    try:
        import playwright  # noqa: F401
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            moteurs = []
            for n in ('chromium', 'firefox', 'webkit'):
                try:
                    getattr(p, n).launch().close(); moteurs.append(n)
                except Exception:
                    print(f'SAUTÉ moteur {n} (non installé : python3 -m playwright install {n})')
        for n in moteurs:
            r = lancer(f'analyseur PDF sur {n}', [str(S / 'tester_widget.py'), str(A / 'widgets-modeles' / 'analyseur-pdf.html'), str(A / 'exemples' / 'donnees-test-fictives.json'),
                       '--navigateur', n, '--pdf', str(A / 'exemples' / 'rapport-fictif-portes.pdf'), '--cliquer', '[data-pj]', '--attendre', '#enregistrer', '--compter', '.anom'])
            if '« .anom » : 6' not in r.stdout:
                echecs += 1
                print(f'ÉCHEC {n} : 6 constats attendus')
            for w in ['tableau-de-bord.html', 'formulaire-saisie.html', 'fiche-selection.html', 'carte-etiquettes.html', 'guichet.html', 'indicateurs.html']:
                lancer(f'widget {w} sur {n}', [str(S / 'tester_widget.py'), str(A / 'widgets-modeles' / w), str(A / 'exemples' / 'donnees-test-fictives.json'), '--navigateur', n])
        lancer('widget analyseur PDF en navigateur ancien simulé', [str(S / 'tester_widget.py'), str(A / 'widgets-modeles' / 'analyseur-pdf.html'),
               str(A / 'exemples' / 'donnees-test-fictives.json'), '--ancien', '--pdf', str(A / 'exemples' / 'rapport-fictif-portes.pdf'),
               '--cliquer', '[data-pj]', '--attendre', '#enregistrer'])
        lancer('widget guichet en navigateur ancien simulé', [str(S / 'tester_widget.py'), str(A / 'widgets-modeles' / 'guichet.html'),
               str(A / 'exemples' / 'donnees-test-fictives.json'), '--ancien', '--cliquer', '[data-action="anomalie"]', '--attendre', '#enregistrer'])
    except ImportError:
        print('SAUTÉ widgets (playwright absent)')
print('\nRésultat :', 'tout est bon' if not echecs else f'{echecs} échec(s)')
sys.exit(1 if echecs else 0)
