# SPDX-License-Identifier: EUPL-1.2
"""Base « budget-collectivite » : ses trois écrans dans un Grist simulé, avec ses données fictives.
- le budget fictif se tient : équilibré, décision modificative votée comprise dans le voté, aucun lien vers une ligne absente ;
- les trois écrans affichent les mêmes totaux que les données, dépenses et recettes jamais additionnées ;
- un besoin saisi par une direction arrive dans la table, puis dans la consolidation ;
- des données piégées partout : rien n'est exécuté ; un écran sans extraction dit quoi faire."""
import decimal
import json
import pathlib
import re
import sys

import pytest

pw = pytest.importorskip('playwright.sync_api')
SKILL = pathlib.Path(__file__).resolve().parent.parent / 'construire-base-grist'
sys.path.insert(0, str(SKILL / 'scripts'))
import fabriquer_base  # noqa: E402
import tester_widget  # noqa: E402

B = json.loads((SKILL / 'assets/bases-types/budget-collectivite.json').read_text(encoding='utf-8'))
TOUT = json.dumps(B['donnees_fictives'])
F, PIEGE = B['donnees_fictives'], '"><img src=x onerror="window.__xss=1">\'</script>'
STRUCTURE = {'Cle', 'Code', 'Nom', 'Libelle', 'Perimetre', 'Contenu', 'Fichier'}               # codes, noms qui servent de lien, JSON : gardés pour que les écrans s'ouvrent


def somme(col, sens, **si):
    return sum(k.get(col, 0) for k in F['Cles'] if k['Sens'] == sens and all(k[a] == b for a, b in si.items()))


def tables(piege=False):
    """Les tables telles que Grist les envoie, colonnes calculées comprises."""
    cle = {t['id']: next((c['id'] for c in t['colonnes'] if c.get('cle')), None) for t in B['tables']}
    num = {t: {l.get(c): i for i, l in enumerate(F.get(t, []), 1)} for t, c in cle.items()}
    T = {}
    for t in B['tables']:
        L = F.get(t['id'], []); T[t['id']] = {'id': list(range(1, len(L) + 1))}
        for c in t['colonnes']:
            v = []
            for i, l in enumerate(L):
                x = l.get(c['id'])
                if c['type'].startswith('RefList:'):
                    x = ['L'] + [num[c['type'][8:]][y] for y in x or []]
                elif c['type'].startswith('Ref:'):
                    x = num[c['type'][4:]].get(x, 0) if isinstance(x, str) else x or 0
                elif c['type'] in ('Date', 'DateTime'):
                    x = fabriquer_base.en_date(x, None) if x else None
                elif piege and c['type'] == 'Text' and c['id'] not in STRUCTURE:
                    x = f'{PIEGE} {i}'
                elif piege and c['id'] == 'Nom' and t['id'] in ('Commissions', 'Organisation'):
                    x = PIEGE
                v.append(x if x is not None else ('' if c['type'] in ('Text', 'Choice') else None))
            T[t['id']][c['id']] = v
    K = T['Cles']; pol = {i: T['Actions']['Politique'][i - 1] for i in T['Actions']['id']}
    K['Politique'] = [pol[a] for a in K['Action']]
    P = T['Propositions']
    P['Commission'] = [K['Commission'][x - 1] for x in P['Ligne']]; P['Reference'] = [f'P-{i:03}' for i in P['id']]
    P['Montant_actuel'] = [K['Vote_2027'][x - 1] for x in P['Ligne']]; P['Montant_demande'] = [a + b for a, b in zip(P['Montant_actuel'], P['Ajustement_demande'])]
    return T


def ouvrir(p, tmp_path, ecran, T, attendre):
    simu = ('<script>window.T=' + json.dumps(T, ensure_ascii=False).replace('</', '<\\/') + ';window.CREES=[];window.SUPPRIMES=[];' + tester_widget.ACTIONS_SIMULEES +
            'window.confirm=()=>true;window.grist={ready(){},onRecord(){},onRecords(f){setTimeout(()=>f([]),0)},setCursorPos(){},getTable:()=>({}),docApi:{fetchTable:async(n)=>{if(!T[n])throw new Error("KeyError "+n);return JSON.parse(JSON.stringify(T[n]))},'
            'applyUserActions:async(a)=>appliquerActions(a),getAccessToken:async()=>({token:"x",baseUrl:"https://grist.simule/api/docs/d"})}};</script>')
    html = fabriquer_base.code_widget(f'budget-collectivite/{ecran}.html', None)
    assert html.count('<script src="grist-plugin-api.js"></script>') == 1
    f = tmp_path / f'{ecran}.html'; f.write_text(html.replace('<script src="grist-plugin-api.js"></script>', simu), encoding='utf-8')
    nav = p.chromium.launch(); pg = nav.new_page(viewport={'width': 1300, 'height': 900}, locale='fr-FR'); er = []; reseau = []
    pg.on('pageerror', lambda e: er.append(str(e))); pg.on('request', lambda r: reseau.append(r.url) if r.url.startswith('http') else None)
    pg.goto(f.as_uri()); pg.wait_for_selector(attendre, timeout=15000); pg.wait_for_timeout(300)
    return nav, pg, er, reseau


