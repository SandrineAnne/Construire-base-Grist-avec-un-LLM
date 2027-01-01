# SPDX-License-Identifier: EUPL-1.2
"""« Reprendre un planning Excel » dans un VRAI Grist de test. Des plannings inventés, de formes différentes, sont tirés d'une même vérité : qui fait quoi, chaque jour.
On les reprend comme les RH le feraient, puis on relit la base, jour par jour, sans passer par l'écran : elle doit dire la même chose que la vérité.

Sauté sans GRIST_URL, GRIST_CLE, GRIST_ESPACE et GRIST_ETAT. Le document de test est supprimé à la fin."""
import csv
import datetime as dt
import io

import pytest

import plannings_inventes as inv
from test_planning_annualise_grist_reel import PAGES, TABLES, api, essai, net, pytestmark  # noqa: F401

D = dt.date
AN = inv.verite(D(2027, 1, 1), D(2027, 12, 31))
SCOLAIRE = inv.verite(D(2026, 9, 1), D(2027, 8, 31), graine=5)
HEURES = {'M': '6h30-13h30', 'S': '13h30-21h', 'J': '8h30-12h / 13h-17h30', 'W': '9h-13h / 14h-18h'}
FORMES = {
    'mensuel': (inv.mensuel, 'planning 2027.xlsx', AN, D(2027, 1, 1)),
    'couleurs': (inv.couleurs, 'office.xlsx', AN, D(2027, 1, 1)),
    'hebdo': (inv.hebdo, 'semaines.xlsx', AN, D(2027, 1, 1)),
    'annee': (inv.annee, 'planning.xlsx', AN, D(2027, 1, 1)),
    'scolaire': (inv.annee, 'planning 2026-2027.xlsx', SCOLAIRE, D(2026, 9, 1)),
    'durees': (inv.durees, 'durees.xlsx', AN, D(2027, 1, 1)),
}


@pytest.fixture(scope='module')
def vide(essai):
    """La base, sans ses exemples : comme au premier jour."""
    for t in (*TABLES, 'Signal')[:-1]:
        L = [x['id'] for x in essai.lignes(t)]
        if L:
            api('POST', f'/docs/{essai.doc}/apply', [['BulkRemoveRecord', t, L]])
    return essai


def suite(f, h1=None):
    f.click('[data-rp=suite]'); f.page.wait_for_timeout(250)
    if h1:
        assert h1 in net(f.inner_text('h1')), f.inner_text('h1')


def remplir(f, sel, v):
    f.fill(sel, v); f.press(sel, 'Tab'); f.page.wait_for_timeout(80)


def reprendre(e, chemin, service, debut):
    """Ce que font les RH : le fichier, le service, les personnes, les codes ; on s'arrête avant d'écrire."""
    f = e.page('reprise'); f.set_input_files('#rp-f', str(chemin)); f.wait_for_selector('.etapes', timeout=15000)
    if f.query_selector('[data-rp-c=svc]'):
        f.select_option('[data-rp-c=svc]', label='Un nouveau service'); f.page.wait_for_timeout(100)
    remplir(f, '#s-nom', service); remplir(f, '#s-deb', debut.isoformat()); suite(f, 'aucun nom'); liste = [(net(l.query_selector('th').inner_text()).split('\n')[0], l.query_selector('input').input_value()) for l in f.query_selector_all('.rep tbody tr')]
    with f.page.expect_download() as d:
        f.click('[data-rp=liste]')
    garde = list(csv.reader(io.StringIO(open(d.value.path(), encoding='utf-8-sig').read()), delimiter=';')); assert [tuple(x) for x in garde[1:]] == liste
    suite(f)
    if f.query_selector('[data-rp-c=postes]'):
        remplir(f, '[data-rp-c=postes]', 'Surveillance')
    for c in f.evaluate("[...document.querySelectorAll('.codes .code')].map(x => x.dataset.vise)"):
        s = f'.code[data-vise="{c}"] '; h = {'7': 'M', '7,5': 'S', '8': 'J', 'P': 'W'}.get(c)
        if h:
            remplir(f, s + '[data-rp-c^="heures:"]', HEURES[h].replace('h', ' h '))
        elif c == 'M':
            f.select_option(s + 'select', 'A'); f.page.wait_for_timeout(80)
    suite(f, 'Vérifier')
    return f, dict(liste)


def relire(e, service, liste, verite, debut):
    """La base contre la vérité, sans l'écran. Rend le nombre de journées comparées et la liste des écarts."""
    s = e.un('Services', service); H = {h['id']: h['Heures'] for h in e.lignes('Horaires')}; A = {a['Nom']: a for a in e.lignes('Agents') if a['Service'] == s['id']}; premier = debut - dt.timedelta(debut.weekday()); fin = D(debut.year + 1, debut.month, 1) - dt.timedelta(1); n, faux = 0, []
    for (i, j), c in verite.items():
        if not debut <= j <= fin:
            continue
        a = A[liste[inv.NOMS[i]]]; x = a['Annee'].split()[(j - premier).days]; n += 1
        juste = x[0] == 'T' and H[int(x[1:].rstrip('*'))] == HEURES[c] if c in HEURES else x[0] == 'C' if c == 'CA' else x[0] == 'A' if c == 'AM' else x[0] == 'F' or x[0] == 'R' if c == 'F' else x[0] in 'RF' or (x[0] in 'CA' and x[1:] in ('', '0'))
        if not juste:
            faux.append((inv.NOMS[i], j.isoformat(), c, x))
    return n, faux


