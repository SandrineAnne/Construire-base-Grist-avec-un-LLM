# SPDX-License-Identifier: EUPL-1.2
"""Guichet dans un VRAI Grist de test (jamais la production) : ce que le Grist simulé ne peut pas prouver.

- le widget tourne dans le cadre isolé du « Widget Creator » : lecture d'un fichier .xlsx du poste, décompression, écriture ;
- les écritures groupées de l'import sont acceptées par Grist (références, dates, listes de choix) ;
- fichier réimporté : rien à écrire ; nom rattaché à la main appris ; modèle de fichier retenu ;
- saisie d'un doublon écrit autrement refusée ; anomalie levée, datée du jour ; fiche « Voir » ;
- « Imprimer » ouvre la fenêtre d'impression dans le cadre isolé, et la fiche se télécharge si l'instance l'ignore ;
- un dossier entier (sous-dossiers et noms accentués) est lu dans le cadre isolé, classé, importé sans doublon, journalisé.

Sauté sans les variables d'environnement (ne jamais écrire la clé dans un fichier ni la coller dans une conversation) :
  GRIST_URL=http://localhost:8484 GRIST_CLE=<clé API d'un compte de test> python3 -m pytest tests/test_guichet_grist_reel.py -q
L'instance doit accepter le Widget Creator (GRIST_ENABLE_WIDGET_CREATOR=true sur une instance auto-hébergée) et ouvrir une
session sur /login (instance de test sans authentification) ; le document de test est supprimé à la fin.
"""
import datetime
import json
import os
import pathlib
import sys
import urllib.error
import urllib.parse
import urllib.request

import pytest

pw = pytest.importorskip('playwright.sync_api')
BASE, CLE = os.environ.get('GRIST_URL', '').rstrip('/'), os.environ.get('GRIST_CLE')
pytestmark = pytest.mark.skipif(not (BASE and CLE), reason='GRIST_URL et GRIST_CLE absents : test réservé à un Grist de test')
ICI = pathlib.Path(__file__).resolve().parent
RACINE = ICI.parent / 'construire-base-grist'
sys.path.insert(0, str(ICI))


