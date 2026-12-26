# SPDX-License-Identifier: EUPL-1.2
"""Fabrique les écrans de la base : un fichier HTML par page, à coller dans un widget Grist (Widget Creator, accès complet).

    python3 assembler.py                          écrit sortie/<ecran>.html pour chaque page de menu.json
    python3 assembler.py --types types.json       les colonnes livrées (scripts/exporter_donnees_test.py) : celles que le service ajoutera ensuite apparaîtront seules
    python3 assembler.py --publier <dossier>      écrit aussi <dossier>/ecrans/ : les écrans et versions.json, pour la mise à jour en un clic

Le réglage de chaque page est dans ecrans/. Les couleurs sont dans charte.css, une seule fois. La version et l'adresse sont dans reglages.json.
"""
import argparse, hashlib, json, pathlib, re, subprocess, sys
R = pathlib.Path(__file__).resolve().parent; L = lambda p: p.read_text(encoding='utf-8'); LIMITE = 64 * 1024
def court(code, nom):
    """Raccourcit si node et npx sont là ; sinon garde le code tel quel. La syntaxe est vérifiée dans les deux cas quand node existe."""
    try: r = subprocess.run(['npx', '--yes', 'terser@5.44.0', '--compress', 'passes=2,ecma=2020', '--mangle'], input=code, capture_output=True, text=True, timeout=120)
    except (FileNotFoundError, subprocess.TimeoutExpired): return code
    if r.returncode == 0: return r.stdout.strip()
    if 'SyntaxError' in r.stderr or 'Unexpected' in r.stderr: sys.exit(f'{nom} : faute dans le code.\n' + r.stderr[-400:])
    return code
def serrer(c):
    c = re.sub(r'/\*.*?\*/', '', c, flags=re.S); c = re.sub(r'\s*([{};,])\s*', r'\1', c); return re.sub(r'\s+', ' ', re.sub(r':\s+', ':', c)).replace(';}', '}').strip()
def fabriquer(types=None):
    G = json.loads(L(R / 'reglages.json')); M = json.loads(L(R / 'menu.json'))['pages']; css = serrer(L(R / 'charte.css') + L(R / 'moteur.css')); moteur = court(L(R / 'moteur.js'), 'moteur.js'); maj = court(L(R / 'maj.js'), 'maj.js'); (R / 'sortie').mkdir(exist_ok=True); P = []
    for m in M:
        q = L(R / 'ecrans' / (m['ecran'] + '.js')); connues = {t: list(types[t]) for t in re.findall(r"^\s*table: '(\w+)'", q, re.M) if types and t in types}; avec_maj = '__ADRESSE__' in q
        assert 'ECRAN({' in q, m['ecran'] + ' : ECRAN({ … }) absent'; q = q.replace('ECRAN({', 'ECRAN({ version: ' + json.dumps(G['version']) + (', connues: ' + json.dumps(connues) if connues else '') + ',', 1).replace('__ADRESSE__', G.get('adresse', '')).replace('__VERSION__', G['version']); t = re.search(r"nom: '((?:[^'\\]|\\.)+)'", q)[1]
        h = L(R / 'gabarit.html').replace('__TITRE__', t).replace('/*CSS*/', css).replace('/*MOTEUR*/', moteur + (';' + maj if avec_maj else '')).replace('/*PAGE*/', court(q, m['ecran'] + '.js')); b = h.encode(); assert len(b) <= LIMITE, f"{m['ecran']} : {len(b)} octets, plus de 64 Ko"; (R / 'sortie' / (m['ecran'] + '.html')).write_bytes(b); P.append(dict(titre=t, fichier=m['ecran'] + '.html', sha256=hashlib.sha256(b).hexdigest(), octets=len(b)))
    return G, P
def publier(site, G, P, types):
    """Garde les empreintes des versions passées : la page « Entretenir la base » reconnaît ainsi un écran modifié sur place."""
    O = pathlib.Path(site) / 'ecrans'; O.mkdir(parents=True, exist_ok=True); f = O / 'versions.json'; avant = {e['titre']: e for e in json.loads(L(f))['ecrans']} if f.exists() else {}; N = json.loads(L(R / 'nouveautes.json')); assert N[0]['version'] == G['version'], 'nouveautes.json : dire ce que change la version ' + G['version']
    for e in P: a = avant.get(e['titre'], {}); e['anciens'] = [x for x in dict.fromkeys(a.get('anciens', []) + ([a['sha256']] if a else [])) if x != e['sha256']][-40:]; (O / e['fichier']).write_bytes((R / 'sortie' / e['fichier']).read_bytes())
    f.write_text(json.dumps(dict(version=G['version'], date=N[0]['date'], dit=N[0]['dit'], ecrans=P, colonnes={t: list(c) for t, c in (types or {}).items() if not t.startswith('_')}), ensure_ascii=False, indent=1) + '\n', encoding='utf-8'); print(len(P), 'écrans publiés dans', O)
def lire_menu(M):
    """Ce que Grist coupe ou affiche mal dans le menu : un nom trop long, une page sans icône (Grist montre alors une lettre)."""
    for m in M:
        nom = re.sub(r'^[^\w«]+', '', m['nom'])
        if nom == m['nom']: print(f"À revoir dans menu.json : « {m['nom']} » n'a pas d'icône, Grist affichera une lettre.")
        if len(nom) > (20 if nom.isupper() else 22): print(f"À revoir dans menu.json : « {nom} » sera coupé ({len(nom)} signes).")
    if 'entretenir' not in [m['ecran'] for m in M]: print('À revoir dans menu.json : la page « Entretenir la base » manque.')
if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('--types'); a.add_argument('--publier'); a = a.parse_args(); types = json.loads(L(pathlib.Path(a.types))) if a.types else None; G, P = fabriquer(types)
    for e in P: print(f"{e['fichier']:28}{e['octets']:>7} octets")
    lire_menu(json.loads(L(R / 'menu.json'))['pages'])
    if a.publier: publier(a.publier, G, P, types)
