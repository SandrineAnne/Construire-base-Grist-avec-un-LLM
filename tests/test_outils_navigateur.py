# SPDX-License-Identifier: EUPL-1.2
"""Outils du navigateur (dossier outils-navigateur/) : Diagnostic de classeur Excel et Comparateur Grist et Excel.
- les fichiers livrés dans la skill sont à jour de leurs sources ;
- les bibliothèques embarquées sont vérifiées par empreinte ;
- aucune connexion possible (politique de sécurité), aucune valeur d'un fichier exécutée ;
- scénarios complets dans de vrais navigateurs, sur des fichiers entièrement fictifs."""
import json
import pathlib
import subprocess
import sys

import pytest

RACINE = pathlib.Path(__file__).resolve().parent.parent
ON = RACINE / 'outils-navigateur'
LIVRES = RACINE / 'construire-base-grist' / 'assets' / 'outils-navigateur'
OUTILS = {'diagnostic-excel': 'diagnostic-excel.html', 'comparateur-grist-excel': 'comparateur-grist-excel.html'}
sys.path.insert(0, str(pathlib.Path(__file__).parent))


def assembler(outil, identite, sortie):
    return subprocess.run([sys.executable, str(ON / 'assembler_outil.py'), str(ON / outil / 'modele.html'), str(identite), '-o', str(sortie)], capture_output=True, text=True)


@pytest.mark.parametrize('outil', list(OUTILS))
def test_fichier_livre_a_jour(outil, tmp_path):
    r = assembler(outil, ON / outil / 'identite-neutre.json', tmp_path / 'x.html')
    assert r.returncode == 0, r.stdout + r.stderr
    assert (tmp_path / 'x.html').read_bytes() == (LIVRES / OUTILS[outil]).read_bytes(), \
        'Fichier livré différent de ses sources : relancer assembler_outil.py (voir outils-navigateur/README.md)'


def test_empreinte_refusee(tmp_path):
    (tmp_path / 'vendor').mkdir()
    (tmp_path / 'vendor' / 'lib.js').write_text('var a = 1;', encoding='utf-8')
    (tmp_path / 'vendor' / 'EMPREINTES.sha256').write_text('0' * 64 + '  lib.js\n', encoding='utf-8')
    (tmp_path / 'modele.html').write_text('<script>{{INCLURE:vendor/lib.js}}</script>', encoding='utf-8')
    (tmp_path / 'id.json').write_text('{}', encoding='utf-8')
    r = subprocess.run([sys.executable, str(ON / 'assembler_outil.py'), str(tmp_path / 'modele.html'), str(tmp_path / 'id.json'), '-o', str(tmp_path / 'o.html')], capture_output=True, text=True)
    assert r.returncode != 0 and 'empreinte' in (r.stdout + r.stderr)


def test_identite_refuse_les_caracteres_dangereux(tmp_path):
    ident = json.loads((ON / 'diagnostic-excel' / 'identite-neutre.json').read_text(encoding='utf-8'))
    ident['REFERENT'] = "x'; alert(1); '"
    (tmp_path / 'id.json').write_text(json.dumps(ident), encoding='utf-8')
    r = assembler('diagnostic-excel', tmp_path / 'id.json', tmp_path / 'o.html')
    assert r.returncode != 0


@pytest.mark.parametrize('fichier', list(OUTILS.values()))
def test_aucune_connexion_possible(fichier):
    t = (LIVRES / fichier).read_text(encoding='utf-8')
    assert "connect-src 'none'" in t
    import re
    assert not re.search(r'<(script|link|img|iframe)[^>]+(src|href)\s*=\s*["\']?https?:', t, re.I)


# ---------- navigateurs ----------
pw = pytest.importorskip('playwright.sync_api')
openpyxl = pytest.importorskip('openpyxl')


@pytest.fixture(scope='module')
def fictifs(tmp_path_factory):
    import outils_navigateur_fictifs
    return outils_navigateur_fictifs.fabriquer(tmp_path_factory.mktemp('fictifs'))


