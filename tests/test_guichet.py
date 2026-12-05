# SPDX-License-Identifier: EUPL-1.2
"""Guichet (assets/widgets-modeles/guichet.html) : aucune saisie ne crée de doublon.

Grist simulé de scripts/tester_widget.py (applyUserActions modifie vraiment les tables simulées), sur les données fictives.
- même équipement écrit autrement (« P 12 » puis « p-12 », « portail 1 » face à « PORTAIL-1 ») : refusé ;
- double clic sur « Enregistrer » : une seule ligne ;
- un collègue enregistre la même chose au même instant : les deux lignes sont réunies, la plus ancienne reste ;
- contrôle à la même date : refusé ; à 10 jours près, ou avec un rapport du même nom : confirmation exigée ;
- anomalie identique (casse, accents) : refusée ; texte très proche : confirmation ; famille déduite de l'équipement ;
- site existant écrit autrement : refusé ;
- colonnes ou tables absentes de la base : ignorées et signalées.

Lancer : python3 -m pytest tests/test_guichet.py -q  (nécessite playwright)
"""
import json
import pathlib
import sys

import pytest

pw = pytest.importorskip('playwright.sync_api')
RACINE = pathlib.Path(__file__).resolve().parent.parent / 'construire-base-grist'
sys.path.insert(0, str(RACINE / 'scripts'))
import tester_widget  # noqa: E402

PDF = RACINE / 'assets/exemples/rapport-fictif-portes.pdf'
OK = '#statut .msg.ok:has-text("ligne")'


def donnees():
    T = json.loads((RACINE / 'assets/exemples/donnees-test-fictives.json').read_text(encoding='utf-8'))
    T['_grist_Attachments'] = {'id': [7], 'fileName': [PDF.name], 'fileSize': [PDF.stat().st_size]}
    return T


def page_widget(tmp_path, T):
    simu = ('<script>window.T=' + json.dumps(T, ensure_ascii=False) + ';window.CREES=[];window.SUPPRIMES=[];window.APPELS=0;window.COLLEGUE=null;'
            + tester_widget.ACTIONS_SIMULEES +
            'window.grist={ready(){},onRecord(){},onRecords(){},setCursorPos(){},'
            'docApi:{fetchTable:async(n)=>{if(!T[n])throw new Error("table inconnue "+n);return JSON.parse(JSON.stringify(T[n]))},'
            'applyUserActions:async(a)=>{APPELS++;await new Promise((r)=>setTimeout(r,250));'
            'if(window.COLLEGUE){const c=window.COLLEGUE;window.COLLEGUE=null;await appliquerActions(c);}return appliquerActions(a)},'
            'getAccessToken:async()=>({token:"x",baseUrl:"https://grist.simule/api/docs/d"})},getTable:()=>({})};</script>')
    html = (RACINE / 'assets/widgets-modeles/guichet.html').read_text(encoding='utf-8')
    f = tmp_path / 'guichet.html'
    f.write_text('<meta charset="utf-8">\n' + html.replace('<script src="grist-plugin-api.js"></script>', simu), encoding='utf-8')
    return f.as_uri()


def lignes(pg, table, cond):
    return pg.evaluate(f"""(() => {{ const t = T[{json.dumps(table)}]; return t.id.map((id, i) => {{ const o = {{ id }};
      Object.keys(t).forEach((c) => {{ o[c] = t[c][i]; }}); return o; }}).filter((x) => {cond}); }})()""")


