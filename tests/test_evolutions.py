# SPDX-License-Identifier: EUPL-1.2
"""Tests de reporter_evolutions.py : reporter dans la base en service les évolutions faites sur une copie sans données.

Un faux Grist garde les données en mémoire et applique les actions comme Grist (colonne figée, formule
recopiée) : on vérifie que rien n'est supprimé, que la colonne de secours garde les valeurs, que le
contrôle voit une perte, et qu'aucune valeur des données n'apparaît dans les messages.
Toutes les données sont fictives.
"""
import json
import os
import pathlib
import sqlite3
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

S = pathlib.Path(__file__).resolve().parent.parent / 'construire-base-grist' / 'scripts'
META = """
create table _grist_DocInfo(id integer primary key, schemaVersion integer);
insert into _grist_DocInfo values (1, 44);
create table _grist_Tables(id integer primary key, tableId text, summarySourceTable integer);
create table _grist_Tables_column(id integer primary key, parentId integer, colId text, type text, widgetOptions text, isFormula integer,
  formula text, label text, description text, untieColIdFromLabel integer, visibleCol integer, rules text, recalcWhen integer, recalcDeps text);
create table _grist_Views(id integer primary key, name text);
create table _grist_Views_section(id integer primary key, parentId integer, tableRef integer, parentKey text, title text, options text);
create table _grist_ACLResources(id integer primary key, tableId text, colIds text);
create table _grist_ACLRules(id integer primary key, resource integer, permissionsText text, aclFormula text, userAttributes text);
insert into _grist_ACLResources values (1, '', '');
"""
CHOIX = ['Ascenseurs', 'Désenfumage', 'Extincteurs']


def colonne(c, i, t, col, typ, formule='', est_formule=0, label=None, wo='', visible=0):
    c.execute('insert into _grist_Tables_column values (?,?,?,?,?,?,?,?,?,0,?,null,0,null)',
              (i, t, col, typ, wo, est_formule, formule, label or col, '', visible))


def fabriquer(chemin, copie=False, renommer=True):
    c = sqlite3.connect(chemin)
    c.executescript(META)
    c.execute("insert into _grist_Tables values (1,'Sites',0),(2,'Equipements',0)")
    colonne(c, 1, 1, 'Nom', 'Text')
    colonne(c, 2, 1, 'Ville' if copie and renommer else 'Commune', 'Text')                       # renommée dans la copie
    colonne(c, 4, 2, 'Site', 'Ref:Sites', visible=1)
    colonne(c, 5, 2, 'Repere', 'Text', label='Repère terrain' if copie else 'Repère')
    colonne(c, 6, 2, 'Famille', 'Choice', wo=json.dumps({'choices': CHOIX + (['Portes'] if copie else ['Ajoutée sur place'])}))
    colonne(c, 7, 2, 'Cout', 'Numeric', '$Nombre * 10' if copie else '', 1 if copie else 0)   # saisie → calculée
    colonne(c, 8, 2, 'Nombre', 'Int')
    colonne(c, 9, 2, 'Age', 'Numeric', 'YEAR(TODAY()) - 2000' if copie else '1', 1)
    if copie:
        colonne(c, 10, 2, 'Echeance', 'Date')
        colonne(c, 11, 2, 'Contact', 'Text', '"maintenance@exemple.fr"', 1)
        c.execute("insert into _grist_Tables values (3,'Controles',0)")
        colonne(c, 20, 3, 'Equipement', 'Ref:Equipements', visible=5)
        colonne(c, 21, 3, 'Date_controle', 'Date', label='Date du contrôle')
        colonne(c, 22, 3, 'Site', 'Any', '$Equipement.Site', 1)
        c.execute("insert into _grist_ACLResources values (2, 'Controles', '*')")
        c.execute("insert into _grist_ACLRules values (1, 2, '-D', 'user.Email != \"chef@exemple.fr\"', '')")
    else:
        colonne(c, 3, 1, 'Notes', 'Text')                                              # ajoutée dans la base seulement
    c.execute("insert into _grist_Views values (1, 'Équipements')" + (", (2, 'Contrôles')" if copie else ''))
    opt = lambda html, acces: json.dumps({'html': html, 'customView': json.dumps({'access': acces})})
    c.execute("insert into _grist_Views_section values (10, 1, 2, 'creator', 'Fiche équipement', ?)", (opt('<p>v2</p>' if copie else '<p>v1</p>', 'read table'),))
    c.execute("insert into _grist_Views_section values (11, 1, 2, 'record', '', '')")
    if copie:
        c.execute("insert into _grist_Views_section values (12, 2, 3, 'creator', 'Tableau des contrôles', ?)", (opt('<p>controles</p>', 'full'),))
    c.execute(f"create table Sites(id integer primary key, Nom text, {'Ville' if copie and renommer else 'Commune'} text" + ('' if copie else ', Notes text') + ')')
    c.execute('create table Equipements(id integer primary key, Site integer, Repere text, Famille text, Cout numeric, Nombre integer, Age numeric'
              + (', Echeance numeric, Contact text' if copie else '') + ')')
    if copie:
        c.execute('create table Controles(id integer primary key, Equipement integer, Date_controle numeric, Site integer)')
        c.execute("insert into Sites values (1, 'Site fictif A', 'Ville-Test')")
    else:
        c.executemany('insert into Sites values (?,?,?,?)', [(1, 'Gymnase Imaginaire', 'Bourg-Fictif', 'Clé chez le gardien'), (2, 'Collège Inventé', 'Ville-Fictive', '')])
        c.executemany('insert into Equipements values (?,?,?,?,?,?,?)', [(1, 1, 'P 12', 'Ascenseurs', 1234.5, 2, 1), (2, 2, 'EXT 7', 'Ajoutée sur place', 300, 1, 1),
                                                                         (3, 2, 'D 3', 'Désenfumage', None, 4, 1)])
    c.commit()
    c.close()


