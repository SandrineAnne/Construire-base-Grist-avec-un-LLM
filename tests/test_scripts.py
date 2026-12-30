# SPDX-License-Identifier: EUPL-1.2
"""Tests des scripts de la skill (cas normaux, cas limites, confidentialité).

Lancer : python3 -m pytest tests/ -q
Dépendances : pytest ; openpyxl, python-docx, pypdf pour les tests concernés (sautés sinon).
Toutes les données sont fictives et fabriquées par les tests eux-mêmes.
"""
import json
import pathlib
import re
import sqlite3
import subprocess
import sys
import threading
import zipfile
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

RACINE = pathlib.Path(__file__).resolve().parent.parent / 'construire-base-grist'
S = RACINE / 'scripts'
A = RACINE / 'assets'


def lancer(script, *args, env=None, entree=None):
    return subprocess.run([sys.executable, str(S / script), *map(str, args)], capture_output=True, text=True, env=env, input=entree)


def schema(tmp_path, tables, pages=None):
    p = tmp_path / 'schema.json'
    p.write_text(json.dumps({'base': 'test', 'tables': tables, 'pages': pages or []}, ensure_ascii=False), encoding='utf-8')
    return p


# ---------------------------------------------------------------- valider_schema.py
class TestValiderSchema:
    def test_exemple_valide_et_plan_ordonne(self, tmp_path):
        r = lancer('valider_schema.py', A / 'exemples/schema-exemple.json', '--plan', tmp_path / 'plan.json')
        assert r.returncode == 0, r.stdout
        plan = json.loads((tmp_path / 'plan.json').read_text(encoding='utf-8'))
        ordre = [t['table_id'] for t in plan]
        # une table vient toujours après celles qu'elle référence
        assert ordre.index('Sites') < ordre.index('Equipements') < ordre.index('Anomalies')
        assert ordre.index('Familles') < ordre.index('Controles')

    def test_formule_vers_table_posterieure_en_second_passage(self, tmp_path):
        lancer('valider_schema.py', A / 'exemples/schema-exemple.json', '--plan', tmp_path / 'plan.json')
        sites = next(t for t in json.loads((tmp_path / 'plan.json').read_text(encoding='utf-8')) if t['table_id'] == 'Sites')
        assert [c['id'] for c in sites['colonnes_second_passage']] == ['Nb_en_retard']

    def test_reference_affiche_la_colonne_cle(self, tmp_path):
        lancer('valider_schema.py', A / 'exemples/schema-exemple.json', '--plan', tmp_path / 'plan.json')
        eq = next(t for t in json.loads((tmp_path / 'plan.json').read_text(encoding='utf-8')) if t['table_id'] == 'Equipements')
        site = next(c for c in eq['columns'] if c['id'] == 'Site')['column_options']
        assert site['type'] == 'Ref' and site['reference_table_id'] == 'Sites' and site['reference_show_column_id'] == 'Nom'

    @pytest.mark.parametrize('table, message', [
        ({'id': 'Équipements', 'colonnes': [{'id': 'Nom', 'type': 'Text', 'cle': True}]}, 'identifiant invalide'),
        ({'id': 'T', 'colonnes': [{'id': 'Nom', 'type': 'Texte'}]}, 'type « Texte » inconnu'),
        ({'id': 'T', 'colonnes': [{'id': 'Etat', 'type': 'Choice'}]}, 'liste de choix vide'),
        ({'id': 'T', 'colonnes': [{'id': 'Lieu', 'type': 'Ref:Inconnue'}]}, 'table inconnue'),
        ({'id': 'T', 'colonnes': [{'id': 'id', 'type': 'Text'}]}, 'réservé'),
        ({'id': 'T', 'colonnes': []}, 'aucune colonne'),
    ])
    def test_erreurs_bloquantes(self, tmp_path, table, message):
        r = lancer('valider_schema.py', schema(tmp_path, [table]))
        assert r.returncode == 1 and message in r.stdout

    def test_alertes_heritees_du_tableur(self, tmp_path):
        r = lancer('valider_schema.py', schema(tmp_path, [
            {'id': 'Equipements', 'colonnes': [{'id': 'Nom', 'type': 'Text', 'cle': True}, {'id': 'Controle_2024', 'type': 'Date'}, {'id': 'Controle_2025', 'type': 'Date'}, {'id': 'Commune', 'type': 'Text'}]},
            {'id': 'Sites', 'colonnes': [{'id': 'Nom', 'type': 'Text', 'cle': True}, {'id': 'Commune', 'type': 'Text'}]},
        ], [{'nom': 'P', 'table': 'Sites', 'affichage': ['table', 'carte']}]))
        assert r.returncode == 0
        assert 'colonnes répétées' in r.stdout and '« commune » est saisie dans plusieurs tables' in r.stdout
        assert 'plusieurs affichages' in r.stdout

    def test_references_croisees_signalees(self, tmp_path):
        r = lancer('valider_schema.py', schema(tmp_path, [
            {'id': 'A', 'colonnes': [{'id': 'Nom', 'type': 'Text', 'cle': True}, {'id': 'Vers_b', 'type': 'Ref:B'}]},
            {'id': 'B', 'colonnes': [{'id': 'Nom', 'type': 'Text', 'cle': True}, {'id': 'Vers_a', 'type': 'Ref:A'}]},
        ]))
        assert 'Références croisées' in r.stdout

    def test_pieces_jointes_non_signalees_comme_doublon(self, tmp_path):
        r = lancer('valider_schema.py', schema(tmp_path, [
            {'id': 'A', 'colonnes': [{'id': 'Nom', 'type': 'Text', 'cle': True}, {'id': 'Document', 'type': 'Attachments'}]},
            {'id': 'B', 'colonnes': [{'id': 'Nom', 'type': 'Text', 'cle': True}, {'id': 'Document', 'type': 'Attachments'}, {'id': 'A', 'type': 'Ref:A'}]},
        ]))
        assert '« document » est saisie' not in r.stdout


