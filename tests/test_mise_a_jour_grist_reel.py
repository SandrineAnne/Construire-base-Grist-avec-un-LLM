# SPDX-License-Identifier: EUPL-1.2
"""Mettre à jour une base DÉJÀ REMPLIE, dans un VRAI Grist : une version publiée autrefois, des lignes saisies, un réglage changé, une formule changée, un contrôle retiré.
Après la mise à jour : tout ce qui a été saisi est là, rien de ce que le service a changé n'est écrasé, et la base calcule comme une base neuve.

Sauté sans GRIST_URL, GRIST_CLE, GRIST_ESPACE et GRIST_ETAT, ou sans l'historique du dépôt. Les documents de test sont supprimés à la fin."""
import hashlib
import json
import os
import pathlib
import subprocess
import urllib.request
import uuid

import pytest

pw = pytest.importorskip('playwright.sync_api')
URL, CLE, ESPACE, ETAT = os.environ.get('GRIST_URL', '').rstrip('/'), os.environ.get('GRIST_CLE'), os.environ.get('GRIST_ESPACE'), os.environ.get('GRIST_ETAT')
pytestmark = pytest.mark.skipif(not (URL and CLE and ESPACE and ETAT), reason='GRIST_URL, GRIST_CLE, GRIST_ESPACE et GRIST_ETAT absents : test réservé à un Grist de test')
RACINE = pathlib.Path(__file__).resolve().parent.parent
AVANT = [('planning-annualise', '3f86eda', '1.0.0'), ('planning-annualise', 'ee81e69', '1.1.0')]                                    # (base, commit qui l'a publiée, sa version)


def api(methode, chemin, corps=None, brut=None):
    h = {'Authorization': 'Bearer ' + CLE, 'Content-Type': brut[1] if brut else 'application/json'}
    with urllib.request.urlopen(urllib.request.Request(URL + '/api' + chemin, data=brut[0] if brut else json.dumps(corps).encode() if corps is not None else None, method=methode, headers=h), timeout=120) as r:
        return json.loads(r.read() or b'null')


def importer(octets, nom):
    b = uuid.uuid4().hex; c = (f'--{b}\r\nContent-Disposition: form-data; name="upload"; filename="{nom}.grist"\r\nContent-Type: application/octet-stream\r\n\r\n').encode() + octets + f'\r\n--{b}--\r\n'.encode()
    return api('POST', f'/workspaces/{ESPACE}/import', brut=(c, 'multipart/form-data; boundary=' + b))['id']


class Base:
    def __init__(self, octets, nom):
        self.doc = importer(octets, nom)

    def lignes(self, t):
        return [dict(r['fields'], id=r['id']) for r in api('GET', f'/docs/{self.doc}/tables/{t}/records')['records']]

    def faire(self, *A):
        return api('POST', f'/docs/{self.doc}/apply', list(A))['retValues']

    def colonnes(self):
        T = {t['id']: t['tableId'] for t in self.lignes('_grist_Tables')}
        return {(T[c['parentId']], c['colId']): c for c in self.lignes('_grist_Tables_column') if T.get(c['parentId']) and c['colId'] != 'manualSort' and not c['colId'].startswith('gristHelper')}

    def saisi(self):
        """Ce qui a été écrit à la main, cellule par cellule : ni formules, ni textes livrés avec la base."""
        C = self.colonnes(); I = {}
        for t in {t for t, _ in C}:
            for x in self.lignes(t):
                I.update({(t, x['id'], c): x.get(c) for (tt, c), k in C.items() if tt == t and not k['isFormula']})
        return I

    def du_service(self):
        """Le même, sans ce qu'une version livre : ses contrôles, et le mode d'emploi des gestes d'entretien."""
        return {k: v for k, v in self.saisi().items() if k[0] != 'Controles_base' and not (k[0] == 'Entretien' and k[2] in ('Comment', 'Pourquoi'))}