def cle(js):
    return f"String({js} || '').toUpperCase().replace(/[^A-Z0-9]/g, '')"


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
def test_guichet_sans_doublon(tmp_path, moteur):
    with pw.sync_playwright() as p:
        nav = getattr(p, moteur).launch()
        pg = nav.new_context(ignore_https_errors=True).new_page()
        erreurs = []
        pg.on('pageerror', lambda e: erreurs.append(str(e)))
        pg.route('https://grist.simule/**', lambda r: r.fulfill(status=200, body='[42]', headers={'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'}))
        pg.goto(page_widget(tmp_path, donnees()))
        pg.wait_for_selector('[data-action="equipement"]')

        # --- équipement : création, puis le même écrit autrement
        pg.click('[data-action="equipement"]')
        pg.select_option('#c0', '1'); pg.select_option('#c1', '1'); pg.fill('#c2', 'P 12')
        pg.click('#enregistrer'); pg.wait_for_selector(OK)
        assert len(lignes(pg, 'Equipements', f"x.Site === 1 && {cle('x.Repere')} === 'P12'")) == 1
        assert pg.input_value('#c0') == '1'                                   # le site reste choisi
        for autre in ('p-12', 'portail 1'):
            pg.fill('#c2', autre); pg.wait_for_timeout(150)
            assert 'Déjà enregistré' in pg.inner_text('#verif'), autre
            assert pg.is_disabled('#enregistrer')

        # --- double clic : une seule ligne
        pg.fill('#c2', 'EXT 99'); pg.wait_for_timeout(100)
        pg.dblclick('#enregistrer')
        pg.wait_for_function('APPELS >= 2'); pg.wait_for_timeout(900)
        assert len(lignes(pg, 'Equipements', f"{cle('x.Repere')} === 'EXT99'")) == 1

        # --- un collègue enregistre le même équipement au même instant
        pg.evaluate("window.COLLEGUE = [['AddRecord', 'Equipements', null, { Site: 1, Famille: 1, Repere: 'BAES 7' }]]")
        pg.fill('#c2', 'Baes-7'); pg.fill('#c3', 'Hall'); pg.wait_for_timeout(100)
        pg.click('#enregistrer'); pg.wait_for_selector('#statut:has-text("réunies")', timeout=10000)
        restant = lignes(pg, 'Equipements', f"x.Site === 1 && {cle('x.Repere')} === 'BAES7'")
        assert len(restant) == 1 and restant[0]['Repere'] == 'BAES 7' and restant[0]['Localisation'] == 'Hall'

        # --- contrôle : même date refusée, 10 jours plus tard et rapport du même nom : confirmation
        pg.click('#retour'); pg.click('[data-action="controle"]')
        pg.select_option('#c0', '1'); pg.select_option('#c1', '1')
        pg.fill('#c2', '2026-09-02'); pg.dispatch_event('#c2', 'change'); pg.wait_for_timeout(150)
        assert 'Déjà enregistré' in pg.inner_text('#verif')
        pg.fill('#c2', '2026-09-12'); pg.dispatch_event('#c2', 'change')
        pg.set_input_files('#c4', str(PDF)); pg.wait_for_timeout(200)
        texte = pg.inner_text('#verif')
        assert 'quelques jours près' in texte and 'déjà dans la base' in texte
        assert pg.is_disabled('#enregistrer')
        pg.check('#confirme'); assert not pg.is_disabled('#enregistrer')
        avant = len(lignes(pg, 'Controles', 'true'))
        pg.click('#enregistrer'); pg.wait_for_selector(OK)
        nouveau = lignes(pg, 'Controles', 'true')
        assert len(nouveau) == avant + 1 and nouveau[-1]['Rapport'] == ['L', 42]

        # --- anomalie : famille déduite, identique refusée, très proche à confirmer
        pg.click('#retour'); pg.click('[data-action="anomalie"]')
        pg.select_option('#c0', '1'); pg.wait_for_timeout(100)
        repères = pg.eval_on_selector_all('#c1 option', 'os => os.map((o) => o.textContent)')
        assert 'P1' not in repères and 'PORTAIL-1' in repères               # seulement les équipements du site choisi
        pg.select_option('#c1', '4'); pg.select_option('#c2', 'Majeure'); pg.fill('#c3', 'Bord palpeur inopérant côté rue')
        pg.click('#enregistrer'); pg.wait_for_selector(OK)
        a = lignes(pg, 'Anomalies', 'x.Equipement === 4')
        assert len(a) == 1 and a[0]['Famille'] == 1 and a[0]['Statut'] == 'Ouverte'
        pg.select_option('#c1', '4'); pg.select_option('#c2', 'Majeure')
        pg.fill('#c3', 'bord palpeur INOPERANT cote rue'); pg.wait_for_timeout(150)
        assert 'Déjà enregistré' in pg.inner_text('#verif')
        pg.fill('#c3', 'Le bord palpeur est inopérant côté rue'); pg.wait_for_timeout(150)
        assert 'très proche' in pg.inner_text('#verif') and pg.is_disabled('#enregistrer')

        # --- site existant écrit autrement
        pg.click('#retour'); pg.click('[data-action="site"]')
        pg.fill('#c0', 'college les tilleuls (DEMO)'); pg.fill('#c1', 'ville exemple'); pg.wait_for_timeout(150)
        assert 'Déjà enregistré' in pg.inner_text('#verif')
        nav.close()
    assert not erreurs, erreurs


def test_colonnes_absentes_signalees(tmp_path):
    T = donnees()
    del T['Equipements']['Localisation']
    del T['Controles']
    with pw.sync_playwright() as p:
        nav = p.chromium.launch()
        pg = nav.new_page()
        pg.goto(page_widget(tmp_path, T))
        pg.wait_for_selector('[data-action="equipement"]')
        pied = pg.inner_text('#pied')
        assert 'Equipements.Localisation' in pied and 'table Controles' in pied
        assert pg.locator('[data-action="controle"]').count() == 0
        pg.click('[data-action="equipement"]')
        assert pg.locator('#c3').count() == 0                             # le champ absent n'est pas proposé
        nav.close()