@pytest.mark.parametrize('forme', FORMES)
def test_reprise_jour_par_jour(vide, tmp_path, forme):
    e = vide; fabrique, nom, verite, debut = FORMES[forme]; f0 = tmp_path / nom; fabrique(verite, f0)
    if forme == 'hebdo':
        verite = {k: v for k, v in verite.items() if k[1] <= max(D(2026, 12, 28) + dt.timedelta(7 * 20 - 1), debut)}
    if forme == 'durees':
        verite = {k: v for k, v in verite.items() if k[1].month <= 3}
    f, liste = reprendre(e, f0, 'Service ' + forme, debut); f.click('[data-rp=ecrire]')
    f.wait_for_function("document.querySelector('h1').textContent.includes('est dans la base')", timeout=60000); f.wait_for_function("!/calcule/.test(document.querySelector('main h2').textContent)", timeout=60000); dit = net(f.inner_text('main'))
    assert 'Chaque journée a été relue' in dit and 'toutes identiques' in dit, dit[:900]
    n, faux = relire(e, 'Service ' + forme, liste, verite, debut); assert n > 600 and not faux, (n, len(faux), faux[:6])
    tout = ' '.join(str(l) for t in TABLES for l in e.lignes(t)); assert not [m for x in inv.NOMS for m in x.split() if m in tout], 'un nom est entré dans la base'; assert 'aladie' not in tout and 'AM' not in tout
    assert not e.erreurs, e.erreurs
    # Repasser le même fichier n'ajoute rien : chacun est rattaché, chaque semaine a son modèle.
    f.click('[data-rp=vider]'); f.set_input_files('#rp-f', str(f0)); f.wait_for_selector('.etapes', timeout=15000); f.select_option('[data-rp-c=svc]', label='Service ' + forme); f.page.wait_for_timeout(150); suite(f)
    for i, (_, a) in enumerate(liste.items()):
        f.select_option(f'.rep tbody tr:nth-child({i + 1}) [data-rp-c^="vers:"]', label=a); f.page.wait_for_timeout(40)
    suite(f)
    if f.query_selector('[data-rp-c=postes]'):
        remplir(f, '[data-rp-c=postes]', 'surveillance')
    for c in f.evaluate("[...document.querySelectorAll('.codes .code')].map(x => x.dataset.vise)"):
        s = f'.code[data-vise="{c}"] '; h = {'7': 'M', '7,5': 'S', '8': 'J', 'P': 'W'}.get(c)
        if h:
            remplir(f, s + '[data-rp-c^="heures:"]', HEURES[h])
        elif c == 'M':
            f.select_option(s + 'select', 'A'); f.page.wait_for_timeout(80)
    suite(f, 'Vérifier'); assert 'Tout est déjà dans la base' in net(f.inner_text('.fin')), net(f.inner_text('.fin'))



def test_tout_retirer(vide, tmp_path):
    e = vide; f0 = tmp_path / 'planning.xlsx'; inv.mensuel(AN, f0); avant = {t: [x['id'] for x in e.lignes(t)] for t in TABLES}; f, _ = reprendre(e, f0, 'À retirer', D(2027, 1, 1)); f.click('[data-rp=ecrire]'); f.wait_for_function("document.querySelector('h1').textContent.includes('est dans la base')", timeout=60000)
    assert len(e.lignes('Agents')) == len(avant['Agents']) + 8; f.click('[data-rp=retirer]'); f.page.wait_for_timeout(200); assert len(e.lignes('Agents')) == len(avant['Agents']) + 8, 'retiré au premier clic'; f.click('[data-rp=retirer]'); f.wait_for_function("document.querySelector('h1').textContent.includes('Vérifier')", timeout=60000)
    assert {t: [x['id'] for x in e.lignes(t)] for t in TABLES} == avant


def test_semaines_types_sans_date(vide, tmp_path):
    e = vide; f0 = tmp_path / 'roulement.xlsx'; V = inv.roulement(f0); f, liste = reprendre(e, f0, 'Roulement', D(2027, 1, 1)); f.click('[data-rp=ecrire]'); f.wait_for_function("document.querySelector('h1').textContent.includes('est dans la base')", timeout=60000)
    s = e.un('Services', 'Roulement')['id']; T = {t['Nom']: t['id'] for t in e.lignes('Semaines_types') if t['Service'] == s}; A = {a['Nom']: a['id'] for a in e.lignes('Agents') if a['Service'] == s}; H = {h['id']: h['Heures'] for h in e.lignes('Horaires')}; G = {(g['Semaine_type'], g['Agent']): g for g in e.lignes('Grille')}
    assert set(T) == {'Semaine scolaire', 'Petites vacances'}
    for (t, i, j), c in V.items():
        x = G[T[t], A[liste[inv.NOMS[i]]]][inv.JO[j]]; assert H.get(x) == HEURES.get(c), (t, i, j, c, x)