@pytest.fixture(scope='module')
def nav():
    with pw.sync_playwright() as p:
        n = p.chromium.launch(); yield n.new_context(viewport={'width': 1360, 'height': 900}, storage_state=ETAT, locale='fr-FR', timezone_id='Europe/Paris'); n.close()


@pytest.mark.parametrize('nom,commit,version', AVANT, ids=[f'{n}-{v}' for n, _, v in AVANT])
def test_base_remplie(nav, nom, commit, version):
    r = subprocess.run(['git', 'show', f'{commit}:construire-base-grist/assets/bases-types/{nom}.grist'], cwd=RACINE, capture_output=True)
    if r.returncode:
        pytest.skip('historique du dépôt absent')
    b = Base(r.stdout, nom + ' ancienne'); p = nav.new_page(); erreurs = []; p.on('pageerror', lambda e: erreurs.append(str(e)))
    d = RACINE / 'bases' / nom / 'ecrans'; servir = lambda q: q.fulfill(body=(d / q.request.url.split('/')[-1]).read_text(encoding='utf-8'), headers={'Access-Control-Allow-Origin': '*'}, content_type='text/plain; charset=utf-8'); nav.route(f'**/bases/{nom}/ecrans/*', servir)
    try:
        # ------ ce que le service a fait de sa base
        R = {x['Cle']: x['id'] for x in b.lignes('Reglages')}; C = {x['Cle']: x['id'] for x in b.lignes('Controles_base')}; situation = b.colonnes()['Agents', 'Situation']['formula'] + '\n# changé ici'
        b.faire(['UpdateRecord', 'Reglages', R['moyenne'], {'Valeur': 42}], ['UpdateRecord', 'Reglages', R['amplitude'], {'Sens': 'Notre délibération du 3 mars.'}], ['RemoveRecord', 'Controles_base', C['annee']],
                ['AddRecord', 'Agents', None, {'Nom': 'Marie', 'Service': 1, 'Statut': 'Fonctionnaire', 'Temps': 90}], ['AddColumn', 'Agents', 'Casier', {'type': 'Text', 'label': 'Casier', 'isFormula': False}])
        marie = next(x['id'] for x in b.lignes('Agents') if x['Nom'] == 'Marie'); lundi = b.lignes('Calendrier')[20]['Lundi']
        b.faire(['UpdateRecord', 'Agents', marie, {'Casier': '12'}], ['BulkAddRecord', 'Grille', [None] * 6, {'Agent': [marie] * 6, 'Semaine_type': [1, 2, 3, 4, 5, 6], **{j: [1] * 6 for j in ('Lundi', 'Mardi', 'Jeudi', 'Vendredi')}}], ['AddRecord', 'Absences', None, {'Agent': marie, 'Nature': 'Congé', 'Du': lundi, 'Au': lundi + 4 * 86400}], ['AddRecord', 'Changements', None, {'Agent': marie, 'Jour': lundi + 7 * 86400, 'Horaire': 1, 'Note_le': lundi}],
                ['ModifyColumn', 'Agents', 'Situation', {'formula': situation, 'isFormula': True}])
        avant, cols = b.saisi(), b.colonnes(); section = next(x for x in b.lignes('_grist_Views_section') if '<title>Entretenir la base</title>' in (x['options'] or ''))

        def page():
            p.goto('about:blank'); p.goto(f'{URL}/doc/{b.doc}/p/{section["parentId"]}', wait_until='domcontentloaded'); f = None
            for _ in range(120):
                p.wait_for_timeout(250); f = next((f for f in p.frames[1:] if f.query_selector('[data-chercher]')), None)
                if f:
                    break
            assert f, 'la page « Entretenir la base » ne s’affiche pas'; p.wait_for_timeout(1200); p.evaluate("document.querySelectorAll('.test-onboarding-close, .test-welcome-tour-close').forEach(x => x.click())"); return f

        def chercher(f):
            f.click('[data-chercher]')
            for _ in range(80):
                p.wait_for_timeout(250); t = f.inner_text('#ecrans')
                if 'Recherche en cours' not in t:
                    return t
        # ------ premier temps : l'ancienne page ne voit qu'elle-même, et rien d'autre ne change
        f = page(); t = chercher(f); assert 'deux temps' in t and 'Entretenir la base' in t and 'demande une colonne' not in t and f.locator('#ecrans [data-e]').count() == 1, t
        f.click('#ecrans [data-poser]'); p.wait_for_timeout(3000); assert b.saisi() == avant and b.colonnes().keys() == cols.keys()
        # ------ second temps : la page neuve montre tout, et laisse décider ce qui appartient au service
        f = page(); t = chercher(f); assert 'calculs corrigés' in t and 'Demandes des agents' in f.inner_html('#ecrans') and 'Changé dans cette base' in t and 'Situation' in t and 'À décider par le service' in t and 'réorganisée' not in t, t
        if os.environ.get('VUES'):
            p.set_viewport_size({'width': 1360, 'height': 2600}); p.wait_for_timeout(400); p.screenshot(path=os.environ['VUES'] + f'/maj-{version}.png'); p.set_viewport_size({'width': 1360, 'height': 900})
        assert not f.is_checked('#ecrans [data-f="0"]') and not f.is_checked('#ecrans [data-c="0"]') and b.saisi() == avant
        f.check('#ecrans [data-c="1"]'); f.click('#ecrans [data-poser]')
        for _ in range(160):
            p.wait_for_timeout(250); t = f.inner_text('#ecrans')
            if 'Contrôle fait' in t or 'À vérifier' in t or 'Rien n’a changé' in t:
                break
        assert 'Contrôle fait' in t and 'Changé dans cette base' in t, t
        # ------ ce qui a été saisi est intact ; ce que le service a changé aussi
        apres, neuf = b.saisi(), b.colonnes(); livre = {('Reglages', c) for c in ('Regle', 'Unite', 'Source', 'Sens', 'Adresse', 'Relu_le')} | {('Controles_base', c) for c in ('Controle', 'Que_faire', 'Gravite')} | {('Entretien', c) for c in ('Geste', 'Pourquoi', 'Comment', 'Tous_les')}
        ecarts = {k: (v, apres.get(k)) for k, v in avant.items() if apres.get(k, '∅') != v and (k[0], k[2]) not in livre}; assert not ecarts, list(ecarts.items())[:5]
        S = {x['Cle']: x for x in b.lignes('Reglages')}; assert S['moyenne']['Valeur'] == 42 and S['absence_jour']['Valeur'] == 7 and S['amplitude']['Sens'] == 'Notre délibération du 3 mars.' and {'absence_prive', 'conge_max', 'preavis'} <= S.keys()
        K = {x['Cle'] for x in b.lignes('Controles_base')}; assert 'annee' not in K and {'heures', 'demandes'} <= K and neuf['Agents', 'Situation']['formula'] == situation and ('Agents', 'Casier') in neuf
        G = [x['Geste'] for x in b.lignes('Entretien')]; assert 'Inviter chacun à relire ses heures' in G and 'Remettre à chacun son relevé' not in G and len(G) == len(set(G))
        # ------ la base a la même forme et les mêmes calculs qu'une base neuve, sans une erreur
        n = Base((RACINE / f'construire-base-grist/assets/bases-types/{nom}.grist').read_bytes(), nom + ' neuve')
        try:
            N = n.colonnes(); assert N.keys() <= neuf.keys(), N.keys() - neuf.keys()
            for k, c in N.items():
                assert neuf[k]['formula'] == c['formula'] or k == ('Agents', 'Situation'), k
                assert neuf[k]['type'] == c['type'] and bool(neuf[k]['visibleCol']) == bool(c['visibleCol']), (k, neuf[k]['type'], c['type'])
        finally:
            api('DELETE', f'/docs/{n.doc}')
        for t in {t for t, _ in neuf}:
            for x in b.lignes(t):
                assert not [c for c, v in x.items() if isinstance(v, list) and v[:1] == ['E']], (t, x['id'])
        m = next(x for x in b.lignes('Agents') if x['Nom'] == 'Marie'); assert m['Casier'] == '12' and m['Conges_poses'] == 4 and m['Conges_droits'] == 20, m
        # ------ une formule changée ici ne part que si on la coche ; ensuite, plus rien à faire, sauf ce que le service n'a pas voulu
        f.check('#ecrans [data-f="0"]'); f.click('#ecrans [data-poser]'); p.wait_for_timeout(6000); assert '# changé ici' not in b.colonnes()['Agents', 'Situation']['formula']
        f = page(); t = chercher(f); assert 'À jour' in t and 'Compter un jour d’absence' in t and 'calculs corrigés' not in t, t
        f.check('#ecrans [data-c="0"]'); f.click('#ecrans [data-poser]'); p.wait_for_timeout(5000); assert next(x for x in b.lignes('Reglages') if x['Cle'] == 'absence_jour')['Valeur'] == 0
        # les pages du service sont rattachées à une table que les agents ne liront pas, et gardent leur place au menu
        T = {x['id']: x['tableId'] for x in b.lignes('_grist_Tables')}; W = {x['parentId']: T[x['tableRef']] for x in b.lignes('_grist_Views_section') if x['parentKey'] == 'creator'}; N = {v['id']: v['name'] for v in b.lignes('_grist_Views')}; G = [N[g['viewRef']] for g in sorted(b.lignes('_grist_Pages'), key=lambda g: g['pagePos'])]
        assert {N[v]: t for v, t in W.items()}['📅 PRÉPARER LA SEMAINE'] == 'Signal' and len(b.lignes('Signal')) == 1 and G[0].endswith('GUICHET UNIQUE') and G.index('📅 PRÉPARER LA SEMAINE') < G.index('⚖ SUIVRE LES HEURES') < G.index('🔧 ENTRETENIR LA BASE'), G
        V = {v['id']: v['name'] for v in b.lignes('_grist_Views')}; assert '👋 PLANNING D’UN AGENT' in V.values() and '🔐 GÉRER LA BASE' in V.values() and len(V) == 12 and '▪ Reprendre un Excel' in V.values() and not [e for e in erreurs if 'grist' not in e.lower()], erreurs[:3]
    finally:
        p.close(); nav.unroute(f'**/bases/{nom}/ecrans/*'); api('DELETE', f'/docs/{b.doc}')


