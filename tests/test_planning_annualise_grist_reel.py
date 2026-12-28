# SPDX-License-Identifier: EUPL-1.2
"""« Planning en temps annualisé » dans un VRAI Grist de test, comme la personne qui tient le planning : trouver un remplaçant, noter une absence, poser une période,
changer un seuil, ouvrir l'année suivante, puis tout effacer et repartir de zéro avec un premier service.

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
PAGES = ['guichet', 'semaine', 'absences', 'heures', 'releve', 'annee', 'types', 'regles', 'entretenir', 'gerer', 'listes']
TABLES = ('Services', 'Postes', 'Horaires', 'Semaines_types', 'Agents', 'Grille', 'Besoins', 'Calendrier', 'Fermetures', 'Absences', 'Changements')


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


def semaine_a_pourvoir(f, dit=dit):
    """La semaine des exemples où quelqu'un peut remplacer : selon le jour de l'essai, c'est celle-ci ou la suivante."""
    for s in f.eval_on_selector_all('.sem-b div [data-sem]', 'L => L.map(x => x.dataset.sem)'):
        f.click(f'.sem-b div [data-sem="{s}"]'); f.wait_for_timeout(250)
        if '2 créneaux à pourvoir' in dit(f, 'h1'):
            return


def test_trouver_qui_remplace(essai):
    f = essai.page('semaine'); semaine_a_pourvoir(f); avant = manques(essai); assert '2 créneaux à pourvoir' in dit(f, 'h1'), dit(f, 'h1'); assert 'agent 5' in dit(f, '.regle .gestes').lower()
    f.click('.regle summary'); assert 'en congé' in dit(f, '.regle details') and 'travaille déjà' in dit(f, '.regle details')                # les autres sont écartés avec leur raison
    f.locator('.regle .gestes .b').first.click(); assert f.input_value('[data-c=Horaire]') and f.input_value('[data-c=Agent]'); envoyer(f)
    attendre(f, lambda: '1 créneau à pourvoir' in dit(f, 'h1'), 'le premier manque disparaît'); assert manques(essai) == avant - 1
    f.click('#mot button'); attendre(f, lambda: '2 créneaux' in dit(f, 'h1'), '« Annuler » le ramène'); assert manques(essai) == avant
    for _ in range(2):
        f.locator('.regle .gestes .b').first.click(); envoyer(f); f.wait_for_timeout(500)
    attendre(f, lambda: 'repos ou durée à revoir' in dit(f, 'h1'), 'il ne reste que le repos trop court'); f.click('.regle .gestes button:has-text("Changer mercredi")'); f.select_option('[data-c=Horaire]', label='Repos')   # la journée déjà changée s'ouvre
    envoyer(f); attendre(f, lambda: not any(a['Nb_alertes'] for a in essai.lignes('Agents')), 'plus aucun repos trop court')


def test_changer_une_journee_deux_fois(essai):
    """La même journée changée deux fois ne garde qu'une ligne ; revenir à la semaine type efface le changement."""
    f = essai.page('semaine'); n = len(essai.lignes('Changements')); f.locator('.cel.c-T:not(.chg)').first.click(); v = f.input_value('[data-c=Horaire]'); refuse(f, 'déjà ce qui est prévu')
    autre = next(o for o in f.eval_on_selector_all('[data-c=Horaire] option', 'L => L.map(o => o.value)') if o and o != v); f.select_option('[data-c=Horaire]', autre); a, j = f.input_value('[data-c=Agent]'), f.input_value('[data-c=Jour]'); envoyer(f); assert len(essai.lignes('Changements')) == n + 1
    ajouter(f, 'Changer une journée'); f.select_option('[data-c=Agent]', a); f.fill('[data-c=Jour]', j); envoyer(f); assert len(essai.lignes('Changements')) == n + 1       # la seconde remplace la première
    x = max(essai.lignes('Changements'), key=lambda r: r['id']); assert not x['Horaire'] and x['Avant'] == int(v) and x['Depuis_la_remise']
    f.locator('.cel.chg.c-R').first.click(); f.click('#corps button:has-text("Revenir à la semaine type")'); attendre(f, lambda: len(essai.lignes('Changements')) == n, 'le changement est effacé')
    ajouter(f, 'Changer une journée'); f.select_option('[data-c=Agent]', a); f.fill('[data-c=Jour]', '2031-05-05'); refuse(f, 'année de décompte'); abandonner(f)


