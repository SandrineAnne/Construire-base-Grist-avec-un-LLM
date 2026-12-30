# SPDX-License-Identifier: EUPL-1.2
"""Met la base « Subventions sportives » à la carte de sa collectivité, avec des données publiques.

Ce que fait le script, sans rien demander d'autre qu'un code :
  1. les communes, leur population, leur intercommunalité et leurs contours (geo.api.gouv.fr) ;
  2. les cantons (code officiel géographique, INSEE) ;
  3. les licences et les clubs, par commune et par fédération, pour deux années ou plus (recensement publié sur data.gouv.fr) ;
  4. les équipements sportifs (Data ES, ministère chargé des sports) ;
puis il écrit un dossier prêt à l'emploi :
  subventions.json            la base, avec son territoire, sans aucun exemple de dossier
  subventions/*.html, *.js    les écrans, avec le fond de carte du territoire
  a-importer/*.csv            les mêmes listes, pour mettre à jour une base déjà en service

Le plus simple est ailleurs : dans la base, au guichet, « Importer », « Données publiques » fait la même chose sans script. Celui-ci sert quand le
réseau bloque ces sites, ou pour garder deux années de licences à comparer.

Usage :
  python3 preparer_subventions.py --dep 58 --nom "Département de la Nièvre" --court Nièvre --dossier ma-base
  python3 preparer_subventions.py --epci 200067676 --nom "Communauté de communes …" --court "Le Pays" --dossier ma-base
  python3 preparer_subventions.py --exemple --dossier essai          (territoire inventé, aucun réseau)
Ensuite, avec une clé d'accès à Grist :
  python3 fabriquer_base.py ma-base/subventions.json --serveur https://grist.exemple.fr --espace 12

Options : --annees 2019,2023 (défaut : la dernière publiée et celle d'il y a quatre ans), --cache DOSSIER (garde les extraits téléchargés),
--cafile (certificat du proxy), --sans-equipements, --sans-licences.
Les fichiers des licences pèsent 250 Mo chacun : ils sont lus au fil de l'eau, seul l'extrait du territoire est gardé. Compter quelques minutes par année.
Rien n'est envoyé, aucune donnée de personne n'est lue. Bibliothèque standard Python uniquement (3.9+).
"""
import argparse
import collections
import csv
import datetime
import io
import json
import pathlib
import re
import shutil
import ssl
import sys
import unicodedata
import urllib.parse
import urllib.request

ICI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import preparer_territoire as territoire  # noqa: E402

BASES = ICI.parent / 'assets' / 'bases-types'
LICENCES = 'https://www.data.gouv.fr/api/1/datasets/53699ebba3a729239d205f58/'     # recensement des licences et clubs, ministère chargé des sports
COG = 'https://www.data.gouv.fr/api/1/datasets/58c984b088ee386cdb1261f3/'          # code officiel géographique, INSEE
EQUIPEMENTS = 'https://equipements.sports.gouv.fr/api/explore/v2.1/catalog/datasets/data-es/exports/json'
GEO = 'https://geo.api.gouv.fr'
# Code de la fédération | mots qui la désignent dans un dossier | activités du recensement des équipements
MOTS = '''101|athletisme|course sur piste,saut,lancer,cross country
102|aviron|aviron
103|badminton|badminton
105|basket|basket
106|boxe|boxe anglaise
107|canoe pagaie kayak|canoe,kayak
108|cyclisme bmx cyclocross|vtt,bicross,cyclisme sur piste,cyclocross
109|equitation hippisme|equitation,dressage,obstacle,equestre
110|escrime|escrime
111|football futsal|football football
113|gymnastique|gymnastique artistique,gymnastique rythmique,trampoline,tumbling
114|halterophilie|halterophilie,musculation
115|handball|handball
116|hockey hockeysurgazon|hockey en salle
117|judo jujitsu|judo
118|lutte|lutte
119|natation waterpolo|natation course,water polo
122|taekwondo|taekwondo
123|tennis|tennis,padel
124|tennisdetable|tennis de table
125|tir|carabine,tir sportif
126|tiralarc|tir a l arc
127|triathlon|triathlon
128|voile|deriveur,planche a voile
129|volley|volley
131|hockeysurglace|ballet sur glace,patinage
132|golf|golf
133|rugby|rugby
135|montagne escalade|escalade
136|roller skateboard|roller,skate
138|baseball|baseball
139|danse|danse
140|footballamericain|football americain
141|squash|squash
205|aikido|aikido
206|sportauto sportautomobile|sport automobile,karting
210|billard|billard
211|sportboules|sports boules,boules traditionnelles
212|savate|savate
213|bowling|bowling
217|coursedorientation|course d orientation
218|cyclotourisme|cyclotourisme
220|echecs|echecs
221|plongee sousmarins|plongee,fosse
229|karate|karate
233|motocyclisme moto|motocross,motocyclisme
242|petanque|petanque
245|randonneepedestre randonnee|randonnee pedestre
249|sauvetage|sauvetage
251|speleologie|speleologie
254|wushu|tai chi
256|twirling|twirling
402|epgv|gymnastique volontaire,activites de forme
403|sportspourtous|activites de forme
404|retraitesportive|
413|ufolep|
501|handisport parate|
503|sportadapte|
601|sportuniversitaire|
602|ugsel|
604|unss|
605|usep|'''


