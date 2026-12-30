# SPDX-License-Identifier: EUPL-1.2
"""Le robot de nuit (assets/automatique/) : il publie ce qu'on a nommé, et rien d'autre ; un refus garde l'ancienne version et ne cite aucune donnée."""
import http.server
import json
import os
import pathlib
import re
import shutil
import sqlite3
import subprocess
import sys
import threading

import pytest

RACINE = pathlib.Path(__file__).resolve().parent.parent
A = RACINE / 'construire-base-grist' / 'assets' / 'automatique'
BASE = RACINE / 'construire-base-grist' / 'assets' / 'bases-types' / 'subventions.grist'
VOTEES = sum(1 for d in json.loads(BASE.with_suffix('.json').read_text(encoding='utf-8'))['donnees_fictives']['Dossiers'] if d.get('Etape') == 'Voté')


@pytest.fixture
def lieu(tmp_path):
    shutil.copy(BASE, tmp_path / 'base.grist')
    r = json.loads((A / 'exemple/robot.json').read_text(encoding='utf-8')); r['base'] = 'base.grist'; r['site'] = 'site'
    return Lieu(tmp_path, r)


class Lieu:
    def __init__(self, d, r):
        self.d, self.r, self.site = d, r, d / 'site'

    def lancer(self, *args, **env):
        (self.d / 'robot.json').write_text(json.dumps(self.r, ensure_ascii=False), encoding='utf-8')
        propre = {k: v for k, v in os.environ.items() if not k.startswith('GRIST_')}
        x = subprocess.run([sys.executable, str(A / 'robot.py'), str(self.d / 'robot.json'), *args], capture_output=True, text=True, encoding='utf-8', env=dict(propre, PYTHONIOENCODING='utf-8', **env), timeout=120)
        assert 'Traceback' not in x.stderr, x.stderr[-900:]
        return x.returncode, x.stdout

    def sql(self, *q):
        c = sqlite3.connect(self.d / 'base.grist'); c.execute(*q); c.commit(); c.close()

    def lu(self, f):
        return (self.site / f).read_text(encoding='utf-8')


def test_exemple_a_jour(lieu):
    assert lieu.lancer()[0] == 0
    sans_date = lambda t: re.sub(r'À jour au [^.]+\.', '', t)
    for f in ('index.html', 'index.json', 'index.csv'):
        assert sans_date(lieu.lu(f)) == sans_date((RACINE / 'docs/robot' / f).read_text(encoding='utf-8')), f + ' : effacer docs/robot et relancer le robot (AGENTS.md)'


def test_rien_de_neuf_puis_un_changement(lieu):
    assert lieu.lancer()[0] == 0; avant = lieu.lu('index.html'); code, dit = lieu.lancer()
    assert code == 0 and 'rien de neuf' in dit and len(json.loads(lieu.lu('journal.json'))) == 1
    lieu.sql('UPDATE Dossiers SET Objet = ? WHERE id = 1', ('Achat de trois clarinettes',)); code, dit = lieu.lancer(); J = json.loads(lieu.lu('journal.json'))
    assert code == 0 and '1 modifiée' in dit and len(J) == 2 and J[0]['fait'][0]['change'] == '1 modifiée' and 'trois clarinettes' in lieu.lu('index.html') != avant
    assert 'clarinettes' not in dit and 'clarinettes' not in lieu.lu('journal.json') + lieu.lu('journal.html')          # le journal compte, il ne cite pas


def test_essai_n_ecrit_rien(lieu):
    code, dit = lieu.lancer('--essai'); assert code == 0 and 'rien n’est écrit' in dit and not lieu.site.exists()


def test_seules_les_colonnes_nommees_sortent(lieu):
    lieu.sql("UPDATE Dossiers SET Note = 'Mot interne au service'"); lieu.lancer(); tout = ''.join(lieu.lu(f.name) for f in lieu.site.iterdir())
    assert 'Mot interne' not in tout and 'exemple.fr' not in tout                                                             # ni une note, ni un courriel
    assert set(json.loads(lieu.lu('index.json'))[0]) == {'id'} | {c['nom'] for c in lieu.r['pages'][0]['colonnes']}


def test_les_exemples_ne_sortent_pas_par_defaut(lieu):
    del lieu.r['pages'][0]['exemples']; code, dit = lieu.lancer(); assert code == 1 and '0 ligne à publier' in dit
    lieu.sql('UPDATE Dossiers SET Exemple = 0'); code, dit = lieu.lancer(); assert code == 0 and f'{VOTEES} lignes' in dit and 'Exemples inventés' not in lieu.lu('index.html')


