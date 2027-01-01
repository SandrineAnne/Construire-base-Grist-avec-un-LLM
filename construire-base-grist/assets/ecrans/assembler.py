# SPDX-License-Identifier: EUPL-1.2
"""Fabrique les écrans de la base : un fichier HTML par page, à coller dans un widget Grist (Widget Creator, accès complet).

    python3 assembler.py                          écrit sortie/<ecran>.html pour chaque page de menu.json
    python3 assembler.py --types types.json       les colonnes livrées (scripts/exporter_donnees_test.py) : celles que le service ajoutera ensuite apparaîtront seules
    python3 assembler.py --publier <dossier>      écrit aussi <dossier>/ecrans/ : les écrans et versions.json, pour la mise à jour en un clic

Le réglage de chaque page est dans ecrans/. Les couleurs sont dans charte.css, une seule fois. La version et l'adresse sont dans reglages.json.
"""
import argparse, functools, hashlib, json, pathlib, re, subprocess, sys
R = pathlib.Path(__file__).resolve().parent; L = lambda p: p.read_text(encoding='utf-8'); LIMITE = 64 * 1024
@functools.lru_cache(maxsize=64)
def maj_js(complete=False):
    """La mise à jour en un clic : celle des écrans ; ou, pour une base publiée qui a pu être remplie ailleurs, celle qui pose aussi ses calculs."""
    a, _, b = L(R / 'maj.js').partition('/* ==== base remplie ==== */'); return b if complete else a
def court(code, nom):
    """Raccourcit si node et npx sont là ; sinon garde le code tel quel. La syntaxe est vérifiée dans les deux cas quand node existe."""
    try: r = subprocess.run(['npx', '--yes', 'terser@5.44.0', '--compress', 'passes=2,ecma=2020', '--mangle'], input=code, capture_output=True, text=True, timeout=120)
    except (FileNotFoundError, subprocess.TimeoutExpired): return code
    if r.returncode == 0: return r.stdout.strip()
    if 'SyntaxError' in r.stderr or 'Unexpected' in r.stderr: sys.exit(f'{nom} : faute dans le code.\n' + r.stderr[-400:])
    return code
def serrer(c):
    c = re.sub(r'/\*.*?\*/', '', c, flags=re.S); c = re.sub(r'\s*([{};,])\s*', r'\1', c); return re.sub(r'\s+', ' ', re.sub(r':\s+', ':', c)).replace(';}', '}').strip()
# Les dessins du moteur qu'une page n'appelle pas : leurs règles de style s'en vont avec.
DESSINS = {'cols': 'colonnes', 'pile': 'colonnes|parcours', 'nomc': 'colonnes|parcours', 'barre-p': 'colonnes|parcours', 'parc': 'parcours', 'barres': 'barres', 'bar': 'barres', 'bar-d': 'barres', 'cases': 'cases', 'ligne-t': 'ligne'}
def purger(css, code, moteur):
    """Retire du style ce qu'aucun élément de la page ne porte. Un nom court ou construit (« t-r », « p0 ») est gardé : on ne sait pas le prouver."""
    mots = set(re.findall(r'[\w-]+', code + moteur + L(R / 'gabarit.html'))); sert = lambda c: (re.search(r'\bo\.(%s)\b' % DESSINS[c], code) is not None) if c in DESSINS else len(c) < 4 or c in mots or bool(re.match(r'[a-z]{1,2}-', c))
    def regles(t):
        s, i = '', 0
        while i < len(t):
            a = t.find('{', i)
            if a < 0: return s + t[i:]
            n, b = 1, a + 1
            while n: n += {'{': 1, '}': -1}.get(t[b], 0); b += 1
            tete, corps = t[i:a], t[a + 1:b - 1]; i = b
            if tete.startswith(('@media', '@supports')): d = regles(corps); s += f'{tete}{{{d}}}' if d else ''; continue
            if tete.startswith('@'): s += f'{tete}{{{corps}}}'; continue
            g = [x for x in re.split(r',(?![^(]*\))', tete) if all(sert(c) for c in re.findall(r'\.([a-zA-Z][\w-]*)', x))]; s += f'{",".join(g)}{{{corps}}}' if g else ''
        return s
    return regles(css)
titre = lambda code: (re.search(r"ECRAN\(\{\s*nom: '((?:[^'\\]|\\.)+)'", code) or re.search(r"nom: '((?:[^'\\]|\\.)+)'", code))[1]          # celui de la page, pas celui d'un champ écrit plus haut
def une_page(code, nom, reglages, types=None, exemples=(), css=None, moteur=None, maj=None, listes=(), gestion=None, habit=None, commun=''):
    """Le fichier d'un écran, à partir de son réglage. Sert aussi à scripts/fabriquer_base.py, pour les écrans d'une base décrite dans un .json."""
    css = css or serrer(L(R / 'charte.css') + L(R / 'moteur.css')); moteur = moteur or court(L(R / 'moteur.js'), 'moteur.js'); q, avec_maj = code, '__ADRESSE__' in code
    if habit: css = purger(css + serrer(habit), commun + code + (maj or maj_js() if avec_maj else ''), L(R / 'moteur.js'))     # l'habit d'une base : ses couleurs, ses caractères, par-dessus la charte commune
    connues = {t: list(types[t]) for t in re.findall(r"^\s*table: '(\w+)'", q, re.M) if types and t in types}
    assert 'ECRAN({' in q, nom + ' : ECRAN({ … }) absent'
    q = q.replace('ECRAN({', 'ECRAN({ version: ' + json.dumps(reglages['version']) + (', connues: ' + json.dumps(connues) if connues else '') + ',', 1).replace('__ADRESSE__', reglages.get('adresse', '')).replace('__VERSION__', reglages['version']).replace('__EXEMPLES__', ' '.join(exemples)).replace('__LISTES__', json.dumps(listes, ensure_ascii=False)).replace('__GESTION__', json.dumps(gestion, ensure_ascii=False).replace('</', '<\\/'))
    h = L(R / 'gabarit.html').replace('__TITRE__', titre(code)).replace('/*CSS*/', css).replace('/*MOTEUR*/', moteur + (';' + (maj or court(maj_js(), 'maj.js')) if avec_maj else '')).replace('/*PAGE*/', court(commun + q, nom + '.js'))
    limite = LIMITE * 2 if habit else LIMITE                         # un habit apporte sa police : la page voyage alors dans le .grist, pas par le connecteur, limité à 64 Ko
    assert len(h.encode()) <= limite, f'{nom} : {len(h.encode())} octets, plus de {limite // 1024} Ko'
    return h