class FauxGrist(BaseHTTPRequestHandler):
    """Grist simulé : tables, colonnes et lignes en mémoire ; journal des actions reçues."""
    etat = {}

    def log_message(self, *a):
        pass

    def _repondre(self, code, corps, brut=False):
        b = corps if brut else json.dumps(corps).encode()
        self.send_response(code)
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        e = FauxGrist.etat
        if '/download' in self.path:
            return self._repondre(403, {'error': 'droits insuffisants'}) if e.get('refuser') else self._repondre(200, e['fichier'].read_bytes(), brut=True)
        t = self.path.split('/tables/')[1].split('/')[0]
        if '/columns' in self.path:
            return self._repondre(200, {'columns': [{'id': k, 'fields': {'colRef': v['ref']}} for k, v in e['cols'][t].items()]})
        self._repondre(200, {'records': [{'id': i, 'fields': dict(l)} for i, l in sorted(e['lignes'][t].items())]})

    def do_POST(self):
        e = FauxGrist.etat
        actions = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        e['journal'].extend(actions)
        for a in actions:
            nom, t = a[0], a[1]
            if nom == 'AddTable':
                e['cols'][t] = {}
                e['lignes'][t] = {}
                for c in a[2]:
                    self._ajouter(t, c['id'], c)
            elif nom == 'AddColumn':
                self._ajouter(t, a[2], a[3])
            elif nom == 'ModifyColumn':
                col = e['cols'][t][a[2]]
                if a[3].get('isFormula') is False:
                    col['formule'] = False                                   # figée : valeurs gardées
                col.update({k: v for k, v in a[3].items() if k != 'isFormula'})
                if a[3].get('isFormula'):
                    col['formule'] = True
                    self._calculer(t, a[2])
            elif nom not in ('SetDisplayFormula', 'UpdateRecord'):
                return self._repondre(400, {'error': f'action inconnue {nom}'})
        self._repondre(200, {'retValues': [None] * len(actions)})

    def _ajouter(self, t, col, info):
        e = FauxGrist.etat
        e['ref'] += 1
        e['cols'][t][col] = dict(info, ref=e['ref'], formule=bool(info.get('isFormula')))
        self._calculer(t, col)

    def _calculer(self, t, col):
        e = FauxGrist.etat
        c = e['cols'][t][col]
        f = c.get('formula') or ''
        for l in e['lignes'][t].values():
            if c['formule']:
                l[col] = l.get(f[1:]) if f.startswith('$') and f[1:].isidentifier() else None
            else:
                l.setdefault(col, None)


