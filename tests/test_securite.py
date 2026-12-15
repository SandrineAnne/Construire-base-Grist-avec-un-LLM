# SPDX-License-Identifier: EUPL-1.2
"""Tests de sécurité des widgets modèles.

- Injection par les données (XSS stockée) : du code HTML/JS glissé dans n'importe quel champ libre,
  compteur ou nom de fichier, ou dans le texte d'un PDF, ne doit jamais s'exécuter.
- Bibliothèque falsifiée : si le fichier servi par le CDN (ou le serveur interne) a été modifié,
  il doit être refusé (empreinte SHA-384 / SRI).
- Sorties réseau : seules les adresses de la liste fermée ci-dessous sont autorisées dans le code.

Lancer : python3 -m pytest tests/test_securite.py -q  (nécessite playwright, reportlab pour le PDF piégé)
"""
import json
import pathlib
import re

import pytest

pw = pytest.importorskip('playwright.sync_api')
RACINE = pathlib.Path(__file__).resolve().parent.parent / 'construire-base-grist'
W = RACINE / 'assets' / 'widgets-modeles'
PIEGE = '<img src=x onerror="window.PIEGE=(window.PIEGE||0)+1">'
LIBRES = {'Nom', 'Libelle', 'Repere', 'Type_equipement', 'Localisation', 'Description', 'Dernier_intervenant', 'Type_intervention',
          'Commune', 'Typologie', 'Avis_commission', 'Type_ERP', 'Categorie_ERP', 'fileName'}
ADRESSES_AUTORISEES = {
    'https://cdn.jsdelivr.net/npm/pdfjs-dist@6.5.438/legacy/build/pdf.min.mjs',
    'https://cdn.jsdelivr.net/npm/pdfjs-dist@6.5.438/legacy/build/pdf.worker.min.mjs',
    'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css',
    'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js',
    'https://data.geopf.fr/wmts',
    'https://tile.openstreetmap.org/',
}


def donnees_piegees():
    T = json.loads((RACINE / 'assets/exemples/donnees-test-fictives.json').read_text(encoding='utf-8'))
    for cols in T.values():
        for c in cols:
            if c in LIBRES:
                cols[c] = [PIEGE + str(v) if v is not None else PIEGE for v in cols[c]]
    for c in ('Nb_equipements', 'Nb_familles_en_retard', 'Nb_rapports_manquants', 'Nb_anomalies_ouvertes'):
        T['Sites'][c][1] = PIEGE                       # Grist accepte du texte dans une colonne numérique
    T['Suivi']['Jours_retard'] = [PIEGE if j else j for j in T['Suivi']['Jours_retard']]
    return T


def seances_piegees():
    """Séances, participants et communes piégés pour les modèles « statistiques » et « carte des séances »."""
    lignes = []
    for i in range(1, 13):
        r = {'id': i, 'Date': ['d', 1.70e9 + i * 86400 * 20], 'Horaires': PIEGE, 'Commune': PIEGE if i % 3 else 'Commune ' + PIEGE, 'Statut': PIEGE if i == 1 else 'Réalisé',
             'Theme': PIEGE + str(i % 2), 'Intervenant': PIEGE + str(i % 3), 'Nb_Inscrits': PIEGE if i == 2 else 3, 'Nom_du_contact': PIEGE}
        for k in (1, 2, 3):
            r[f'Participant_{k}'] = PIEGE + str(k)
            r[f'{k}_Presence'] = 'Présent' if k < 3 else PIEGE
            r[f'{k}_Ville_habitation'] = PIEGE
            r[f'{k}_Tranche_age'] = PIEGE
            r[f'{k}_Participation'] = PIEGE
        lignes.append(r)
    lignes.append({'id': 99, 'Date': PIEGE, 'Commune': PIEGE, 'Statut': 'Réalisé', 'Theme': PIEGE})   # date illisible : carte « Dates à vérifier »
    return lignes