def simple(t):
    return re.sub(r'[^a-z0-9]+', ' ', unicodedata.normalize('NFD', str(t or '').lower()).encode('ascii', 'ignore').decode()).strip()


def entier(v):
    try:
        return int(float(str(v or 0).replace(' ', '').replace('\u202f', '').replace(',', '.') or 0))
    except ValueError:
        return 0


def ouvrir(url, cafile=None, delai=600):
    if not url.startswith('https://'):
        raise SystemExit('Adresse refusée (https seulement) : ' + url)
    ctx = ssl.create_default_context(cafile=cafile)
    return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'construire-base-grist'}), timeout=delai, context=ctx)


def lire_json(url, cafile=None):
    with ouvrir(url, cafile) as r:
        return json.load(r)


def fichiers(jeu, motif, cafile):
    """Les fichiers d'un jeu de data.gouv.fr dont l'adresse suit un motif avec une année : { année: adresse }."""
    d = {}
    for r in lire_json(jeu, cafile)['resources']:
        m = re.search(motif, r['url'])
        if m:
            d.setdefault(int(m[1]), r['url'])
    return d


# ---------------------------------------------------------------- territoire

def communes_du_territoire(a):
    """Contours et rattachements : le format attendu par preparer_territoire.construire."""
    if a.exemple:
        return territoire.exemple()
    if a.dep:
        nom, feats, source = territoire.depuis_api(a.dep.upper().zfill(2), a.cafile)
    else:
        champs = 'nom,code,population,codeEpci,epci,contour'
        geo = lire_json(f'{GEO}/epcis/{a.epci}/communes?fields={champs}&format=geojson&geometry=contour', a.cafile)
        nom, feats, source = a.court or a.epci, geo['features'], 'Contours et population : API Découpage administratif (Etalab, INSEE, IGN).'
        if not feats:
            raise SystemExit(f'Aucune commune pour l\'intercommunalité {a.epci} : vérifier son numéro SIREN.')
    return nom, feats, source


def poser_cantons(feats, cafile):
    """Le nom du canton de chaque commune, d'après le code officiel géographique. Une grande ville partagée entre plusieurs cantons n'a pas de canton : elle porte son propre nom."""
    c, k = fichiers(COG, r'/v_commune_(\d{4})\.csv$', cafile), fichiers(COG, r'/v_canton_(\d{4})\.csv$', cafile); an = max(set(c) & set(k))
    lignes = lambda u: csv.DictReader(io.TextIOWrapper(ouvrir(u, cafile), encoding='utf-8-sig', newline=''))
    noms = {l['CAN']: l['LIBELLE'] for l in lignes(k[an])}; de = {l['COM']: l['CAN'] for l in lignes(c[an]) if l['TYPECOM'] == 'COM'}; n = 0
    for f in feats:
        p = f['properties']; p['canton'] = noms.get(de.get(str(p.get('code')), ''), ''); n += bool(p['canton'])
    print(f'Cantons {an} : {n} communes sur {len(feats)}.')


