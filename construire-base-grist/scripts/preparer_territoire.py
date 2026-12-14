# SPDX-License-Identifier: EUPL-1.2
"""Prépare le fond de carte d'un territoire pour les widgets « statistiques » et « carte des séances ».

Ce qu'il produit (bloc TERRITOIRE, données publiques uniquement, aucune donnée de la base) :
communes (nom, population, rattachements), contours simplifiés, centres, frontières des regroupements
(intercommunalités, cantons, secteurs…) et contour du territoire. Le widget s'en sert pour dessiner
les cartes sans aucun appel réseau, et pour reconnaître les noms de communes saisis.

Usage :
  # 1. Un département, depuis l'API publique Découpage administratif (geo.api.gouv.fr), sur le poste :
  python3 preparer_territoire.py --dep 45 --widget statistiques.html --widget carte-seances.html
  # 2. Hors ligne, depuis un fichier GeoJSON des communes (export IGN, data.gouv.fr…) :
  python3 preparer_territoire.py --geojson communes.geojson --nom "Mon territoire" --sortie territoire.js
  # 3. Ajouter vos propres découpages (canton, secteur…) depuis la table de référence de la base, exportée en CSV :
  python3 preparer_territoire.py --dep 45 --referentiel communes.csv --niveau canton=CANTON --niveau secteur=Secteur
  # 4. Territoire fictif de démonstration (aucun réseau) :
  python3 preparer_territoire.py --exemple --widget statistiques.html

Options : --tolerance (simplification en degrés, défaut 0.0015, environ 150 m), --cafile (certificat du proxy).
Le CSV de référentiel n'a besoin que du code INSEE et des colonnes de regroupement : il ne contient aucune
donnée de personne. Le script n'envoie rien : il télécharge seulement des données publiques.
Bibliothèque standard Python uniquement (3.9+).
"""
import argparse
import csv
import json
import math
import pathlib
import random
import re
import ssl
import sys
import unicodedata
import urllib.request

DEBUT, FIN = '/* TERRITOIRE:DEBUT */', '/* TERRITOIRE:FIN */'
API = 'https://geo.api.gouv.fr'


def sans_accent(s):
    return unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode().lower()


# ---------------------------------------------------------------- géométrie

def simplifier(points, tol):
    """Douglas-Peucker itératif ; garde le premier et le dernier point."""
    if len(points) < 4:
        return points
    garde = [False] * len(points)
    garde[0] = garde[-1] = True
    pile = [(0, len(points) - 1)]
    while pile:
        a, b = pile.pop()
        (ya, xa), (yb, xb) = points[a], points[b]
        dx, dy = xb - xa, yb - ya
        n = math.hypot(dx, dy) or 1e-12
        dmax, imax = -1, None
        for i in range(a + 1, b):
            y, x = points[i]
            d = abs(dy * (x - xa) - dx * (y - ya)) / n if (dx or dy) else math.hypot(x - xa, y - ya)
            if d > dmax:
                dmax, imax = d, i
        if imax is not None and dmax > tol:
            garde[imax] = True
            pile += [(a, imax), (imax, b)]
    return [p for p, g in zip(points, garde) if g]


