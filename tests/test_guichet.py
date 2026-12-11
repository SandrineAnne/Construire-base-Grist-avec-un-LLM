# SPDX-License-Identifier: EUPL-1.2
"""Guichet (assets/widgets-modeles/guichet.html) : aucune saisie ne crée de doublon.

Grist simulé de scripts/tester_widget.py (applyUserActions modifie vraiment les tables simulées), sur les données fictives.
- même équipement écrit autrement (« P 12 » puis « p-12 », « portail 1 » face à « PORTAIL-1 ») : refusé ;
- double clic sur « Enregistrer » : une seule ligne ;
- un collègue enregistre la même chose au même instant : les deux lignes sont réunies, la plus ancienne reste ;
- contrôle à la même date : refusé ; à 10 jours près, ou avec un rapport du même nom : confirmation exigée ;
- anomalie identique (casse, accents) : refusée ; texte très proche : confirmation ; famille déduite de l'équipement ;
- site existant écrit autrement : refusé ;
- colonnes ou tables absentes de la base : ignorées et signalées.
- accueil pensé pour un nouvel arrivant : encadré replié, situations qui mènent à l'action, recherche, chiffres du jour ;
- « Voir » : fiche d'identité, rubriques, action ouverte avec l'objet déjà choisi ;
- retour toujours possible (bouton, Échap), avec confirmation si une saisie n'est pas enregistrée ;
- suivre : lever une anomalie, sans écraser ce qu'un collègue vient de changer ;
- importer un tableur (Excel .xlsx lu sans bibliothèque, CSV, cellules collées) : ligne des titres et colonnes retrouvées,
  noms écrits autrement reconnus, doublons du fichier réunis, fichier réimporté = rien à écrire, valeurs saisies jamais
  remplacées, nom rattaché à la main appris, modèle de fichier retenu puis oublié, import simultané d'un collègue réuni.

Lancer : python3 -m pytest tests/test_guichet.py -q  (nécessite playwright)
"""
import json
import pathlib
import sys

import pytest

pw = pytest.importorskip('playwright.sync_api')
RACINE = pathlib.Path(__file__).resolve().parent.parent / 'construire-base-grist'
sys.path.insert(0, str(RACINE / 'scripts'))
import tester_widget  # noqa: E402

PDF = RACINE / 'assets/exemples/rapport-fictif-portes.pdf'
OK = '#statut .msg.ok:has-text("ligne")'


def donnees():
    T = json.loads((RACINE / 'assets/exemples/donnees-test-fictives.json').read_text(encoding='utf-8'))
    T['_grist_Attachments'] = {'id': [7], 'fileName': [PDF.name], 'fileSize': [PDF.stat().st_size]}
    return T


def page_widget(tmp_path, T):
    simu = ('<script>window.T=' + json.dumps(T, ensure_ascii=False) + ';window.CREES=[];window.SUPPRIMES=[];window.APPELS=0;window.COLLEGUE=null;'
            + tester_widget.ACTIONS_SIMULEES +
            'try{localStorage.setItem("guichet-unique-pem-vu","1")}catch(e){};window.grist={ready(){},onRecord(){},onRecords(){},setCursorPos(){},'
            'docApi:{fetchTable:async(n)=>{if(!T[n])throw new Error("table inconnue "+n);return JSON.parse(JSON.stringify(T[n]))},'
            'applyUserActions:async(a)=>{APPELS++;await new Promise((r)=>setTimeout(r,250));'
            'if(window.COLLEGUE){const c=window.COLLEGUE;window.COLLEGUE=null;await appliquerActions(c);}return appliquerActions(a)},'
            'getAccessToken:async()=>({token:"x",baseUrl:"https://grist.simule/api/docs/d"})},getTable:()=>({})};</script>')
    html = (RACINE / 'assets/widgets-modeles/guichet.html').read_text(encoding='utf-8')
    f = tmp_path / 'guichet.html'
    f.write_text('<meta charset="utf-8">\n' + html.replace('<script src="grist-plugin-api.js"></script>', simu), encoding='utf-8')
    return f.as_uri()


def retour(pg):
    """Retour au guichet ; une saisie non enregistrée demande confirmation."""
    pg.click('#retour')
    if pg.locator('[data-quitter="oui"]').count():
        pg.click('[data-quitter="oui"]')
    pg.wait_for_selector('.action[data-action]')


def ouvrir_page(p, moteur, tmp_path, T):
    nav = getattr(p, moteur).launch()
    pg = nav.new_context(ignore_https_errors=True).new_page()
    erreurs = []
    pg.on('pageerror', lambda e: erreurs.append(str(e)))
    pg.route('https://grist.simule/**', lambda r: r.fulfill(status=200, body='[42]', headers={'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'}))
    pg.goto(page_widget(tmp_path, T))
    pg.wait_for_selector('.action[data-action="equipement"]')
    return nav, pg, erreurs


def lignes(pg, table, cond):
    return pg.evaluate(f"""(() => {{ const t = T[{json.dumps(table)}]; return t.id.map((id, i) => {{ const o = {{ id }};
      Object.keys(t).forEach((c) => {{ o[c] = t[c][i]; }}); return o; }}).filter((x) => {cond}); }})()""")


def cle(js):
    return f"String({js} || '').toUpperCase().replace(/[^A-Z0-9]/g, '')"


def moteurs():
    with pw.sync_playwright() as p:
        ok = []
        for n in ('chromium', 'firefox', 'webkit'):
            try:
                getattr(p, n).launch().close(); ok.append(n)
            except Exception:
                pass
    return ok or ['chromium']


