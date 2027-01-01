# SPDX-License-Identifier: EUPL-1.2
"""« Planning en temps annualisé » dans un VRAI Grist de test, comme les deux personnes qui s'en servent. L'agent : lire ses jours, demander un congé, signaler ses heures.
Le service : répondre, confirmer une semaine, trouver un remplaçant, noter une absence, poser une période, changer un seuil, ouvrir l'année suivante ; puis tout effacer et repartir de zéro.

Sauté sans GRIST_URL, GRIST_CLE, GRIST_ESPACE et GRIST_ETAT (session Playwright ouverte). Le document de test est supprimé à la fin."""
import datetime as dt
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
SKILL = pathlib.Path(__file__).resolve().parent.parent / 'construire-base-grist'
PAGES = ['releve', 'regles', 'semaine', 'absences', 'heures', 'annee', 'types', 'reprise', 'guichet', 'entretenir', 'gerer', 'listes']
TABLES = ('Services', 'Postes', 'Horaires', 'Semaines_types', 'Agents', 'Grille', 'Besoins', 'Calendrier', 'Fermetures', 'Absences', 'Changements', 'Demandes', 'Deliberations')


def api(methode, chemin, corps=None):
    r = urllib.request.Request(URL + '/api' + chemin, method=methode, data=json.dumps(corps).encode() if corps is not None else None, headers={'Authorization': 'Bearer ' + CLE, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(r, timeout=60) as x:
        return json.loads(x.read() or b'null')


@pytest.fixture(scope='module')
def essai():
    r = subprocess.run([sys.executable, str(SKILL / 'scripts/fabriquer_base.py'), str(SKILL / 'assets/bases-types/planning-annualise.json'), '--serveur', URL, '--espace', ESPACE, '--nom', 'test planning annualisé'],
                       capture_output=True, text=True, encoding='utf-8', env=dict(os.environ, GRIST_API_KEY=CLE, PYTHONIOENCODING='utf-8'), timeout=300)
    doc = re.search(r'/doc/(\w+)', r.stdout)[1]
    with pw.sync_playwright() as p:
        n = p.chromium.launch(); c = n.new_context(viewport={'width': 1440, 'height': 900}, storage_state=ETAT, locale='fr-FR', timezone_id='Europe/Paris', permissions=['clipboard-read', 'clipboard-write'])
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

    def un(self, t, nom):
        return next(x for x in self.lignes(t) if x['Nom'] == nom)

    def page(self, nom):
        self.p.goto('about:blank'); self.p.goto(f'{URL}/doc/{self.doc}/p/{self.vues[PAGES.index(nom)]}', wait_until='domcontentloaded'); f = None
        for _ in range(100):
            self.p.wait_for_timeout(250)
            f = next((f for f in self.p.frames[1:] if f.query_selector('main .fic, main .rien, #haut > *, .action')), None)
            if f:
                break
        self.p.wait_for_timeout(700); self.p.evaluate("document.querySelectorAll('.test-onboarding-close').forEach(x => x.click())")
        if f.query_selector('#pem-plus-tard'):
            f.click('#pem-plus-tard')
        return f


net = lambda t: t.replace('\u00a0', ' ').replace('\u202f', ' ')


def dit(f, sel='#mot'):
    return net(f.inner_text(sel))


def attendre(f, cond, quoi):
    for _ in range(50):
        if cond():
            return
        f.wait_for_timeout(200)
    raise AssertionError(quoi)


def envoyer(f):
    f.click('#corps [type=submit]'); attendre(f, lambda: not f.is_visible('#fiche') or dit(f, '#faux'), 'la fiche reste ouverte'); assert not f.is_visible('#fiche'), dit(f, '#faux')


def ajouter(f, bouton):
    f.click(f'main .rang .b:has-text("{bouton}")')


def refuse(f, mot):
    f.click('#corps [type=submit]'); f.wait_for_timeout(150); assert mot in dit(f, '#faux'), dit(f, '#faux')


def abandonner(f):
    f.click('#corps [data-fermer]')
    if f.is_visible('#fiche'):
        f.click('#corps [data-fermer]')


def manques(essai):
    return sum(c['Nb_manques'] for c in essai.lignes('Calendrier'))


def semaine_a_pourvoir(f):
    """La semaine des exemples où quelqu'un peut remplacer : selon le jour de l'essai, c'est celle-ci ou la suivante."""
    for s in f.eval_on_selector_all('.eau-f [data-sem]', 'L => L.map(x => x.dataset.sem)'):
        f.click(f'.eau-f [data-sem="{s}"]'); f.wait_for_timeout(120)
        if '2 créneaux à pourvoir' in dit(f, 'h1'):
            return


def test_l_agent_demande_le_service_repond(essai):
    """Un agent demande un congé et signale ses heures depuis sa page ; le service accepte en un clic ; le congé est posé, les heures sont comptées, et l'agent lit la réponse."""
    f = essai.page('releve'); a = essai.un('Agents', 'Agent 2'); f.select_option('#agent', str(a['id'])); auj = dt.date.today(); lun = auj + dt.timedelta(days=35 - auj.weekday()); n = len(essai.lignes('Demandes'))
    f.click('.trio [data-n="0"]'); f.wait_for_timeout(300); assert dit(f, '#corps [type=submit]') == 'Envoyer au service'; f.fill('[data-c=Du]', (auj - dt.timedelta(days=3)).isoformat()); refuse(f, 'sont passées'); f.fill('[data-c=Du]', lun.isoformat()); f.fill('[data-c=Au]', (lun + dt.timedelta(days=1)).isoformat()); assert 'de travail à ces dates' in dit(f, '#apercu'); envoyer(f)
    attendre(f, lambda: len(essai.lignes('Demandes')) == n + 1, 'la demande part'); d = max(essai.lignes('Demandes'), key=lambda x: x['id']); assert (d['Agent'], d['Nature'], d['Reponse'], d['Repondu_le']) == (a['id'], 'Congé', 'À voir', None) and 'En attente' in dit(f, '.dem')
    f.click('.trio [data-n="1"]'); f.wait_for_timeout(300); f.fill('[data-c=Heures]', 'tôt'); refuse(f, 'ne se lisent pas'); f.fill('[data-c=Heures]', '8h-16h'); envoyer(f); h = max(essai.lignes('Demandes'), key=lambda x: x['id']); assert h['Heures'] == '8h-16h' and h['Du'] <= dt.datetime.now().timestamp()
    f = essai.page('semaine'); k = len(essai.lignes('Absences')); f.click(f'[data-g="3:{d["id"]}:0"]'); attendre(f, lambda: len(essai.lignes('Absences')) == k + 1, 'le congé est posé'); c = max(essai.lignes('Absences'), key=lambda x: x['id']); assert (c['Agent'], c['Nature'], c['Du'], c['Au']) == (a['id'], 'Congé', d['Du'], d['Au'])
    f.wait_for_timeout(900); f.click(f'[data-g="3:{h["id"]}:0"]'); attendre(f, lambda: [x for x in essai.lignes('Changements') if x['Agent'] == a['id'] and x['Jour'] == h['Du'] and x['Heures_faites'] == '8h-16h'], 'les heures sont comptées'); b = essai.un('Agents', 'Agent 2'); assert abs(b['Ecart'] - (b['Prevues'] - b['A_faire'])) < 0.01
    f = essai.page('releve'); f.select_option('#agent', str(a['id'])); f.wait_for_timeout(300); assert dit(f, '.dem').count('Accepté') >= 2


def test_confirmer_une_semaine_passee(essai):
    f = essai.page('semaine'); passees = [c for c in essai.lignes('Calendrier') if not c['Verifie_le'] and c['Lundi'] + 7 * 86400 <= dt.datetime.now().timestamp() and c['Service'] == essai.un('Services', 'Centre aquatique')['id']]; assert passees; c = max(passees, key=lambda x: x['Lundi'])
    avant = essai.un('Agents', 'Agent 1'); f.click(f'.eau-f [data-sem="{c["Lundi"]}"]'); f.wait_for_timeout(300); f.click('button:has-text("Confirmer les heures")'); attendre(f, lambda: 'Heures vérifiées' in dit(f, '.bande'), 'la semaine est confirmée')
    attendre(f, lambda: essai.un('Agents', 'Agent 1')['Verifiees'] >= avant['Verifiees'], 'les heures vérifiées suivent'); assert essai.un('Agents', 'Agent 1')['Prevues'] == avant['Prevues']; f.click('#mot button'); f.wait_for_timeout(900); assert not essai.ligne('Calendrier', c['id'])['Verifie_le']


def test_trouver_qui_remplace(essai):
    f = essai.page('semaine'); semaine_a_pourvoir(f); avant = manques(essai); assert '2 créneaux à pourvoir' in dit(f, 'h1'), dit(f, 'h1'); assert 'agent 5' in dit(f, '#m0 .faire, .liste .faire').lower()
    f.locator('.liste details summary').first.click(); assert 'en congé' in dit(f, '.liste details') and 'travaille déjà' in dit(f, '.liste details')                # les autres sont écartés avec leur raison
    f.locator('.liste .faire .b').first.click(); assert f.input_value('[data-c=Horaire]') and f.input_value('[data-c=Agent]'); envoyer(f)
    attendre(f, lambda: '1 créneau à pourvoir' in dit(f, 'h1'), 'le premier manque disparaît'); assert manques(essai) == avant - 1
    f.click('#mot button'); attendre(f, lambda: '2 créneaux' in dit(f, 'h1'), '« Annuler » le ramène'); assert manques(essai) == avant
    for _ in range(2):
        f.locator('.liste .faire .b').first.click(); envoyer(f); f.wait_for_timeout(500)
    attendre(f, lambda: 'repos à revoir' in dit(f, 'h1'), 'il ne reste que le repos trop court'); f.click('.liste .faire button:has-text("Changer mercredi")'); f.select_option('[data-c=Horaire]', label='Repos')   # la journée déjà changée s'ouvre
    envoyer(f); attendre(f, lambda: not any(a['Nb_alertes'] for a in essai.lignes('Agents')), 'plus aucun repos trop court')


def test_changer_une_journee_deux_fois(essai):
    """La même journée changée deux fois ne garde qu'une ligne ; revenir à la semaine type efface le changement."""
    f = essai.page('semaine'); n = len(essai.lignes('Changements')); f.locator('.cel.cT:not(:has(i))').first.click(); v = f.input_value('[data-c=Horaire]'); refuse(f, 'déjà ce qui est prévu')
    autre = next(o for o in f.eval_on_selector_all('[data-c=Horaire] option', 'L => L.map(o => o.value)') if o and o != v); f.select_option('[data-c=Horaire]', autre); a, j = f.input_value('[data-c=Agent]'), f.input_value('[data-c=Jour]'); envoyer(f); assert len(essai.lignes('Changements')) == n + 1
    ajouter(f, 'Changer une journée'); f.select_option('[data-c=Agent]', a); f.fill('[data-c=Jour]', j); envoyer(f); assert len(essai.lignes('Changements')) == n + 1       # la seconde remplace la première
    x = max(essai.lignes('Changements'), key=lambda r: r['id']); assert not x['Horaire'] and x['Avant'] == int(v) and x['Depuis_la_remise']
    f.locator(f'[data-o="0:{x["id"]}"]').first.click(); f.click('#corps button:has-text("Revenir à la semaine type")'); attendre(f, lambda: len(essai.lignes('Changements')) == n, 'le changement est effacé')
    ajouter(f, 'Changer une journée'); f.select_option('[data-c=Agent]', a); f.fill('[data-c=Jour]', '2031-05-05'); refuse(f, 'année de décompte'); abandonner(f)


def test_conge_et_absence(essai):
    f = essai.page('absences'); a = essai.un('Agents', 'Agent 1'); auj = dt.date.today(); lun = auj + dt.timedelta(days=28 - auj.weekday()); prevues = a['Prevues']
    ajouter(f, 'Noter un congé ou une absence'); f.select_option('[data-c=Agent]', str(a['id'])); f.select_option('[data-c=Nature]', 'Congé'); f.fill('[data-c=Du]', lun.isoformat()); f.fill('[data-c=Au]', (lun - dt.timedelta(days=3)).isoformat()); refuse(f, 'avant le début')
    f.fill('[data-c=Au]', (lun + dt.timedelta(days=6)).isoformat()); envoyer(f); x = max(essai.lignes('Absences'), key=lambda r: r['id']); poses = essai.un('Agents', 'Agent 1')['Conges_poses']; assert x['Jours_prevus'] > 0 and essai.un('Agents', 'Agent 1')['Prevues'] < prevues            # un congé ne compte pas
    ajouter(f, 'Noter un congé ou une absence'); f.select_option('[data-c=Agent]', str(a['id'])); f.select_option('[data-c=Nature]', 'Congé'); f.fill('[data-c=Du]', (lun + dt.timedelta(days=2)).isoformat()); refuse(f, 'déjà noté'); f.select_option('[data-c=Nature]', 'Absence'); envoyer(f)
    y = essai.un('Agents', 'Agent 1'); assert y['Conges_a_reporter'] == 1 and y['Conges_poses'] == poses - 1                                                                             # un arrêt pendant un congé : le jour reste à prendre
    api('POST', f'/docs/{essai.doc}/tables/Absences/data/delete', [max(r['id'] for r in essai.lignes('Absences'))]); api('PATCH', f'/docs/{essai.doc}/tables/Absences/records', {'records': [{'id': x['id'], 'fields': {'Nature': 'Absence'}}]}); y = essai.un('Agents', 'Agent 1'); assert abs(y['Prevues'] - prevues) < 0.01 and abs(y['Prevues'] - y['A_faire'] - y['Ecart']) < 0.01           # une absence compte les heures prévues


def test_agents_sans_nom_de_famille(essai):
    f = essai.page('heures'); f.click('.aller [data-n="0"]'); assert f.input_value('[data-c=Nom]') == 'Agent 17'; f.fill('[data-c=Nom]', 'Marie Exemple'); f.select_option('[data-c=Service]', label='Centre aquatique'); f.select_option('[data-c=Statut]', 'Droit privé'); refuse(f, 'Jamais de nom de famille')
    f.fill('[data-c=Nom]', 'agent 4'); refuse(f, 'déjà pris'); f.fill('[data-c=Nom]', 'Marie'); envoyer(f); m = essai.un('Agents', 'Marie'); assert m['A_faire'] == 1607 and m['Situation'] == 'Heures à placer'
    f.locator('.reg tbody .lien:has-text("Marie")').click(); assert 'Une année à temps complet' in dit(f, '#corps'); f.click('#corps button:has-text("Retirer cet agent")'); assert 'disparaît' in dit(f, '#faux')
    f.click('#corps button:has-text("Retirer cet agent")'); attendre(f, lambda: not [a for a in essai.lignes('Agents') if a['Nom'] == 'Marie'], 'Marie est retirée'); attendre(f, lambda: not f.is_visible('#fiche'), 'la fiche se ferme')
    f.locator('.reg tbody .lien:has-text("Agent 12")').click(); n = {t: len(essai.lignes(t)) for t in ('Grille', 'Absences', 'Agents')}
    f.click('#corps button:has-text("Retirer cet agent")'); f.click('#corps button:has-text("Retirer cet agent")'); attendre(f, lambda: len(essai.lignes('Agents')) == n['Agents'] - 1, 'l’agent est retiré avec ses lignes'); assert len(essai.lignes('Grille')) < n['Grille']
    f.wait_for_timeout(1500); f.click('#mot button'); attendre(f, lambda: {t: len(essai.lignes(t)) for t in n} == n, '« Annuler » ramène l’agent et toutes ses lignes')


def test_releve(essai):
    f = essai.page('releve')
    for a in essai.lignes('Agents')[:9]:
        f.select_option('#agent', str(a['id'])); f.wait_for_timeout(120); t = dit(f, '#haut'); assert a['Nom'] in dit(f, 'h1') and 'À faire dans l’année' in t and len(f.query_selector_all('.mois-r')) in (12, 13)                    # treize quand l'année commence en cours de mois
        L = [l.split(' | ') for l in a['Explication'].split('\n')]; assert abs(sum(float(l[2]) for l in L if l[0] == 'À faire') - a['A_faire']) < 0.02 and abs(sum(float(l[2]) for l in L if l[0] != 'À faire') - a['Prevues']) < 0.02


def test_poser_une_periode_et_copier_un_modele(essai):
    f = essai.page('annee'); avant = {a['Nom']: a['Prevues'] for a in essai.lignes('Agents')}; f.click('.pal button:has-text("Vidange")'); f.locator('.eau-f button[title*="Scolaire A"]').last.click(); attendre(f, lambda: 'Semaine changée' in dit(f), 'la semaine change d’un clic')
    apres = {a['Nom']: a['Prevues'] for a in essai.lignes('Agents')}; assert apres['Agent 1'] != avant['Agent 1'] and apres['Agent 13'] == avant['Agent 13']; f.click('#mot button'); f.wait_for_timeout(1500); assert {a['Nom']: a['Prevues'] for a in essai.lignes('Agents')} == avant
    f = essai.page('types'); g, b = len(essai.lignes('Grille')), len(essai.lignes('Besoins')); f.locator('main .fic:has-text("Scolaire A") button:has-text("Copier ce modèle")').click(); attendre(f, lambda: 'Modèle copié' in dit(f), 'copie')
    c = essai.un('Semaines_types', 'Scolaire A (copie)'); lies = [x for x in essai.lignes('Grille') if x['Semaine_type'] == c['id']]; assert len(lies) == 9 and len(essai.lignes('Besoins')) == b + 6 and c['Heures_temps_plein'] == essai.un('Semaines_types', 'Scolaire A')['Heures_temps_plein']
    f.click('#mot button'); attendre(f, lambda: len(essai.lignes('Grille')) == g and len(essai.lignes('Besoins')) == b, 'la copie s’annule en entier')
    ajouter(f, 'Ajouter un horaire'); f.fill('[data-c=Nom]', 'Essai'); f.select_option('[data-c=Poste]', label='Surveillance'); f.fill('[data-c=Heures]', 'le matin'); refuse(f, 'ne se lit pas'); f.fill('[data-c=Heures]', '9 h 15 à 12:30 ; 13h30-17h'); assert '6 h 45' in dit(f, '#apercu'); envoyer(f)
    h = essai.un('Horaires', 'Essai'); assert (h['Heures'], h['Duree']) == ('9h15-12h30 / 13h30-17h', 6.75)


def test_changer_une_regle(essai):
    f = essai.page('regles'); r = next(x for x in essai.lignes('Reglages') if x['Cle'] == 'repos'); assert '15 règles' in dit(f, 'h1'); n = sum(a['Nb_alertes'] for a in essai.lignes('Agents')); i = f.locator(f'input[data-r="0:{r["id"]}"]'); i.fill('13'); i.press('Tab')
    attendre(f, lambda: sum(a['Nb_alertes'] for a in essai.lignes('Agents')) > n + 20, 'les alertes suivent'); attendre(f, lambda: '13 h de repos' in dit(f, '.jl'), 'l’image aussi'); f.click('#mot button'); attendre(f, lambda: sum(a['Nb_alertes'] for a in essai.lignes('Agents')) == n, 'et reviennent')


def test_la_deliberation(essai, tmp_path):
    """Noter le texte, joindre le PDF, dire ce qu'il fixe ; l'agent le retrouve et le télécharge ; un forfait que le texte ne prévoit pas se voit."""
    controle = lambda cle: next(x for x in essai.lignes('Controles_base') if x['Cle'] == cle); net2 = lambda x: net(str(x['Detail'])); assert 'Office de tourisme' in net2(controle('deliberation')) and controle('ecarts_regle')['Etat'] == 'Tout va bien'
    f = essai.page('regles'); assert 'Pas encore notée pour : Office de tourisme' in dit(f, '.dl-m'); f.click('.dl-m [data-n]'); f.wait_for_timeout(300); f.fill('[data-c=Vote_le]', '2026-03-12'); f.fill('[data-c=Avis_le]', '2026-04-12'); refuse(f, 'avant le vote'); f.fill('[data-c=Avis_le]', '2026-02-12'); f.fill('[data-c=Adresse]', 'exemple.fr'); refuse(f, 'https://'); f.fill('[data-c=Adresse]', 'https://exemple.fr/accueil'); envoyer(f)
    d = max(essai.lignes('Deliberations'), key=lambda x: x['id']); assert (d['Nature'], d['Services']) == ('Délibération', ['L', essai.un('Services', 'Office de tourisme')['id']]); attendre(f, lambda: controle('deliberation')['Etat'] == 'Tout va bien', 'plus aucun service sans texte')
    f.click(f'[data-etat="{d["id"]}:5:Fixé"]'); attendre(f, lambda: essai.ligne('Deliberations', d['id'])['Fixes'] == ['L', 'Préavis d’un changement'], 'fixé'); f.click(f'[data-etat="{d["id"]}:5:Sans objet"]'); attendre(f, lambda: (essai.ligne('Deliberations', d['id'])['Fixes'], essai.ligne('Deliberations', d['id'])['Sans_objet']) == (None, ['L', 'Préavis d’un changement']), 'un seul état à la fois')
    faux, vrai = tmp_path / 'note.pdf', tmp_path / 'deliberation.pdf'; faux.write_bytes(b'bonjour'); vrai.write_bytes(b'%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF\n')
    for p in (faux, vrai):
        with essai.p.expect_file_chooser() as c:
            f.click(f'[data-g="1:{d["id"]}:0"]')
        c.value.set_files(str(p)); f.wait_for_timeout(1200)
        if p == faux:
            assert 'pas un PDF' in dit(f) and not essai.ligne('Deliberations', d['id'])['Fichier']
    attendre(f, lambda: essai.ligne('Deliberations', d['id'])['Fichier'], 'le PDF est joint'); attendre(f, lambda: f.locator(f'[data-pdf="{d["id"]}"]').count(), 'le bouton arrive')
    f = essai.page('releve'); f.select_option('#agent', label='Agent 12'); f.wait_for_timeout(300); assert '12 mars 2026' in dit(f, '#s-texte')
    with essai.p.expect_download() as t:
        f.click('#s-texte [data-pdf]')
    assert pathlib.Path(t.value.path()).read_bytes() == vrai.read_bytes() and t.value.suggested_filename == 'deliberation-du-12-mars-2026.pdf'
    r = next(x for x in essai.lignes('Reglages') if x['Cle'] == 'absence_jour'); api('PATCH', f'/docs/{essai.doc}/tables/Reglages/records', {'records': [{'id': r['id'], 'fields': {'Valeur': 7}}]}); f = essai.page('regles'); assert 'un forfait de 7 h' in dit(f, '.delib') and 'la délibération doit le prévoir' in dit(f, '.delib'); assert 'Office de tourisme' in net2(controle('ecarts_regle')) and 'Centre aquatique' not in net2(controle('ecarts_regle'))
    api('PATCH', f'/docs/{essai.doc}/tables/Reglages/records', {'records': [{'id': r['id'], 'fields': {'Valeur': 0}}]}); assert not essai.erreurs, essai.erreurs[:3]


def test_ouvrir_l_annee_suivante(essai):
    s = essai.un('Services', 'Office de tourisme'); f = essai.page('annee'); assert not f.locator('.gestes button:has-text("Ouvrir l’année suivante")').count(); vieux = s['Debut'] - 280 * 86400; vieux -= (dt.datetime.fromtimestamp(vieux, dt.timezone.utc).weekday()) * 86400          # neuf mois plus tôt : l'année finit bientôt
    api('PATCH', f'/docs/{essai.doc}/tables/Services/records', {'records': [{'id': s['id'], 'fields': {'Debut': vieux}}]}); f = essai.page('annee'); c = f.locator('main .fic:has-text("Office de tourisme")'); c.locator('text=Préparer les semaines').click(); f.wait_for_timeout(2500)
    fin = essai.un('Services', 'Office de tourisme')['Fin']; c.locator('button:has-text("Ouvrir l’année suivante")').click(); f.wait_for_timeout(300); assert 'copie de la base' in dit(f); c.locator('text=Oui, confirmer').click(); f.wait_for_timeout(2500)
    t = essai.un('Services', 'Office de tourisme'); L = [x for x in essai.lignes('Calendrier') if x['Service'] == s['id']]; assert t['Debut'] == fin + 86400 and len(L) == len({x['Lundi'] for x in L}) and all(x['Lundi'] in {y['Lundi'] for y in L} for x in L)
    api('PATCH', f'/docs/{essai.doc}/tables/Services/records', {'records': [{'id': s['id'], 'fields': {'Debut': s['Debut']}}]})


def test_guichet(essai):
    f = essai.page('guichet')
    for a, titre in (('demande', 'Demander un congé'), ('absence', 'Noter un congé'), ('importer', 'Importer un fichier'), ('dossier-entier', 'Importer un dossier entier')):
        f.click(f'.action[data-action="{a}"]'); f.wait_for_timeout(500); assert titre in f.inner_text('#vue'); f.click('#retour'); f.wait_for_timeout(400)


def test_repartir_de_zero(essai):
    """Tout effacer, puis créer un premier service : chaque page dit quoi faire, et le premier compteur tombe juste."""
    f = essai.page('entretenir'); assert not [r['Controle'] for r in essai.lignes('Controles_base') if r['Etat'] == 'À corriger' and r['Cle'] not in ('semaines',)], [r for r in essai.lignes('Controles_base') if r['Etat'] == 'À corriger']
    for t in TABLES:                                                                                                  # ce que les essais ont ajouté n'est pas un exemple : retiré ici
        ids = [r['id'] for r in essai.lignes(t) if not r['Exemple']]
        if ids:
            api('POST', f'/docs/{essai.doc}/tables/{t}/data/delete', ids)
    f = essai.page('entretenir'); f.click('.gestes button:has-text("Effacer tous")'); f.click('text=Oui, confirmer'); attendre(f, lambda: not any(essai.lignes(t) for t in TABLES), 'tout part'); assert len(essai.lignes('Reglages')) == 16
    for p in ('semaine', 'absences', 'heures', 'releve', 'annee', 'types'):
        f = essai.page(p); t = net(f.inner_text('body')); assert not re.search(r'undefined|NaN|null|Invalid|1970', t), (p, t[:300])
    f = essai.page('annee'); ajouter(f, 'Ajouter un service'); f.fill('[data-c=Nom]', 'Médiathèque'); a = dt.date.today().year; f.fill('[data-c=Debut]', f'{a}-01-01'); envoyer(f); f.click('main .fic button:has-text("Préparer les semaines")'); attendre(f, lambda: len(essai.lignes('Calendrier')) in (53, 54), 'les semaines')
    f = essai.page('types'); ajouter(f, 'Ajouter un poste'); f.fill('[data-c=Nom]', 'Accueil'); f.select_option('[data-c=Service]', label='Médiathèque'); envoyer(f); ajouter(f, 'Ajouter un horaire'); f.fill('[data-c=Nom]', 'Journée'); f.select_option('[data-c=Service]', label='Médiathèque'); f.select_option('[data-c=Poste]', label='Accueil'); f.fill('[data-c=Heures]', '9h-12h30/14h-17h30'); envoyer(f)
    ajouter(f, 'Ajouter un modèle'); f.fill('[data-c=Nom]', 'Ordinaire'); f.select_option('[data-c=Service]', label='Médiathèque'); envoyer(f)
    f = essai.page('heures'); f.locator('[data-n="0"]').first.click(); assert f.input_value('[data-c=Nom]') == 'Agent 1'; f.select_option('[data-c=Statut]', 'Fonctionnaire'); f.click('#corps [data-c=Postes] label'); envoyer(f)
    f = essai.page('types'); f.click('.sem tbody .lien')
    for j in ('Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi'):
        f.select_option(f'[data-c={j}]', index=1)
    assert '35 h' in dit(f, '#apercu'); envoyer(f); f = essai.page('annee'); f.click('.pal button'); f.locator('.eau-f button').nth(20).click(); f.wait_for_timeout(1500); x = essai.un('Agents', 'Agent 1'); assert (x['Prevues'], x['A_faire']) == (35, 1607)
    f.locator('.eau-f button').nth(21).click(); f.wait_for_timeout(1500); assert essai.un('Agents', 'Agent 1')['Prevues'] == 70; assert not essai.erreurs, essai.erreurs[:3]
