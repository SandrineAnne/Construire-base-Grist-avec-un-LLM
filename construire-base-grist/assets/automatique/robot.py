#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Le robot de nuit : il lit la base, vérifie, puis met à jour une page publique. Si un contrôle refuse, l'ancienne version reste.

    python3 robot.py robot.json              fait le travail
    python3 robot.py robot.json --essai      dit ce qu'il ferait, sans rien écrire
    python3 robot.py robot.json --forcer     accepte une forte baisse du nombre de lignes, après l'avoir vérifiée

Aucun module à installer. Aucune IA. Il lit la base, il n'y écrit jamais. Seules les colonnes nommées dans robot.json sortent.
Ses messages donnent des nombres et des noms de colonnes, jamais le contenu d'une case : le journal d'un dépôt public se lit de partout.

Réglages hors du fichier : GRIST_CLE (la clé d'accès, un secret du dépôt), et si besoin GRIST_SERVEUR et GRIST_BASE.
Rend 0 si tout va bien, publié ou rien de neuf ; 1 si un contrôle refuse : GitHub ou GitLab envoie alors un courriel."""
import argparse, base64, csv, datetime, hashlib, html, io, json, os, pathlib, re, sqlite3, sys, unicodedata, urllib.error, urllib.parse, urllib.request, zoneinfo

ICI = pathlib.Path(__file__).resolve().parent
try: PARIS = zoneinfo.ZoneInfo(os.environ.get('FUSEAU', 'Europe/Paris'))
except zoneinfo.ZoneInfoNotFoundError: PARIS = datetime.datetime.now().astimezone().tzinfo          # Windows ne connaît pas toujours les fuseaux : celui du poste
MOIS = 'janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split()
COURRIEL, TELEPHONE = re.compile(r'[^\s@<>]+@[^\s@<>]+\.[a-zA-Z]{2,}'), re.compile(r'(?<!\d)(?:\+33|0033|0)\s*[1-9](?:[\s.\-]*\d{2}){4}(?!\d)')
sans_accent = lambda t: ''.join(c for c in unicodedata.normalize('NFD', t.casefold()) if not unicodedata.combining(c))
pl = lambda n, un, des: f'{n} {des if n > 1 else un}'


class Refus(Exception):
    """Un contrôle refuse : la phrase dit quoi faire, sans jamais citer une donnée."""


# ---------- Lire ----------
class Base:
    """Un document Grist, par son interface (clé en lecture seule) ou dans un fichier .grist. Une table n'est lue que si on la demande."""

    def __init__(self, r, dossier):
        self.base, self.serveur, self.cle = os.environ.get('GRIST_BASE') or r.get('base', ''), (os.environ.get('GRIST_SERVEUR') or r.get('serveur', '')).rstrip('/'), os.environ.get('GRIST_CLE', '')
        self.vues, self.fichier = {}, dossier / self.base if self.base.endswith('.grist') else None
        if not self.base: raise Refus('Il manque « base » dans robot.json : l’identifiant du document, dans son adresse.')
        if self.fichier and not self.fichier.is_file(): raise Refus(f'Le fichier {self.base} est introuvable.')
        if not self.fichier and not self.serveur.startswith(('https://', 'http://localhost', 'http://127.0.0.1')): raise Refus('« serveur » doit commencer par https:// : sinon la clé voyagerait en clair.')

    def _api(self, chemin):
        q = urllib.request.Request(f'{self.serveur}/api/docs/{urllib.parse.quote(self.base)}/{chemin}', headers={'X-Requested-With': 'XMLHttpRequest', **({'Authorization': 'Bearer ' + self.cle} if self.cle else {})})
        try:
            with urllib.request.urlopen(q, timeout=60) as rep: return json.load(rep)
        except urllib.error.HTTPError as e:
            raise Refus({401: 'Grist refuse la clé : elle manque, ou elle a changé (secret GRIST_CLE).', 403: 'Cette clé n’a pas le droit de lire cette table.', 404: f'Grist ne trouve pas « {chemin.split("/")[1]} ».'}.get(e.code, f'Grist répond par une erreur {e.code}.')) from None
        except (urllib.error.URLError, TimeoutError, ValueError): raise Refus('Grist ne répond pas.') from None

    def table(self, t):
        """{'types': {colonne: type}, 'lignes': [{id, colonne: valeur}]}"""
        if t in self.vues: return self.vues[t]
        if not re.fullmatch(r'[A-Za-z]\w*', t): raise Refus('Un nom de table ne contient que des lettres, des chiffres et _.')
        if self.fichier:
            c = sqlite3.connect(self.fichier.resolve().as_uri() + '?mode=ro', uri=True)
            types = dict(c.execute('SELECT c.colId, c.type FROM _grist_Tables_column c JOIN _grist_Tables t ON c.parentId = t.id WHERE t.tableId = ?', (t,)))
            if not types: c.close(); raise Refus(f'La table « {t} » n’existe pas dans la base.')
            q = c.execute(f'SELECT * FROM "{t}" ORDER BY manualSort'); noms = [d[0] for d in q.description]; lignes = [dict(zip(noms, l)) for l in q]; c.close()
        else:
            types = {k['id']: k['fields']['type'] for k in self._api(f'tables/{t}/columns')['columns']}; lignes = [{'id': l['id'], **l['fields']} for l in self._api(f'tables/{t}/records')['records']]
        self.vues[t] = {'types': types, 'lignes': lignes}; return self.vues[t]

    def valeur(self, t, ligne, chemin):
        """« Montant », ou « Organisme.Nom » pour suivre un lien."""
        c, _, suite = chemin.partition('.'); types = self.table(t)['types']
        if c not in types: raise Refus(f'La colonne « {c} » n’existe pas dans « {t} » : a-t-elle été renommée ?')
        genre, _, cible = types[c].partition(':'); v = ligne.get(c)
        if genre == 'Ref':
            if not suite: raise Refus(f'« {t}.{c} » est un lien : écrire la colonne à montrer, par exemple « {c}.Nom ».')
            autre = next((x for x in self.table(cible)['lignes'] if x['id'] == v), None) if v else None
            if autre is None: self.valeur(cible, {}, suite); return None
            return self.valeur(cible, autre, suite)
        if suite or genre == 'RefList': raise Refus(f'« {t}.{chemin} » ne peut pas être suivi : seul un lien simple le peut.')
        if isinstance(v, bytes) or isinstance(v, list) and v[:1] and v[0] in 'EUX': raise Refus(f'« {t}.{c} » contient une formule en erreur. La corriger dans la base.')
        if v in (None, ''): return None
        if genre in ('Date', 'DateTime'): d = datetime.datetime.fromtimestamp(v, datetime.timezone.utc); return (d.astimezone(PARIS) if genre == 'DateTime' else d).strftime('%Y-%m-%d')
        if genre == 'Bool': return bool(v)
        if genre == 'ChoiceList': return ', '.join(v[1:] if isinstance(v, list) else json.loads(v))
        return (int(v) if isinstance(v, float) and v == int(v) else v) if isinstance(v, (int, float)) else str(v).strip()


# ---------- Vérifier ----------
def surveiller(base, r):
    """Les contrôles de la page « Entretenir la base » : un seul « À corriger », et rien ne paraît."""
    if not r: return []
    t, L = r['table'], base.table(r['table'])['lignes']; mauvais = [str(base.valeur(t, l, r.get('nom', 'Controle'))) for l in L if base.valeur(t, l, r.get('colonne', 'Etat')) in r.get('refuse', ['À corriger'])]
    if not L: raise Refus(f'« {t} » est vide : aucun contrôle ne garde la base.')
    if mauvais: raise Refus(f'La base signale {pl(len(mauvais), "point", "points")} à corriger : ' + ' ; '.join(mauvais) + '.')
    return [f'{pl(len(L), "contrôle", "contrôles")} de la base au vert']


def lignes(base, p):
    """Les lignes à publier, dans l'ordre, avec les seules colonnes demandées."""
    t, C = p['table'], p['colonnes']; T = base.table(t); garder = p.get('garder', {}); L = []
    for l in T['lignes']:
        if l.get('Exemple') and not p.get('exemples'): continue
        if all(base.valeur(t, l, c) in v for c, v in garder.items()): L.append({'id': l['id'], **{c['nom']: base.valeur(t, l, c['lire']) for c in C}})
    for c in list(garder) + [c['lire'] for c in C]: base.valeur(t, {}, c)                # une colonne renommée se voit même quand aucune ligne n'est gardée
    tri = p.get('trier', C[0]['nom']); n = tri.lstrip('-')
    if n not in {c['nom'] for c in C}: raise Refus(f'« trier » cite « {n} », qui n’est pas dans les colonnes publiées.')
    pleines, vides = [x for x in L if x[n] is not None], [x for x in L if x[n] is None]
    return sorted(pleines, key=lambda x: (sans_accent(x[n]) if isinstance(x[n], str) else x[n], x['id']), reverse=tri.startswith('-')) + vides


def controler(p, L, avant, forcer):
    """Ce qui doit être vrai avant qu'une page paraisse. Aucun message ne cite une donnée."""
    dit, mini = [], p.get('au_moins', 1); titre = p['colonnes'][0]['nom']
    if len(L) < mini: raise Refus(f'{pl(len(L), "ligne", "lignes")} à publier, {mini} attendues au moins.')
    dit.append(pl(len(L), 'ligne', 'lignes'))
    if avant and len(L) < len(avant) * (1 - p.get('baisse_max', 30) / 100) and not forcer: raise Refus(f'{len(avant)} lignes hier, {len(L)} aujourd’hui : trop de disparues pour publier sans qu’une personne regarde. Si c’est voulu, relancer avec --forcer.')
    vides = sum(not x[titre] for x in L)
    if vides: raise Refus(f'{pl(vides, "ligne n’a", "lignes n’ont")} pas de « {titre} ».')
    if not p.get('coordonnees'):
        for c in p['colonnes']:
            for nom, m in (('une adresse de courriel', COURRIEL), ('un numéro de téléphone', TELEPHONE)):
                n = sum(bool(m.search(str(x[c['nom']]))) for x in L if isinstance(x[c['nom']], str))
                if n: raise Refus(f'« {c["nom"]} » contient {nom} sur {pl(n, "ligne", "lignes")}. L’enlever, ou écrire "coordonnees": true si tout le monde peut la lire.')
        dit.append('aucun courriel ni téléphone')
    return dit


# ---------- Écrire ----------
NB = '\u00a0'


def dit_date(iso): a, m, j = map(int, iso.split('-')); return f"{j}{'er' if j == 1 else ''} {MOIS[m - 1]} {a}"


def page(p, L, le):
    """La page publique : un seul fichier, sans appel au dehors, avec sa recherche."""
    e = html.escape; C = [{k: c[k] for k in ('nom', 'unite', 'filtre') if k in c} for c in p['colonnes']]; total = next((c for c in p['colonnes'] if c.get('total')), None)
    phrase = pl(len(L), p.get('une', 'ligne'), p.get('des', 'lignes')) + (f", {format(sum(x[total['nom']] or 0 for x in L), ',.0f').replace(',', NB)}{NB}{total.get('unite', '')}" if total else '')
    m = (ICI / 'page.html').read_text(encoding='utf-8'); script = re.search(r'<script>(.*?)</script>', m, re.S)[1]
    D = json.dumps({'colonnes': C, 'lignes': [[x[c['nom']] for c in C] for x in L]}, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c').replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')
    poser = {'EMPREINTE': base64.b64encode(hashlib.sha256(script.encode()).digest()).decode(), 'TITRE': e(p['titre']), 'ROLE': e(p.get('role', '')), 'PHRASE': e(phrase), 'EXEMPLES': '<span class="ex">Exemples inventés</span>' if p.get('exemples') else '', 'CSV': e(pathlib.Path(p['fichier']).stem + '.csv'), 'LE': e(dit_date(le)), 'DONNEES': D}
    return re.sub(r'__(' + '|'.join(poser) + r')__', lambda z: poser[z[1]], m)


def en_csv(p, L):
    """Le même contenu, pour un tableur. Une case qui commence comme une formule est neutralisée."""
    f = io.StringIO(); w = csv.writer(f, delimiter=';'); N = [c['nom'] for c in p['colonnes']]; sur = lambda v: '' if v is None else 'oui' if v is True else 'non' if v is False else str(v).replace('.', ',') if isinstance(v, float) else "'" + v if isinstance(v, str) and v[:1] in '=+-@\t\r' else v
    w.writerow(N); w.writerows([sur(x[n]) for n in N] for x in L); return '\ufeff' + f.getvalue()


def ecarts(avant, L):
    """Ce qui a changé, en nombres."""
    a, b = {x['id']: x for x in avant or []}, {x['id']: x for x in L}; n = [(len(b.keys() - a.keys()), 'ajoutée', 'ajoutées'), (len(a.keys() - b.keys()), 'retirée', 'retirées'), (sum(a[i] != b[i] for i in a.keys() & b.keys()), 'modifiée', 'modifiées')]
    return 'Première publication' if avant is None else ', '.join(pl(*x) for x in n if x[0]) or 'Présentation refaite'


def releve(r):
    """Un fichier public (data.gouv.fr, une collectivité) rangé en JSON, prêt à lire depuis un écran de la base."""
    if not r['adresse'].startswith(('https://', 'http://localhost', 'http://127.0.0.1')): raise Refus('Une adresse commence par https://.')
    try:
        with urllib.request.urlopen(urllib.request.Request(r['adresse'], headers={'User-Agent': 'robot-de-nuit'}), timeout=120) as rep: brut = rep.read(50_000_001)
    except (urllib.error.URLError, TimeoutError): raise Refus('Ce fichier public ne répond pas.') from None
    if len(brut) > 50_000_000: raise Refus('Ce fichier public dépasse 50 Mo.')
    try: texte = brut.decode('utf-8-sig')
    except UnicodeDecodeError: texte = brut.decode('cp1252', 'replace')
    q = csv.DictReader(io.StringIO(texte), delimiter=r.get('separateur') or max(';,\t', key=texte.split('\n', 1)[0].count)); manque = [c for c in r['colonnes'].values() if c not in (q.fieldnames or [])]
    if manque: raise Refus('Colonnes absentes du fichier public : ' + ', '.join(manque) + '. Sa présentation a changé.')
    L = [{n: (l[c] or '').strip() for n, c in r['colonnes'].items()} for l in q]
    if len(L) < r.get('au_moins', 1): raise Refus(f'{pl(len(L), "ligne", "lignes")} dans le fichier public, {r["au_moins"]} attendues au moins.')
    return L


def journal(J):
    """Ce que le robot a fait, lisible par n'importe qui."""
    e = html.escape; quand = lambda t: (lambda d: f'{dit_date(d.date().isoformat())} à {d.hour} h {d.minute:02d}')(datetime.datetime.fromisoformat(t).astimezone(PARIS))
    L = ''.join(f"<li><h2>{quand(x['le'])}</h2>" + ''.join(f"<p><strong>{e(y['quoi'])}</strong> : {e(y['change'])}.<br><span>Vérifié : {e(', '.join(y['verifie']))}.</span></p>" for y in x['fait']) + '</li>' for x in J[:30])
    return (ICI / 'journal.html').read_text(encoding='utf-8').replace('__LISTE__', L)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('reglages', type=pathlib.Path); a.add_argument('--essai', action='store_true'); a.add_argument('--forcer', action='store_true'); a = a.parse_args()
    dire = lambda *x: print(*x, flush=True); r = json.loads(a.reglages.read_text(encoding='utf-8')); dossier = a.reglages.resolve().parent; site = dossier / os.environ.get('SITE', r.get('site', 'site')); maintenant = datetime.datetime.now(datetime.timezone.utc); le = maintenant.astimezone(PARIS).date().isoformat(); refus, ecrire, fait = 0, {}, []
    marque = hashlib.sha256(b''.join((ICI / f).read_bytes() for f in ('robot.py', 'page.html')) + json.dumps(r.get('pages', []), sort_keys=True).encode()).hexdigest()[:12]
    lu = lambda f: json.loads((site / f).read_text(encoding='utf-8')) if (site / f).exists() else None; J = lu('journal.json') or []
    base = verifie = None
    if r.get('pages') or r.get('surveiller'):
        try: base = Base(r, dossier); verifie = surveiller(base, r.get('surveiller')); dire('✓ La base :', ', '.join(verifie) or 'lue')
        except Refus as x: refus += 1; dire('✗ La base.', x, 'Rien n’est publié.')
    for p in r.get('pages', []) if verifie is not None else []:
        try:
            nom = pathlib.PurePosixPath(p['fichier']); js = nom.stem + '.json'
            if nom.name != p['fichier'] or nom.suffix != '.html' or nom.stem == 'journal': raise Refus('« fichier » est un simple nom, comme index.html.')
            L = lignes(base, p); avant = lu(js); dit = controler(p, L, avant, a.forcer)
            if avant == L and J and J[0].get('marque') == marque and (site / p['fichier']).exists(): dire(f"✓ {p['titre']} : rien de neuf."); continue
            ecrire |= {p['fichier']: page(p, L, le), js: json.dumps(L, ensure_ascii=False, indent=1), nom.stem + '.csv': en_csv(p, L)}; fait.append({'quoi': p['titre'], 'change': ecarts(avant, L), 'verifie': verifie + dit}); dire(f"✓ {p['titre']} : {ecarts(avant, L).lower()}. Vérifié :", ', '.join(dit) + '.')
        except Refus as x: refus += 1; dire(f"✗ {p.get('titre', 'Page')}.", x, 'L’ancienne version reste.')
    for z in r.get('releves', []):
        try:
            if pathlib.PurePosixPath(z['fichier']).name != z['fichier'] or not z['fichier'].endswith('.json') or z['fichier'] == 'journal.json': raise Refus('« fichier » est un simple nom, comme communes.json.')
            L = releve(z)
            if lu(z['fichier']) == L: dire(f"✓ {z['fichier']} : rien de neuf."); continue
            ecrire[z['fichier']] = json.dumps(L, ensure_ascii=False, separators=(',', ':')); fait.append({'quoi': z.get('titre', z['fichier']), 'change': 'Nouveau relevé', 'verifie': [pl(len(L), 'ligne', 'lignes')]}); dire(f"✓ {z['fichier']} : {pl(len(L), 'ligne', 'lignes')}.")
        except Refus as x: refus += 1; dire(f"✗ {z['fichier']}.", x, 'L’ancienne version reste.')
    if ecrire and not a.essai:
        J = [{'le': maintenant.isoformat(timespec='minutes'), 'marque': marque, 'fait': fait}] + J[:59]; site.mkdir(parents=True, exist_ok=True)
        for f, t in {**ecrire, 'journal.json': json.dumps(J, ensure_ascii=False, indent=1), 'journal.html': journal(J)}.items(): (site / f).write_text(t, encoding='utf-8', newline='')
    dire('Essai : rien n’est écrit.' if a.essai else f'{pl(refus, "refus", "refus")}. Lire les lignes ✗ ci-dessus.' if refus else 'Tout est à jour.'); return 1 if refus else 0


if __name__ == '__main__':
    sys.exit(main())
