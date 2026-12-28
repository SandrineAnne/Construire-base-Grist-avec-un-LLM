# SPDX-License-Identifier: EUPL-1.2
"""« Subventions » dans un VRAI Grist de test, comme un agent qui la découvre : une demande va de l'arrivée au premier versement, les refus s'expliquent,
« Annuler » ramène en arrière, les exemples s'effacent et reviennent, et les écrans publiés sont reconnus par la mise à jour en un clic.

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
PAGES = ['guichet', 'dossiers', 'commission', 'versements', 'organismes', 'compte', 'entretenir', 'gerer', 'listes']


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
            f = next((f for f in self.p.frames[1:] if f.query_selector('main .fic, main .rien, .action')), None)
            if f:
                break
        self.p.wait_for_timeout(700); self.p.evaluate("document.querySelectorAll('.test-onboarding-close').forEach(x => x.click())")
        if f.query_selector('#pem-plus-tard'):
            f.click('#pem-plus-tard')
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
    sans_date = lambda f: [{k: v for k, v in l.items() if k != 'Décidé le'} for l in json.loads(f.read_text(encoding='utf-8'))]
    assert sans_date(tmp_path / 'site/index.json') == sans_date(A / 'exemple/sortie/index.json')


def test_une_demande_de_l_arrivee_au_versement(essai):
    f = essai.page('dossiers'); f.click('text=Nouvelle demande'); f.fill('[data-c=Organisme]', 'judo-club du bocage (démo)'); f.fill('[data-c=Objet]', 'Achat de kimonos'); f.select_option('[data-c=Dispositif]', label='Sport')
    f.fill('[data-c=Montant_demande]', '900'); f.fill('[data-c=Cout_projet]', '600'); f.click('#corps [type=submit]'); assert 'dépasse le coût' in dit(f, '#faux')
    f.fill('[data-c=Cout_projet]', '2000'); envoyer(f); d = max(essai.lignes('Dossiers'), key=lambda r: r['id']); lu = lambda: essai.ligne('Dossiers', d['id'])
    assert d['Situation'] == 'À instruire' and not d['Exemple'] and d['Numero'].endswith(f'-{d["id"]:03}')
    f.click('text=Nouvelle demande'); f.fill('[data-c=Organisme]', 'Judo-club du Bocage (démo)'); f.fill('[data-c=Objet]', 'achat de KIMONOS'); f.select_option('[data-c=Dispositif]', label='Sport'); f.fill('[data-c=Montant_demande]', '900')
    f.click('#corps [type=submit]'); assert 'existe déjà' in dit(f, '#faux'); abandonner(f)
    complet = lambda: (carte(f, 'achat de kimonos').locator('text=Dossier complet').click(), f.wait_for_timeout(1200))
    complet(); assert lu()['Situation'] == 'À présenter en commission'; f.click('#mot button'); f.wait_for_timeout(1200); assert lu()['Situation'] == 'À instruire'; complet()
    f = essai.page('commission'); f.click('text=Copier l’ordre du jour'); f.wait_for_timeout(400); t = essai.p.evaluate('navigator.clipboard.readText()'); assert 'achat de kimonos' in t and 'Total demandé' in t
    carte(f, 'achat de kimonos').locator('text=Noter la décision').click(); assert f.input_value('[data-c=Montant]') == '900' and 'kimonos' in f.input_value('[data-c=Dossier]')
    f.select_option('[data-c=Decision]', 'Accordé'); f.fill('[data-c=Montant]', '1200'); f.click('#corps [type=submit]'); assert 'plus que la demande' in dit(f, '#faux')
    f.fill('[data-c=Montant]', '800'); envoyer(f); assert (lu()['Situation'], lu()['Montant_accorde']) == ('En cours', 800)
    f = essai.page('versements'); carte(f, 'achat de kimonos').locator('text=Noter le versement').click(); assert (f.input_value('[data-c=Montant]'), f.input_value('[data-c=Nature]')) == ('400', 'Acompte')
    f.fill('[data-c=Montant]', '900'); f.click('#corps [type=submit]'); assert 'Il ne reste que 800' in dit(f, '#faux'); f.fill('[data-c=Montant]', '400'); envoyer(f); assert lu()['Reste_a_verser'] == 400


def test_bilan_relance_et_organismes(essai):
    f = essai.page('dossiers'); x = next(d for d in essai.lignes('Dossiers') if d['Situation'] == 'Bilan à réclamer'); c = carte(f, 'rénovation de la salle'); c.locator('text=Copier la relance').click(); f.wait_for_timeout(400)
    assert 'bilan' in essai.p.evaluate('navigator.clipboard.readText()'); c.locator('text=Bilan reçu').click(); f.wait_for_timeout(1200); assert essai.ligne('Dossiers', x['id'])['Situation'] == 'Solde à verser'
    f = essai.page('organismes'); f.fill('#mots', 'chavent'); f.wait_for_timeout(300); f.locator('main .fic button[data-o]').first.click(); assert 'Toiture' in f.inner_text('#corps') and not f.locator('[data-supprimer]').count(); abandonner(f)
    f.fill('#mots', ''); f.click('text=Ajouter un organisme'); f.fill('[data-c=Nom]', 'COMMUNE DE CHAVENT (DÉMO)'); f.select_option('[data-c=Type]', 'Commune'); f.fill('[data-c=Commune]', 'Chavent'); f.click('#corps [type=submit]'); assert 'existe déjà' in dit(f, '#faux')


def test_guichet_chaque_action_est_la_sienne(essai):
    f = essai.page('guichet')
    for a, titre in (('dossier', 'Nouvelle demande'), ('dossier-entier', 'Importer un dossier entier')):
        f.click(f'.action[data-action="{a}"]'); f.wait_for_timeout(500); assert titre in f.inner_text('#vue'); f.click('#retour'); f.wait_for_timeout(400)


def test_entretenir_et_effacer_les_exemples(essai):
    """Une vraie demande rattachée à un organisme d'exemple garde son organisme : l'exemple reste, tout le reste part, et « Annuler » ramène tout."""
    T = ('Dossiers', 'Organismes', 'Decisions', 'Versements', 'Dispositifs', 'Equipe', 'Entretien'); compte = lambda: {t: len(essai.lignes(t)) for t in T}
    f = essai.page('entretenir'); assert not [r['Controle'] for r in essai.lignes('Controles_base') if r['Etat'] == 'À corriger']; avant = compte(); liens = {d['id']: d['Organisme'] for d in essai.lignes('Dossiers')}
    vrais = [d for d in essai.lignes('Dossiers') if not d['Exemple']]; assert vrais and all(d['Organisme'] for d in vrais)
    f.click('.gestes button:has-text("Effacer tous")'); f.wait_for_timeout(400); assert 'confirmer' in dit(f) and 'Un exemple reste aussi' in dit(f) and compte() == avant                         # un seul clic n'efface rien
    f.click('text=Oui, confirmer'); f.wait_for_timeout(2500); c = compte(); assert c['Dossiers'] == len(vrais) and c['Dispositifs'] == avant['Dispositifs'] and c['Equipe'] == avant['Equipe']   # les listes et les vraies lignes restent
    assert {o['id'] for o in essai.lignes('Organismes')} == {d['Organisme'] for d in vrais} and {d['id']: d['Organisme'] for d in essai.lignes('Dossiers')} == {d['id']: d['Organisme'] for d in vrais}
    assert not f.locator('.gestes button:has-text("Effacer tous")').count()                                                                                                                       # plus rien à effacer : plus de bouton
    f.click('#mot button'); f.wait_for_timeout(2500); assert compte() == avant and {d['id']: d['Organisme'] for d in essai.lignes('Dossiers')} == liens                                           # tout revient, liens compris


def test_mise_a_jour_en_un_clic_reconnait_les_ecrans(essai):
    """Les écrans posés sont ceux du dépôt : la page les dit à jour, et sait en remplacer un qui date d'avant."""
    d = RACINE / 'bases/subventions/ecrans'; v = json.loads((d / 'versions.json').read_text(encoding='utf-8')); servir = lambda r: r.fulfill(body=(json.dumps(v) if r.request.url.endswith('versions.json') else (d / r.request.url.split('/')[-1]).read_text(encoding='utf-8')), headers={'Access-Control-Allow-Origin': '*'}, content_type='text/plain; charset=utf-8')
    essai.p.context.route('**/bases/subventions/ecrans/*', servir); f = essai.page('entretenir'); f.click('[data-chercher]'); f.wait_for_timeout(1500); t = f.inner_text('#ecrans'); assert 'À jour' in t and f"{len(v['ecrans'])}\u00a0écrans" in t, t
    s = next(x for x in essai.lignes('_grist_Views_section') if '<title>Commission</title>' in (x['options'] or '')); o = json.loads(s['options']); import hashlib
    vieux = o['html'].replace('Aucun dossier à présenter', 'Rien à présenter'); next(e for e in v['ecrans'] if e['titre'] == 'Commission')['anciens'] = [hashlib.sha256(vieux.encode()).hexdigest()]
    corps = json.dumps([['UpdateRecord', '_grist_Views_section', s['id'], {'options': json.dumps(dict(o, html=vieux))}]]).encode()
    urllib.request.urlopen(urllib.request.Request(f'{URL}/api/docs/{essai.doc}/apply', data=corps, method='POST', headers={'Authorization': 'Bearer ' + CLE, 'Content-Type': 'application/json'}), timeout=60).read()
    f = essai.page('entretenir'); f.click('[data-chercher]'); f.wait_for_timeout(1500); assert 'Nouvelle version' in f.inner_text('#ecrans'); f.click('[data-poser]'); f.wait_for_timeout(2500)
    assert json.loads(essai.ligne('_grist_Views_section', s['id'])['options'])['html'] == o['html'] and 'À jour' in f.inner_text('#ecrans')
    assert not essai.erreurs, essai.erreurs[:3]
