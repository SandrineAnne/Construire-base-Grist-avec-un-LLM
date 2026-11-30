# SPDX-License-Identifier: EUPL-1.2
"""Tests de l'étape 7 (reprise des données réelles) : conversion de grilles, modèles d'import,
import par l'API contre un serveur Grist simulé, inspection de l'historique d'un .grist.
Toutes les données sont fictives et fabriquées par les tests."""
import csv
import datetime as dt
import json
import os
import pathlib
import sqlite3
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

openpyxl = pytest.importorskip('openpyxl')
RACINE = pathlib.Path(__file__).resolve().parent.parent / 'construire-base-grist'
SC = RACINE / 'scripts'


def lancer(*args, env=None):
    return subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True, env=env)


def lire(chemin):
    with open(chemin, encoding='utf-8-sig') as f:
        return list(csv.reader(f))


# ---------- grilles fictives ----------
def grille_demi_journees(chemin):
    wb = openpyxl.Workbook(); ws = wb.active
    ws['A12'] = 'Nom'; ws['B12'] = 'Service'
    d, c, cols = dt.date(2025, 12, 31), 3, {}
    while d <= dt.date(2026, 2, 28):
        ws.cell(10, c, d.day); ws.merge_cells(start_row=10, start_column=c, end_row=10, end_column=c + 1)
        ws.cell(12, c, 'm'); ws.cell(12, c + 1, 'a')
        if d.day == 1:
            ws.cell(9, c, {1: 'JANVIER', 2: 'FÉVRIER'}[d.month])
        cols[d] = c; c += 2; d += dt.timedelta(days=1)
    pers = [('Alpha Test', 'Équipe nord'), ('Bravo Test', 'équipe sud'), ('Charlie Test', 'Équipe nord')]
    for i, (n, s) in enumerate(pers):
        ws.cell(13 + i, 1, n); ws.cell(13 + i, 2, s)
    j = dt.date(2026, 1, 5)
    ws.cell(13, cols[j], 'C'); ws.cell(13, cols[j] + 1, 'C')                   # lundi : congé
    ws.cell(13, cols[dt.date(2026, 1, 1)], 'F')                                 # férié : ignoré
    ws.cell(14, cols[dt.date(2026, 1, 3)], 'C')                                 # samedi : ignoré
    ws.cell(14, cols[dt.date(2026, 1, 6)], 'TEL 12h'); ws.cell(14, cols[dt.date(2026, 1, 6)] + 1, 'TTEL')
    ws.cell(15, cols[dt.date(2026, 1, 7)], 'Note libre sur une personne')        # texte long non reconnu
    ws.cell(15, cols[dt.date(2026, 1, 8)], 'Ttel')
    ws.cell(16, 2, 'Équipe nord'); ws.cell(16, cols[dt.date(2026, 1, 9)], 'C')  # ligne sans nom
    wb.save(chemin)


def test_convertir_grille_diagnostic_n_ecrit_rien(tmp_path):
    x = tmp_path / 'g.xlsx'; grille_demi_journees(x)
    r = lancer(SC / 'convertir_grille.py', x, '--annee', '2026', '--diagnostic', '--sortie', tmp_path / 's')
    assert r.returncode == 0, r.stderr
    assert 'lecture des dates cohérente' in r.stdout
    assert not (tmp_path / 's').exists()


def test_convertir_grille_codes_casse_feries_week_end(tmp_path):
    x = tmp_path / 'g.xlsx'; grille_demi_journees(x)
    codes = tmp_path / 'codes.csv'; codes.write_text('Code;Libellé\nC;Congé\nTEL;tel\nTTEL;ttel\nTtel;perm\n', encoding='utf-8')
    r = lancer(SC / 'convertir_grille.py', x, '--annee', '2026', '--codes', codes, '--sortie', tmp_path / 's')
    assert r.returncode == 0, r.stderr
    ev = lire(tmp_path / 's' / 'Evenements.csv')
    assert ev[0] == ['Personne', 'Date', 'Matin', 'Après-midi', 'Précision']
    lignes = {(l[0], l[1]): l for l in ev[1:]}
    assert lignes[('Alpha Test', '2026-01-05')][2:4] == ['C', 'C']
    assert ('Alpha Test', '2026-01-01') not in lignes            # férié
    assert ('Bravo Test', '2026-01-03') not in lignes            # samedi
    assert lignes[('Bravo Test', '2026-01-06')][2:5] == ['TEL', 'TTEL', '12h']   # casse respectée
    assert lignes[('Charlie Test', '2026-01-08')][2] == 'Ttel'
    assert lignes[('Charlie Test', '2026-01-07')][2] == '' and 'Note libre' in lignes[('Charlie Test', '2026-01-07')][4]
    assert not any(l[1] < '2026-01-01' for l in ev[1:])          # 31/12/2025 hors de l'année demandée
    rap = (tmp_path / 's' / 'rapport.txt').read_text(encoding='utf-8')
    assert 'Alpha' not in rap and 'Note libre' not in rap        # rapport sans noms ni notes longues
    assert 'Lignes sans nom avec des jours : 1' in rap


