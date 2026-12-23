# SPDX-License-Identifier: EUPL-1.2
"""Fabrique des documents .grist et des classeurs Excel ENTIÈREMENT FICTIFS pour tester les outils du navigateur
(Atelier Excel, comparateur Grist et Excel). Aucune donnée réelle."""
import sqlite3, json, datetime as dt, pathlib, os
from openpyxl import Workbook

def epoch(d): return int(dt.datetime(d.year, d.month, d.day, tzinfo=dt.timezone.utc).timestamp())

def creer_grist(chemin, tables):
    if os.path.exists(chemin): os.remove(chemin)
    db = sqlite3.connect(chemin)
    db.execute('CREATE TABLE _grist_Tables (id INTEGER PRIMARY KEY, tableId TEXT)')
    db.execute('CREATE TABLE _grist_Tables_column (id INTEGER PRIMARY KEY, parentId INTEGER, colId TEXT, type TEXT, isFormula BOOLEAN, formula TEXT, label TEXT, visibleCol INTEGER, widgetOptions TEXT, parentPos REAL)')
    cid = 0; ids = {}
    for ti, (tid, cols, rows) in enumerate(tables, 1):
        db.execute('INSERT INTO _grist_Tables VALUES (?,?)', (ti, tid))
        db.execute('CREATE TABLE "%s" (id INTEGER PRIMARY KEY, manualSort REAL%s)' % (tid, ''.join(', "%s"' % c[0] for c in cols)))
        for pos, c in enumerate(cols):
            cid += 1; ids[(tid, c[0])] = cid
    for ti, (tid, cols, rows) in enumerate(tables, 1):
        for pos, c in enumerate(cols):
            colId, typ = c[0], c[1]; o = c[2] if len(c) > 2 else {}
            vis = ids.get((typ.split(':')[1], o['vis'])) if 'vis' in o else 0
            wo = json.dumps({'choices': o['choices']}) if 'choices' in o else ''
            db.execute('INSERT INTO _grist_Tables_column VALUES (?,?,?,?,?,?,?,?,?,?)', (ids[(tid, colId)], ti, colId, typ, 1 if o.get('formula') else 0, o.get('formula', ''), o.get('label', colId.replace('_', ' ')), vis, wo, pos))
        db.execute('INSERT INTO _grist_Tables_column VALUES (?,?,?,?,?,?,?,?,?,?)', (cid + 1000 + ti, ti, 'manualSort', 'ManualSortPos', 0, '', 'manualSort', 0, '', 999))
        for i, r in enumerate(rows, 1):
            db.execute('INSERT INTO "%s" VALUES (%s)' % (tid, ','.join('?' * (len(cols) + 2))), [i, i] + list(r))
    db.commit(); db.close()