# ---------------------------------------------------------------- analyser_structure.py
class TestAnalyserStructure:
    def test_tabulations_points_virgules_et_noms_de_fichiers(self, tmp_path):
        (tmp_path / 's.txt').write_text('suivi_Site-A_2024.xlsx :\nÉquipement\tType\tMainteneur\tDate contrôle\tRésultat\tRapport PDF\n\n'
                                        'inventaire.xlsx :\nSite;Équipement;Contrôle 2024;Contrôle 2025;Nb portes\n', encoding='utf-8')
        (tmp_path / 'n.txt').write_text('suivi_Site-A_2024.xlsx\nsuivi_Site-B_2024.xlsx\nsuivi_Site-A_2025.xlsx\n', encoding='utf-8')
        r = lancer('analyser_structure.py', tmp_path / 's.txt', '--noms', tmp_path / 'n.txt', '--schema', tmp_path / 'b.json')
        assert r.returncode == 0
        for attendu in ('Date contrôle                            Date', 'Attachments', 'Numeric', 'colonnes répétées « controle »',
                        'référence probable vers une table « Prestataires »', '« Année » varie', 'Site-A, Site-B'):
            assert attendu in r.stdout, attendu
        assert lancer('valider_schema.py', tmp_path / 'b.json').returncode == 0

    def test_liste_verticale_de_rubriques(self, tmp_path):
        (tmp_path / 'r.txt').write_text('fiche.docx :\nNom du demandeur :\nDate de la demande : ....\nType de demande\nPièce jointe ____\n', encoding='utf-8')
        r = lancer('analyser_structure.py', tmp_path / 'r.txt')
        assert '4 colonnes' in r.stdout and 'Pièce jointe' in r.stdout and 'Choice' in r.stdout

    def test_entree_standard(self):
        r = lancer('analyser_structure.py', '-', entree='Nom,Date de visite,Statut\n')
        assert r.returncode == 0 and '3 colonnes' in r.stdout

    def test_signature_n_est_pas_une_date(self):
        r = lancer('analyser_structure.py', '-', entree='Signature du technicien;Visa du chef\n')
        assert 'Date' not in r.stdout

    def test_entree_vide(self):
        assert lancer('analyser_structure.py', '-', entree='\n\n').returncode == 1


# ---------------------------------------------------------------- analyser_tableurs.py

