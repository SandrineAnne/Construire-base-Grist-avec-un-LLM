# SPDX-License-Identifier: EUPL-1.2
"""Modèle « planning d'équipe » (données fictives).

- démonstration : les trois onglets s'affichent, le nombre de présents par équipe est juste ;
- dans Grist (simulé, écritures gardées) :
  - enregistrer deux fois les mêmes jours ne crée aucun doublon ;
  - une ligne créée au même instant par un collègue est réunie à la plus ancienne ;
  - matin puis après-midi : une seule ligne avec les deux demi-journées ;
  - effacer retire la ligne ; annuler rétablit l'état d'avant ;
  - base « en texte » (agent, code et date écrits en texte, structure non lue) : écrit des textes ;
- une couleur de code qui n'est pas un code hexadécimal n'entre jamais dans la page.
"""
import datetime
import json
import pathlib
import re

import pytest

pw = pytest.importorskip('playwright.sync_api')
WIDGET = pathlib.Path(__file__).resolve().parent.parent / 'construire-base-grist' / 'assets' / 'widgets-modeles' / 'planning-equipe.html'


@pytest.fixture(scope='module')
def nav():
    with pw.sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()


def ouvrir(nav, url):
    pg = nav.new_page(viewport={'width': 1400, 'height': 950}, reduced_motion='reduce')
    erreurs = []
    pg.on('pageerror', lambda e: erreurs.append(str(e)))
    pg.goto(url, wait_until='domcontentloaded')
    pg.wait_for_selector('table.g, .banner', timeout=15000)
    pg.wait_for_timeout(200)
    return pg, erreurs


def tables_demo(nav):
    pg, _ = ouvrir(nav, WIDGET.as_uri() + '?demo=1')
    T = json.loads(pg.evaluate('JSON.stringify(DEMO())'))
    pg.close()
    return T


def page_grist(tmp_path, T, nom='w.html'):
    simu = ('<script>window.T=' + json.dumps(T) + ';window.ECRIT=[];'
            'function _op(t){const C=()=>Object.keys(T[t]).filter(k=>k!=="id");return{'
            'create:async(L)=>{L=Array.isArray(L)?L:[L];window.ECRIT.push(["create",t,L]);return L.map(r=>{const id=Math.max(0,...T[t].id)+1;T[t].id.push(id);for(const c of C())T[t][c].push(r.fields[c]===undefined?null:r.fields[c]);return{id}})},'
            'update:async(L)=>{L=Array.isArray(L)?L:[L];window.ECRIT.push(["update",t,L]);for(const r of L){const i=T[t].id.indexOf(r.id);for(const c in r.fields)if(T[t][c])T[t][c][i]=r.fields[c]}},'
            'destroy:async(ids)=>{window.ECRIT.push(["destroy",t,ids]);for(const id of ids){const i=T[t].id.indexOf(id);if(i>=0)for(const c of Object.keys(T[t]))T[t][c].splice(i,1)}}}}'
            'window.grist={ready(){},onRecords(cb){setTimeout(()=>cb([]),30)},docApi:{fetchTable:async(n)=>{if(!T[n])throw new Error("table inconnue "+n);return JSON.parse(JSON.stringify(T[n]))}},getTable:(t)=>_op(t)};</script>')
    f = tmp_path / nom
    f.write_text(WIDGET.read_text(encoding='utf-8').replace('<script src="grist-plugin-api.js"></script>', simu), encoding='utf-8')
    return f.as_uri()


def lignes_planning(pg, agent, cle):
    """Lignes de la table Planning (simulée) pour un agent et un jour."""
    return pg.evaluate('''([a, k]) => { const P = window.T.Planning, out = [];
        P.id.forEach((id, i) => { const d = P.Date[i], kk = typeof d === 'number' ? new Date(d * 1000).toISOString().slice(0, 10) : d;
          if (P.Agent[i] === a && kk === k) out.push({ id, m: P.Matin[i], a: P.Apres_midi[i] }); }); return out; }''', [agent, cle])


def jour_ouvre_libre(pg, agent):
    """Un jour ouvré du mois affiché sans saisie pour cet agent."""
    return pg.evaluate('''(a) => { for (let d = 1; d <= nbJ(App.y, App.m); d++) { const x = jour(App.y, App.m, d);
        if (!x.off && !App.D.pl.has(a + '|' + x.k)) return x.k; } return null; }''', agent)


def poser(pg, agent, cles, code, part='J'):
    pg.click('[data-tab=saisie]')
    pg.select_option('[data-s=agent]', str(agent))
    pg.evaluate('([k]) => { App.S.sel = new Set(k); render(); }', [cles])
    pg.click(f'[data-part="{part}"]')
    pg.click(f'[data-code="{code}"]')
    pg.click('[data-save]')
    pg.wait_for_function('!App.busy')
    pg.wait_for_timeout(100)


