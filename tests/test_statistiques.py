# SPDX-License-Identifier: EUPL-1.2
"""Modèles « statistiques » et « carte des séances », et script preparer_territoire.py.

- les deux formes de table (1 ligne = 1 séance, 1 ligne = 1 présence) donnent les mêmes chiffres ;
- chaque onglet s'affiche sans erreur ; le PDF est valide et ne contient jamais un nom de participant ;
- secret statistique : aucun effectif de personnes entre 1 et le seuil n'est affiché sur les cartes ;
- dates à vérifier : la date saisie par l'humain est écrite dans le bon format, puis relue ;
- fond de carte : territoire fictif, GeoJSON + référentiel, injection dans un widget.
Toutes les données sont fictives.
"""
import json
import pathlib
import re
import subprocess
import sys
import zlib

import pytest

pw = pytest.importorskip('playwright.sync_api')
RACINE = pathlib.Path(__file__).resolve().parent.parent / 'construire-base-grist'
W = RACINE / 'assets' / 'widgets-modeles'
SCRIPT = RACINE / 'scripts' / 'preparer_territoire.py'
ONGLETS = ('dash', 'med', 'loi', 'terr', 'cartes')


def texte_pdf(pdf):
    out = []
    for m in re.finditer(rb'stream\n(.*?)\nendstream', pdf, re.S):
        try:
            out.append(zlib.decompress(m.group(1)).decode('latin-1'))
        except zlib.error:
            out.append(m.group(1).decode('latin-1', 'ignore'))
    return '\n'.join(out)


def chiffres(pg):
    return pg.eval_on_selector_all('.kpi-v', 'ks => ks.map((k) => k.textContent.trim())')


@pytest.fixture(scope='module')
def nav():
    with pw.sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()


def ouvrir(nav, url):
    pg = nav.new_page(viewport={'width': 1400, 'height': 1000}, accept_downloads=True, reduced_motion='reduce')
    erreurs = []
    pg.on('pageerror', lambda e: erreurs.append(str(e)))
    pg.route(re.compile(r'https://(data\.geopf\.fr|tile\.openstreetmap\.org)/.*'), lambda r: r.abort())   # tuiles : inutiles ici
    pg.goto(url, wait_until='domcontentloaded')
    pg.wait_for_timeout(900)
    return pg, erreurs


def test_deux_formes_de_table_memes_chiffres_et_onglets(nav):
    vus = {}
    for forme in ('1', 'presence'):
        pg, erreurs = ouvrir(nav, (W / 'statistiques.html').as_uri() + '?demo=' + forme)
        for onglet in ONGLETS:
            pg.click(f'[data-tab={onglet}]')
            pg.wait_for_timeout(250)
            assert pg.locator('.fatal').count() == 0, (forme, onglet, pg.inner_text('#app')[:300])
            assert pg.locator('.card').count() >= 3, (forme, onglet)
            vus[(forme, onglet)] = chiffres(pg)
        assert not erreurs, erreurs
        pg.close()
    for onglet in ONGLETS:
        assert vus[('1', onglet)] == vus[('presence', onglet)], onglet


def test_pdf_valide_sans_aucun_nom_de_participant(nav):
    pg, erreurs = ouvrir(nav, (W / 'statistiques.html').as_uri() + '?demo=1')
    for onglet in ONGLETS:
        pg.click(f'[data-tab={onglet}]')
        pg.wait_for_timeout(200)
        if onglet == 'loi':                              # fiche d'un participant et liste des plus assidus : affichées…
            pg.fill('.pf-i', 'Personne 001')
            pg.dispatch_event('.pf-i', 'change')
            pg.wait_for_timeout(300)
            assert 'Identité et parcours' in pg.inner_text('#app') and 'plus assidus' in pg.inner_text('#app')
        with pg.expect_download() as d:
            pg.click('[data-pdf]')
        pdf = pathlib.Path(d.value.path()).read_bytes()
        assert pdf.startswith(b'%PDF-1.4') and pdf.rstrip().endswith(b'%%EOF')
        t = texte_pdf(pdf)
        assert '/Type /Page' in pdf.decode('latin-1') and 'Votre organisation' in t, onglet
        assert not re.search(r'Personne \d{3}', t), onglet  # … jamais exportées
    assert not erreurs, erreurs
    pg.close()


