# SPDX-License-Identifier: EUPL-1.2
"""La chaîne complète dans un VRAI Grist de test (jamais la production), avec des données fictives mal tenues :
- creer_base_grist.py construit la base d'exemple : tables, références lisibles, formules sans erreur ;
- modeles_import.py, preparer_import.py et importer_grist.py y versent des fichiers aux défauts courants ;
- reporter_evolutions.py ajoute table et colonnes sans perdre une ligne ;
- l'export de la table, comparé au fichier d'origine dans l'Atelier Excel, ne montre aucune différence, puis montre celles qu'on provoque.

Sauté sans les variables d'environnement (ne jamais écrire la clé dans un fichier ni la coller dans une conversation) :
  GRIST_URL=http://localhost:8484 GRIST_CLE=<clé API d'un compte de test> python3 -m pytest tests/test_chaine_grist_reel.py -q
Les documents de test sont supprimés à la fin.
"""
import json
import os
import pathlib
import re
import subprocess
import sys
import urllib.request

import pytest

pw = pytest.importorskip('playwright.sync_api')
openpyxl = pytest.importorskip('openpyxl')
BASE, CLE = os.environ.get('GRIST_URL', '').rstrip('/'), os.environ.get('GRIST_CLE')
pytestmark = pytest.mark.skipif(not (BASE and CLE), reason='GRIST_URL et GRIST_CLE absents : test réservé à un Grist de test')
SKILL = pathlib.Path(__file__).resolve().parent.parent / 'construire-base-grist'