@pytest.fixture
def grist(tmp_path):
    base = tmp_path / 'base.grist'
    fabriquer(base)
    c = sqlite3.connect(base)
    etat = {'fichier': base, 'journal': [], 'ref': 100, 'cols': {}, 'lignes': {}}
    for t in ('Sites', 'Equipements'):
        noms = [r[1] for r in c.execute(f'pragma table_info({t})')][1:]
        etat['cols'][t] = {k: {'ref': i, 'formule': k == 'Age'} for i, k in enumerate(noms, 1)}
        etat['lignes'][t] = {r[0]: dict(zip(noms, r[1:])) for r in c.execute(f'select * from {t}')}
    c.close()
    FauxGrist.etat = etat
    srv = HTTPServer(('127.0.0.1', 0), FauxGrist)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f'http://127.0.0.1:{srv.server_port}', etat
    srv.shutdown()


def lancer(*args):
    env = dict(os.environ, GRIST_API_KEY='CLE-TEST')
    return subprocess.run([sys.executable, str(S / 'reporter_evolutions.py'), *map(str, args)], capture_output=True, text=True, env=env)


@pytest.fixture
def copie(tmp_path):
    fabriquer(tmp_path / 'copie.grist', copie=True)
    return tmp_path / 'copie.grist'


DONNEES = ('Gymnase Imaginaire', 'Collège Inventé', 'Bourg-Fictif', 'Clé chez le gardien', 'P 12', 'EXT 7', '1234', 'chef@exemple.fr', 'maintenance@exemple.fr')


def test_plan_entre_deux_fichiers(tmp_path, copie):
    fabriquer(tmp_path / 'base.grist')
    r = lancer(copie, '--base', tmp_path / 'base.grist', '--sortie', tmp_path / 'evol')
    assert r.returncode == 0, r.stdout + r.stderr
    plan = (tmp_path / 'evol' / 'plan-evolutions.md').read_text(encoding='utf-8')
    for attendu in ('Ajouter la table « Controles »', 'Ajouter la colonne Equipements.Echeance', 'Colonne Equipements.Cout : devient calculée',
                    'recopiées dans Cout_avant_evol_', 'Colonne Equipements.Age : nouvelle formule', 'libellé « Repère » → « Repère terrain »',
                    '1 valeur(s) ajoutée(s) dans la base, gardée(s)', 'Widget « Fiche équipement »',
                    'Renommer la colonne Sites.Commune en Ville', 'Créer la page « Contrôles »', 'Tableau des contrôles',
                    "Droits d'accès : 1 règle(s)", 'Sites.Notes existe dans la base mais pas dans la copie', '«courriel»'):
        assert attendu in plan, attendu
    assert 'Ajouter la colonne Sites.Ville' not in plan                      # un renommage n'ajoute pas de colonne vide
    for valeur in DONNEES:                                                    # structure seulement, adresses masquées
        assert valeur not in plan and valeur not in r.stdout, valeur
    assert (tmp_path / 'evol' / 'widgets' / '12-tableau-des-controles.html').read_text(encoding='utf-8') == '<p>controles</p>'


def test_copie_identique_rien_a_faire(tmp_path, copie):
    r = lancer(copie, '--base', copie, '--sortie', tmp_path / 'e')
    assert r.returncode == 0 and '0 évolution(s)' in r.stdout and '0 à faire à la main' in r.stdout


def test_copie_d_une_autre_base_refusee(tmp_path):
    c = sqlite3.connect(tmp_path / 'autre.grist')
    c.executescript(META + "insert into _grist_Tables values (1,'Livres',0),(2,'Prets',0),(3,'Lecteurs',0);")
    c.close()
    fabriquer(tmp_path / 'base.grist')
    r = lancer(tmp_path / 'autre.grist', '--base', tmp_path / 'base.grist', '--sortie', tmp_path / 'e')
    assert r.returncode != 0 and 'ne semble pas venir de cette base' in r.stdout + r.stderr