def test_secret_statistique_sur_les_cartes(nav):
    pg, _ = ouvrir(nav, (W / 'statistiques.html').as_uri() + '?demo=1')
    pg.click('[data-tab=cartes]')
    pg.select_option('[data-mopt=level]', 'commune')
    pg.select_option('[data-mopt=ind]', 'presents')
    pg.wait_for_timeout(300)
    seuil = pg.evaluate('SEUIL')
    for v in pg.eval_on_selector_all('[data-mapid="1"] .rk-v', 'vs => vs.map((x) => x.textContent.trim())'):
        n = v.replace(' ', '').replace(' ', '')
        assert not (n.isdigit() and 0 < int(n) < seuil), v
    for tip in pg.eval_on_selector_all('path.mc[data-tip]', 'ps => ps.map((p) => p.getAttribute("data-tip"))'):
        m = re.search(r'Personnes présentes : (\d+)', tip)
        assert not (m and 0 < int(m.group(1)) < seuil), tip
    pg.close()


def test_date_corrigee_ecrite_puis_relue(nav, tmp_path):
    lignes = [{'id': 1, 'Date': '31/02/2024', 'Commune': 'Commune fictive', 'Statut': 'Réalisé', 'Theme': 'Tablette', 'Participant_1': 'Personne 1', '1_Presence': 'Présent'},
              {'id': 2, 'Date': ['d', 1704067200], 'Commune': 'Commune fictive', 'Statut': 'Réalisé', 'Theme': 'Tablette', 'Participant_1': 'Personne 2', '1_Presence': 'Absent'}]
    simu = ("<script>window.ECRIT=[];window.LIGNES=" + json.dumps(lignes) + ";window.grist={ready(){},onOptions(){},setOptions(){},"
            "onRecords(cb){window.CB=cb;setTimeout(()=>cb(window.LIGNES),50)},docApi:{fetchTable:async()=>{throw new Error('x')}},"
            "getTable:()=>({update:async(l)=>{window.ECRIT.push(...l);for(const x of l){const r=window.LIGNES.find(y=>y.id===x.id);Object.assign(r,x.fields)}"
            ";setTimeout(()=>window.CB(window.LIGNES),50)}})};</script>")
    f = tmp_path / 'statistiques.html'
    f.write_text((W / 'statistiques.html').read_text(encoding='utf-8').replace('<script src="grist-plugin-api.js"></script>', simu), encoding='utf-8')
    pg, erreurs = ouvrir(nav, f.as_uri())
    assert 'Dates à vérifier (1)' in pg.inner_text('#app')
    pg.fill('input.datefix', '2024-02-29')
    pg.click('[data-datefix]')
    pg.wait_for_timeout(3200)
    assert pg.evaluate('window.ECRIT') == [{'id': 1, 'fields': {'Date': '2024-02-29'}}]   # colonne texte : écrite en texte
    assert 'Dates à vérifier' not in pg.inner_text('#app') and 'Relecture' not in pg.inner_text('#pdfmsg')
    assert not erreurs, erreurs
    pg.close()


