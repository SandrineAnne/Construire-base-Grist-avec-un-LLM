# SPDX-License-Identifier: EUPL-1.2
"""Base « subventions » : du fichier de la plateforme au Word de la délibération, dans un Grist simulé, avec ses données inventées.
- les règles de calcul donnent les montants attendus, écrits ici à la main ; chaque montant de la démonstration se recalcule ;
- le quorum, les pouvoirs et les élus intéressés suivent le code général des collectivités territoriales ;
- l'export inventé s'importe sans ses données personnelles, une seule fois ; le rapport, l'annexe, la délibération et la convention s'ouvrent ;
- des données piégées partout : rien n'est exécuté ; aucun appel extérieur sans un clic ; une base vide ne casse aucun écran ;
- un vrai territoire se charge depuis les sites publics (imités ici, champ pour champ) et retire les dossiers inventés ; l'état d'un comité et le
  classeur de l'année se contrôlent avant d'être écrits ;
- la base se refait pour un autre territoire (preparer_subventions.py), sans réseau ici : les fichiers publics sont imités, colonne pour colonne."""
import importlib.util
import io
import json
import pathlib
import re
import shutil
import subprocess
import sys
import xml.dom.minidom
import zipfile

import pytest

pw = pytest.importorskip('playwright.sync_api')
RACINE = pathlib.Path(__file__).resolve().parent.parent
SKILL, ICI = RACINE / 'construire-base-grist', RACINE / 'bases/subventions'
sys.path.insert(0, str(SKILL / 'scripts'))
import fabriquer_base  # noqa: E402
import preparer_subventions  # noqa: E402
import tester_widget  # noqa: E402

B = json.loads((SKILL / 'assets/bases-types/subventions.json').read_text(encoding='utf-8')); D = B['donnees_fictives']
N = max(d['Exercice'] for d in D['Dossiers']); PIEGE = '"><img src=x onerror="window.__xss=1">\'</script>'
GARDES = {'Cle', 'Code', 'Code_insee', 'Logo', 'Unite'}                                                    # codes et clés : gardés, sinon plus rien ne se relie
NODE = shutil.which('node')
MOTS = {c: [m, [x for x in a.split(',') if x]] for c, m, a in (l.split('|') for l in preparer_subventions.MOTS.split('\n'))}
SITES = {'data.sports.gouv.fr', 'equipements.sports.gouv.fr', 'recherche-entreprises.api.gouv.fr', 'annuaire-entreprises.data.gouv.fr', 'geo.api.gouv.fr', 'www.data.gouv.fr', 'tabular-api.data.gouv.fr'}


# ---------- les écrans et leurs sources ----------
def test_ecrans_assembles_et_neutres():
    r = subprocess.run([sys.executable, str(ICI / 'assembler.py'), '--controle'], capture_output=True, text=True, encoding='utf-8'); assert r.returncode == 0, r.stdout + r.stderr
    for f in [*ICI.rglob('*'), *(SKILL / 'assets/bases-types/subventions').iterdir()]:
        if f.is_file() and f.suffix not in ('.skill', '.png'):
            t = f.read_text(encoding='utf-8').lower(); assert not re.search(r'orl[ée]ans\b|\be-?sub\b', t), f
    assert '30' not in D['Organisation'][0]['Nom'] and 'Fictif' in D['Organisation'][0]['Nom']
    lus = lambda *E: set(re.findall(r'https?://([\w.-]+)', ''.join((SKILL / f'assets/bases-types/subventions/{e}.html').read_text(encoding='utf-8') for e in E))) - {'www.w3.org', 'schemas.openxmlformats.org', 'schemas.microsoft.com'}
    assert lus('seance', 'cartes', 'statistiques', 'evaluation') <= {'data.geopf.fr'} and lus('guichet') <= SITES                # le guichet lit des sites publics, tous connus ; les autres écrans, aucun


# ---------- les règles, une par une ----------
REGLES = r'''
const R = global.R = require(process.argv[2]), jour = t => Date.parse(t + 'T00:00:00Z') / 1000, L = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const id = l => Object.fromEntries((l || []).map((x, i) => [x.id || i + 1, { ...x, id: x.id || i + 1 }])), rang = l => Object.values(id(l)), base = o => { const b = R.indexer({ aides: id(o.aides), structures: id(o.structures || [{ Nom: 'A' }, { Nom: 'B' }]), rapports: id(o.rapports), baremes: rang(o.baremes), dossiers: rang(o.dossiers), credits: rang(o.credits), reductions: rang(o.reductions), elus: rang(o.elus), membres: rang(o.membres), absences: rang(o.absences), organisation: o.organisation, regles: o.regles, federations: [], communes: [], textes: [] }); b.dossiersId = id(o.dossiers); return b; };
console.log(JSON.stringify(L.map(o => { const b = base(o); return o.quoi === 'calcul' ? b.dossiers.map(d => R.calcul(d, b)) : o.quoi === 'salle' ? { salle: R.assemblee(b.rapports[1], b), voix: R.voix(b.rapports[1], R.contenu(b.rapports[1], b), b) } : o.quoi === 'coefficient' ? R.coefficient(1, b.rapports[1], o.dispo, b) : o.quoi === 'conventions' ? R.conventions(R.contenu(b.rapports[1], b), b.rapports[1], b).map(x => x.nom) : b.dossiers.map(d => R.controles(d, b).map(c => c.code)); })));
'''