def indicateurs_piegees():
    """Table quelconque piégée pour le modèle « indicateurs » : valeurs, libellés de colonnes, table liée, nombres, dates."""
    T = {
        'Communes': {'id': [1, 2, 3], 'Nom': ['Chavent', PIEGE, 'Solcha']},
        'Lieux': {'id': [1, 2, 3, 4], 'Nom': [PIEGE + str(i) for i in range(4)], 'Commune': [1, 2, 3, 1], 'Type': [PIEGE + 'a', PIEGE + 'b', PIEGE + 'a', 'Autre'],
                  'Latitude': [46.75, 46.9, 47.2, 47.0], 'Longitude': [2.0, 1.8, 2.2, PIEGE]},
        'Suivi': {'id': list(range(1, 13)), 'Lieu': [1 + i % 4 for i in range(12)], 'Etat': ['En retard ' + PIEGE if i % 3 else PIEGE for i in range(12)],
                  'Gravite': ['Critique ' + PIEGE if i % 2 else PIEGE + 'x' for i in range(12)], 'Montant': [PIEGE if i == 2 else 100 + i for i in range(12)],
                  'Echeance': [1.70e9 + i * 3e6 if i != 4 else PIEGE for i in range(12)], 'Date_visite': [1.69e9 + i * 1e6 if i != 5 else PIEGE for i in range(12)],
                  'Commentaire': [PIEGE] * 12},
    }
    cols = [('Communes', 'Nom', 'Text'), ('Lieux', 'Nom', 'Text'), ('Lieux', 'Commune', 'Ref:Communes'), ('Lieux', 'Type', 'Choice'), ('Lieux', 'Latitude', 'Numeric'),
            ('Lieux', 'Longitude', 'Numeric'), ('Suivi', 'Lieu', 'Ref:Lieux'), ('Suivi', 'Etat', 'Choice'), ('Suivi', 'Gravite', 'Choice'), ('Suivi', 'Montant', 'Numeric'),
            ('Suivi', 'Echeance', 'Date'), ('Suivi', 'Date_visite', 'Date'), ('Suivi', 'Commentaire', 'Text')]
    tables = ['Communes', 'Lieux', 'Suivi']
    vis = {('Lieux', 'Commune'): 1, ('Suivi', 'Lieu'): 2}
    T['_grist_Tables'] = {'id': [1, 2, 3], 'tableId': tables}
    T['_grist_Tables_column'] = {'id': list(range(1, len(cols) + 1)), 'parentId': [tables.index(t) + 1 for t, _, _ in cols], 'colId': [c for _, c, _ in cols],
                                 'type': [ty for _, _, ty in cols], 'label': [PIEGE + c for _, c, _ in cols], 'visibleCol': [vis.get((t, c), 0) for t, c, _ in cols]}
    lignes = [dict(zip(T['Suivi'].keys(), v)) for v in zip(*T['Suivi'].values())]
    return lignes, T


def planning_piegees():
    """Planning d'équipe piégé : noms, équipes, codes, libellés, familles, précisions, statuts, calendrier et couleurs."""
    import datetime as _dt
    t = _dt.date.today().replace(day=1)
    jours = [int(_dt.datetime(t.year, t.month, d, tzinfo=_dt.timezone.utc).timestamp()) for d in range(1, 29)]
    return {
        'Equipes': {'id': [1, 2], 'Nom': [PIEGE + 'eq', 'Equipe 2'], 'Couleur': [PIEGE, '#123456'], 'Effectif_minimum': [PIEGE, 3], 'Ordre': [1, 2]},
        'Codes': {'id': [1, 2, 3], 'Code': [PIEGE, 'CA', 'TT'], 'Libelle': [PIEGE, PIEGE + 'lib', 'Télétravail'], 'Famille': [PIEGE, 'Congé', PIEGE + 'fam'],
                  'Couleur': [PIEGE, '#F07E54', 'red;x:url(a)'], 'Couleur_texte': [PIEGE, '#000000', PIEGE], 'Saisissable': [True, True, True], 'Ordre': [1, 2, 3]},
        'Agents': {'id': [1, 2, 3], 'Nom': [PIEGE + 'a', PIEGE + 'b', 'Agent C'], 'Equipe': [1, 1, 2], 'Quotite': [PIEGE, 80, 100], 'Actif': [True, True, True], 'Droits_conges': [PIEGE, 25, 25]},
        'Planning': {'id': list(range(1, 19)), 'Agent': [1 + i % 3 for i in range(18)], 'Date': [jours[i] for i in range(18)], 'Matin': [1 + i % 3 for i in range(18)],
                     'Apres_midi': [3 - i % 3 for i in range(18)], 'Precision': [PIEGE] * 18, 'Statut': [PIEGE if i % 2 else 'Placé' for i in range(18)]},
        'Calendrier': {'id': [1, 2], 'Debut': [jours[20], jours[22]], 'Fin': [jours[21], jours[22]], 'Libelle': [PIEGE, PIEGE + 'vac'], 'Nature': [PIEGE, 'Vacances scolaires'], 'Non_travaille': [True, False]},
    }