def test_conge_et_absence(essai):
    f = essai.page('absences'); a = essai.un('Agents', 'Agent 1'); auj = dt.date.today(); lun = auj + dt.timedelta(days=28 - auj.weekday()); prevues = a['Prevues']
    ajouter(f, 'Noter un congé ou une absence'); f.select_option('[data-c=Agent]', str(a['id'])); f.select_option('[data-c=Nature]', 'Congé'); f.fill('[data-c=Du]', lun.isoformat()); f.fill('[data-c=Au]', (lun - dt.timedelta(days=3)).isoformat()); refuse(f, 'avant le début')
    f.fill('[data-c=Au]', (lun + dt.timedelta(days=6)).isoformat()); envoyer(f); x = max(essai.lignes('Absences'), key=lambda r: r['id']); assert x['Jours_prevus'] > 0 and essai.un('Agents', 'Agent 1')['Prevues'] < prevues            # un congé ne compte pas
    ajouter(f, 'Noter un congé ou une absence'); f.select_option('[data-c=Agent]', str(a['id'])); f.fill('[data-c=Du]', (lun + dt.timedelta(days=2)).isoformat()); refuse(f, 'déjà notée'); abandonner(f)
    api('PATCH', f'/docs/{essai.doc}/tables/Absences/records', {'records': [{'id': x['id'], 'fields': {'Nature': 'Absence'}}]}); y = essai.un('Agents', 'Agent 1')
    perdu = sum(float(l.split(' | ')[2]) for l in y['Explication'].split('\n') if 'absence' in l); assert perdu == 7 * x['Jours_prevus'] and abs(y['Prevues'] - y['A_faire'] - y['Ecart']) < 0.01           # une absence compte au forfait


def test_agents_sans_nom_de_famille(essai):
    f = essai.page('heures'); ajouter(f, 'Ajouter un agent'); assert f.input_value('[data-c=Nom]') == 'Agent 17'; f.fill('[data-c=Nom]', 'Marie Exemple'); f.select_option('[data-c=Service]', label='Centre aquatique'); f.select_option('[data-c=Statut]', 'Droit privé'); refuse(f, 'Jamais de nom de famille')
    f.fill('[data-c=Nom]', 'agent 4'); refuse(f, 'déjà pris'); f.fill('[data-c=Nom]', 'Marie'); envoyer(f); m = essai.un('Agents', 'Marie'); assert m['A_faire'] == 1607 and m['Situation'] == 'Heures à placer'
    f.fill('#mots', 'marie'); f.wait_for_timeout(300); f.locator('main .fic button[data-o]').first.click(); assert 'Une année à temps complet' in dit(f, '#corps'); f.click('#corps button:has-text("Retirer cet agent")'); assert 'disparaît' in dit(f, '#faux')
    f.click('#corps button:has-text("Retirer cet agent")'); attendre(f, lambda: not [a for a in essai.lignes('Agents') if a['Nom'] == 'Marie'], 'Marie est retirée'); attendre(f, lambda: not f.is_visible('#fiche'), 'la fiche se ferme')
    f.fill('#mots', 'agent 12'); f.wait_for_timeout(300); f.click('.puce:has-text("Tous")'); f.wait_for_timeout(200); f.locator('main .fic button[data-o]').first.click(); n = {t: len(essai.lignes(t)) for t in ('Grille', 'Absences', 'Agents')}
    f.click('#corps button:has-text("Retirer cet agent")'); f.click('#corps button:has-text("Retirer cet agent")'); attendre(f, lambda: len(essai.lignes('Agents')) == n['Agents'] - 1, 'l’agent est retiré avec ses lignes'); assert len(essai.lignes('Grille')) < n['Grille']
    f.click('#mot button'); attendre(f, lambda: {t: len(essai.lignes(t)) for t in n} == n, '« Annuler » ramène l’agent et toutes ses lignes')


def test_releve(essai):
    f = essai.page('releve')
    for a in essai.lignes('Agents')[:9]:
        f.select_option('#agent', str(a['id'])); f.wait_for_timeout(120); t = dit(f, '.releve'); assert a['Nom'] in t and len(f.query_selector_all('.mois-r')) in (12, 13)                    # treize quand l'année commence en cours de mois
        L = [l.split(' | ') for l in a['Explication'].split('\n')]; assert abs(sum(float(l[2]) for l in L if l[0] == 'À faire') - a['A_faire']) < 0.02 and abs(sum(float(l[2]) for l in L if l[0] != 'À faire') - a['Prevues']) < 0.02