LICENCIES = r'''
global.R = require(process.argv[2] + '/regles.js'); const A = require(process.argv[2] + '/stats.js'), T = JSON.parse(require('fs').readFileSync(0, 'utf8')), o = {};
A.TABLES.forEach(n => { const t = T[n] || { id: [] }; o[n] = t.id.map((id, i) => { const x = { id }; Object.keys(t).forEach(c => { if (c !== 'id') x[c] = Array.isArray(t[c][i]) ? t[c][i].slice(1) : t[c][i] === '' ? null : t[c][i]; }); return x; }); });
const b = A.base(o), S = (ex, f) => A.som(A.sel(b, { ex }).filter(f), d => d.Licencies);
console.log(JSON.stringify(b.exs.map(ex => [S(ex, d => b.aides[d.Aide].Regle === 'Effectifs'), S(ex, d => 1), A.som(A.disciplines(b, { ex }), x => x.licd), ...['commune', 'canton', 'epci'].map(n => A.agrege(b, n, { ex }).tot.licd)])));
'''


def regles(tmp_path, *cas):
    f = tmp_path / 'r.js'; f.write_text(REGLES, encoding='utf-8')
    r = subprocess.run([NODE, str(f), str(ICI / 'sources/regles.js')], input=json.dumps(cas), capture_output=True, text=True, encoding='utf-8'); assert r.returncode == 0, r.stderr[-900:]
    return json.loads(r.stdout)


BAREME = [{'Aide': 1, 'Exercice': 2026, 'Discipline': 'Judo', 'Niveau': 'National 1', 'Montant': 5000}, {'Aide': 1, 'Exercice': 2027, 'Discipline': 'Judo', 'Niveau': 'National 1', 'Montant': 4000}, {'Aide': 1, 'Exercice': 2027, 'Discipline': 'Judo', 'Niveau': 'National 2', 'Montant': 2000}]
AIDES = [{'Nom_court': 'Haut niveau', 'Regle': 'Barème', 'Famille': 'Fonctionnement'}, {'Nom_court': 'Effectifs', 'Regle': 'Effectifs'}, {'Nom_court': 'Comités', 'Regle': 'Comité'}, {'Nom_court': 'Matériel', 'Regle': 'Pourcentage', 'Taux': .5, 'Plafond': 2500}]


@pytest.mark.skipif(not NODE, reason='node absent')
def test_regles_de_calcul(tmp_path):
    d = lambda **x: {'Exercice': 2027, 'Structure': 1, 'Discipline': 'Judo', **x}
    dossiers = [d(Aide=1, Niveau='National 1'), d(Aide=1, Niveau='National 1', Exercice=2026), d(Aide=1, Niveau='National 2', Niveau_avant='National 1', Situation='Première année de descente'), d(Aide=1, Niveau='National 9'), d(Aide=4, Demande=3000), d(Aide=4, Demande=9000),
                d(Aide=2, Structure=2, Licencies=100, Licencies_handicap=2, Arbitres=3), d(Aide=3, Structure=2, Clubs=10, Licencies=500, Niveau='Olympique, sport individuel'), d(Aide=3, Structure=2, Clubs=2, Licencies=500, Niveau='Olympique, sport individuel')]
    a, = regles(tmp_path, {'quoi': 'calcul', 'aides': AIDES, 'baremes': BAREME, 'dossiers': dossiers})
    # barème de l'année du dossier ; descente : 20 % de moins que le niveau quitté ; niveau inconnu : pas de montant inventé ; moitié, plafonnée à 2 500 € ;
    # 100 × 3 € + 2 × 12 € + 3 × 6 € ; 10 clubs × 30 € + 500 × 3 € ; moins de trois clubs : le forfait
    assert [x['montant'] for x in a] == [4000, 5000, 3200, None, 1500, 2500, 342, 1800, 300] and 'Aucune ligne de barème' in a[3]['manque']
    # une aide de fonctionnement la même année divise l'aide aux effectifs par deux ; un nombre du règlement changé dans la table change le calcul ; le coefficient de l'année aussi
    m, n, c = regles(tmp_path, {'quoi': 'calcul', 'aides': AIDES, 'baremes': BAREME, 'dossiers': [d(Aide=1, Niveau='National 1', Propose=4000), d(Aide=2, Licencies=100)]}, {'quoi': 'calcul', 'aides': AIDES, 'regles': [{'Cle': 'effectif_licencie', 'Valeur': 5}], 'dossiers': [d(Aide=2, Licencies=100)]},
                     {'quoi': 'coefficient', 'dispo': 5700, 'aides': AIDES, 'baremes': BAREME, 'rapports': [{'Exercice': 2027}], 'dossiers': [d(Aide=1, Niveau='National 1', Propose=4000, Rapport=1), d(Aide=1, Niveau='National 2', Propose=2000, Rapport=1, Structure=2)]})
    assert m[1]['montant'] == 150 and n[0]['montant'] == 500 and c == .95


@pytest.mark.skipif(not NODE, reason='node absent')
def test_licencies_comptes_une_fois(tmp_path):
    """Un comité redéclare les licenciés de ses clubs : par discipline comme par territoire, seuls ceux des clubs se comptent."""
    f = tmp_path / 'r.js'; f.write_text(LICENCIES, encoding='utf-8')
    r = subprocess.run([NODE, str(f), str(ICI / 'sources')], input=json.dumps(tables(), default=str), capture_output=True, text=True, encoding='utf-8'); assert r.returncode == 0, r.stderr[-900:]
    L = json.loads(r.stdout); assert len(L) > 1
    for clubs, tous, *vus in L:
        assert set(vus) == {clubs} and (not clubs or tous > clubs), (clubs, tous, vus)