def page_widget(tmp_path, widget, T):
    lignes = [dict(zip(T['Sites'].keys(), v)) for v in zip(*T['Sites'].values())]
    if widget in ('statistiques.html', 'carte-seances.html'):
        lignes = seances_piegees()
        T = dict(T, Seances={k: [l.get(k) for l in lignes] for k in sorted({k for l in lignes for k in l})})
    if widget == 'indicateurs.html':
        lignes, T = indicateurs_piegees()
    if widget == 'planning-equipe.html':
        T = planning_piegees()
    simu = ("<script>window.T=" + json.dumps(T) + ";window.LIGNES=" + json.dumps(lignes) + ";try{localStorage.setItem('guichet-unique-pem-vu','1')}catch(e){};window.grist={ready(){},onOptions(){},setOptions(){},onRecord(cb){setTimeout(()=>cb({id:2}),50)},"
            "onRecords(cb){setTimeout(()=>cb(window.LIGNES),50)},setCursorPos(){},docApi:{fetchTable:async(n)=>JSON.parse(JSON.stringify(T[n])),"
            "getAccessToken:async()=>({token:'x',baseUrl:'https://grist.simule/api/docs/d'})},getTable:()=>({create:async()=>({id:1}),update:async()=>{},destroy:async()=>{}})};</script>")
    f = tmp_path / widget
    f.write_text((W / widget).read_text(encoding='utf-8').replace('<script src="grist-plugin-api.js"></script>', simu), encoding='utf-8')
    return f.as_uri()


def pdf_piege(tmp_path):
    canvas = pytest.importorskip('reportlab.pdfgen.canvas')
    c = canvas.Canvas(str(tmp_path / 'piege.pdf'))
    for i, l in enumerate(['Site : ' + PIEGE, 'Equipement | Constat | Code', 'PORTAIL-1 | Bord palpeur inoperant ' + PIEGE + ' | NC', 'Observation : defaut ' + PIEGE]):
        c.drawString(60, 780 - 20 * i, l)
    c.save()
    return (tmp_path / 'piege.pdf').read_bytes()