@pytest.mark.parametrize('moteur', moteurs())
def test_guichet_sans_doublon(tmp_path, moteur):
    with pw.sync_playwright() as p:
        nav = getattr(p, moteur).launch()
        pg = nav.new_context(ignore_https_errors=True).new_page()
        erreurs = []
        pg.on('pageerror', lambda e: erreurs.append(str(e)))
        pg.route('https://grist.simule/**', lambda r: r.fulfill(status=200, body='[42]', headers={'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'}))
        pg.goto(page_widget(tmp_path, donnees()))
        pg.wait_for_selector('[data-action="equipement"]')

        # --- équipement : création, puis le même écrit autrement
        pg.click('[data-action="equipement"]')
        pg.select_option('#c0', '1'); pg.select_option('#c1', '1'); pg.fill('#c2', 'P 12')
        pg.click('#enregistrer'); pg.wait_for_selector(OK)
        assert len(lignes(pg, 'Equipements', f"x.Site === 1 && {cle('x.Repere')} === 'P12'")) == 1
        assert pg.input_value('#c0') == '1'                                   # le site reste choisi
        for autre in ('p-12', 'portail 1'):
            pg.fill('#c2', autre); pg.wait_for_timeout(150)
            assert 'Déjà enregistré' in pg.inner_text('#verif'), autre
            assert pg.is_disabled('#enregistrer')

        # --- double clic : une seule ligne
        pg.fill('#c2', 'EXT 99'); pg.wait_for_timeout(100)
        pg.dblclick('#enregistrer')
        pg.wait_for_function('APPELS >= 2'); pg.wait_for_timeout(900)
        assert len(lignes(pg, 'Equipements', f"{cle('x.Repere')} === 'EXT99'")) == 1

        # --- un collègue enregistre le même équipement au même instant
        pg.evaluate("window.COLLEGUE = [['AddRecord', 'Equipements', null, { Site: 1, Famille: 1, Repere: 'BAES 7' }]]")
        pg.fill('#c2', 'Baes-7'); pg.fill('#c3', 'Hall'); pg.wait_for_timeout(100)
        pg.click('#enregistrer'); pg.wait_for_selector('#statut:has-text("réunies")', timeout=10000)
        restant = lignes(pg, 'Equipements', f"x.Site === 1 && {cle('x.Repere')} === 'BAES7'")
        assert len(restant) == 1 and restant[0]['Repere'] == 'BAES 7' and restant[0]['Localisation'] == 'Hall'

        # --- contrôle : même date refusée, 10 jours plus tard et rapport du même nom : confirmation
        retour(pg); pg.click('[data-action="controle"]')
        pg.select_option('#c0', '1'); pg.select_option('#c1', '1')
        pg.fill('#c2', '2026-09-02'); pg.dispatch_event('#c2', 'change'); pg.wait_for_timeout(150)
        assert 'Déjà enregistré' in pg.inner_text('#verif')
        pg.fill('#c2', '2026-09-12'); pg.dispatch_event('#c2', 'change')
        pg.set_input_files('#c4', str(PDF)); pg.wait_for_timeout(200)
        texte = pg.inner_text('#verif')
        assert 'quelques jours près' in texte and 'déjà dans la base' in texte
        assert pg.is_disabled('#enregistrer')
        pg.check('#confirme'); assert not pg.is_disabled('#enregistrer')
        avant = len(lignes(pg, 'Controles', 'true'))
        pg.click('#enregistrer'); pg.wait_for_selector(OK)
        nouveau = lignes(pg, 'Controles', 'true')
        assert len(nouveau) == avant + 1 and nouveau[-1]['Rapport'] == ['L', 42]

        # --- anomalie : famille déduite, identique refusée, très proche à confirmer
        retour(pg); pg.click('[data-action="anomalie"]')
        pg.select_option('#c0', '1'); pg.wait_for_timeout(100)
        repères = pg.eval_on_selector_all('#c1 option', 'os => os.map((o) => o.textContent)')
        assert 'P1' not in repères and 'PORTAIL-1' in repères               # seulement les équipements du site choisi
        pg.select_option('#c1', '4'); pg.select_option('#c2', 'Majeure'); pg.fill('#c3', 'Bord palpeur inopérant côté rue')
        pg.click('#enregistrer'); pg.wait_for_selector(OK)
        a = lignes(pg, 'Anomalies', 'x.Equipement === 4')
        assert len(a) == 1 and a[0]['Famille'] == 1 and a[0]['Statut'] == 'Ouverte'
        pg.select_option('#c1', '4'); pg.select_option('#c2', 'Majeure')
        pg.fill('#c3', 'bord palpeur INOPERANT cote rue'); pg.wait_for_timeout(150)
        assert 'Déjà enregistré' in pg.inner_text('#verif')
        pg.fill('#c3', 'Le bord palpeur est inopérant côté rue'); pg.wait_for_timeout(150)
        assert 'très proche' in pg.inner_text('#verif') and pg.is_disabled('#enregistrer')

        # --- site existant écrit autrement
        retour(pg); pg.click('[data-action="site"]')
        pg.fill('#c0', 'college les tilleuls (DEMO)'); pg.fill('#c1', 'ville exemple'); pg.wait_for_timeout(150)
        assert 'Déjà enregistré' in pg.inner_text('#verif')
        nav.close()
    assert not erreurs, erreurs


def test_colonnes_absentes_signalees(tmp_path):
    T = donnees()
    del T['Equipements']['Localisation']
    del T['Controles']
    with pw.sync_playwright() as p:
        nav = p.chromium.launch()
        pg = nav.new_page()
        pg.goto(page_widget(tmp_path, T))
        pg.wait_for_selector('[data-action="equipement"]')
        pied = pg.inner_text('#pied')
        assert 'Equipements.Localisation' in pied and 'table Controles' in pied
        assert pg.locator('[data-action="controle"]').count() == 0
        pg.click('[data-action="equipement"]')
        assert pg.locator('#c3').count() == 0                             # le champ absent n'est pas proposé
        nav.close()


# ---------------------------------------------------------------------------------------------------
# Guichet complet : nouvel arrivant, « Voir », retour, suivre, importer un tableur
# ---------------------------------------------------------------------------------------------------
def donnees_completes():
    """Données fictives, plus les colonnes et la table facultatives du modèle (date de levée, autres noms, modèles d'import)."""
    T = donnees()
    T['Anomalies']['Date_levee'] = [None] * len(T['Anomalies']['id'])
    T['Sites']['Autres_noms'] = [''] * len(T['Sites']['id'])
    T['Equipements']['Localisation'][3] = ''                     # PORTAIL-1 du site 1 : emplacement à compléter par l'import
    T['Modeles_import'] = {'id': [], 'Titres': [], 'Cible': [], 'Correspondance': []}
    return T


def secondes(a, m, j):
    import datetime
    return int(datetime.datetime(a, m, j, tzinfo=datetime.timezone.utc).timestamp())


def classeur_fictif(chemin):
    """Un classeur comme en tiennent les services : un titre au-dessus du tableau, des noms écrits à la main, deux feuilles."""
    import datetime
    openpyxl = pytest.importorskip('openpyxl')
    wb = openpyxl.Workbook()
    f = wb.active; f.title = 'Équipements'
    f.append(['Inventaire des équipements — export fictif'])
    f.append([])
    f.append(['Établissement', 'N° étiquette', 'Type', 'Emplacement', 'Observations'])
    f.append(['COLLEGE LES TILLEULS (demo)', 'EXT 10', 'Extincteurs', 'Hall', 'RAS'])
    f.append(['Collège Les Tilleuls (démo)', 'ext-10', 'extincteurs', None, None])                    # deux fois dans le fichier
    f.append(['Collège Les Tilleuls (démo)', 'portail 1', 'Portes et portails automatiques', 'Entrée', None])   # déjà dans la base
    f.append(['Collège Les Chênes (démo)', 'ASC 2', 'ascenseurs', 'Bâtiment B', None])
    f.append(['Collège du Lac', 'EXT 1', 'Extincteurs', None, None])                                   # nom inconnu : à rattacher
    f.append(['Collège Les Chênes (démo)', None, 'Extincteurs', None, None])                           # repère manquant : écartée
    f.append(['Collège Les Chênes (démo)', 12, 'Extincteurs', None, None])                             # repère saisi comme un nombre
    g = wb.create_sheet('Passages')
    g.append(['Site', 'Prestation', 'Date de passage', 'Nature'])
    g.append(['Collège Les Tilleuls (démo)', 'Extincteurs', datetime.date(2026, 11, 20), 'maintenance préventive'])
    g.append(['Collège Les Tilleuls (démo)', 'Extincteurs', '20/11/2026', None])                       # même contrôle, date en texte
    g.append(['Collège Les Chênes (démo)', 'Désenfumage', datetime.datetime(2026, 7, 14, 9, 30), 'Dépannage'])  # déjà dans la base
    wb.save(chemin)
    return chemin