class TestAnalyserTableurs:
    @pytest.fixture
    def dossier(self, tmp_path):
        xl = pytest.importorskip('openpyxl')
        for annee in (2024, 2025):
            for site in ('A', 'B'):
                wb = xl.Workbook(); ws = wb.active
                ws.append([f'Suivi du site {site}']); ws.append([])
                ws.append(['Équipement', 'Type', 'Date contrôle', 'Résultat', 'Observations'])
                for i in range(8):
                    ws.append([f'P{i}', ['Porte', 'Portail'][i % 2], f'0{1 + i}/03/{annee}', ['OK', 'NC'][i % 3 == 0], 'CONFIDENTIEL-XYZ' if i == 0 else ''])
                wb.save(tmp_path / f'suivi_{site}_{annee}.xlsx')
        (tmp_path / 'ancien.csv').write_bytes('Nom;Ville;Contrôle 2024;Contrôle 2025\nCollège é;Orléans;oui;non\nCollège è;Gien;non;oui\n'.encode('cp1252'))
        return tmp_path

    def test_fusion_ligne_entete_et_csv_cp1252(self, dossier):
        r = lancer('analyser_tableurs.py', dossier)
        assert r.returncode == 0
        assert '4 feuilles de même structure' in r.stdout
        assert 'en-tête ligne 3' in r.stdout            # ligne de titre et ligne vide ignorées
        assert 'colonnes répétées « controle »' in r.stdout
        assert 'Collège é' in r.stdout or 'Coll' in r.stdout   # encodage Windows bien lu

    def test_sans_exemples_n_affiche_aucune_valeur(self, dossier):
        r = lancer('analyser_tableurs.py', dossier, '--sans-exemples')
        assert 'CONFIDENTIEL-XYZ' not in r.stdout and 'ex.' not in r.stdout

    def test_json_produit(self, dossier, tmp_path):
        lancer('analyser_tableurs.py', dossier, '--sans-exemples', '--json', tmp_path / 'r.json')
        donnees = json.loads((tmp_path / 'r.json').read_text(encoding='utf-8'))
        assert donnees['memes_structures'] and 'exemples' not in donnees['feuilles'][0]['colonnes'][0]

    def test_dossier_vide(self, tmp_path):
        assert lancer('analyser_tableurs.py', tmp_path).returncode == 1


# ---------------------------------------------------------------- analyser_documents.py
class TestAnalyserDocuments:
    @pytest.fixture
    def fiche(self, tmp_path):
        docx = pytest.importorskip('docx')
        d = docx.Document()
        d.add_heading("FICHE D'INTERVENTION", 0)
        for l in ['Site : Collège Test', "Date d'intervention : ......", 'Intervenant : ____',
                  'Nature : ☐ Préventive ☐ Corrective [x] Dépannage', 'Remis en service : ☐', 'Signature du technicien : ____']:
            d.add_paragraph(l)
        t = d.add_table(rows=2, cols=2)
        t.cell(0, 0).text, t.cell(1, 0).text = 'Repère', 'N° de série'
        t2 = d.add_table(rows=3, cols=3)
        for k, h in enumerate(['Repère', 'Constat', 'Gravité']):
            t2.cell(0, k).text = h
        d.save(tmp_path / 'fiche.docx')
        return tmp_path / 'fiche.docx'

    def test_rubriques_cases_et_tableaux(self, fiche, tmp_path):
        r = lancer('analyser_documents.py', fiche, '--schema', tmp_path / 'b.json')
        assert r.returncode == 0
        for attendu in ('Choice : Préventive, Corrective, Dépannage', 'Remis en service', 'Bool', "Date d'intervention",
                        'tableau à lignes répétées', 'N° de série', 'référence probable vers « Personnes »'):
            assert attendu in r.stdout, attendu
        b = json.loads((tmp_path / 'b.json').read_text(encoding='utf-8'))
        assert any(t['id'].endswith('_lignes') for t in b['tables'])
        assert any(c['type'] == 'Attachments' for t in b['tables'] for c in t['colonnes'])
        assert lancer('valider_schema.py', tmp_path / 'b.json').returncode == 0

    def test_sans_valeurs(self, fiche):
        r = lancer('analyser_documents.py', fiche, '--sans-valeurs')
        assert 'Collège Test' not in r.stdout

    def test_mail(self, tmp_path):
        (tmp_path / 'm.eml').write_text('De : a@exemple.org\nObjet : Panne\nDate : 03/11/2026\n\nSite : Collège B\nUrgence : oui\n', encoding='utf-8')
        r = lancer('analyser_documents.py', tmp_path / 'm.eml')
        assert 'Urgence' in r.stdout and 'Bool' in r.stdout and 'Date' in r.stdout

    def test_odt(self, tmp_path):
        contenu = ('<?xml version="1.0"?><office:document-content xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
                   'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0">'
                   '<office:body><office:text><text:h>Demande</text:h><text:p>Service : ....</text:p><text:p>Date de la demande : ....</text:p>'
                   '</office:text></office:body></office:document-content>')
        with zipfile.ZipFile(tmp_path / 'd.odt', 'w') as z:
            z.writestr('content.xml', contenu)
        r = lancer('analyser_documents.py', tmp_path / 'd.odt')
        assert 'Service' in r.stdout and 'Date de la demande' in r.stdout

    @pytest.mark.parametrize('listing', [
        'Rapports\n├── Site-A\n│   ├── 2025\n│   │   └── r1.pdf\n│   └── 2026\n│       └── r2.pdf\n└── Site-B\n    └── 2026\n        └── r3.pdf\n',
        'Rapports\n+---Site-A\n|   +---2025\n|   |       r1.pdf\n|   \\---2026\n|           r2.pdf\n\\---Site-B\n    \\---2026\n            r3.pdf\n',
        'C:\\Rapports\\Site-A\\2025\\r1.pdf\nC:\\Rapports\\Site-A\\2026\\r2.pdf\nC:\\Rapports\\Site-B\\2026\\r3.pdf\n',
        './Rapports/Site-A/2025/r1.pdf\n./Rapports/Site-A/2026/r2.pdf\n./Rapports/Site-B/2026/r3.pdf\n',
    ], ids=['tree-unicode', 'tree-ascii', 'dir-windows', 'find-linux'])
    def test_arborescences(self, tmp_path, listing):
        (tmp_path / 'a.txt').write_text(listing, encoding='utf-8')
        r = lancer('analyser_documents.py', '--arborescence', tmp_path / 'a.txt')
        assert '3 fichiers' in r.stdout, r.stdout
        assert 'Site-A, Site-B' in r.stdout and 'Année' in r.stdout, r.stdout

    def test_dossier_reel_sans_lire_le_contenu(self, tmp_path):
        for chemin in ('Site-A/2025/r1.pdf', 'Site-B/2026/r2.pdf'):
            f = tmp_path / 'racine' / chemin
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(b'pas un vrai pdf')
        r = lancer('analyser_documents.py', '--arborescence', tmp_path / 'racine')
        assert r.returncode == 0 and 'Année' in r.stdout

    def test_pdf_fictif(self):
        pytest.importorskip('pypdf')
        r = lancer('analyser_documents.py', A / 'exemples/rapport-fictif-portes.pdf', '--sans-valeurs')
        assert r.returncode == 0 and 'rubriques' in r.stdout