def test_demonstration_et_presents(nav):
    pg, erreurs = ouvrir(nav, WIDGET.as_uri() + '?demo=1')
    T = json.loads(pg.evaluate('JSON.stringify(DEMO())'))
    assert pg.locator('tr.eq').count() == 3 and pg.locator('tbody tr:not(.eq)').count() == 18
    # présents de l'équipe 2 sur chaque jour ouvré affiché, recalculés ici
    fam = {i + 1: f for i, f in enumerate(T['Codes']['Famille'])}
    absents = {'Congé', 'Temps partiel', 'Absence', 'Formation'}
    agents = [i + 1 for i, e in enumerate(T['Agents']['Equipe']) if e == 2]
    y, m = pg.evaluate('[App.y, App.m]')
    ligne = pg.locator('tr.eq').nth(1).locator('td')
    for d in range(1, 29):
        x = pg.evaluate(f'jour({y}, {m}, {d})')
        if x['off']:
            continue
        ab = 0
        for i, a in enumerate(T['Planning']['Agent']):
            k = datetime.datetime.fromtimestamp(T['Planning']['Date'][i], datetime.timezone.utc).strftime('%Y-%m-%d')
            if a in agents and k == x['k'] and T['Planning']['Statut'][i] != 'Refusé':
                ab += 0.5 * (fam.get(T['Planning']['Matin'][i]) in absents) + 0.5 * (fam.get(T['Planning']['Apres_midi'][i]) in absents)
        attendu = len(agents) - ab
        assert ligne.nth(d).inner_text().replace(',', '.') == (str(int(attendu)) if attendu == int(attendu) else str(attendu)), (d, attendu)
    for onglet in ('saisie', 'grille', 'bord'):
        pg.click(f'[data-tab={onglet}]')
        pg.wait_for_timeout(100)
        assert pg.locator('.banner').count() == 0, onglet
        if onglet == 'saisie':
            # la ligne vide « — Choisir mon nom — » n'est pas comptée parmi les choix (recherche-listes 2.7.5)
            assert pg.get_attribute('#agent__recherche', 'placeholder') == 'Rechercher parmi les 18 choix…'
            assert 'Choisissez votre nom' in pg.inner_text('.saisie')
    assert pg.locator('.kpi').count() >= 4
    assert not erreurs, erreurs
    pg.close()


def test_aucun_doublon_et_doublon_simultane_reuni(nav, tmp_path):
    T = tables_demo(nav)
    pg, erreurs = ouvrir(nav, page_grist(tmp_path, T))
    k1, = [jour_ouvre_libre(pg, 3)]
    poser(pg, 3, [k1], 1)                                     # CA
    assert len(lignes_planning(pg, 3, k1)) == 1
    poser(pg, 3, [k1], 1)                                     # même saisie : rien de plus
    poser(pg, 3, [k1], 6)                                     # autre code : mise à jour de la même ligne
    L = lignes_planning(pg, 3, k1)
    assert len(L) == 1 and L[0]['m'] == 6 and L[0]['a'] == 6
    # un collègue a enregistré le même jour, à l'instant, sur une autre ligne : elle est réunie à la plus ancienne
    k2 = jour_ouvre_libre(pg, 4)
    poser(pg, 4, [k2], 1, part='M')
    pg.evaluate('''([k]) => { const P = window.T.Planning, id = Math.max(...P.id) + 1; P.id.push(id);
        const v = { Agent: 4, Date: Date.UTC(+k.slice(0,4), +k.slice(5,7) - 1, +k.slice(8,10)) / 1000, Matin: 0, Apres_midi: 5, Precision: '', Statut: 'Placé' };
        for (const c of Object.keys(P)) if (c !== 'id') P[c].push(v[c] === undefined ? null : v[c]); }''', [k2])
    poser(pg, 4, [k2], 1, part='M')
    L = lignes_planning(pg, 4, k2)
    assert len(L) == 1, L
    assert L[0]['m'] == 1 and L[0]['a'] == 5                  # l'après-midi du collègue est gardé
    assert not erreurs, erreurs
    pg.close()


def test_demi_journees_effacer_annuler(nav, tmp_path):
    T = tables_demo(nav)
    pg, erreurs = ouvrir(nav, page_grist(tmp_path, T, 'w2.html'))
    k = jour_ouvre_libre(pg, 5)
    n0 = pg.evaluate('window.T.Planning.id.length')
    poser(pg, 5, [k], 1, part='M')
    poser(pg, 5, [k], 6, part='A')
    L = lignes_planning(pg, 5, k)
    assert len(L) == 1 and (L[0]['m'], L[0]['a']) == (1, 6)
    pg.click('[data-part="J"]')
    pg.evaluate('([k]) => { App.S.sel = new Set(k); render(); }', [[k]])
    pg.click('[data-clear]')
    pg.wait_for_function('!App.busy')
    assert lignes_planning(pg, 5, k) == []
    pg.click('[data-undo="0"]')                               # annuler l'effacement
    pg.wait_for_timeout(300)
    L = lignes_planning(pg, 5, k)
    assert len(L) == 1 and (L[0]['m'], L[0]['a']) == (1, 6)
    assert pg.evaluate('window.T.Planning.id.length') == n0 + 1
    assert not erreurs, erreurs
    pg.close()


