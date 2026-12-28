# SPDX-License-Identifier: EUPL-1.2
"""« Subventions » dans un VRAI Grist de test, comme un agent qui la découvre : un export arrive, un dossier est proposé, inscrit au rapport puis voté,
les refus s'expliquent, « Annuler » ramène en arrière, les exemples s'effacent et reviennent, et les écrans publiés sont reconnus par la mise à jour en un clic.

Sauté sans GRIST_URL, GRIST_CLE, GRIST_ESPACE et GRIST_ETAT (session Playwright ouverte). Le document de test est supprimé à la fin."""
import json
import os
import pathlib
import re
import subprocess
import sys
import urllib.request

import pytest

pw = pytest.importorskip('playwright.sync_api')
URL, CLE, ESPACE, ETAT = os.environ.get('GRIST_URL', '').rstrip('/'), os.environ.get('GRIST_CLE'), os.environ.get('GRIST_ESPACE'), os.environ.get('GRIST_ETAT')
pytestmark = pytest.mark.skipif(not (URL and CLE and ESPACE and ETAT), reason='GRIST_URL, GRIST_CLE, GRIST_ESPACE et GRIST_ETAT absents : test réservé à un Grist de test')
RACINE = pathlib.Path(__file__).resolve().parent.parent
SKILL = RACINE / 'construire-base-grist'
PAGES = ['guichet', 'seance', 'cartes', 'statistiques', 'evaluation', 'structures', 'credits', 'collectivite', 'entretenir', 'gerer', 'listes']


def api(methode, chemin):
    with urllib.request.urlopen(urllib.request.Request(URL + '/api' + chemin, method=methode, headers={'Authorization': 'Bearer ' + CLE}), timeout=60) as r:
        return json.loads(r.read() or b'null')


@pytest.fixture(scope='module')
def essai():
    r = subprocess.run([sys.executable, str(SKILL / 'scripts/fabriquer_base.py'), str(SKILL / 'assets/bases-types/subventions.json'), '--serveur', URL, '--espace', ESPACE, '--nom', 'test subventions'],
                       capture_output=True, text=True, encoding='utf-8', env=dict(os.environ, GRIST_API_KEY=CLE, PYTHONIOENCODING='utf-8'), timeout=300)
    doc = re.search(r'/doc/(\w+)', r.stdout)[1]
    with pw.sync_playwright() as p:
        n = p.chromium.launch(); c = n.new_context(viewport={'width': 1360, 'height': 800}, storage_state=ETAT, locale='fr-FR', timezone_id='Europe/Paris', permissions=['clipboard-read', 'clipboard-write'])
        yield Essai(doc, c.new_page())
        n.close()
    api('DELETE', f'/docs/{doc}')


class Essai:
    def __init__(self, doc, page):
        self.doc, self.p, self.erreurs = doc, page, []
        page.on('pageerror', lambda e: self.erreurs.append(str(e)))
        self.vues = [f['viewRef'] for f in sorted(self.lignes('_grist_Pages'), key=lambda f: f['pagePos'])]
        assert len(self.vues) == len(PAGES)

    def lignes(self, t):
        return [dict(r['fields'], id=r['id']) for r in api('GET', f'/docs/{self.doc}/tables/{t}/records')['records']]

    def ligne(self, t, i):
        return next(x for x in self.lignes(t) if x['id'] == i)

    def page(self, nom):
        self.p.goto('about:blank'); self.p.goto(f'{URL}/doc/{self.doc}/p/{self.vues[PAGES.index(nom)]}', wait_until='domcontentloaded')
        for _ in range(100):
            self.p.wait_for_timeout(250)
            f = next((f for f in self.p.frames[1:] if f.query_selector('main .fic, main .rien, .dossards, #scene h1, #scene h2, #carte path.t, #vue h1')), None)
            if f:
                break
        self.p.wait_for_timeout(700); self.p.evaluate("document.querySelectorAll('.test-onboarding-close').forEach(x => x.click())")
        return f


def dit(f, sel='#mot'):
    return f.inner_text(sel).replace('\u00a0', ' ').replace('\u202f', ' ')


def carte(f, texte):
    return f.locator('main .fic', has_text=texte).first


def envoyer(f):
    f.click('#corps [type=submit]'); f.wait_for_timeout(1200)


def abandonner(f):
    f.click('#corps [data-fermer]')
    if f.is_visible('#fiche'):
        f.click('#corps [data-fermer]')


