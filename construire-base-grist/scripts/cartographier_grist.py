# SPDX-License-Identifier: EUPL-1.2
"""Cartographie la structure d'une base Grist existante (.grist) avant une refonte.

Usage : python3 cartographier_grist.py <ancienne_base.grist> [--sortie carte.md]
        python3 cartographier_grist.py <fichier reçu.grist> --vide      AVANT TOUTE LECTURE : le fichier est-il vraiment sans données ?

Lit uniquement la structure (tables, colonnes, formules, références, pages, widgets) et
compte les lignes : aucune valeur saisie n'est affichée. Repère les structures à refondre :
  - groupes de colonnes répétées (Participant_1…Participant_10, Atelier_4_2 + Date_4_2…) ;
  - table « fourre-tout » (une liste de valeurs par colonne, citée par des références
    qui affichent des colonnes différentes) ;
  - références qui pointent vers cette table, et listes de choix qui désignent des personnes ;
  - valeurs écrites en dur dans les formules (courriels, téléphones) ;
  - colonnes saisies qui portent un nom de calcul (Nombre_, Nb_, Est_, Derniere_, Verif_…) ;
  - widgets personnalisés et colonnes qu'ils utilisent (à reprendre dans la refonte) ;
  - pages qui montrent plusieurs affichages.
Le résultat (Markdown) sert de base à la fiche de cadrage de la refonte
(references/refonte-base-existante.md). Lecture seule : le document n'est jamais modifié.
"""
import argparse
import collections
import json
import pathlib
import re
import sqlite3
import sys

CALCUL = re.compile(r'^(nombre|nb|est|derniere|dernier|premiere|premier|c1ere|total|verif|a_participe|ateliers_en|taux|somme|moyenne)', re.I)
COURRIEL = re.compile(r'[\w.+-]+@[\w-]+\.[\w.-]+')
TELEPHONE = re.compile(r'\b0[1-9](?:[ .]?\d{2}){4}\b')


PERSONNE = re.compile(r'(^|_)(nom|noms|prenom|prenoms|mail|mel|courriel|email|tel|telephone|portable|mobile|adresse|naissance|commentaires?|remarques?|observations?|message|suivi|notes?)(_|$)', re.I)
COMMENT_VIDER = ('Pour une copie vraiment vide : dans Grist, menu de partage, « Dupliquer le document », cocher « Comme modèle », puis télécharger cette copie. '
                 'Un fichier nommé « structure » peut être rempli : seul ce contrôle le dit.')


def est_vide(c) -> int:
    """Compte les lignes et les cases remplies, sans lire ni afficher une valeur. 0 : vide ; 3 : le fichier porte des données."""
    T = [(i, t) for i, t, s in c.execute('select id, tableId, summarySourceTable from _grist_Tables') if not s and t != 'GristDocTour']
    n = {t: c.execute(f'select count(*) from "{t}"').fetchone()[0] for _, t in T}; pleines = {t: k for t, k in n.items() if k}
    h = sum(c.execute(f'select count(*) from "{t}"').fetchone()[0] for (t,) in c.execute("select name from sqlite_master where name = '_gristsys_ActionHistory'"))
    if not pleines:
        print('VIDE : aucune ligne dans aucune table. La structure peut être lue.' + (f' Il reste {h} actions d\'historique : retélécharger sans l\'historique (scripts/nettoyer_modele.py).' if h > 1 else '')); return 0
    print(f'PAS VIDE : {sum(pleines.values())} lignes dans {len(pleines)} table(s) : ' + ', '.join(f'{t} ({k})' for t, k in sorted(pleines.items(), key=lambda x: -x[1])[:8]) + '.')
    P = []
    for i, t in T:
        for (col,) in c.execute("select colId from _grist_Tables_column where parentId = ? and isFormula = 0 and colId not like 'gristHelper%'", (i,)).fetchall():
            if n[t] and PERSONNE.search(col):
                k = c.execute(f'select count(*) from "{t}" where "{col}" is not null and "{col}" not in (\'\', 0)').fetchone()[0]
                if k:
                    P.append(f'{t}.{col} ({k})')
    if P:
        print('Des personnes y sont probablement citées, cases remplies : ' + ', '.join(P[:14]) + (f' et {len(P) - 14} autres colonnes' if len(P) > 14 else '') + '.')
    print('S\'arrêter ici : ne rien lire d\'autre, ne rien copier, le dire tout de suite à la personne. ' + COMMENT_VIDER); return 3