@pytest.mark.skipif(not NODE, reason='node absent')
def test_quorum_pouvoirs_et_convention(tmp_path):
    jour = 1800000000 // 86400 * 86400; membres = [{'Nom': f'M. {x}', 'Fonction': 'Membre', 'Ordre': i} for i, x in enumerate('ABCDEFGHIJ')]; abs_ = lambda *L: [{'Date_CP': jour, 'Elu': e, 'Pouvoir_a': p} for e, p in L]
    seance = {'quoi': 'salle', 'aides': AIDES, 'rapports': [{'Date_CP': jour, 'Exercice': 2027}], 'membres': membres, 'dossiers': [{'Aide': 1, 'Structure': 1, 'Exercice': 2027, 'Rapport': 1, 'Propose': 24000, 'Etape': 'Proposé'}], 'elus': [{'Elu': 'M. A', 'Structure': 1, 'Qualite': 'Président ou membre du bureau'}, {'Elu': 'M. B', 'Structure': 1, 'Qualite': 'Désigné par la collectivité'}]}
    six = abs_((6, 1), (7, 2), (8, 0), (9, 0), (10, 3))                                                    # cinq présents sur dix, trois pouvoirs
    dep, com, deux, conv = regles(tmp_path, {**seance, 'absences': six, 'organisation': [{'Type': 'Département'}]}, {**seance, 'absences': six, 'organisation': [{'Type': 'Commune ou intercommunalité'}]}, {**seance, 'absences': abs_((6, 1), (7, 1))}, {**seance, 'quoi': 'conventions'})
    assert dep['salle']['quorum'] is True and com['salle']['quorum'] is False                              # les pouvoirs comptent dans un département, pas dans une commune
    assert dep['salle']['voix'] == 8 and dep['voix']['voix'] == 7 and dep['voix']['retrait'] == 1          # l'élu du bureau ne vote pas ; l'élu désigné, si
    assert 'un seul est permis' in deux['salle']['points'][0] and deux['salle']['voix'] == 9 and conv == ['A']


def test_la_demonstration_se_recalcule():
    ecarts = []; nom = {i: a['Nom_court'] for i, a in enumerate(D['Aides'], 1)}
    for d in D['Dossiers']:
        assert d['Exercice'] < N or 'Vote' not in d; assert not d.get('Vote') or d['Rapport']
        if d.get('Vote') and nom[d['Aide']] == 'Effectifs des clubs':
            plein = d['Licencies'] * (2 if d['Discipline'] == 'Randonnée' else 3) + d['Licencies_handicap'] * 12 + d['Arbitres'] * 6; aide = any(x['Structure'] == d['Structure'] and x['Exercice'] == d['Exercice'] and nom[x['Aide']] in ('Clubs de haut niveau', 'Structures de formation', 'Comités sportifs') for x in D['Dossiers'])
            if abs(d['Vote'] - plein / (2 if aide else 1)) > .01:
                ecarts.append(d['Num_depot'])
    assert not ecarts and len(D['Dossiers']) > 300


# ---------- les écrans, dans un Grist simulé ----------
def tables(piege=False, vide=False):
    T, garde = {}, {t['id'] for t in B['tables'] if t['role'] == 'referentiel'}
    for t in B['tables']:
        L = [] if vide and t['id'] not in garde else D.get(t['id'], []); T[t['id']] = {'id': list(range(1, len(L) + 1))}
        for c in t['colonnes']:
            v = []
            for i, l in enumerate(L):
                x = l.get(c['id'])
                if c['type'] == 'Date':
                    x = fabriquer_base.en_date(x, None) if x else None
                elif c['id'] == 'Modalite':
                    m = l.get('Vote') or l.get('Propose') or 0; s = D['Aides'][l['Aide'] - 1]['Seuil_deux_fois']; x = 'En deux fois' if m >= s else 'En une fois' if m else ''
                elif piege and c['type'] == 'Text' and c['id'] not in GARDES:
                    x = f'{x or ""}{PIEGE}{i}'
                v.append(x if x is not None else ('' if c['type'] in ('Text', 'Choice') else False if c['type'] == 'Bool' else 0 if c['type'].startswith('Ref:') or c['type'] in ('Int', 'Numeric') else None))
            T[t['id']][c['id']] = v
        T[t['id']]['Exemple'] = [True] * len(L)
    return T


class Grist:
    def __init__(self, p, tmp_path):
        self.nav, self.tmp = p.chromium.launch(), tmp_path

    def ouvrir(self, ecran, T, attendre):
        simu = ('<script>window.T=' + json.dumps(T, ensure_ascii=False).replace('</', '<\\/') + ';window.CREES=[];window.SUPPRIMES=[];' + tester_widget.ACTIONS_SIMULEES +
                'window.grist={ready(){},onRecord(){},onRecords(f){setTimeout(()=>f([]),0)},docApi:{fetchTable:async(n)=>{if(!T[n])throw new Error("KeyError "+n);return JSON.parse(JSON.stringify(T[n]))},applyUserActions:async(a)=>appliquerActions(a)}};</script>')
        html = (SKILL / f'assets/bases-types/subventions/{ecran}.html').read_text(encoding='utf-8'); assert html.count('<script src="grist-plugin-api.js"></script>') == 1
        f = self.tmp / f'{ecran}.html'; f.write_text(html.replace('<script src="grist-plugin-api.js"></script>', simu), encoding='utf-8')
        pg = self.nav.new_page(viewport={'width': 1400, 'height': 950}, locale='fr-FR'); pg.er, pg.reseau = [], []
        pg.on('pageerror', lambda e: pg.er.append(str(e))); pg.on('request', lambda r: pg.reseau.append(r.url) if r.url.startswith('http') else None)
        pg.goto(f.as_uri()); pg.wait_for_selector(attendre, timeout=20000); pg.wait_for_timeout(500)
        return pg


ECRANS = {'guichet': '.dossards', 'seance': '#scene h1, #scene h2', 'cartes': '#carte path.t, #st', 'statistiques': '#vue h1', 'evaluation': '.relaisv'}