def test_convertir_grille_un_code_par_jour_et_statut(tmp_path):
    wb = openpyxl.Workbook(); ws = wb.active
    ws['A3'] = 'Équipe'; ws['B3'] = 'Agent'
    d, c = dt.date(2027, 1, 1), 3
    while d <= dt.date(2027, 2, 28):
        if d.day == 1:
            ws.cell(1, c, ['', 'Janvier', 'Février'][d.month])
        ws.cell(2, c, d.day); d += dt.timedelta(days=1); c += 1
    ws['A4'] = 'Nord'; ws['B4'] = 'Delta Test'; ws.cell(4, 3 + 4, 'C')   # 5 janvier
    x = tmp_path / 'j.xlsx'; wb.save(x)
    r = lancer(SC / 'convertir_grille.py', x, '--annee', '2027', '--sortie', tmp_path / 's', '--col-statut', 'Statut', '--statut-passe', 'Fait')
    assert r.returncode == 0, r.stderr
    ev = lire(tmp_path / 's' / 'Evenements.csv')
    assert ev[0] == ['Personne', 'Date', 'Code', 'Précision', 'Statut'] and ev[1][:3] == ['Delta Test', '2027-01-05', 'C']


def test_feries_calcules():
    sys.path.insert(0, str(SC))
    import convertir_grille as g
    assert dt.date(2026, 4, 6) in g.feries_france(2026) and dt.date(2027, 5, 17) in g.feries_france(2027)
    assert len(g.feries_france(2030)) == 11


# ---------- un petit .grist fictif ----------
def faux_grist(chemin, historique=0):
    c = sqlite3.connect(chemin)
    c.executescript("""
    create table _grist_DocInfo(id integer primary key, docId text, peers text, basketId text, schemaVersion integer, timezone text, documentSettings text);
    insert into _grist_DocInfo values (1,'','','',44,'UTC','{"locale":"en-US"}');
    create table _grist_Tables(id integer primary key, tableId text, primaryViewId integer, summarySourceTable integer, onDemand integer, rawViewSectionRef integer, recordCardViewSectionRef integer);
    insert into _grist_Tables values (1,'Groupes',0,0,0,0,0),(2,'Personnes',0,0,0,0,0);
    create table _grist_Tables_column(id integer primary key, parentId integer, parentPos real, colId text, type text, widgetOptions text, isFormula integer, formula text, label text, description text, untieColIdFromLabel integer, summarySourceCol integer, displayCol integer, visibleCol integer, rules text, reverseCol integer, recalcWhen integer, recalcDeps text);
    insert into _grist_Tables_column values
      (1,1,1,'Nom','Text','',0,'','Groupe','',0,0,0,0,null,0,0,null),
      (2,2,1,'Nom','Text','',0,'','Nom','',0,0,0,0,null,0,0,null),
      (3,2,2,'Groupe','Ref:Groupes','',0,'','Groupe','',0,0,0,1,null,0,0,null),
      (4,2,3,'Etat','Choice','{"choices":["Actif","Parti"]}',0,'','État','',0,0,0,0,null,0,0,null),
      (5,2,4,'Initiale','Text','',1,'$Nom[:1]','Initiale','',0,0,0,0,null,0,0,null);
    create table Groupes(id integer primary key, Nom text);  insert into Groupes values (1,'Nord'),(2,'Sud');
    create table Personnes(id integer primary key, Nom text, Groupe integer, Etat text, Initiale text);
    create table _grist_Views(id integer primary key, name text, type text, layoutSpec text);
    create table _grist_Views_section(id integer primary key, tableRef integer, parentId integer, parentKey text, title text, options text);
    create table _gristsys_ActionHistory(id integer primary key, actionHash text, parentRef integer, actionNum integer, body blob);
    """)
    for i in range(historique):
        c.execute('insert into _gristsys_ActionHistory(actionHash, actionNum, body) values (?,?,?)', ('h', i, b'auteur@organisation.example x'))
    c.commit(); c.close()


def test_modeles_import(tmp_path):
    g = tmp_path / 'm.grist'; faux_grist(g)
    r = lancer(SC / 'modeles_import.py', g, tmp_path / 'mi')
    assert r.returncode == 0, r.stdout + r.stderr
    assert 'Groupes → Personnes' in r.stdout
    assert lire(tmp_path / 'mi' / 'modele_Personnes.csv')[0] == ['Nom', 'Groupe', 'État']       # formule exclue
    doc = (tmp_path / 'mi' / 'LISEZMOI-import.md').read_text(encoding='utf-8')
    assert 'Actif, Parti' in doc and 'référence à Groupes' in doc and 'Nord, Sud' in doc


def test_inspecter_signale_historique_et_adresses(tmp_path):
    g = tmp_path / 'h.grist'; faux_grist(g, historique=3)
    r = lancer(SC / 'inspecter_grist.py', g)
    out = r.stdout
    assert 'historique : 3 actions' in out and 'organisation.example' in out and 'Europe/Paris' in out