def api(methode, chemin, corps=None, brut=False):
    req = urllib.request.Request(BASE + chemin, method=methode, data=json.dumps(corps).encode() if corps is not None else None,
                                 headers={'Authorization': 'Bearer ' + CLE, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=60) as r:
        t = r.read()
    return t if brut else json.loads(t or b'null')


def script(nom, *args, cwd):
    r = subprocess.run([sys.executable, str(SKILL / 'scripts' / nom), *map(str, args)], cwd=cwd, capture_output=True, text=True,
                       env=dict(os.environ, GRIST_API_KEY=CLE, PYTHONIOENCODING='utf-8'), timeout=180)
    assert r.returncode == 0, r.stdout + r.stderr
    return r.stdout


def lignes(doc, table):
    recs = api('GET', f'/api/docs/{doc}/tables/{table}/records')['records']
    assert not [r for r in recs if r.get('errors')], 'formule en erreur dans ' + table
    return [dict(r['fields'], id=r['id']) for r in recs]


def comparer(avant, apres, repere):
    """Résumé affiché par l'Atelier Excel, lignes rapprochées par la colonne « repere » : (modifiées, ajoutées, supprimées)."""
    with pw.sync_playwright() as p:
        nav = p.chromium.launch(); pg = nav.new_page()
        pg.goto((SKILL / 'assets' / 'outils-navigateur' / 'atelier-excel.html').as_uri()); pg.wait_for_timeout(300); pg.keyboard.press('Escape')
        pg.click('#onglet-comparaison')
        for i, f in (('a', avant), ('b', apres)):
            pg.set_input_files('#k-fichier-' + i, str(f)); pg.wait_for_function("i => !/Aucun fichier/.test(document.getElementById('k-nom-' + i).textContent)", arg=i); pg.wait_for_timeout(500)
        pg.select_option('#k-repere', label=repere); pg.click('#k-comparer')
        pg.wait_for_function("() => document.getElementById('k-resultat').textContent.length > 20", timeout=15000)
        t = pg.inner_text('#k-resultat'); nav.close()
    if t.startswith('Aucune différence'):
        return 0, 0, 0
    m = re.search(r'(\d+) modifiée\(s\), (\d+) ajoutée\(s\), (\d+) supprimée\(s\)', t)
    assert m, t[:300]
    return tuple(map(int, m.groups()))


def test_chaine_complete(tmp_path):
    ws = api('GET', '/api/orgs/current/workspaces')[0]['id']
    avant = {d['id'] for d in api('GET', f'/api/workspaces/{ws}')['docs']}
    try:
        # 1. construire
        script('valider_schema.py', SKILL / 'assets/exemples/schema-exemple.json', '--plan', 'plan.json', cwd=tmp_path)
        sortie = script('creer_base_grist.py', 'plan.json', '--serveur', BASE, '--espace', ws, '--nom', 'Essai chaîne (à supprimer)', cwd=tmp_path)
        doc = re.search(r'document : (\w+)', sortie).group(1)
        cols = {c['id']: c['fields'] for c in api('GET', f'/api/docs/{doc}/tables/Equipements/columns')['columns']}
        assert cols['Site']['type'] == 'Ref:Sites' and cols['Site']['visibleCol'] and cols['Site']['displayCol'], 'la référence afficherait un numéro'
        assert 'Table1' not in [t['id'] for t in api('GET', f'/api/docs/{doc}/tables')['tables']]
        # 2. préparer des fichiers mal tenus, puis importer
        (tmp_path / 'modele.grist').write_bytes(api('GET', f'/api/docs/{doc}/download?nohistory=true', brut=True))
        script('modeles_import.py', 'modele.grist', cwd=tmp_path)
        src = tmp_path / 'src'; src.mkdir()
        for nom, texte in {
            'Familles': 'Famille;Périodicité de contrôle (mois);Périodicité validée\nExtincteurs;12;oui\nAscenseurs;2;non\n',
            'Prestataires': 'Prestataire;Téléphone\nVérif Démo;0261910000\n',
            'Sites': 'Site;Commune;Latitude;Longitude\nCollège A (démo);Gien;47,68;2,63\n Mairie B (démo) ;Sully;47.76;2.37\nCollège A (démo);Gien;47,68;2,63\n',
            'Equipements': 'Repère;Site;Famille;État\nEXT-1;collège a (démo);Extincteurs;en service\nEXT-2;Mairie B (démo);Extincteurs;Hors service\n',
            'Controles': 'Site;Famille;Date du contrôle;Prestataire\nCollège A (démo);Extincteurs;03/02/2025;Vérif Démo\nMairie B (démo);Extincteurs;31/12/2024;Vérif Démo\n',
        }.items():
            (src / f'{nom}.csv').write_text(texte, encoding='utf-8')
        assert 'Prêt à importer' in script('preparer_import.py', 'modele.grist', 'src', '--sortie', 'pret', cwd=tmp_path)
        imports = [x for t in ('Familles', 'Prestataires', 'Sites', 'Equipements', 'Controles') for x in ('--import', f'pret/{t}.csv={t}')]
        script('importer_grist.py', '--serveur', BASE, '--doc', doc, *imports, '--simulation', cwd=tmp_path)
        assert not lignes(doc, 'Sites'), 'la simulation a écrit'
        script('importer_grist.py', '--serveur', BASE, '--doc', doc, *imports, '--oui', cwd=tmp_path)
        sites = lignes(doc, 'Sites'); assert [s['Nom'] for s in sites] == ['Collège A (démo)', 'Mairie B (démo)'] and sites[0]['Latitude'] == 47.68
        eq = lignes(doc, 'Equipements'); assert [e['Site'] for e in eq] == [sites[0]['id'], sites[1]['id']] and eq[0]['Etat'] == 'En service'
        ct = lignes(doc, 'Controles'); assert [c['Date_visite'] for c in ct] == [1738540800, 1735603200] and ct[0]['Libelle'].endswith('03/02/2025')
        assert lignes(doc, 'Prestataires')[0]['Telephone'] == '0261910000'
        # 3. faire évoluer une copie sans données, reporter
        copie = api('POST', f'/api/docs/{doc}/copy', {'documentName': 'Essai évolutions (à supprimer)', 'asTemplate': True, 'workspaceId': ws})
        api('POST', f'/api/docs/{copie}/apply', [
            ['AddColumn', 'Sites', 'Nb_equip', {'type': 'Int', 'label': 'Équipements', 'isFormula': True, 'formula': 'len(Equipements.lookupRecords(Site=$id))'}],
            ['AddTable', 'Visites', [{'id': 'Site', 'type': 'Ref:Sites', 'isFormula': False}]]])
        (tmp_path / 'copie.grist').write_bytes(api('GET', f'/api/docs/{copie}/download', brut=True))
        r = script('reporter_evolutions.py', 'copie.grist', '--serveur', BASE, '--doc', doc, '--appliquer', '--oui', cwd=tmp_path)
        assert 'aucune perte' in r
        apres = lignes(doc, 'Sites'); assert [s['Nb_equip'] for s in apres] == [1, 1] and [s['Nom'] for s in apres] == [s['Nom'] for s in sites]
        # 4. l'export de la table, comparé au fichier d'origine
        wb = openpyxl.Workbook(); f = wb.active; f.append(['Prestataire', 'Téléphone'])
        tel = [[f'Société {i:02d} (démo)', f'02619100{i:02d}'] for i in range(1, 31)]
        for x in tel: f.append(x)
        wb.save(tmp_path / 'origine.xlsx')
        api('POST', f'/api/docs/{doc}/apply', [['BulkRemoveRecord', 'Prestataires', [1]]])
        api('POST', f'/api/docs/{doc}/tables/Prestataires/records', {'records': [{'fields': {'Nom': a, 'Telephone': b}} for a, b in tel]})
        export = lambda n: (tmp_path / n).write_bytes(api('GET', f'/api/docs/{doc}/download/xlsx?tableId=Prestataires', brut=True))
        export('export1.xlsx'); assert comparer(tmp_path / 'origine.xlsx', tmp_path / 'export1.xlsx', 'Prestataire') == (0, 0, 0)
        ids = [x['id'] for x in lignes(doc, 'Prestataires')]
        api('POST', f'/api/docs/{doc}/apply', [['UpdateRecord', 'Prestataires', ids[4], {'Telephone': '0261919999'}], ['RemoveRecord', 'Prestataires', ids[8]]])
        export('export2.xlsx'); assert comparer(tmp_path / 'origine.xlsx', tmp_path / 'export2.xlsx', 'Prestataire') == (1, 0, 1)
    finally:
        for d in api('GET', f'/api/workspaces/{ws}')['docs']:
            if d['id'] not in avant and 'à supprimer' in d['name']:
                api('DELETE', f'/api/docs/{d["id"]}')
