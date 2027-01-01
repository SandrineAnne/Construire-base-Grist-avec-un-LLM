# SPDX-License-Identifier: EUPL-1.2
"""Les écrans des bases prêtes à l'emploi dans un VRAI Grist de test : chaque page s'ouvre sans erreur, et dans chaque base un geste de tous les jours
fait ce que l'écran annonce, jusque dans les formules des autres tables. Subventions a son propre essai (test_subventions_grist_reel.py).

Sauté sans GRIST_URL, GRIST_CLE, GRIST_ESPACE et GRIST_ETAT (session Playwright ouverte). Les documents de test sont supprimés à la fin."""
import datetime as dt
import json
import os
import pathlib
import re
import subprocess
import sys
import time
import urllib.request

import pytest

pw = pytest.importorskip('playwright.sync_api')
URL, CLE, ESPACE, ETAT = os.environ.get('GRIST_URL', '').rstrip('/'), os.environ.get('GRIST_CLE'), os.environ.get('GRIST_ESPACE'), os.environ.get('GRIST_ETAT')
pytestmark = pytest.mark.skipif(not (URL and CLE and ESPACE and ETAT), reason='GRIST_URL, GRIST_CLE, GRIST_ESPACE et GRIST_ETAT absents : test réservé à un Grist de test')
SKILL = pathlib.Path(__file__).resolve().parent.parent / 'construire-base-grist'
BASES = SKILL / 'assets/bases-types'
sys.path.insert(0, str(SKILL / 'scripts'))
import fabriquer_base  # noqa: E402

JOUR = 86400


def api(methode, chemin):
    with urllib.request.urlopen(urllib.request.Request(URL + '/api' + chemin, method=methode, headers={'Authorization': 'Bearer ' + CLE}), timeout=60) as r:
        return json.loads(r.read() or b'null')


@pytest.fixture(scope='module')
def nav():
    with pw.sync_playwright() as p:
        n = p.chromium.launch(); yield n.new_context(viewport={'width': 1360, 'height': 820}, storage_state=ETAT, locale='fr-FR', timezone_id='Europe/Paris', permissions=['clipboard-read', 'clipboard-write']); n.close()


class Essai:
    def __init__(self, nom, contexte):
        r = subprocess.run([sys.executable, str(SKILL / 'scripts/fabriquer_base.py'), str(BASES / f'{nom}.json'), '--serveur', URL, '--espace', ESPACE, '--nom', 'test écrans ' + nom],
                           capture_output=True, text=True, encoding='utf-8', env=dict(os.environ, GRIST_API_KEY=CLE, PYTHONIOENCODING='utf-8'), timeout=300)
        assert r.returncode == 0 and 'aucune formule en erreur' in r.stdout, r.stdout[-900:] + r.stderr[-900:]
        self.doc, self.p, self.erreurs = re.search(r'/doc/(\w+)', r.stdout)[1], contexte.new_page(), []
        self.pages = [fabriquer_base.nom_page(w['page']) for w in json.loads((BASES / f'{nom}.json').read_text(encoding='utf-8'))['widgets']]
        self.p.on('pageerror', lambda e: self.erreurs.append(str(e))); self.vues = [f['viewRef'] for f in sorted(self.lignes('_grist_Pages'), key=lambda f: f['pagePos'])]; assert len(self.vues) == len(self.pages)

    def lignes(self, t):
        return [dict(r['fields'], id=r['id']) for r in api('GET', f'/docs/{self.doc}/tables/{t}/records')['records']]

    def un(self, t, si):
        return next(x for x in self.lignes(t) if si(x))

    def ligne(self, t, i):
        return self.un(t, lambda x: x['id'] == i)

    def attendre(self, quoi, t=6):
        """L'écriture passe par le navigateur puis par les formules : on relit jusqu'à ce que ce soit vrai."""
        fin = time.time() + t
        while time.time() < fin:
            if quoi():
                return True
            self.p.wait_for_timeout(300)
        return False

    def page(self, nom):
        self.p.goto('about:blank'); self.p.goto(f'{URL}/doc/{self.doc}/p/{self.vues[self.pages.index(nom)]}', wait_until='domcontentloaded'); f = None
        for _ in range(120):
            self.p.wait_for_timeout(250)
            f = next((f for f in self.p.frames[1:] if f.evaluate("() => document.body && document.body.innerText.trim().length > 60 && !document.querySelector('main[hidden]')")), None)
            if f:
                break
        assert f, f'{nom} ne s’affiche pas'
        self.p.wait_for_timeout(900); self.p.evaluate("document.querySelectorAll('.test-onboarding-close, .test-welcome-tour-close').forEach(x => x.click())")
        if f.query_selector('#pem-plus-tard'):
            f.click('#pem-plus-tard')
        return f


