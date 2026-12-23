# SPDX-License-Identifier: EUPL-1.2
"""Modèle « indicateurs » : statistiques et cartes de n'importe quelle table.

- trois tables de nature différente (équipements suivis par des tables liées, subventions lues sans la structure
  du document, accompagnements de personnes) : chaque onglet s'affiche sans erreur ;
- les rôles des colonnes sont reconnus seuls, y compris à travers une colonne Référence (« Site › Commune ») ;
- les chiffres clés sont ceux recalculés ici à partir des mêmes données ;
- dans Grist (simulé) : la structure est lue, les réglages sont gardés dans le widget et relus ;
- alertes réglables dans l'onglet « Réglages » ;
- personnes : aucun effectif de 1 à 4 sur les cartes, pas de carte des points, aucun nom dans le PDF ;
- dates à vérifier : écrites au format de la colonne (Date : secondes ; Texte : AAAA-MM-JJ) ;
- PDF valide, carte des lieux comprise.
Toutes les données sont fictives.
"""
import datetime
import json
import pathlib
import re
import zlib

import pytest

pw = pytest.importorskip('playwright.sync_api')
RACINE = pathlib.Path(__file__).resolve().parent.parent / 'construire-base-grist'
WIDGET = RACINE / 'assets' / 'widgets-modeles' / 'indicateurs.html'
ONGLETS = ('dash', 'terr', 'cartes', 'detail', 'reglages')


def texte_pdf(pdf):
    out = []
    for m in re.finditer(rb'stream\n(.*?)\nendstream', pdf, re.S):
        try:
            out.append(zlib.decompress(m.group(1)).decode('latin-1'))
        except zlib.error:
            out.append(m.group(1).decode('latin-1', 'ignore'))
    return '\n'.join(out)


def kpis(pg):
    return {k['l']: k['v'] for k in pg.eval_on_selector_all('.kpi', 'ks => ks.map((k) => ({ v: k.querySelector(".kpi-v").textContent.replace(/\\s/g, ""), l: k.querySelector(".kpi-l").textContent.trim() }))')}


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
    pg.goto(url, wait_until='domcontentloaded')
    pg.wait_for_selector('.kpi, .fatal, .banner', timeout=15000)
    pg.wait_for_timeout(300)
    return pg, erreurs


def demo(nav, nom):
    return ouvrir(nav, WIDGET.as_uri() + '?demo=' + nom)


def tables_demo(nav, nom):
    pg, _ = demo(nav, nom)
    D = json.loads(pg.evaluate(f'JSON.stringify(DEMO("{nom}"))'))
    pg.close()
    return D


def lignes(T):
    return [dict(zip(T.keys(), v)) for v in zip(*T.values())]


def page_grist(tmp_path, tables, principale, options=None, nom='w.html', ancien=False):
    """Grist simulé : structure du document, tables liées, options du widget ; garde les écritures et les réglages."""
    simu = ('<script>window.T=' + json.dumps(tables) + ';window.LIGNES=' + json.dumps(lignes(tables[principale])) + ';window.OPTS=' + json.dumps(options or {}) + ';window.ECRIT=[];window.REGLAGES=[];'
            'window.grist={ready(){},onOptions(cb){setTimeout(()=>cb(window.OPTS,{accessLevel:"full"}),20)},setOptions(o){window.REGLAGES.push(o);return Promise.resolve()},'
            'onRecords(cb,o){const b=o&&o.expandRefs===false&&!window.ANCIEN;setTimeout(()=>cb(window.LIGNES.map((l)=>window.nommer(l,b))),60)},docApi:{fetchTable:async(n)=>{if(!T[n])throw new Error("table inconnue "+n);return JSON.parse(JSON.stringify(T[n]))}},'
            'getTable:()=>({update:async(l)=>{window.ECRIT.push(l)}})};</script>')
    # formes relevées sur un vrai Grist 1.7.23 : nom affiché, ou ["R", "Table", 12] avec keepEncoded et expandRefs: false
    simu += ('<script>window.nommer=(l,code)=>{const M=T._grist_Tables,C=T._grist_Tables_column;if(!C)return l;const o=Object.assign({},l),t=M.id[M.tableId.indexOf(' + json.dumps(principale) + ')];'
             'C.id.forEach((id,i)=>{const m=/^Ref:(.+)$/.exec(C.type[i]);if(C.parentId[i]!==t||!m)return;if(code){o[C.colId[i]]=l[C.colId[i]]?["R",m[1],l[C.colId[i]]]:0;return;}const v=C.id.indexOf(C.visibleCol[i]),L=T[m[1]],k=L?L.id.indexOf(l[C.colId[i]]):-1;'
             'if(v>=0)o[C.colId[i]]=k<0?"":L[C.colId[v]][k];});return o};' + ('window.ANCIEN=true;' if ancien else '') + '</script>')
    f = tmp_path / nom
    f.write_text(WIDGET.read_text(encoding='utf-8').replace('<script src="grist-plugin-api.js"></script>', simu), encoding='utf-8')
    return f.as_uri()