@pytest.mark.parametrize('moteur', moteurs())
def test_nouvel_arrivant_voir_et_retour(tmp_path, moteur):
    with pw.sync_playwright() as p:
        nav, pg, erreurs = ouvrir_page(p, moteur, tmp_path, donnees_completes())
        # --- l'encadré du nouvel arrivant est replié ; une situation du métier mène à l'action
        assert pg.evaluate("document.querySelector('#debut').open") is False
        pg.click('#debut summary')
        assert 'Les mots du service' in pg.inner_text('#debut')
        pg.click('#debut [data-aller="anomalie"]'); pg.wait_for_selector('#enregistrer')
        assert 'Signaler une anomalie' in pg.inner_text('#titre-action') and 'Décrivez le défaut' in pg.inner_text('.intro')
        pg.keyboard.press('Escape'); pg.wait_for_selector('.action[data-action="voir"]')            # rien de saisi : retour direct
        # --- chiffres du jour et recherche (sans accent, par un mot du métier)
        assert pg.inner_text('.chiffre[data-aller="suivre"] b') == '3'
        pg.fill('#q', 'tilleul'); pg.wait_for_selector('#resultats [data-objet="1"]')
        pg.fill('#q', 'panne'); pg.wait_for_selector('#resultats [data-aller="anomalie"]')
        pg.fill('#q', 'chenes'); pg.click('#resultats [data-objet="2"]')
        # --- « Voir » : fiche d'identité et rubriques
        pg.wait_for_selector('dl.fiche')
        texte = pg.inner_text('#corps')
        assert 'Collège Les Chênes' in texte and 'Bourg-Test' in texte and 'Équipements (3)' in texte and 'Contrôles (3)' in texte
        assert '1 anomalie(s) ouverte(s)' in ' '.join(texte.split())
        # --- depuis une rubrique, l'action s'ouvre avec le site déjà choisi
        pg.click('details.rubrique:has-text("Anomalies") [data-aller="anomalie"]'); pg.wait_for_selector('#enregistrer')
        assert pg.input_value('#c0') == '2'
        # --- saisie non enregistrée : Échap demande confirmation, on peut continuer ou quitter
        pg.fill('#c3', 'Fuite sur le vérin'); pg.keyboard.press('Escape')
        pg.click('[data-quitter="non"]')
        assert pg.input_value('#c3') == 'Fuite sur le vérin'
        pg.click('[data-retour]'); pg.click('[data-quitter="oui"]'); pg.wait_for_selector('.action[data-action="voir"]')
        assert len(lignes(pg, 'Anomalies', 'true')) == 4                                             # rien n'a été écrit
        # --- le site de travail est gardé ; on peut en changer en parcourant
        pg.click('.action[data-action="voir"]'); pg.wait_for_selector('dl.fiche')
        assert 'Chênes' in pg.inner_text('.travail')
        pg.click('[data-changer]'); pg.fill('#q-voir', 'village'); pg.wait_for_timeout(100)
        assert pg.locator('#liste-voir [data-objet]').count() == 2
        nav.close()
    assert not erreurs, erreurs


@pytest.mark.parametrize('moteur', moteurs())
def test_suivre_lever_une_anomalie(tmp_path, moteur):
    with pw.sync_playwright() as p:
        nav, pg, erreurs = ouvrir_page(p, moteur, tmp_path, donnees_completes())
        pg.click('.chiffre[data-aller="suivre"]'); pg.wait_for_selector('#st-2')
        assert pg.locator('[data-suivre]').count() == 3 and pg.locator('#st-3').count() == 0        # l'anomalie levée n'est plus proposée
        assert pg.is_disabled('#en-2')
        pg.select_option('#st-2', 'Levée'); pg.fill('#su-2', 'Moteur remplacé')
        pg.click('#en-2'); pg.wait_for_selector('#statut .msg.ok:has-text("ligne 2")')
        a = lignes(pg, 'Anomalies', 'x.id === 2')[0]
        assert a['Statut'] == 'Levée' and a['Suite'] == 'Moteur remplacé' and a['Date_levee']
        assert pg.locator('#st-2').count() == 0
        # --- un collègue modifie la ligne pendant que je la prépare : rien n'est écrasé, la ligne est remontrée à jour
        pg.select_option('#st-1', 'Levée')
        pg.evaluate("T.Anomalies.Suite[0] = 'Devis demandé'")
        appels = pg.evaluate('APPELS')
        pg.click('#en-1'); pg.wait_for_selector('#statut .msg.att:has-text("collègue")')
        a = lignes(pg, 'Anomalies', 'x.id === 1')[0]
        assert pg.evaluate('APPELS') == appels and a['Statut'] == 'Demandée au mainteneur' and a['Suite'] == 'Devis demandé'
        assert pg.input_value('#su-1') == 'Devis demandé'
        # --- le brouillon d'une autre ligne n'est pas perdu quand on en enregistre une
        pg.fill('#su-4', 'À voir avec le mainteneur'); pg.select_option('#st-1', 'En cours')
        pg.click('#en-1'); pg.wait_for_selector('#statut .msg.ok:has-text("ligne 1")')
        assert pg.input_value('#su-4') == 'À voir avec le mainteneur' and not pg.is_disabled('#en-4')
        assert lignes(pg, 'Anomalies', 'x.id === 1')[0]['Statut'] == 'En cours'
        retour(pg)                                                                                   # brouillon en cours : confirmation
        assert pg.inner_text('.chiffre[data-aller="suivre"] b') == '2'
        assert lignes(pg, 'Anomalies', 'x.id === 4')[0]['Suite'] == ''
        nav.close()
    assert not erreurs, erreurs