def test_le_robot_de_nuit_lit_la_base(essai, tmp_path):
    """Par l'interface de Grist, avec une clé : la même page que depuis le fichier .grist livré."""
    A = SKILL / 'assets/automatique'; r = json.loads((A / 'exemple/robot.json').read_text(encoding='utf-8')); r.update(serveur=URL, base=essai.doc, site='site'); (tmp_path / 'robot.json').write_text(json.dumps(r), encoding='utf-8')
    x = subprocess.run([sys.executable, str(A / 'robot.py'), str(tmp_path / 'robot.json')], capture_output=True, text=True, encoding='utf-8', env=dict(os.environ, GRIST_SERVEUR='', GRIST_BASE='', PYTHONIOENCODING='utf-8'), timeout=120); assert x.returncode == 0 and CLE not in x.stdout, x.stdout + x.stderr
    lu = lambda f: json.loads(f.read_text(encoding='utf-8')); assert lu(tmp_path / 'site/index.json') == lu(RACINE / 'docs/robot/index.json')


def test_chaque_page_s_ouvre(essai):
    for p in PAGES:
        f = essai.page(p); assert len(f.inner_text('body')) > 200, p
    assert not essai.erreurs, essai.erreurs[:3]


def test_de_l_export_au_vote(essai):
    n = len(essai.lignes('Dossiers')); f = essai.page('guichet'); f.click('nav [data-v=importer]'); f.click('[data-a=imp-exemple]'); f.click('[data-a=imp-ecrire]'); f.wait_for_selector('[data-a=voir-importes]', timeout=15000)
    neufs = essai.lignes('Dossiers')[n:]; assert len(neufs) == 6 and not any(d['Exemple'] for d in neufs) and '@' not in json.dumps(neufs)                                                      # courriels et téléphones restent dans le fichier
    d = max(neufs, key=lambda x: x['id']); lu = lambda: essai.ligne('Dossiers', d['id']); r = max(essai.lignes('Rapports'), key=lambda x: x['id']); assert r['Etat'] == 'En préparation'
    f.click('[data-a=voir-importes]'); f.click('[data-a=ouvrir]:has-text("Club nautique du Lac")'); assert 'Budget absent' in f.inner_text('#vue'); f.click('[data-a=reprise-calcul]'); f.fill('[data-c=Budget]', '2 400'); f.select_option('[data-c=Rapport]', str(r['id'])); f.click('[data-a=tout-recu]')
    f.click('[data-a=proposer]'); f.wait_for_timeout(1500); assert (lu()['Etape'], lu()['Propose'], lu()['Budget'], lu()['Rapport'], lu()['Modalite']) == ('Proposé', 600, 2400, r['id'], 'En une fois')
    f.click('nav [data-v=rapport]'); f.click('[data-a=ong]:has-text("Documents")'); f.wait_for_timeout(400)
    with essai.p.expect_download() as t:
        f.click('[data-a=doc]:has-text("Projet de délibération")')
    assert t.value.suggested_filename.endswith('.docx')
    f = essai.page('seance'); s = f.inner_text('#scene'); assert '28 structures' in s.replace('\u00a0', ' ')                                                                                      # la séance compte le nouveau dossier
    f = essai.page('guichet'); f.click('nav [data-v=rapport]'); f.click('[data-a=ong]:has-text("Séance et suites")'); f.click('[data-a=unanime]'); f.wait_for_timeout(1200); f.click('[data-a=voter-oui]'); f.wait_for_timeout(600)
    assert lu()['Etape'] == 'Proposé'; f.click('[data-a=voter]')                                                                                                                              # le vote demande un second clic
    f.wait_for_timeout(2500); assert (lu()['Etape'], lu()['Vote']) == ('Voté', 600) and essai.ligne('Rapports', r['id'])['Etat'] == 'Voté' and 'voix pour' in essai.ligne('Rapports', r['id'])['Resultat_vote']


def test_structures_et_credits_disent_non(essai):
    f = essai.page('structures'); x = next(s for s in essai.lignes('Structures') if s['Siret']); f.click('text=Ajouter une structure'); f.fill('[data-c=Nom]', x['Nom'].upper()); f.fill('[data-c=Commune]', x['Commune']); f.click('#corps [type=submit]'); assert 'existe déjà' in dit(f, '#faux')
    f.fill('[data-c=Nom]', 'Club de surf de la Mer Absente'); f.fill('[data-c=Siret]', '123'); f.click('#corps [type=submit]'); assert 'quatorze chiffres' in dit(f, '#faux'); f.fill('[data-c=Siret]', ''); envoyer(f)
    s = max(essai.lignes('Structures'), key=lambda y: y['id']); assert s['Nom'] == 'Club de surf de la Mer Absente' and s['Canton'] == x['Canton']                                                  # le canton vient de la commune
    f.click('#mot button'); f.wait_for_timeout(1200); assert s['id'] not in [y['id'] for y in essai.lignes('Structures')]
    f = essai.page('credits'); f.click('text=Ajouter des crédits ou un virement'); f.select_option('[data-c=Aide]', label='Projets innovants'); f.select_option('[data-c=Nature]', 'Virement'); f.fill('[data-c=Montant]', '-200'); f.click('#corps [type=submit]'); assert 'besoin de sa date' in dit(f, '#faux'); abandonner(f)