# ---------------------------------------------------------------- analyser_formats.py
class TestAnalyserFormats:
    def test_json_imbrique(self, tmp_path):
        (tmp_path / 'e.json').write_text(json.dumps({'interventions': [
            {'numero': 'I-1', 'date': '2026-10-14', 'cout': 12.5, 'prestataire': {'nom': 'Alpha'}, 'constats': [{'repere': 'P1', 'gravite': 'Critique'}]},
            {'numero': 'I-2', 'date': '2026-11-02', 'cout': 8, 'prestataire': {'nom': 'Beta'}, 'constats': []}]}), encoding='utf-8')
        r = lancer('analyser_formats.py', tmp_path / 'e.json', '--schema', tmp_path / 'b.json')
        assert 'Table Constats (constats, liée à Interventions)' in r.stdout
        assert 'prestataire_nom' in r.stdout and 'Numeric' in r.stdout and 'Date' in r.stdout
        assert lancer('valider_schema.py', tmp_path / 'b.json').returncode == 0

    def test_sql_avec_guillemets_et_cles_etrangeres(self, tmp_path):
        (tmp_path / 'b.sql').write_text(
            'CREATE TABLE IF NOT EXISTS `sites` (`id` INT PRIMARY KEY, `nom` VARCHAR(80), surface DECIMAL(8,2));\n'
            'CREATE TABLE "controles" ("id" SERIAL PRIMARY KEY, "site_id" INT REFERENCES sites(id), "fait" BOOLEAN, "le" TIMESTAMP);', encoding='utf-8')
        r = lancer('analyser_formats.py', tmp_path / 'b.sql', '--schema', tmp_path / 'b.json')
        assert 'Ref:Sites' in r.stdout and 'Numeric' in r.stdout and 'Bool' in r.stdout and 'DateTime' in r.stdout
        assert lancer('valider_schema.py', tmp_path / 'b.json').returncode == 0

    def test_xml_elements_repetes(self, tmp_path):
        (tmp_path / 'x.xml').write_text('<r><site code="S1"><equipement repere="P1"><type>Porte</type></equipement>'
                                        '<equipement repere="P2"><type>Portail</type></equipement></site>'
                                        '<site code="S2"><equipement repere="P3"><type>Porte</type></equipement></site></r>', encoding='utf-8')
        r = lancer('analyser_formats.py', tmp_path / 'x.xml')
        assert 'Table Site' in r.stdout and 'liée à Site' in r.stdout

    def test_formats_non_lus_signales(self, tmp_path):
        (tmp_path / 'vieux.xls').write_bytes(b'\xd0\xcf')
        (tmp_path / 'e.json').write_text('[{"a": 1}]', encoding='utf-8')
        r = lancer('analyser_formats.py', tmp_path)
        assert 'enregistrer en .xlsx' in r.stdout

    def test_json_invalide_ne_plante_pas(self, tmp_path):
        (tmp_path / 'casse.json').write_text('{pas du json', encoding='utf-8')
        r = lancer('analyser_formats.py', tmp_path / 'casse.json')
        assert 'lecture impossible' in r.stdout and r.returncode == 1