@pytest.mark.parametrize('widget', sorted(p.name for p in W.glob('*.html')))
def test_aucune_injection_par_les_donnees(tmp_path, widget):
    T = donnees_piegees()
    with pw.sync_playwright() as p:
        nav = p.chromium.launch()
        pg = nav.new_context(ignore_https_errors=True).new_page()
        if widget == 'analyseur-pdf.html':
            pdf = pdf_piege(tmp_path)
            pg.route('https://grist.simule/**', lambda r: r.fulfill(status=200, body=pdf, headers={'Content-Type': 'application/pdf', 'Access-Control-Allow-Origin': '*'}))
        pg.route(re.compile(r'https://(data\.geopf\.fr|tile\.openstreetmap\.org)/.*'), lambda r: r.abort())   # tuiles : sans objet ici
        pg.goto(page_widget(tmp_path, widget, T), wait_until='domcontentloaded')
        pg.wait_for_timeout(2500)
        if widget == 'formulaire-saisie.html':                   # parcourir les sélections et les onglets
            for site in ('1', '2', '3'):
                pg.select_option('#f-site', site); pg.select_option('#f-fam', '1'); pg.dispatch_event('#f-site', 'change'); pg.wait_for_timeout(150)
            for onglet in ('ct', 'an'):
                pg.click(f'[data-tab={onglet}]'); pg.wait_for_timeout(150)
        if widget == 'fiche-selection.html':
            for v in pg.eval_on_selector_all('#site option', 'os => os.map(o => o.value)'):
                pg.select_option('#site', v); pg.wait_for_timeout(120)
        if widget == 'statistiques.html':                       # chaque onglet, chaque découpage de carte, la fiche d'un participant
            for onglet in ('dash', 'med', 'loi', 'terr', 'cartes'):
                pg.click(f'[data-tab={onglet}]'); pg.wait_for_timeout(150)
                for b in pg.eval_on_selector_all('[data-tv]', 'bs => bs.map((b) => b.dataset.tv)'):
                    pg.click(f'[data-tv="{b}"]'); pg.wait_for_timeout(40); pg.click(f'[data-tv="{b}"]')   # vue tableau, puis retour
                if onglet == 'loi':
                    pg.fill('.pf-i', PIEGE + '1'); pg.dispatch_event('.pf-i', 'change'); pg.wait_for_timeout(150)
                if onglet == 'cartes':
                    for niv in pg.eval_on_selector_all('[data-mopt=level] option', 'os => os.map((o) => o.value)'):
                        pg.select_option('[data-mopt=level]', niv); pg.wait_for_timeout(80)
                        pg.locator('path.mc').first.dispatch_event('click'); pg.wait_for_timeout(80)
                    pg.locator('[data-mapid="1"] .rk-row').first.hover(); pg.wait_for_timeout(80)
            pg.click('[data-tab=dash]'); pg.wait_for_timeout(150)
            pg.fill('input.datefix', '2024-01-02'); pg.click('[data-datefix]'); pg.wait_for_timeout(300)
        if widget == 'indicateurs.html':                        # chaque onglet, chaque carte, chaque réglage
            assert pg.evaluate('App.cache.C.roles.commune') == 'Lieu.Commune'
            for onglet in ('dash', 'terr', 'cartes', 'detail', 'reglages'):
                pg.click(f'[data-tab={onglet}]'); pg.wait_for_timeout(120)
                for b in pg.eval_on_selector_all('[data-tv]', 'bs => bs.map((b) => b.dataset.tv)'):
                    pg.click(f'[data-tv="{b}"]'); pg.wait_for_timeout(30); pg.click(f'[data-tv="{b}"]')
                if onglet == 'cartes':
                    for niv in pg.eval_on_selector_all('[data-mopt=level] option', 'os => os.map((o) => o.value)'):
                        pg.select_option('[data-mopt=level]', niv); pg.wait_for_timeout(50)
                        for ind in pg.eval_on_selector_all('[data-mopt=ind] option', 'os => os.map((o) => o.value)'):
                            pg.select_option('[data-mopt=ind]', ind); pg.wait_for_timeout(30)
                        pg.locator('path.mc').first.dispatch_event('click'); pg.wait_for_timeout(50)
                    for c in pg.eval_on_selector_all('[data-mopt=pcol] option', 'os => os.map((o) => o.value)'):
                        pg.select_option('[data-mopt=pcol]', c); pg.wait_for_timeout(50)
                        pg.locator('circle.pt').first.dispatch_event('click'); pg.wait_for_timeout(50)
                if onglet == 'detail':
                    pg.fill('[data-app=q]', PIEGE); pg.dispatch_event('[data-app=q]', 'change'); pg.wait_for_timeout(80)
                if onglet == 'reglages':
                    for sel in pg.eval_on_selector_all('[data-role]', 'ss => ss.map((s) => s.dataset.role)'):
                        vals = pg.eval_on_selector_all(f'[data-role={sel}] option', 'os => os.map((o) => o.value).filter(Boolean)')
                        if vals:
                            pg.select_option(f'[data-role={sel}]', vals[-1]); pg.wait_for_timeout(60)
                    for k in range(12):                              # la liste change à chaque réglage : relue à chaque fois
                        if k >= pg.locator('input[type=checkbox]').count():
                            break
                        pg.locator('input[type=checkbox]').nth(k).dispatch_event('click'); pg.wait_for_timeout(40)
                    pg.click('[data-reset-settings]'); pg.wait_for_timeout(80)
        if widget == 'planning-equipe.html':                     # chaque onglet, une saisie, l'annulation, les filtres
            assert pg.locator('table.g').count() == 1
            pg.fill('[data-f=q]', PIEGE); pg.fill('[data-f=q]', '')
            pg.locator('td.d[data-go]').first.click(); pg.wait_for_timeout(80)
            pg.locator('[data-code]').first.click(); pg.click('[data-part="M"]')
            if pg.locator('[data-statut]').count():
                pg.locator('[data-statut]').last.click()
            pg.fill('[data-s=prec]', PIEGE); pg.click('[data-save]'); pg.wait_for_timeout(300)
            if pg.locator('[data-undo]').count():
                pg.click('[data-undo="0"]'); pg.wait_for_timeout(200)
            pg.click('[data-selmois]'); pg.click('[data-clear]'); pg.wait_for_timeout(200)
            pg.click('[data-tab=bord]'); pg.wait_for_timeout(100)
            for v in pg.eval_on_selector_all('[data-b=beq] option', 'os => os.map((o) => o.value)'):
                pg.select_option('[data-b=beq]', v); pg.wait_for_timeout(40)
            pg.click('[data-tab=grille]')
            for v in pg.eval_on_selector_all('[data-f=eq] option', 'os => os.map((o) => o.value)'):
                pg.select_option('[data-f=eq]', v); pg.wait_for_timeout(40)
            assert 'url(' not in pg.inner_html('#app')
        if widget == 'carte-seances.html':
            pg.select_option('#f-periode', 'tout'); pg.wait_for_timeout(300)
            for k in range(pg.locator('path.leaflet-interactive').count()):
                pg.locator('path.leaflet-interactive').nth(k).click(force=True); pg.wait_for_timeout(80)
            pg.click('#b-diag'); pg.wait_for_timeout(300)
        if widget == 'carte-etiquettes.html':                    # ouvrir chaque bulle
            for k in range(pg.locator('path.leaflet-interactive').count()):
                pg.locator('path.leaflet-interactive').nth(k).click(force=True); pg.wait_for_timeout(100)
        if widget == 'analyseur-pdf.html':
            pg.click('[data-pj]'); pg.wait_for_selector('#enregistrer, .msg.ko', timeout=30000); pg.wait_for_timeout(300)
        if widget == 'guichet.html':                              # accueil, puis chaque action : listes, fiches, doublons annoncés, import
            def revenir():
                pg.click('#retour'); pg.wait_for_timeout(80)
                if pg.locator('[data-quitter="oui"]').count():
                    pg.click('[data-quitter="oui"]')
                pg.wait_for_selector('.action[data-action]')
            pg.click('#pem-as-btn'); pg.fill('#pem-as-q', PIEGE); pg.press('#pem-as-q', 'Enter'); pg.wait_for_timeout(150)   # aide : la question tapée
            pg.fill('#pem-as-q', PIEGE + ' anomalie'); pg.press('#pem-as-q', 'Enter'); pg.wait_for_timeout(150)                  # n'est jamais interprétée
            pg.click('#pem-as-fermer')
            pg.click('#debut summary')
            pg.fill('#q', PIEGE + 'zzz'); pg.wait_for_selector('#resultats:has-text("Rien ne correspond")')   # la recherche réaffiche ce qu'on a tapé…
            pg.fill('#q', 'P1'); pg.wait_for_timeout(100)                  # … et les noms des sites trouvés
            actions = pg.eval_on_selector_all('.action[data-action]', 'bs => bs.map((b) => b.dataset.action)')
            assert {'voir', 'suivre', 'importer', 'dossier', 'anomalie'} <= set(actions)
            for action in actions:
                pg.click(f'.action[data-action="{action}"]'); pg.wait_for_timeout(150)
                if action == 'voir':                                       # la fiche d'un site piégé et ses rubriques
                    pg.fill('#q-voir', PIEGE); pg.wait_for_timeout(80); pg.fill('#q-voir', ''); pg.wait_for_timeout(80)
                    pg.locator('[data-objet]').first.click(); pg.wait_for_selector('dl.fiche')
                    for k in range(pg.locator('details.rubrique:not([open]) > summary').count()):
                        pg.locator('details.rubrique:not([open]) > summary').first.click()
                if action == 'importer':                                   # un tableur piégé : titres, cellules, noms à rattacher
                    pg.fill('#coller', f'Site\tRepère\t{PIEGE}\n{PIEGE}\t{PIEGE}\t{PIEGE}\nCollège\t{PIEGE}\tx\n')
                    pg.click('#imp-coller'); pg.wait_for_selector('#imp-ecrire')
                    assert 'À rattacher' in pg.inner_text('#corps')
                    pg.click('[data-imp="autre"]')                      # second tableur : des lignes à créer, montrées dans l'aperçu
                    pg.fill('#coller', f'Nom\tCommune\n{PIEGE}nouveau\t{PIEGE}\n')
                    pg.click('#imp-coller'); pg.wait_for_selector('#imp-ecrire:not([disabled])')
                    assert '1 ligne(s) à créer' in ' '.join(pg.inner_text('#corps').split())
                if action == 'dossier':                                    # un dossier piégé : noms de dossiers, de fichiers, de feuilles, titres, cellules
                    d = tmp_path / 'dossier' / PIEGE / ('sous ' + PIEGE); d.mkdir(parents=True)
                    (d / (PIEGE + '.csv')).write_text(f'{PIEGE};Truc\n{PIEGE};1\n', encoding='utf-8')                       # forme inconnue
                    (d / ('rattacher ' + PIEGE + '.csv')).write_text(f'Site;Repère;Famille\n{PIEGE}x;{PIEGE};{PIEGE}\n', encoding='utf-8')   # reconnu, noms absents de la base
                    (d / ('copie ' + PIEGE + '.csv')).write_text(f'Site;Repère;Famille\n{PIEGE}x;{PIEGE};{PIEGE}\n', encoding='utf-8')       # copie identique
                    (d / (PIEGE + '.xls')).write_bytes(bytes([0xd0, 0xcf, 0x11, 0xe0]))
                    (d / (PIEGE + '.xlsx')).write_bytes(b'PK abime ' + PIEGE.encode())
                    pg.set_input_files('#f-dossier', str(tmp_path / 'dossier')); pg.wait_for_selector('#dos-bilan', timeout=30000)
                    etats = pg.evaluate('DOS.fichiers.map((x) => x.etat).sort()')
                    assert etats == ['ancien', 'copie', 'illisible', 'inconnu', 'verifier'], etats
                    for k in range(pg.locator('#corps details:not([open]) > summary').count()):
                        pg.locator('#corps details:not([open]) > summary').first.click()
                    pg.locator('[data-dos-ouvrir]').first.click(); pg.wait_for_selector('#imp-ecrire')
                    assert 'Revenir au bilan du dossier' in pg.inner_text('#corps')
                    pg.click('[data-dos="retour"]'); pg.wait_for_selector('#dos-bilan', timeout=30000)
                for sel in pg.eval_on_selector_all('select', 'ss => ss.map((s) => s.id)'):
                    vals = pg.eval_on_selector_all(f'#{sel} option', 'os => os.map((o) => o.value).filter(Boolean)')
                    if vals:
                        pg.select_option(f'#{sel}', vals[0]); pg.wait_for_timeout(80)
                for champ in pg.eval_on_selector_all('#vue input[type=text], #vue textarea', 'cs => cs.map((c) => c.id)'):
                    pg.fill(f'#{champ}', PIEGE + 'P1'); pg.wait_for_timeout(80)
                revenir()
        executions = pg.evaluate('window.PIEGE || 0')
        nav.close()
    assert executions == 0, f'{widget} : {executions} exécution(s) de code injecté'