# ---------------------------------------------------------------- sport

def lire_licences(flux, codes, region_de, depts):
    """Un fichier national, ligne par ligne : totaux des départements demandés, de la région, du pays, et détail du territoire."""
    tx = io.TextIOWrapper(flux, encoding='utf-8-sig', errors='replace', newline=''); tete = tx.readline(); sep = ';' if tete.count(';') > tete.count(',') else ','
    H = next(csv.reader([tete], delimiter=sep)); bas = [simple(x) for x in H]; ix = lambda *n: next((bas.index(x) for x in n if x in bas), None)
    iD, iC, iF, iT, iN, iR = ix('departement', 'dep'), ix('code commune', 'codgeo'), ix('code', 'code federation'), ix('total'), ix('federation', 'nom fede'), ix('region')
    if None in (iD, iC, iF, iT):
        raise SystemExit('Fichier des licences : colonnes attendues introuvables (Code Commune, Département, Code, Total). Lu : ' + ', '.join(H[:10]))
    fem, hom = ([i for i, x in enumerate(H) if x.startswith(s)] for s in ('F - ', 'H - ')); jeu = [i for i, x in enumerate(H) if re.search(r'(?:[01] à 4|5 à 9|10 à 14|15 à 19) ans', x)]
    dep, reg, sexe, tout = collections.Counter(), collections.Counter(), collections.defaultdict(lambda: [0, 0, 0, 0]), 0; com, fed, noms = collections.defaultdict(collections.Counter), {}, {}
    for l in csv.reader(tx, delimiter=sep):
        if len(l) <= iT:
            continue
        t = entier(l[iT]); d = l[iD]; tout += t; dep[d] += t
        if iR is not None:
            reg[l[iR]] += t
        ici = l[iC] in codes or d in depts
        f = sum(entier(l[i]) for i in fem) if ici else 0; j = sum(entier(l[i]) for i in jeu) if ici else 0; g = f + sum(entier(l[i]) for i in hom) if ici else 0      # g : licences dont le sexe est connu
        if ici:
            for x, v in enumerate((t, f, j, g)):
                sexe[d][x] += v
        if l[iC] in codes:
            com[l[iC]][l[iF]] += t; q = fed.setdefault(l[iF], [0, 0, 0, 0]); q[0] += t; q[1] += f; q[2] += j; q[3] += g
            if iN is not None:
                noms.setdefault(l[iF], l[iN])
    return {'dep': dict(dep), 'reg': dict(reg), 'sexe': dict(sexe), 'tout': tout, 'com': {k: dict(v) for k, v in com.items()}, 'fed': fed, 'noms': noms}


def lire_clubs(flux, codes):
    tx = io.TextIOWrapper(flux, encoding='utf-8-sig', errors='replace', newline=''); tete = tx.readline(); sep = ';' if tete.count(';') > tete.count(',') else ','
    H = next(csv.reader([tete], delimiter=sep)); bas = [simple(x) for x in H]; iC, iF, iK, iE = bas.index('code commune'), bas.index('code'), bas.index('clubs'), bas.index('epa'); r = {}
    for l in csv.reader(tx, delimiter=sep):
        if len(l) > iE and l[iC] in codes:
            q = r.setdefault(l[iF], [0, 0]); q[0] += entier(l[iK]); q[1] += entier(l[iE])
    return r


def en_cache(a, nom, faire):
    """Un extrait déjà téléchargé se relit : relancer le script ne recommence pas tout."""
    if not a.cache:
        return faire()
    f = pathlib.Path(a.cache) / (nom + '.json')
    if f.exists():
        return json.loads(f.read_text(encoding='utf-8'))
    r = json.loads(json.dumps(faire())); f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(r, ensure_ascii=False), encoding='utf-8')
    return r


def nom_federation(n):
    return re.sub(r'^F(?:F|éd\.?|ED\.?)? (?=[A-ZÉd])', lambda m: 'Fédération française ' if m[0].startswith('FF') else 'Fédération ', str(n or '')).strip()


