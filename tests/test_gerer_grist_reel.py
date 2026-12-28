# SPDX-License-Identifier: EUPL-1.2
"""« Gérer la base » dans un VRAI Grist, comme par un gestionnaire : deux clics posent les droits, puis chaque profil ouvre chaque page avec son propre compte.
Il faut un Grist qui identifie la personne par un en-tête (GRIST_FORWARD_AUTH_HEADER=X-Forwarded-User) ; la clé est celle du propriétaire :
    GRIST_DROITS_URL=http://localhost:8485 GRIST_CLE=… GRIST_ESPACE=2 python3 -m pytest tests/test_gerer_grist_reel.py
Sauté sans GRIST_DROITS_URL. Les documents de test sont supprimés à la fin."""
import json
import os
import pathlib
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

import pytest

pw = pytest.importorskip('playwright.sync_api')
URL, CLE, ESPACE = os.environ.get('GRIST_DROITS_URL', '').rstrip('/'), os.environ.get('GRIST_CLE'), os.environ.get('GRIST_ESPACE')
pytestmark = pytest.mark.skipif(not (URL and CLE and ESPACE), reason='GRIST_DROITS_URL, GRIST_CLE et GRIST_ESPACE absents : test réservé à un Grist de test')
RACINE = pathlib.Path(__file__).resolve().parent.parent
SKILL = RACINE / 'construire-base-grist'
QUI = {p: f'{p.lower()}@essai.test' for p in ('Responsable', 'Contributeur', 'Lecteur', 'Absent')}


def api(methode, chemin, corps=None, qui=None):
    h = {'X-Forwarded-User': qui, 'X-Requested-With': 'XMLHttpRequest'} if qui else {'Authorization': 'Bearer ' + CLE}
    q = urllib.request.Request(URL + '/api' + chemin, data=json.dumps(corps).encode() if corps is not None else None, method=methode, headers=dict(h, **{'Content-Type': 'application/json'}))
    with urllib.request.urlopen(q, timeout=90) as r:
        return json.loads(r.read() or b'null')


@pytest.fixture(scope='module')
def nav():
    with pw.sync_playwright() as p:
        n = p.chromium.launch(); yield n; n.close()


class Base:
    def __init__(self, nav, fichier):
        r = subprocess.run([sys.executable, str(SKILL / 'scripts/fabriquer_base.py'), str(fichier), '--serveur', URL, '--espace', ESPACE, '--nom', 'test gérer ' + fichier.stem], capture_output=True, text=True, encoding='utf-8',
                           env=dict(os.environ, GRIST_API_KEY=CLE, PYTHONIOENCODING='utf-8'), timeout=300)
        assert r.returncode == 0 and 'aucune formule en erreur' in r.stdout, r.stdout[-900:] + r.stderr[-900:]
        self.nav, self.doc, self.erreurs, self.moi = nav, re.search(r'/doc/(\w+)', r.stdout)[1], [], api('GET', '/profile/user')['email']
        noms = {v['id']: v['name'] for v in self.lignes('_grist_Views')}; self.pages = [(noms[p['viewRef']], p['viewRef']) for p in sorted(self.lignes('_grist_Pages'), key=lambda p: p['pagePos'])]

    def lignes(self, t, qui=None):
        try:
            return [dict(r['fields'], id=r['id']) for r in api('GET', f'/docs/{self.doc}/tables/{t}/records', qui=qui)['records']]
        except urllib.error.HTTPError as e:
            assert qui and e.code in (403, 404), e.code; return []

    def ouvrir(self, qui, nom):
        """La page, avec le compte de cette personne : (fenêtre, écran)."""
        c = self.nav.new_context(viewport={'width': 1366, 'height': 900}, locale='fr-FR', timezone_id='Europe/Paris', extra_http_headers={'X-Forwarded-User': qui}); g = c.new_page(); g.on('pageerror', lambda e: self.erreurs.append(f'{qui} {nom} : {e}'))
        g.goto(f'{URL}/doc/{self.doc}/p/' + str(next(v for n, v in self.pages if n.upper().endswith(nom.upper()))), wait_until='domcontentloaded'); fin = time.time() + 25
        while time.time() < fin:
            g.wait_for_timeout(250)
            for f in g.frames[1:]:
                try:
                    if f.evaluate("() => { const m = document.querySelector('main'); return (m ? !m.hidden : true) && document.body.innerText.length > (m ? 40 : 200); }"):
                        g.wait_for_timeout(1500); g.evaluate("document.querySelectorAll('.test-onboarding-close, .test-welcome-tour-close').forEach(x => x.click())"); g.keyboard.press('Escape'); return g, f
                except pw.Error:
                    pass
        return g, None

    def poser(self):
        """Deux clics, et rien d'autre."""
        g, f = self.ouvrir(self.moi, 'Gérer la base'); assert 'pas encore posés' in f.inner_text('#droits') or 'Poser les droits' in f.inner_text('#droits')
        f.click('[data-droit=poser]'); f.click('[data-droit=poser]'); fin = time.time() + 20
        while time.time() < fin and not any(str(r['memo'] or '').startswith('') and r['permissionsText'] == '+CRUD-S' for r in self.lignes('_grist_ACLRules')):
            g.wait_for_timeout(500)
        g.wait_for_timeout(1500); g.context.close()

    def inviter(self):
        api('POST', f'/docs/{self.doc}/tables/Acces/records', {'records': [{'fields': {'Courriel': m, 'Profil': p}} for p, m in QUI.items() if p != 'Absent']})
        api('PATCH', f'/docs/{self.doc}/access', {'delta': {'users': {m: 'viewers' if p == 'Lecteur' else 'editors' for p, m in QUI.items()}}})


