# SPDX-License-Identifier: EUPL-1.2
"""Bases prêtes à l'emploi (assets/bases-types/) et scripts/fabriquer_base.py, sans Grist ni réseau :
- chaque fichier se tient : tables, formules, guichet, widgets et données fictives se répondent ;
- un fichier abîmé est refusé avec un message qui dit où ;
- le guichet de chaque base s'ouvre, toutes ses actions aussi, avec des données piégées partout : rien n'est exécuté ;
- nombres à la française, fiches qui s'ouvrent l'une l'autre, une fiche « Voir » par table.
Sur un vrai Grist : tests/test_bases_types_grist_reel.py."""
import copy
import shutil
import datetime as dt
import json
import pathlib
import subprocess
import sys

import pytest

SKILL = pathlib.Path(__file__).resolve().parent.parent / 'construire-base-grist'
BASES = SKILL / 'assets' / 'bases-types'
NOMS = sorted(p.stem for p in BASES.glob('*.json'))
sys.path.insert(0, str(SKILL / 'scripts'))
import fabriquer_base  # noqa: E402
import tester_widget  # noqa: E402

PIEGE = '"><img src=x onerror="window.__xss=1">\'</script>'


def base(nom):
    """La description, étendue : équipe, contrôles et entretien compris quand la base en a."""
    return fabriquer_base.etendre(json.loads((BASES / f'{nom}.json').read_text(encoding='utf-8')))


def guichet(b):
    return next((w for w in b['widgets'] if w.get('modele') == 'guichet.html'), None)


def controle(fichier):
    return subprocess.run([sys.executable, str(SKILL / 'scripts' / 'fabriquer_base.py'), str(fichier), '--controle'], capture_output=True, text=True, encoding='utf-8')


def test_onze_bases():
    assert len(NOMS) == 11 and {'planning-annualise', 'sante-etudiants-professionnels', 'subventions', 'pret-salles', 'budget-collectivite'} <= set(NOMS)


@pytest.mark.parametrize('nom', NOMS)
def test_base_coherente_et_fictive(nom):
    r = controle(BASES / f'{nom}.json')
    assert r.returncode == 0 and 'Fichier correct' in r.stdout, r.stdout + r.stderr
    b = base(nom)
    assert b['resume'] and len(b['a_essayer']) >= 2 and b['widgets']
    import re
    for telephone in re.findall(r'\b0[1-9](?:[ .]?\d\d){4}\b', json.dumps(b, ensure_ascii=False)):
        assert telephone.replace(' ', '').startswith(('019900', '026191', '035301', '046571', '053649', '063998')), telephone   # numéros réservés à la fiction
    for courriel in re.findall(r'[\w.+-]+@([\w.-]+)', json.dumps(b, ensure_ascii=False)):
        assert courriel.endswith(('exemple.fr', 'example.org', 'example.com', '.invalid', '.test')), courriel


@pytest.mark.parametrize('abime, message', [
    (lambda b: b['widgets'][0]['config']['actions'][2]['champs'][0].update(col='Inconnue'), 'inconnue'),
    (lambda b: b['widgets'][0]['config']['groupes'][0][1].append('nulle-part'), 'nulle-part'),
    (lambda b: b['widgets'][0]['config']['actions'][3]['champs'].append({'col': 'Sortis', 'libelle': 'Sortis', 'type': 'nombre'}), 'calculée'),
    (lambda b: b['donnees_fictives']['Prets'][0].update(Statut='Perdu'), 'Perdu'),
    (lambda b: b['donnees_fictives']['Prets'][0].update(Materiel=999), '999'),
    (lambda b: b['donnees_fictives']['Prets'][0].update(Sortie_le='bientôt'), 'illisible'),
    (lambda b: b['widgets'][0].update(modele='absent.html'), 'absent.html'),
    (lambda b: b['menu'].update(premier=['Rien']), 'Rien'),
    (lambda b: b['widgets'][0]['config']['actions'].append(copy.deepcopy(b['widgets'][0]['config']['actions'][0])), 'deux actions'),            # la seconde ne s'ouvrirait jamais
    (lambda b: b['widgets'].append({'page': 'Ailleurs', 'modele': '../../../README.md', 'table': 'Prets'}), 'README.md'),      # un écran propre à la base reste dans son dossier
    (lambda b: b['tables'][0]['colonnes'][0].update(defaut='1', formule='2'), 's\'excluent'),
    (lambda b: b['tables'][0]['colonnes'][0].update(defaut='1', defaut_suit=['Nulle_part']), 'Nulle_part'),
])
def test_fichier_abime_refuse(tmp_path, abime, message):
    b = json.loads((BASES / 'pret-materiel.json').read_text(encoding='utf-8')); abime(b); shutil.copytree(BASES / 'pret-materiel', tmp_path / 'pret-materiel')
    (tmp_path / 'b.json').write_text(json.dumps(b, ensure_ascii=False), encoding='utf-8')
    r = controle(tmp_path / 'b.json')
    assert r.returncode != 0 and message in r.stdout + r.stderr, r.stdout + r.stderr