@pytest.fixture
def grist(tmp_path):
    with pw.sync_playwright() as p:
        g = Grist(p, tmp_path); yield g; g.nav.close()


def test_chaque_ecran_s_ouvre(grist):
    total = sum(d.get('Vote') or 0 for d in D['Dossiers'] if d['Exercice'] == N - 1); lu = f'{round(total + 1e-9):,}'.replace(',', ' ')
    for e, a in ECRANS.items():
        pg = grist.ouvrir(e, tables(), a); t = re.sub(r'[\u00a0\u202f]', ' ', pg.inner_text('body')); assert not pg.er and not pg.reseau and len(t) > 200, (e, pg.er, pg.reseau)
        if e in ('cartes', 'statistiques'):
            assert lu in t, (e, lu)                                                                       # le même total partout
        pg.close()


def test_donnees_piegees_et_base_vide(grist):
    for e, a in ECRANS.items():
        pg = grist.ouvrir(e, tables(piege=True), a)
        for v in ('importer', 'instruire', 'logiciel', 'rapport', 'bilans', 'aide') if e == 'guichet' else ():
            pg.click(f'nav [data-v={v}]'); pg.wait_for_timeout(150)
        for _ in range(int(pg.inner_text('#num').split('/')[1]) - 1 if e == 'seance' else 0):
            pg.click('#ap'); pg.wait_for_timeout(80)
        assert pg.evaluate('window.__xss') is None and not pg.er, (e, pg.er); pg.close()
        pg = grist.ouvrir(e, tables(vide=True), a if e != 'seance' else '#scene section'); assert not pg.er, (e, pg.er); pg.close()


def word(pg, quoi, tmp):
    with pg.expect_download() as t:
        pg.click(quoi)
    f = tmp / t.value.suggested_filename; t.value.save_as(f); return f


def texte(f):
    z = zipfile.ZipFile(f); assert z.testzip() is None
    for n in z.namelist():
        if n.endswith(('.xml', '.rels')):
            xml.dom.minidom.parseString(z.read(n))                                                        # un Word qui s'ouvre
    return re.sub(r'[\u00a0\u202f]', ' ', re.sub(r'<[^>]+>', '', z.read('word/document.xml').decode()))


def test_import_puis_documents(grist, tmp_path):
    pg = grist.ouvrir('guichet', tables(), '.dossards'); n = len(D['Dossiers']); lignes = lambda t: pg.evaluate('t => T[t].id.map((id, i) => Object.fromEntries(Object.keys(T[t]).map(c => [c, T[t][c][i]])))', t)
    pg.click('nav [data-v=importer]'); pg.click('[data-a=imp-exemple]'); pg.click('[data-a=imp-ecrire]'); pg.wait_for_selector('[data-a=voir-importes]'); neufs = lignes('Dossiers')[n:]
    assert len(neufs) == 6 and all(d['Structure'] and d['Etape'] == 'À instruire' for d in neufs) and not re.search(r'@|01 99', json.dumps(neufs, ensure_ascii=False)) and len(lignes('Structures')) == len(D['Structures']) + 1
    pg.click('[data-a=imp-autre]'); pg.click('[data-a=imp-exemple]'); pg.wait_for_timeout(300); assert pg.is_disabled('[data-a=imp-ecrire]') and len(lignes('Dossiers')) == n + 6                    # le même fichier : rien de neuf
    pg.click('nav [data-v=rapport]'); pg.click('[data-a=ong]:has-text("Documents")'); M = sum(d['Propose'] for d in D['Dossiers'] if d.get('Rapport') == len(D['Rapports'])); somme = f'{M:,.0f} €'.replace(',', ' ')
    for q in ('Rapport', 'Annexe au rapport', 'Projet de délibération', 'Fiches de présentation', 'Fiche du rapporteur'):
        t = texte(word(pg, f'[data-a=doc]:has-text("{q}")', tmp_path)); assert 'Val-Fictif' in t or q.startswith('Fiche'), q
        if q in ('Rapport', 'Projet de délibération'):
            assert 'EXEMPLE FICTIF' in t and (somme in t or q != 'Rapport')
    pg.click('[data-a=ong]:has-text("Séance et suites")'); f = word(pg, '[data-a=convs]', tmp_path); L = zipfile.ZipFile(f).namelist(); assert len(L) == 2
    t = texte(io.BytesIO(zipfile.ZipFile(f).read(L[0]))); assert 'n° 2018-06' in t and 'engagement républicain' in t and 'service juridique' in t and not re.search(r'\{[A-Z]+\}', t)
    assert not pg.er and not pg.reseau, pg.er


# ---------- le territoire, les états des fédérations, le classeur de l'année ----------
CARRE = lambda x, y: {'type': 'Polygon', 'coordinates': [[[x, y], [x + .1, y], [x + .1, y + .1], [x, y + .1], [x, y]]]}
FAUX = {'58001': ('Première', 1000, 'Nord'), '58002': ('Deuxième <img src=x onerror="window.__xss=1">', 500, 'Nord'), '58003': ('Troisième', 250, 'Sud')}


