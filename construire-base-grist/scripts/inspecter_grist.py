# SPDX-License-Identifier: EUPL-1.2
"""Inspecte un document Grist (.grist) et extrait le code de ses widgets Widget Creator.

Usage : python3 inspecter_grist.py <document.grist> [dossier_widgets]

Affiche la version de schéma, les tables (nombre de lignes), les pages (nombre d'affichages,
pour vérifier la règle « un seul affichage par page »), les widgets personnalisés, les
pièces jointes, et ce qu'il faut savoir AVANT DE PARTAGER le fichier : historique des actions
(il garde d'anciennes valeurs, même effacées), adresses de courriel présentes (comptes des
auteurs), langue et fuseau du document. Si un dossier est donné, y écrit le code HTML de
chaque widget Widget Creator.
Lecture seule : le document n'est jamais modifié.
"""
import json
import pathlib
import re
import sqlite3
import sys


def nom_fichier(titre: str, ident: int) -> str:
    base = re.sub(r'[^a-z0-9]+', '-', titre.lower().encode('ascii', 'ignore').decode()).strip('-') or 'widget'
    return f'widget_{ident}_{base[:50]}.html'


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    chemin = pathlib.Path(sys.argv[1])
    if chemin.read_bytes()[:15] != b'SQLite format 3':
        print("Ce fichier n'est pas un document Grist (le serveur a peut-être renvoyé une erreur) :")
        print(chemin.read_bytes()[:200])
        return 2
    sortie = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else None
    c = sqlite3.connect(f'file:{chemin}?mode=ro', uri=True)
    print('Version de schéma :', c.execute('select schemaVersion from _grist_DocInfo').fetchone()[0])
    print('\nTables :')
    for (t,) in c.execute('select tableId from _grist_Tables where summarySourceTable = 0'):
        print(f'  {t:<28} {c.execute(f"select count(*) from \"{t}\"").fetchone()[0]:>6} lignes')
    print('\nPages :')
    for nom, n in c.execute('select v.name, count(s.id) from _grist_Views v join _grist_Views_section s on s.parentId = v.id group by v.id order by v.id'):
        print(f'  {nom:<40} {n} affichage(s){"   <-- plus d un affichage" if n > 1 else ""}')
    print('\nWidgets personnalisés :')
    for ident, titre, cle, options in c.execute("select id, title, parentKey, options from _grist_Views_section where parentKey in ('custom', 'creator')"):
        o = json.loads(options or '{}')
        vue = json.loads(o.get('customView') or '{}') if isinstance(o.get('customView'), str) else {}
        if cle == 'creator' and o.get('html'):
            info = f"Widget Creator, accès {vue.get('access', '?')}, {len(o['html']) // 1024} Ko"
            if sortie:
                sortie.mkdir(parents=True, exist_ok=True)
                f = sortie / nom_fichier(titre or '', ident)
                f.write_text(o['html'], encoding='utf-8')
                info += f' -> {f}'
        elif isinstance(vue.get('widgetOptions'), dict) and vue['widgetOptions'].get('_html'):
            # « Custom widget builder » : le code est rangé dans les options du widget (_html et _js)
            wo = vue['widgetOptions']
            code = wo['_html'] + ('\n<!-- partie JavaScript du builder -->\n<script>\n' + wo['_js'] + '\n</script>\n' if wo.get('_js') else '')
            info = f"Custom widget builder, {len(code) // 1024} Ko de code (à transposer en Widget Creator lors d'une refonte)"
            if sortie:
                sortie.mkdir(parents=True, exist_ok=True)
                f = sortie / nom_fichier(titre or '', ident)
                f.write_text(code, encoding='utf-8')
                info += f' -> {f}'
        else:
            info = f"widget externe {vue.get('widgetId') or vue.get('url') or ''}"
        print(f'  [{ident}] {titre} : {info}')
    print('\nPièces jointes :')
    try:
        pj = c.execute('select id, fileName, fileSize from _grist_Attachments').fetchall()
    except sqlite3.OperationalError:
        pj = []
    for ident, nom, taille in pj:
        print(f'  [{ident}] {nom} ({(taille or 0) // 1024} Ko)')
    if not pj:
        print('  aucune')
    print('\nAvant de partager ce fichier :')
    alerte = False
    try:
        nb, taille = c.execute('select count(*), coalesce(sum(length(body)), 0) from _gristsys_ActionHistory').fetchone()
    except sqlite3.OperationalError:
        nb, taille = 0, 0
    if nb:
        alerte = True
        print(f'  ⚠ historique : {nb} actions ({taille // 1024} Ko). Il conserve d\'anciennes valeurs, même supprimées.')
        print('    Retéléchargez le document SANS historique (menu de partage > Télécharger, option qui supprime l\'historique),')
        print('    ou, avec l\'API : /api/docs/{doc}/download?nohistory=true ; puis relancez cette inspection.')
    else:
        print('  historique : aucun')
    brut = chemin.read_bytes()
    domaines = sorted({m.split(b'@')[1].decode('ascii', 'ignore') for m in re.findall(rb'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}', brut)}
                      )
    domaines = [d for d in domaines if not d.startswith(('exemple.', 'example.'))]
    if domaines:
        alerte = True
        print(f'  ⚠ adresses de courriel trouvées (domaines : {", ".join(domaines)}) : comptes des auteurs ou données ; à vérifier avant tout partage externe.')
    try:
        fuseau, reglages = c.execute('select timezone, documentSettings from _grist_DocInfo').fetchone()
        langue = json.loads(reglages or '{}').get('locale', '?')
        print(f'  langue du document : {langue} · fuseau : {fuseau}' + ('   (conseil : fr-FR et Europe/Paris, dans Paramètres du document)' if langue != 'fr-FR' or fuseau != 'Europe/Paris' else ''))
    except (sqlite3.OperationalError, ValueError, TypeError):
        pass
    if not alerte:
        print('  rien à signaler')
    return 0


if __name__ == '__main__':
    sys.exit(main())