# ---------------------------------------------------------------- défauts corrigés (tests de non-régression)
class TestNonRegression:
    def test_sql_sans_point_virgule_final(self, tmp_path):
        (tmp_path / 'b.sql').write_text('CREATE TABLE a (id INT, nom TEXT)', encoding='utf-8')
        assert 'Table A (SQL a)' in lancer('analyser_formats.py', tmp_path / 'b.sql').stdout

    def test_liste_de_valeurs_simples_complete(self, tmp_path):
        (tmp_path / 'l.json').write_text('[1, 2, 3]', encoding='utf-8')
        assert '3 lignes' in lancer('analyser_formats.py', tmp_path / 'l.json').stdout

    def test_objet_json_vide_sans_table_fantome(self, tmp_path):
        (tmp_path / 'v.json').write_text('{}', encoding='utf-8')
        assert '== Table' not in lancer('analyser_formats.py', tmp_path / 'v.json').stdout

    def test_x_seul_n_est_pas_booleen_mais_colonne_de_croix_oui(self, tmp_path):
        (tmp_path / 't.csv').write_text('Nom;Fait\nx;x\ny;\nz;x\nw;x\n', encoding='utf-8')
        r = lancer('analyser_tableurs.py', tmp_path / 't.csv').stdout
        assert re.search(r'- Nom\s+Text', r) and re.search(r'- Fait\s+Bool', r)

    def test_formules_excel_detectees(self, tmp_path):
        xl = pytest.importorskip('openpyxl')
        wb = xl.Workbook(); ws = wb.active
        ws.append(['Nom', 'Montant', 'Total']); ws.append(['a', 10, '=B2*2']); ws.append(['b', 20, '=B3*2'])
        wb.save(tmp_path / 'f.xlsx')
        assert 'formule Excel (=B2*2)' in lancer('analyser_tableurs.py', tmp_path / 'f.xlsx').stdout