REFUS = {
    'controle': (lambda l: l.sql("UPDATE Controles_base SET Etat = 'À corriger' WHERE id = 3"), 'La base signale 1 point à corriger'),
    'colonne': (lambda l: l.r['pages'][0]['colonnes'][0].update(lire='Objet_du_projet'), 'n’existe pas dans « Dossiers »'),
    'lien': (lambda l: l.r['pages'][0]['colonnes'][1].update(lire='Structure'), 'est un lien'),
    'courriel': (lambda l: l.sql("UPDATE Dossiers SET Objet = 'Écrire à club@exemple.fr' WHERE id = 1"), 'une adresse de courriel'),
    'telephone': (lambda l: l.sql("UPDATE Dossiers SET Objet = 'Appeler le 02 38 00 00 00' WHERE id = 1"), 'un numéro de téléphone'),
    'baisse': (lambda l: l.sql("UPDATE Dossiers SET Etape = 'Écarté' WHERE id < 400"), 'trop de disparues'),
    'titre': (lambda l: l.sql("UPDATE Dossiers SET Objet = '' WHERE id = 1"), 'pas de « Projet »'),
    'formule': (lambda l: l.sql('UPDATE Dossiers SET Objet = ? WHERE id = 1', (b'[\x01E',)), 'formule en erreur'),
    'table': (lambda l: l.r['pages'][0].update(table='Dossier'), 'n’existe pas dans la base'),
    'tri': (lambda l: l.r['pages'][0].update(trier='-Propose'), 'pas dans les colonnes publiées'),
    'nom': (lambda l: l.r['pages'][0].update(fichier='../index.html'), 'un simple nom'),
    'base': (lambda l: l.r.update(base='autre.grist'), 'introuvable'),
}


@pytest.mark.parametrize('cas', REFUS)
def test_un_refus_garde_l_ancienne_version(lieu, cas):
    assert lieu.lancer()[0] == 0; avant = {f.name: f.read_bytes() for f in lieu.site.iterdir()}
    geste, phrase = REFUS[cas]; geste(lieu); code, dit = lieu.lancer()
    assert code == 1 and '✗' in dit and phrase in dit, dit
    assert {f.name: f.read_bytes() for f in lieu.site.iterdir()} == avant
    assert not re.search(r'clarinette|Harmonie|02 38|@exemple', dit), dit                                                     # aucune donnée dans les messages


def test_forcer_une_baisse_voulue(lieu):
    lieu.lancer(); REFUS['baisse'][0](lieu); lieu.r['pages'][0]['au_moins'] = 1; assert lieu.lancer()[0] == 1 and lieu.lancer('--forcer')[0] == 0


class Faux(http.server.BaseHTTPRequestHandler):
    """L'interface de Grist, réduite à ce que le robot lit, et un fichier public."""
    def log_message(self, *a): pass

    def do_GET(self):
        self.server.vus.append(self.path); rep = lambda code, corps=b'{}': (self.send_response(code), self.end_headers(), self.wfile.write(corps))
        if self.path == '/public.csv': return rep(200, 'code_commune;nom;reste\n00001;Ville-Exemple;x\n00002;Bourg-Test;y\n'.encode('cp1252'))
        if self.headers.get('Authorization') != 'Bearer bonne-cle': return rep(401)
        m = re.fullmatch(r'/api/docs/monDoc/tables/Services/(columns|records)', self.path)
        if not m: return rep(404)
        rep(200, json.dumps({'columns': [{'id': i, 'fields': {'type': t}} for i, t in (('Nom', 'Text'), ('Horaires', 'Text'), ('Ouvert', 'Bool'), ('Publics', 'ChoiceList'))]} if m[1] == 'columns' else {'records': [{'id': 1, 'fields': {'Nom': '</script><img src=x onerror=alert(1)>', 'Horaires': '=1+1', 'Ouvert': True, 'Publics': ['L', 'Familles', 'Jeunes']}}, {'id': 2, 'fields': {'Nom': 'École de musique', 'Horaires': '9 h à 17 h', 'Ouvert': False, 'Publics': None}}]}).encode())