def motif(col_id: str) -> str:
    """Remplace les numéros et codes d'un identifiant de colonne par « # »."""
    return re.sub(r'(?<=_)(\d+[A-Za-z]?\d*)(?=_|$)', '#', re.sub(r'^c(\d+)_', 'c#_', col_id))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('fichier')
    ap.add_argument('--sortie', help='fichier Markdown à écrire (sinon affichage)')
    ap.add_argument('--vide', action='store_true', help='dit seulement si le fichier est sans données, puis s\'arrête')
    a = ap.parse_args()
    chemin = pathlib.Path(a.fichier)
    if chemin.read_bytes()[:15] != b'SQLite format 3':
        print("Ce fichier n'est pas un document Grist.")
        return 2
    c = sqlite3.connect(f'file:{chemin}?mode=ro', uri=True)
    if a.vide:
        return est_vide(c)
    tables = {i: t for i, t, s in c.execute('select id, tableId, summarySourceTable from _grist_Tables') if not s}
    cols = {}
    for cid, parent, col, typ, isf, form, label, wo, vis in c.execute(
            "select id, parentId, colId, type, isFormula, formula, label, widgetOptions, visibleCol from _grist_Tables_column "
            "where colId not like 'gristHelper%' and colId != 'manualSort'"):
        if parent in tables:
            cols[cid] = dict(table=tables[parent], col=col, type=typ, formule=bool(isf) and bool(form), trigger=(not isf) and bool(form),
                             vide=bool(isf) and not form, f=form or '', label=label, wo=wo or '', vis=vis)
    par_table = collections.defaultdict(list)
    for v in cols.values():
        par_table[v['table']].append(v)
    L = ['# Cartographie de la base existante', '', f'Fichier : `{chemin.name}` (structure seulement, aucune valeur affichée).', '']

    # 1. Tables
    L += ['## Tables', '', '| Table | Lignes | Colonnes saisies | Formules | Références sortantes |', '|---|---|---|---|---|']
    for t in sorted(par_table):
        n = c.execute(f'select count(*) from "{t}"').fetchone()[0]
        v = par_table[t]
        refs = sorted({x['type'].split(':', 1)[1] for x in v if x['type'].startswith(('Ref:', 'RefList:'))})
        L.append(f"| {t} | {n} | {sum(1 for x in v if not x['formule'])} | {sum(1 for x in v if x['formule'])} | {', '.join(refs) or '—'} |")

    # 2. Groupes répétés
    L += ['', '## Colonnes répétées (à transformer en lignes d\'une table d\'événements ou de liaison)', '']
    trouve = False
    for t in sorted(par_table):
        g = collections.defaultdict(list)
        for x in par_table[t]:
            m = motif(x['col'])
            if m != x['col']:
                g[m].append(x['col'])
        groupes = {m: v for m, v in g.items() if len(v) >= 3}
        if groupes:
            trouve = True
            L.append(f'**{t}**')
            for m, v in sorted(groupes.items(), key=lambda kv: -len(kv[1])):
                L.append(f'- `{m}` × {len(v)} (ex. {", ".join(v[:4])}{"…" if len(v) > 4 else ""})')
            L.append('')
    if not trouve:
        L.append('Aucun groupe de 3 colonnes ou plus.')

    # 3. Références, table fourre-tout
    L += ['', '## Références', '', '| Table.colonne | Vers | Colonne affichée |', '|---|---|---|']
    affichees = collections.defaultdict(set)
    lignes = collections.OrderedDict()
    for x in cols.values():
        if x['type'].startswith(('Ref:', 'RefList:')):
            cible = x['type'].split(':', 1)[1]
            vis = cols.get(x['vis'], {}).get('col', 'id')
            affichees[cible].add(vis)
            cle = (x['table'], motif(x['col']), cible, vis)
            lignes.setdefault(cle, []).append(x['col'])
    for (t, m, cible, vis), v in lignes.items():
        nom = v[0] if len(v) == 1 else f'{m} (× {len(v)})'
        L.append(f"| {t}.{nom} | {cible} | {vis} |")
    fourre = [t for t, s in affichees.items() if len(s) >= 2]
    if fourre:
        L += ['', '**Table(s) fourre-tout probable(s)** (citées en affichant des colonnes différentes : une liste par colonne) : '
              + ', '.join(f'{t} ({", ".join(sorted(affichees[t]))})' for t in fourre)
              + '. À éclater en une table de référence par liste.']

    # 4. Listes de choix
    L += ['', '## Listes de choix (vérifier si certaines désignent des personnes ou des lieux : en faire des références)', '']
    for x in cols.values():
        if x['type'] in ('Choice', 'ChoiceList'):
            try:
                n = len(json.loads(x['wo']).get('choices', []))
            except (ValueError, AttributeError):
                n = 0
            L.append(f"- {x['table']}.{x['col']} : {n} choix")

    # 5. Formules à valeurs en dur
    dur = [x for x in cols.values() if x['formule'] and (COURRIEL.search(x['f']) or TELEPHONE.search(x['f']))]
    L += ['', '## Valeurs écrites en dur dans des formules (à ranger dans une table)', '']
    L += [f"- {x['table']}.{x['col']} : {len(COURRIEL.findall(x['f']))} courriel(s), {len(TELEPHONE.findall(x['f']))} téléphone(s)" for x in dur] or ['Aucune.']

    # 6. Colonnes saisies au nom de calcul
    calc = [x for x in cols.values() if not x['formule'] and not x['vide'] and CALCUL.match(x['col'])]
    L += ['', '## Colonnes saisies qui portent un nom de calcul (à remplacer par des formules ?)', '']
    L += [f"- {x['table']}.{x['col']} ({x['type']})" for x in calc] or ['Aucune.']

    # 7. Widgets
    L += ['', '## Widgets personnalisés', '']
    tous = {x['col'] for x in cols.values()}
    w = 0
    for sid, tref, titre, opts in c.execute("select id, tableRef, title, options from _grist_Views_section where parentKey in ('custom', 'creator')"):
        try:
            o = json.loads(opts or '{}')
        except ValueError:
            o = {}
        try:
            cv = json.loads(o['customView']) if isinstance(o.get('customView'), str) else (o.get('customView') or {})
        except ValueError:
            cv = {}
        wo = cv.get('widgetOptions') if isinstance(cv.get('widgetOptions'), dict) else {}
        # Widget Creator : code dans options.html ; « Custom widget builder » : widgetOptions._html et _js
        html = o.get('html') or ((wo.get('_html') or '') + '\n' + (wo.get('_js') or '')).strip()
        acces = cv.get('access', '')
        acces = {4: 'full', 2: 'read table', 1: 'none'}.get(acces, acces)
        genre = 'Widget Creator' if o.get('html') else ('Custom widget builder' if wo.get('_html') else (cv.get('url') or (cv.get('widgetDef') or {}).get('name') or 'externe'))
        utilisees = sorted(cc for cc in tous if len(cc) > 2 and re.search(r'(?<![\w$])' + re.escape(cc) + r'(?!\w)', html))
        w += 1
        L.append(f"- section {sid} « {titre or 'sans titre'} » (table {tables.get(tref, '?')}, {genre}) : {len(html)} caractères de code"
                 f"{', accès ' + acces if acces else ''} ; {len(utilisees)} colonnes citées dans le code"
                 + (f" : {', '.join(utilisees[:25])}{'…' if len(utilisees) > 25 else ''}" if utilisees else ''))
    if not w:
        L.append('Aucun.')

    # 8. Pages
    L += ['', '## Pages', '', '| Page | Niveau | Affichages |', '|---|---|---|']
    for nom, ind, vid in c.execute('select v.name, p.indentation, v.id from _grist_Pages p join _grist_Views v on p.viewRef = v.id order by p.pagePos'):
        n = c.execute('select count(*) from _grist_Views_section where parentId = ?', (vid,)).fetchone()[0]
        L.append(f"| {nom} | {ind} | {n}{' ⚠ plusieurs' if n > 1 else ''} |")
    texte = '\n'.join(L) + '\n'
    if a.sortie:
        pathlib.Path(a.sortie).write_text(texte, encoding='utf-8')
        print(f'Cartographie écrite dans {a.sortie}')
    else:
        sys.stdout.write(texte)
    return 0


if __name__ == '__main__':
    sys.exit(main())