@pytest.mark.parametrize('abime, message', [
    (lambda b: b['widgets'].pop(-3), 'Entretenir la base'),
    (lambda b: b['widgets'].pop(-2), 'Gérer la base'),
    (lambda b: b['widgets'][5].update(page='Structures'), 'icône'),
    (lambda b: b['widgets'][5].update(page='📁 TOUTES LES STRUCTURES'), 'icône'),
    (lambda b: b['widgets'][5].update(ecran='subventions/absent.js'), 'absent.js'),
    (lambda b: b['widgets'][5].update(ecran='../../../README.md'), 'README.md'),
    (lambda b: b['widgets'].pop(5), None),                                                         # les structures restent au guichet : rien n'est perdu
    (lambda b: b['tables'].append({'id': 'Orpheline', 'role': 'objet', 'libelle': 'Orpheline', 'colonnes': [{'id': 'Nom', 'libelle': 'Nom', 'type': 'Text', 'cle': True}]}), 'Orpheline'),
    (lambda b: next(t for t in b['tables'] if t['id'] == 'Structures')['colonnes'].pop(0), 'Nom'),
])
def test_base_sans_tableau_au_menu(tmp_path, abime, message):
    """La règle des écrans se contrôle : « Entretenir la base » présente, une icône et un nom court par page, aucune table sans écran, chaque colonne lue existe."""
    b = json.loads((BASES / 'subventions.json').read_text(encoding='utf-8')); abime(b); shutil.copytree(BASES / 'subventions', tmp_path / 'subventions')
    (tmp_path / 'subventions.json').write_text(json.dumps(b, ensure_ascii=False), encoding='utf-8'); r = controle(tmp_path / 'subventions.json')
    assert (r.returncode == 0) == (message is None) and (message or '') in r.stdout + r.stderr, r.stdout + r.stderr


def test_config_ne_ferme_jamais_la_balise():
    html = fabriquer_base.code_widget('guichet.html', {'titre': PIEGE, 'actions': []})
    modele = (SKILL / 'assets/widgets-modeles/guichet.html').read_text(encoding='utf-8')
    assert html.count('</script>') == modele.count('</script>')


# ---------- le guichet de chaque base, dans un Grist simulé ----------
def tables(b, piege=False):
    """Données fictives de la base au format fetchTable ; colonnes calculées remplies d'office. Avec piege : tout texte libre est piégé."""
    jour, T = dt.date.today(), {}
    for t in b['tables']:
        L = b['donnees_fictives'].get(t['id'], [])
        T[t['id']] = {'id': list(range(1, len(L) + 1))}
        for c in t['colonnes']:
            v = []
            for i, l in enumerate(L):
                x = l.get(c['id'])
                if c.get('formule'):
                    x = {'Numeric': 1234.5, 'Int': 3, 'Bool': False, 'Date': fabriquer_base.en_date('J+3', jour), 'Choice': (c.get('choix') or [''])[0]}.get(c['type'], 1 if c['type'].startswith('Ref:') else f'{t["id"]} {i + 1}')
                elif c['type'] in ('Date', 'DateTime'):
                    x = fabriquer_base.en_date(x, jour) if x else None
                elif c['type'].startswith('Ref:') and not isinstance(x, int):
                    x = 1 if x else 0
                elif c['type'] == 'Attachments' or c['type'].startswith('RefList:'):
                    x = None
                if piege and c['type'] == 'Text':
                    x = f'{PIEGE} {i}'
                v.append(x if x is not None else ('' if c['type'] in ('Text', 'Choice') else None))
            T[t['id']][c['id']] = v
    for t, cols in fabriquer_base.TECHNIQUES.items():
        T[t] = dict({'id': []}, **{c: [] for c, _ in cols})
    return T