def gestion(G, types=None):
    """Ce que l'écran « Gérer la base » sait des droits, pour une base sans description : les tables où l'on saisit sont dans reglages.json, « saisies »."""
    d = next((d for d in (R / 'scripts', R.parent.parent / 'scripts') if (d / 'poser_droits.py').exists()), None)
    if not d: sys.exit('« Gérer la base » tire ses règles de poser_droits.py : copier dans ce dossier un dossier scripts/ avec poser_droits.py, fabriquer_base.py et creer_base_grist.py. Une personne seule ? Retirer la page de menu.json.')
    sys.path.insert(0, str(d)); import poser_droits
    T = [t for t in types or {} if not t.startswith('_')]; return poser_droits.pour_ecran({'tables': [{'id': t, 'role': 'evenement' if t in G.get('saisies', []) else 'referentiel', 'colonnes': []} for t in T]})
def fabriquer(types=None):
    G = json.loads(L(R / 'reglages.json')); M = json.loads(L(R / 'menu.json'))['pages']; css = serrer(L(R / 'charte.css') + L(R / 'moteur.css')); moteur = court(L(R / 'moteur.js'), 'moteur.js'); maj = court(maj_js(), 'maj.js'); (R / 'sortie').mkdir(exist_ok=True); P = []
    for m in M:
        q = L(R / 'ecrans' / (m['ecran'] + '.js')); t = titre(q); b = une_page(q, m['ecran'], G, types, G.get('exemples', ()), css, moteur, maj, G.get('listes', ()), gestion(G, types) if '__GESTION__' in q else None).encode()
        (R / 'sortie' / (m['ecran'] + '.html')).write_bytes(b); P.append(dict(titre=t, fichier=m['ecran'] + '.html', sha256=hashlib.sha256(b).hexdigest(), octets=len(b)))
    return G, P
def publier(site, G, P, types):
    """Garde les empreintes des versions passées : la page « Entretenir la base » reconnaît ainsi un écran modifié sur place."""
    O = pathlib.Path(site) / 'ecrans'; O.mkdir(parents=True, exist_ok=True); f = O / 'versions.json'; avant = {e['titre']: e for e in json.loads(L(f))['ecrans']} if f.exists() else {}; N = json.loads(L(R / 'nouveautes.json')); assert N[0]['version'] == G['version'], 'nouveautes.json : dire ce que change la version ' + G['version']
    for e in P: a = avant.get(e['titre'], {}); e['anciens'] = [x for x in dict.fromkeys(a.get('anciens', []) + ([a['sha256']] if a else [])) if x != e['sha256']][-40:]; (O / e['fichier']).write_bytes((R / 'sortie' / e['fichier']).read_bytes())
    f.write_text(json.dumps(dict(version=G['version'], date=N[0]['date'], dit=N[0]['dit'], ecrans=P, colonnes={t: list(c) for t, c in (types or {}).items() if not t.startswith('_') and t not in ('Acces', 'Evolutions')}), ensure_ascii=False, indent=1) + '\n', encoding='utf-8'); print(len(P), 'écrans publiés dans', O)
def lire_menu(M):
    """Ce que Grist coupe ou affiche mal dans le menu : un nom trop long, une page sans icône (Grist montre alors une lettre)."""
    for m in M:
        nom = re.sub(r'^[^\w«]+', '', m['nom'])
        if nom == m['nom']: print(f"À revoir dans menu.json : « {m['nom']} » n'a pas d'icône, Grist affichera une lettre.")
        if len(nom) > (20 if nom.isupper() else 22): print(f"À revoir dans menu.json : « {nom} » sera coupé ({len(nom)} signes).")
    for e, nom in (('entretenir', 'Entretenir la base'), ('gerer', 'Gérer la base')):
        if e not in [m['ecran'] for m in M]: print(f'À revoir dans menu.json : la page « {nom} » manque.' + (" Normal si une seule personne s'en sert." if e == 'gerer' else ''))
if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('--types'); a.add_argument('--publier'); a = a.parse_args(); types = json.loads(L(pathlib.Path(a.types))) if a.types else None; G, P = fabriquer(types)
    for e in P: print(f"{e['fichier']:28}{e['octets']:>7} octets")
    lire_menu(json.loads(L(R / 'menu.json'))['pages'])
    if a.publier: publier(a.publier, G, P, types)