@pytest.mark.parametrize('moteur', moteurs())
def test_importer_un_classeur_excel(tmp_path, moteur):
    fichier = classeur_fictif(tmp_path / 'inventaire-fictif.xlsx')
    with pw.sync_playwright() as p:
        nav, pg, erreurs = ouvrir_page(p, moteur, tmp_path, donnees_completes())
        pg.click('.action[data-action="importer"]')
        pg.set_input_files('#f-import', str(fichier)); pg.wait_for_selector('#imp-ecrire')
        # --- ligne des titres sous le titre du tableau, nature des lignes et colonnes retrouvées
        assert pg.input_value('#imp-titres') == '2' and pg.input_value('#imp-cible') == 'equipement'
        assert [pg.input_value(f'#imp-c{j}') for j in range(5)] == ['Site', 'Repere', 'Famille', 'Localisation', '']
        plan = ' '.join(pg.inner_text('#corps').split())
        for attendu in ('3 ligne(s) à créer', '1 ligne(s) déjà dans la base, à compléter', '1 ligne(s) en double dans le fichier', '2 ligne(s) écartée(s)', 'non reprise(s) : Observations'):
            assert attendu in plan, attendu
        # --- un nom inconnu se rattache à la main
        assert 'Collège du Lac' in pg.inner_text('#corps')
        pg.select_option('[data-imp-rat]', '6'); pg.wait_for_timeout(150)
        assert '4 ligne(s) à créer' in ' '.join(pg.inner_text('#corps').split())
        # --- une seule écriture, même en double-cliquant
        appels = pg.evaluate('APPELS')
        pg.dblclick('#imp-ecrire'); pg.wait_for_selector('#statut .msg.ok:has-text("enregistré")', timeout=10000); pg.wait_for_timeout(600)
        assert pg.evaluate('APPELS') == appels + 1
        assert '4 ligne(s) créée(s), 1 complétée(s)' in pg.inner_text('#statut')
        e = lignes(pg, 'Equipements', f"x.Site === 1 && {cle('x.Repere')} === 'EXT10'")
        assert len(e) == 1 and e[0]['Famille'] == 3 and e[0]['Localisation'] == 'Hall'
        assert lignes(pg, 'Equipements', 'x.id === 4')[0]['Localisation'] == 'Entrée'                # case vide complétée
        assert lignes(pg, 'Equipements', 'x.id === 5')[0]['Localisation'] == 'Façade avant'          # valeur saisie jamais remplacée
        assert len(lignes(pg, 'Equipements', "x.Site === 6 && x.Repere === 'EXT 1'")) == 1
        assert len(lignes(pg, 'Equipements', "x.Site === 2 && x.Repere === '12'")) == 1
        assert 'Collège du Lac' in lignes(pg, 'Sites', 'x.id === 6')[0]['Autres_noms']               # le rattachement est appris
        assert [m['Cible'] for m in lignes(pg, 'Modeles_import', 'true')] == ['equipement']          # le modèle de fichier est retenu
        total = len(lignes(pg, 'Equipements', 'true'))
        # --- le même fichier une seconde fois : reconnu, rien à écrire, plus rien à rattacher
        pg.set_input_files('#f-import', str(fichier)); pg.wait_for_selector('#imp-ecrire')
        texte = ' '.join(pg.inner_text('#corps').split())
        assert 'modèle de fichier est reconnu' in texte and 'Rien à écrire' in texte and 'À rattacher' not in texte
        assert pg.is_disabled('#imp-ecrire') and len(lignes(pg, 'Equipements', 'true')) == total
        # --- seconde feuille : des contrôles, avec de vraies dates
        pg.select_option('#imp-feuille', '1'); pg.wait_for_timeout(150)
        assert pg.input_value('#imp-cible') == 'controle'
        assert [pg.input_value(f'#imp-c{j}') for j in range(4)] == ['Site', 'Famille', 'Date_visite', 'Type_intervention']
        texte = ' '.join(pg.inner_text('#corps').split())
        for attendu in ('1 ligne(s) à créer', '1 ligne(s) déjà dans la base : rien à écrire', '1 ligne(s) en double dans le fichier', '1 valeur(s) hors des listes de choix'):
            assert attendu in texte, attendu
        avant = len(lignes(pg, 'Controles', 'true'))
        pg.click('#imp-ecrire'); pg.wait_for_selector('#statut .msg.ok:has-text("1 ligne(s) créée(s)")')
        c = lignes(pg, 'Controles', 'true')
        assert len(c) == avant + 1 and c[-1]['Date_visite'] == secondes(2026, 11, 20) and c[-1]['Type_intervention'] == 'Maintenance préventive'
        assert c[-1]['Site'] == 1 and c[-1]['Famille'] == 3
        # --- oublier un modèle retenu
        pg.set_input_files('#f-import', str(fichier)); pg.wait_for_selector('[data-imp="oublier"]')
        pg.click('[data-imp="oublier"]'); pg.wait_for_selector('#statut:has-text("Modèle oublié")')
        assert [m['Cible'] for m in lignes(pg, 'Modeles_import', 'true')] == ['controle']
        nav.close()
    assert not erreurs, erreurs


@pytest.mark.parametrize('moteur', moteurs())
def test_importer_csv_et_cellules_collees(tmp_path, moteur):
    csv = tmp_path / 'anomalies-fictives.csv'                                                        # comme l'enregistre Excel en français
    csv.write_bytes(('Bâtiment;Défaut;Priorité;Signalé le;Suivi par\r\n'
                     'Collège Les Chênes (démo);Fuite au plafond du préau;majeure;03/11/2026;équipe technique\r\n'
                     'Collège Les Chênes (démo);"Vitre fêlée ; salle 12";Mineure;bientôt;\r\n').encode('cp1252'))
    with pw.sync_playwright() as p:
        nav, pg, erreurs = ouvrir_page(p, moteur, tmp_path, donnees_completes())
        pg.click('.action[data-action="importer"]')
        pg.set_input_files('#f-import', str(csv)); pg.wait_for_selector('#imp-ecrire')
        assert pg.input_value('#imp-cible') == 'anomalie'
        assert [pg.input_value(f'#imp-c{j}') for j in range(5)] == ['Site', 'Description', 'Gravite', 'Date_constat', '*']
        pg.click('#imp-ecrire'); pg.wait_for_selector('#statut .msg.ok:has-text("2 ligne(s) créée(s)")')
        a = lignes(pg, 'Anomalies', 'x.Site === 2 && x.id > 4')
        assert [x['Description'] for x in a] == ['Fuite au plafond du préau', 'Vitre fêlée ; salle 12']       # accents et guillemets lus
        assert a[0]['Gravite'] == 'Majeure' and a[0]['Date_constat'] == secondes(2026, 11, 3) and a[0]['Statut'] == 'Ouverte'
        assert a[0]['Suite'] == 'Suivi par : équipe technique'                                       # colonne sans équivalent : gardée en commentaire
        assert a[1]['Suite'] == 'Signalé le : bientôt' and not a[1]['Date_constat']                  # date illisible : gardée, pas inventée
        # --- cellules collées, sans colonne « site » : la même valeur pour tout le fichier
        pg.fill('#coller', 'Repère\tEmplacement\nBAES 20\tCouloir\nbaes-20\t\nBAES 21\tEscalier\n'); pg.click('#imp-coller'); pg.wait_for_selector('#imp-ecrire')
        assert pg.input_value('#imp-cible') == 'equipement' and pg.is_disabled('#imp-ecrire')        # site et famille manquent
        pg.select_option('[data-imp-fixe="Site"]', '5'); pg.wait_for_timeout(100)
        pg.select_option('[data-imp-fixe="Famille"]', '4'); pg.wait_for_timeout(100)
        assert '2 ligne(s) à créer' in ' '.join(pg.inner_text('#corps').split())
        # --- un collègue enregistre l'un des deux équipements au même instant : réunis, la plus ancienne reste
        pg.evaluate("window.COLLEGUE = [['AddRecord', 'Equipements', null, { Site: 5, Famille: 4, Repere: 'baes 21' }]]")
        pg.click('#imp-ecrire'); pg.wait_for_selector('#statut .msg.ok:has-text("collègue")', timeout=10000)
        e = lignes(pg, 'Equipements', f"x.Site === 5 && {cle('x.Repere')} === 'BAES21'")
        assert len(e) == 1 and e[0]['Repere'] == 'baes 21' and e[0]['Localisation'] == 'Escalier'
        assert len(lignes(pg, 'Equipements', f"x.Site === 5 && {cle('x.Repere')} === 'BAES20'")) == 1
        # --- un ancien fichier .xls n'est pas lu de travers : il est refusé avec la marche à suivre
        xls = tmp_path / 'ancien.xls'; xls.write_bytes(bytes([0xD0, 0xCF, 0x11, 0xE0]) + b'\0' * 600)
        pg.set_input_files('#f-import', str(xls)); pg.wait_for_selector('#statut .msg.ko:has-text(".xlsx")')
        nav.close()
    assert not erreurs, erreurs


