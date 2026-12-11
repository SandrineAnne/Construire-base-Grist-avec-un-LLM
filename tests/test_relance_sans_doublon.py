"""Non-régression : relancer l'analyse d'un même rapport remplace la précédente, sans doublon.

Scénario joué sur le rapport fictif fourni (assets/exemples/rapport-fictif-portes.pdf), avec le Grist simulé
de scripts/tester_widget.py (applyUserActions modifie vraiment les tables simulées) :
1. première analyse et enregistrement ;
2. le bureau suit deux anomalies (statut, commentaire) et en saisit une à la main ;
3. relance : tout est reconnu ; un constat corrigé, trois décochés, dont un passé « En cours » par un collègue
   pendant que la page reste ouverte ; double clic sur « Enregistrer » ;
4. troisième passage sans rien toucher.

Lancer : python3 -m pytest tests/test_relance_sans_doublon.py -q  (nécessite playwright)
"""
import json
import pathlib
import sys

import pytest

pw = pytest.importorskip('playwright.sync_api')
RACINE = pathlib.Path(__file__).resolve().parent.parent / 'construire-base-grist'
sys.path.insert(0, str(RACINE / 'scripts'))
import tester_widget  # noqa: E402

ATTENTE = '[role=status]:has-text("Annulable")'
ANOMALIES = """(() => { const t = T.Anomalies; return t.id.map((id, i) => ({ id, Controle: t.Controle[i], Statut: t.Statut[i],
  Description: t.Description[i], Suite: t.Suite[i] })).filter((x) => x.Controle === 2); })()"""


def page_widget(tmp_path):
    T = json.loads((RACINE / 'assets/exemples/donnees-test-fictives.json').read_text(encoding='utf-8'))
    simu = ('<script>window.T=' + json.dumps(T, ensure_ascii=False) + ';window.CREES=[];window.MODIFIEES=[];window.SUPPRIMES=[];window.APPELS=0;'
            + tester_widget.ACTIONS_SIMULEES +
            'try{localStorage.setItem("guichet-unique-pem-vu","1")}catch(e){};window.grist={ready(){},onRecord(){},onRecords(cb){setTimeout(()=>cb([]),50)},setCursorPos(){},'
            'docApi:{fetchTable:async(n)=>{if(!T[n])throw new Error("table inconnue "+n);return JSON.parse(JSON.stringify(T[n]))},'
            'applyUserActions:async(a)=>{APPELS++;await new Promise((r)=>setTimeout(r,300));return appliquerActions(a)},'
            'getAccessToken:async()=>({token:"x",baseUrl:"https://grist.simule/api/docs/d"})},getTable:()=>({})};</script>')
    html = (RACINE / 'assets/widgets-modeles/analyseur-pdf.html').read_text(encoding='utf-8')
    f = tmp_path / 'analyseur.html'
    f.write_text('<meta charset="utf-8">\n' + html.replace('<script src="grist-plugin-api.js"></script>', simu), encoding='utf-8')
    return f.as_uri()


def test_relancer_une_analyse_remplace_la_precedente(tmp_path):
    pdf = (RACINE / 'assets/exemples/rapport-fictif-portes.pdf').read_bytes()
    with pw.sync_playwright() as p:
        nav = p.chromium.launch()
        pg = nav.new_context(ignore_https_errors=True).new_page()
        erreurs = []
        pg.on('pageerror', lambda e: erreurs.append(str(e)))
        pg.route('https://grist.simule/**', lambda r: r.fulfill(status=200, body=pdf, headers={'Content-Type': 'application/pdf', 'Access-Control-Allow-Origin': '*'}))
        pg.goto(page_widget(tmp_path))
        pg.wait_for_selector('[data-pj]')

        # 1. première analyse
        pg.click('[data-pj]'); pg.wait_for_selector('.anom', timeout=60000)
        n = pg.locator('.anom').count()
        assert n >= 5
        pg.click('#enregistrer'); pg.wait_for_selector(ATTENTE, timeout=20000)
        a1 = pg.evaluate(ANOMALIES)
        assert len(a1) == n
        ids = [x['id'] for x in a1]

        # 2. le bureau suit deux anomalies et en saisit une à la main
        pg.evaluate(f"""(() => {{ const t = T.Anomalies;
          t.Statut[t.id.indexOf({ids[0]})] = 'En cours';
          t.Suite[t.id.indexOf({ids[1]})] += ' Devis demandé au mainteneur.';
          t.id.push(500); Object.keys(t).forEach((c) => {{ if (c !== 'id') t[c].push(null); }});
          const k = t.id.length - 1; t.Controle[k] = 2; t.Statut[k] = 'Ouverte';
          t.Description[k] = 'Serrure de la porte du local technique à reprendre'; t.Suite[k] = 'Vu par le gardien'; }})()""")

        # 3. relance de la même analyse
        pg.click('[data-pj]'); pg.wait_for_selector('.anom', timeout=60000); pg.wait_for_timeout(500)
        assert 'remplace' in pg.inner_text('body')
        assert f'0 ajout(s), {n} mise(s) à jour, 0 retrait(s)' in pg.inner_text('#enregistrer')
        ta = pg.locator('.anom[data-i="0"] textarea')
        ta.fill(ta.input_value() + ' (texte corrigé)'); ta.dispatch_event('change'); pg.wait_for_timeout(300)
        for i in (1, 3):
            pg.locator(f'.anom[data-i="{i}"] input[data-champ="garder"]').uncheck(); pg.wait_for_timeout(300)
        pg.evaluate(f"(() => {{ const t = T.Anomalies; t.Statut[t.id.indexOf({ids[4]})] = 'En cours'; }})()")
        pg.locator('.anom[data-i="4"] input[data-champ="garder"]').uncheck(); pg.wait_for_timeout(300)
        pg.dblclick('#enregistrer'); pg.wait_for_selector(ATTENTE, timeout=20000); pg.wait_for_timeout(800)
        a2 = {x['id']: x for x in pg.evaluate(ANOMALIES)}
        assert pg.evaluate('APPELS') == 2, 'le double clic a écrit deux fois'
        assert ids[3] not in a2, 'constat décoché non suivi : doit être retiré'
        assert a2[ids[0]]['Statut'] == 'En cours' and a2[ids[0]]['Description'].endswith('(texte corrigé)')
        assert 'Devis demandé' in a2[ids[1]]['Suite'], 'anomalie suivie (commentaire) : doit être gardée avec son commentaire'
        assert a2[ids[4]]['Statut'] == 'En cours', 'statut changé pendant que la page était ouverte : doit être vu'
        assert a2[500]['Suite'] == 'Vu par le gardien' and a2[500]['Statut'] == 'Ouverte', 'anomalie saisie à la main : intacte'
        descriptions = [x['Description'] for x in a2.values()]
        assert len(descriptions) == len(set(descriptions)), 'doublon'
        assert pg.evaluate('T.Anomalies.id.filter((id, i) => T.Anomalies.Controle[i] !== 2).length') == 4

        # 4. troisième passage : le constat retiré est reproposé, rien d'autre ne bouge
        pg.click('[data-pj]'); pg.wait_for_selector('.anom', timeout=60000); pg.wait_for_timeout(500)
        assert f'1 ajout(s), {n - 1} mise(s) à jour, 0 retrait(s)' in pg.inner_text('#enregistrer')
        pg.click('#enregistrer'); pg.wait_for_selector(ATTENTE, timeout=20000); pg.wait_for_timeout(500)
        assert len(pg.evaluate(ANOMALIES)) == n + 1
        nav.close()
    assert not erreurs, erreurs