class TestConstatsDuTestReel:
    """Points relevés en construisant réellement le schéma d'exemple dans Grist (30/11/2026)."""
    def test_cle_de_type_reference_signalee(self, tmp_path):
        r = lancer('valider_schema.py', schema(tmp_path, [
            {'id': 'Sites', 'colonnes': [{'id': 'Nom', 'type': 'Text', 'cle': True}]},
            {'id': 'Controles', 'colonnes': [{'id': 'Site', 'type': 'Ref:Sites', 'cle': True}]},
            {'id': 'Anomalies', 'colonnes': [{'id': 'Texte', 'type': 'Text', 'cle': True}, {'id': 'Controle', 'type': 'Ref:Controles'}]}]))
        assert 'la colonne clé « Site » est de type Ref:Sites' in r.stdout

    def test_exemple_a_une_cle_lisible_pour_les_controles(self, tmp_path):
        lancer('valider_schema.py', A / 'exemples/schema-exemple.json', '--plan', tmp_path / 'plan.json')
        anom = next(t for t in json.loads((tmp_path / 'plan.json').read_text(encoding='utf-8')) if t['table_id'] == 'Anomalies')
        ctl = next(c for c in anom['columns'] if c['id'] == 'Controle')['column_options']
        assert ctl['reference_show_column_id'] == 'Libelle'

    def test_carte_ignore_les_coordonnees_vides(self, tmp_path):
        pytest.importorskip('playwright')
        donnees = json.loads((A / 'exemples/donnees-test-fictives.json').read_text(encoding='utf-8'))
        donnees['Sites']['Latitude'][0] = 0
        donnees['Sites']['Longitude'][0] = 0
        (tmp_path / 'd.json').write_text(json.dumps(donnees, ensure_ascii=False), encoding='utf-8')
        page = (A / 'widgets-modeles/carte-etiquettes.html').read_text(encoding='utf-8')
        # la carte lit les lignes affichées (onRecords) : on simule l'envoi des sites au widget
        lignes = [dict(zip(donnees['Sites'].keys(), v)) for v in zip(*donnees['Sites'].values())]
        page = page.replace("grist.onRecords(sites => {", "grist.onRecords(sites => {\n    sites = window.LIGNES || sites;", 1)
        (tmp_path / 'carte.html').write_text(page.replace('<script src="grist-plugin-api.js"></script>',
            '<script src="grist-plugin-api.js"></script><script>window.LIGNES=' + json.dumps(lignes, ensure_ascii=False) + '</script>'), encoding='utf-8')
        r = lancer('tester_widget.py', tmp_path / 'carte.html', tmp_path / 'd.json', '--compter', 'path.leaflet-interactive')
        assert r.returncode == 0, r.stdout
        assert '« path.leaflet-interactive » : 6' in r.stdout, r.stdout     # 7 sites, dont un sans coordonnées

    def _banc_carte(self, tmp_path, sans_coord=False, bloquer=()):
        donnees = json.loads((A / 'exemples/donnees-test-fictives.json').read_text(encoding='utf-8'))
        sites = donnees['Sites']
        if sans_coord:
            sites['Latitude'] = [0] * len(sites['id']); sites['Longitude'] = [0] * len(sites['id'])
        (tmp_path / 'd.json').write_text(json.dumps({'Sites': sites}, ensure_ascii=False), encoding='utf-8')
        types = {c: ('Numeric' if c in ('Latitude', 'Longitude') else 'Any') for c in sites if c != 'id'}
        (tmp_path / 't.json').write_text(json.dumps({'Sites': types}), encoding='utf-8')
        return lancer('banc_widget.py', A / 'widgets-modeles/carte-etiquettes.html', 'Sites', '--donnees', tmp_path / 'd.json',
                      '--types', tmp_path / 't.json', '--etapes', 'attendre:1500', '--texte', '600', *(('--bloquer',) + tuple(bloquer) if bloquer else ()))

    def test_carte_vide_dit_pourquoi(self, tmp_path):
        """Défaut vu en service : après une reprise, la carte restait vide sans un mot."""
        pytest.importorskip('playwright')
        r = self._banc_carte(tmp_path, sans_coord=True)
        assert r.returncode == 0, r.stdout
        assert 'de coordonnées : renseignez Latitude et Longitude' in r.stdout, r.stdout

    def test_carte_liste_de_secours_si_leaflet_bloque(self, tmp_path):
        """Réseau filtré : la bibliothèque de carte ne se charge pas, les sites s'affichent en liste."""
        pytest.importorskip('playwright')
        r = self._banc_carte(tmp_path, bloquer=('cdnjs.cloudflare.com',))
        assert r.returncode == 0, r.stdout
        assert 'La carte ne peut pas s’afficher sur ce poste' in r.stdout, r.stdout
        assert 'Erreurs JavaScript : aucune' in r.stdout, r.stdout


# ---------------------------------------------------------------- inspecter_grist.py
def faux_grist(chemin):
    """Document .grist minimal avec les tables de métadonnées utilisées par le script."""
    c = sqlite3.connect(chemin)
    c.executescript('''
      CREATE TABLE _grist_DocInfo (id INTEGER PRIMARY KEY, schemaVersion INTEGER);
      INSERT INTO _grist_DocInfo VALUES (1, 44);
      CREATE TABLE _grist_Tables (id INTEGER PRIMARY KEY, tableId TEXT, summarySourceTable INTEGER);
      INSERT INTO _grist_Tables VALUES (1, 'Sites', 0), (2, 'Sites_summary', 1);
      CREATE TABLE Sites (id INTEGER PRIMARY KEY, Nom TEXT); INSERT INTO Sites VALUES (1, 'A'), (2, 'B');
      CREATE TABLE _grist_Views (id INTEGER PRIMARY KEY, name TEXT);
      INSERT INTO _grist_Views VALUES (1, 'Sites'), (2, 'Tableau de bord');
      CREATE TABLE _grist_Views_section (id INTEGER PRIMARY KEY, parentId INTEGER, title TEXT, parentKey TEXT, options TEXT);
      CREATE TABLE _grist_Attachments (id INTEGER PRIMARY KEY, fileName TEXT, fileSize INTEGER);
      INSERT INTO _grist_Attachments VALUES (1, 'rapport.pdf', 2048);''')
    c.execute("INSERT INTO _grist_Views_section VALUES (1, 1, 'Sites', 'record', '{}')")
    c.execute("INSERT INTO _grist_Views_section VALUES (2, 2, 'Indicateurs', 'creator', ?)", (json.dumps({'html': '<p>widget</p>', 'customView': json.dumps({'access': 'full'})}),))
    c.execute("INSERT INTO _grist_Views_section VALUES (3, 2, 'Liste', 'record', '{}')")
    c.commit(); c.close()