@pytest.fixture
def ouvrir(nav):
    faits = []

    def f(nom):
        faits.append(Essai(nom, nav)); return faits[-1]
    yield f
    for e in faits:
        api('DELETE', f'/docs/{e.doc}'); e.p.close()


def clair(t):
    return t.replace('\u00a0', ' ').replace('\u202f', ' ')


def carte(f, *textes):
    c = f.locator('main .fic')
    for t in textes:
        c = c.filter(has_text=t)
    return c.first


def geste(f, c, nom, confirmer=False):
    c.locator(f'button:text-is("{nom}")').click(); f.wait_for_timeout(300)
    if confirmer:
        t = clair(f.inner_text('#mot')); assert 'confirmer' in t, t; f.click('text=Oui, confirmer'); f.wait_for_timeout(300); return t


def envoyer(f):
    f.click('#corps [type=submit]'); f.wait_for_timeout(900); assert not f.is_visible('#fiche'), clair(f.inner_text('#faux'))


def refuse(f, mot):
    f.click('#corps [type=submit]'); f.wait_for_timeout(200); assert mot in clair(f.inner_text('#faux')), clair(f.inner_text('#faux'))


def aujourdhui():
    d = dt.date.today(); return int(dt.datetime(d.year, d.month, d.day, tzinfo=dt.timezone.utc).timestamp())


def conventions(e):
    f = e.page('Décider à temps'); x = e.un('Conventions', lambda c: c['Situation'] == 'Préavis à décider'); c = carte(f, x['Objet']); t = geste(f, c, 'Renouveler', True); assert 'même durée' in t
    assert e.attendre(lambda: e.ligne('Conventions', x['id'])['Debut'] == x['Fin'] + JOUR) and e.ligne('Conventions', x['id'])['Situation'] != 'Préavis à décider'
    f = e.page('Rendez-vous de suivi'); r = min((r for r in e.lignes('RendezVous') if r['Statut'] != 'Fait'), key=lambda r: r['Le']); carte(f, 'Oublié').locator('button:text-is("C’est fait")').click(); assert e.attendre(lambda: e.ligne('RendezVous', r['id'])['Statut'] == 'Fait')


def vehicules(e):
    f = e.page('Problèmes signalés'); f.click('text=Signaler un problème'); v = e.lignes('Vehicules')[0]; f.fill('[data-c=Vehicule]', v['Nom']) if f.get_attribute('[data-c=Vehicule]', 'list') else f.select_option('[data-c=Vehicule]', str(v['id']))
    f.fill('[data-c=Description]', 'Essai : un phare ne marche plus'); envoyer(f); s = e.un('Signalements', lambda s: s['Description'].startswith('Essai')); assert s['Vehicule'] == v['id'] and not s['Exemple']
    geste(f, carte(f, 'un phare ne marche plus'), 'Parti au garage'); assert e.attendre(lambda: e.ligne('Signalements', s['id'])['Statut'] == 'Au garage')
    geste(f, carte(f, 'un phare ne marche plus'), 'C’est réglé'); assert e.attendre(lambda: e.ligne('Signalements', s['id'])['Regle_le'] == aujourdhui())