def ouvrir(p, tmp_path, b, T):
    w = guichet(b)
    simu = ('<script>window.T=' + json.dumps(T, ensure_ascii=False).replace('</', '<\\/') + ';window.CREES=[];window.SUPPRIMES=[];' + tester_widget.ACTIONS_SIMULEES +
            'try{localStorage.setItem("guichet-unique-pem-vu","1")}catch(e){};window.grist={ready(){},onRecord(){},onRecords(){},setCursorPos(){},docApi:{'
            'fetchTable:async(n)=>{if(!T[n])throw new Error("table inconnue "+n);return JSON.parse(JSON.stringify(T[n]))},applyUserActions:async(a)=>appliquerActions(a),'
            'getAccessToken:async()=>({token:"x",baseUrl:"https://grist.simule/api/docs/d"})},getTable:()=>({})};</script>')
    f = tmp_path / 'g.html'
    f.write_text('<meta charset="utf-8">\n' + fabriquer_base.code_widget('guichet.html', w['config']).replace('<script src="grist-plugin-api.js"></script>', simu), encoding='utf-8')
    nav = p.chromium.launch(); pg = nav.new_page(); er = []
    pg.on('pageerror', lambda e: er.append(str(e)))
    pg.goto(f.as_uri()); pg.wait_for_selector('.action[data-action]'); pg.wait_for_timeout(300)
    if pg.locator('#pem-plus-tard').count():                 # l'accueil de la première visite
        pg.click('#pem-plus-tard')
    return nav, pg, er


def revenir(pg):
    pg.click('#retour')
    if pg.locator('[data-quitter="oui"]').count():
        pg.click('[data-quitter="oui"]')
    pg.wait_for_selector('.action[data-action]')


@pytest.mark.parametrize('nom', [n for n in NOMS if guichet(base(n))])
def test_guichet_de_chaque_base_sans_injection(tmp_path, nom):
    pw = pytest.importorskip('playwright.sync_api')
    b = base(nom)
    with pw.sync_playwright() as p:
        nav, pg, er = ouvrir(p, tmp_path, b, tables(b, piege=True))
        assert 'absente' not in pg.inner_text('body').lower()                                        # toutes les colonnes citées existent
        actions = pg.eval_on_selector_all('.action[data-action]', 'bs => bs.map((b) => b.dataset.action)')
        assert len(actions) == sum(not a.get('discrete') for a in guichet(b)['config']['actions'])          # « discrete » : proposée seulement depuis une fiche
        pg.fill('#q', 'img'); pg.wait_for_timeout(80)
        for a in actions:
            pg.fill('#q', ''); pg.click(f'.action[data-action="{a}"]'); pg.wait_for_timeout(60)
            if pg.locator('#corps [data-objet]').count():                                              # une fiche, ses rubriques, puis une fiche liée
                if not pg.locator('#corps [data-objet]').first.is_visible():                       # liste rangée par groupe : le déplier
                    pg.locator('#corps details:not([open]) > summary').first.click()
                pg.locator('#corps [data-objet]').first.click(); pg.wait_for_selector('dl.fiche')
                for _ in range(pg.locator('details.rubrique:not([open]) > summary').count()):
                    pg.locator('details.rubrique:not([open]) > summary').first.click()
                if pg.locator('#corps button[data-voir]').count():
                    pg.locator('#corps button[data-voir]').first.click(); pg.wait_for_timeout(60)
            revenir(pg)
        pg.wait_for_timeout(200)
        assert pg.evaluate('window.__xss') is None and not er, er[:3]
        assert pg.locator('img[src="x"]').count() == 0
        nav.close()


def test_nombres_et_fiches_liees(tmp_path):
    pw = pytest.importorskip('playwright.sync_api')
    b = base('sante-etudiants-professionnels')
    with pw.sync_playwright() as p:
        nav, pg, er = ouvrir(p, tmp_path, b, tables(b))
        cas = {'1 234,50 €': 1234.5, '1.234,50': 1234.5, '12,5': 12.5, '1\u202f000': 1000, '-3': -3, '45 km': 45, 7: 7, 'douze': None, '1,2,3': None, '': None}
        assert pg.evaluate('(c) => c.map(versNombre)', list(cas)) == list(cas.values())
        pg.click('.action[data-action=bourse]')
        ch = lambda lab: '#' + pg.evaluate("l => [...document.querySelectorAll('#corps label')].find((x) => x.textContent.trim().replace(/ \\*$/, '') === l).htmlFor", lab)
        pg.select_option(ch('Personne'), index=2); pg.fill(ch('Objet'), 'Essai')
        pg.fill(ch('Engagement de service (mois)'), 'deux'); pg.fill(ch('Montant'), '1 000,50 €')
        pg.wait_for_selector('#enregistrer[disabled]'); assert 'écrire seulement un nombre' in pg.inner_text('body')      # refus expliqué, rien d'écrit
        n = len(b['donnees_fictives']['Aides']); assert pg.evaluate('T.Aides.id.length') == n
        pg.fill(ch('Engagement de service (mois)'), '12'); pg.click('#enregistrer'); pg.wait_for_selector('#statut .msg.ok')
        assert pg.evaluate('[T.Aides.Engagement_mois.at(-1), T.Aides.Montant.at(-1)]') == [12, 1000.5]                  # des nombres, pas du texte
        revenir(pg); pg.click('.action[data-action=voir]')
        if not pg.locator('dl.fiche').count():
            pg.locator('#corps [data-objet]').first.click()
        pg.wait_for_selector('dl.fiche'); assert '1 234,5' in pg.inner_text('dl.fiche').replace('\u202f', ' ').replace('\xa0', ' ') and not er, er
        nav.close()
        # une fiche par table : la mémoire de l'une ne déborde pas sur l'autre, et chaque nom ouvre la sienne
        b = base('ateliers-permanences'); nav, pg, er = ouvrir(p, tmp_path, b, tables(b)); pg.click('.action[data-action=voir]')
        pg.evaluate("document.querySelector(`#corps [data-objet='${T.Inscriptions.Inscrit[0]}']`).click()")                                  # une personne inscrite, rangée sous sa commune
        pg.wait_for_selector('dl.fiche'); pg.locator('button[data-voir="voir-seance"]').first.click(); pg.wait_for_timeout(100)
        assert 'Places restantes' in pg.inner_text('dl.fiche') and not er, er
        nav.close()