def test_une_page_de_plus(nav):
    """De la 1.2.0 à la suivante, en une fois : la page « Reprendre un Excel » arrive sous « Organiser l'année », s'ouvre, et rien d'autre ne bouge."""
    nom = 'planning-annualise'; r = subprocess.run(['git', 'show', f'c2cd41b:construire-base-grist/assets/bases-types/{nom}.grist'], cwd=RACINE, capture_output=True)
    if r.returncode:
        pytest.skip('historique du dépôt absent')
    b = Base(r.stdout, nom + ' 1.2.0'); p = nav.new_page(); d = RACINE / 'bases' / nom / 'ecrans'; servir = lambda q: q.fulfill(body=(d / q.request.url.split('/')[-1]).read_text(encoding='utf-8'), headers={'Access-Control-Allow-Origin': '*'}, content_type='text/plain; charset=utf-8'); nav.route(f'**/bases/{nom}/ecrans/*', servir)

    def ouvrir(vue, repere):
        p.goto('about:blank'); p.goto(f'{URL}/doc/{b.doc}/p/{vue}', wait_until='domcontentloaded')
        for _ in range(120):
            p.wait_for_timeout(250); f = next((f for f in p.frames[1:] if f.query_selector(repere)), None)
            if f:
                p.wait_for_timeout(1000); p.evaluate("document.querySelectorAll('.test-onboarding-close, .test-welcome-tour-close').forEach(x => x.click())"); return f
        raise AssertionError(repere)
    try:
        avant = b.du_service(); menu = lambda: [next(v['name'] for v in b.lignes('_grist_Views') if v['id'] == g['viewRef']) for g in sorted(b.lignes('_grist_Pages'), key=lambda g: g['pagePos'])]; M = menu(); s = next(x for x in b.lignes('_grist_Views_section') if '<title>Entretenir la base</title>' in (x['options'] or '')); f = ouvrir(s['parentId'], '[data-chercher]'); f.click('[data-chercher]'); f.wait_for_selector('#ecrans [data-poser]', timeout=20000); t = f.inner_text('#ecrans'); assert 'Reprendre un Excel' in t and 'deux temps' not in t, t
        # la page de la 1.2.0 se recharge en se mettant à jour : les pages nouvelles attendent un second clic
        f.click('#ecrans [data-poser]'); p.wait_for_timeout(5000); f = ouvrir(s['parentId'], '[data-chercher]'); f.click('[data-chercher]'); f.wait_for_selector('#ecrans [data-p="0"]', timeout=20000); f.click('#ecrans [data-poser]'); f.wait_for_function("/Contrôle fait|À vérifier|Rien n’a changé/.test(document.querySelector('#ecrans').innerText)", timeout=60000); t = f.inner_text('#ecrans'); assert 'Contrôle fait' in t and 'À jour' in t, t; assert b.du_service() == avant
        N = menu(); i = N.index('▪ Semaines types'); assert N[i + 1] == '▪ Reprendre un Excel' and N[:i + 1] + N[i + 2:] == M, N
        v = next(v['id'] for v in b.lignes('_grist_Views') if v['name'] == '▪ Reprendre un Excel'); f = ouvrir(v, '#rp-f'); assert 'Reprendre une année' in f.inner_text('h1')
    finally:
        p.close(); nav.unroute(f'**/bases/{nom}/ecrans/*'); api('DELETE', f'/docs/{b.doc}')