def pret(e):
    f = e.page('Sortir et rendre'); f.click('text=Réserver du matériel'); m = max(e.lignes('Materiels'), key=lambda m: m['Disponibles'] or 0)
    f.fill('[data-c=Emprunteur]', e.lignes('Emprunteurs')[0]['Nom']) if f.get_attribute('[data-c=Emprunteur]', 'list') else f.select_option('[data-c=Emprunteur]', index=1)
    f.fill('[data-c=Materiel]', m['Nom']) if f.get_attribute('[data-c=Materiel]', 'list') else f.select_option('[data-c=Materiel]', str(m['id']))
    f.fill('[data-c=Quantite]', str(int(m['Quantite']) + 1)); refuse(f, 'Ces jours-là')
    f.fill('[data-c=Quantite]', '1'); n = len(e.lignes('Prets')); envoyer(f); assert e.attendre(lambda: len(e.lignes('Prets')) == n + 1)
    d = e.un('Prets', lambda p: p['Statut'] == 'Sorti'); c = f.locator(f'main .fic:has([data-o$=":{d["id"]}"])').first; geste(f, c, 'Rendu, en bon état'); assert e.attendre(lambda: (lambda p: (p['Statut'], p['Rendu_le']))(e.ligne('Prets', d['id'])) == ('Rendu', aujourdhui()))


def batiments(e):
    f = e.page('Ce qui arrive'); retard = sum(x['Statut'] == 'En retard' for x in e.lignes('Suivi')); assert retard; c = carte(f, 'En retard'); c.locator('button:text-is("Noter le contrôle")').click(); f.wait_for_timeout(300); n = len(e.lignes('Controles')); envoyer(f)
    assert e.attendre(lambda: len(e.lignes('Controles')) == n + 1) and e.attendre(lambda: sum(x['Statut'] == 'En retard' for x in e.lignes('Suivi')) == retard - 1)
    f = e.page('Anomalies'); a = e.un('Anomalies', lambda a: a['Statut'] == 'En cours'); geste(f, carte(f, a['Description'][:40]), 'Réparé et vérifié', confirmer=False)
    if 'confirmer' in clair(f.inner_text('#mot')):
        f.click('text=Oui, confirmer')
    assert e.attendre(lambda: e.ligne('Anomalies', a['id'])['Statut'] == 'Levée')


def sante(e):
    f = e.page('Instruire les aides'); x = e.un('Aides', lambda a: a['Statut'] == 'Déposée'); q = e.ligne('Personnes', x['Personne'])['Nom']; t = geste(f, carte(f, q), 'Accorder', True); assert '€' in t and e.attendre(lambda: e.ligne('Aides', x['id'])['Statut'] == 'Accordée')
    f = e.page('Versements'); c = carte(f, q); n = len(e.lignes('Versements')); geste(f, c, 'En une fois', True); assert e.attendre(lambda: len(e.lignes('Versements')) == n + 1) and max(e.lignes('Versements'), key=lambda v: v['id'])['Aide'] == x['id']


def ateliers(e):
    f = e.page('Inscrire'); x = next(i for i in e.lignes('Habitants') if f.locator('main .fic').filter(has_text=i['Nom']).filter(has=f.locator('button:text-is("Inscrire")')).count()); carte(f, x['Nom']).locator('button:text-is("Inscrire")').click(); f.wait_for_timeout(300)
    if f.input_value('[data-c=Seance]') in ('', '0'):
        f.select_option('[data-c=Seance]', index=1) if not f.get_attribute('[data-c=Seance]', 'list') else f.fill('[data-c=Seance]', f.eval_on_selector(f'datalist#{f.get_attribute("[data-c=Seance]", "list")} option', 'o => o.value'))
    n = len(e.lignes('Inscriptions')); envoyer(f); assert e.attendre(lambda: len(e.lignes('Inscriptions')) == n + 1); i = max(e.lignes('Inscriptions'), key=lambda i: i['id']); assert i['Inscrit'] == x['id'] and e.ligne('Seances', i['Seance'])['Nb_inscrits'] >= 1
    f = e.page('Faire l’appel'); c = f.locator('main .fic:has(button:text-is("Tous présents"))').first; restent = sum(i['A_pointer'] == 'Oui' for i in e.lignes('Inscriptions')); geste(f, c, 'Tous présents', True); assert e.attendre(lambda: sum(i['A_pointer'] == 'Oui' for i in e.lignes('Inscriptions')) < restent)