def test_poser_une_periode_et_copier_un_modele(essai):
    f = essai.page('annee'); avant = {a['Nom']: a['Prevues'] for a in essai.lignes('Agents')}; f.click('.pal .puce:has-text("Vidange")'); s = f.locator('.sm:has-text("Scolaire A")').last; s.click(); attendre(f, lambda: 'Semaine changée' in dit(f), 'la semaine change d’un clic')
    apres = {a['Nom']: a['Prevues'] for a in essai.lignes('Agents')}; assert apres['Agent 1'] != avant['Agent 1'] and apres['Agent 13'] == avant['Agent 13']; f.click('#mot button'); f.wait_for_timeout(1500); assert {a['Nom']: a['Prevues'] for a in essai.lignes('Agents')} == avant
    f = essai.page('types'); g, b = len(essai.lignes('Grille')), len(essai.lignes('Besoins')); f.locator('main .fic:has-text("Scolaire A") button:has-text("Copier ce modèle")').click(); attendre(f, lambda: 'Modèle copié' in dit(f), 'copie')
    c = essai.un('Semaines_types', 'Scolaire A (copie)'); lies = [x for x in essai.lignes('Grille') if x['Semaine_type'] == c['id']]; assert len(lies) == 9 and len(essai.lignes('Besoins')) == b + 6 and c['Heures_temps_plein'] == essai.un('Semaines_types', 'Scolaire A')['Heures_temps_plein']
    f.click('#mot button'); attendre(f, lambda: len(essai.lignes('Grille')) == g and len(essai.lignes('Besoins')) == b, 'la copie s’annule en entier')
    ajouter(f, 'Ajouter un horaire'); f.fill('[data-c=Nom]', 'Essai'); f.select_option('[data-c=Poste]', label='Surveillance'); f.fill('[data-c=Heures]', 'le matin'); refuse(f, 'ne se lit pas'); f.fill('[data-c=Heures]', '9 h 15 à 12:30 ; 13h30-17h'); assert '6 h 45' in dit(f, '#apercu'); envoyer(f)
    h = essai.un('Horaires', 'Essai'); assert (h['Heures'], h['Duree']) == ('9h15-12h30 / 13h30-17h', 6.75)


def test_changer_une_regle(essai):
    f = essai.page('regles'); r = next(x for x in essai.lignes('Reglages') if x['Cle'] == 'repos'); assert '12 règles' in dit(f, 'h1'); n = sum(a['Nb_alertes'] for a in essai.lignes('Agents')); i = f.locator(f'input[data-r="0:{r["id"]}"]'); i.fill('13'); i.press('Tab')
    attendre(f, lambda: sum(a['Nb_alertes'] for a in essai.lignes('Agents')) > n + 20, 'les alertes suivent'); attendre(f, lambda: '9h' in dit(f, '.j3'), 'l’image aussi'); f.click('#mot button'); attendre(f, lambda: sum(a['Nb_alertes'] for a in essai.lignes('Agents')) == n, 'et reviennent')


def test_ouvrir_l_annee_suivante(essai):
    s = essai.un('Services', 'Office de tourisme'); f = essai.page('annee'); assert not f.locator('.gestes button:has-text("Ouvrir l’année suivante")').count(); vieux = s['Debut'] - 280 * 86400; vieux -= (dt.datetime.fromtimestamp(vieux, dt.timezone.utc).weekday()) * 86400          # neuf mois plus tôt : l'année finit bientôt
    api('PATCH', f'/docs/{essai.doc}/tables/Services/records', {'records': [{'id': s['id'], 'fields': {'Debut': vieux}}]}); f = essai.page('annee'); c = f.locator('main .fic:has-text("Office de tourisme")'); c.locator('text=Préparer les semaines').click(); f.wait_for_timeout(2500)
    fin = essai.un('Services', 'Office de tourisme')['Fin']; c.locator('button:has-text("Ouvrir l’année suivante")').click(); f.wait_for_timeout(300); assert 'copie de la base' in dit(f); c.locator('text=Oui, confirmer').click(); f.wait_for_timeout(2500)
    t = essai.un('Services', 'Office de tourisme'); L = [x for x in essai.lignes('Calendrier') if x['Service'] == s['id']]; assert t['Debut'] == fin + 86400 and len(L) == len({x['Lundi'] for x in L}) and all(x['Lundi'] in {y['Lundi'] for y in L} for x in L)
    api('PATCH', f'/docs/{essai.doc}/tables/Services/records', {'records': [{'id': s['id'], 'fields': {'Debut': s['Debut']}}]})