def test_trois_tables_differentes_tous_les_onglets(nav):
    for nom in ('equipements', 'subventions', 'personnes'):
        pg, erreurs = demo(nav, nom)
        for onglet in ONGLETS:
            pg.click(f'[data-tab={onglet}]')
            pg.wait_for_timeout(200)
            assert pg.locator('.fatal').count() == 0, (nom, onglet, pg.inner_text('#app')[:300])
            assert pg.locator('.card').count() >= 1, (nom, onglet)
        if nom != 'personnes':
            pg.click('[data-tab=cartes]')
            for niv in pg.eval_on_selector_all('[data-mopt=level] option', 'os => os.map((o) => o.value)'):
                pg.select_option('[data-mopt=level]', niv)
                for ind in pg.eval_on_selector_all('[data-mopt=ind] option', 'os => os.map((o) => o.value)'):
                    pg.select_option('[data-mopt=ind]', ind)
                    for rel in pg.eval_on_selector_all('[data-mopt=rel] option', 'os => os.map((o) => o.value)'):
                        pg.select_option('[data-mopt=rel]', rel)
                    assert pg.locator('[data-mapid="1"] path.mc').count() > 0
        assert not erreurs, (nom, erreurs)
        pg.close()


def test_roles_reconnus_seuls(nav):
    attendu = {
        'equipements': ({'commune': 'Site.Commune', 'date': 'Dernier_controle', 'echeance': 'Echeance_retenue', 'libelle': 'Site', 'lat': 'Site.Latitude', 'lon': 'Site.Longitude'}, False),
        'subventions': ({'commune': 'Commune', 'date': 'Date_decision', 'echeance': None, 'libelle': None, 'lat': None, 'lon': None}, False),
        'personnes': ({'commune': 'Commune_residence', 'date': 'Date_entree', 'echeance': None, 'libelle': 'Beneficiaire', 'lat': None, 'lon': None}, True),
    }
    for nom, (roles, pers) in attendu.items():
        pg, _ = demo(nav, nom)
        C = json.loads(pg.evaluate('JSON.stringify(App.cache.C)'))
        pg.close()
        assert C['roles'] == roles, (nom, C['roles'])
        assert C['personnes'] is pers, nom
        assert len(C['dims']) >= 2 and C['mes'], (nom, C)
    pg, _ = demo(nav, 'equipements')
    C = json.loads(pg.evaluate('JSON.stringify(App.cache.C)'))
    pg.close()
    assert {'Famille', 'Statut'} <= set(C['dims'])
    assert {m['key']: m['agg'] for m in C['mes']} == {'Jours_retard': 'moyenne', 'Penalite_estimee': 'somme'}