def site(u):
    """Les sites publics, imités : mêmes adresses, mêmes champs, trois communes."""
    import urllib.parse
    p = urllib.parse.urlparse(u); h, c, q = p.hostname, p.path, urllib.parse.parse_qs(p.query); w = (q.get('where') or [''])[0]
    if h == 'geo.api.gouv.fr':
        if c == '/epcis':
            return [{'nom': 'CC des Trois', 'code': '200000001'}]
        if c == '/communes':
            return [{'code': k, 'population': v[1], 'codeDepartement': '58', 'codeRegion': '27'} for k, v in FAUX.items()] + [{'code': '45001', 'population': 8250, 'codeDepartement': '45', 'codeRegion': '24'}]
        assert c in ('/departements/58/communes', '/epcis/200000001/communes'), u
        return [{'code': k, 'nom': v[0], 'population': v[1], 'epci': {'nom': 'CC des Trois'}, 'contour': CARRE(3 + i / 10, 47)} for i, (k, v) in enumerate(FAUX.items())]
    if h == 'www.data.gouv.fr':
        return {'resources': [{'id': f'{n}{a}', 'url': f'https://static.data.gouv.fr/x/v_{n}_{a}.csv'} for n in ('commune', 'canton') for a in (2025, 2026)]}
    if h == 'tabular-api.data.gouv.fr':
        assert '2026' in c, u                                                                                 # le découpage le plus récent
        L = [{'CAN': '5801', 'LIBELLE': 'Nord'}, {'CAN': '5802', 'LIBELLE': 'Sud'}] if 'canton' in c else [{'COM': k, 'CAN': '5801' if v[2] == 'Nord' else '5802'} for k, v in FAUX.items()]
        return {'data': L, 'meta': {'total': len(L)}}
    j = re.search(r'/datasets/([\w-]+)/', c)[1]
    if j == 'lics_cc' and 'sum' in (q.get('select') or [''])[0]:
        return {'results': [{'t': 330 if '58' in w or '27' in w else 2000}]}
    if j == 'lics_cc':
        return [{'cc_2024': k, 'code_fede_ref': f, 'lics_tot': n, 'lics_f': n // 2, 'lics_u20': n // 4, 'annee': '2023', 'dep_l': '58 - Nièvre', 'newreg': '27', 'newreg_l': '27 - Bourgogne-Franche-Comté', 'federations_sportives': N1} for k, f, n, N1 in
                (('58001', 111, 200, 'Fédération Française de Football'), ('58001', 117, 30, 'Fédération Française de Judo'), ('58002', 111, 80, 'Fédération Française de Football'), ('58003', 111, 20, 'Fédération Française de Football'))]
    if j == 'clubs_cc':
        return [{'cc_2024': '58001', 'code_fede_ref': 111, 'n_actifs_clubs': 2, 'n_actifs_epa': 0}]
    if j == 'lics_dep' and 'dep_name' in q['select'][0]:
        return [{'dep': '58', 'dep_name': 'Nièvre', 'newreg': '27', 'reg_name': 'Bourgogne-Franche-Comté', 'lics': 360, 'pop': 1750, 'annee': '2025'}] + [{'dep': f'{d:02}', 'dep_name': f'Dép. {d}', 'newreg': '27' if d < 3 else '11', 'reg_name': 'Bourgogne-Franche-Comté' if d < 3 else 'Île-de-France', 'lics': 1000, 'pop': 5000, 'annee': '2025'} for d in range(1, 96) if d not in (20, 58)]
    return {'lics_dep': [{'code_fede_ref': '111', 'federations_sportives': 'Fédération Française de Football', 'lics': 320, 'annee': '2025'}, {'code_fede_ref': '117', 'federations_sportives': 'Fédération Française de Judo', 'lics': 40, 'annee': '2025'}] + [{'code_fede_ref': str(900 + i), 'federations_sportives': f'Fédération {i}', 'lics': 0, 'annee': '2025'} for i in range(45)],
            'lics_dep_age_sexe': [{'code_fede_ref': 111, 'sexe': 'F', 'trage': '10 à 14 ans', 'lics': 80}, {'code_fede_ref': 111, 'sexe': 'M', 'trage': '30 à 34 ans', 'lics': 240}, {'code_fede_ref': 117, 'sexe': 'M', 'trage': '0 à 4 ans', 'lics': 40}],
            'clubs_dep': [{'code_fede_ref': 111, 'annee': '2024', 'n_actifs_clubs': 9, 'n_actifs_epa': 0}, {'code_fede_ref': 111, 'annee': '2025', 'n_actifs_clubs': 3, 'n_actifs_epa': 0}, {'code_fede_ref': 117, 'annee': '2025', 'n_actifs_clubs': 1, 'n_actifs_epa': 0}],
            'data-es': [{'new_code': '58001', 'aps_name': ['Football / Football en salle (Futsal)']}, {'new_code': '58001', 'aps_name': None}, {'new_code': '58003', 'aps_name': ['Judo']}]}[j]


def brancher(pg, T0=None):
    def repondre(r):
        r.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=json.dumps(site(r.request.url)))
    pg.route(re.compile('^https://'), repondre)
    pg.click('nav [data-v=importer]'); pg.click('.ong button:has-text("Données publiques")'); pg.wait_for_selector('#territoire')


def rangees(pg, t):
    return pg.evaluate('t => T[t].id.map((id, i) => Object.fromEntries(Object.keys(T[t]).map(c => [c, T[t][c][i]])))', t)


