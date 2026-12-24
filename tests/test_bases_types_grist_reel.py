# SPDX-License-Identifier: EUPL-1.2
"""Les bases prêtes à l'emploi dans un VRAI Grist de test (jamais la production) : chacune est fabriquée, ouverte et essayée comme
par un visiteur. Les gestes annoncés dans « À essayer » doivent faire ce qui est dit : budget engagé, doublon refusé, versement daté…

Sauté sans GRIST_URL, GRIST_CLE et GRIST_ESPACE (numéro de l'espace de travail). Pour les gestes à l'écran, il faut aussi GRIST_ETAT :
le fichier d'état Playwright d'une session ouverte (storage_state). Les documents de test sont supprimés à la fin.
"""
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
BASE, CLE, ESPACE, ETAT = os.environ.get('GRIST_URL', '').rstrip('/'), os.environ.get('GRIST_CLE'), os.environ.get('GRIST_ESPACE'), os.environ.get('GRIST_ETAT')
pytestmark = pytest.mark.skipif(not (BASE and CLE and ESPACE), reason='GRIST_URL, GRIST_CLE et GRIST_ESPACE absents : test réservé à un Grist de test')
SKILL = pathlib.Path(__file__).resolve().parent.parent / 'construire-base-grist'
NOMS = sorted(p.stem for p in (SKILL / 'assets' / 'bases-types').glob('*.json'))


def api(methode, chemin):
    with urllib.request.urlopen(urllib.request.Request(BASE + '/api' + chemin, method=methode, headers={'Authorization': 'Bearer ' + CLE}), timeout=60) as r:
        return json.loads(r.read() or b'null')


def lignes(doc, table):
    time.sleep(1.2)                                                             # l'écriture du guichet passe par le navigateur
    return sorted((dict(r['fields'], id=r['id']) for r in api('GET', f'/docs/{doc}/tables/{table}/records')['records']), key=lambda r: r['id'])


@pytest.fixture(scope='module')
def docs(tmp_path_factory):
    d, tmp = {}, tmp_path_factory.mktemp('grist')
    for n in NOMS:
        r = subprocess.run([sys.executable, str(SKILL / 'scripts' / 'fabriquer_base.py'), str(SKILL / 'assets' / 'bases-types' / f'{n}.json'), '--serveur', BASE, '--espace', ESPACE,
                            '--nom', 'test ' + n, '--sortie', str(tmp / f'{n}.grist')], capture_output=True, text=True, encoding='utf-8', env=dict(os.environ, GRIST_API_KEY=CLE, PYTHONIOENCODING='utf-8'), timeout=300)
        m = re.search(r'/doc/(\w+)', r.stdout); d[n] = (m and m.group(1), r, tmp / f'{n}.grist')
    yield d
    for doc, _, _ in d.values():
        if doc:
            api('DELETE', f'/docs/{doc}')


@pytest.mark.parametrize('nom', NOMS)
def test_base_fabriquee(docs, nom):
    doc, r, fichier = docs[nom]
    assert r.returncode == 0 and 'aucune formule en erreur' in r.stdout, r.stdout + r.stderr
    assert fichier.read_bytes()[:15] == b'SQLite format 3' and fichier.stat().st_size < 1_500_000


