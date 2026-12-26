# SPDX-License-Identifier: EUPL-1.2
"""Modèle « suivi des demandes » (suivi.html) : il s'affiche, n'exécute rien de ce qui vient des données, enregistre, s'annule, et retrouve une fonction dans une longue liste."""
import json
import pathlib

import pytest

pw = pytest.importorskip('playwright.sync_api')
W = pathlib.Path(__file__).resolve().parent.parent / 'construire-base-grist' / 'assets' / 'widgets-modeles' / 'suivi.html'
PIEGE = '<img src=x onerror="window.PIRATE=1">'
J = 86400
SIMU = """<script>
const T = %s, NUL = ['Relancer_le', 'Note']; window.ECRIT = [];
window.grist = { ready() {}, onOptions() {}, setOption() {}, onRecords(f) { setTimeout(() => f([]), 20); },
  docApi: { fetchTable: async t => { if (!T[t]) throw new Error('table absente : ' + t); return JSON.parse(JSON.stringify(T[t])); },
    applyUserActions: async L => { for (const [a, t, id, v] of L) { ECRIT.push([a, t, id, v]); const i = T[t].id.indexOf(id); for (const k in v) { T[t][k] = T[t][k] || T[t].id.map(() => null); T[t][k][i] = v[k]; } } return {}; } } };
</script>"""


def donnees(auj):
    n = 4
    return {
        'Demandes': {'id': [1, 2, 3, 4], 'Recue_le': [auj - 9 * J, auj - 2 * J, auj - 20 * J, auj - J], 'Commune': [1, 2, 1, 2], 'Question': ['Congés ? ' + PIEGE, 'Un arrêt', 'Une paie', PIEGE],
                     'Situation': [1, 2, 1, 1], 'Par': ['Téléphone'] * n, 'Confiee_a': [1, 0, 1, 0], 'Repondre_avant': [auj - 3 * J, auj + J, auj - 15 * J, auj + 2 * J],
                     'Etat': ['À répondre', 'À répondre', 'Répondue', 'À répondre'], 'Reponse': ['', '', 'Réponse ' + PIEGE, ''], 'Repondue_le': [None, None, auj - 16 * J, None], 'Exemple': [True] * n},
        'Communes': {'id': [1, 2], 'Commune': ['Ville inventée', PIEGE], 'Telephone': ['', '']},
        'Situations': {'id': [1, 2], 'Situation': ['Absence', PIEGE]},
        'Equipe': {'id': list(range(1, 10)), 'Fonction': [f'Fonction {i}' for i in range(1, 9)] + ['Gestionnaire des carrières']},
    }


@pytest.fixture(scope='module', params=['chromium', 'firefox'])
def page(request, tmp_path_factory):
    import calendar
    import datetime
    auj = calendar.timegm(datetime.date.today().timetuple())
    f = tmp_path_factory.mktemp('suivi') / 'suivi.html'
    t = W.read_text(encoding='utf-8')
    assert '<script src="grist-plugin-api.js"></script>' in t
    f.write_text(t.replace('<script src="grist-plugin-api.js"></script>', SIMU % json.dumps(donnees(auj)).replace('</', '<\\/')), encoding='utf-8')
    with pw.sync_playwright() as x:
        try:
            n = getattr(x, request.param).launch()
        except pw.Error:
            pytest.skip('navigateur absent')
        p = n.new_page(viewport={'width': 1280, 'height': 800}, locale='fr-FR')
        p.erreurs = []
        p.on('pageerror', lambda e: p.erreurs.append(str(e)))
        p.goto(f.as_uri())
        p.wait_for_timeout(900)
        yield p
        n.close()


def test_affiche_sans_rien_executer(page):
    t = page.inner_text('body')
    assert not page.erreurs, page.erreurs
    assert 'Ville inventée' in t and 'en retard' in t
    assert page.evaluate('window.PIRATE') is None and page.locator('img[src=x]').count() == 0


def test_longue_liste_se_cherche(page):
    champ = page.locator('input[placeholder^="Rechercher parmi les"]').first
    assert champ.count() == 1, 'la liste des fonctions (9 choix) doit avoir sa recherche'


def test_repondre_puis_annuler(page):
    page.locator('#tableau [data-id="1"], #tableau [role=button], #tableau button').first.click()
    page.wait_for_timeout(300)
    page.fill('#rep', 'Voici la réponse donnée, en deux phrases.')
    page.click('#clore')
    page.wait_for_timeout(600)
    ecrit = page.evaluate('ECRIT')
    assert ecrit and ecrit[0][:2] == ['UpdateRecord', 'Demandes'] and ecrit[0][3]['Etat'] == 'Répondue' and 'Voici' in ecrit[0][3]['Reponse'], ecrit
    page.get_by_text('Annuler', exact=True).last.click()
    page.wait_for_timeout(600)
    ecrit = page.evaluate('ECRIT')
    assert ecrit[-1][2] == ecrit[0][2] and ecrit[-1][3]['Etat'] == 'À répondre', ecrit
    assert page.evaluate('window.PIRATE') is None and not page.erreurs, page.erreurs