def toute_la_collectivite(pg):
    pg.click('.tous-l [data-choixdir=all]'); pg.wait_for_timeout(300)
    if pg.locator('#visite:not([hidden]) [data-visite=fin]').count():                                   # la visite guidée de la première fois
        pg.locator('#visite [data-visite=fin]').first.click()


def propre(t):
    return re.sub(r'[\u202f\u00a0\s]+', ' ', t)


def millions(v):
    return str((decimal.Decimal(v) / 1000000).quantize(decimal.Decimal('0.1'), decimal.ROUND_HALF_UP)).replace('.', ',') + ' M€'        # arrondi du navigateur


def test_budget_fictif_coherent():
    assert somme('BP_2027', 'D') == somme('BP_2027', 'R')                                       # un budget est voté en équilibre
    dm = {}
    for p in F['Propositions']:
        k = next(k for k in F['Cles'] if k['Cle'] == p['Ligne'])                                  # aucune proposition sur une ligne absente
        assert (p['Direction'], p['Action'], p['Sens'], p['Section']) == (k['Direction'], k['Action'], k['Sens'], k['Section']), p['Objet']
        if p['Budget'] == 'DM n° 1 2027' and p['Etat'] == 'Inscrite':
            dm[p['Ligne']] = dm.get(p['Ligne'], 0) + p['Ajustement_retenu']
    for k in F['Cles']:
        assert k['Vote_2027'] == k['BP_2027'] + dm.get(k['Cle'], 0), k['Cle']                          # la DM votée est dans le voté, une seule fois
        assert k['Action'].startswith(tuple(a['Code'] for a in F['Politiques']))
    assert len({k['Cle'] for k in F['Cles']}) == len(F['Cles']) and 'fictif' in F['Chargements'][0]['Fichier'].lower() + 'fictif' * ('fictives' in F['Chargements'][0]['Fichier'])


def test_ecran_des_directions(tmp_path):
    with pw.sync_playwright() as p:
        nav, pg, er, reseau = ouvrir(p, tmp_path, 'directions', tables(), '.tous-l [data-choixdir=all]')
        assert pg.locator('.dirs button').count() == len(F['Directions'])
        toute_la_collectivite(pg); pg.wait_for_timeout(300)
        assert f"{millions(somme('Vote_2027', 'D'))}" in propre(pg.inner_text('#vue'))
        for sens, mot in (('D', 'dépenses'), ('R', 'recettes')):                                     # même total que les données, année par année, sans mélange
            pg.click('[data-v=tendances]'); pg.click(f'[data-tsens={sens}]'); t = propre(pg.inner_text('.tr-hero'))
            assert mot in t and millions(somme('Vote_2027', sens)) in t, t
            valeurs = propre(' '.join(pg.eval_on_selector_all('.tr-an text', 'L => L.map((x) => x.textContent)')))
            for an in range(2019, 2027):
                assert millions(somme(f'Realise_{an}', sens))[:-3] in valeurs, (sens, an, valeurs)
        # une direction : ses lignes seulement ; un besoin noté arrive dans la table, avec la bonne ligne et le bon budget
        pg.click('#b-dir'); pg.fill('#q-dir', 'infrastructures'); pg.wait_for_function("() => [...document.querySelectorAll('.dirs button')].filter((x) => !x.hidden && x.offsetParent).length === 1")   # le filtre a fini
        pg.wait_for_timeout(1500); assert pg.input_value('#q-dir') == 'infrastructures' and pg.locator('.dirs button:visible').count() == 1                                                     # la base se relit entre-temps : la recherche reste
        pg.locator('.dirs button:visible').click(); pg.wait_for_timeout(200)
        d = 'Direction des routes et des infrastructures'
        assert millions(somme('Vote_2027', 'D', Direction=d)) in propre(pg.inner_text('#vue'))
        for v in ('lignes', 'attention', 'dm', 'bp'):
            pg.click(f'[data-v={v}]'); pg.wait_for_timeout(80)
        assert 'Carburants' in pg.evaluate("() => { document.querySelector('[data-v=attention]').click(); return document.querySelector('#vue').innerText; }")
        assert not er and not reseau, (er[:3], reseau[:3])
        nav.close()