@pytest.mark.skipif(not ETAT, reason='GRIST_ETAT absent')
def test_gestes_annonces(docs):
    with pw.sync_playwright() as p:
        nav = p.chromium.launch(); ctx = nav.new_context(viewport={'width': 1440, 'height': 1000}, storage_state=ETAT, locale='fr-FR'); pg = ctx.new_page(); er = []
        pg.on('pageerror', lambda e: er.append(str(e)))

        def ouvrir(n, page=0):
            d = docs[n][0]; vue = sorted(api('GET', f'/docs/{d}/tables/_grist_Pages/records')['records'], key=lambda r: r['fields']['pagePos'])[page]['fields']['viewRef']
            pg.goto(f'{BASE}/doc/{d}/p/{vue}'); pg.wait_for_timeout(2500)
            if pg.locator('.test-onboarding-close').count():
                pg.locator('.test-onboarding-close').first.click()
            for _ in range(60):
                for f in pg.frames[1:]:
                    try:
                        if f.query_selector('.action[data-action]'):
                            pg.wait_for_timeout(500)
                            if f.query_selector('#pem-plus-tard'):
                                f.click('#pem-plus-tard')
                            return d, f
                    except pw.Error:
                        pass
                pg.wait_for_timeout(300)
            raise AssertionError('guichet absent : ' + n)

        def champ(f, lab):
            return '#' + f.evaluate("l => [...document.querySelectorAll('#corps label')].find((x) => x.textContent.trim().replace(/ \\*$/, '') === l).htmlFor", lab)

        def remplir(f, action, choix, textes):
            f.click(f'.action[data-action={action}]')
            for k, v in choix.items():
                f.select_option(champ(f, k), label=v)
            for k, v in textes.items():
                f.fill(champ(f, k), v)

        def enregistrer(f, sel='#enregistrer'):
            f.click(sel); f.wait_for_selector('#statut .msg.ok')

        # achats : une demande n'engage rien ; reçue, elle engage le budget et remplit le stock
        d, f = ouvrir('achats-stock-budget'); b0, s0 = lignes(d, 'Budget')[4], lignes(d, 'Articles')[0]
        remplir(f, 'commande', {'Service': 'Moyens généraux', 'Article': 'Ramette de papier A4', 'Fournisseur': 'Papeterie du Centre (démo)', 'Ligne de budget': 'Fournitures'}, {'Quantité': '2,5', 'Prix unitaire': '1 000,50 €'})
        enregistrer(f); n = lignes(d, 'Commandes')[-1]
        assert (n['Quantite'], n['Prix_unitaire'], n['Montant']) == (2.5, 1000.5, 2501.25) and lignes(d, 'Budget')[4]['Engage'] == b0['Engage']
        f.click('#retour'); f.click('.action[data-action=valider]'); f.wait_for_selector(f'#st-{n["id"]}'); f.select_option(f'#st-{n["id"]}', 'Reçue'); enregistrer(f, f'#en-{n["id"]}')
        b1, s1 = lignes(d, 'Budget')[4], lignes(d, 'Articles')[0]
        assert b1['Engage'] == b0['Engage'] + 2501.25 and b1['Situation'] == 'Dépassé' and s1['Stock'] == s0['Stock'] + 2.5
        # santé : la même bourse deux fois est refusée ; un versement fait est daté
        d, f = ouvrir('sante-etudiants-professionnels'); bourse = ({'Personne': 'Louis L. (démo)'}, {'Objet': 'Essai', 'Montant': '5000'})
        remplir(f, 'bourse', *bourse); enregistrer(f); n = len(lignes(d, 'Aides')); f.click('#retour')
        remplir(f, 'bourse', *bourse); f.wait_for_timeout(500)
        if f.is_enabled('#enregistrer'):
            f.click('#enregistrer')
        assert len(lignes(d, 'Aides')) == n and 'Déjà enregistré' in f.inner_text('body')
        f.click('#retour')
        if f.locator('[data-quitter=oui]').count():
            f.click('[data-quitter=oui]')
        i = next(v['id'] for v in lignes(d, 'Versements') if v['Situation'] == 'En retard')
        f.click('.action[data-action=verser]'); f.wait_for_selector(f'#st-{i}'); f.select_option(f'#st-{i}', 'Versé'); enregistrer(f, f'#en-{i}')
        v = next(x for x in lignes(d, 'Versements') if x['id'] == i); assert v['Situation'] == 'Versé' and v['Verse_le']
        # subventions : la décision change la situation du dossier
        d, f = ouvrir('subventions'); x = next(z for z in lignes(d, 'Dossiers') if z['Situation'] == 'À présenter en commission')
        f.click('.action[data-action=decision]'); f.select_option(champ(f, 'Dossier'), str(x['id'])); f.select_option(champ(f, 'Décision'), label='Accordé'); f.fill(champ(f, 'Montant accordé'), '1000'); enregistrer(f)
        assert next(z for z in lignes(d, 'Dossiers') if z['id'] == x['id'])['Situation'] == 'En cours'
        # budget : une proposition ne demande que la ligne ; direction, action et section viennent d'elle, le budget avant se calcule
        d, f = ouvrir('budget-collectivite', 3); k = next(x for x in lignes(d, 'Cles') if x['Descriptif'] == 'Fauchage et élagage')
        remplir(f, 'proposer', {'Pour quel budget': 'DM n° 2 2027', 'Ligne de crédits': k['Libelle_ligne'], 'Motif': 'Économie'}, {'Objet': 'Essai', 'Ajustement (+ ou −)': '-20 000'}); enregistrer(f); x = lignes(d, 'Propositions')[-1]
        assert (x['Direction'], x['Action'], x['Section'], x['Etat'], x['Montant_actuel'], x['Montant_demande']) == (k['Direction'], k['Action'], 'F', 'Proposée', k['Vote_2027'], k['Vote_2027'] - 20000) and x['Mis_a_jour']
        # prêt : plus que le stock, l'alerte s'affiche ; relation : d'une commune à son contact
        d, f = ouvrir('pret-materiel'); remplir(f, 'preter', {'Emprunteur': 'École des Prés (démo)', 'Matériel': 'Table pliante', 'Statut': 'Sorti'}, {'Quantité': '50', 'Retour prévu le': '2099-01-30'}); enregistrer(f)
        assert lignes(d, 'Materiels')[1]['Alerte'] == 'Trop prêté'
        d, f = ouvrir('relation-communes'); f.click('.action[data-action=voir]'); f.locator('[data-objet]').first.click(); f.wait_for_selector('dl.fiche')
        f.locator('button[data-voir="voir-contact"]').first.click(); f.wait_for_timeout(300); assert 'Téléphone' in f.inner_text('#corps')
        # tableaux de bord : les colonnes prises dans une table liée (commune, thème) sont bien suivies
        for n, page in (('relation-communes', 1), ('subventions', 1), ('batiments-maintenance', 2), ('pret-materiel', 1)):
            d = docs[n][0]; vue = sorted(api('GET', f'/docs/{d}/tables/_grist_Pages/records')['records'], key=lambda r: r['fields']['pagePos'])[page]['fields']['viewRef']
            pg.goto(f'{BASE}/doc/{d}/p/{vue}'); texte = ''
            for _ in range(40):
                pg.wait_for_timeout(300)
                textes = [t for t in (f.evaluate("() => typeof App === 'undefined' ? '' : [...document.querySelectorAll('.kpi, .card')].map((x) => x.innerText).join(' ')") for f in pg.frames[1:]) if t]
                if textes:
                    texte = ' '.join(textes[0].split())
                    if re.search(r'[1-9]\d* communes? concern', texte):
                        break
            assert re.search(r'[1-9]\d* communes? concern', texte), (n, texte[:300])
            assert '(non renseigné)' not in texte, (n, texte[:600])
        assert not er, er[:3]
        nav.close()
