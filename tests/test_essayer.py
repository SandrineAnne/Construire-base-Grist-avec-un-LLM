# SPDX-License-Identifier: EUPL-1.2
"""L'essai en ligne, servi comme sur GitHub Pages : les onze bases s'ouvrent dans Grist, dans le navigateur, avec tous leurs écrans ;
une saisie déclenche les calculs ; rien ne sort du site, hormis les fonds de carte ; le moteur est celui dont l'empreinte est vérifiée."""
import functools
import hashlib
import http.server
import json
import pathlib
import re
import sqlite3
import threading
import urllib.parse

import pytest

pw = pytest.importorskip('playwright.sync_api')
RACINE = pathlib.Path(__file__).resolve().parent.parent
BASES = [c['id'] for c in json.loads((RACINE / 'bases/catalogue.json').read_text(encoding='utf-8'))]
CARTES = {'cdnjs.cloudflare.com', 'data.geopf.fr', 'cdn.jsdelivr.net'}


class Muet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


@pytest.fixture(scope='module')
def site():
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Muet, directory=str(RACINE))); threading.Thread(target=s.serve_forever, daemon=True).start()
    yield f'http://127.0.0.1:{s.server_port}'
    s.shutdown()


def ouvrir(p, site, i):
    p.goto(f'{site}/essayer/?base={i}'); p.wait_for_selector('#attente', state='hidden', timeout=90_000)
    return next(f for f in p.frames if '/grist.html' in f.url)


def ecran(p, sel, n=300):
    for _ in range(n):
        for f in p.frames:
            if '/ecran.html' in f.url and not f.is_detached():
                try:
                    if f.query_selector(sel):
                        return f
                except pw.Error:
                    pass
        p.wait_for_timeout(100)
    raise AssertionError(f'écran absent : {sel}')


@pytest.mark.parametrize('i', BASES)
def test_chaque_base_s_ouvre(site, i):
    c = sqlite3.connect(f'file:{RACINE}/construire-base-grist/assets/bases-types/{i}.grist?mode=ro&immutable=1', uri=True)
    attendus = c.execute("select count(*) from _grist_Views_section where parentKey='creator'").fetchone()[0]; c.close()
    with pw.sync_playwright() as x:
        n = x.chromium.launch(); p = n.new_page(viewport={'width': 1400, 'height': 900}, locale='fr-FR'); hotes, rates, fautes = set(), [], []
        p.on('request', lambda r: hotes.add(urllib.parse.urlparse(r.url).hostname) if r.url.startswith('http') else None)
        p.on('response', lambda r: rates.append(r.url) if r.status >= 400 and r.url.startswith(site) else None); p.on('pageerror', lambda e: fautes.append(str(e)))
        g = ouvrir(p, site, i); assert g.evaluate('Object.keys(ECRANS).length') == attendus
        vus = 0
        for k in range(len(g.query_selector_all('.test-treeview-itemHeader'))):
            g.query_selector_all('.test-treeview-itemHeader')[k].click(); p.wait_for_timeout(700)
            f = next((f for f in p.frames if '/ecran.html' in f.url), None)
            if f:
                f.wait_for_function('document.body && document.body.innerText.trim().length > 150', timeout=20_000); vus += 1
        assert vus >= attendus and not rates and not fautes and hotes <= {'127.0.0.1', *CARTES}, (vus, rates, fautes, hotes)
        assert not g.is_visible('.test-tb-share-action') and not g.is_visible('.test-tools-access-rules')
        n.close()


@pytest.mark.parametrize('nav', ['chromium', 'firefox', 'webkit'])
def test_saisir_et_voir_les_calculs(site, nav):
    with pw.sync_playwright() as x:
        n = getattr(x, nav).launch(); p = n.new_page(viewport={'width': 1400, 'height': 900}, locale='fr-FR'); ouvrir(p, site, 'budget-collectivite')
        r = ecran(p, '#q-dir').evaluate("""async () => { const D = grist.docApi, x = await D.applyUserActions([['AddRecord', 'Propositions', null, { Budget: 2, Ligne: 5, Objet: 'Essai', Ajustement_demande: 5000 }]]);
          const P = await D.fetchTable('Propositions'), i = P.id.indexOf(x.retValues[0]), K = await D.fetchTable('Cles'), k = K.id.indexOf(5); return [P.Montant_demande[i] - K.Vote_2027[k], P.Direction[i] === K.Direction[k], P.Etat[i]]; }""")
        assert r == [5000, True, 'Brouillon']
        p.click('#encore'); p.wait_for_selector('#attente', state='hidden', timeout=90_000)                         # recommencer : la saisie a disparu
        assert ecran(p, '#q-dir').evaluate("async () => (await grist.docApi.fetchTable('Propositions')).Objet.includes('Essai')") is False
        n.close()


def test_poser_les_droits_en_essai_le_dit(site):
    """Poser des droits ferait rouvrir la base d'origine par Grist : l'essai l'annonce, au lieu de paraître en panne."""
    with pw.sync_playwright() as x:
        n = x.chromium.launch(); p = n.new_page(viewport={'width': 1400, 'height': 900}, locale='fr-FR'); g = ouvrir(p, site, 'subventions'); g.click('.test-treeview-itemHeader:has-text("GÉRER LA BASE")'); f = ecran(p, '[data-droit=poser]')
        f.click('[data-droit=poser]'); f.click('[data-droit=poser]'); assert re.search(r'Ceci est un essai : rien n’est gardé.*\d+ règles', f.inner_text('#droits')); n.close()


def test_base_inconnue_et_moteur_absent(site):
    with pw.sync_playwright() as x:
        n = x.chromium.launch(); p = n.new_page()
        for q in ('', '?base=../../README', '?base=%3Cscript%3E'):
            p.goto(f'{site}/essayer/{q}'); p.wait_for_url(f'{site}/index.html')
        p.route('**/moteur/latest.js', lambda r: r.abort()); p.goto(f'{site}/essayer/?base=subventions'); p.wait_for_selector('text=L’essai ne s’est pas ouvert')
        assert p.get_attribute('#attente a', 'href').endswith('subventions.grist')
        p.goto(f'{site}/essayer/ecran.html?n=toString'); assert 's’ouvre depuis la page d’essai' in p.inner_text('body')
        n.close()


@pytest.mark.parametrize('largeur', [320, 390, 768, 1280])
def test_accueil_sans_debordement(site, largeur):
    with pw.sync_playwright() as x:
        n = x.chromium.launch(); p = n.new_page(viewport={'width': largeur, 'height': 800}); p.goto(site + '/')
        assert p.evaluate('document.documentElement.scrollWidth') <= largeur and p.locator('article').count() == len(BASES)
        assert p.evaluate("[...document.querySelectorAll('article .btn a')].every(a => a.offsetHeight >= 44)")
        n.close()


def test_moteur_verifie():
    m = RACINE / 'essayer/moteur'; L = dict(reversed(l.split('  ', 1)) for l in (m / 'EMPREINTES.sha256').read_text(encoding='utf-8').splitlines())
    assert {p.relative_to(m).as_posix() for p in m.rglob('*') if p.is_file()} == {*L, 'EMPREINTES.sha256', 'VERSION'}
    assert all(hashlib.sha256((m / f).read_bytes()).hexdigest() == h for f, h in L.items())
    t = ''.join((RACINE / 'essayer' / f).read_text(encoding='utf-8') for f in ('index.html', 'grist.html', 'ecran.html')); assert not re.search(r'src="https?://', t)
