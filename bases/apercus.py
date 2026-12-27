# SPDX-License-Identifier: EUPL-1.2
"""Refait l'aperçu de chaque base (apercu.png, 800 × 500) d'après la page d'essai. Demande playwright et Pillow.

    python3 bases/apercus.py [base …]
"""
import functools
import http.server
import json
import pathlib
import sys
import threading

from PIL import Image
from playwright.sync_api import sync_playwright

ICI = pathlib.Path(__file__).resolve().parent
# la page la plus parlante de chaque base, et le geste qui la rend parlante
VUES = {'subventions': ('SUIVRE LES DOSSIERS', None), 'relation-communes': ('Guichet unique', 'Voir une organisation'), 'achats-stock-budget': ('Tableau de bord', None), 'batiments-maintenance': ('Carte des sites', None),
        'ateliers-permanences': ('Statistiques et cartes', None), 'sante-etudiants-professionnels': ('Guichet unique', None), 'planning-equipe': ('Planning de l’équipe', None), 'conventions-contrats': ('Guichet unique', None),
        'pret-materiel': ('Guichet unique', None), 'parc-vehicules': ('Guichet unique', None), 'budget-collectivite': ('Budget · directions', None)}


class Muet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main():
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Muet, directory=str(ICI.parent))); threading.Thread(target=s.serve_forever, daemon=True).start()
    with sync_playwright() as pw:
        n = pw.chromium.launch()
        for i in sys.argv[1:] or [c['id'] for c in json.loads((ICI / 'catalogue.json').read_text(encoding='utf-8'))]:
            page, geste = VUES[i]; p = n.new_page(viewport={'width': 1560, 'height': 960}, locale='fr-FR', timezone_id='Europe/Paris', reduced_motion='reduce')
            p.goto(f'http://127.0.0.1:{s.server_port}/essayer/?base={i}'); p.wait_for_selector('#attente', state='hidden', timeout=90000)
            g = next(f for f in p.frames if '/grist.html' in f.url); g.click(f'.test-treeview-itemHeader:has-text("{page}")'); p.wait_for_timeout(5000)
            w = next(f for f in p.frames if '/ecran.html' in f.url)
            for t in ('Fermer', 'Passer la visite'):
                b = w.query_selector(f'dialog[open] >> text="{t}"') or w.query_selector(f'[role=dialog] >> text="{t}"')
                if b and b.is_visible():
                    b.click(); p.wait_for_timeout(300)
            if i == 'budget-collectivite':
                w.fill('#q-dir', 'infrastructures'); p.wait_for_timeout(300); w.evaluate("[...document.querySelectorAll('.dirs button')].find(x => !x.hidden).click()"); p.wait_for_timeout(500)
                w.evaluate("(document.querySelector('#visite [data-visite=fin]') || {click(){}}).click()")
            elif geste:
                w.click(f'text="{geste}"'); p.wait_for_timeout(800); w.click('text=/Commune de Chavent/'); p.wait_for_timeout(500)
            p.wait_for_timeout(1500); f = ICI / i / 'apercu.png'; f.parent.mkdir(exist_ok=True)
            e = w.frame_element(); e.screenshot(path=str(f)); im = Image.open(f).convert('RGB'); L = im.width; H = min(im.height, round(L * 5 / 8))
            im.crop((0, 0, L, H)).resize((800, round(H * 800 / L)), Image.LANCZOS).quantize(192, kmeans=2).save(f); print(i, im.size, f.stat().st_size // 1024, 'ko'); p.close()
        n.close()
    s.shutdown()


if __name__ == '__main__':
    main()