def anneau_simplifie(anneau, tol):
    pts = simplifier(anneau, tol)
    if len(pts) < 4:                                   # trop petit : on garde un triangle reconnaissable
        pts = anneau[::max(1, len(anneau) // 4)] + [anneau[0]]
    return [[round(y, 3), round(x, 3)] for y, x in pts]


def anneaux_exterieurs(geom):
    """Anneaux extérieurs d'un Polygon / MultiPolygon GeoJSON, en [lat, lon]."""
    polys = [geom['coordinates']] if geom['type'] == 'Polygon' else geom['coordinates'] if geom['type'] == 'MultiPolygon' else []
    return [[[float(p[1]), float(p[0])] for p in poly[0]] for poly in polys if poly and poly[0]]


def aire(anneau):
    return abs(sum(a[1] * b[0] - b[1] * a[0] for a, b in zip(anneau, anneau[1:]))) / 2


def chainer(aretes):
    """Assemble des arêtes [(p, q)] en lignes continues."""
    voisins = {}
    for p, q in aretes:
        voisins.setdefault(p, []).append(q)
        voisins.setdefault(q, []).append(p)
    vues, lignes = set(), []
    def suivre(depart, suivant):
        ligne, prec, cour = [depart], depart, suivant
        vues.add(frozenset((depart, suivant)))
        while True:
            ligne.append(cour)
            nxt = [v for v in voisins[cour] if frozenset((cour, v)) not in vues]
            if len(voisins[cour]) != 2 or not nxt:
                return ligne
            prec, cour = cour, nxt[0]
            vues.add(frozenset((prec, cour)))
    for p in sorted(voisins, key=lambda k: len(voisins[k]) == 2):       # d'abord depuis les extrémités et les carrefours
        for q in voisins[p]:
            if frozenset((p, q)) not in vues:
                lignes.append(suivre(p, q))
    return lignes


def frontieres(communes, cle, tol):
    """Limites entre regroupements (cle = niveau) et contour du territoire, à partir des contours non simplifiés."""
    aretes = {}
    for code, c in communes.items():
        for anneau in c['geo']:
            pts = [(round(y, 4), round(x, 4)) for y, x in anneau]
            for p, q in zip(pts, pts[1:]):
                if p != q:
                    aretes.setdefault(frozenset((p, q)), set()).add(code)
    if cle is None:                                    # contour : arêtes d'une seule commune
        choisies = [tuple(a) for a, cs in aretes.items() if len(cs) == 1 and len(a) == 2]
    else:
        choisies = [tuple(a) for a, cs in aretes.items() if len(a) == 2 and len({communes[k]['g'].get(cle) for k in cs}) > 1]
    lignes = [simplifier([list(p) for p in l], tol) for l in chainer(choisies)]
    return [[[round(y, 3), round(x, 3)] for y, x in l] for l in lignes if len(l) >= 2]


# ---------------------------------------------------------------- sources

def telecharger(url, cafile=None):
    ctx = ssl.create_default_context(cafile=cafile) if cafile else None
    req = urllib.request.Request(url, headers={'Accept': 'application/json', 'User-Agent': 'preparer_territoire'})
    try:
        with urllib.request.urlopen(req, timeout=120, context=ctx) as r:
            return json.loads(r.read().decode('utf-8'))
    except Exception as e:                             # message utile plutôt qu'une trace
        raise SystemExit(f"Téléchargement impossible ({url.split('?')[0]}) : {e}. Vérifiez la connexion, le proxy (--cafile), "
                         "ou utilisez --geojson avec un fichier téléchargé à la main.")


def depuis_api(dep, cafile):
    if not re.fullmatch(r'\d[\dAB]\d?', dep):
        raise SystemExit('Code de département attendu : 01 à 95, 2A, 2B, 971 à 976.')
    info = telecharger(f'{API}/departements/{dep}', cafile)
    geo = telecharger(f'{API}/departements/{dep}/communes?fields=nom,code,population,codeEpci,epci,centre&format=geojson&geometry=contour', cafile)
    feats = geo.get('features', [])
    if not feats:
        raise SystemExit(f'Aucune commune reçue pour le département {dep}.')
    return info.get('nom', dep), feats, f"Communes, population et intercommunalités : API Découpage administratif (geo.api.gouv.fr, données INSEE et IGN), département {dep}."


def props(f):
    p = f.get('properties') or {}
    code = str(p.get('code') or p.get('code_insee') or p.get('INSEE_COM') or p.get('insee') or '').strip()
    nom = p.get('nom') or p.get('NOM') or p.get('nom_officiel') or p.get('NOM_COM') or code
    pop = p.get('population') or p.get('POPULATION') or 0
    epci = p.get('epci') if isinstance(p.get('epci'), dict) else {}
    cepci = str(p.get('codeEpci') or epci.get('code') or p.get('SIREN_EPCI') or p.get('siren_epci') or '')
    nepci = epci.get('nom') or p.get('nom_epci') or p.get('NOM_EPCI') or ''
    return code, str(nom), int(float(pop or 0)), cepci, str(nepci)


def type_epci(nom):
    n = sans_accent(nom)
    if re.match(r'^(cc|ca|cu) ', n):
        return n[:2].upper()
    return 'Métropole' if 'metropole' in n else 'CU' if 'urbaine' in n else 'CA' if 'agglomeration' in n else 'CC' if 'communes' in n else ''


def court_epci(nom):
    return re.sub(r"^Communaut[ée] (d'|de l')?[Aa]gglom[ée]ration (de la |de l'|du |des |de |d')?", 'CA ',
                  re.sub(r'^Communaut[ée]s? de [Cc]ommunes? (de la |de l\'|du |des |de |d\')?', 'CC ', nom)).strip()


def exemple(graine=7):
    """Territoire fictif : cellules hexagonales aux sommets partagés et déformés, noms inventés."""
    rnd = random.Random(graine)
    syl = ['bel', 'vent', 'mor', 'lan', 'gre', 'sol', 'val', 'ro', 'cha', 'mont', 'bru', 'fon', 'lis', 'ter', 'nay', 'vil', 'pré', 'cour']
    deb = ['', '', '', 'Saint-', 'Sainte-', 'La ', 'Le ', 'Les ']
    fin = ['', '', '', '-sur-Lièvre', '-en-Bocage', '-les-Prés', '-la-Forêt', '-le-Haut']
    noms = set()
    def nom():
        while True:
            n = rnd.choice(deb) + (rnd.choice(syl) + rnd.choice(syl) + rnd.choice(['', 'y', 'ac', 'ville', 'court', 'ières'])).capitalize() + rnd.choice(fin)
            if n not in noms:
                noms.add(n)
                return n
    R, sommets, feats = 0.05, {}, []
    def sommet(x, y):
        k = (round(x, 5), round(y, 5))
        if k not in sommets:
            sommets[k] = (47.0 + y + rnd.uniform(-.012, .012), 2.0 + x * 1.45 + rnd.uniform(-.017, .017))
        return sommets[k]
    centres = []
    for i in range(-6, 7):
        for j in range(-6, 7):
            x, y = i * R * 1.5, j * R * math.sqrt(3) + (i % 2) * R * math.sqrt(3) / 2
            if (x / .42) ** 2 + (y / .34) ** 2 + .18 * math.sin(3 * math.atan2(y, x)) < 1:
                centres.append((x, y))
    for n, (x, y) in enumerate(centres):
        anneau = [sommet(x + R * math.cos(a * math.pi / 3), y + R * math.sin(a * math.pi / 3)) for a in range(6)]
        anneau.append(anneau[0])
        code = f'99{n + 1:03d}'
        e = 1 + (x > -.12) + (x > .14) + 2 * (y > .05)
        feats.append({'properties': {'code': code, 'nom': nom(), 'population': int(rnd.lognormvariate(6.6, 1.1)),
                                     'codeEpci': f'2000000{e}', 'nom_epci': ['', 'CC du Val Fictif', 'CC des Prés d’Exemple', 'CA de Démoville', 'CC des Coteaux',
                                                                              'CC de la Forêt Imaginaire', 'CC du Plateau', 'CC des Sources'][e],
                                     'canton': f'Canton {1 + (x > -.2) + (x > 0) + (x > .2) + 4 * (y > 0)}'},
                      'geometry': {'type': 'Polygon', 'coordinates': [[[p[1], p[0]] for p in anneau]]}})
    feats.sort(key=lambda f: f['properties']['code'])
    return 'Territoire d’exemple (fictif)', feats, 'Territoire fictif généré par preparer_territoire.py --exemple : aucune donnée réelle.'


# ---------------------------------------------------------------- assemblage

def construire(nom, feats, source, referentiel=None, niveaux=(), tol=0.0015, millesime=None):
    communes = {}
    for f in feats:
        code, n, pop, cepci, nepci = props(f)
        if not code or not f.get('geometry'):
            continue
        g = {'epci': cepci} if cepci else {}
        if 'canton' in (f.get('properties') or {}):
            g['canton'] = str(f['properties']['canton'])
        communes[code] = {'n': n, 'p': pop, 'g': g, 'geo': anneaux_exterieurs(f['geometry']), 'epci_nom': nepci}
    if not communes:
        raise SystemExit('Aucune commune exploitable (code INSEE et contour attendus).')
    noms_groupes = {'epci': {}}
    for c in communes.values():
        if c['g'].get('epci'):
            noms_groupes['epci'][c['g']['epci']] = {'n': c['epci_nom'] or c['g']['epci'], 't': type_epci(c['epci_nom'])}
    if 'canton' in next(iter(communes.values()))['g']:
        noms_groupes['canton'] = {v: {'n': v} for v in sorted({c['g']['canton'] for c in communes.values()})}
    if referentiel:
        lignes = list(csv.DictReader(open(referentiel, encoding='utf-8-sig'), delimiter=';' if ';' in open(referentiel, encoding='utf-8-sig').readline() else ','))
        col_code = next((k for k in (lignes[0] if lignes else {}) if re.sub(r'[^a-z]', '', sans_accent(k)) in ('codeinsee', 'insee', 'code', 'codecommune')), None)
        if not col_code:
            raise SystemExit('Référentiel : colonne du code INSEE introuvable (Code_INSEE attendu).')
        for spec in niveaux:
            cle, _, col = spec.partition('=')
            if not col or col not in lignes[0]:
                raise SystemExit(f'Référentiel : colonne « {col} » introuvable pour le niveau « {cle} ».')
            noms_groupes[cle] = {}
            for l in lignes:
                code = str(l[col_code]).strip().zfill(5)
                val = (l[col] or '').strip()
                if code in communes and val:
                    communes[code]['g'][cle] = val
                    noms_groupes[cle][val] = {'n': val}
    libelles = {'epci': ('Intercommunalité (EPCI)', 'intercommunalité'), 'canton': ('Canton', 'canton'), 'secteur': ('Secteur', 'secteur')}
    niv = [{'k': k, 'l': libelles.get(k, (k.capitalize(), k))[0], 's': libelles.get(k, (k, k))[1]} for k in noms_groupes if noms_groupes[k]]
    contours, centres = {}, {}
    for code, c in communes.items():
        anneaux = sorted(c['geo'], key=aire, reverse=True)
        contours[code] = [anneau_simplifie(a, tol) for a in anneaux if aire(a) > 1e-7] or [anneau_simplifie(anneaux[0], tol)]
        a = anneaux[0]
        centres[code] = [round(sum(p[0] for p in a[:-1]) / (len(a) - 1), 4), round(sum(p[1] for p in a[:-1]) / (len(a) - 1), 4)]
    T = {
        'nom': nom, 'source': source + (f' Population municipale {millesime}.' if millesime else ''),
        'millesime': millesime, 'niveaux': niv,
        'communes': {k: [c['n'], c['p'], {n['k']: c['g'].get(n['k'], '') for n in niv}] for k, c in sorted(communes.items())},
        'groupes': {k: v for k, v in noms_groupes.items() if v},
        'contours': contours, 'centres': centres,
        'frontieres': {n['k']: frontieres(communes, n['k'], tol) for n in niv},
        'contour': frontieres(communes, None, tol),
        'alias': {},
    }
    for k, v in T['groupes'].get('epci', {}).items():
        v['c'] = court_epci(v['n'])
    return T


def bloc(T):
    return DEBUT + '\nconst TERRITOIRE = ' + json.dumps(T, ensure_ascii=False, separators=(',', ':')) + ';\n' + FIN


def injecter(chemin, T):
    p = pathlib.Path(chemin)
    s = p.read_text(encoding='utf-8')
    if DEBUT not in s or FIN not in s:
        raise SystemExit(f'{p.name} : repères {DEBUT} … {FIN} introuvables (ce widget ne prend pas de fond de carte).')
    a, b = s.index(DEBUT), s.index(FIN) + len(FIN)
    p.write_text(s[:a] + bloc(T) + s[b:], encoding='utf-8')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument('--dep', help='code du département (45, 2A, 974…)')
    src.add_argument('--geojson', help='fichier GeoJSON des communes')
    src.add_argument('--exemple', action='store_true', help='territoire fictif de démonstration')
    ap.add_argument('--nom', help='nom du territoire (sinon celui du département)')
    ap.add_argument('--referentiel', help='CSV : code INSEE + colonnes de regroupement')
    ap.add_argument('--niveau', action='append', default=[], help='cle=Colonne du référentiel (ex. canton=CANTON)')
    ap.add_argument('--millesime', type=int, help='année de la population, affichée dans les sources')
    ap.add_argument('--tolerance', type=float, default=0.0015)
    ap.add_argument('--widget', action='append', default=[], help='widget dans lequel placer le fond de carte')
    ap.add_argument('--sortie', help='fichier .js à écrire (bloc TERRITOIRE seul)')
    ap.add_argument('--cafile')
    a = ap.parse_args()
    if a.dep:
        nom, feats, source = depuis_api(a.dep.upper().zfill(2), a.cafile)
    elif a.geojson:
        geo = json.loads(pathlib.Path(a.geojson).read_text(encoding='utf-8'))
        nom, feats, source = pathlib.Path(a.geojson).stem, geo.get('features', []), f'Contours : fichier {pathlib.Path(a.geojson).name}.'
    else:
        nom, feats, source = exemple()
    T = construire(a.nom or nom, feats, source, a.referentiel, a.niveau, a.tolerance, a.millesime)
    taille = len(bloc(T).encode('utf-8'))
    print(f"Territoire « {T['nom']} » : {len(T['communes'])} communes, regroupements : {', '.join(n['l'] for n in T['niveaux']) or 'aucun'} ; "
          f"population totale {sum(c[1] for c in T['communes'].values()):_} hab. ; bloc de {taille // 1024} Ko.".replace('_', ' '))
    if not a.widget and not a.sortie:
        a.sortie = 'territoire.js'
    if a.sortie:
        pathlib.Path(a.sortie).write_text(bloc(T) + '\n', encoding='utf-8')
        print(f'Écrit : {a.sortie} (à coller dans le widget, entre les repères TERRITOIRE).')
    for w in a.widget:
        injecter(w, T)
        print(f'Fond de carte placé dans {w}.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