def fabriquer(ICI):
    ICI = pathlib.Path(ICI)
    # ---- référentiels fictifs ----
    salles = [('Salle des fêtes', 'Bellecombe'), ('Médiathèque', 'Bellecombe'), ('Mairie annexe', 'Saint-Fictif'), ('Espace jeunes', 'Valfleuri')]
    noms = ['Alice Martin', 'Bruno Petit', 'Chloé Durand', 'David Leroy', 'Emma Roux', 'Farid Benali', 'Gaëlle Morel', 'Hugo Fournier']
    catalogue = ['12 - Tablette débutants', '13 - Smartphone', '14 - Démarches en ligne', '21 - Messagerie']
    volontaires = ['Justin', 'Mathis', 'Léa']
    P = ['Présent', 'Absent', 'Excusé']
    S = ['Planifié', 'Réalisé', 'Annulé']
    cols_at = [('Date', 'Date'), ('Horaires', 'Text'), ('Salle', 'Ref:Salles_Ateliers', {'vis': 'Nom_Salle'}), ('Commune_atelier', 'Text', {'label': 'Commune atelier'}),
               ('Statut_de_l_atelier', 'Choice', {'label': "Statut de l'atelier", 'choices': S}), ('Nom_atelier', 'Ref:Catalogue', {'label': 'Nom atelier', 'vis': 'Nom'}),
               ('Mediateur', 'Choice', {'label': 'Médiateur', 'choices': ['Paul', 'Nina']}), ('Volontaire', 'Ref:Volontaires', {'vis': 'Nom'})]
    for n in range(1, 11):
        cols_at.append(('Participant_%d' % n, 'Ref:Habitants', {'label': 'Participant %d' % n, 'vis': 'Nom'}))
        cols_at.append(('Presenteisme_%d' % n, 'Choice', {'label': '%d Présentéisme' % n, 'choices': P}))
    cols_at.append(('Nb_participants', 'Int', {'label': 'Nb participants', 'formula': 'len([1])'}))
    def ligne_at(d, h, salle, com, st, at, med, vol, parts):
        r = [epoch(d), h, salle, com, st, at, med, vol]
        for n in range(10):
            p = parts[n] if n < len(parts) else (0, None)
            r += [p[0], p[1]]
        return r + [0]
    rows_at = [
        ligne_at(dt.date(2024, 3, 5), '14h-16h', 1, 'Bellecombe', 'Réalisé', 1, 'Paul', 1, [(1, 'Présent'), (2, 'Absent')]),
        ligne_at(dt.date(2024, 3, 12), '10h-12h', 3, 'Saint-Fictif', 'Réalisé', 2, 'Nina', 2, [(3, 'Présent')]),
    ]
    creer_grist(ICI / 'base-ateliers-fictive.grist', [
        ('Ateliers_2', cols_at, rows_at),
        ('Salles_Ateliers', [('Nom_Salle', 'Text', {'label': 'Nom Salle'}), ('Commune_salle', 'Text', {'label': 'Commune salle'})], salles),
        ('Habitants', [('Nom', 'Text')], [(n,) for n in noms]),
        ('Catalogue', [('Nom', 'Text')], [(n,) for n in catalogue]),
        ('Volontaires', [('Nom', 'Text')], [(n,) for n in volontaires]),
    ])

    # ---- classeur Excel fictif des ateliers ----
    wb = Workbook(); ws1 = wb.active; ws1.title = 'Ateliers 2024'; ws2 = wb.create_sheet('Ateliers 2023'); wb.create_sheet('Notes')
    tetes = ['Date', 'Horaires', 'Salle', 'Commune atelier', "Statut de l'atelier", 'Nom atelier', 'Médiateur', 'Volontaires']
    for n in range(1, 11): tetes += ['Participant %d' % n, '%d Présentéisme' % n]
    tetes += ['Remarques', 'Total']
    for ws in (ws1, ws2): ws.append(tetes)
    def L(d, h, salle, com, st, at, med, vol, parts, rem=''):
        r = [d, h, salle, com, st, at, med, vol]
        for n in range(10):
            p = parts[n] if n < len(parts) else ('', '')
            r += [p[0], p[1]]
        return r + [rem, None]
    lignes24 = [
        L(dt.date(2024, 3, 5), '14h-16h', 'Salle des fêtes', 'Bellecombe', 'Réalisé', '12 - Tablette débutants', 'Paul', 'Justin', [('Alice Martin', 'Présent'), ('Bruno Petit', 'Présent')]),   # déjà dans Grist, écart de présence
        L('12/03/2024', '10h-12h', 'Mairie annexe', 'Saint-Fictif', 'réalisé', '13 Smartphone', 'Nina', 'Mathis', [('chloe durand', 'present')]),       # date texte, casse
        L(dt.date(2024, 4, 2), '14h-16h', 'Médiathèque', 'Valfleuri', 'Réalisé', '14 Démarches', 'Paul', 'Justin/Mathis', [('David Leroy', 'Présent'), ('', ''), ('Inconnu Total', 'Présent')], '=cmd|calc'),  # salle autre commune, trou, inconnu, multi volontaire, injection
        L(dt.date(2024, 4, 2), '14h-16h', 'Médiathèque', 'Valfleuri', 'Réalisé', '14 Démarches', 'Paul', 'Justin', [('David Leroy', 'Présent')]),   # doublon de clé
        L(dt.date(2024, 5, 7), '9h-11h', 'Gymnase', 'Bellecombe', 'Planifié', '21 - Messagerie', 'Nina', 'Léa', [('Emma Roux', ''), ('Farid Benali', ''), ('<img src=x onerror=window.__xss=1>', '')]),   # planifié passé, salle inconnue, valeur piégée
        L(None, '', 'Salle des fêtes', 'Bellecombe', '', '', '', '', [('Hugo Fournier', 'Présent')]),   # sans date
        L('31/02/2024', '9h', 'Espace jeunes', 'Valfleuri', 'Annulé', '13 - Smartphone', 'Paul', '', []),  # date impossible
    ]
    for r in lignes24: ws1.append(r)
    for i in range(2, 2 + len(lignes24)):
        ws1.cell(row=i, column=len(tetes)).value = '=COUNTA(I%d:Z%d)' % (i, i)
        if isinstance(ws1.cell(row=i, column=1).value, dt.date): ws1.cell(row=i, column=1).number_format = 'DD/MM/YYYY'
    ws2.append(L(dt.date(2023, 11, 14), '14h-16h', 'Salle des fêtes', 'Bellecombe', 'Réalisé', '21 Messagerie', 'Paul', 'Léa', [('Gaëlle Morel', 'Présent'), ('Gaelle Morel', 'Présent')]))
    ws2.cell(row=2, column=1).number_format = 'DD/MM/YYYY'
    for row in ws1.iter_rows():
        for c in row:
            if isinstance(c.value, str) and c.value.startswith('=cmd'): c.data_type = 's'
    wb.save(ICI / 'ateliers-fictifs.xlsx')

    # ---- cas générique : suivi d'équipements, titres renommés ----
    creer_grist(ICI / 'base-equipements-fictive.grist', [
        ('Equipements', [('Repere', 'Text', {'label': 'Repère'}), ('Site', 'Ref:Sites', {'vis': 'Nom'}), ('Mise_en_service', 'Date', {'label': 'Mise en service'}),
                         ('Puissance_kW', 'Numeric', {'label': 'Puissance kW'}), ('Sous_contrat', 'Bool', {'label': 'Sous contrat'}), ('Etat', 'Choice', {'label': 'État', 'choices': ['Bon', 'Moyen', 'Mauvais']}),
                         ('Familles', 'ChoiceList', {'choices': ['Chauffage', 'Ventilation', 'Sécurité']}), ('Age', 'Numeric', {'label': 'Âge', 'formula': '1'})],
         [('CH-01', 1, epoch(dt.date(2015, 6, 1)), 120.0, 1, 'Bon', '["L","Chauffage"]', 0)]),
        ('Sites', [('Nom', 'Text')], [('Collège Jean Moulin',), ('Gymnase Nord',), ('Hôtel du Département',)]),
    ])
    wb = Workbook(); ws = wb.active; ws.title = 'Inventaire'
    ws.append(['Inventaire fictif des équipements'])
    ws.append(['Repère', 'Bâtiment', 'Mise en service', 'Puissance (kW)', 'Sous contrat ?', 'Etat', 'Familles', 'Commentaire'])
    ws.append(['CH-01', 'Collège Jean Moulin', dt.date(2015, 6, 1), 130, 'oui', 'Bon', 'Chauffage', ''])
    ws.append(['CH-02', 'college jean moulin', '01/09/2018', '45,5', 'non', 'bon', 'Chauffage; Ventilation', ''])
    ws.append(['VE-01', 'Gymnase Nrod', '2019-13-01', 'n/c', 'peut-être', 'Excellent', 'Ventilation, Désenfumage', '+SUM(A1)'])
    ws['C3'].number_format = 'DD/MM/YYYY'
    wb.save(ICI / 'equipements-fictifs.xlsx')
    return ICI