# ---------- serveur Grist simulé ----------
class Faux:
    def __init__(self):
        self.cols = {
            'Groupes': [{'id': 'Nom', 'fields': {'colRef': 1, 'label': 'Groupe', 'type': 'Text', 'isFormula': False, 'formula': ''}}],
            'Personnes': [{'id': 'Nom', 'fields': {'colRef': 2, 'label': 'Nom', 'type': 'Text', 'isFormula': False, 'formula': ''}},
                          {'id': 'Groupe', 'fields': {'colRef': 3, 'label': 'Groupe', 'type': 'Ref:Groupes', 'isFormula': False, 'formula': '', 'visibleCol': 1}},
                          {'id': 'Arrivee', 'fields': {'colRef': 4, 'label': 'Arrivée', 'type': 'Date', 'isFormula': False, 'formula': ''}},
                          {'id': 'Initiale', 'fields': {'colRef': 5, 'label': 'Initiale', 'type': 'Text', 'isFormula': True, 'formula': '$Nom[:1]'}}]}
        self.rows = {'Groupes': {1: {'Nom': 'Nord'}, 2: {'Nom': 'Sud'}}, 'Personnes': {1: {'Nom': 'Démo', 'Groupe': 1}}}


def serveur(etat):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def rep(self, code, obj):
            b = json.dumps(obj).encode(); self.send_response(code); self.send_header('Content-Type', 'application/json'); self.end_headers(); self.wfile.write(b)

        def chemin(self):
            return [p for p in self.path.split('?')[0].split('/') if p]

        def do_GET(self):
            if self.headers.get('Authorization') != 'Bearer k':
                return self.rep(401, {})
            p = self.chemin()
            if p[3:] == ['tables']:
                return self.rep(200, {'tables': [{'id': t} for t in etat.cols]})
            t = p[4]
            if p[5] == 'columns':
                return self.rep(200, {'columns': etat.cols[t]})
            return self.rep(200, {'records': [{'id': i, 'fields': f} for i, f in etat.rows[t].items()]})

        def do_POST(self):
            p = self.chemin(); body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
            if p[3:] == ['apply']:
                for a in body:
                    for i in a[2]:
                        etat.rows[a[1]].pop(i, None)
                return self.rep(200, {})
            t = p[4]; ids = []
            for r in body['records']:
                i = max(etat.rows[t] or [0]) + 1; etat.rows[t][i] = r['fields']; ids.append(i)
            return self.rep(200, {'records': [{'id': i} for i in ids]})
    s = HTTPServer(('127.0.0.1', 0), H)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


@pytest.fixture
def grist():
    etat = Faux(); s = serveur(etat)
    yield etat, f'http://127.0.0.1:{s.server_port}'
    s.shutdown()


def importer(url, *args):
    env = dict(os.environ, GRIST_API_KEY='k')
    return lancer(SC / 'importer_grist.py', '--serveur', url, '--doc', 'D', *args, env=env)


def test_import_controle_puis_ecrit(grist, tmp_path):
    etat, url = grist
    f = tmp_path / 'p.csv'; f.write_text('Nom;Groupe;Arrivée\nAlpha;nord;05/01/2026\nBravo;Sud;2026-02-01\n', encoding='utf-8')
    r = importer(url, '--import', f'{f}=Personnes', '--vider', '--simulation')
    assert r.returncode == 0 and 'rien n\'est écrit' in r.stdout and len(etat.rows['Personnes']) == 1
    r = importer(url, '--import', f'{f}=Personnes', '--vider', '--oui')
    assert r.returncode == 0, r.stdout + r.stderr
    assert '(contrôle OK)' in r.stdout and 'rapprochée' in r.stdout          # « nord » → « Nord »
    vals = sorted(etat.rows['Personnes'].values(), key=lambda x: x['Nom'])
    assert vals[0] == {'Nom': 'Alpha', 'Groupe': 1, 'Arrivee': 1767571200} and vals[1]['Groupe'] == 2


def test_import_refuse_sans_rien_ecrire(grist, tmp_path):
    etat, url = grist
    f = tmp_path / 'p.csv'; f.write_text('Nom,Groupe\nAlpha,Ouest\n', encoding='utf-8')
    r = importer(url, '--import', f'{f}=Personnes')
    assert r.returncode != 0 and 'absente de la table Groupes' in r.stdout and 'Ouest' not in r.stdout   # pas de valeurs sans --details
    assert len(etat.rows['Personnes']) == 1
    f.write_text('Nom,Initiale\nAlpha,A\n', encoding='utf-8')
    r = importer(url, '--import', f'{f}=Personnes')
    assert 'est une formule' in r.stdout and len(etat.rows['Personnes']) == 1


def test_import_cle_absente():
    r = lancer(SC / 'importer_grist.py', '--serveur', 'http://127.0.0.1:9', '--doc', 'D', '--import', 'x.csv=T', env={k: v for k, v in os.environ.items() if k != 'GRIST_API_KEY'})
    assert r.returncode != 0 and 'GRIST_API_KEY' in (r.stdout + r.stderr)