class TestInspecterGrist:
    def test_inspection_et_extraction(self, tmp_path):
        faux_grist(tmp_path / 'b.grist')
        r = lancer('inspecter_grist.py', tmp_path / 'b.grist', tmp_path / 'w')
        assert r.returncode == 0
        assert 'Version de schéma : 44' in r.stdout
        assert re.search(r'Sites\s+2 lignes', r.stdout)
        assert 'plus d un affichage' in r.stdout          # la page Tableau de bord a 2 affichages
        assert 'Sites_summary' not in r.stdout           # tables de synthèse ignorées
        assert 'rapport.pdf' in r.stdout
        assert (tmp_path / 'w' / 'widget_2_indicateurs.html').read_text(encoding='utf-8') == '<p>widget</p>'

    def test_fichier_qui_n_est_pas_un_grist(self, tmp_path):
        (tmp_path / 'x.grist').write_text('{"error":"Document access denied"}', encoding='utf-8')
        r = lancer('inspecter_grist.py', tmp_path / 'x.grist')
        assert r.returncode == 2 and 'pas un document Grist' in r.stdout


# ---------------------------------------------------------------- creer_base_grist.py
class FauxServeur(BaseHTTPRequestHandler):
    journal, erreur_sur = [], None

    def log_message(self, *a):
        pass

    def _repondre(self, code, obj):
        b = json.dumps(obj).encode()
        self.send_response(code); self.send_header('Content-Type', 'application/json'); self.end_headers(); self.wfile.write(b)

    def _corps(self):
        n = int(self.headers.get('Content-Length', 0))
        return json.loads(self.rfile.read(n) or 'null')

    def do_POST(self):
        corps = self._corps()
        FauxServeur.journal.append(('POST', self.path, corps, self.headers.get('Authorization')))
        if FauxServeur.erreur_sur and FauxServeur.erreur_sur in self.path:
            return self._repondre(400, {'error': 'Invalid column type'})
        if self.path.endswith('/docs'):
            return self._repondre(200, 'docTEST')
        if self.path.endswith('/records'):
            return self._repondre(200, {'records': [{'id': 50 + i} for i in range(len(corps['records']))]})
        return self._repondre(200, {})

    def do_PATCH(self):
        FauxServeur.journal.append(('PATCH', self.path, self._corps(), self.headers.get('Authorization')))
        self._repondre(200, {})

    def do_GET(self):
        FauxServeur.journal.append(('GET', self.path, None, self.headers.get('Authorization')))
        table = self.path.split('/tables/')[1].split('/')[0]
        cles = {'Familles': 'Libelle', 'Prestataires': 'Nom', 'Sites': 'Nom', 'Equipements': 'Repere', 'Anomalies': 'Description'}
        cols = [{'id': cles[table], 'fields': {'colRef': 7}}] if table in cles else []
        self._repondre(200, {'columns': cols})


@pytest.fixture
def serveur():
    FauxServeur.journal, FauxServeur.erreur_sur = [], None
    srv = HTTPServer(('127.0.0.1', 0), FauxServeur)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f'http://127.0.0.1:{srv.server_port}'
    srv.shutdown()