def test_chiffres_recalcules(nav):
    D = tables_demo(nav, 'equipements')
    S, Si, Co = D['tables']['Suivi'], lignes(D['tables']['Sites']), lignes(D['tables']['Communes'])
    L = lignes(S)
    aujourd_hui = datetime.datetime.now(datetime.timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    communes = {Co[Si[r['Site'] - 1]['Commune'] - 1]['Nom'] for r in L}
    fr = str
    pg, _ = demo(nav, 'equipements')
    k = kpis(pg)
    pg.close()
    assert k['contrôles à suivre'] == fr(len(L))
    assert k['communes concernées'] == fr(len(communes))
    assert k['Pénalité estimée (total)'] == fr(round(sum(r['Penalite_estimee'] for r in L))) + '€'
    assert k['Jours de retard (moyenne)'] == f"{sum(r['Jours_retard'] for r in L) / len(L):.1f}".replace('.', ',').replace(',0', '')
    assert k['Échéance dépassée'] == fr(sum(1 for r in L if r['Echeance_retenue'] < aujourd_hui))
    assert k['Statut : En retard'] == fr(sum(1 for r in L if r['Statut'] == 'En retard'))


def test_dans_grist_structure_lue_et_reglages_gardes(nav, tmp_path):
    D = tables_demo(nav, 'equipements')
    pg, erreurs = ouvrir(nav, page_grist(tmp_path, D['tables'], 'Suivi'))       # pas de selectedTable : table retrouvée par ses colonnes
    C = json.loads(pg.evaluate('JSON.stringify(App.cache.C.roles)'))
    assert C['commune'] == 'Site.Commune' and C['lat'] == 'Site.Latitude'
    assert 'Table « Suivi »' in pg.evaluate('(App.tab="reglages",render(),document.body.innerText)')
    # changer un réglage : il est gardé dans le widget (options Grist), pour tous les utilisateurs du document
    pg.check('[data-dim="Site.Typologie"]') if not pg.is_checked('[data-dim="Site.Typologie"]') else pg.uncheck('[data-dim="Site.Typologie"]')
    pg.fill('[data-set="un"]', 'équipement suivi'); pg.dispatch_event('[data-set="un"]', 'change')
    pg.wait_for_timeout(500)
    reglages = pg.evaluate('window.REGLAGES')
    assert reglages and reglages[-1]['indicateurs']['objet']['un'] == 'équipement suivi'
    assert not erreurs, erreurs
    pg.close()
    # à la réouverture, Grist rend les options : le widget les applique
    pg, erreurs = ouvrir(nav, page_grist(tmp_path, D['tables'], 'Suivi', {'indicateurs': reglages[-1]['indicateurs']}, 'w2.html'))
    pg.wait_for_timeout(300)
    assert pg.evaluate('Objet().un') == 'équipement suivi'
    assert not erreurs, erreurs
    pg.close()


def test_references_recues_par_leur_nom(nav, tmp_path):
    """Grist envoie une référence par son nom affiché ou sous la forme ["R", "Table", 12] selon l'option expandRefs : mêmes chiffres dans les deux cas."""
    D = tables_demo(nav, 'equipements')
    pg, _ = demo(nav, 'equipements'); attendu = kpis(pg); pg.close()
    for ancien in (False, True):                       # True : version de Grist qui ignorerait expandRefs: false
        pg, erreurs = ouvrir(nav, page_grist(tmp_path, D['tables'], 'Suivi', nom=f'r{ancien}.html', ancien=ancien))
        k = kpis(pg)
        assert k['communes concernées'] == attendu['communes concernées'] != '0', (ancien, k)
        assert pg.evaluate("getF(App.records[0], buildFields(App.records).find(f => f.key === 'Site.Typologie'))"), ancien
        assert not erreurs, erreurs
        pg.close()


def test_sans_structure_rien_ne_casse(nav, tmp_path):
    D = tables_demo(nav, 'equipements')
    T = {k: v for k, v in D['tables'].items() if not k.startswith('_grist')}      # accès restreint : structure illisible
    pg, erreurs = ouvrir(nav, page_grist(tmp_path, T, 'Suivi'))
    for onglet in ONGLETS:
        pg.click(f'[data-tab={onglet}]'); pg.wait_for_timeout(150)
        assert pg.locator('.fatal').count() == 0, onglet
    assert 'Structure du document non lue' in pg.inner_text('#app')
    assert not erreurs, erreurs
    pg.close()


def test_alertes_reglables(nav):
    pg, erreurs = demo(nav, 'equipements')
    pg.click('[data-tab=reglages]')
    pg.uncheck('[data-al-ech]'); pg.wait_for_timeout(150)
    pg.locator('details:has(summary:text-is("Famille"))').first.evaluate('d => d.open = true')
    pg.check('[data-alv="Famille"][data-alval="Ascenseurs"]'); pg.wait_for_timeout(150)
    n_asc = pg.evaluate('App.cache.rows.filter((r) => r.dim.Famille === "Ascenseurs").length')
    pg.click('[data-tab=dash]'); pg.wait_for_timeout(150)
    k = kpis(pg)
    assert 'Échéance dépassée' not in k
    assert k['Famille : Ascenseurs'] == str(n_asc)
    assert not erreurs, erreurs
    pg.close()


def test_personnes_secret_statistique_et_pdf_sans_nom(nav):
    pg, erreurs = demo(nav, 'personnes')
    assert pg.evaluate('App.cache.C.personnes') is True
    pg.click('[data-tab=cartes]')
    assert pg.locator('circle.pt').count() == 0                                   # pas de carte des points
    for niv in pg.eval_on_selector_all('[data-mopt=level] option', 'os => os.map((o) => o.value)'):
        pg.select_option('[data-mopt=level]', niv); pg.wait_for_timeout(80)
        for ind in pg.eval_on_selector_all('[data-mopt=ind] option', 'os => os.map((o) => o.value)'):
            pg.select_option('[data-mopt=ind]', ind); pg.wait_for_timeout(40)
            vals = pg.eval_on_selector_all('[data-mapid="1"] .rk-v', 'vs => vs.map((v) => v.textContent.trim())')
            assert not [v for v in vals if v in ('1', '2', '3', '4')], (niv, ind, vals)
            tips = pg.eval_on_selector_all('[data-mapid="1"] path.mc', 'ps => ps.map((p) => p.dataset.tip)')
            assert not [t for t in tips if re.search(r'accompagnements? : [1-4]$', t, re.M | re.I)], (niv, ind)
    textes = ''
    for onglet in ONGLETS:
        pg.click(f'[data-tab={onglet}]'); pg.wait_for_timeout(150)
        if onglet == 'detail':
            assert 'Personne 0' in pg.inner_text('#app')                           # affiché à l'écran…
        with pg.expect_download() as d:
            pg.click('[data-pdf]')
        pdf = pathlib.Path(d.value.path()).read_bytes()
        assert pdf.startswith(b'%PDF-1.4') and pdf.rstrip().endswith(b'%%EOF')
        textes += texte_pdf(pdf)
    assert 'Personne 0' not in textes                                             # … jamais dans le PDF
    assert not erreurs, erreurs
    pg.close()


def test_pdf_carte_des_lieux(nav):
    pg, erreurs = demo(nav, 'equipements')
    pg.click('[data-tab=cartes]'); pg.wait_for_timeout(200)
    assert pg.locator('circle.pt').count() == 46
    assert pg.locator('text.plab').count() >= 15                                  # noms affichés sans chevauchement
    pg.locator('circle.pt').first.dispatch_event('click'); pg.wait_for_timeout(100)
    assert pg.locator('[data-mapid="3"] .sel').count() == 1
    with pg.expect_download() as d:
        pg.click('[data-pdf]')
    pdf = pathlib.Path(d.value.path()).read_bytes()
    t = texte_pdf(pdf)
    assert pdf.startswith(b'%PDF-1.4') and 'Carte des lieux' in t
    assert len(re.findall(rb'/Type /Page\b', pdf)) >= 4
    assert not erreurs, erreurs
    pg.close()


@pytest.mark.parametrize('type_col,attendu', [('Date', 'secondes'), ('Text', 'texte')])
def test_date_corrigee_ecrite_au_format_de_la_colonne(nav, tmp_path, type_col, attendu):
    T = {'Dossiers': {'id': [1, 2, 3], 'Commune': ['Chavent', 'Solcha', 'Morcha'], 'Date_depot': [1.70e9, '31/02/2024', 1.71e9], 'Etat': ['Ouvert', 'Clos', 'Ouvert']},
         '_grist_Tables': {'id': [1], 'tableId': ['Dossiers']},
         '_grist_Tables_column': {'id': [1, 2, 3], 'parentId': [1, 1, 1], 'colId': ['Commune', 'Date_depot', 'Etat'], 'type': ['Text', type_col, 'Choice'], 'label': ['Commune', 'Date de dépôt', 'État'], 'visibleCol': [0, 0, 0]}}
    if type_col == 'Text':
        T['Dossiers']['Date_depot'] = ['2023-11-14', '31/02/2024', '2024-03-09']
    pg, erreurs = ouvrir(nav, page_grist(tmp_path, T, 'Dossiers', nom=f'd{type_col}.html'))
    pg.click('[data-tab=reglages]'); pg.wait_for_timeout(150)
    pg.fill('input.datefix', '2024-02-29'); pg.dispatch_event('input.datefix', 'input')
    pg.click('[data-datefix]'); pg.wait_for_timeout(300)
    ecrit = pg.evaluate('window.ECRIT')
    assert ecrit == [[{'id': 2, 'fields': {'Date_depot': 1709164800 if attendu == 'secondes' else '2024-02-29'}}]], ecrit
    assert not erreurs, erreurs
    pg.close()


def test_config_fige_les_reglages(nav, tmp_path):
    """Le bloc CONFIG fixe nombres et alertes ; une colonne absente est ignorée sans erreur."""
    s = WIDGET.read_text(encoding='utf-8')
    s = s.replace("  mesures: [],", "  mesures: [{ col: 'Penalite_estimee', l: 'Pénalités', agg: 'somme', unite: '€' }],", 1)
    s = s.replace("  alertes: [],", "  alertes: [{ l: 'Plus de 30 jours de retard', col: 'Jours_retard', sup: 30 }, { l: 'Colonne absente', col: 'Nexiste_pas', valeurs: ['x'] }, { l: 'Retard', col: 'Statut', valeurs: ['En retard'] }],", 1)
    s = s.replace("  dimensions: [],", "  dimensions: ['Famille'],", 1)        # l'alerte « Statut » ne doit pas être prise sur la première catégorie
    s = s.replace("objet: { un: 'ligne', des: 'lignes' },", "objet: { un: 'échéance', des: 'échéances' },", 1)
    f = tmp_path / 'cfg.html'
    f.write_text(s, encoding='utf-8')
    D = tables_demo(nav, 'equipements')
    L = lignes(D['tables']['Suivi'])
    pg, erreurs = ouvrir(nav, f.as_uri() + '?demo=equipements')
    k = kpis(pg)
    assert k['Plus de 30 jours de retard'] == str(sum(1 for r in L if r['Jours_retard'] > 30))
    assert k['Pénalités (total)'] == str(round(sum(r['Penalite_estimee'] for r in L))) + '€'
    assert k['Retard'] == str(sum(1 for r in L if r['Statut'] == 'En retard'))
    assert 'Colonne absente' not in k and not erreurs
    pg.close()


def test_fond_de_carte_injecte(tmp_path):
    import subprocess
    import sys
    w = tmp_path / 'i.html'
    w.write_text(WIDGET.read_text(encoding='utf-8'), encoding='utf-8')
    subprocess.run([sys.executable, str(RACINE / 'scripts' / 'preparer_territoire.py'), '--exemple', '--nom', 'Autre territoire fictif', '--widget', str(w)], check=True, capture_output=True)
    s = w.read_text(encoding='utf-8')
    assert s.count('/* TERRITOIRE:DEBUT */') == 1 and '"nom": "Autre territoire fictif"' in s.replace('":"', '": "')