def api(methode, chemin, corps=None):
    req = urllib.request.Request(BASE + chemin, method=methode, data=json.dumps(corps).encode() if corps is not None else None,
                                 headers={'Authorization': 'Bearer ' + CLE, 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            t = r.read().decode()
    except urllib.error.HTTPError as e:
        raise AssertionError(f'{methode} {chemin} → {e.code} {e.read().decode()[:300]}')
    return json.loads(t) if t else None


def lignes(doc, table):
    return [dict(r['fields'], id=r['id']) for r in api('GET', f'/api/docs/{doc}/tables/{table}/records')['records']]


def fermer_visite(pg):
    """Un compte neuf voit la visite d'accueil de Grist : son voile couvre la page et empêche de cliquer dans le widget."""
    croix = pg.locator('.test-onboarding-close')
    try:
        croix.wait_for(timeout=4000)
    except pw.TimeoutError:
        return
    croix.click()
    croix.wait_for(state='detached', timeout=4000)


def jour(a, m, j):
    return int(datetime.datetime(a, m, j, tzinfo=datetime.timezone.utc).timestamp())


def creer_base(doc):
    """La base de l'exemple, réduite aux tables du guichet, avec quelques lignes fictives."""
    col = lambda i, t, **w: {'id': i, 'fields': dict({'type': t, 'label': i}, **w)}
    choix = lambda *v: json.dumps({'choices': list(v)})
    api('POST', f'/api/docs/{doc}/tables', {'tables': [
        {'id': 'Sites', 'columns': [col('Nom', 'Text'), col('Commune', 'Text'), col('Typologie', 'Text'), col('Type_ERP', 'Text'), col('Categorie_ERP', 'Text'),
                                    col('Prochaine_commission', 'Date'), col('Autres_noms', 'Text')]},
        {'id': 'Familles', 'columns': [col('Libelle', 'Text')]},
        {'id': 'Equipements', 'columns': [col('Site', 'Ref:Sites'), col('Famille', 'Ref:Familles'), col('Repere', 'Text'), col('Localisation', 'Text')]},
        {'id': 'Controles', 'columns': [col('Site', 'Ref:Sites'), col('Famille', 'Ref:Familles'), col('Date_visite', 'Date'),
                                        col('Type_intervention', 'Choice', widgetOptions=choix('Maintenance préventive', 'Maintenance corrective', 'Vérification réglementaire')),
                                        col('Rapport', 'Attachments')]},
        {'id': 'Anomalies', 'columns': [col('Site', 'Ref:Sites'), col('Equipement', 'Ref:Equipements'), col('Famille', 'Ref:Familles'),
                                        col('Gravite', 'Choice', widgetOptions=choix('Critique', 'Majeure', 'Mineure')), col('Description', 'Text'), col('Date_constat', 'Date'),
                                        col('Statut', 'Choice', widgetOptions=choix('Ouverte', 'En cours', 'Demandée au mainteneur', 'Levée')), col('Suite', 'Text'), col('Date_levee', 'Date')]},
        {'id': 'Modeles_import', 'columns': [col('Titres', 'Text'), col('Cible', 'Text'), col('Correspondance', 'Text')]},
        {'id': 'Imports', 'columns': [col('Date_import', 'Date'), col('Fichier', 'Text'), col('Dossier', 'Text'), col('Empreinte', 'Text'), col('Bilan', 'Text'), col('Verifie', 'Bool')]}]})
    ajouter = lambda table, ls: api('POST', f'/api/docs/{doc}/tables/{table}/records', {'records': [{'fields': l} for l in ls]})
    ajouter('Sites', [{'Nom': 'Collège Les Tilleuls (démo)', 'Commune': 'Ville-Exemple'}, {'Nom': 'Collège Les Chênes (démo)', 'Commune': 'Bourg-Test'},
                      {'Nom': 'Atelier technique Test (démo)', 'Commune': 'Bourg-Test'}])
    ajouter('Familles', [{'Libelle': 'Portes et portails automatiques'}, {'Libelle': 'Ascenseurs'}, {'Libelle': 'Extincteurs'}, {'Libelle': 'Désenfumage'}])
    ajouter('Equipements', [{'Site': 1, 'Famille': 1, 'Repere': 'PORTAIL-1'}, {'Site': 1, 'Famille': 1, 'Repere': 'PORTAIL-2', 'Localisation': 'Façade avant'}])
    ajouter('Controles', [{'Site': 2, 'Famille': 4, 'Date_visite': jour(2026, 7, 14), 'Type_intervention': 'Maintenance préventive'}])
    ajouter('Anomalies', [{'Site': 1, 'Equipement': 1, 'Famille': 1, 'Gravite': 'Majeure', 'Description': 'Bord palpeur inopérant', 'Date_constat': jour(2026, 9, 21), 'Statut': 'Ouverte'}])
    # la page du guichet : un widget dont le code est enregistré dans le document (« Widget Creator »)
    table = next(t for t in lignes(doc, '_grist_Tables') if t['tableId'] == 'Sites')['id']
    r = api('POST', f'/api/docs/{doc}/apply', [['CreateViewSection', table, 0, 'custom', None, None]])['retValues'][0]
    html = (RACINE / 'assets/widgets-modeles/guichet.html').read_text(encoding='utf-8')
    api('POST', f'/api/docs/{doc}/apply', [['UpdateRecord', '_grist_Views_section', r['sectionRef'],
                                           {'parentKey': 'creator', 'title': 'Guichet unique', 'options': json.dumps({'customView': json.dumps({'access': 'full'}), 'html': html})}]])
    return r['viewRef']


def cadre(pg, selecteur, essais=60):
    for _ in range(essais):
        for f in pg.frames:
            if f is pg.main_frame:
                continue
            try:
                if f.query_selector(selecteur):
                    return f
            except Exception:
                pass
        pg.wait_for_timeout(500)
    raise AssertionError('le guichet ne s\'est pas affiché dans Grist (' + selecteur + ')')


def test_guichet_dans_un_vrai_grist(tmp_path):
    import test_guichet as tg
    fichier = tg.classeur_fictif(tmp_path / 'inventaire-fictif.xlsx')
    ws = api('GET', '/api/orgs/current/workspaces')[0]['id']
    doc = api('POST', f'/api/workspaces/{ws}/docs', {'name': 'Essai guichet (à supprimer)'})
    try:
        vue = creer_base(doc)
        with pw.sync_playwright() as p:
            nav = p.chromium.launch(env=dict(os.environ, LANG='C.UTF-8', LC_ALL='C.UTF-8'))   # noms de fichiers accentués
            pg = nav.new_context(locale='fr-FR').new_page()
            erreurs = []
            pg.on('pageerror', lambda e: erreurs.append(str(e)))
            pg.goto(BASE + '/login', wait_until='networkidle')
            pg.goto(f'{BASE}/o/docs/doc/{doc}/p/{vue}', wait_until='networkidle')
            fermer_visite(pg)
            g = cadre(pg, '.action[data-action="importer"]')
            assert g.inner_text('#pied').strip().endswith('Ctrl+Z'), g.inner_text('#pied')            # aucune table ni colonne absente
            assert g.inner_text('.chiffre[data-aller="suivre"] b') == '1'

            # --- importer un classeur Excel : lu dans le cadre isolé, écrit en une fois
            g.click('.action[data-action="importer"]')
            g.set_input_files('#f-import', str(fichier)); g.wait_for_selector('#imp-ecrire', timeout=20000)
            assert g.input_value('#imp-titres') == '2' and g.input_value('#imp-cible') == 'equipement'
            assert [g.input_value(f'#imp-c{j}') for j in range(5)] == ['Site', 'Repere', 'Famille', 'Localisation', '']
            g.select_option('[data-imp-rat]', '3'); g.wait_for_timeout(300)
            assert '4 ligne(s) à créer' in ' '.join(g.inner_text('#corps').split())
            g.click('#imp-ecrire'); g.wait_for_selector('#statut .msg.ok:has-text("4 ligne(s) créée(s), 1 complétée(s)")', timeout=20000)
            e = lignes(doc, 'Equipements')
            assert len(e) == 6
            ext = [x for x in e if x['Repere'] == 'EXT 10']
            assert len(ext) == 1 and ext[0]['Site'] == 1 and ext[0]['Famille'] == 3 and ext[0]['Localisation'] == 'Hall'
            assert next(x for x in e if x['id'] == 1)['Localisation'] == 'Entrée' and next(x for x in e if x['id'] == 2)['Localisation'] == 'Façade avant'
            assert any(x['Site'] == 3 and x['Repere'] == 'EXT 1' for x in e) and any(x['Site'] == 2 and x['Repere'] == '12' for x in e)
            assert 'Collège du Lac' in lignes(doc, 'Sites')[2]['Autres_noms']
            assert [m['Cible'] for m in lignes(doc, 'Modeles_import')] == ['equipement']

            # --- le même fichier une seconde fois : reconnu, rien à écrire
            g.set_input_files('#f-import', str(fichier)); g.wait_for_selector('#imp-ecrire', timeout=20000)
            texte = ' '.join(g.inner_text('#corps').split())
            assert 'modèle de fichier est reconnu' in texte and 'Rien à écrire' in texte and g.is_disabled('#imp-ecrire')
            # --- seconde feuille : des contrôles datés
            g.select_option('#imp-feuille', '1'); g.wait_for_timeout(300)
            assert g.input_value('#imp-cible') == 'controle'
            g.click('#imp-ecrire'); g.wait_for_selector('#statut .msg.ok:has-text("1 ligne(s) créée(s)")', timeout=20000)
            c = lignes(doc, 'Controles')
            assert len(c) == 2 and c[-1]['Date_visite'] == jour(2026, 11, 20) and c[-1]['Type_intervention'] == 'Maintenance préventive' and c[-1]['Site'] == 1 and c[-1]['Famille'] == 3
            assert len(lignes(doc, 'Equipements')) == 6

            # --- saisie : le même équipement écrit autrement est refusé ; un nouveau est créé
            g.click('#retour'); g.click('.action[data-action="equipement"]')
            g.select_option('#c0', '1'); g.select_option('#c1', '3'); g.fill('#c2', 'ext-10'); g.wait_for_timeout(300)
            assert 'Déjà enregistré' in g.inner_text('#verif') and g.is_disabled('#enregistrer')
            g.fill('#c2', 'EXT 11'); g.wait_for_timeout(300)
            g.click('#enregistrer'); g.wait_for_selector('#statut .msg.ok:has-text("ligne")', timeout=20000)
            assert len([x for x in lignes(doc, 'Equipements') if x['Repere'] == 'EXT 11']) == 1

            # --- suivre : lever l'anomalie, datée du jour
            g.click('#retour'); g.click('.chiffre[data-aller="suivre"]'); g.wait_for_selector('#st-1')
            g.select_option('#s-par', ''); g.wait_for_selector('#st-1')
            g.select_option('#st-1', 'Levée'); g.fill('#su-1', 'Bord palpeur remplacé')
            g.click('#en-1'); g.wait_for_selector('#statut .msg.ok:has-text("ligne 1")', timeout=20000)
            a = lignes(doc, 'Anomalies')[0]
            assert a['Statut'] == 'Levée' and a['Suite'] == 'Bord palpeur remplacé' and a['Date_levee']

            # --- voir : la fiche et ses rubriques
            g.click('#retour'); g.wait_for_selector('.action[data-action="voir"]')
            g.fill('#q', 'tilleul'); g.click('#resultats [data-objet="1"]'); g.wait_for_selector('dl.fiche')
            texte = ' '.join(g.inner_text('#corps').split())
            assert 'Équipements (4)' in texte and 'Contrôles (1)' in texte and 'Anomalies (1)' in texte and 'ouverte(s)' not in texte

            # --- imprimer : la fenêtre d'impression s'ouvre dans le cadre isolé ; si l'instance l'ignorait, la fiche serait téléchargée
            g.evaluate("window.__avant = 0; window.addEventListener('beforeprint', () => { window.__avant++; }); null")
            g.click('[data-imprimer]'); g.wait_for_timeout(2500)
            assert g.evaluate('window.__avant') == 1 and g.locator('[data-telecharger]').count() == 0, 'la fenêtre d\'impression ne s\'est pas ouverte dans ce Grist'
            g.evaluate("window.print = () => {}; null")
            g.click('[data-imprimer]'); g.wait_for_selector('[data-telecharger]', timeout=8000)
            with pg.expect_download(timeout=20000) as d: g.click('[data-telecharger]')
            fiche = tmp_path / 'fiche.html'; d.value.save_as(str(fiche)); html = fiche.read_text(encoding='utf-8')
            assert 'Collège Les Tilleuls (démo)' in html and '<button' not in html and 'window.print' in html

            # --- importer un dossier entier : lu dans le cadre isolé (sous-dossiers et noms accentués compris), classé, importé sans doublon
            import datetime, shutil
            openpyxl = pytest.importorskip('openpyxl')
            racine = tmp_path / 'Service fictif'; (racine / 'Suivi' / '2026').mkdir(parents=True); (racine / 'Archives' / 'élèves (copie)' / 'été').mkdir(parents=True); (racine / 'Divers').mkdir()
            wb = openpyxl.Workbook(); f = wb.active; f.title = 'Passages'
            f.append(['Site', 'Famille', 'Date du contrôle', "Type d'intervention"])
            f.append(['Collège Les Tilleuls (démo)', 'Ascenseurs', datetime.date(2026, 10, 5), 'Maintenance préventive'])
            f.append(['Collège Les Chênes (démo)', 'Extincteurs', datetime.date(2026, 11, 21), 'Vérification réglementaire'])
            wb.save(racine / 'Suivi' / '2026' / 'Contrôles fictifs.xlsx')
            shutil.copyfile(racine / 'Suivi' / '2026' / 'Contrôles fictifs.xlsx', racine / 'Archives' / 'élèves (copie)' / 'été' / 'Contrôles (élèves).xlsx')
            wb = openpyxl.Workbook(); wb.active.append(['Bâtiment concerné', 'Code', 'Genre']); wb.active.append(['Atelier', 'X1', 'Divers']); wb.save(racine / 'Divers' / 'forme inconnue.xlsx')
            (racine / 'Divers' / 'ancien.xls').write_bytes(bytes([0xd0, 0xcf, 0x11, 0xe0])); (racine / 'Divers' / 'rapport.pdf').write_bytes(b'%PDF fictif')
            g.click('#retour'); g.click('.action[data-action="dossier"]')
            g.set_input_files('#f-dossier', str(racine)); g.wait_for_selector('#dos-bilan', timeout=30000)
            etats = sorted(g.evaluate('DOS.fichiers.map((x) => x.etat)'))
            assert etats == ['ancien', 'copie', 'inconnu', 'pret'], etats
            assert g.evaluate("DOS.fichiers.filter((x) => x.nom.indexOf('élèves') >= 0 && x.taille > 0 && x.chemin.indexOf('été') > 0).length") == 1
            g.dblclick('#dos-importer'); g.wait_for_selector('#dos-fait', timeout=30000)
            c = lignes(doc, 'Controles')
            assert len(c) == 4 and any(x['Site'] == 1 and x['Famille'] == 2 and x['Date_visite'] == jour(2026, 10, 5) for x in c) and any(x['Site'] == 2 and x['Famille'] == 3 and x['Type_intervention'] == 'Vérification réglementaire' for x in c)
            j = lignes(doc, 'Imports')
            assert len(j) == 1 and j[0]['Fichier'] in ('Contrôles fictifs.xlsx', 'Contrôles (élèves).xlsx') and j[0]['Empreinte'] and j[0]['Dossier'].startswith('Service fictif/') and not j[0]['Verifie']   # deux fichiers identiques : un seul importé
            g.click('[data-dos="autre"]'); g.set_input_files('#f-dossier', str(racine)); g.wait_for_selector('#dos-bilan', timeout=30000)
            assert sorted(g.evaluate('DOS.fichiers.map((x) => x.etat)')) == ['ancien', 'copie', 'deja', 'inconnu'] and len(lignes(doc, 'Controles')) == 4
            nav.close()
        assert not erreurs, erreurs
    finally:
        api('DELETE', f'/api/docs/{doc["id"] if isinstance(doc, dict) else doc}')