def test_simulation_n_ecrit_rien(tmp_path, copie, grist):
    url, etat = grist
    r = lancer(copie, '--serveur', url, '--doc', 'docTEST', '--sortie', tmp_path / 'e')
    assert r.returncode == 0, r.stdout + r.stderr
    assert etat['journal'] == [] and 'Simulation : rien n\'a été modifié' in r.stdout
    assert list((tmp_path / 'e').glob('sauvegarde-avant-evolution-*.grist'))


def test_renommage_a_faire_d_abord(tmp_path, copie, grist):
    url, etat = grist
    r = lancer(copie, '--serveur', url, '--doc', 'docTEST', '--sortie', tmp_path / 'e', '--appliquer', '--oui')
    assert r.returncode == 0 and "Renommage(s) à faire d'abord" in r.stdout and etat['journal'] == []


def test_application_sans_perte(tmp_path, grist):
    url, etat = grist
    copie = tmp_path / 'copie2.grist'
    fabriquer(copie, copie=True, renommer=False)
    avant = {i: l['Cout'] for i, l in etat['lignes']['Equipements'].items()}
    r = lancer(copie, '--serveur', url, '--doc', 'docTEST', '--sortie', tmp_path / 'e', '--appliquer', '--oui')
    assert r.returncode == 0, r.stdout + r.stderr
    assert 'Contrôle des données : aucune perte' in r.stdout and 'Terminé' in r.stdout
    j = etat['journal']
    noms = [a[0] for a in j]
    assert not any(n.startswith(('Remove', 'Rename', 'BulkRemove')) for n in noms)       # rien n'est supprimé ni renommé
    assert not any(a[0] == 'UpdateRecord' and a[1] != '_grist_Views_section' for a in j)  # droits et pages intacts
    secours = next(k for k in etat['cols']['Equipements'] if k.startswith('Cout_avant_evol_'))
    assert {i: l[secours] for i, l in etat['lignes']['Equipements'].items()} == avant      # valeurs gardées dans la colonne de secours
    i_fige = j.index(['ModifyColumn', 'Equipements', secours, {'isFormula': False}])
    i_formule = next(k for k, a in enumerate(j) if a[0] == 'ModifyColumn' and a[2] == 'Cout' and a[3].get('isFormula'))
    assert i_fige < i_formule                                                              # secours figé avant la formule
    assert ['AddTable', 'Controles'] == j[0][:2] and 'Equipement' not in [c['id'] for c in j[0][2]]   # référence ajoutée ensuite
    assert any(a[0] == 'AddColumn' and a[1:3] == ['Equipements', 'Echeance'] for a in j)
    assert 'Ajoutée sur place' in json.loads(next(a[3]['widgetOptions'] for a in j if a[0] == 'ModifyColumn' and a[2] == 'Famille'))['choices']
    assert any(a[0] == 'SetDisplayFormula' and a[4] == '$Equipement.Repere' for a in j)
    assert any(a[0] == 'UpdateRecord' and a[2] == 10 and json.loads(a[3]['options'])['html'] == '<p>v2</p>' for a in j)
    assert 'Commune' in etat['cols']['Sites'] and 'Ville' not in etat['cols']['Sites']
    journal = (tmp_path / 'e' / 'journal-evolutions.md').read_text(encoding='utf-8')
    assert 'aucune perte' in journal
    for valeur in DONNEES:
        assert valeur not in r.stdout and valeur not in journal, valeur


def test_le_controle_voit_une_perte(tmp_path, grist):
    url, _ = grist
    copie = tmp_path / 'copie2.grist'
    fabriquer(copie, copie=True, renommer=False)
    r = lancer(copie, '--serveur', url, '--doc', 'docTEST', '--sortie', tmp_path / 'e', '--appliquer', '--oui', '--essai-controle')
    assert r.returncode == 1 and '⚠ ARRÊT' in r.stdout and 'lignes avant' in r.stdout
    assert '⚠' in (tmp_path / 'e' / 'journal-evolutions.md').read_text(encoding='utf-8')


def test_sans_sauvegarde_rien_n_est_modifie(tmp_path, copie, grist):
    url, etat = grist
    etat['refuser'] = True
    r = lancer(copie, '--serveur', url, '--doc', 'docTEST', '--sortie', tmp_path / 'e', '--appliquer', '--oui')
    assert r.returncode == 1 and 'sauvegarde impossible' in r.stdout and etat['journal'] == []