def test_entretenir_et_effacer_les_exemples(essai):
    """Les dossiers importés gardent leurs structures d'exemple : elles restent, tout le reste part, et « Annuler » ramène tout."""
    T = ('Dossiers', 'Structures', 'Rapports', 'Bilans', 'Credits', 'Elus', 'Aides', 'Baremes', 'Communes', 'Equipe'); compte = lambda: {t: len(essai.lignes(t)) for t in T}
    f = essai.page('entretenir'); assert not [r['Controle'] for r in essai.lignes('Controles_base') if r['Etat'] == 'À corriger']; avant = compte(); vrais = [d for d in essai.lignes('Dossiers') if not d['Exemple']]; liens = {d['id']: d['Structure'] for d in vrais}; assert len(vrais) == 6
    f.click('.gestes button:has-text("Effacer tous")'); f.wait_for_timeout(600); assert 'confirmer' in dit(f) and compte() == avant                                                               # un seul clic n'efface rien
    f.click('text=Oui, confirmer'); f.wait_for_timeout(5000); c = compte(); assert c['Dossiers'] == 6 and c['Bilans'] == c['Credits'] == c['Elus'] == 0 and all(c[t] == avant[t] for t in ('Aides', 'Baremes', 'Communes', 'Equipe'))
    assert {s['id'] for s in essai.lignes('Structures')} == set(liens.values()) and {d['id']: d['Structure'] for d in essai.lignes('Dossiers')} == liens and c['Rapports'] == 1
    f.click('#mot button'); f.wait_for_timeout(6000); assert compte() == avant and {d['id']: d['Structure'] for d in essai.lignes('Dossiers') if not d['Exemple']} == liens                      # tout revient, liens compris


def test_mise_a_jour_en_un_clic_reconnait_les_ecrans(essai):
    """Les écrans posés sont ceux du dépôt : la page les dit à jour, et sait en remplacer un qui date d'avant."""
    d = RACINE / 'bases/subventions/ecrans'; v = json.loads((d / 'versions.json').read_text(encoding='utf-8')); servir = lambda r: r.fulfill(body=(json.dumps(v) if r.request.url.endswith('versions.json') else (d / r.request.url.split('/')[-1]).read_text(encoding='utf-8')), headers={'Access-Control-Allow-Origin': '*'}, content_type='text/plain; charset=utf-8')
    essai.p.context.route('**/bases/subventions/ecrans/*', servir); f = essai.page('entretenir'); f.click('[data-chercher]'); f.wait_for_timeout(1500); t = f.inner_text('#ecrans'); assert 'À jour' in t and f"{len(v['ecrans'])}\u00a0écrans" in t, t
    s = next(x for x in essai.lignes('_grist_Views_section') if '<title>Séance</title>' in (x['options'] or '')); o = json.loads(s['options']); import hashlib
    vieux = o['html'].replace('Aucun rapport à présenter', 'Rien à présenter'); next(e for e in v['ecrans'] if e['titre'] == 'Séance')['anciens'] = [hashlib.sha256(vieux.encode()).hexdigest()]
    corps = json.dumps([['UpdateRecord', '_grist_Views_section', s['id'], {'options': json.dumps(dict(o, html=vieux))}]]).encode()
    urllib.request.urlopen(urllib.request.Request(f'{URL}/api/docs/{essai.doc}/apply', data=corps, method='POST', headers={'Authorization': 'Bearer ' + CLE, 'Content-Type': 'application/json'}), timeout=60).read()
    f = essai.page('entretenir'); f.click('[data-chercher]'); f.wait_for_timeout(1500); assert 'Nouvelle version' in f.inner_text('#ecrans'); f.click('[data-poser]'); f.wait_for_timeout(2500)
    assert json.loads(essai.ligne('_grist_Views_section', s['id'])['options'])['html'] == o['html'] and 'À jour' in f.inner_text('#ecrans')
    assert not essai.erreurs, essai.erreurs[:3]