def test_dates_des_tableurs(tmp_path):
    with pw.sync_playwright() as p:
        nav, pg, erreurs = ouvrir_page(p, 'chromium', tmp_path, donnees_completes())
        attendu = secondes(2026, 3, 12)
        for ecrit in ("'12/03/2026'", "'12/03/26'", "'12.03.2026'", "'2026-03-12'", "'2026-03-12 00:00:00'", "'12 mars 2026'", "new Date(Date.UTC(2026, 2, 12, 15, 0))", '46093'):
            assert pg.evaluate(f'versDate({ecrit})') == attendu, ecrit
        assert pg.evaluate("versDate('1er août 2026')") == secondes(2026, 8, 1)
        for illisible in ("'bientôt'", "'31/02/2026'", "''", 'null', '12'):
            assert pg.evaluate(f'versDate({illisible})') is None, illisible
        nav.close()
    assert not erreurs, erreurs


@pytest.mark.parametrize('moteur', moteurs())
def test_importer_toutes_les_feuilles_d_un_classeur(tmp_path, moteur):
    """Un classeur « un onglet par famille » : les feuilles aux mêmes titres s'importent d'un coup, le nom de l'onglet donne la famille."""
    openpyxl = pytest.importorskip('openpyxl')
    wb = openpyxl.Workbook()
    f = wb.active; f.title = 'Extincteurs'
    f.append(['Site', 'Repère', 'Emplacement']); f.append(['Collège Les Chênes (démo)', 'EXT 30', 'Préau']); f.append(['Collège Les Chênes (démo)', 'EXT 31', 'Cuisine'])
    g = wb.create_sheet('ascenseurs')
    g.append(['Relevé fictif']); g.append(['Site', 'Repère', 'Emplacement']); g.append(['Collège Les Chênes (démo)', 'ASC 9', 'Aile nord'])
    h = wb.create_sheet('Notes'); h.append(['Penser à vérifier', 'les plans'])
    k = wb.create_sheet('Vide')                                                                        # feuille vide : ignorée
    assert k is not None
    wb.save(tmp_path / 'par-famille-fictif.xlsx')
    with pw.sync_playwright() as p:
        nav, pg, erreurs = ouvrir_page(p, moteur, tmp_path, donnees_completes())
        pg.click('.action[data-action="importer"]')
        pg.set_input_files('#f-import', str(tmp_path / 'par-famille-fictif.xlsx')); pg.wait_for_selector('#imp-ecrire')
        assert pg.locator('#imp-feuille option').count() == 3 and pg.is_checked('#imp-toutes')
        assert '3 ligne(s) lue(s) dans 2 feuilles' in ' '.join(pg.inner_text('#corps').split())
        assert pg.is_disabled('#imp-ecrire')                                                          # la famille manque encore
        pg.select_option('[data-imp-fixe="Famille"]', '@'); pg.wait_for_timeout(150)
        assert '3 ligne(s) à créer' in ' '.join(pg.inner_text('#corps').split())
        pg.uncheck('#imp-toutes'); pg.wait_for_timeout(150)
        assert '2 ligne(s) à créer' in ' '.join(pg.inner_text('#corps').split())
        pg.check('#imp-toutes'); pg.wait_for_timeout(150)
        pg.click('#imp-ecrire'); pg.wait_for_selector('#statut .msg.ok:has-text("3 ligne(s) créée(s)")')
        assert [e['Famille'] for e in lignes(pg, 'Equipements', "x.Site === 2 && ['EXT 30', 'EXT 31', 'ASC 9'].includes(x.Repere)")] == [3, 3, 2]
        nav.close()
    assert not erreurs, erreurs


def test_tableur_tres_long_jamais_coupe_en_silence(tmp_path):
    with pw.sync_playwright() as p:
        nav, pg, erreurs = ouvrir_page(p, 'chromium', tmp_path, donnees_completes())
        pg.click('.action[data-action="importer"]')
        limite = pg.evaluate('MAX_LIGNES')
        texte = 'Site\tRepère\tFamille\n' + ''.join(f'Collège Les Chênes (démo)\tLONG-{i}\tExtincteurs\n' for i in range(limite + 10))
        pg.evaluate("(t) => { document.querySelector('#coller').value = t; }", texte)
        pg.click('#imp-coller'); pg.wait_for_selector('#imp-ecrire', timeout=60000)
        corps = ' '.join(pg.inner_text('#corps').split())
        assert 'Tableur très long' in corps and f'{limite - 1} ligne(s) à créer' in corps
        assert pg.evaluate('(() => { const t = performance.now(); planImport(); return performance.now() - t; })()') < 3000
        nav.close()
    assert not erreurs, erreurs


# ---------------------------------------------------------------------------------------------------
# Importer un dossier entier : des tableurs rangés partout, sur plusieurs niveaux (le cas le plus défavorable)
# ---------------------------------------------------------------------------------------------------
def donnees_dossier():
    T = donnees_completes()
    T['Imports'] = {'id': [], 'Date_import': [], 'Fichier': [], 'Dossier': [], 'Empreinte': [], 'Bilan': [], 'Verifie': []}
    return T