def ouvrir(p, moteur, fichier, appli, version):
    nav = getattr(p, moteur).launch()
    ctx = nav.new_context(accept_downloads=True)
    ctx.add_init_script("try{localStorage.setItem('%s-pem-vu','1');localStorage.setItem('%s-pem-version','%s')}catch(e){}" % (appli, appli, version))
    pg = ctx.new_page()
    journal = []
    pg.on('console', lambda m: journal.append(m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: journal.append(str(e)))
    pg.on('request', lambda r: journal.append('réseau ' + r.url) if not r.url.startswith(('file:', 'data:', 'blob:')) else None)
    pg.goto((LIVRES / fichier).as_uri())
    return nav, pg, journal


def version(outil):
    return json.loads((ON / outil / 'identite-neutre.json').read_text(encoding='utf-8'))['VERSION']


def charger(pg, grist, excel):
    pg.set_input_files('#fichier-grist', str(grist))
    pg.wait_for_selector('#opts-grist:not([hidden])')
    pg.set_input_files('#fichier-excel', str(excel))


@pytest.mark.parametrize('moteur', ['chromium', 'firefox'])
def test_comparateur_ateliers(fictifs, moteur, tmp_path):
    with pw.sync_playwright() as p:
        nav, pg, journal = ouvrir(p, moteur, 'comparateur-grist-excel.html', 'comparateur-grist-excel', version('comparateur-grist-excel'))
        pg.select_option('#reglage', label='Ateliers numériques (séances et participants)')
        charger(pg, fictifs / 'base-ateliers-fictive.grist', fictifs / 'ateliers-fictifs.xlsx')
        pg.wait_for_selector('#etape-colonnes:not([hidden])', timeout=15000)
        assert pg.input_value('#table') == 'Ateliers_2'
        assert sorted(pg.eval_on_selector_all('#liste-onglets input:checked', 'e => e.map(x => x.value)')) == ['Ateliers 2023', 'Ateliers 2024']
        carte = pg.evaluate("() => Object.fromEntries(Array.from(window.__comparateur.carte.entries()).map(([k, v]) => [k, v.cible]))")
        assert carte['volontaire'] == 'Volontaire' and carte['remarques'] == '' and carte['3 presenteisme'] == 'Presenteisme_3'
        assert pg.evaluate('() => window.__comparateur.cle') == ['Date', 'Horaires', 'Commune_atelier']
        pg.click('#lancer')
        pg.wait_for_selector('#resultats:not([hidden])', timeout=20000)
        R = pg.evaluate("""() => { const R = window.__comparateur.R0; return { lignes: R.nbLignes, alertes: R.alertes.map(a => a.probleme),
            pb: R.pbValeurs.map(v => [v.valeur, v.methode]), types: R.types.map(t => [t.valeur, t.ok]), paires: R.cle.paires.length,
            ecarts: R.cle.ecarts.map(e => e.colonne), doublons: R.cle.doublons, couples: R.couples.lignes.map(c => [c.a, c.diagnostic]) }; }""")
        al = R['alertes']
        for debut in ('Trou dans la liste des participants', 'Séance « Planifié » dans le passé', 'Ligne en double', 'Même participant saisi deux fois', 'Clé incomplète', 'Séance sans', 'Cellule à plusieurs valeurs'):
            assert any(a.startswith(debut) for a in al), debut
        pb = dict(R['pb'])
        assert pb['chloe durand'] == 'NORMALISE' and pb['Gaelle Morel'] == 'NORMALISE' and pb['Inconnu Total'] == 'AUCUNE'
        assert pb['14 Démarches'] == 'NUMERO' and 'Justin' not in pb
        t = dict(R['types'])
        assert t['12/03/2024'] is True and t['31/02/2024'] is False
        assert R['paires'] == 2 and R['doublons'] == 1 and any('Bruno Petit' in e for e in R['ecarts'])
        assert any(a == 'Médiathèque' and 'autre valeur' in d for a, d in R['couples']) and any(a == 'Gymnase' and 'Inconnu' in d for a, d in R['couples'])
        assert pg.evaluate('() => window.__xss') is None, 'une valeur du classeur a été exécutée'
        assert pg.eval_on_selector_all('[role=tab]', 'e => e.map(x => x.textContent)') == ['Synthèse', 'Colonnes', 'Valeurs', 'Lignes', 'Contrôles', 'Corriger et exporter', 'Aide']
        for nom in ('Colonnes', 'Valeurs', 'Lignes', 'Contrôles'):
            pg.click('[role=tab]:has-text("%s")' % nom)
        assert pg.evaluate('() => window.__xss') is None
        pg.click('[role=tab]:has-text("Corriger et exporter")')
        pg.evaluate("() => { const m = window.__comparateur.fix.corr.find(x => x.valeur === '14 Démarches'); m.retenue = m.candidat; }")
        pg.click('button:has-text("Appliquer les corrections et vérifier")')
        pg.wait_for_selector('button:has-text("Télécharger le fichier à importer"):not([disabled])', timeout=20000)
        with pg.expect_download() as dl:
            pg.click('button:has-text("Télécharger le fichier à importer")')
        f = tmp_path / 'import.xlsx'; dl.value.save_as(f)
        with pg.expect_download() as dl2:
            pg.click('#enregistrer-reglage')
        reglage = pathlib.Path(dl2.value.path()).read_text(encoding='utf-8')
        nav.close()
    assert not journal, journal
    assert 'Alice' not in reglage and json.loads(reglage)['table'] == 'Ateliers_2'
    wb = openpyxl.load_workbook(f)
    ws = wb['Import_Ateliers_2']
    tetes = [c.value for c in ws[1]]
    lignes = list(ws.iter_rows(min_row=2, values_only=True))
    assert 'Nb participants' not in tetes and 'Remarques' not in tetes
    assert len(lignes) == 5
    assert not [c for s in wb.worksheets for row in s.iter_rows() for c in row if c.data_type == 'f'], 'formule dans le fichier produit'
    assert any(r[tetes.index('Nom atelier')] == '14 - Démarches en ligne' for r in lignes)
    copie = wb['Ateliers 2024_corrige']
    valeurs = [c.value for row in copie.iter_rows() for c in row]
    assert 'Chloé Durand' in valeurs and '=cmd|calc' in valeurs


def test_comparateur_generique(fictifs, tmp_path):
    with pw.sync_playwright() as p:
        nav, pg, journal = ouvrir(p, 'chromium', 'comparateur-grist-excel.html', 'comparateur-grist-excel', version('comparateur-grist-excel'))
        charger(pg, fictifs / 'base-equipements-fictive.grist', fictifs / 'equipements-fictifs.xlsx')
        pg.wait_for_timeout(500)
        pg.fill('#entete', '2'); pg.dispatch_event('#entete', 'change')
        pg.wait_for_selector('#etape-colonnes:not([hidden])', timeout=15000)
        assert pg.input_value('#table') == 'Equipements'
        carte = pg.evaluate("() => Object.fromEntries(Array.from(window.__comparateur.carte.entries()).map(([k, v]) => [k, v.cible]))")
        assert carte['repere'] == 'Repere' and carte['puissance kw'] == 'Puissance_kW' and carte['batiment'] == ''
        i = pg.evaluate("() => window.__comparateur.titres.findIndex(t => t.k === 'batiment')")
        pg.select_option('#map%d' % i, 'Site')
        pg.check('#cle-colonnes input[value=Repere]')   # quitter le champ « ligne des titres » relit les titres : le choix manuel doit rester
        assert pg.evaluate("() => window.__comparateur.carte.get('batiment').cible") == 'Site'
        pg.click('#lancer'); pg.wait_for_selector('#resultats:not([hidden])', timeout=20000)
        R = pg.evaluate("() => { const R = window.__comparateur.R0; return { pb: R.pbValeurs.map(v => [v.valeur, v.methode]), types: R.types.map(t => [t.valeur, t.ok]), paires: R.cle.paires.length, ecarts: R.cle.ecarts.map(e => e.colonne) }; }")
        pb, t = dict(R['pb']), dict(R['types'])
        assert pb['college jean moulin'] == 'NORMALISE' and pb['Gymnase Nrod'] == 'FUZZY' and pb['bon'] == 'NORMALISE'
        assert pb['Excellent'] == 'AUCUNE' and pb['Désenfumage'] == 'AUCUNE' and 'Ventilation' not in pb
        assert t['45,5'] is True and t['n/c'] is False and t['peut-être'] is False and t['2019-13-01'] is False and t['01/09/2018'] is True
        assert R['paires'] == 1 and 'Puissance kW' in R['ecarts']
        pg.click('[role=tab]:has-text("Corriger et exporter")')
        pg.click('button:has-text("Appliquer les corrections et vérifier")')
        pg.wait_for_selector('button:has-text("Télécharger le fichier à importer"):not([disabled])', timeout=20000)
        with pg.expect_download() as dl:
            pg.click('button:has-text("Télécharger le fichier à importer")')
        f = tmp_path / 'import.xlsx'; dl.value.save_as(f)
        nav.close()
    assert not journal, journal
    ws = openpyxl.load_workbook(f)['Import_Equipements']
    tetes = [c.value for c in ws[1]]
    lignes = [dict(zip(tetes, r)) for r in ws.iter_rows(min_row=2, values_only=True)]
    assert len(lignes) == 2 and 'Âge' not in tetes and 'Commentaire' not in tetes
    a = lignes[0]
    assert a['Puissance kW'] == 45.5 and a['Sous contrat'] is False and a['Site'] == 'Collège Jean Moulin' and a['État'] == 'Bon'
    assert a['Familles'] == 'Chauffage, Ventilation'


@pytest.mark.parametrize('moteur', ['chromium', 'firefox'])
def test_diagnostic(fictifs, moteur):
    with pw.sync_playwright() as p:
        nav, pg, journal = ouvrir(p, moteur, 'diagnostic-excel.html', 'diagnostic-excel', version('diagnostic-excel'))
        assert 'version ' + version('diagnostic-excel') in pg.text_content('.identite')
        pg.set_input_files('#fichier', str(fictifs / 'ateliers-fictifs.xlsx'))
        pg.wait_for_timeout(800)
        pg.locator('#resultat-analyse button.principal').first.click()
        pg.wait_for_selector('.constat', timeout=30000)
        assert pg.locator('.constat').count() > 0
        assert pg.evaluate('() => window.__xss') is None
        nav.close()
    assert not journal, journal