def test_choisir_son_departement(grist):
    pg = grist.ouvrir('guichet', tables(), '.dossards'); brancher(pg); assert not pg.reseau                     # rien ne part avant un clic
    pg.select_option('[data-te=d]', '58'); pg.wait_for_function("document.querySelectorAll('[data-te=e] option').length === 2"); pg.click('[data-a=te-lire]'); pg.wait_for_selector('[data-a=te-ok]')
    t = re.sub(r'[\u00a0\u202f]', ' ', pg.inner_text('#territoire .frl')); assert '3 communes, 1 750 habitants, 2 cantons' in t and '360 licences et 4 clubs, 2 fédérations (2025)' in t and 'inventés sont retirés' in t and not pg.locator('#territoire .note').count(), t
    assert len(rangees(pg, 'Communes')) == 68 and pg.input_value('#tenom') == 'Département de la Nièvre'         # lu, pas encore écrit
    pg.click('[data-a=te-ok]'); pg.wait_for_selector('[data-a=an-lire]'); c, f, p, o, s = (rangees(pg, x) for x in ('Communes', 'Federations', 'Pratique', 'Organisation', 'Sources'))
    assert [(x['Code_insee'], x['Canton'], x['Population'], x['Licences'], x['Annee'], x['Equipements'], x['Detail_licences']) for x in c] == [('58001', 'Nord', 1000, 230, 2023, 2, '111:200;117:30'), ('58002', 'Nord', 500, 80, 2023, 0, '111:80'), ('58003', 'Sud', 250, 20, 2023, 1, '111:20')]
    assert [(x['Code'], x['Licences'], x['Clubs'], x['Annee'], x['Femmes'], x['Moins_de_20_ans'], x['Mots']) for x in f] == [('111', 320, 3, 2025, .25, .25, 'football futsal'), ('117', 40, 1, 2025, 0, 1, MOTS['117'][0])]
    assert {(x['Territoire'], x['Niveau']): (x['Licences'], x['Population']) for x in p}[('Bourgogne-Franche-Comté', 'Région')] == (2360, 11750) and [x['Licences'] for x in p if x['Territoire'] == 'Nièvre'] == [360]
    assert (o[0]['Nom'], o[0]['Territoire'], o[0]['Signataire'], o[0]['Logo'], o[0]['Annee_licences']) == ('Département de la Nièvre', 'Nièvre', '', '', 2025) and all(x['Mise_a_jour'] and x['Adresse'].startswith('https://') for x in s)
    assert not any(rangees(pg, x) for x in ('Dossiers', 'Structures', 'Rapports', 'Elus', 'Credits', 'Bilans')) and rangees(pg, 'Aides') and rangees(pg, 'Baremes') and rangees(pg, 'Regles')      # plus rien d'inventé sous un vrai nom ; les modèles restent
    pg.click('[data-a=an-lire]'); pg.wait_for_selector('[data-a=an-ok]'); assert pg.inner_text('#vue').count('Rien de nouveau') == 4 and pg.is_disabled('[data-a=an-ok]')                       # relire le même jour ne change rien
    assert {re.search(r'//([^/]+)', u)[1] for u in pg.reseau} <= SITES and pg.evaluate('window.__xss') is None and not pg.er, pg.er
    T = pg.evaluate('T'); pg.close()
    for e, a in (('cartes', '#carte path.t'), ('statistiques', '.tb'), ('evaluation', '.relaisv'), ('seance', '#scene section')):
        pg = grist.ouvrir(e, T, a); t = pg.inner_text('body'); assert 'Nièvre' in t and 'Fictif' not in t and not pg.er and not pg.reseau and pg.evaluate('window.__xss') is None, (e, pg.er)
        assert e != 'cartes' or pg.locator('#carte path.t').count() == 2; pg.close()


def test_choisir_son_intercommunalite(grist):
    T = tables(); T['Dossiers']['Exemple'][-1] = False; pg = grist.ouvrir('guichet', T, '.dossards'); brancher(pg); pg.select_option('[data-te=d]', '58'); pg.wait_for_function("document.querySelectorAll('[data-te=e] option').length === 2"); pg.select_option('[data-te=e]', '200000001')
    pg.click('[data-a=te-lire]'); pg.wait_for_selector('[data-a=te-ok]'); assert 'mêlés aux vrais dossiers' in pg.inner_text('#territoire .frl') and pg.input_value('#tenom') == 'Communauté de communes des Trois'
    pg.click('[data-a=te-ok]'); pg.wait_for_selector('[data-a=an-lire]'); f, p, o = (rangees(pg, x) for x in ('Federations', 'Pratique', 'Organisation'))
    assert len(rangees(pg, 'Dossiers')) == len(D['Dossiers'])                                                 # un vrai dossier est là : rien n'est retiré
    assert [(x['Code'], x['Licences'], x['Clubs'], x['Femmes']) for x in f] == [('111', 300, 2, .5), ('117', 30, 0, .5)] and o[0]['Type'] == 'Commune ou intercommunalité'
    assert [(x['Territoire'], x['Niveau'], x['Licences'], x['Population']) for x in p] == [('CC des Trois', 'Commune ou intercommunalité', 330, 1750), ('Nièvre', 'Département', 330, 1750), ('Bourgogne-Franche-Comté', 'Région', 330, 1750), ('France', 'France', 2000, 10000)] and not pg.er


def test_site_public_en_panne(grist):
    pg = grist.ouvrir('guichet', tables(), '.dossards'); brancher(pg); pg.unroute(re.compile('^https://')); pg.route(re.compile('^https://'), lambda r: r.fulfill(status=503, body='') if 'geo.api' not in r.request.url else r.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=json.dumps(site(r.request.url))))
    pg.select_option('[data-te=d]', '58'); pg.click('[data-a=te-lire]'); pg.wait_for_selector('#territoire .note', timeout=30000)
    assert 'recommencer' in pg.inner_text('#territoire .note') and pg.locator('[data-a=te-ok]:enabled').count() == 0 and len(rangees(pg, 'Communes')) == 68 and not pg.er