def dossier_fictif(racine):
    """Un dossier de service comme on en trouve : deux versions du même suivi, une copie rangée ailleurs, un classeur à deux feuilles
    dont une seule est sûre, des tableaux d'une forme inconnue, un fichier par site (le nom du fichier porte le site), un export CSV,
    un ancien .xls, un classeur protégé, un fichier abîmé, un fichier vide, des fichiers de travail, des PDF et des images."""
    import datetime, os, shutil, time
    openpyxl = pytest.importorskip('openpyxl')
    jour = 86400; t0 = time.time() - 3600

    def classeur(rel, feuilles, age):
        f = racine / rel; f.parent.mkdir(parents=True, exist_ok=True)
        wb = openpyxl.Workbook(); wb.remove(wb.active)
        for nom, lignes_ in feuilles:
            ws = wb.create_sheet(nom)
            for l in lignes_: ws.append(l)
        wb.save(f); os.utime(f, (t0 - age * jour, t0 - age * jour)); return f

    def brut(rel, octets, age=5):
        f = racine / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(octets); os.utime(f, (t0 - age * jour, t0 - age * jour)); return f

    titres = ['Site', 'Famille', 'Date du contrôle', "Type d'intervention"]
    recent = classeur('01 Suivi/2026/Contrôles 2026.xlsx', [('Passages', [titres,
        ['Collège Les Tilleuls (démo)', 'Extincteurs', datetime.date(2026, 11, 20), 'Maintenance préventive'],
        ['Collège Les Chênes (démo)', 'Désenfumage', datetime.date(2026, 11, 21), 'Vérification réglementaire']])], 0)
    copie = racine / '99 Archives/Copie de Contrôles 2026.xlsx'; copie.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(recent, copie); os.utime(copie, (t0 - 10 * jour, t0 - 10 * jour))
    classeur('99 Archives/2025/vieux/Contrôles 2026 (ancienne version).xlsx', [('Passages', [titres,
        ['Collège Les Tilleuls (démo)', 'Extincteurs', datetime.date(2026, 11, 20), 'Maintenance corrective'],     # même contrôle, autre valeur : la version récente garde le dernier mot
        ['Collège Les Tilleuls (démo)', 'Ascenseurs', datetime.date(2026, 10, 5), 'Maintenance préventive']])], 30)
    inv = classeur_fictif(racine / '02 Inventaires' / 'Lot 1' / 'niveau' / 'inventaire-fictif.xlsx') if (racine / '02 Inventaires' / 'Lot 1' / 'niveau').mkdir(parents=True, exist_ok=True) is None else None
    os.utime(inv, (t0 - jour, t0 - jour))
    forme = ['Bâtiment concerné', 'Code', 'Genre', 'Zone']
    classeur('03 Divers/tableau A.xlsx', [('Feuil1', [forme, ['Collège Les Chênes (démo)', 'RIA 1', 'Extincteurs', 'Cour']])], 3)
    classeur('03 Divers/sous/plus bas/tableau B.xlsx', [('Feuil1', [forme, ['Atelier technique Test (démo)', 'RIA 2', 'Extincteurs', 'Atelier']])], 4)
    par_site = ['Repère', 'Famille', 'Localisation']
    classeur('04 Par site/Collège Les Chênes (démo).xlsx', [('Feuil1', [par_site, ['BAES 7', 'Éclairage de sécurité (BAES)', 'Couloir']])], 2)
    classeur('04 Par site/Atelier technique Test (démo).xlsx', [('Feuil1', [par_site, ['BAES 8', 'Éclairage de sécurité (BAES)', 'Entrée']])], 2)
    classeur('04 Par site/Bâtiment inconnu.xlsx', [('Feuil1', [par_site, ['BAES 9', 'Éclairage de sécurité (BAES)', 'Hall']])], 2)
    brut('05 Exports/équipements.csv', 'Site;Repère;Famille;Localisation\nCollège Les Tilleuls (démo);EXT 77;Extincteurs;Préau\n'.encode('utf-8'))
    brut('05 Exports/<img src=x onerror=window.pirate=1>.csv', 'Truc;<img src=x onerror=window.pirate=2>\n1;2\n'.encode('utf-8'))
    brut('06 Anciens/ancien tableau.xls', bytes([0xd0, 0xcf, 0x11, 0xe0, 0, 0, 0, 0]))
    brut('06 Anciens/protégé.xlsx', bytes([0xd0, 0xcf, 0x11, 0xe0, 1, 2, 3, 4]))
    brut('06 Anciens/abîmé.xlsx', b'PK\x03\x04 ceci n est pas un classeur')
    brut('06 Anciens/vide.xlsx', b'')
    brut('01 Suivi/2026/~$Contrôles 2026.xlsx', b'verrou'); brut('01 Suivi/Thumbs.db', b'x')
    for i in range(3): brut(f'07 Rapports/2026/rapport {i}.pdf', b'%PDF fictif')
    for i in range(2): brut(f'07 Rapports/photos/photo {i}.png', b'fictif')
    brut('07 Rapports/note.docx', b'fictif')
    return racine