@pytest.mark.parametrize('nom', NOMS)
def test_fiche_utilisateur_tient_sur_une_page(tmp_path, nom):
    """La fiche remise aux agents : une seule page A4, aucun terme technique, modifiable, rien d'exécuté."""
    pw = pytest.importorskip('playwright.sync_api'); pypdf = pytest.importorskip('pypdf')
    r = subprocess.run([sys.executable, str(SKILL / 'scripts' / 'fiche_utilisateur.py'), str(BASES / f'{nom}.json'), '-o', str(tmp_path / 'f.html'), '--contact', PIEGE], capture_output=True, text=True, encoding='utf-8')
    assert r.returncode == 0, r.stderr
    with pw.sync_playwright() as p:
        nav = p.chromium.launch(); pg = nav.new_page(); er = []; pg.on('pageerror', lambda e: er.append(str(e)))
        pg.goto((tmp_path / 'f.html').as_uri()); t = pg.inner_text('main'); pg.pdf(path=str(tmp_path / 'f.pdf'), prefer_css_page_size=True)
        assert pg.evaluate('window.__xss') is None and not er and pg.get_attribute('main', 'contenteditable') == 'true'
        with pg.expect_download() as d:
            pg.click('#garder')
        assert d.value.suggested_filename.startswith('fiche-') and d.value.suggested_filename.endswith('.html')
        nav.close()
    import re
    assert len(pypdf.PdfReader(str(tmp_path / 'f.pdf')).pages) == 1
    assert not re.search(r'\b(widget|API|JSON|référence|colonne)\b', t), t


@pytest.mark.parametrize('nom', NOMS)
def test_fichier_grist_a_jour(nom):
    """Le .grist livré correspond à son .json : mêmes tables, mêmes colonnes, même code de widgets ; aucun historique, aucune adresse réelle."""
    import re
    import sqlite3
    b = base(nom); f = BASES / f'{nom}.grist'
    c = sqlite3.connect(f'file:{f}?mode=ro', uri=True)
    tables_ = dict(c.execute("select tableId, id from _grist_Tables where summarySourceTable = 0"))
    au_menu = {x for (x,) in c.execute('select s.parentKey from _grist_Pages p join _grist_Views_section s on s.parentId = p.viewRef')}
    assert not b['menu'].get('sans_tableaux') or au_menu == {'creator'}, au_menu
    for t in b['tables']:
        cols = {x[0] for x in c.execute('select colId from _grist_Tables_column where parentId = ?', (tables_[t['id']],))}
        assert {k['id'] for k in t['colonnes']} <= cols, t['id']
        assert c.execute(f'select count(*) from "{t["id"]}"').fetchone()[0] == len(b['donnees_fictives'].get(t['id'], [])), t['id']
    codes = [json.loads(o)['html'] for (o,) in c.execute("select options from _grist_Views_section where parentKey = 'creator'") if 'html' in json.loads(o)]
    for w in b['widgets']:
        if 'ecran' in w and not shutil.which('npx'):
            continue                                                                                # sans node, le code n'est pas raccourci : rien à comparer
        assert fabriquer_base.code_page(w, b, BASES, nom) in codes, f'{nom}, page « {w["page"]} » : relancer fabriquer_base.py --sortie (voir references/bases-types.md)'
    assert c.execute('select count(*) from _gristsys_ActionHistory').fetchone()[0] <= 1
    texte = '\n'.join(c.iterdump()); c.close()
    assert not re.search(r'localhost|/home/', texte)
    assert {m.split('.')[-2] for m in re.findall(r"'[\w.+-]+@([\w-]+\.[a-z]+)'", texte)} <= {'exemple', 'example', 'getgrist'}
