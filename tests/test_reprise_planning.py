# SPDX-License-Identifier: EUPL-1.2
"""« Reprendre un Excel », la page qui lit un planning Excel en grille, dans un navigateur et un Grist simulé.
Des plannings inventés, de formes différentes, sont tirés d'une même vérité (plannings_inventes.py) ; les lignes que la page écrirait sont dépliées ici, jour par jour, et comparées à cette vérité.
Aucun nom n'entre dans la base, rien ne s'exécute, rien ne part. Dans un vrai Grist : tests/test_reprise_planning_grist_reel.py."""
import collections
import csv
import datetime as dt
import io
import json
import pathlib
import re

import pytest

import plannings_inventes as inv

pw = pytest.importorskip('playwright.sync_api')
RACINE = pathlib.Path(__file__).resolve().parent.parent
PAGE = (RACINE / 'bases/planning-annualise/ecrans/reprendre-un-excel.html').read_text(encoding='utf-8')
B = json.loads((RACINE / 'construire-base-grist/assets/bases-types/planning-annualise.json').read_text(encoding='utf-8'))
FAUX = (RACINE / 'construire-base-grist/assets/ecrans/exemple/faux_grist.js').read_text(encoding='utf-8')
D, J = dt.date, lambda s: dt.date(1970, 1, 1) + dt.timedelta(days=s // 86400)
JOURS = inv.JO
HEURES = {'M': '6h30-13h30', 'S': '13h30-21h', 'J': '8h30-12h / 13h-17h30', 'W': '9h-13h / 14h-18h'}
AN, SCOLAIRE = inv.verite(D(2027, 1, 1), D(2027, 12, 31)), inv.verite(D(2026, 9, 1), D(2027, 8, 31), graine=5)
net = lambda t: re.sub('[\u00a0\u202f]', ' ', t)


def donnees(acces=None):
    T = {t['id']: {'id': [], **{c['id']: [] for c in t['colonnes']}} for t in B['tables']}; C = [(t, c) for t in B['tables'] for c in t['colonnes']]; R = {t['id']: i + 1 for i, t in enumerate(B['tables'])}
    T['_grist_Tables'] = {'id': list(R.values()), 'tableId': list(R)}; T['_grist_Tables_column'] = {'id': list(range(1, len(C) + 1)), 'colId': [c['id'] for _, c in C], 'parentId': [R[t['id']] for t, _ in C], 'label': [c['libelle'] for _, c in C], 'type': [c['type'] for _, c in C],
        'isFormula': ['formule' in c for _, c in C], 'formula': [c.get('formule', '') for _, c in C], 'widgetOptions': [''] * len(C), 'visibleCol': [0] * len(C), 'description': [''] * len(C)}
    if acces:
        T['Acces'] = {'id': [1], 'Courriel': ['a@exemple.fr'], 'Profil': [acces]}
    return T


@pytest.fixture(scope='module')
def navigateur():
    with pw.sync_playwright() as p:
        n = p.chromium.launch(); yield n; n.close()


class Ecran:
    def __init__(self, nav, T=None, largeur=1200):
        self.p = p = nav.new_context(viewport={'width': largeur, 'height': 900}, locale='fr-FR', timezone_id='Europe/Paris', accept_downloads=True).new_page(); self.err, self.dehors = [], []; p.on('pageerror', lambda e: self.err.append(str(e))); faux = FAUX.replace('__DONNEES__', json.dumps(T or donnees(), ensure_ascii=False))
        def rep(r):
            u = r.request.url
            if u.endswith('/w.html'): r.fulfill(body=PAGE, content_type='text/html; charset=utf-8')
            elif u.endswith('grist-plugin-api.js'): r.fulfill(body=faux, content_type='text/javascript; charset=utf-8')
            elif u.startswith(('blob:', 'data:')): r.continue_()
            else: self.dehors.append(u); r.abort()
        p.route('**/*', rep); p.goto('http://localhost/w.html'); p.wait_for_selector('main #haut, main .bande')

    def titre(self): return net(self.p.inner_text('h1'))
    def remplir(self, sel, v): self.p.fill(sel, v); self.p.press(sel, 'Tab'); self.p.wait_for_timeout(40)
    def suite(self): self.p.click('[data-rp=suite]'); self.p.wait_for_timeout(120)
    def tables(self): return self.p.evaluate('T')

    def charger(self, f):
        self.p.set_input_files('#rp-f', str(f)); self.p.wait_for_function("document.querySelector('.etapes') || document.querySelector('main .bande')", timeout=20000); self.p.wait_for_timeout(100)

    def codes(self, sens=None):
        """Répondre comme une personne du service."""
        if self.p.query_selector('[data-rp-c=postes]'):
            self.remplir('[data-rp-c=postes]', 'Surveillance')
        for c in self.p.evaluate("[...document.querySelectorAll('.codes .code')].map(x => x.dataset.vise)"):
            s = f'.code[data-vise={json.dumps(c)}] '; h = {'7': 'M', '7,5': 'S', '8': 'J', 'P': 'W'}.get(c)
            if h: self.remplir(s + '[data-rp-c^="heures:"]', HEURES[h])
            elif c in (sens or {'M': 'A'}): self.p.select_option(s + 'select', (sens or {'M': 'A'})[c]); self.p.wait_for_timeout(40)

    def jusqu_a_verifier(self, f, debut, service='Piscine', sens=None):
        self.charger(f); self.remplir('#s-nom', service); self.remplir('#s-deb', debut.isoformat()); self.suite(); liste = dict((net(l.query_selector('th').inner_text()).split('\n')[0], l.query_selector('input').input_value()) for l in self.p.query_selector_all('.rep tbody tr')); self.suite(); self.codes(sens); self.suite()
        assert 'Vérifier' in self.titre(), self.titre(); return liste

    def ecrire(self): self.p.click('[data-rp=ecrire]'); self.p.wait_for_function("document.querySelector('h1').textContent.includes('est dans la base')")


def deplier(T):
    """L'année de chacun, relue depuis les tables saisies : le même ordre de règles que la formule de la base, écrit autrement."""
    L = {t: [dict(zip(x, v)) for v in zip(*x.values())] for t, x in T.items() if not t.startswith('_')}; s = L['Services'][0]; H = {h['id']: h['Heures'] for h in L['Horaires']}; G = {(g['Agent'], g['Semaine_type']): g for g in L['Grille']}; C = {J(c['Lundi']): c['Semaine_type'] for c in L['Calendrier']}; F = {J(f['Jour_ferme']) for f in L['Fermetures']}; X = {(c['Agent'], J(c['Jour'])): c['Horaire'] for c in L['Changements']}; assert len(X) == len(L['Changements']), 'un jour changé deux fois'
    def lire(nom, j):
        a = next(a for a in L['Agents'] if a['Nom'] == nom); N = {x['Nature'] for x in L['Absences'] if x['Agent'] == a['id'] and J(x['Du']) <= j <= J(x['Au'])}
        if a['Arrivee'] and j < J(a['Arrivee']) or a['Depart'] and j > J(a['Depart']): return 'H', ''
        if j in F: return 'F', ''
        h = X.get((a['id'], j), (G.get((a['id'], C.get(j - dt.timedelta(j.weekday())))) or {}).get(JOURS[j.weekday()]) or 0); return ('A' if 'Absence' in N else 'C' if N else 'T' if h else 'R'), H.get(h, '')
    return L, lire


def comparer(lire, liste, verite, debut):
    n, faux = 0, []; fin = D(debut.year + 1, debut.month, 1) - dt.timedelta(1)
    for (i, j), c in verite.items():
        if debut <= j <= fin:
            k, h = lire(liste[inv.NOMS[i]], j); n += 1
            if not ((k, h) == ('T', HEURES[c]) if c in HEURES else k == {'CA': 'C', 'AM': 'A'}[c] if c in ('CA', 'AM') else k in 'FR' if c == 'F' else k in 'RF' or (k in 'CA' and not h)): faux.append((inv.NOMS[i], j.isoformat(), c, k, h))
    return n, faux


FORMES = {'mensuel': (inv.mensuel, 'a.xlsx', AN, D(2027, 1, 1)), 'couleurs': (inv.couleurs, 'b.xlsx', AN, D(2027, 1, 1)), 'hebdo': (inv.hebdo, 'c.xlsx', {k: v for k, v in AN.items() if k[1] < D(2026, 12, 28) + dt.timedelta(140)}, D(2027, 1, 1)), 'annee': (inv.annee, 'd.xlsx', AN, D(2027, 1, 1)),
          'scolaire': (inv.annee, 'planning 2026-2027.xlsx', SCOLAIRE, D(2026, 9, 1)), 'durees': (inv.durees, 'f.xlsx', {k: v for k, v in AN.items() if k[1].month < 4}, D(2027, 1, 1))}


@pytest.mark.parametrize('forme', FORMES)
def test_chaque_forme_jour_par_jour(navigateur, tmp_path, forme):
    fabrique, nom, verite, debut = FORMES[forme]; fabrique(AN if forme in ('hebdo', 'durees') else verite, tmp_path / nom); e = Ecran(navigateur); liste = e.jusqu_a_verifier(tmp_path / nom, debut); avant = e.p.evaluate('ACTES.length'); assert avant == 0, 'écrit avant d’avoir été relu'; e.ecrire(); L, lire = deplier(e.tables())
    n, faux = comparer(lire, liste, verite, debut); assert n > 600 and not faux, (n, len(faux), faux[:5]); assert not e.err and not e.dehors, (e.err, e.dehors)
    tout = json.dumps(e.p.evaluate('ACTES'), ensure_ascii=False); assert not [m for x in inv.NOMS for m in x.split() if m in tout]; assert 'aladie' not in tout and '"AM"' not in tout          # ni nom, ni motif
    if forme in ('mensuel', 'couleurs', 'annee'):
        assert collections.Counter(c['Semaine_type'] for c in L['Calendrier']).most_common(3)[0][1] >= 34 and len(L['Semaines_types']) <= 5, 'les semaines types ne sont pas retrouvées'
        assert len(L['Changements']) < 60, len(L['Changements'])


def test_total_du_fichier_compare(navigateur, tmp_path):
    """Un total qui ne tombe pas juste se voit."""
    from openpyxl import load_workbook
    f = tmp_path / 't.xlsx'; inv.mensuel(AN, f); w = load_workbook(f); c = w['Mars'].cell(5, 34); c.value += 12; w.save(f); e = Ecran(navigateur); e.jusqu_a_verifier(f, D(2027, 1, 1)); L = [net(x.inner_text()) for x in e.p.query_selector_all('.chiffres tbody tr')]; assert '12 h' in L[0] and all('aucun' in x for x in L[1:]), L


def test_sans_annee_on_demande(navigateur, tmp_path):
    from openpyxl import Workbook
    w = Workbook(); s = w.active; s.title = 'Feuil1'; s['B1'] = 'Avril'
    for j in range(1, 31): s.cell(2, 1 + j, j)
    for i in range(3):
        s.cell(3 + i, 1, inv.NOMS[i])
        for j in range(1, 31): s.cell(3 + i, 1 + j, '8h-12h / 13h-17h' if (i + j) % 3 else 'RH')
    w.save(tmp_path / 'x.xlsx'); e = Ecran(navigateur); e.charger(tmp_path / 'x.xlsx'); assert 'en avril, année à préciser' in net(e.p.inner_text('main')); e.remplir('#s-nom', 'Piscine'); e.suite(); assert 'Le fichier est lu' in e.titre() and e.p.get_attribute('#manque-rp', 'role') == 'alert'
    e.p.select_option('[data-rp-c^="an:"]', str(dt.date.today().year)); e.p.wait_for_timeout(100); assert '4 semaines' in e.titre() and e.p.input_value('#s-deb') == f'{dt.date.today().year}-04-01'; e.suite(); assert '3 personnes' in e.titre()


def test_un_planning_d_absences_demande_ce_que_vaut_une_case_vide(navigateur):
    """L'exemple du dépôt ne note que les absences : une case vide y veut dire « présent ». La prendre pour un repos viderait l'année."""
    e = Ecran(navigateur); e.charger(RACINE / 'construire-base-grist/assets/exemples/planning-excel-fictif.xlsx'); e.remplir('#s-nom', 'Bureau'); e.suite(); e.suite(); t = net(e.p.inner_text('.codes')); assert 'Case vide, du lundi au vendredi' in t and 'note surtout des absences' in t
    assert 'Case vide, du lundi au vendredi' not in net(e.p.inner_text('.brefs'))


def test_ce_qui_n_est_pas_un_planning(navigateur, tmp_path):
    from openpyxl import Workbook
    w = Workbook(); s = w.active; s.append(['Chapitre', 'Libellé', '2025', '2026'])
    for i in range(20): s.append([60 + i, 'Achats', i * 100, i * 110])
    w.save(tmp_path / 'budget.xlsx'); (tmp_path / 'vieux.xls').write_bytes(b'\xd0\xcf\x11\xe0' + b'0' * 600); (tmp_path / 'x.pdf').write_bytes(b'%PDF-1.4'); e = Ecran(navigateur)
    for f, mot in (('budget.xlsx', 'Aucune grille'), ('vieux.xls', 'ancien format .xls'), ('x.pdf', 'n’est pas un classeur')):
        e.charger(tmp_path / f); assert mot in net(e.p.inner_text('.bande')), f
    assert not e.err


def test_personnes(navigateur, tmp_path):
    f = tmp_path / 'a.xlsx'; inv.mensuel(AN, f); e = Ecran(navigateur); e.charger(f); e.remplir('#s-nom', 'Piscine'); e.suite(); p = e.p; assert p.input_value('.rep tbody tr:first-child input[type=text]') == 'Agent 1' and p.input_value('.rep tbody tr:first-child input[type=number]') == '80'
    e.remplir('.rep tbody tr:nth-child(1) input[type=text]', 'Durand Camille'); e.suite(); assert 'pas le nom entier' in net(p.inner_text('main')) and 'aucun nom' in e.titre()
    e.remplir('.rep tbody tr:nth-child(1) input[type=text]', 'Agent 2'); e.suite(); assert 'déjà pris' in net(p.inner_text('main')); e.remplir('.rep tbody tr:nth-child(1) input[type=text]', 'Camille')
    with p.expect_download() as d: p.click('[data-rp=liste]')
    garde = pathlib.Path(d.value.path()).read_text(encoding='utf-8-sig'); L = list(csv.reader(io.StringIO(garde), delimiter=';')); assert L[1] == ['DURAND Camille', 'Camille'] and len(L) == 9
    p.click('[data-rp^="hors:"] >> nth=7'); p.wait_for_timeout(60); assert len(p.query_selector_all('.rep tbody tr')) == 7; p.click('.plier summary'); p.click('[data-rp^="dedans:"] >> nth=-1'); p.wait_for_timeout(60); assert len(p.query_selector_all('.rep tbody tr')) == 8
    # La liste gardée redonne les mêmes numéros la fois suivante.
    (tmp_path / 'qui.csv').write_text(garde.replace('"Agent 3"', '"Agent 30"'), encoding='utf-8-sig'); p.set_input_files('#rp-l', str(tmp_path / 'qui.csv')); p.wait_for_timeout(200); assert [x.input_value() for x in p.query_selector_all('.rep tbody input[type=text]')][:3] == ['Camille', 'Agent 2', 'Agent 30']; assert not e.err


def test_saisonnier_et_nom_dans_une_case(navigateur, tmp_path):
    """Une personne présente deux mois sur douze a un contrat de deux mois ; « M (remplace Lou) » vaut « M », et le prénom reste dehors."""
    from openpyxl import load_workbook
    f = tmp_path / 'a.xlsx'; inv.mensuel(AN, f); w = load_workbook(f)
    for s in w.worksheets[:-1]:
        if s.title not in ('Juillet', 'Août'): s.delete_rows(12)
    c = next(x for x in w['Mars'][5] if x.value == 'M'); c.value = 'M (remplace Lou)'; w.save(f); e = Ecran(navigateur); e.charger(f); e.remplir('#s-nom', 'Piscine'); e.suite(); t = net(e.p.inner_text('.rep tbody tr:nth-child(8)')); assert 'Du 1 juil. au 31 août' in t, t; e.suite(); assert 'dont 1 avec une précision' in net(e.p.inner_text('main')); e.codes(); e.suite(); e.ecrire(); L, _ = deplier(e.tables()); a = L['Agents'][7]; assert (J(a['Arrivee']), J(a['Depart'])) == (D(2027, 7, 1), D(2027, 8, 31)); assert 'Lou' not in json.dumps(e.p.evaluate('ACTES'), ensure_ascii=False)


def test_retirer_defait_tout(navigateur, tmp_path):
    f = tmp_path / 'a.xlsx'; inv.mensuel(AN, f); e = Ecran(navigateur); avant = e.tables(); e.jusqu_a_verifier(f, D(2027, 1, 1)); e.ecrire(); e.p.click('[data-rp=retirer]'); e.p.wait_for_timeout(100); assert e.tables() != avant; e.p.click('[data-rp=retirer]'); e.p.wait_for_function("document.querySelector('h1').textContent.includes('Vérifier')"); assert e.tables() == avant


def test_un_refus_s_explique(navigateur, tmp_path):
    f = tmp_path / 'a.xlsx'; inv.mensuel(AN, f); e = Ecran(navigateur); e.jusqu_a_verifier(f, D(2027, 1, 1)); e.p.evaluate('window.REFUS = true'); e.p.click('[data-rp=ecrire]'); e.p.wait_for_selector('.faux[role=alert]'); assert 'Rien n’a été écrit' in net(e.p.inner_text('main')) and 'Vérifier' in e.titre()


def test_un_agent_ne_remplit_pas_la_base(navigateur):
    e = Ecran(navigateur, donnees('Contributeur')); assert not e.p.query_selector('#rp-f') and 'on regarde' in net(e.p.inner_text('main'))


def test_rien_du_fichier_ne_s_execute(navigateur, tmp_path):
    from openpyxl import Workbook
    M = '"><img src=x onerror="window.PIRATE=1">'; w = Workbook(); s = w.active; s.title = '<img src=x onerror=PIRATE=1>'[:31]; s['A1'] = 'Nom'
    for j in range(1, 32): s.cell(1, 1 + j, D(2027, 3, j)).number_format = 'dd/mm/yyyy'
    for i in range(3):
        s.cell(2 + i, 1, f'P{i} {M}')
        for j in range(1, 32): s.cell(2 + i, 1 + j, M if j % 3 else '8h-12h')
    s['A8'] = M; s['B8'] = M; w.save(tmp_path / 'x.xlsx'); e = Ecran(navigateur); e.charger(tmp_path / 'x.xlsx'); e.remplir('#s-nom', M); e.suite(); e.suite(); e.remplir('[data-rp-c=postes]', M); e.p.select_option('.code select', 'T'); e.p.wait_for_timeout(60); e.remplir('.code [data-rp-c^="heures:"]', '13h-17h'); e.remplir('.code [data-rp-c^="nomme:"]', M[:38]); e.suite(); e.p.wait_for_timeout(200)
    assert 'Vérifier' in e.titre(), e.titre(); e.ecrire(); e.p.wait_for_timeout(100); assert not e.p.evaluate('window.PIRATE') and not e.err and not e.dehors, (e.err, e.dehors)


@pytest.mark.parametrize('texte, lu', [('8h-12h / 13h-17h', '8h-12h / 13h-17h'), ('8-12 14-18', '8h-12h / 14h-18h'), ('de 9:00 à 17:30', '9h-17h30'), ('8h30-12h 13h-17h30', '8h30-12h / 13h-17h30'), ('8.30-12.00', '8h30-12h'), ('14h à 24h', '14h-24h'), ('08h00-12h00/13h30-17h15', '8h-12h / 13h30-17h15'), ('6 h 30 - 13 h 30', '6h30-13h30'), ('7,5', None), ('12/03', None), ('20h-6h', None), ('8h', None), ('M', None), ('8h-12h réunion', None), ('8h75-12h', None)])
def test_lire_un_horaire(ecran, texte, lu): assert ecran.p.evaluate('t => { const Q = RP.plages(t); return Q && RP.propre(Q); }', texte) == lu


@pytest.mark.parametrize('texte, lu', [('JANVIER 2027', {'a': 2027, 'm': 1}), ('janv 27', {'a': 2027, 'm': 1}), ('févr-27', {'a': 2027, 'm': 2}), ('Semaine du 04/01/2027 au 10/01/2027', {'a': 2027, 'n': 4, 'm': 1}), ('S12', {'w': 12}), ('Semaine 7', {'w': 7}), ('planning 2026-2027', {'ans': [2026, 2027]}), ('03-2027', {'a': 2027, 'm': 3}), ('Planning mardi', {}), ('du 29 mars au 4 avril', {'n': 29, 'm': 3})])
def test_lire_un_titre(ecran, texte, lu): assert ecran.p.evaluate('t => RP.titre(t)', texte) == lu


@pytest.fixture(scope='module')
def ecran(navigateur): return Ecran(navigateur)


def test_les_feries_sont_justes(ecran):
    for a, L in {2026: ['2026-04-06', '2026-05-14', '2026-05-25'], 2027: ['2027-03-29', '2027-05-06', '2027-05-17'], 2028: ['2028-04-17', '2028-05-25', '2028-06-05']}.items():
        F = ecran.p.evaluate('a => { const L = []; for (let j = Date.UTC(a, 0, 1) / 1000; j < Date.UTC(a + 1, 0, 1) / 1000; j += 86400) if (RP.ferie(j)) L.push(new Date(j * 1000).toISOString().slice(0, 10)); return L; }', a); assert len(F) == 11 and set(L) <= set(F), F


def test_le_fichier_d_essai_du_depot(navigateur):
    """Celui que propose la page, et que télécharge un visiteur : inventé, et lu sans une question de plus que le poste."""
    f = RACINE / 'docs/fichiers/planning-excel-invente.xlsx'; assert f.exists() and 'docs/fichiers/' + f.name in PAGE; e = Ecran(navigateur); e.charger(f); e.remplir('#s-nom', 'Essai'); e.suite(); e.suite(); assert '1 réponse à donner' in e.titre() and 'À quel poste' in net(e.p.inner_text('main'))