@pytest.mark.parametrize('moteur', moteurs())
def test_importer_un_dossier_entier(tmp_path, moteur):
    racine = dossier_fictif(tmp_path / 'Service fictif')
    etats = "Object.fromEntries(DOS.fichiers.map((x) => [x.nom, x.etat]))"
    with pw.sync_playwright() as p:
        nav, pg, erreurs = ouvrir_page(p, moteur, tmp_path, donnees_dossier())

        def lire():
            pg.set_input_files('#f-dossier', str(racine)); pg.wait_for_selector('#dos-bilan', timeout=60000)

        def ouvrir_fichier(nom):
            i = pg.evaluate(f"DOS.fichiers.findIndex((x) => x.nom === {json.dumps(nom)})"); pg.click(f'[data-dos-ouvrir="{i}"]'); pg.wait_for_selector('#imp-ecrire')

        n_c, n_e = len(lignes(pg, 'Controles', 'true')), len(lignes(pg, 'Equipements', 'true'))
        pg.click('.action[data-action="dossier"]'); lire()
        # --- tout le dossier est lu, sous-dossiers compris, et chaque fichier est classé sans rien écrire
        e = pg.evaluate(etats)
        assert e == {'Contrôles 2026.xlsx': 'pret', 'Copie de Contrôles 2026.xlsx': 'copie', 'Contrôles 2026 (ancienne version).xlsx': 'pret', 'inventaire-fictif.xlsx': 'pret',
                     'tableau A.xlsx': 'inconnu', 'tableau B.xlsx': 'inconnu', 'Collège Les Chênes (démo).xlsx': 'verifier', 'Atelier technique Test (démo).xlsx': 'verifier',
                     'Bâtiment inconnu.xlsx': 'verifier', 'équipements.csv': 'pret', '<img src=x onerror=window.pirate=1>.csv': 'inconnu', 'ancien tableau.xls': 'ancien',
                     'protégé.xlsx': 'illisible', 'abîmé.xlsx': 'illisible', 'vide.xlsx': 'vide'}, e
        assert pg.evaluate('[DOS.temporaires, DOS.autres.pdf, DOS.autres.png, DOS.autres.docx]') == [2, 3, 2, 1]
        assert pg.evaluate("DOS.fichiers[0].nom") == 'Contrôles 2026.xlsx'                     # du plus récent au plus ancien
        assert len(lignes(pg, 'Controles', 'true')) == n_c and pg.evaluate('APPELS') == 0     # rien n'est écrit par la lecture
        bilan = ' '.join(pg.inner_text('#corps').split())
        for attendu in ('15 tableur(s)', '3 .pdf', '2 fichier(s) de travail ignoré(s)', 'restera à vérifier : feuille « Équipements »', '2 forme(s) de tableau'):
            assert attendu in bilan, attendu
        assert 'même contenu que « Service fictif/01 Suivi/2026/Contrôles 2026.xlsx »' in pg.text_content('#corps')
        # --- un sous-dossier décoché est laissé de côté
        k = pg.evaluate("DOS.cles.findIndex((c) => c.indexOf('99 Archives') === 0 && c.indexOf('2025') > 0)")
        pg.uncheck(f'#dos-k{k}'); assert 'Importer les 3 fichier(s) prêt(s)' in pg.inner_text('#dos-importer')
        pg.check(f'#dos-k{k}'); assert 'Importer les 4 fichier(s) prêt(s)' in pg.inner_text('#dos-importer')
        # --- import des fichiers prêts : un double clic ne lance qu'un import ; les fichiers se recoupent sans doublon
        pg.dblclick('#dos-importer'); pg.wait_for_selector('#dos-fait', timeout=60000)
        c = lignes(pg, 'Controles', 'true')
        assert len(c) == n_c + 3, len(c) - n_c                                                 # 2 (récent) + 1 (ancienne version) + 0 (classeur d'inventaire : déjà là)
        meme = [x for x in c if x['Site'] == 1 and x['Famille'] == 3 and x['Date_visite'] == secondes(2026, 11, 20)]
        assert len(meme) == 1 and meme[0]['Type_intervention'] == 'Maintenance préventive'      # la version la plus récente a le dernier mot
        assert len(lignes(pg, 'Equipements', 'true')) == n_e + 1 and len(lignes(pg, 'Equipements', "x.Repere === 'EXT 77' && x.Site === 1")) == 1
        j = lignes(pg, 'Imports', 'true')
        assert sorted(x['Fichier'] for x in j) == ['Contrôles 2026 (ancienne version).xlsx', 'Contrôles 2026.xlsx', 'équipements.csv'] and not any(x['Verifie'] for x in j)
        assert all(x['Empreinte'] and x['Dossier'].startswith('Service fictif') for x in j)
        e = pg.evaluate(etats)
        assert [e[n] for n in ('Contrôles 2026.xlsx', 'Contrôles 2026 (ancienne version).xlsx', 'équipements.csv', 'inventaire-fictif.xlsx')] == ['deja', 'deja', 'deja', 'verifier'], e
        assert pg.is_disabled('#dos-importer')
        # --- le même dossier une seconde fois : rien à refaire
        pg.click('[data-dos="autre"]'); lire()
        assert 'pret' not in pg.evaluate(etats).values() and len(lignes(pg, 'Controles', 'true')) == n_c + 3 and len(lignes(pg, 'Imports', 'true')) == 3
        # --- une forme inconnue : on traite un fichier dans l'import habituel, le modèle est retenu, l'autre fichier est reconnu
        ouvrir_fichier('tableau A.xlsx')
        assert 'Revenir au bilan du dossier' in pg.inner_text('#corps')
        pg.select_option('#imp-cible', 'equipement')
        for jcol, dest in enumerate(['Site', 'Repere', 'Famille', 'Localisation']): pg.select_option(f'#imp-c{jcol}', dest)
        pg.click('#imp-ecrire'); pg.wait_for_selector('#dos-bilan', timeout=60000)
        e = pg.evaluate(etats); assert e['tableau A.xlsx'] == 'deja' and e['tableau B.xlsx'] == 'pret', e
        assert len(lignes(pg, 'Equipements', "x.Repere === 'RIA 1' && x.Site === 2")) == 1
        # --- un fichier par site : le nom du fichier porte le site ; la consigne est retenue avec le modèle
        ouvrir_fichier('Collège Les Chênes (démo).xlsx')
        assert 'Rien à écrire' in pg.inner_text('#corps') or pg.is_disabled('#imp-ecrire')
        pg.select_option('[data-imp-fixe="Site"]', '#'); pg.wait_for_timeout(150)
        assert '1 ligne(s) à créer' in ' '.join(pg.inner_text('#corps').split())
        pg.click('#imp-ecrire'); pg.wait_for_selector('#dos-bilan', timeout=60000)
        e = pg.evaluate(etats)
        assert e['Atelier technique Test (démo).xlsx'] == 'pret' and e['Bâtiment inconnu.xlsx'] == 'verifier' and e['Collège Les Chênes (démo).xlsx'] == 'deja', e
        assert len(lignes(pg, 'Equipements', "x.Repere === 'BAES 7' && x.Site === 2")) == 1
        pg.click('#dos-importer'); pg.wait_for_selector('#dos-fait', timeout=60000)
        assert len(lignes(pg, 'Equipements', "x.Repere === 'RIA 2' && x.Site === 6")) == 1 and len(lignes(pg, 'Equipements', "x.Repere === 'BAES 8' && x.Site === 6")) == 1
        assert len(lignes(pg, 'Equipements', "x.Repere === 'BAES 9'")) == 0                    # nom de fichier inconnu : rien n'est écrit sans vous
        # --- « C'est vérifié » : le fichier n'est plus proposé, même après un double clic ou une nouvelle lecture
        ouvrir_fichier('Bâtiment inconnu.xlsx'); pg.dblclick('[data-dos="verifie"]'); pg.wait_for_selector('#dos-bilan', timeout=60000)
        assert pg.evaluate(etats)['Bâtiment inconnu.xlsx'] == 'deja'
        assert len([x for x in lignes(pg, 'Imports', 'true') if x['Fichier'] == 'Bâtiment inconnu.xlsx' and x['Verifie']]) == 1
        pg.click('[data-dos="autre"]'); lire()
        e = pg.evaluate(etats); assert e['Bâtiment inconnu.xlsx'] == 'deja' and 'pret' not in e.values(), e
        # --- les noms de fichiers et de feuilles ne sont jamais exécutés ; retour au guichet
        assert pg.evaluate('window.pirate') is None
        retour(pg)
        nav.close()
    assert not erreurs, erreurs