def test_guichet(essai):
    f = essai.page('guichet')
    for a, titre in (('absence', 'Noter un congé'), ('importer', 'Importer un fichier'), ('dossier-entier', 'Importer un dossier entier')):
        f.click(f'.action[data-action="{a}"]'); f.wait_for_timeout(500); assert titre in f.inner_text('#vue'); f.click('#retour'); f.wait_for_timeout(400)


def test_repartir_de_zero(essai):
    """Tout effacer, puis créer un premier service : chaque page dit quoi faire, et le premier compteur tombe juste."""
    f = essai.page('entretenir'); assert not [r['Controle'] for r in essai.lignes('Controles_base') if r['Etat'] == 'À corriger' and r['Cle'] not in ('semaines',)], [r for r in essai.lignes('Controles_base') if r['Etat'] == 'À corriger']
    for t in TABLES:                                                                                                  # ce que les essais ont ajouté n'est pas un exemple : retiré ici
        ids = [r['id'] for r in essai.lignes(t) if not r['Exemple']]
        if ids:
            api('POST', f'/docs/{essai.doc}/tables/{t}/data/delete', ids)
    f = essai.page('entretenir'); f.click('.gestes button:has-text("Effacer tous")'); f.click('text=Oui, confirmer'); attendre(f, lambda: not any(essai.lignes(t) for t in TABLES), 'tout part'); assert len(essai.lignes('Reglages')) == 12
    for p in ('semaine', 'absences', 'heures', 'releve', 'annee', 'types'):
        f = essai.page(p); t = net(f.inner_text('body')); assert not re.search(r'undefined|NaN|null|Invalid|1970', t), (p, t[:300])
    f = essai.page('annee'); ajouter(f, 'Ajouter un service'); f.fill('[data-c=Nom]', 'Médiathèque'); a = dt.date.today().year; f.fill('[data-c=Debut]', f'{a}-01-01'); envoyer(f); f.click('main .fic button:has-text("Préparer les semaines")'); attendre(f, lambda: len(essai.lignes('Calendrier')) in (53, 54), 'les semaines')
    f = essai.page('types'); ajouter(f, 'Ajouter un poste'); f.fill('[data-c=Nom]', 'Accueil'); f.select_option('[data-c=Service]', label='Médiathèque'); envoyer(f); ajouter(f, 'Ajouter un horaire'); f.fill('[data-c=Nom]', 'Journée'); f.select_option('[data-c=Service]', label='Médiathèque'); f.select_option('[data-c=Poste]', label='Accueil'); f.fill('[data-c=Heures]', '9h-12h30/14h-17h30'); envoyer(f)
    ajouter(f, 'Ajouter un modèle'); f.fill('[data-c=Nom]', 'Ordinaire'); f.select_option('[data-c=Service]', label='Médiathèque'); envoyer(f)
    f = essai.page('heures'); ajouter(f, 'Ajouter un agent'); assert f.input_value('[data-c=Nom]') == 'Agent 1'; f.select_option('[data-c=Statut]', 'Fonctionnaire'); f.click('#corps [data-c=Postes] label'); envoyer(f)
    f = essai.page('types'); f.click('.grille-t tbody .lien')
    for j in ('Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi'):
        f.select_option(f'[data-c={j}]', index=1)
    assert '35 h' in dit(f, '#apercu'); envoyer(f); f = essai.page('annee'); f.click('.pal .puce'); f.locator('.sm').nth(20).click(); f.wait_for_timeout(1500); x = essai.un('Agents', 'Agent 1'); assert (x['Prevues'], x['A_faire']) == (35, 1607)
    f.locator('.sm').nth(21).click(); f.wait_for_timeout(1500); assert essai.un('Agents', 'Agent 1')['Prevues'] == 70; assert not essai.erreurs, essai.erreurs[:3]