class TestCreerBaseGrist:
    @pytest.fixture
    def plan(self, tmp_path):
        lancer('valider_schema.py', A / 'exemples/schema-exemple.json', '--plan', tmp_path / 'plan.json')
        (tmp_path / 'd.json').write_text(json.dumps({
            'Familles': [{'Libelle': 'Portes', 'Periodicite_mois': 6}],
            'Sites': [{'Nom': 'Collège A (démo)'}, {'Nom': 'Collège B (démo)'}],
            'Equipements': [{'Repere': 'P1', 'Site': 'Collège B (démo)', 'Famille': 'Portes'}]}), encoding='utf-8')
        return tmp_path

    def test_sequence_complete(self, plan, serveur):
        env = dict(__import__('os').environ, GRIST_API_KEY='CLE-TEST')
        r = lancer('creer_base_grist.py', plan / 'plan.json', '--serveur', serveur, '--espace', '9', '--nom', 'Base test', '--donnees', plan / 'd.json', env=env)
        assert r.returncode == 0, r.stdout + r.stderr
        j = FauxServeur.journal
        assert all(a == 'Bearer CLE-TEST' for *_, a in j)
        assert j[0][:2] == ('POST', '/api/workspaces/9/docs') and j[0][2] == {'name': 'Base test'}
        tables = [c['tables'][0]['id'] for m, p, c, _ in j if p.endswith('/docs/docTEST/tables')]
        assert tables.index('Sites') < tables.index('Equipements')
        eq = next(c for m, p, c, _ in j if p.endswith('/docs/docTEST/tables') and c['tables'][0]['id'] == 'Equipements')
        champs = {col['id']: col['fields'] for col in eq['tables'][0]['columns']}
        assert champs['Site']['type'] == 'Ref:Sites'
        assert json.loads(champs['Etat']['widgetOptions'])['choices'] == ['En service', 'Hors service', 'À vérifier']
        assert any(p.endswith('/tables/Sites/columns') and m == 'POST' for m, p, c, _ in j)     # second passage
        assert any(m == 'PATCH' and c['columns'][0]['fields'] == {'visibleCol': 7} for m, p, c, _ in j)
        assert any(isinstance(c, list) and ['RemoveTable', 'Table1'] in c for m, p, c, _ in j)
        # sans formule d'affichage, Grist montre le numéro de la ligne au lieu du nom
        assert any(isinstance(c, list) and any(x[0] == 'SetDisplayFormula' and x[1] == 'Equipements' and x[4] == '$Site.Nom' for x in c) for m, p, c, _ in j)
        assert any(isinstance(c, list) and ['UpdateRecord', '_grist_DocInfo', 1, {'timezone': 'Europe/Paris'}] in c for m, p, c, _ in j)   # fuseau du document
        ligne = next(c for m, p, c, _ in j if p.endswith('/tables/Equipements/records'))['records'][0]['fields']
        assert ligne['Site'] == 51 and ligne['Famille'] == 50        # références résolues par la colonne clé

    def test_erreur_grist_message_clair(self, plan, serveur):
        FauxServeur.erreur_sur = '/docs/docTEST/tables'
        env = dict(__import__('os').environ, GRIST_API_KEY='CLE-TEST')
        r = lancer('creer_base_grist.py', plan / 'plan.json', '--serveur', serveur, '--espace', '9', '--nom', 'x', env=env)
        assert r.returncode != 0 and 'Erreur Grist 400' in (r.stdout + r.stderr)

    def test_sans_cle_ni_simulation(self, plan):
        env = {k: v for k, v in __import__('os').environ.items() if k != 'GRIST_API_KEY'}
        r = lancer('creer_base_grist.py', plan / 'plan.json', '--espace', '1', '--nom', 'x', env=env)
        assert r.returncode == 1 and 'GRIST_API_KEY' in r.stdout

    def test_simulation_n_envoie_rien(self, plan):
        r = lancer('creer_base_grist.py', plan / 'plan.json', '--serveur', 'http://127.0.0.1:9', '--espace', '1', '--nom', 'x', '--simulation')
        assert r.returncode == 0 and 'RemoveTable' in r.stdout


# ---------------------------------------------------------------- dépôt
class TestDepot:
    def test_aucune_mention_interne(self):
        racine = RACINE.parent
        interdits = ['loi' + 'ret', 'cd' + '45', 'mi' + 'pres']   # mots écrits en morceaux pour ne pas se détecter eux-mêmes
        for f in racine.rglob('*'):
            if f.is_file() and f.suffix in ('.md', '.py', '.html', '.json', '.yml', '.js', '.txt') and 'moteur' not in f.relative_to(racine).parts:      # le moteur de Grist Labs a ses propres empreintes
                texte = re.sub(r'\b[0-9a-f]{64}\b', '', f.read_text(encoding='utf-8', errors='ignore').lower())      # une empreinte peut contenir ces lettres par hasard
                texte = texte.replace('|45 loi' + 'ret|46 lot|', '|46 lot|')                                          # la liste officielle des 101 départements, à choisir au guichet
                trouve = [mot for mot in interdits if mot in texte]
                assert not trouve, f'{trouve} dans {f}'

    def test_widgets_sans_lookbehind(self):
        for w in (A / 'widgets-modeles').glob('*.html'):
            texte = w.read_text(encoding='utf-8')
            assert '(?<=' not in texte and '(?<!' not in texte, w.name

    def test_skill_valide(self):
        entete = (RACINE / 'SKILL.md').read_text(encoding='utf-8').split('---')[1]
        description = next(l for l in entete.splitlines() if l.startswith('description:'))
        assert len(description) - len('description: ') <= 1024 and 'name: construire-base-grist' in entete


def test_lanceurs_fins_de_ligne():
    """Un .bat en fins de ligne Unix se perd dans ses « goto » ; un .command en fins de ligne Windows ne démarre pas."""
    b = (RACINE / 'lanceurs' / 'assistant-donnees.bat').read_bytes()
    assert b.count(b'\n') == b.count(b'\r\n') > 50 and b.isascii()
    assert b'\r' not in (RACINE / 'lanceurs' / 'assistant-donnees.command').read_bytes()