def test_la_deliberation_arrive(nav):
    """De la 1.3.0 à la suivante, d'un seul clic : une table, deux contrôles, et l'écran « Règles du temps », où l'on note aussitôt la délibération."""
    nom = 'planning-annualise'; r = subprocess.run(['git', 'show', f'96a483e:construire-base-grist/assets/bases-types/{nom}.grist'], cwd=RACINE, capture_output=True)
    if r.returncode:
        pytest.skip('historique du dépôt absent')
    b = Base(r.stdout, nom + ' 1.3.0'); d = RACINE / 'bases' / nom / 'ecrans'; nav.route(f'**/bases/{nom}/ecrans/*', lambda q: q.fulfill(body=(d / q.request.url.split('/')[-1]).read_text(encoding='utf-8'), headers={'Access-Control-Allow-Origin': '*'}, content_type='text/plain; charset=utf-8')); p = nav.new_page()

    def ouvrir(titre, repere):
        s = next(x for x in b.lignes('_grist_Views_section') if f'<title>{titre}</title>' in (x['options'] or '')); p.goto('about:blank'); p.goto(f'{URL}/doc/{b.doc}/p/{s["parentId"]}', wait_until='domcontentloaded')
        for _ in range(120):
            p.wait_for_timeout(250); f = next((f for f in p.frames[1:] if f.query_selector(repere)), None)
            if f:
                p.wait_for_timeout(1000); p.evaluate("document.querySelectorAll('.test-onboarding-close, .test-welcome-tour-close').forEach(x => x.click())"); return f
        raise AssertionError(repere)
    try:
        b.faire(['AddRecord', 'Services', None, {'Nom': 'Médiathèque'}]); avant = b.du_service(); assert 'Deliberations' not in [t['tableId'] for t in b.lignes('_grist_Tables')]
        f = ouvrir('Entretenir la base', '[data-chercher]'); f.click('[data-chercher]'); f.wait_for_selector('#ecrans [data-poser]', timeout=20000); f.click('#ecrans [data-poser]'); t = ''
        for _ in range(120):
            p.wait_for_timeout(250)
            try:
                f = next(f for f in p.frames[1:] if f.query_selector('#ecrans')); t = f.inner_text('#ecrans')
            except Exception:          # la page se recharge
                continue
            if 'Contrôle fait' in t:
                break
        assert 'Contrôle fait' in t and 'À jour' in t, t; assert b.du_service() == avant and not b.lignes('Deliberations'); c = {x['Cle']: x for x in b.lignes('Controles_base')}; assert c['deliberation']['Nombre'] == 3 and c['ecarts_regle']['Nombre'] == 0, c['deliberation']
        f = ouvrir('Règles du temps', '.delib'); assert 'Médiathèque' in f.inner_text('.dl-m'); f.click('.dl-m [data-n]'); f.fill('[data-c=Vote_le]', '2026-03-12'); f.click('#fiche [type=submit]'); f.wait_for_selector('.dl h3', timeout=10000); assert next(x for x in b.lignes('Controles_base') if x['Cle'] == 'deliberation')['Nombre'] == 0
    finally:
        p.close(); nav.unroute(f'**/bases/{nom}/ecrans/*'); api('DELETE', f'/docs/{b.doc}')