def tables(T, licences, clubs, equipements, court, niveau, regions, populations):
    """Les trois listes de la base : communes, fédérations, pratique sportive."""
    ans = sorted(licences); der = licences[ans[-1]] if ans else None; av = licences[ans[0]] if len(ans) > 1 else None
    mots = {c: (m, [x for x in act.split(',') if x]) for c, m, act in (l.split('|') for l in MOTS.split('\n'))}; eq = collections.defaultdict(collections.Counter); total = collections.Counter()
    for e in equipements:
        c = str(e.get('new_code') or ''); total[c] += 1; v = e.get('aps_name') or []; t = ' | '.join(simple(x) for x in (v if isinstance(v, list) else [v]))
        for f, (_, act) in mots.items():
            eq[c][f] += any(x in t for x in act)
    detail = lambda q: ';'.join(f'{k}:{n}' for k, n in sorted(q.items(), key=lambda x: -x[1]) if n); G = T['groupes']
    com = []
    for c, (nom, pop, g) in T['communes'].items():
        l = (der or {'com': {}})['com'].get(c, {}); l0 = (av or {'com': {}})['com'].get(c, {})
        com.append({'Commune': nom, 'Code_insee': c, 'Canton': (G.get('canton', {}).get(g.get('canton'), {}) or {}).get('n', ''), 'Intercommunalite': (G.get('epci', {}).get(g.get('epci'), {}) or {}).get('n', ''), 'Population': pop,
                    'Licences': sum(l.values()), 'Licences_avant': sum(l0.values()), 'Equipements': total[c], 'Detail_licences': detail(l), 'Detail_equipements': detail(eq[c])})
    fed = []
    for f, (n, fe, je, g) in sorted((der or {'fed': {}})['fed'].items(), key=lambda x: -x[1][0]):
        if n:
            fed.append({'Federation': nom_federation(der['noms'].get(f, f)), 'Code': f, 'Mots': mots.get(f, ('', []))[0], 'Clubs': clubs.get(f, [0, 0])[0], 'Etablissements': clubs.get(f, [0, 0])[1], 'Licences': n,
                        'Licences_avant': (av or {'fed': {}})['fed'].get(f, [0])[0], 'Femmes': round(fe / (g or n), 3), 'Moins_de_20_ans': round(je / (g or n), 3)})
    pra = []
    for an in ans:
        x = licences[an]; ligne = lambda t, n, l, p, s=None: pra.append({'Annee': an, 'Territoire': t, 'Niveau': n, 'Licences': l, 'Population': p, **({'Femmes': round(s[1] / s[3], 3), 'Moins_de_20_ans': round(s[2] / s[3], 3)} if s and s[3] else {})}) if l and p else None
        # le territoire : pour un département, toutes ses licences, y compris celles sans commune connue
        s = [sum(v[i] for v in x['fed'].values()) for i in range(4)]
        if niveau == 'Département':
            s = x['sexe'].get(T['dep'], s); s = [x['dep'].get(T['dep'], s[0])] + list(s[1:])
        ligne(court, niveau, s[0], sum(c['Population'] for c in com), s)
        for d, (nd, pd) in populations.get('departements', {}).items():
            if niveau != 'Département' or d != T['dep']:
                ligne(nd, 'Département', x['dep'].get(d), pd)
        for r, pr in regions.items():
            ligne(r, 'Région', x['reg'].get(r), pr)
        ligne('France', 'France', x['tout'], populations.get('France'))
    return com, fed, pra


# ---------------------------------------------------------------- écriture

