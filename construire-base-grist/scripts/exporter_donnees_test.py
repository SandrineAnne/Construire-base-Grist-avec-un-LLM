# SPDX-License-Identifier: EUPL-1.2
"""Exporte les données FICTIVES d'un prototype Grist pour le banc d'essai des widgets.

Usage : python3 exporter_donnees_test.py <prototype.grist> [--dossier test]

Écrit dans le dossier :
  - donnees.json : chaque table au format de fetchTable ({"id": [...], "Colonne": [...]}) ;
  - types.json   : le type de chaque colonne ({"Table": {"Colonne": "Date"}}).
Les colonnes de formule sont exportées avec leur valeur calculée, comme Grist les envoie aux widgets.

À utiliser uniquement sur un prototype rempli de données fictives : le fichier exporté
contient toutes les valeurs. Ne jamais l'utiliser sur une base contenant des données réelles.
"""
import argparse
import json
import pathlib
import sqlite3
import sys


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('fichier')
    ap.add_argument('--dossier', default='test')
    a = ap.parse_args()
    c = sqlite3.connect(f'file:{a.fichier}?mode=ro', uri=True)
    sortie = pathlib.Path(a.dossier)
    sortie.mkdir(parents=True, exist_ok=True)
    donnees, types = {}, {}
    for tid, t in c.execute('select id, tableId from _grist_Tables'):
        cols = [(cid, typ) for cid, typ in c.execute(
            "select colId, type from _grist_Tables_column where parentId = ? and colId not like 'gristHelper%'", (tid,))]
        try:
            lignes = c.execute(f'select id, {", ".join(chr(34) + x + chr(34) for x, _ in cols)} from "{t}" order by id').fetchall() if cols else []
        except sqlite3.OperationalError:
            continue
        d = {'id': [r[0] for r in lignes]}
        for i, (cid, typ) in enumerate(cols, 1):
            vals = []
            for r in lignes:
                v = r[i]
                if isinstance(v, bytes):
                    v = None                       # valeurs complexes (listes encodées) : non reprises
                elif typ.startswith('RefList') and isinstance(v, str):
                    try:
                        v = ['L'] + json.loads(v)
                    except ValueError:
                        pass
                elif typ in ('ChoiceList', 'Attachments') and isinstance(v, str) and v.startswith('['):
                    v = ['L'] + json.loads(v)
                elif typ == 'Bool' and v is not None:
                    v = bool(v)
                vals.append(v)
            d[cid] = vals
        donnees[t] = d
        types[t] = {cid: typ.split(':')[0] for cid, typ in cols}
    (sortie / 'donnees.json').write_text(json.dumps(donnees, ensure_ascii=False), encoding='utf-8')
    (sortie / 'types.json').write_text(json.dumps(types, ensure_ascii=False), encoding='utf-8')
    print(f"{len(donnees)} tables exportées dans {sortie}/donnees.json et {sortie}/types.json")
    return 0


if __name__ == '__main__':
    sys.exit(main())