def salles(e):
    f = e.page('Réserver'); n = len(e.lignes('Reservations')); libres = lambda: int(re.search(r': (\d+) salle', clair(f.inner_text('h1')))[1]); avant = libres(); assert avant
    f.locator('main .cases tbody tr:not(:has(td:nth-of-type(1) button[data-o])) td:nth-of-type(1) button').first.click(); f.wait_for_timeout(300); assert f.input_value('[data-c=Moment]') == 'Week-end' and f.input_value('[data-c=Le]')                         # la case remplit la fiche
    q = e.lignes('Occupants')[0]['Nom']; f.fill('[data-c=Occupant]', q); f.fill('[data-c=Occasion]', 'Essai'); f.fill('[data-c=Effectif]', '5000'); refuse(f, 'personnes au plus'); f.fill('[data-c=Effectif]', '20'); jour, salle = f.input_value('[data-c=Le]'), f.input_value('[data-c=Salle]'); envoyer(f)
    assert e.attendre(lambda: len(e.lignes('Reservations')) == n + 1); x = max(e.lignes('Reservations'), key=lambda r: r['id']); assert x['Situation'] == 'Option' and not x['Exemple'] and x['Prix'] and x['Jours'] == 2 and e.attendre(lambda: libres() == avant - 1)
    f.click('text=Réserver une salle'); f.select_option('[data-c=Salle]', salle); f.fill('[data-c=Le]', jour); f.select_option('[data-c=Moment]', 'Soirée'); f.fill('[data-c=Occupant]', q); f.fill('[data-c=Occasion]', 'Doublon'); refuse(f, 'pas libre'); assert 'ibre à ces dates' in clair(f.inner_text('#faux')); f.click('#corps [data-fermer]')   # la même salle deux fois : refusé, avec une autre proposition
    if f.is_visible('#fiche'):
        f.click('#corps [data-fermer]')
    f.fill('#mots', 'essai'); f.wait_for_timeout(300); t = geste(f, carte(f, 'Essai'), 'Confirmer', True); assert '€' in t and e.attendre(lambda: 'convention signée' in e.ligne('Reservations', x['id'])['Manque'])
    f = e.page('Dossiers en cours'); f.fill('#mots', 'essai'); f.wait_for_timeout(300)
    for b, c in (('Convention reçue', 'Convention_le'), ('Assurance reçue', 'Assurance_le'), ('Payé', 'Paiement_le')):
        geste(f, carte(f, 'Essai'), b); assert e.attendre(lambda: e.ligne('Reservations', x['id'])[c] == aujourdhui()), b
    f = e.page('Remettre les clés'); r = e.un('Reservations', lambda y: y['Situation'] == 'Clé à récupérer'); c = f.locator(f'main .fic:has([data-o$=":{r["id"]}"])').first; geste(f, c, 'Rendue, avec un souci'); assert e.attendre(lambda: e.ligne('Reservations', r['id'])['Situation'] == 'Souci à régler')
    f.locator(f'main .fic:has([data-o$=":{r["id"]}"]) button:text-is("C’est réglé")').first.click(); assert e.attendre(lambda: e.ligne('Reservations', r['id'])['Situation'] == 'Garantie à rendre')


def planning(e):
    f = e.page('Valider les absences'); d = lambda: [x for x in e.lignes('Planning') if x['Statut'] == 'Déposé']; avant = d(); assert avant; c = f.locator('main .fic:has(button:text-is("Valider"))').first; qui = c.inner_text(); geste(f, c, 'Valider')
    assert e.attendre(lambda: len(d()) < len(avant)); a = {x['id'] for x in avant} - {x['id'] for x in d()}; L = [e.ligne('Planning', i) for i in a]; assert len({x['Agent'] for x in L}) == 1 and all(x['Statut'] == 'Validé' for x in L) and e.ligne('Agents', L[0]['Agent'])['Nom'] in qui   # d'un bloc, et une seule personne