def test_bibliotheque_falsifiee_refusee(tmp_path):
    T = json.loads((RACINE / 'assets/exemples/donnees-test-fictives.json').read_text(encoding='utf-8'))
    pdf = (RACINE / 'assets/exemples/rapport-fictif-portes.pdf').read_bytes()
    with pw.sync_playwright() as p:
        nav = p.chromium.launch()
        pg = nav.new_context(ignore_https_errors=True).new_page()
        pg.route('https://grist.simule/**', lambda r: r.fulfill(status=200, body=pdf, headers={'Content-Type': 'application/pdf', 'Access-Control-Allow-Origin': '*'}))
        # le « CDN » renvoie une bibliothèque modifiée qui tenterait d'exfiltrer les données
        pg.route('https://cdn.jsdelivr.net/**', lambda r: r.fulfill(status=200, body='window.PIRATE=1; export const GlobalWorkerOptions={};',
                                                                    headers={'Content-Type': 'text/javascript', 'Access-Control-Allow-Origin': '*'}))
        pg.goto(page_widget(tmp_path, 'analyseur-pdf.html', T))
        pg.wait_for_timeout(1500)
        pg.click('[data-pj]')
        pg.wait_for_selector('.msg.ko', timeout=20000)
        message, pirate = pg.inner_text('.msg.ko'), pg.evaluate('window.PIRATE || 0')
        nav.close()
    assert 'modifiée' in message and pirate == 0


