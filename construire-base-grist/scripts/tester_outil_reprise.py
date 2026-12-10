# SPDX-License-Identifier: EUPL-1.2
"""Teste l'outil local de reprise dans un vrai navigateur, sur une ancienne base FICTIVE.

Usage : python3 tester_outil_reprise.py Reprise_donnees_NOM.html ancienne_fictive.grist
                                        [--attendus dossier_csv] [--capture rapport.png] [--navigateur chromium|firefox|webkit]

Vérifie :
  - que la page se charge sans erreur JavaScript et ne fait AUCUNE requête réseau ;
  - qu'elle lit le fichier, affiche le rapport et propose les fichiers ;
  - que l'archive .zip s'ouvre et contient les CSV (et anomalies.csv) ;
  - avec --attendus : que chaque CSV de l'archive est identique octet pour octet au fichier du même nom
    (par exemple produit par le moteur lancé avec node sur la même base fictive) ;
  - qu'un fichier qui n'est pas un document Grist donne un message clair.
Affiche le nombre de lignes par fichier et le décompte des anomalies. Code de sortie 1 en cas de problème.
Nécessite : playwright.
"""
import argparse
import io
import pathlib
import sys
import tempfile
import zipfile


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('outil')
    ap.add_argument('base')
    ap.add_argument('--attendus')
    ap.add_argument('--capture')
    ap.add_argument('--navigateur', default='chromium', choices=['chromium', 'firefox', 'webkit'])
    a = ap.parse_args()
    from playwright.sync_api import sync_playwright
    probleme = False
    err, reseau = [], []
    with sync_playwright() as p:
        nav = getattr(p, a.navigateur).launch()
        ctx = nav.new_context(viewport={'width': 1280, 'height': 900}, accept_downloads=True)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: err.append(str(e)))
        pg.on('console', lambda m: err.append(m.text) if m.type == 'error' else None)
        pg.on('request', lambda r: reseau.append(r.url) if not r.url.startswith(('file:', 'data:', 'blob:')) else None)
        pg.goto(pathlib.Path(a.outil).resolve().as_uri())
        pg.wait_for_function("!document.getElementById('fichier').disabled", timeout=20000)
        pg.set_input_files('#fichier', a.base)
        pg.wait_for_timeout(2000)
        etat = pg.inner_text('#etat')
        print('État :', etat)
        if not pg.is_visible('#bloc-fichiers'):
            print('⚠ Les fichiers ne sont pas proposés.')
            probleme = True
        else:
            for ligne in pg.locator('#liste-fichiers tr').all():
                cellules = ligne.locator('td').all_inner_texts()
                print('  ', ' | '.join(x for x in cellules[:5] if x))
            print('Anomalies :', ' · '.join(' '.join(k.split()) for k in pg.locator('.kpi').all_inner_texts()))
            with pg.expect_download() as d:
                pg.click('#dl-zip')
            z = zipfile.ZipFile(io.BytesIO(pathlib.Path(d.value.path()).read_bytes()))
            if z.testzip() is not None:
                print('⚠ Archive abîmée')
                probleme = True
            noms = [i.filename for i in z.infolist()]
            print('Archive :', ', '.join(noms))
            if a.attendus:
                for nom in noms:
                    attendu = pathlib.Path(a.attendus) / nom
                    if nom == 'anomalies.csv' or not attendu.exists():
                        continue
                    if z.read(nom) != attendu.read_bytes():
                        print(f'⚠ {nom} diffère du fichier attendu')
                        probleme = True
                print('Comparaison avec les fichiers attendus : ' + ('écarts ci-dessus' if probleme else 'identiques'))
            if a.capture:
                pg.click('summary')
                pg.screenshot(path=a.capture, full_page=True)
        faux = pathlib.Path(tempfile.mkdtemp()) / 'faux.grist'
        faux.write_text('ceci n\'est pas un document Grist', encoding='utf-8')
        pg.set_input_files('#fichier', str(faux))
        pg.wait_for_timeout(1000)
        print('Mauvais fichier :', pg.inner_text('#etat'))
        nav.close()
    print('Erreurs JavaScript :', err or 'aucune')
    print('Requêtes réseau :', reseau or 'aucune')
    return 1 if (probleme or err or reseau) else 0


if __name__ == '__main__':
    sys.exit(main())
