# SPDX-License-Identifier: EUPL-1.2
"""Vérifie que le code enregistré dans Grist est bien celui qui a été testé.

Usage : python3 verifier_widgets.py <document.grist> SECTION=fichier.html [SECTION=fichier.html ...]
  ex. python3 verifier_widgets.py prototype.grist 35=fiche-atelier.compact.html 50=stats.compact.html

Le document est téléchargé APRÈS l'envoi du code (lien de téléchargement du connecteur ou menu de partage).
Pour chaque widget Widget Creator (numéro de section), compare le code enregistré avec le fichier local.
Les écritures \\uXXXX sont ramenées au caractère qu'elles désignent des deux côtés : le connecteur peut
les décoder à l'envoi, sans effet sur le fonctionnement.
Affiche IDENTIQUE, ou DIFFÉRENT avec les premières lignes qui diffèrent. Code de sortie 1 en cas d'écart.
"""
import difflib
import json
import re
import sqlite3
import sys


def normaliser(texte: str) -> str:
    return re.sub(r'\\u([0-9a-fA-F]{4})', lambda m: chr(int(m.group(1), 16)), texte)


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__)
        return 1
    c = sqlite3.connect(f'file:{sys.argv[1]}?mode=ro', uri=True)
    ecart = False
    for paire in sys.argv[2:]:
        sid, _, fichier = paire.partition('=')
        ligne = c.execute('select options from _grist_Views_section where id = ?', (int(sid),)).fetchone()
        code = json.loads(ligne[0] or '{}').get('html') if ligne else None
        if code is None:
            print(f'{sid} {fichier} : aucun code Widget Creator dans cette section')
            ecart = True
            continue
        local = normaliser(open(fichier, encoding='utf-8').read())
        code = normaliser(code)
        if code == local:
            print(f'{sid} {fichier} : IDENTIQUE ({len(code)} caractères)')
        else:
            ecart = True
            print(f'{sid} {fichier} : DIFFÉRENT ({len(code)} caractères enregistrés, {len(local)} en local)')
            for d in list(difflib.unified_diff(local.split('\n'), code.split('\n'), 'local', 'Grist', lineterm='', n=0))[:12]:
                print('   ', d[:200])
            if '\n' not in local:
                i = next((k for k, (x, y) in enumerate(zip(local, code)) if x != y), min(len(local), len(code)))
                print(f'    premier écart au caractère {i} : local « {local[max(0, i - 40):i + 40]} »')
                print(f'                                 Grist « {code[max(0, i - 40):i + 40]} »')
    return 1 if ecart else 0


if __name__ == '__main__':
    sys.exit(main())