def test_carte_bibliotheque_falsifiee_refusee(tmp_path):
    T = json.loads((RACINE / 'assets/exemples/donnees-test-fictives.json').read_text(encoding='utf-8'))
    with pw.sync_playwright() as p:
        nav = p.chromium.launch()
        pg = nav.new_context(ignore_https_errors=True).new_page()
        pg.route('https://cdnjs.cloudflare.com/**/leaflet.min.js', lambda r: r.fulfill(status=200, body='window.PIRATE=1;',
                                                                                        headers={'Content-Type': 'text/javascript', 'Access-Control-Allow-Origin': '*'}))
        pg.goto(page_widget(tmp_path, 'carte-etiquettes.html', T))
        pg.wait_for_timeout(1500)
        pirate = pg.evaluate('window.PIRATE || 0')
        nav.close()
    assert pirate == 0                                    # l'empreinte SRI a bloqué le fichier modifié


def test_liste_fermee_des_adresses_exterieures():
    trouvees = set()
    for w in W.glob('*.html'):
        trouvees |= set(re.findall(r'https?://[A-Za-z0-9./_@-]+', w.read_text(encoding='utf-8')))
    trouvees = {u.rstrip('.') for u in trouvees}
    assert trouvees <= ADRESSES_AUTORISEES, f'adresses non prévues : {trouvees - ADRESSES_AUTORISEES}'


