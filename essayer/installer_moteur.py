# SPDX-License-Identifier: EUPL-1.2
"""Installe dans essayer/moteur/ la partie utile de grist-static (Grist Labs, Apache 2.0) : Grist entier, dans le navigateur, sans serveur.
Version figée et empreinte vérifiée : la page d'essai n'appelle aucun site extérieur pour fonctionner.
À relancer seulement pour changer de version : modifier VERSION et EMPREINTE, puis passer tests/test_essayer.py.

    python3 essayer/installer_moteur.py [archive.tgz]
"""
import base64
import hashlib
import pathlib
import re
import shutil
import sys
import tarfile
import tempfile
import urllib.request

VERSION, EMPREINTE = '0.1.6', 'E8vOLX+eCcR39sloeabJFZe4JGVDvZKVzxyfeBnK/VILp5R25Bcml64iGsPccMnSglkTt1i8O7wjci1uPySb7g=='     # npm view grist-static@VERSION dist.integrity
SORTIE = pathlib.Path(__file__).resolve().parent / 'moteur'
GARDER = re.compile(r'''(latest\.js|grist-plugin-api\.js|bundle\.css|hljs\.default\.css|custom-widget\.html
 |(main|GristDoc|webworker|plotly|search|viewpane|emojipicker|usermanager|AirtableImport|_\w+|\d+)\.bundle\.js|icons/icons\.css|img/(gplaypattern|grist|logo-grist)\.png|img/empty-widget\.svg|locales/(en|fr)\.(client|server)\.json
 |jquery/dist/jquery\.min\.js|jqueryui/jquery-ui\.min\.js|jqueryui/themes/smoothness/(jquery-ui\.css|images/.*)|bootstrap-datepicker/dist/(css/bootstrap-datepicker3\.min\.css|js/bootstrap-datepicker\.min\.js)
 |sql\.js/dist/sql-wasm-debug\.wasm|sql\.js/LICENSE|pipe/packages/.*|pipe/pyodide/(pyodide.*|python_stdlib\.zip))$''', re.X)
ECARTER = re.compile(r'\.map$|/(LICENSE|README|package)[^/]*\.json$')


def main():
    t = pathlib.Path(sys.argv[1]).read_bytes() if len(sys.argv) > 1 else urllib.request.urlopen(f'https://registry.npmjs.org/grist-static/-/grist-static-{VERSION}.tgz', timeout=300).read()
    if base64.b64encode(hashlib.sha512(t).digest()).decode() != EMPREINTE:
        print('Empreinte différente : archive refusée, rien n\'a été modifié.'); return 1
    with tempfile.TemporaryDirectory() as d:
        a = pathlib.Path(d) / 'a.tgz'; a.write_bytes(t); n = pathlib.Path(d) / 'moteur'; L = {}
        with tarfile.open(a) as z:
            for m in z.getmembers():
                f = m.name.split('/', 1)[1]; f = 'LICENSE.txt' if f == 'LICENSE.txt' else f[5:] if f.startswith('dist/') else ''
                if m.isfile() and '..' not in f and f and (f == 'LICENSE.txt' or GARDER.match(f)) and not ECARTER.search(f):
                    o = z.extractfile(m).read(); p = n / f; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(o); L[f] = hashlib.sha256(o).hexdigest()
        (n / 'EMPREINTES.sha256').write_text(''.join(f'{h}  {f}\n' for f, h in sorted(L.items())), encoding='utf-8')
        (n / 'VERSION').write_text(f'grist-static {VERSION}\n', encoding='utf-8')
        shutil.rmtree(SORTIE, ignore_errors=True); shutil.copytree(n, SORTIE)
    print(f'grist-static {VERSION} : {len(L)} fichiers, {sum(p.stat().st_size for p in SORTIE.rglob("*") if p.is_file()) / 1e6:.0f} Mo'); return 0


if __name__ == '__main__':
    sys.exit(main())