@pytest.mark.skipif(not NODE, reason='node absent')
def test_le_guichet_et_le_script_disent_pareil(tmp_path):
    """Deux chemins vers les mêmes données : les mots des fédérations et la simplification des contours sont les mêmes."""
    import math
    import preparer_territoire
    P = [[47 + math.sin(i / 7) / 9 + (i % 5) / 2000, 3 + i / 400] for i in range(300)]; f = tmp_path / 'm.js'
    f.write_text("const S = process.argv[2] + '/'; global.R = require(S + 'regles.js'); global.L = require(S + 'lecture.js'); global.W = require(S + 'documents.js'); const A = require(S + 'annuelles.js'); console.log(JSON.stringify([A.MOTS, A.simplifier(JSON.parse(require('fs').readFileSync(0, 'utf8')), .0015), A.DEPS.map(d => A.nomComplet({ Genre: 'Département', Code: d[0], Nom: d[1] }))]))", encoding='utf-8')
    r = subprocess.run([NODE, str(f), str(ICI / 'sources')], input=json.dumps(P), capture_output=True, text=True, encoding='utf-8'); assert r.returncode == 0, r.stderr[-600:]
    mots, points, noms = json.loads(r.stdout); assert mots == MOTS and points == preparer_territoire.simplifier(P, .0015) and 4 < len(points) < 300
    assert len(noms) == 101 and {'Département du Gers', 'Département de l’Ain', 'Département des Vosges', 'Département de la Somme', 'Département d’Ille-et-Vilaine'} <= set(noms)


def test_etat_d_un_comite(grist):
    pg = grist.ouvrir('guichet', tables(), '.dossards'); pg.click('nav [data-v=importer]'); pg.click('.ong button:has-text("États")'); pg.click('[data-a=et-essai]'); assert re.findall(r'\d+', pg.inner_text('.chif'))[1:] == ['2', '0', '1']
    pg.click('[data-a=et-ref]'); pg.click('[data-a=et-ok]'); pg.wait_for_selector('#etats'); L = [d for d in rangees(pg, 'Dossiers') if d['Etat_source']]; ecrits = [d for d in L if 'Déclaré' in (d['Note'] or '')]
    assert len(ecrits) == 2 and all(d['Licencies'] == d['Etat_licencies'] for d in ecrits) and sum(d['Etat_licencies'] is None for d in L) == 1 and not pg.er and not pg.reseau
    pg.click('summary:has-text("Coller")'); pg.fill('#cetat', 'Nom;Prénom;Date de naissance;Club\nX;Y;01/01/2010;Z'); pg.click('[data-a=et-coller]'); assert 'une ligne par personne' in pg.inner_text('#dit')                       # une liste de licenciés est refusée


def test_classeur_de_l_annee(grist, tmp_path):
    openpyxl = pytest.importorskip('openpyxl'); pg = grist.ouvrir('guichet', tables(), '.dossards'); pg.click('nav [data-v=importer]'); pg.click('.ong button:has-text("Données publiques")'); pg.fill('#anex', str(N + 1)); pg.dispatch_event('#anex', 'change')
    f = word(pg, '[data-a=an-xlsx]', tmp_path); w = openpyxl.load_workbook(f); b, g, c = w['Baremes'], w['Regles'], w['Credits']; hn = [r for r in b.iter_rows(min_row=2) if r[0].value == 'Clubs de haut niveau']; assert hn and all('à confirmer' in r[8].value for r in hn) and all(r[4].value is None for r in hn)
    ancien = hn[0][3].value; hn[0][3].value = ancien * 2; g['B2'], g['D2'] = 4, 'Délibération n° 3, page 1'; c['D2'], c['E2'] = 20000, 'Budget, page 40'; b.append(['Aide inconnue', 'Judo', 'X', 10, None, None, None, None, 'Page 1']); b.append(['Comités sportifs', 'Judo', 'X', 10, None, None, None, None, None])
    for r in hn[:-1]:
        r[8].value = 'Délibération n° 3, annexe 1, page 2'
    w.save(f); pg.set_input_files('#fan', str(f)); pg.wait_for_selector('[data-a=an-imp]'); t = pg.inner_text('#vue'); assert 'aide inconnue' in t and 'source absente' in t and 'ne pas être appliqué à moitié' in t
    for r in hn:
        r[8].value = 'Délibération n° 3, annexe 1, page 2'
    b.delete_rows(b.max_row - 1, 2); w.save(f); pg.set_input_files('#fan', str(f)); pg.wait_for_timeout(300); t = pg.inner_text('#vue'); assert 'aide inconnue' not in t and 'écart de plus de 50' in t; pg.click('[data-a=an-imp]'); pg.wait_for_timeout(400)
    n = [x for x in rangees(pg, 'Baremes') if x['Exercice'] == N + 1]; assert len(n) == len(hn) and n[0]['Montant'] == ancien * 2 and not any(x['Valide'] for x in n) and rangees(pg, 'Regles')[0]['Valeur'] == 4 and [x['Montant'] for x in rangees(pg, 'Credits') if x['Exercice'] == N + 1] == [20000]
    pg.evaluate("navigator.clipboard.writeText = async t => { window.COPIE = t }"); pg.click('[data-a=an-prompt]'); q = pg.evaluate('window.COPIE'); assert 'Département du Val-Fictif' in q and 'Ne rien inventer' in q and str(N + 1) in q and not pg.er and not pg.reseau


def test_evaluation_en_fiches(grist):
    pg = grist.ouvrir('evaluation', tables(), '.fin'); lu = lambda q: re.sub(r'[\u00a0\u202f]', ' ', pg.inner_text(q)); aides = {D['Structures'][d['Structure'] - 1].get('Commune') for d in D['Dossiers'] if d['Exercice'] == N - 1 and d.get('Vote')}; c = [x for x in D['Communes'] if x['Commune'] in aides]
    assert pg.locator('.fin').count() == len(D['Indicateurs']) and pg.locator('.phr li').count() == len(D['Objectifs'])
    assert f"{round(len(c) / len(D['Communes']) * 100)} communes sur 100 : {round(sum(x['Population'] for x in c) / sum(x['Population'] for x in D['Communes']) * 100)} habitants sur 100" in lu('.phr')                                     # recompté ici, à part
    i = next(k for k, x in enumerate(D['Indicateurs'], 1) if x['Code'] == 'FEM'); assert not pg.is_visible(f'[data-cib="{i}"]'); pg.click(f'[data-o=c{i}] summary'); pg.fill(f'[data-cib="{i}"]', '45,5'); pg.press(f'[data-cib="{i}"]', 'Tab'); pg.wait_for_timeout(300)
    assert abs(rangees(pg, 'Indicateurs')[i - 1]['Cible'] - .455) < 1e-9 and pg.is_visible(f'[data-ann="{i}"]') and 'Cible : 45,5 %' in lu('#vue') and pg.locator('.pst').count() == 3 and not re.search('NaN|Infinity|undefined|null', lu('#vue')) and not pg.er