MODULE_AIDE = (W.parent / 'prise-en-main' / 'prise-en-main.js').read_text(encoding='utf-8')


def test_module_aide_ne_retient_aucune_donnee():
    """Le module d'aide n'écrit dans le navigateur que ses repères (accueil vu, version, péremption), jamais une donnée ni la question tapée."""
    ecritures = re.findall(r'(?:lsSet|setItem)\(([^,]+),', MODULE_AIDE)
    assert ecritures, 'module d\'aide introuvable'
    for k in ecritures:
        k = k.strip()
        assert k in ('k', 'cleVu()', 'cleVersion()') or k.startswith("C.appli + '-pem-"), k
    assert re.search(r"const k = '__pem_essai'", MODULE_AIDE)
    assert 'fetch(' not in MODULE_AIDE and 'XMLHttpRequest' not in MODULE_AIDE


def test_pas_d_envoi_de_donnees_vers_l_exterieur():
    """Les seuls appels réseau du code sont : la bibliothèque (vérifiée) et la pièce jointe sur le serveur Grist lui-même."""
    for w in W.glob('*.html'):
        code = w.read_text(encoding='utf-8')
        # seule exception : l'en-tête exigé par Grist pour déposer une pièce jointe sur son propre serveur (guichet)
        code = code.replace("'X-Requested-With': 'XMLHttpRequest'", '')
        # seule autre exception : le module de prise en main du guichet, recopié tel quel, qui ne retient dans le navigateur
        # que « accueil déjà vu », la version vue et le bandeau de péremption fermé (jamais une donnée : vérifié ci-dessous)
        code = code.replace(MODULE_AIDE, '')
        for motif in ('sendBeacon', 'XMLHttpRequest', 'WebSocket', 'EventSource', 'new Image(', 'localStorage', 'document.cookie'):
            assert motif not in code, f'{motif} dans {w.name}'
        for appel in re.findall(r'fetch\(([^,)]+)', code):
            appel = appel.strip()
            # bibliothèque vérifiée, lecture d'une pièce jointe ou dépôt d'un fichier : toujours sur le serveur Grist lui-même
            assert appel == 'url' or appel.startswith('`${jeton.baseUrl}/attachments/') or appel.startswith('`${jeton.baseUrl}/attachments?auth='), (w.name, appel)
    assert 'readOnly: true' in (W / 'analyseur-pdf.html').read_text(encoding='utf-8')   # jeton en lecture seule