def fabriquer_atelier(D):
    """Classeurs piégés pour l'Atelier Excel : valeurs mal saisies, CSV Windows, fichier alourdi, gros fichier, deux versions.
    Numéros de téléphone de la tranche réservée aux œuvres de fiction (02 61 91)."""
    from openpyxl.styles import PatternFill
    D = pathlib.Path(D)
    # 1. classeur sale : accents cassés, téléphones, doublons, variantes, dates texte, HTML
    wb = Workbook(); ws = wb.active; ws.title = 'Suivi'
    ws.append(['Code', 'Nom', 'Commune', 'Téléphone', 'Date', 'Montant', 'SIRET', 'Courriel'])
    L = [
     ['A01', 'CollÃ¨ge fictif', 'Orléans', 261911256, '12/03/2024', '1 234,50', '73282932000074', 'a.b@exemple.fr'],
     ['A02', 'Gymnase  Nord ', 'ORLEANS', '02.61.91.12.57', dt.date(2024, 3, 14), 45.5, '73282932000075', 'sans-arobase.fr'],
     ['A03', '<img src=x onerror=window.__xss=1>', 'Orléans', '+33 2 61 91 12 58', dt.date(2024, 4, 2), 12, '732829320', 'x@y'],
     ['A04', 'Mairie', 'Orléans', '0261911259', dt.date(2024, 5, 2), 7, '73282932000074', 'c@exemple.fr'],
     ['A04', 'Mairie', 'Orléans', '0261911259', dt.date(2024, 5, 2), 7, '73282932000074', 'c@exemple.fr'],
     ['A05', 'Halle', 'Gien', '0261', dt.date(2024, 6, 2), 9, None, None],
    ]
    for r in L: ws.append(r)
    ws['I1'] = 'Total'
    for i in range(2, 8): ws.cell(i, 9).value = f'=F{i}*2'
    wb.save(D / 'atelier-sale.xlsx')
    # 2. CSV piégé
    (D / 'atelier-export.csv').write_bytes(('Code;Insee;Date;Montant;Note\n' '001;01004;03/04/2024;1 234,50;"a;b"\n' '002;45234;25/12/2024;12,00;=CMD()\n' '003;45000;31/01/2025;5,10;été\n').encode('cp1252'))
    # 3. lourd : lignes vides mises en forme
    wb = Workbook(); ws = wb.active; ws.title = 'Data'
    for i in range(1, 201): ws.append([i, f'nom {i}', i * 1.5])
    f = PatternFill('solid', fgColor='FFFF00')
    for i in range(400, 6000):
        for c in range(1, 12): ws.cell(i, c).fill = f
    wb.create_sheet('Vide'); s = wb.create_sheet('Ancien'); s['A1'] = 'x'; s.sheet_state = 'hidden'
    wb.save(D / 'atelier-lourd.xlsx')
    # 4. gros fichier à découper
    wb = Workbook(); ws = wb.active; ws.title = 'Lignes'; ws.append(['Id', 'Commune', 'Date', 'Valeur'])
    for i in range(1, 1001): ws.append([i, ['Gien', 'GIEN', 'Olivet', None][i % 4], dt.date(2024, 1 + i % 12, 3), i / 3])
    wb.save(D / 'atelier-gros.xlsx')
    # 5. deux versions
    for nom, mod in (('avant', 0), ('apres', 1)):
        wb = Workbook(); ws = wb.active; ws.append(['Code', 'Nom', 'Montant'])
        for i in range(1, 51):
            if mod and i == 10: continue
            ws.append([f'C{i:03d}', f'Nom {i}', i * 10 + (5 if mod and i == 20 else 0)])
        if mod: ws.insert_rows(3); [ws.cell(3, k + 1, v) for k, v in enumerate(['C999', 'Nouveau', 1])]
        wb.save(D / f'atelier-{nom}.xlsx')
    return D