@pytest.mark.parametrize('moteur', moteurs())
def test_imprimer_ou_telecharger(tmp_path, moteur):
    """« Imprimer » ne reste jamais sans effet : si l'instance ignore la fenêtre d'impression (cadre isolé sans « allow-modals »),
    la fiche est proposée en téléchargement, prête à imprimer ; sinon tout ce qui est replié est déplié le temps d'imprimer."""
    import re
    marche = "window.__n = 0; window.print = () => { window.__n++; window.dispatchEvent(new Event('beforeprint')); window.__replies = document.querySelectorAll('details:not([open])').length; window.dispatchEvent(new Event('afterprint')); }; null"
    with pw.sync_playwright() as p:
        nav, pg, erreurs = ouvrir_page(p, moteur, tmp_path, donnees_completes())
        pg.click('.action[data-action="voir"]'); pg.fill('#q-voir', 'Tilleuls'); pg.click('#liste-voir button.choix'); pg.wait_for_selector('[data-imprimer]')
        pg.evaluate(marche); pg.click('[data-imprimer]'); pg.wait_for_timeout(2200)
        assert pg.evaluate('window.__n') == 1 and pg.evaluate('window.__replies') == 0 and pg.locator('[data-telecharger]').count() == 0
        pg.evaluate("window.__n = 0; window.print = () => { window.__n++; }; null")           # ce que fait un cadre isolé sans « allow-modals »
        pg.click('[data-imprimer]'); pg.wait_for_selector('[data-telecharger]', timeout=6000)
        with pg.expect_download(timeout=15000) as d: pg.click('[data-telecharger]')
        f = tmp_path / 'fiche.html'; d.value.save_as(str(f)); html = f.read_text(encoding='utf-8')
        assert d.value.suggested_filename == 'fiche-College-Les-Tilleuls-demo-.html', d.value.suggested_filename
        assert 'Collège Les Tilleuls (démo)' in html and '<button' not in html and 'grist-plugin-api' not in html and 'applyUserActions' not in html
        assert not re.findall(r'<details(?![^>]*\bopen)', html) and 'window.print' in html
        nav.close()
    assert not erreurs, erreurs


QUESTIONS_AIDE = [   # écrites comme un agent les taperait ; None : l'assistant doit avouer qu'il ne sait pas
    {'question': "j'ai vu un défaut sur une porte", 'attendu': 'Signaler une anomalie'},
    {'question': 'un prestataire est passé', 'attendu': 'prestataire est passé'},
    {'question': 'je me suis trompé, comment revenir en arrière', 'attendu': 'Comment annuler une erreur'},
    {'question': 'pourquoi il me dit que ça existe déjà', 'attendu': 'Pourquoi le guichet refuse'},
    {'question': "c'est quoi une anomalie", 'attendu': 'Que veut dire « Anomalie »'},
    {'question': 'mettre le rapport pdf du prestataire', 'attendu': 'Comment joindre le rapport'},
    {'question': 'reprendre mon fichier excel', 'attendu': 'Importer'},
    {'question': 'qui voit mes saisies', 'attendu': 'Qui peut voir et modifier'},
    {'question': 'imprimer la fiche du collège', 'attendu': 'Comment imprimer une fiche'},
    {'question': 'quelle est la météo demain', 'attendu': None},
    {'question': 'recette de la pâte à crêpes', 'attendu': None},
]


@pytest.mark.parametrize('moteur', moteurs())
def test_aide_integree_tutoriel_et_assistant(tmp_path, moteur):
    """Aide intégrée : accueil à la première ouverture seulement, visite de l'accueil (qui y ramène depuis une action),
    guide, assistant qui répond avec les mots de l'agent, avoue ne pas savoir, et ouvre l'action au guichet sans
    jamais écraser une saisie en cours ; Échap ferme l'aide avant de quitter l'action."""
    url = page_widget(tmp_path, donnees())
    f = pathlib.Path(url.replace('file://', ''))
    f.write_text(f.read_text(encoding='utf-8').replace('try{localStorage.setItem("guichet-unique-pem-vu","1")}catch(e){};', ''), encoding='utf-8')
    with pw.sync_playwright() as p:
        nav = getattr(p, moteur).launch()
        pg = nav.new_context().new_page()
        erreurs = []
        pg.on('pageerror', lambda e: erreurs.append(str(e)))
        pg.goto(url)
        pg.wait_for_selector('#pem-accueil', timeout=10000)                     # première ouverture : l'accueil s'ouvre seul
        assert 'Bienvenue dans Guichet unique' in pg.inner_text('#pem-accueil')
        pg.click('#pem-plus-tard'); pg.wait_for_selector('#pem-accueil', state='detached')
        assert pg.locator('#aide-barre [data-tuto="aide"]').count() == 1         # bouton permanent dans l'en-tête
        pg.reload(); pg.wait_for_selector('.action[data-action="voir"]'); pg.wait_for_timeout(800)
        assert pg.locator('#pem-accueil').count() == 0                           # … et plus jamais seul ensuite
        assert pg.evaluate('PriseEnMain.verifierCibles()') == []
        # la visite part de l'accueil, même lancée depuis une action
        pg.click('.action[data-action="voir"]'); pg.wait_for_selector('#titre-action')
        pg.click('[data-tuto="aide"]'); pg.click('#pem-go-visite'); pg.wait_for_selector('#pem-bulle')
        n = pg.evaluate('PriseEnMain.etat().etapes')
        assert n >= 8, n
        for _ in range(n - 1):
            pg.click('#pem-suiv'); pg.wait_for_timeout(120)
        assert pg.inner_text('#pem-suiv') == 'Terminer'
        pg.click('#pem-suiv'); pg.wait_for_selector('#pem-visite', state='detached')
        assert pg.locator('.action[data-action]').count() >= 6
        # l'assistant : questions d'essai
        r = pg.evaluate('(t) => PriseEnMain.assistant.verifier(t)', QUESTIONS_AIDE)
        assert not r['echecs'], r['echecs']
        # une réponse ouvre l'action au guichet
        pg.click('#pem-as-btn'); pg.fill('#pem-as-q', "j'ai constaté un défaut"); pg.press('#pem-as-q', 'Enter')
        pg.wait_for_selector('#pem-as [data-pem-ouvrir="anomalie"]')
        pg.locator('#pem-as [data-pem-ouvrir="anomalie"]').last.click()
        pg.wait_for_selector('#titre-action:has-text("Signaler une anomalie")')
        # une saisie en cours n'est jamais écrasée : l'action demandée ne s'ouvre pas, un message le dit
        pg.fill('textarea', 'Gond arraché'); pg.dispatch_event('textarea', 'input'); pg.wait_for_timeout(100)
        pg.click('#pem-as-btn'); pg.fill('#pem-as-q', 'enregistrer un contrôle'); pg.press('#pem-as-q', 'Enter')
        pg.wait_for_selector('#pem-as [data-pem-ouvrir="controle"]')
        pg.locator('#pem-as [data-pem-ouvrir="controle"]').last.click(); pg.wait_for_timeout(200)
        assert 'Signaler une anomalie' in pg.inner_text('#titre-action')
        assert "n'est pas enregistrée" in pg.inner_text('#statut')
        # Échap ferme d'abord l'assistant, sans quitter l'action
        pg.focus('#pem-as-q'); pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
        assert pg.locator('#pem-as').is_hidden() and pg.locator('#titre-action').count() == 1
        assert pg.locator('[data-quitter]').count() == 0
        # le guide s'ouvre et contient les chapitres fabriqués d'après CONFIG
        pg.click('[data-tuto="aide"]'); pg.click('#pem-go-guide'); pg.wait_for_selector('#pem-guide:not([hidden])')
        g = pg.inner_text('#pem-guide')
        for titre in ('L’essentiel', 'Que vous arrive-t-il ?', 'Pas à pas', 'Les mots du service'):
            assert titre in g, titre
        nav.close()
    assert not erreurs, erreurs