def test_base_en_texte_sans_structure(nav, tmp_path):
    """Agent, codes et date écrits en texte, structure du document illisible : le widget écrit des textes."""
    T = {
        'Agents': {'id': [1, 2], 'Nom_complet': ['Agent A', 'Agent B'], 'Pole': ['Accueil', 'Accueil']},
        'Codes': {'id': [1, 2], 'Code': ['CA', 'TT'], 'Libelle': ['Congé annuel', 'Télétravail'], 'Famille': ['Congé', 'Télétravail'], 'Couleur': ['#F07E54', '#B9B3E0']},
        'Planning': {'id': [1], 'Agent': ['Agent A'], 'Date': ['2026-01-05'], 'Matin': ['TT'], 'Apres_midi': ['TT'], 'Statut': ['Validé']},
    }
    pg, erreurs = ouvrir(nav, page_grist(tmp_path, T, 'w3.html'))
    assert pg.locator('.banner').count() == 0, pg.inner_text('#app')[:300]
    pg.evaluate('App.y = 2026; App.m = 0; render()')
    assert 'TT' in pg.locator('tbody tr:not(.eq)').first.inner_text()
    pg.click('[data-tab=saisie]')
    pg.select_option('[data-s=agent]', '2')
    pg.evaluate('App.S.sel = new Set(["2026-01-06"]); render()')
    pg.click('[data-code="1"]')
    pg.click('[data-save]')
    pg.wait_for_function('!App.busy')
    cree = [e for e in pg.evaluate('window.ECRIT') if e[0] == 'create'][0][2][0]['fields']
    assert cree['Agent'] == 'Agent B' and cree['Date'] == '2026-01-06' and cree['Matin'] == 'CA' and cree['Apres_midi'] == 'CA'
    assert not erreurs, erreurs
    pg.close()


def test_couleur_non_hexadecimale_refusee(nav, tmp_path):
    T = tables_demo(nav)
    T['Codes']['Couleur'][0] = 'red;background-image:url(https://exemple.invalid/x.png)'
    T['Equipes']['Couleur'][0] = 'url(javascript:alert(1))'
    pg, erreurs = ouvrir(nav, page_grist(tmp_path, T, 'w4.html'))
    for onglet in ('grille', 'saisie', 'bord'):
        pg.click(f'[data-tab={onglet}]')
        html = pg.inner_html('#app')
        assert 'url(' not in html and 'exemple.invalid' not in html, onglet
    assert not erreurs, erreurs
    pg.close()


def test_table_manquante_dit_quoi_faire(nav, tmp_path):
    pg, erreurs = ouvrir(nav, page_grist(tmp_path, {'Agents': {'id': [1], 'Nom': ['Agent A']}}, 'w5.html'))
    texte = pg.inner_text('.banner')
    assert 'Codes' in texte and 'Planning' in texte and 'schema-planning-equipe.json' in texte
    assert not re.search(r'undefined|null', texte)
    assert not erreurs, erreurs
    pg.close()


def test_schema_et_classeur_excel_fictif(tmp_path):
    """Le schéma d'exemple est valide et la grille Excel fictive se convertit en lignes « agent + jour »."""
    import csv
    import subprocess
    import sys
    A = WIDGET.parent.parent
    S = A.parent / 'scripts'
    r = subprocess.run([sys.executable, str(S / 'valider_schema.py'), str(A / 'exemples' / 'schema-planning-equipe.json'), '--plan', str(tmp_path / 'plan.json')], capture_output=True, text=True)
    assert r.returncode == 0 and 'ERREUR' not in r.stdout, r.stdout
    r = subprocess.run([sys.executable, str(S / 'convertir_grille.py'), str(A / 'exemples' / 'planning-excel-fictif.xlsx'), '--annee', '2026', '--sortie', str(tmp_path / 'sortie'),
                        '--col-personne', 'Agent', '--col-groupe', 'Equipe', '--col-matin', 'Matin', '--col-apres-midi', 'Apres_midi', '--col-precision', 'Precision'], capture_output=True, text=True, cwd=tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    with open(tmp_path / 'sortie' / 'Evenements.csv', encoding='utf-8-sig') as f:
        L = list(csv.DictReader(f))
    assert set(L[0]) == {'Agent', 'Date', 'Matin', 'Apres_midi', 'Precision'} and len(L) > 50
    assert len({(x['Agent'], x['Date']) for x in L}) == len(L)          # une seule ligne par agent et par jour
    with open(tmp_path / 'sortie' / 'Personnes.csv', encoding='utf-8-sig') as f:
        assert len(list(csv.DictReader(f))) == 18