def test_consolidation_et_syntheses(tmp_path):
    with pw.sync_playwright() as p:
        nav, pg, er, reseau = ouvrir(p, tmp_path, 'consolidation', tables(), '#ong button')
        P = [x for x in F['Propositions'] if x['Budget'] == 'DM n° 2 2027' and x['Etat'] not in ('Brouillon', 'Écartée par la direction')]
        pg.click('#ong button:has-text("DM n° 2")'); t = propre(pg.inner_text('#vue'))
        ecart = sum(x['Ajustement_demande'] * (1 if x['Sens'] == 'R' else -1) for x in P)
        assert f'{len(P)} propositions' in t and f'{abs(ecart):,}'.replace(',', ' ') in t, t[:400]                        # brouillons laissés de côté, recettes moins dépenses
        assert not er and not reseau; nav.close()
        nav, pg, er, reseau = ouvrir(p, tmp_path, 'syntheses', tables(), '.cadre-f')
        docs, coms = (pg.eval_on_selector_all(f'[data-{x}]', f'L => L.map((e) => e.dataset.{x})') for x in ('doc', 'com'))
        assert len(docs) == 5 and len(coms) == 1 + len(F['Commissions'])
        for d in docs:
            for c in coms:
                pg.click(f'[data-doc="{d}"]'); pg.click(f'[data-com="{c}"]'); t = pg.inner_text('#vue')
                assert not re.search(r'NaN|undefined|Infinity', t), (d, c)
        with pg.expect_download() as f:                                                                     # un rapport en Word, complet
            pg.click('[data-vue=rap]'); pg.locator('[data-word1]').first.click()
        import zipfile
        z = zipfile.ZipFile(f.value.path()); xml = ''.join(z.read(n).decode('utf-8') for n in z.namelist() if n.endswith('.xml'))                    # l'en-tête est dans sa propre partie
        assert 'DEUX-VALLÉES' in xml and 'NaN' not in xml and 'undefined' not in xml
        assert not er and not reseau, (er[:3], reseau[:3]); nav.close()


@pytest.mark.parametrize('ecran, attendre', [('directions', '.tous-l [data-choixdir=all]'), ('consolidation', '#ong button'), ('syntheses', '.cadre-f')])
def test_aucune_injection(tmp_path, ecran, attendre):
    with pw.sync_playwright() as p:
        nav, pg, er, _ = ouvrir(p, tmp_path, ecran, tables(piege=True), attendre)
        if ecran == 'directions':
            toute_la_collectivite(pg)
            for v in ('accueil', 'lignes', 'attention', 'tendances', 'dm', 'bp'):
                pg.click(f'[data-v={v}]'); pg.wait_for_timeout(120)
                if v == 'lignes':
                    pg.evaluate("document.querySelectorAll('.th > .h').forEach((x) => x.click())"); pg.locator('.li[data-ligne]').first.click(); pg.wait_for_timeout(150); pg.keyboard.press('Escape')
                    if pg.locator('#tiroir:not([hidden]) .fermer').count():
                        pg.click('#tiroir .fermer')
                for e in ('2', '3'):
                    if v in ('dm', 'bp') and pg.locator(f'.etapes [data-etape="{e}"]').count():
                        pg.click(f'.etapes [data-etape="{e}"]')
        elif ecran == 'consolidation':
            for i in range(pg.locator('#ong [data-bud]').count()):
                pg.locator('#ong [data-bud]').nth(i).click(); pg.click('[data-a=tout]')
                for j in range(min(3, pg.locator('[data-p]').count())):
                    pg.locator('[data-p]').nth(j).click()
        else:
            for v in ('syn', 'rap'):
                pg.click(f'[data-vue={v}]')
                for d in pg.eval_on_selector_all('[data-doc]', 'L => L.map((e) => e.dataset.doc)'):
                    if pg.locator(f'[data-doc="{d}"]').count():
                        pg.click(f'[data-doc="{d}"]'); pg.wait_for_timeout(60)
                if pg.locator('[data-red]').count():
                    pg.locator('[data-red]').first.click(); pg.wait_for_timeout(100)
        pg.wait_for_timeout(300)
        assert pg.evaluate('window.__xss') is None and pg.locator('img[src="x"]').count() == 0 and not er, er[:3]
        nav.close()


def test_base_vide_dit_quoi_faire(tmp_path):
    T = tables(); T['Cles'] = {c: [] for c in T['Cles']}
    with pw.sync_playwright() as p:
        nav, pg, _, _ = ouvrir(p, tmp_path, 'directions', T, '#vue:has-text("Lignes de crédits")')
        assert 'extraction' in pg.inner_text('#vue'); nav.close()


def test_ecrans_sans_reglage_en_dur():
    """Aucun code d'action ni de politique d'une vraie collectivité dans le code : tout vient des tables."""
    for f in ('directions', 'consolidation', 'syntheses'):
        s = (SKILL / f'assets/bases-types/budget-collectivite/{f}.html').read_text(encoding='utf-8')
        assert not [c for c in re.findall(r'\b[A-Z]\d{4,7}\b', s) if c not in TOUT], f                       # un exemple cité vient des données fictives