@pytest.fixture
def grist(tmp_path):
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Faux); s.vus = []; threading.Thread(target=s.serve_forever, daemon=True).start()
    l = Lieu(tmp_path, {'serveur': f'http://127.0.0.1:{s.server_port}', 'base': 'monDoc', 'pages': [{'fichier': 'services.html', 'titre': 'Les services', 'une': 'service', 'des': 'services', 'table': 'Services', 'colonnes': [{'lire': c, 'nom': c} for c in ('Nom', 'Horaires', 'Ouvert', 'Publics')]}],
                        'releves': [{'adresse': f'http://127.0.0.1:{s.server_port}/public.csv', 'fichier': 'communes.json', 'colonnes': {'code': 'code_commune', 'nom': 'nom'}, 'au_moins': 2}]}); l.serveur = s
    yield l
    s.shutdown()


def test_par_l_interface_et_releve(grist):
    code, dit = grist.lancer(GRIST_CLE='bonne-cle'); assert code == 0, dit
    assert json.loads(grist.lu('communes.json')) == [{'code': '00001', 'nom': 'Ville-Exemple'}, {'code': '00002', 'nom': 'Bourg-Test'}]
    assert "'=1+1" in grist.lu('services.csv') and 'Familles, Jeunes' in grist.lu('services.csv') and '<img' not in grist.lu('services.html')
    grist.r['releves'][0]['colonnes']['habitants'] = 'population'; code, dit = grist.lancer(GRIST_CLE='bonne-cle'); assert code == 1 and 'Colonnes absentes' in dit and 'Les services : rien de neuf' in dit      # l'un refuse, l'autre passe


@pytest.mark.parametrize('cle', ['', 'mauvaise-cle'])
def test_cle_refusee(grist, cle):
    code, dit = grist.lancer(GRIST_CLE=cle); assert code == 1 and 'Grist refuse la clé' in dit and 'mauvaise-cle' not in dit and not (grist.site / 'services.html').exists()


def test_jamais_la_cle_en_clair(grist):
    grist.r['serveur'] = 'http://grist.exemple.fr'; code, dit = grist.lancer(GRIST_CLE='bonne-cle'); assert code == 1 and 'https://' in dit


def test_la_page_s_ouvre_et_cherche(grist, lieu):
    pw = pytest.importorskip('playwright.sync_api'); grist.lancer(GRIST_CLE='bonne-cle'); lieu.r['pages'][0]['fichier'] = 'aides.html'; lieu.site = lieu.d / 'site2'; lieu.r['site'] = 'site2'; lieu.lancer()
    with pw.sync_playwright() as p:
        n = p.chromium.launch(); c = n.new_context(offline=True, locale='fr-FR'); g = c.new_page(); erreurs = []; g.on('pageerror', lambda e: erreurs.append(str(e))); g.on('console', lambda m: erreurs.append(m.text)); g.on('dialog', lambda d: (erreurs.append('alerte'), d.dismiss()))
        g.goto((grist.site / 'services.html').as_uri()); assert '</script><img' in g.inner_text('#l') and 'Oui' not in g.inner_text('#l') and 'oui' in g.inner_text('#l')
        g.fill('#q', 'ecole mus'); assert g.inner_text('#n') == 'Un résultat'; g.goto((lieu.site / 'aides.html').as_uri()); L = json.loads(lieu.lu('aides.json')); somme = f"{round(sum(x['Montant'] for x in L)):,}".replace(',', ' ')
        assert re.sub(r'[\u00a0\u202f]', ' ', g.inner_text('h1')) == f'{len(L)} subventions votées, {somme} €' and len(L) == VOTEES
        g.click('#f button:has-text("Structures de formation")'); assert g.locator('#l li').count() == sum(x['Aide'] == 'Structures de formation' for x in L) == 15; g.set_viewport_size({'width': 360, 'height': 700}); assert g.evaluate('document.documentElement.scrollWidth') <= 360
        n.close()
    assert not erreurs, erreurs


def test_taches_de_nuit():
    yaml = pytest.importorskip('yaml')
    for f in ('tache-github.yml', 'gitlab-ci.yml'):
        t = (A / f).read_text(encoding='utf-8'); assert yaml.safe_load(t) and 'automatique/robot.py robot.json' in t
    t = (A / 'tache-github.yml').read_text(encoding='utf-8'); assert all(re.search(r'@[0-9a-f]{40} # v', l) for l in t.splitlines() if 'uses:' in l)           # actions figées
    assert 'secrets.GRIST_CLE' in t and 'jamais essayé' in (A / 'LISEZMOI.md').read_text(encoding='utf-8')