def test_la_page_se_remplace_en_dernier(nav, tmp_path):
    """Quand la mise à jour change aussi « Entretenir la base », Grist recharge cette page : tout le reste doit être fait avant, et le résultat redit après."""
    nom = 'planning-annualise'; d = RACINE / 'bases' / nom / 'ecrans'; b = Base((RACINE / f'construire-base-grist/assets/bases-types/{nom}.grist').read_bytes(), nom + ' suite'); V = json.loads((d / 'versions.json').read_text(encoding='utf-8')); h = (d / 'entretenir-la-base.html').read_text(encoding='utf-8').replace('</body>', '<!-- suivante --></body>'); e = next(x for x in V['tout'] if x['titre'] == 'Entretenir la base'); e['anciens'].append(e['sha256']); e['sha256'] = hashlib.sha256(h.encode()).hexdigest(); V['version'] = '9.9.9'
    F = {'versions.json': json.dumps(V), 'entretenir-la-base.html': h}; servir = lambda q: q.fulfill(body=F.get(q.request.url.split('/')[-1]) or (d / q.request.url.split('/')[-1]).read_text(encoding='utf-8'), headers={'Access-Control-Allow-Origin': '*'}, content_type='text/plain; charset=utf-8'); nav.route(f'**/bases/{nom}/ecrans/*', servir); p = nav.new_page()
    try:
        v = next(v['id'] for v in b.lignes('_grist_Views') if v['name'] == '▪ Reprendre un Excel'); b.faire(['RemoveView', v]); avant = b.saisi(); s = next(x for x in b.lignes('_grist_Views_section') if '<title>Entretenir la base</title>' in (x['options'] or '')); cadre = lambda: next((f for f in p.frames[1:] if f.query_selector('[data-chercher]')), None)
        p.goto(f'{URL}/doc/{b.doc}/p/{s["parentId"]}', wait_until='domcontentloaded')
        for _ in range(120):
            p.wait_for_timeout(250)
            if cadre():
                break
        p.wait_for_timeout(1000); f = cadre(); f.click('[data-chercher]'); f.wait_for_selector('#ecrans [data-poser]', timeout=20000); f.click('#ecrans [data-poser]'); t = ''
        for _ in range(80):
            p.wait_for_timeout(250)
            try:
                f = cadre(); t = f.inner_text('#ecrans') if f and 'suivante' in f.content() else ''
            except Exception:          # la page se recharge
                continue
            if 'Contrôle fait' in t:
                break
        assert 'Contrôle fait' in t and 'À jour' in t, t; assert '▪ Reprendre un Excel' in [v['name'] for v in b.lignes('_grist_Views')] and b.saisi() == avant
    finally:
        p.close(); nav.unroute(f'**/bases/{nom}/ecrans/*'); api('DELETE', f'/docs/{b.doc}')
