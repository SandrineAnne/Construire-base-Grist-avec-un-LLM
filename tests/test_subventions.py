# SPDX-License-Identifier: EUPL-1.2
"""Base « subventions » : du fichier de la plateforme au Word de la délibération, dans un Grist simulé, avec ses données inventées.
- les règles de calcul donnent les montants attendus, écrits ici à la main ; chaque montant de la démonstration se recalcule ;
- le quorum, les pouvoirs et les élus intéressés suivent le code général des collectivités territoriales ;
- l'export inventé s'importe sans ses données personnelles, une seule fois ; le rapport, l'annexe, la délibération et la convention s'ouvrent ;
- des données piégées partout : rien n'est exécuté ; aucun appel extérieur ; une base vide ne casse aucun écran ;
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


# ---------- les écrans et leurs sources ----------
def test_ecrans_assembles_et_neutres():
    r = subprocess.run([sys.executable, str(ICI / 'assembler.py'), '--controle'], capture_output=True, text=True, encoding='utf-8'); assert r.returncode == 0, r.stdout + r.stderr
    for f in [*ICI.rglob('*'), *(SKILL / 'assets/bases-types/subventions').iterdir()]:
        if f.is_file() and f.suffix not in ('.skill', '.png'):
            t = f.read_text(encoding='utf-8').lower(); assert not re.search(r'orl[ée]ans\b|\be-?sub\b', t), f
    assert '30' not in D['Organisation'][0]['Nom'] and 'Fictif' in D['Organisation'][0]['Nom']
    assert not re.search(r'https?://(?!data\.geopf\.fr|www\.w3\.org|schemas\.)', ''.join((SKILL / f'assets/bases-types/subventions/{e}.html').read_text(encoding='utf-8') for e in ('guichet', 'seance', 'cartes', 'statistiques', 'evaluation')))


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
