# SPDX-License-Identifier: EUPL-1.2
"""Pages intégrées au guichet (assets/pages-integrees) : une page affichée dans un cadre lit et écrit par l'intermédiaire du guichet.

- la page intégrée s'affiche (premier appel d'onRecords), lit une table, écrit, reçoit une donnée du guichet ;
- sa hauteur suit son contenu ; Échap dans le cadre prévient le guichet ;
- un appel hors de la liste permise est refusé ; un message venu d'un autre cadre est ignoré.

Lancer : python3 -m pytest tests/test_pages_integrees.py -q  (nécessite playwright)
"""
import json
import pathlib

import pytest

pw = pytest.importorskip('playwright.sync_api')
A = pathlib.Path(__file__).resolve().parent.parent / 'construire-base-grist' / 'assets' / 'pages-integrees'

PAGE = """<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"></head><body>%s
<div id="app">Chargement…</div><div id="zone"></div><button id="ecrire">Écrire</button><button id="interdit">Interdit</button>
<script>
grist.ready({ requiredAccess: 'full' });
grist.onRecords(async () => { const t = await grist.docApi.fetchTable('Sites'); document.getElementById('app').textContent = t.Nom.join(', '); });
window.recevoirDuGuichet = (v) => { document.getElementById('zone').insertAdjacentHTML('beforeend', '<p id="recu"></p><div style="height:400px"></div>'); document.getElementById('recu').textContent = v.message; };
document.getElementById('ecrire').onclick = async () => { const r = await grist.docApi.applyUserActions([['AddRecord', 'Sites', null, { Nom: 'Ajouté par la page' }]]); document.getElementById('ecrire').textContent = 'ligne ' + r.retValues[0]; };
document.getElementById('interdit').onclick = () => { window.parent.postMessage({ pont: 'appel', id: 999, m: 'getTable', a: [] }, '*'); addEventListener('message', (e) => { if (e.data.id === 999) document.getElementById('interdit').textContent = e.data.err || 'accepté'; }); };
</script></body></html>"""

HOTE = """<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"></head><body><div id="zone-page" hidden></div><iframe id="intrus" srcdoc="<p>intrus</p>"></iframe>
<script>
window.T = { Sites: { id: [1], Nom: ['Site fictif'] } }; window.JOURNAL = [];
window.grist = { docApi: { fetchTable: async (n) => JSON.parse(JSON.stringify(T[n])), getAccessToken: async () => ({ token: 'x' }),
  applyUserActions: async (a) => { const id = T.Sites.id.length + 1; T.Sites.id.push(id); T.Sites.Nom.push(a[0][3].Nom); return { retValues: [id] }; }, getTable: () => { JOURNAL.push('getTable appelé'); } } };
</script><script>%s</script>
<script>
const PAGES = %s;
PagesIntegrees.ouvrir(PAGES, 'essai', 'Page intégrée', { quandPret: (envoyer) => envoyer({ message: 'bonjour du guichet' }), quandEcrit: () => JOURNAL.push('écrit'), quandEchap: () => JOURNAL.push('échap') });
</script></body></html>"""


def moteurs():
    with pw.sync_playwright() as p:
        ok = []
        for n in ('chromium', 'firefox', 'webkit'):
            try:
                getattr(p, n).launch().close(); ok.append(n)
            except Exception:
                pass
    return ok or ['chromium']


@pytest.mark.parametrize('moteur', moteurs())
def test_page_integree(tmp_path, moteur):
    pont = (A / 'pont.html').read_text(encoding='utf-8'); hote = (A / 'hote.js').read_text(encoding='utf-8')
    page = PAGE % pont
    f = tmp_path / 'guichet.html'
    f.write_text(HOTE % (hote, json.dumps({'essai': page}, ensure_ascii=False).replace('</script', '<\\/script')), encoding='utf-8')
    with pw.sync_playwright() as p:
        nav = getattr(p, moteur).launch(); pg = nav.new_page(); erreurs = []
        pg.on('pageerror', lambda e: erreurs.append(str(e)))
        pg.goto(f.as_uri())
        c = pg.frame_locator('iframe[data-page="essai"]')
        c.locator('#app:has-text("Site fictif")').wait_for(timeout=15000)            # lecture par le pont, au premier onRecords
        c.locator('#recu:has-text("bonjour du guichet")').wait_for(timeout=15000)    # donnée transmise par le guichet
        pg.wait_for_function("document.querySelector('iframe[data-page]').getBoundingClientRect().height > 400")  # la hauteur suit le contenu
        c.locator('#ecrire').click(); c.locator('#ecrire:has-text("ligne 2")').wait_for(timeout=15000)
        assert pg.evaluate('T.Sites.Nom') == ['Site fictif', 'Ajouté par la page'] and 'écrit' in pg.evaluate('JOURNAL')
        c.locator('#interdit').click(); c.locator('#interdit:has-text("appel refusé")').wait_for(timeout=15000)
        assert 'getTable appelé' not in pg.evaluate('JOURNAL')
        # un autre cadre ne peut rien demander
        pg.evaluate("document.getElementById('intrus').contentWindow.eval(\"parent.postMessage({ pont: 'appel', id: 1, m: 'applyUserActions', a: [[['AddRecord', 'Sites', null, { Nom: 'INTRUS' }]]] }, '*')\")")
        pg.wait_for_timeout(400); assert 'INTRUS' not in pg.evaluate('T.Sites.Nom')
        c.locator('#ecrire').focus(); pg.keyboard.press('Escape'); pg.wait_for_function("JOURNAL.includes('échap')")
        pg.evaluate('PagesIntegrees.fermer()'); assert pg.locator('iframe[data-page]').count() == 0 and pg.evaluate('PagesIntegrees.ouverte()') is None
        nav.close()
    assert not erreurs, erreurs