def ecrire(a, T, com, fed, pra, ans):
    sortie = pathlib.Path(a.dossier); (sortie / 'subventions').mkdir(parents=True, exist_ok=True); (sortie / 'a-importer').mkdir(exist_ok=True)
    base = json.loads((BASES / 'subventions.json').read_text(encoding='utf-8')); D = base['donnees_fictives']; liste = {t['id'] for t in base['tables'] if t.get('role') == 'referentiel'}
    base['base'] = 'Subventions sportives, du dépôt au vote'; base['donnees_fictives'] = {t: l for t, l in D.items() if t in liste}
    o = dict(D['Organisation'][0], Nom=a.nom, Territoire=a.court, Type='Département' if a.dep else 'Commune ou intercommunalité', Annee_licences=ans[-1] if ans else None, Annee_avant=ans[0] if len(ans) > 1 else None, Source_licences='recensement des licences sportives, ministère chargé des sports')
    o.update(Assemblee='Conseil départemental' if a.dep else 'Conseil communautaire', Instance='commission permanente' if a.dep else 'conseil communautaire', Executif='le Président du Conseil départemental' if a.dep else 'le Président', Signataire='', Entete='', Service='le service des sports', Courriel='', Telephone='', Siret='', Logo='')
    for l in com + fed:
        l['Annee'] = ans[-1] if ans else None
    jour = datetime.date.today().isoformat(); lu = lambda code, donnee, an, source, adresse, quand: {'Code': code, 'Donnee': donnee, 'Annee': str(an), 'Source': source, 'Adresse': adresse, 'Mise_a_jour': jour, 'Frequence': quand}
    sources = [] if a.exemple else [lu('terr', 'Communes, cantons, population et contours', jour[:4], 'API Découpage administratif et code officiel géographique, INSEE et IGN', 'https://geo.api.gouv.fr/', 'quand les communes changent')]
    if ans and not a.exemple:
        page = 'https://www.data.gouv.fr/datasets/donnees-geocodees-issues-du-recensement-des-licences-et-clubs-aupres-des-federations-sportives-agreees-par-le-ministere-charge-des-sports'
        sources += [lu(c, n, ans[-1], 'Recensement des licences et clubs, ministère chargé des sports', page, 'une fois par an') for c, n in (('fed', 'Licences et clubs par fédération'), ('prat', 'Licences du département, de la région et de la France'), ('com', 'Licences par commune'))]
    if any(l['Equipements'] for l in com) and not a.exemple:
        sources.append(lu('eq', 'Équipements sportifs et population des communes', jour[:4], 'Data ES, ministère chargé des sports ; population : INSEE', 'https://equipements.sports.gouv.fr/', 'en continu'))
    base['donnees_fictives']['Sources'] = sources
    base['donnees_fictives'].update(Organisation=[{k: v for k, v in o.items() if v not in (None, '')}], Communes=com, Federations=fed, Pratique=pra)
    (sortie / 'subventions.json').write_text(json.dumps(base, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    fond = {k: T[k] for k in ('nom', 'source', 'communes', 'groupes', 'contours')}; bloc = territoire.bloc(fond)
    for f in sorted((BASES / 'subventions').iterdir()):
        s = f.read_text(encoding='utf-8')
        if territoire.DEBUT in s:
            s = s[:s.index(territoire.DEBUT)] + bloc + s[s.index(territoire.FIN) + len(territoire.FIN):]
        (sortie / 'subventions' / f.name).write_text(s, encoding='utf-8')
    for nom, lignes in (('Communes', com), ('Federations', fed), ('Pratique', pra)):
        if lignes:
            with open(sortie / 'a-importer' / f'{nom}.csv', 'w', encoding='utf-8-sig', newline='') as h:
                w = csv.DictWriter(h, sorted({c for l in lignes for c in l}, key=list(max(lignes, key=len)).index)); w.writeheader(); w.writerows(lignes)
    return sortie


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q = ap.add_mutually_exclusive_group(required=True)
    q.add_argument('--dep', help='code du département (58, 2A, 974…)'); q.add_argument('--epci', help='numéro SIREN de l\'intercommunalité'); q.add_argument('--exemple', action='store_true', help='territoire inventé, sans réseau')
    ap.add_argument('--nom', help='nom complet de la collectivité'); ap.add_argument('--court', help='nom court du territoire, celui des titres'); ap.add_argument('--dossier', default='ma-base')
    ap.add_argument('--annees', help='années des licences, séparées par des virgules'); ap.add_argument('--cache', help='dossier où garder les extraits téléchargés'); ap.add_argument('--cafile')
    ap.add_argument('--sans-licences', action='store_true'); ap.add_argument('--sans-equipements', action='store_true')
    a = ap.parse_args()
    nom, feats, source = communes_du_territoire(a); a.court = a.court or nom; a.nom = a.nom or a.court
    if not a.exemple:
        poser_cantons(feats, a.cafile)
        if len({f['properties'].get('canton') for f in feats}) < 2:
            for f in feats:
                f['properties'].pop('canton', None)
    T = territoire.construire(a.court, feats, source); T['dep'] = (a.dep or '').upper().zfill(2); codes = set(T['communes']); niveau = 'Département' if a.dep else 'Commune ou intercommunalité'
    print(f'{a.court} : {len(codes)} communes, {sum(c[1] for c in T["communes"].values()):_} habitants.'.replace('_', ' '))
    licences, clubs, equip, regions, pops, ans = {}, {}, [], {}, {}, []
    if not a.exemple:
        depts = sorted({territoire_dep(c) for c in codes}); infos = {d['code']: d for d in lire_json(f'{GEO}/departements?fields=nom,code,codeRegion', a.cafile)}; noms_r = {r['code']: r['nom'] for r in lire_json(f'{GEO}/regions?fields=nom,code', a.cafile)}
        if not a.sans_licences:
            pop = collections.Counter(); popr = collections.Counter(); metro = 0
            for c in lire_json(f'{GEO}/communes?fields=code,population,codeDepartement,codeRegion', a.cafile):
                p = c.get('population') or 0; pop[c.get('codeDepartement')] += p; popr[c.get('codeRegion')] += p; metro += p
            r = infos[depts[0]]['codeRegion']; regions = {noms_r[r]: popr[r]}; voisins = [d for d, i in infos.items() if i['codeRegion'] == r]; pops = {'France': metro, 'departements': {d: (infos[d]['nom'], pop[d]) for d in (voisins if a.dep else depts)}}
            U, K = fichiers(LICENCES, r'/lic-data-(\d{4})\.csv$', a.cafile), fichiers(LICENCES, r'/clubs-data-(\d{4})\.csv$', a.cafile)
            ans = sorted(int(x) for x in a.annees.split(',')) if a.annees else sorted({max(U), max((y for y in U if y <= max(U) - 4), default=max(U))}); manque = [y for y in ans if y not in U]
            if manque:
                raise SystemExit(f'Licences : pas de fichier pour {", ".join(map(str, manque))}. Années publiées : {", ".join(map(str, sorted(U)))}.')
            cle = a.dep or a.epci
            for y in ans:
                print(f'Licences {y} : lecture du fichier national, quelques minutes…', flush=True)
                licences[y] = en_cache(a, f'licences-{cle}-{y}', lambda: lire_licences(ouvrir(U[y], a.cafile), codes, None, set(depts)))
            if ans[-1] in K:
                clubs = en_cache(a, f'clubs-{cle}-{ans[-1]}', lambda: lire_clubs(ouvrir(K[ans[-1]], a.cafile), codes))
        if not a.sans_equipements:
            for d in depts:
                print(f'Équipements sportifs, département {d}…', flush=True)
                equip += en_cache(a, f'equipements-{d}', lambda: lire_json(EQUIPEMENTS + '?' + urllib.parse.urlencode({'where': f'dep_code="{d}"', 'select': 'new_code,aps_name'}), a.cafile))
    com, fed, pra = tables(T, licences, clubs, [e for e in equip if str(e.get('new_code')) in codes], a.court, niveau, regions, pops)
    s = ecrire(a, T, com, fed, pra, ans)
    print(f'\nÉcrit dans « {s} » : {len(com)} communes, {sum(c["Licences"] for c in com):_} licences, {sum(c["Equipements"] for c in com):_} équipements, {len(fed)} fédérations.'.replace('_', ' '))
    print('À adapter ensuite dans la base : « La collectivité » (service, élus, convention) et « Crédits et barèmes » : les montants fournis sont des exemples.')
    print(f'Fabriquer la base : python3 fabriquer_base.py {s}/subventions.json --serveur https://… --espace N')
    return 0


def territoire_dep(code):
    return code[:3] if code[:2] in ('97', '98') else code[:2]


if __name__ == '__main__':
    sys.exit(main())