def test_carte_des_seances(nav, tmp_path):
    src = (W / 'carte-seances.html').read_text(encoding='utf-8')
    a = src.index('const TERRITOIRE = ') + len('const TERRITOIRE = ')
    T = json.loads(src[a:src.index(';\n', a)])
    noms = [v[0] for v in T['communes'].values()][:6]
    n = 24
    seances = {'id': list(range(1, n + 1)), 'Date': [1.7e9 + k * 86400 * 9 for k in range(n)], 'Statut': ['Réalisé'] * (n - 1) + ['Annulé'],
               'Commune': [noms[k % 6] if k % 7 else 'Ville inconnue' for k in range(n)], 'Theme': ['Tablette'] * n, 'Intervenant': ['Intervenant A'] * n, 'Nb_Inscrits': [5] * n}
    simu = "<script>window.grist={ready(){},onRecords(){},setCursorPos(){},docApi:{fetchTable:async(t)=>{if(t==='Seances')return " + json.dumps(seances) + ";throw new Error('absente')}}};</script>"
    f = tmp_path / 'carte.html'
    f.write_text(src.replace('<script src="grist-plugin-api.js"></script>', simu), encoding='utf-8')
    pg, erreurs = ouvrir(nav, f.as_uri())
    pg.select_option('#f-periode', 'tout')
    pg.wait_for_timeout(800)
    assert re.search(r'^\d+ séances · \d+ lieux · \d+ sans position', pg.inner_text('#compte'))
    pg.select_option('#f-niveau', T['niveaux'][0]['k'])
    pg.wait_for_timeout(800)
    assert 'intercommunalit' in pg.inner_text('#compte')
    pg.click('#b-diag')
    pg.wait_for_timeout(500)
    assert 'commune non reconnue : 4' in pg.input_value('#diag-out')
    assert not erreurs, erreurs
    pg.close()


def lancer(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True)


def bloc(chemin):
    s = pathlib.Path(chemin).read_text(encoding='utf-8')
    a = s.index('const TERRITOIRE = ') + len('const TERRITOIRE = ')
    return json.loads(s[a:s.index(';\n', a)])


def test_territoire_fictif(tmp_path):
    r = lancer('--exemple', '--sortie', tmp_path / 't.js')
    assert r.returncode == 0, r.stderr
    T = bloc(tmp_path / 't.js')
    assert len(T['communes']) > 40 and [n['k'] for n in T['niveaux']] == ['epci', 'canton']
    assert T['contour'] and all(T['frontieres'][k] for k in ('epci', 'canton'))
    assert set(T['contours']) == set(T['communes']) == set(T['centres'])


def test_territoire_depuis_geojson_et_referentiel(tmp_path):
    feats = []
    for i in range(3):                                   # trois carrés côte à côte, deux intercommunalités
        x = 1 + i * .1
        feats.append({'type': 'Feature', 'properties': {'code': f'9900{i + 1}', 'nom': f'Commune {i + 1}', 'population': 100 * (i + 1), 'codeEpci': 'A' if i < 2 else 'B', 'nom_epci': 'CC A' if i < 2 else 'CC B'},
                      'geometry': {'type': 'Polygon', 'coordinates': [[[x, 45], [x + .1, 45], [x + .1, 45.1], [x, 45.1], [x, 45]]]}})
    (tmp_path / 'c.geojson').write_text(json.dumps({'type': 'FeatureCollection', 'features': feats}), encoding='utf-8')
    (tmp_path / 'ref.csv').write_text('Code_INSEE;Secteur\n99001;Nord\n99002;Sud\n99003;Sud\n', encoding='utf-8')
    w = tmp_path / 'w.html'
    w.write_text('<script>\n/* TERRITOIRE:DEBUT */\nconst TERRITOIRE = {};\n/* TERRITOIRE:FIN */\n</script>', encoding='utf-8')
    r = lancer('--geojson', tmp_path / 'c.geojson', '--nom', 'Essai', '--referentiel', tmp_path / 'ref.csv', '--niveau', 'secteur=Secteur', '--widget', w)
    assert r.returncode == 0, r.stderr
    T = bloc(w)
    assert T['nom'] == 'Essai' and [n['k'] for n in T['niveaux']] == ['epci', 'secteur']
    assert T['communes']['99002'] == ['Commune 2', 200, {'epci': 'A', 'secteur': 'Sud'}]
    assert len(T['frontieres']['epci']) == 1 and len(T['frontieres']['secteur']) == 1   # une seule limite intérieure à chaque niveau
    assert T['groupes']['epci']['A']['n'] == 'CC A'
    r = lancer('--exemple', '--widget', tmp_path / 'c.geojson')
    assert r.returncode != 0 and 'repères' in (r.stdout + r.stderr)