def test_toutes_les_annees(grist):
    pg = grist.ouvrir('statistiques', tables(), '#vue h1'); pg.select_option('[data-s=ex]', 'T'); red = {x['Dossier'] - 1: x['Montant'] for x in D['Reductions']}; total = sum(d.get('Vote') or 0 for i, d in enumerate(D['Dossiers'])); lu = re.sub(r'[\u00a0\u202f]', ' ', pg.inner_text('body'))
    assert f'{round(total):,}'.replace(',', ' ') in lu and f'{N - 5} à {N - 1}' in lu and red and not pg.er                                              # l'année en préparation n'entre pas dans le total


# ---------- la refaire chez soi ----------
def test_refaire_pour_un_autre_territoire(tmp_path):
    r = subprocess.run([sys.executable, str(SKILL / 'scripts/preparer_subventions.py'), '--exemple', '--nom', 'Ville de Beauval', '--court', 'Beauval', '--dossier', str(tmp_path / 'b')], capture_output=True, text=True, encoding='utf-8'); assert r.returncode == 0, r.stderr
    b = json.loads((tmp_path / 'b/subventions.json').read_text(encoding='utf-8')); assert b['donnees_fictives']['Organisation'][0]['Nom'] == 'Ville de Beauval' and 'Dossiers' not in b['donnees_fictives'] and 'Elus' not in b['donnees_fictives']
    r = subprocess.run([sys.executable, str(SKILL / 'scripts/fabriquer_base.py'), str(tmp_path / 'b/subventions.json'), '--controle'], capture_output=True, text=True, encoding='utf-8'); assert r.returncode == 0, r.stdout


def test_lecture_des_fichiers_publics():
    P = preparer_subventions; tete = '\ufeff"Code Commune";"Commune";"Code QPV";"Nom QPV";"Département";"Région";"Statut géo";"Code";"Fédération";"F - 5 à 9 ans";"F - 25 à 29 ans";"H - 5 à 9 ans";"H - NR";"Total"\n'
    corps = '"99001";"Un";"";"";"99";"Imaginaire";"1";"111";"FF de Football";"2";"1";"5";"2";"10"\n"99002";"Deux";"";"";"99";"Imaginaire";"1";"117";"FF de Judo";"3";"0";"1";"0";"4"\n"";"";"";"";"99";"Imaginaire";"4";"111";"FF de Football";"0";"0";"6";"0";"6"\n"98001";"Loin";"";"";"98";"Ailleurs";"1";"111";"FF de Football";"0";"0";"80";"0";"80"\n'
    x = P.lire_licences(io.BytesIO((tete + corps).encode()), {'99001', '99002'}, None, {'99'}); assert x['dep'] == {'99': 20, '98': 80} and x['tout'] == 100 and x['com'] == {'99001': {'111': 10}, '99002': {'117': 4}} and x['fed']['111'] == [10, 3, 7, 10]
    T = {'dep': '99', 'communes': {'99001': ['Un', 60, {'canton': 'Nord'}], '99002': ['Deux', 40, {'canton': 'Sud'}]}, 'groupes': {'canton': {'Nord': {'n': 'Nord'}, 'Sud': {'n': 'Sud'}}}}
    com, fed, pra = P.tables(T, {2023: x}, {'111': [3, 0]}, [{'new_code': '99001', 'aps_name': ['Judo']}, {'new_code': '99001', 'aps_name': None}], 'Imaginaire', 'Département', {'Imaginaire': 100}, {'France': 1000, 'departements': {'99': ('Quatre-vingt-dix-neuf', 100), '98': ('Quatre-vingt-dix-huit', 400)}})
    assert com[0]['Licences'] == 10 and com[0]['Canton'] == 'Nord' and com[0]['Equipements'] == 2 and com[0]['Detail_equipements'] == '117:1' and fed[0] == {'Federation': 'Fédération française de Football', 'Code': '111', 'Mots': 'football futsal', 'Clubs': 3, 'Etablissements': 0, 'Licences': 10, 'Licences_avant': 0, 'Femmes': .3, 'Moins_de_20_ans': .7}
    assert [(p['Territoire'], p['Licences']) for p in pra] == [('Imaginaire', 20), ('Quatre-vingt-dix-huit', 80), ('Imaginaire', 20), ('France', 100)]                                            # les licences sans commune connue comptent dans le département
    with pytest.raises(SystemExit, match='colonnes attendues introuvables'):
        P.lire_licences(io.BytesIO(b'a;b;c\n1;2;3\n'), set(), None, set())


def test_droit_cite():
    """Les articles cités sont ceux qui ont été relus le 28 décembre 2026 ; en changer un demande de le relire."""
    s = (ICI / 'sources/regles.js').read_text(encoding='utf-8'); assert set(re.findall(r'[LR]\. \d{4}-\d+(?:-\d+)?', s)) == {'L. 3121-14-1', 'L. 3121-16', 'L. 3132-5', 'L. 3121-19', 'L. 2121-17', 'L. 2121-20', 'L. 2131-11', 'L. 2121-12', 'L. 2121-11', 'L. 1111-6'}