@pytest.fixture
def base(nav):
    L = []
    def fabriquer(f):
        L.append(Base(nav, f)); return L[-1]
    yield fabriquer
    for b in L:
        api('DELETE', f'/docs/{b.doc}')


def test_un_lecteur_ne_lit_aucun_nom(base):
    """Base des aides en santé : la direction suit les montants. Aucun nom, sur aucune page, ni par l'API ; et l'écran le dit au lieu de paraître vide."""
    b = base(SKILL / 'assets/bases-types/sante-etudiants-professionnels.json'); noms = [x['Nom'] for x in b.lignes('Personnes')]; assert len(noms) > 3; b.inviter(); b.poser()
    for nom, _ in b.pages:
        g, f = b.ouvrir(QUI['Lecteur'], nom); t = ' '.join(x.evaluate("() => document.body ? document.body.innerText : ''") for x in g.frames[1:]); g.context.close()
        assert f and not [n for n in noms if n in t] and 'undefined' not in t and '[object' not in t and 'structure de la base a changé' not in t and 'Personne à préciser' not in t, (nom, [n for n in noms if n in t], t[:200])
    brut = json.dumps([b.lignes(t, QUI['Lecteur']) for t in ('Personnes', 'Aides', 'Versements', 'Contacts')], ensure_ascii=False); assert not [n for n in noms if n in brut] and b.lignes('Aides', QUI['Lecteur']) and not b.lignes('Contacts', QUI['Lecteur'])
    assert any(n in json.dumps(b.lignes('Personnes', QUI['Contributeur']), ensure_ascii=False) for n in noms) and not b.lignes('Personnes', QUI['Absent']) and not b.erreurs, b.erreurs


def test_un_artisan_et_ses_deux_collegues(base):
    """Rien à voir avec une collectivité : le contributeur prend une commande sans voir les prix, le lecteur ne voit ni prix ni téléphone, le responsable retient une demande."""
    b = base(RACINE / 'tests/projets/poterie.json'); b.inviter(); b.poser(); C, L, R = QUI['Contributeur'], QUI['Lecteur'], QUI['Responsable']
    g, f = b.ouvrir(C, 'Commandes'); t = f.inner_text('body'); assert 'Six bols bleus' in t and 'ne voit pas tout' in t
    f.click('button:has-text("Prendre une commande")'); f.fill('#c-Piece', 'Un plat à tarte'); f.fill('#c-Client', 'Client Un')
    assert '🔒' in f.inner_text('#corps') and not f.locator('#c-Prix').count(); f.click('#corps [type=submit]'); g.wait_for_timeout(1500); g.context.close()
    neuve = next(x for x in b.lignes('Commandes') if x['Piece'] == 'Un plat à tarte'); assert not neuve['Prix'] and neuve['Client'] and 'Prix' not in b.lignes('Commandes', C)[0]
    g, f = b.ouvrir(L, 'Clients'); t = f.inner_text('body'); assert 'Client Un' in t and '01 23' not in t; g.context.close()
    g, f = b.ouvrir(R, 'Gérer la base'); f.locator('button:has-text("Retenir")').first.click(); g.wait_for_timeout(1500); g.context.close(); assert sum(x['Etat'] == 'Retenue' for x in b.lignes('Evolutions')) == 2
    assert not b.lignes('Commandes', QUI['Absent']) and not b.erreurs, b.erreurs


def test_une_personne_seule(base):
    """Ni profils ni droits : deux pages, et rien d'orange qui parlerait d'un second gestionnaire."""
    b = base(RACINE / 'tests/projets/lectures.json'); assert len(b.pages) == 2 and not {t['tableId'] for t in b.lignes('_grist_Tables')} & {'Acces', 'Evolutions'}
    g, f = b.ouvrir(b.moi, 'Lectures'); f.click('button:has-text("Ajouter un livre")'); f.fill('#c-Titre', 'Le troisième'); f.click('#corps [type=submit]'); g.wait_for_timeout(1500); g.context.close(); assert len(b.lignes('Livres')) == 3
    g, f = b.ouvrir(b.moi, 'Entretenir la base'); t = f.inner_text('body'); g.context.close(); assert 'Garder une copie' in t and 'estionnaire' not in t and 'Gérer la base' not in t and not b.erreurs, b.erreurs
