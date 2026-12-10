# SPDX-License-Identifier: EUPL-1.2
"""Assemble l'outil local de reprise : UN fichier HTML autonome, sans connexion, à remettre à l'agent.

Usage :
  python3 assembler_outil_reprise.py conv.js --sqljs node_modules/sql.js/dist -o Reprise_donnees_NOM.html
        --titre "Reprise des données – NOM DE LA BASE" --nom-base "NOM DE LA BASE"
        [--sous-titre "…"] [--pied "Département du …"] [--zip Fichiers_reprise.zip]
        [--logo logo.png | logo.txt] [--coords communes.csv] [--fixes donnees.json]

- conv.js : le moteur de conversion écrit pour CETTE reprise (modèle : assets/reprise/conv-exemple-ateliers.js).
  Il expose Reprise.convert(db, opts) -> {files:[{name, table, rows, csv, bascule}], anomalies:[…], stats:{kpis:[[libellé, nombre]]}}
  et Reprise.anomaliesCsv(anomalies).
- --sqljs : dossier dist de sql.js (npm install sql.js@1.12.0) ; sql-wasm.js et sql-wasm.wasm sont embarqués.
- --coords : CSV avec les colonnes code_insee, nom, latitude_mairie, longitude_mairie
  (ex. assets/reprise/communes-45-coordonnees-mairie.csv) ; dans le moteur : opts.coords (« 45234 » -> [47.903, 1.909])
  et opts.coordsNoms (« Orléans » -> « 45234 »), pour retrouver une commune sans code INSEE.
- --fixes : autres données fixes (JSON) ajoutées à opts (correspondances, listes de codes…).
- --logo : image PNG/JPEG/SVG, ou fichier texte contenant déjà une adresse data:.

La page : Content-Security-Policy qui interdit toute connexion (connect-src 'none'), lecture du .grist dans le
navigateur (sql.js), rapport d'anomalies, un bouton par fichier CSV et un .zip de tous les fichiers.
Tester ensuite avec tester_outil_reprise.py.
"""
import argparse
import base64
import csv
import json
import mimetypes
import pathlib
import sys

ICI = pathlib.Path(__file__).resolve().parent
COQUE = ICI.parent / 'assets' / 'reprise' / 'page-outil-reprise.html'


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('conv')
    ap.add_argument('--sqljs', required=True)
    ap.add_argument('-o', '--sortie', required=True)
    ap.add_argument('--titre', required=True)
    ap.add_argument('--nom-base', required=True)
    ap.add_argument('--sous-titre', default="Conversion de l'ancienne base vers les fichiers d'import de la nouvelle base")
    ap.add_argument('--pied', default='Outil interne')
    ap.add_argument('--zip', default='Fichiers_reprise.zip')
    ap.add_argument('--logo')
    ap.add_argument('--coords')
    ap.add_argument('--fixes')
    a = ap.parse_args()

    page = COQUE.read_text(encoding='utf-8')
    dist = pathlib.Path(a.sqljs)
    sqljs = (dist / 'sql-wasm.js').read_text(encoding='utf-8')
    wasm = base64.b64encode((dist / 'sql-wasm.wasm').read_bytes()).decode()
    conv = pathlib.Path(a.conv).read_text(encoding='utf-8')
    fixes = json.loads(pathlib.Path(a.fixes).read_text(encoding='utf-8')) if a.fixes else {}
    if a.coords:
        coords, par_nom = {}, {}
        with open(a.coords, encoding='utf-8') as f:
            for ligne in csv.DictReader(f):
                code = (ligne.get('code_insee') or '').strip()
                lat = ligne.get('latitude_mairie') or ligne.get('latitude')
                lon = ligne.get('longitude_mairie') or ligne.get('longitude')
                if code and lat and lon:
                    coords[code] = [float(lat), float(lon)]
                    if ligne.get('nom'):
                        par_nom[ligne['nom'].strip()] = code
        fixes['coords'] = coords
        fixes['coordsNoms'] = par_nom      # secours quand l'ancienne base n'a pas de code INSEE
    logo = ''
    if a.logo:
        p = pathlib.Path(a.logo)
        if p.suffix.lower() == '.txt':
            src = p.read_text(encoding='utf-8').strip()
        else:
            src = f'data:{mimetypes.guess_type(p.name)[0] or "image/png"};base64,' + base64.b64encode(p.read_bytes()).decode()
        logo = f'  <img src="{src}" alt="Logo">\n'
    for nom, texte in (('sql.js', sqljs), ('conv.js', conv)):
        if '</script' in texte.lower():
            print(f'{nom} contient « </script » : impossible de l\'intégrer tel quel.')
            return 2
    def h(t):  # texte inséré dans le HTML
        return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    remplacements = [
        ('__LOGO_BLOC__', logo), ('__SQLJS__', sqljs), ('__CONV__', conv), ('__WASM__', wasm),
        ('__DONNEES_FIXES__', 'var DONNEES_FIXES = ' + json.dumps(fixes, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + ';'),
        ('__TITRE__', h(a.titre)), ('__SOUS_TITRE__', h(a.sous_titre)), ('__NOM_BASE__', h(a.nom_base)),
        ('__PIED__', h(a.pied)), ('__ZIP__', a.zip.replace("'", '')),
    ]
    for marque, valeur in remplacements:
        if marque not in page:
            print(f'Marque {marque} absente de la coque {COQUE}')
            return 2
        page = page.replace(marque, valeur)
    pathlib.Path(a.sortie).write_text(page, encoding='utf-8')
    print(f'{a.sortie} : {len(page) // 1024} Ko, autonome (aucune ressource extérieure).')
    return 0


if __name__ == '__main__':
    sys.exit(main())