def budget(e):
    f = e.page('Calendrier des votes'); b = e.un('Budgets', lambda b: b['Nom'] == 'DM n° 2 2027'); arb = [p for p in e.lignes('Propositions') if p['Budget'] == b['id'] and p['Etat'] == 'Arbitrée']; assert arb
    geste(f, carte(f, b['Nom']), 'Fermer les propositions', True); assert e.attendre(lambda: e.ligne('Budgets', b['id'])['Etat'] == 'Arbitrages en cours'); t = geste(f, carte(f, b['Nom']), 'C’est voté', True); assert 'ne compteront pas' in t
    assert e.attendre(lambda: e.ligne('Budgets', b['id'])['Etat'] == 'Voté') and all(e.ligne('Propositions', p['id'])['Etat'] == 'Inscrite' for p in arb); assert 'Pas encore dans les chiffres' in carte(f, b['Nom']).inner_text()
    f = e.page('Préparer la lecture'); assert clair(f.inner_text('h1')).startswith('4 des 10'); f.locator('main .fic button:text-is("Expliquer")').first.click(); f.fill('[data-c=Argumentaire]', 'Essai : ce que finance la ligne.'); envoyer(f); assert e.attendre(lambda: clair(f.inner_text('h1')).startswith('5 des 10'))


def annualise(e):
    f = e.page('Préparer la semaine'); manques = lambda: sum(c['Nb_manques'] for c in e.lignes('Calendrier')); avant, n = manques(), len(e.lignes('Changements')); assert avant and 'à pourvoir' in clair(f.inner_text('h1'))
    for s in f.eval_on_selector_all('.eau-f [data-sem]', 'L => L.map(x => x.dataset.sem)'):                                    # la première semaine où quelqu'un peut remplacer
        f.click(f'.eau-f [data-sem="{s}"]'); f.wait_for_timeout(150)
        if f.locator('.liste small:has-text("dans la semaine")').count():
            break
    f.locator('.liste .b:has(small)').first.click(); f.wait_for_timeout(300); a = int(f.input_value('[data-c=Agent]')); envoyer(f); assert e.attendre(lambda: manques() == avant - 1 and len(e.lignes('Changements')) == n + 1)   # le remplaçant proposé convient
    x = max(e.lignes('Changements'), key=lambda c: c['id']); assert x['Agent'] == a and not x['Exemple']; f = e.page('Suivre les heures'); assert e.ligne('Agents', a)['Nom'] in f.inner_text('main')


PARCOURS = {'conventions-contrats': conventions, 'parc-vehicules': vehicules, 'pret-materiel': pret, 'batiments-maintenance': batiments, 'sante-etudiants-professionnels': sante, 'ateliers-permanences': ateliers, 'pret-salles': salles,
            'planning-equipe': planning, 'planning-annualise': annualise, 'budget-collectivite': budget}


def test_toutes_les_bases_ont_leur_parcours():
    assert set(PARCOURS) | {'subventions'} == {p.stem for p in BASES.glob('*.json')}


@pytest.mark.parametrize('nom', sorted(PARCOURS))
def test_chaque_page_et_un_geste_de_tous_les_jours(ouvrir, nom):
    e = ouvrir(nom)
    for n in e.pages:
        f = e.page(n); assert not (f.query_selector('#manque') and f.is_visible('#manque')), f'{n} : ' + f.inner_text('#manque'); assert not re.search(r'\b(undefined|NaN|\[object)\b', f.inner_text('body')), n
    assert not [c['Controle'] for c in e.lignes('Controles_base') if c['Etat'] == 'À corriger']                                                                    # une base livrée est saine
    PARCOURS[nom](e); assert not e.erreurs, e.erreurs[:3]
    T = [t for t in {t['id'] for t in json.loads((BASES / f'{nom}.json').read_text(encoding='utf-8'))['tables'] if t.get('role') != 'referentiel'}]; f = e.page('Entretenir la base')   # et les exemples s'en vont
    f.locator('.gestes button:has-text("Effacer tous")').first.click(); f.wait_for_timeout(500); f.click('text=Oui, confirmer'); assert e.attendre(lambda: 'annul' in clair(f.inner_text('#mot')).lower(), 25), clair(f.inner_text('#mot'))
    L = {t: e.lignes(t) for t in T}; assert sum(len(l) for l in L.values()) < 40, {t: len(l) for t, l in L.items()}
    for n in e.pages:                                                                                                                                               # la base vide s'ouvre aussi, et dit quoi faire
        f = e.page(n); assert not re.search(r'\b(undefined|NaN|\[object)\b', f.inner_text('body')), n
    assert not e.erreurs, e.erreurs[:3]
