# SPDX-License-Identifier: EUPL-1.2
"""Fabrique le dossier de chaque base : sa page, ses écrans prêts à copier, sa skill ; et la page d'accueil du site.
Rien n'est écrit à la main en double : les textes propres à une base sont dans catalogue.json, tout le reste vient de
construire-base-grist/assets/bases-types/ (le .json et le .grist). tests/test_bases.py refuse un dossier en retard.

    python3 bases/assembler.py             refait tout
    python3 bases/assembler.py --controle  dit ce qui est en retard, sans rien écrire
"""
import hashlib
import html
import io
import json
import pathlib
import re
import sqlite3
import sys
import unicodedata
import zipfile

ICI = pathlib.Path(__file__).resolve().parent
RACINE, SKILL = ICI.parent, ICI.parent / 'construire-base-grist'
TYPES, MODELES = SKILL / 'assets/bases-types', SKILL / 'assets/widgets-modeles'
DEPOT = 'https://github.com/SandrineAnne/construire-base-grist-avec-un-llm'
BRUT = 'https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main'
SITE = 'https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM'                       # majuscules comprises : l'adresse que donne GitHub Pages
sys.path.insert(0, str(SKILL / 'scripts'))
import fabriquer_base  # noqa: E402
C = json.loads((ICI / 'catalogue.json').read_text(encoding='utf-8'))
ROLES = {'referentiel': 'liste de réglage', 'objet': 'ce qu\'on suit', 'evenement': 'ce qui se passe', 'suivi': 'suivi', 'alerte': 'alertes', 'document': 'textes et documents'}
ECRANS = {'guichet.html': 'La page d\'entrée : chercher, voir une fiche, saisir, suivre, importer un tableur',
          'indicateurs.html': 'Tableau de bord, territoires et cartes ; se règle tout seul sur la table choisie',
          'tableau-de-bord.html': 'Les chiffres clés et ce qui est en retard', 'carte-etiquettes.html': 'Carte des lieux, noms lisibles, couleur selon l\'état',
          'fiche-selection.html': 'Une fiche d\'une page sur le site choisi, à imprimer', 'analyseur-pdf.html': 'Lit un rapport PDF et propose les anomalies à enregistrer',
          'formulaire-saisie.html': 'Saisie sur place, au téléphone ou à la tablette', 'statistiques.html': 'Statistiques, zones blanches et PDF pour les élus',
          'carte-seances.html': 'Carte des séances, filtrée par dates, thème et intervenant', 'planning-equipe.html': 'La grille du mois, la pose des jours et les soldes',
          }
COMMUNS = ['LICENSE', 'references/bases-types.md', 'references/guichet.md', 'references/widgets.md', 'references/questionnaire.md', 'references/reprise-donnees.md', 'references/rapatriement-local.md',
           'references/fiche-service-informatique.md', 'references/droits.md', 'references/gerer-la-base.md', 'references/maintenance-dsi.md', 'scripts/poser_droits.py', 'scripts/fabriquer_base.py', 'scripts/creer_base_grist.py', 'scripts/valider_schema.py', 'scripts/modeles_import.py',
           'scripts/preparer_import.py', 'scripts/importer_grist.py', 'scripts/inspecter_grist.py', 'scripts/fiche_utilisateur.py', 'scripts/fiches.py', 'scripts/analyser_tableurs.py']
BUDGET = ['LICENSE', 'references/base-budget.md', 'references/droits.md', 'references/gerer-la-base.md', 'references/maintenance-dsi.md', 'scripts/poser_droits.py', 'scripts/fiches.py', 'scripts/fiche_utilisateur.py', 'scripts/preparer_budget.py', 'scripts/fabriquer_base.py', 'scripts/creer_base_grist.py', 'scripts/valider_schema.py', 'assets/exemples/extraction-budget-fictive.csv']


RENOMMES = {'Semaines types': 'De quand à quand ?', 'Planning d’un agent': 'Relevé d’un agent'}          # titre d'une version publiée par erreur : les bases déjà installées sont reconnues
GERER = ('Acces', 'Evolutions')          # la page « Gérer la base » arrive par une évolution : son absence ne doit pas bloquer la mise à jour des autres écrans


def lire(i):
    return fabriquer_base.etendre(json.loads((TYPES / f'{i}.json').read_text(encoding='utf-8')))


def court(t):
    return re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower()).strip('-')


def ecrans(i):
    """Le code de chaque écran tel qu'il est dans la base, dans l'ordre des pages : [(page, fichier, code, modèle)]."""
    b, base = lire(i), sqlite3.connect(f'file:{TYPES / i}.grist?mode=ro&immutable=1', uri=True)
    vus = [json.loads(o)['html'] for (o,) in base.execute("select options from _grist_Views_section where parentKey='creator' order by id")]
    base.close(); W = b['widgets']; assert len(vus) >= len(W), i
    return [(w['page'], court(w['page']) + '.html', h, w.get('modele') or w['ecran']) for w, h in zip(W, vus)]


def reglage(m):
    """Le fichier d'où vient un écran, relatif à la skill : modèle commun, écran propre à la base, ou réglage du moteur d'écrans."""
    return f'assets/bases-types/{m}' if '/' in m else f'assets/ecrans/ecrans/{m}' if m.endswith('.js') else f'assets/widgets-modeles/{m}'


def moteur():
    """De quoi refaire les écrans d'une base sans tableau au menu : le moteur, la charte, l'assembleur, les essais."""
    return ['references/ecrans.md', *sorted(p.relative_to(SKILL).as_posix() for p in (SKILL / 'assets/ecrans').glob('*') if p.is_file()), 'assets/ecrans/exemple/faux_grist.js', 'scripts/exporter_donnees_test.py']


LIVRES = {'Reglages': ('Cle', ('Regle', 'Unite', 'Source', 'Sens', 'Adresse', 'Relu_le'), ('Valeur',)), 'Controles_base': ('Cle', ('Controle', 'Que_faire', 'Gravite'), ()),
          'Entretien': ('Geste', ('Pourquoi', 'Comment', 'Tous_les'), ()), 'Signal': ('Libelle', (), ())}          # les textes livrés avec une base : leur clé, ce qui se corrige, et ce qui ne s'écrit que dans une ligne nouvelle


def structure(i, grist=None, avant=None, v=None):
    """Ce que « Entretenir la base » compare pour mettre à jour une base déjà remplie : chaque colonne, chaque formule, chaque texte livré, lus dans le .grist publié,
    avec l'empreinte de ceux des versions d'avant. Une formule changée par le service ne ressemble à aucune : elle sera signalée, pas écrasée. Aucune donnée inventée n'y figure."""
    b = lire(i); g = sqlite3.connect(f'file:{grist or TYPES / (i + ".grist")}?mode=ro&immutable=1', uri=True); g.row_factory = sqlite3.Row; q = lambda s, *a: [dict(x) for x in g.execute(s, a)]; v = v or b['version']
    sha = lambda x: hashlib.sha256(('' if x is None else str(x)).encode()).hexdigest(); avant = avant or {}; debut = avant.get('debut', v)
    def suivre(vu, champs, neuf):
        """Les empreintes d'avant : celles déjà connues, et celle de la version publiée si elle change."""
        r = {c: [x for x in dict.fromkeys((vu.get('anciens') or {}).get(c, []) + [sha(vu['v'][c] if 'v' in vu else vu.get(c, ''))]) if x != sha(neuf.get(c, ''))] for c in champs if vu}; return {c: x for c, x in r.items() if x}
    K = {k['id']: k for k in q('select * from _grist_Tables_column')}; T = []; noms = {t['id']: (t.get('libelle') or t['id']).replace("'", '’') for t in b['tables']}
    for t in q("select * from _grist_Tables where tableId<>'' order by id"):
        at = next((x for x in avant.get('tables', []) if x['id'] == t['tableId']), {}); C = []
        for k in sorted((k for k in K.values() if k['parentId'] == t['id'] and k['colId'] != 'manualSort' and not k['colId'].startswith('gristHelper')), key=lambda k: k['parentPos']):
            c = {'id': k['colId'], 'type': k['type'], 'libelle': k['label'], 'formule': k['formula'] or '', 'calcul': bool(k['isFormula'] and k['formula']), 'options': k['widgetOptions'] or '', 'vu': K[k['visibleCol']]['colId'] if k['visibleCol'] in K else ''}
            ac = next((x for x in at.get('colonnes', []) if x['id'] == c['id']), {}); assert not ac or c['calcul'] or ac['type'] == c['type'], f'{i} : {t["tableId"]}.{c["id"]} change de type, la mise à jour ne sait pas le faire'
            a = suivre(ac, ('formule', 'options'), c); C.append({**{x: y for x, y in c.items() if y or x in ('id', 'type', 'libelle')}, 'depuis': ac.get('depuis', v), **({'anciens': a} if a else {})})
        perdu = {x['id'] for x in at.get('colonnes', [])} - {x['id'] for x in C}; assert not perdu, f'{i} : {t["tableId"]}, colonnes disparues {perdu}'
        T.append({'id': t['tableId'], 'libelle': noms.get(t['tableId'], t['tableId']), 'depuis': at.get('depuis', v), 'colonnes': C})
    L = []; connues = {t['id'] for t in T}; renomme = (b.get('mise_a_jour') or {}).get('renomme', {})
    for t, (cle, champs, plus) in LIVRES.items():
        if t not in connues:
            continue
        al = next((x for x in avant.get('lignes', []) if x['table'] == t), {'lignes': []}); R = []
        for r in q(f'select * from {t} order by id'):
            vus = [x for x in [renomme.get(r[cle])] if x]; a = next((x for x in al['lignes'] if x['cle'] in (r[cle], *vus)), {}); n = {c: r[c] for c in champs}; s = suivre(a, champs, n); R.append({'cle': r[cle], **({'vus': vus} if vus else {}), 'v': n, **({'plus': {c: r[c] for c in plus}} if plus else {}), 'depuis': a.get('depuis', v), **({'anciens': s} if s else {})})
        L.append({'table': t, 'cle': cle, 'lignes': R})
    P = []
    for s in q("select s.options, w.name, t.tableId, p.indentation from _grist_Views_section s join _grist_Views w on w.id=s.parentId join _grist_Tables t on t.id=s.tableRef join _grist_Pages p on p.viewRef=w.id where s.parentKey='creator' order by p.pagePos"):
        e = re.search(r'<title>([^<]*)</title>', json.loads(s['options'])['html'])[1]; a = next((x for x in avant.get('pages', []) if x['ecran'] in (e, RENOMMES.get(e))), {}); k = suivre({'nom': a['nom'], 'anciens': {'nom': a.get('anciens', [])}} if a else {}, ('nom',), {'nom': s['name']}).get('nom'); P.append({'ecran': e, 'nom': s['name'], 'table': s['tableId'], 'dans': s['indentation'], **({'anciens': k} if k else {})})
    g.close(); m = b.get('mise_a_jour') or {}; return {'debut': debut, 'tables': T, 'lignes': L, 'pages': P, 'choix': m.get('choix', []), **({'droits': m['droits']} if m.get('droits') else {})}


def publier(i, E):
    """versions.json, et structure.json pour une base qui sait se mettre à jour quand elle est remplie.
    Une base installée avant cette capacité ne lit que « ecrans » : elle y trouve la seule page « Entretenir la base », et la consigne. Une fois cette page changée, elle lit « tout »."""
    v = versions(i, E); b = lire(i)
    if not v or not b.get('mise_a_jour'):
        return {'versions.json': v} if v else {}
    f = ICI / i / 'ecrans/structure.json'; s = json.dumps(structure(i, avant=json.loads(f.read_text(encoding='utf-8')) if f.exists() else None), ensure_ascii=False, separators=(',', ':')) + '\n'; assert len(s) < 390000, (i, len(s)); v = json.loads(v)
    return {'structure.json': s, 'versions.json': json.dumps({'version': v['version'], 'date': v['date'], 'dit': b['mise_a_jour']['consigne'], 'ecrans': [e for e in v['ecrans'] if e['titre'] == 'Entretenir la base'], 'colonnes': {}, 'nouveau': v['dit'], 'tout': v['ecrans'],
                                                              'structure': {'fichier': 'structure.json', 'sha256': hashlib.sha256(s.encode()).hexdigest()}}, ensure_ascii=False, indent=1) + '\n'}


def versions(i, E):
    """Le fichier que lit « Entretenir la base » : l'empreinte de chaque écran, et celles d'avant. Rien pour une base sans cette page."""
    b = lire(i); f = ICI / i / 'ecrans/versions.json'
    if not b.get('nouveautes'):
        return None
    avant = {t: e for v in [json.loads(f.read_text(encoding='utf-8'))] for e in v.get('tout') or v['ecrans'] for t in [*e.get('autres', []), e['titre']]} if f.exists() else {}; L = []
    origine = lambda m: (re.search(r'<title>([^<]*)</title>', fabriquer_base.chemin_widget(m).read_text(encoding='utf-8')) or [0, ''])[1] if m.endswith('.html') else ''
    tous = [re.search(r'<title>([^<]*)</title>', h)[1] for _, _, h, _ in E] + [origine(m) for *_, m in E]; assert len(set(tous[:len(E)])) == len(E), f'{i} : deux écrans portent le même titre'
    for _, nom, h, m in E:
        t, s = re.search(r'<title>([^<]*)</title>', h)[1], hashlib.sha256(h.encode()).hexdigest(); o = origine(m); autres = [o] if o and o != t and tous.count(o) == 1 else [RENOMMES[t]] if t in RENOMMES else []   # le titre du modèle, porté par les bases plus anciennes
        a = avant.get(t) or next((avant[x] for x in autres if x in avant), {})
        L.append({'titre': t, **({'autres': autres} if autres else {}), 'fichier': nom, 'sha256': s, 'anciens': [x for x in dict.fromkeys(a.get('anciens', []) + ([a['sha256']] if a else [])) if x != s][-40:]})
    n = b['nouveautes'][0]; assert n['version'] == b['version'], f'{i} : dire dans « nouveautes » ce que change la version {b["version"]}'
    return json.dumps({'version': n['version'], 'date': n['date'], 'dit': n['dit'], 'ecrans': L, 'colonnes': {t['id']: [c['id'] for c in t['colonnes']] for t in b['tables'] if t['id'] not in GERER}}, ensure_ascii=False, indent=1) + '\n'


def pieces(i):
    """Fichiers joints cités par les données fictives (un rapport PDF inventé, par exemple)."""
    return sorted({(TYPES / x).resolve().relative_to(SKILL).as_posix() for x in re.findall(r'"fichier:([^"\n]+)"', (TYPES / f'{i}.json').read_text(encoding='utf-8')) if (TYPES / x).exists()})


def liens(i):
    g = f'{BRUT}/construire-base-grist/assets/bases-types/{i}.grist'
    return f'{SITE}/essayer/?base={i}', g, f'{BRUT}/bases/{i}/{i}-grist.skill'


def tableau_tables(b):
    L = ['| Table | Ce que c\'est | Colonnes | dont calculées |', '|---|---|---|---|']
    for t in b['tables']:
        n = sum('formule' in c for c in t['colonnes']); L.append(f"| {t['libelle']} | {ROLES.get(t['role'], t['role'])} | {len(t['colonnes'])} | {n or '–'} |")
    return '\n'.join(L)


def listes(b):
    """Les listes à remplacer par les siennes. Une table où tout se calcule sert aux écrans : personne n'y écrit."""
    return [t['libelle'] for t in b['tables'] if t['role'] == 'referentiel' and not all('formule' in x for x in t['colonnes'] if not x.get('cle'))]


def tableau_ecrans(i, E):
    dit = {w['page']: w['dit'] for w in lire(i)['widgets'] if w.get('dit')}
    L = ['| Page | Ce qu\'elle fait | Code prêt à coller | Modèle d\'origine |', '|---|---|---|---|']
    for page, f, _, m in E:
        src = f'../../construire-base-grist/{reglage(m)}'
        L.append(f"| {page} | {dit.get(page) or ECRANS[m]} | [`{f}`](ecrans/{f}) | [`{m.split('/')[-1]}`]({src}) |")
    return '\n'.join(L)


def puces(L):
    return '\n'.join(f'- {x}' for x in L)


def page(c):
    i, b, E = c['id'], lire(c['id']), ecrans(c['id']); essai, base, skill = liens(i); R = listes(b)
    budget = i == 'budget-collectivite'
    cas = f"\n> **Un cas d'usage complet est écrit pour cette base** : {c.get('cas_dit', 'du problème de départ à la mise à jour mensuelle')}. **[Le lire]({c['cas']})**\n" if c.get('cas') else ''
    phrase = ('Je voudrais suivre le budget de ma collectivité avec cette base. Pose-moi tes questions une par une.' if budget else
              f"Je voudrais adapter cette base à mon service. Pose-moi tes questions une par une, puis montre-moi un résumé avant de construire.")
    donnees = c['donnees_dit'] if c.get('donnees_dit') else ('`preparer_budget.py` fait tout le chemin, de l\'extraction du logiciel financier à la base remplie : [mode d\'emploi](../../construire-base-grist/references/base-budget.md).' if budget else
               '[`preparer-import-grist.html`](../../construire-base-grist/assets/outils-navigateur/) prépare toutes les tables d\'un coup, sur votre poste. [Comment s\'en servir](../../construire-base-grist/references/reprise-donnees.md).')
    return f"""<!-- Page fabriquée par bases/assembler.py : modifier catalogue.json ou la base, puis relancer. -->
# {c['signe']} {c['titre']}

[Accueil](../../README.md) · [Les onze bases](../README.md)

{c['pour']}

[![Aperçu de la base « {c['titre']} », avec des données inventées](apercu.png)]({essai})

**[▶ Essayer en ligne]({essai})** · **[Télécharger la base Grist]({base})** · **[Télécharger la skill]({skill})** · [Le code](../../construire-base-grist/assets/bases-types/{i}.json) · [Les écrans](ecrans/)

L'essai ouvre un vrai Grist dans le navigateur : ni compte, ni installation. Noms et montants sont inventés, rien n'est enregistré, on ne peut rien casser.
{chez_grist(c)}{cas}
**À la place de** : {c['remplace']}.

**À essayer**
{puces(b['a_essayer'])}

| Je débute | Je connais un peu Grist | Je développe |
|---|---|---|
| [La refaire pas à pas](#je-débute--la-refaire-pas-à-pas) | [L'adapter à mon service](#je-connais-un-peu-grist--ladapter) | [Le code et les outils](#je-développe--le-code-et-les-outils) |

## Je débute : la refaire pas à pas
1. **[Essayer en ligne]({essai})**, cinq minutes, en suivant « À essayer » ci-dessus.
2. **[Télécharger la base]({base})**. Dans Grist, choisir **Ajouter > Importer un document** et prendre ce fichier. Elle est à vous. Pas encore de Grist ? [Comment en ouvrir un gratuitement](../../docs/decouvrir.md).
3. **Se faire aider par un assistant IA.** [Télécharger la skill]({skill}), l'ajouter aux skills de Claude, puis lui dire :
   > {phrase}

   Avec un autre assistant : lui joindre [`SKILL.md`](SKILL.md) et [le code de la base](../../construire-base-grist/assets/bases-types/{i}.json), puis dire la même phrase.
4. **Préparer vos réponses.** L'assistant vous demandera :
{chr(10).join('   - ' + q for q in c['questions'])}
5. **Mettre vos vraies données**, sur votre poste, sans les montrer à l'assistant. {donnees}

## Je connais un peu Grist : l'adapter
**D'abord les listes.** {'Remplacer les valeurs inventées de : ' + ', '.join('« ' + r + ' »' for r in R if r not in c.get('listes_vraies', {})) + '. Le reste suit.' + ''.join(f' « {n} » : {d}.' for n, d in c.get('listes_vraies', {}).items()) if R else 'Cette base n’a pas de table de réglage : les choix se modifient dans les colonnes elles-mêmes.'}

{tableau_tables(b)}

**Les écrans, à copier-coller.** Ouvrir le code, tout copier. Dans Grist : ajouter une vue « Widget Creator » (« Custom Widget Builder » sur une ancienne version), coller, choisir la table et donner l'accès complet. {'Ces écrans lisent plusieurs tables : garder leurs noms et ceux de leurs colonnes.' if budget or not any('config' in w for w in b['widgets']) else 'Les réglages (tables, colonnes, mots) sont dans le bloc `CONFIG`, en tête du code.'}

{tableau_ecrans(i, E)}

{'Créer la structure sans les données inventées : `--sans-donnees`, voir ci-dessous.' if not budget else 'Partir de votre extraction plutôt que des données inventées : [mode d’emploi](../../construire-base-grist/references/base-budget.md).'} Avant d'inviter l'équipe : page « Gérer la base », **« Poser les droits »** ([qui voit quoi, jusqu'à la cellule](../../construire-base-grist/references/droits.md)).

{a_jour(b)}

**Les trois fiches à remettre**, tirées de la base : utilisateurs, gestionnaire, service informatique. `python3 scripts/fiches.py assets/bases-types/{i}.json --dossier fiches`. Qui la tient : [« Gérer la base »](../../construire-base-grist/references/gerer-la-base.md) ; côté DSI : [« Maintenance de la base »](../../construire-base-grist/references/maintenance-dsi.md).

## Je développe : le code et les outils
**La base entière tient dans [`{i}.json`](../../construire-base-grist/assets/bases-types/{i}.json)** : {len(b['tables'])} tables, {sum(len(t['colonnes']) for t in b['tables'])} colonnes dont {sum('formule' in x for t in b['tables'] for x in t['colonnes'])} calculées, {len(E)} écran{'s' if len(E) > 1 else ''}, menu et données inventées. [Le format, sur un exemple de vingt lignes](../../docs/technique.md#une-base-dans-un-fichier).

```bash
cd construire-base-grist
python3 scripts/fabriquer_base.py assets/bases-types/{i}.json --controle          # vérifie le fichier, sans réseau

export GRIST_API_KEY=…        # Windows : set GRIST_API_KEY=…      ne la donner à personne
python3 scripts/fabriquer_base.py assets/bases-types/{i}.json --serveur https://docs.getgrist.com --espace 12345
```
`--sans-donnees` ne garde que la structure et les listes ; `--sortie base.grist` télécharge le résultat. Pour votre version : copier le `.json`, le modifier, contrôler, fabriquer.

- **Lire les formules** sans rien installer : [essayer en ligne]({essai}), puis « Vue du code » dans le menu de gauche.
{c.get('developpe', '')}- **Tests** : `python3 -m pytest tests/test_bases_types.py -k {i}` ; sur un vrai Grist, `tests/test_bases_types_grist_reel.py`.{c.get('essais', '')}
- **Contribuer** : [les règles](../../AGENTS.md), [comment proposer](../../CONTRIBUTING.md). Licence EUPL 1.2.

## Avant de se lancer
{puces(c['vigilance'])}
- **Aucun droit d'accès n'est posé au départ.** Décider qui voit, qui saisit, qui décide, puis « Poser les droits » dans « Gérer la base », avant d'inviter : [les cinq questions](../../construire-base-grist/references/droits.md).
- **Nommer un gestionnaire et son remplaçant.** Sans eux, la base se dégrade : [le rôle](../../construire-base-grist/references/gerer-la-base.md).

**La même base peut servir pour** : {', '.join(c['aussi'])}.
"""


def a_jour(b):
    """Une base installée ailleurs : ce qui se met à jour tout seul, et ce qui demande la notice."""
    if 'mise_a_jour' in b:
        return "**Déjà installée, déjà remplie ?** Dans la base, « Entretenir la base », « Chercher une mise à jour » : calculs, colonnes et écrans se posent sans toucher à ce qui a été saisi, et chaque ligne est relue après. La première fois, en deux temps. Un calcul changé sur place est montré, jamais écrasé. [Comment cela marche](../../construire-base-grist/references/maintenance-base-en-service.md)."
    return "**Déjà installée ?** « Entretenir la base », « Chercher une mise à jour » remplace les écrans, sans toucher aux données. Les calculs et les colonnes, eux, se reportent [avec la notice](../../construire-base-grist/references/maintenance-base-en-service.md)."


def chez_grist(c):
    """La même base, partagée sur docs.getgrist.com : « /m/fork » donne à chacun sa copie, l'original ne change pas."""
    if 'grist' not in c:
        return ''
    assert re.fullmatch(r'https://docs\.getgrist\.com/\w+/[\w-]+/m/fork', c['grist']), c['id'] + ' : adresse Grist attendue, avec /m/fork'
    return f"\n**[L'ouvrir sur getgrist.com]({c['grist']})** : la même base, hébergée par Grist. Chaque visiteur reçoit son bac à sable, sans compte : tout s'y change, l'original ne bouge pas. N'y mettre aucune vraie donnée.\n"


def sommaire():
    L = []
    for c in C:
        essai, base, skill = liens(c['id'])
        L.append(f"""<tr><td width="42%"><a href="{c['id']}/README.md"><img src="{c['id']}/apercu.png" alt="Aperçu de la base {html.escape(c['titre'])}"></a></td>
<td><b>{c['signe']} <a href="{c['id']}/README.md">{html.escape(c['titre'])}</a></b><br>{html.escape(c['pour'])}<br><br>
<a href="{essai}"><b>▶ Essayer en ligne</b></a> · <a href="{base}">Télécharger la base Grist</a> · <a href="{skill}">La skill</a> · <a href="{c['id']}/README.md">Code et écrans</a>{' · <a href="' + c['grist'] + '">Sur getgrist.com</a>' if 'grist' in c else ''}</td></tr>""")
    return f"""<!-- Page fabriquée par bases/assembler.py : modifier catalogue.json, puis relancer. -->
# Onze bases à essayer, à refaire, à adapter

[Accueil](../README.md) · [Découvrir](../docs/decouvrir.md) · [Construire sa base](../docs/construire.md) · [Technique](../docs/technique.md)

**Essayer** : un clic, et la base s'ouvre dans un vrai Grist, dans le navigateur. Ni compte, ni installation. Tout y est inventé, rien n'est enregistré. **[Voir les onze sur une seule page]({SITE}/)**

Chaque dossier contient tout pour la refaire :

| Vous débutez | Vous connaissez un peu Grist | Vous développez |
|---|---|---|
| la base à importer, la skill pour se faire guider, les questions auxquelles se préparer | la liste des tables, le code des écrans prêt à coller, ce qu'il faut changer en premier | la base décrite dans un fichier, les commandes pour la fabriquer, les tests |

<table>
{chr(10).join(L)}
</table>

Votre besoin n'y est pas ? Il ressemble sans doute à l'une d'elles : [laquelle choisir](../construire-base-grist/references/bases-types.md#laquelle), ou [partir de zéro](../docs/construire.md).
"""


def skill_md(c):
    """SKILL.md d'une base ; celui du budget est écrit à la main, sa reprise de données étant particulière."""
    i = c['id']
    if i == 'budget-collectivite':
        return (ICI / i / 'SKILL.md').read_text(encoding='utf-8')
    b, E = lire(i), ecrans(i); R = listes(b); mots = ', '.join(b['mots_cles']); pj = pieces(i)
    actions = [(a.get('titre') or a['id']) for w in b['widgets'] for a in (w.get('config') or {}).get('actions', []) if isinstance(a, dict)]
    d = f"Refait et adapte la base Grist « {c['titre']} » pour une collectivité ou une association : {b['resume']} Utiliser dès que quelqu'un veut remplacer {c['remplace']}, refaire cette base avec ses propres mots et ses propres données, l'adapter à {c['aussi'][0]}, ou parle de : {mots}."
    assert len(d) < 1024 and '"' not in d, (i, len(d))
    return f"""---
name: {i}-grist
description: "{d}"
license: EUPL-1.2
---

# {c['titre']} : refaire et adapter la base

{c['pour']}

Tout est dans ce dossier : la base avec des données inventées (`assets/bases-types/{i}.grist`), sa description complète (`assets/bases-types/{i}.json`), le code final de ses écrans (`ecrans/`), leurs modèles réglables et les scripts.

## Règles
1. **Les vraies données ne passent jamais par l'assistant.** On construit avec des données inventées ; la personne importe les siennes sur son poste. Ne jamais demander un fichier rempli : ses titres de colonnes suffisent.
2. **Une question à la fois**, avec une proposition par défaut. Des mots du métier : jamais « clé étrangère » ni « schéma ».
3. **Rien n'est construit avant l'accord** sur un résumé d'une page.
4. Clé d'API : dans la variable `GRIST_API_KEY`, jamais dans une commande ni dans la conversation.
5. Dire ce qui a été vérifié et ce qui ne l'a pas été.

## Ce que contient la base
{tableau_tables(b)}

Écrans : {' ; '.join(f'« {p} » (`ecrans/{f}`)' for p, f, _, _ in E)}.{chr(10) + 'Actions du guichet : ' + ', '.join('« ' + a + ' »' for a in actions) + '.' if actions else ''}

## Déroulé
### 1. Montrer
Remettre `assets/bases-types/{i}.grist` (dans Grist : **Ajouter > Importer un document**), ou l'essai sans compte : {liens(i)[0]}
À faire essayer :
{puces(b['a_essayer'])}

Demander : « Qu'est-ce qui vous va tel quel, qu'est-ce qui manque, qu'est-ce qui est en trop ? » Si tout va, passer à l'étape 4.

### 2. Questionner
{chr(10).join(f'{n}. {q}' for n, q in enumerate(c['questions'], 1))}
{len(c['questions']) + 1}. Avez-vous déjà un tableau ? Quels sont ses titres de colonnes ?
{len(c['questions']) + 2}. Qui saisira, qui regardera seulement ? Y a-t-il une information que quelqu'un, ici, ne devrait pas voir ? Laquelle, qui, dans quel cas ? (`references/droits.md`)
{len(c['questions']) + 3}. Qui tiendra la base dans un an, et qui remplacera cette personne ? (`references/gerer-la-base.md`)

Puis résumer en une page : ce qu'on suit, les listes, ce qui alerte, les écrans, qui fait quoi. Attendre l'accord. Pour creuser : `references/questionnaire.md`.

### 3. Adapter
Copier `assets/bases-types/{i}.json` sous un autre nom, à côté, et modifier la copie :
- **les listes d'abord** : {', '.join('« ' + r + ' »' for r in R if r not in c.get('listes_vraies', {})) if R else 'les `choix` des colonnes'} ;{''.join(chr(10) + f'- **« {n} »** : {d} ;' for n, d in c.get('listes_vraies', {}).items())}
- **les mots** : libellés des tables et des colonnes{', des actions du guichet (`widgets[0].config`, `references/guichet.md`)' if actions else ' ; ceux des écrans sont dans leurs sources (3 bis)' if c.get('skill_plus') else ''} ;
- **les colonnes** : en ajouter ou en retirer ; une colonne citée par une formule ou par un écran se retire aussi là ;
- **les données inventées** : au moins un cas en retard, un incomplet, un à jour.

Contrôler sans réseau, corriger jusqu'à ce que tout passe :
```bash
python3 scripts/fabriquer_base.py assets/bases-types/ma-base.json --controle
```
Le format complet et les pièges : `references/bases-types.md`.
{c.get('skill_plus', '')}
### 4. Fabriquer et faire essayer
```bash
python3 scripts/fabriquer_base.py assets/bases-types/ma-base.json --serveur https://… --espace 12345
python3 scripts/fiches.py assets/bases-types/ma-base.json --dossier fiches
```
Sans clé d'API : garder la base importée et la modifier dans Grist (listes, libellés), puis coller les écrans modifiés (menu ⋯ de la vue, « Edit source »). Donner à la personne trois choses à essayer et le résultat attendu. Trois fiches sortent du même fichier : utilisateurs, gestionnaire, DSI.

### 5. Reprendre les vraies données
Sur le poste de la personne, dans l'instance de son organisation, base fabriquée avec `--sans-donnees` : `references/reprise-donnees.md`. `scripts/modeles_import.py` donne un fichier vide par table ; `scripts/preparer_import.py` contrôle avant tout import, et son `rapport.md`, sans donnée, est le seul fichier à lire.{c.get('skill_donnees', '')}

### 6. Ouvrir à l'équipe
Aucun droit n'est posé dans la base livrée. Écrire les réponses de l'étape 2 dans la clé `droits`, puis montrer à la personne ce que chacun pourra faire, et ce qu'une formule laisserait voir :
```bash
python3 scripts/poser_droits.py --base assets/bases-types/ma-base.json --simulation
```
Dans la base, page « Gérer la base » : **« Poser les droits »**, en deux clics, sans clé. Un formulaire, une page masquée ou un tableau rangé dans « Données source » simplifie, mais ne protège pas. Essayer avec un compte de chaque profil avant d'inviter (`references/droits.md`).

Le premier jour du gestionnaire se fait avec lui (`references/gerer-la-base.md`). La DSI reçoit sa fiche et `references/maintenance-dsi.md` ; avant l'installation, `references/fiche-service-informatique.md`.

### 7. Plus tard, mettre à jour
Dans la base, « Entretenir la base », « Chercher une mise à jour » : {'les calculs, les colonnes et les écrans se posent sans toucher à ce qui a été saisi (`references/maintenance-base-en-service.md`)' if 'mise_a_jour' in b else 'les écrans se remplacent, sans toucher aux données ; les calculs se reportent sur une copie, jamais à l’aveugle'}. Une personne « propriétaire » du document le fait, après avoir gardé une copie. « Modifié ici » à côté d'un écran : il a été changé sur place ; le cocher remplace ce changement.

## À dire avant de se lancer
{puces(c['vigilance'])}
- La même base sert aussi pour : {', '.join(c['aussi'])}.

Un besoin plus large, une refonte, une carte d'un autre territoire : skill `construire-base-grist`, même dépôt. Certaines références citées dans ce dossier en viennent et peuvent renvoyer à des fichiers qui n'y sont pas.
Source, tests et versions : {DEPOT}
"""


def skill_zip(c):
    """Le .skill d'une base : même contenu, même fichier (dates fixes)."""
    i, E = c['id'], ecrans(c['id']); F = {'SKILL.md': skill_md(c).encode()}
    modeles = sorted({reglage(m) for *_, m in E}) + (moteur() if any(m.endswith('.js') for *_, m in E) else [])
    propres = [f for f in (f'assets/bases-types/{i}/commun.js', f'assets/bases-types/{i}/habit.css') if (SKILL / f).exists()]; propres += ['NOTICE-tiers.md', 'references/maintenance-base-en-service.md'] if propres else []          # l'habit d'une base, et la licence de sa police
    for f in [*(BUDGET if i == 'budget-collectivite' else COMMUNS), *c.get('outils', []), f'assets/bases-types/{i}.json', f'assets/bases-types/{i}.grist', *modeles, *propres, *pieces(i)]:
        F[f] = (SKILL / f).read_bytes()
    for d in c.get('fabrique', []):                                       # les sources d'une base qui a ses propres écrans, sous « fabrique/ »
        for p in sorted((ICI / i).glob(d)):
            F['fabrique/' + p.relative_to(ICI / i).as_posix()] = p.read_bytes()
    if i != 'budget-collectivite':
        F.update({'ecrans/' + f: h.encode() for _, f, h, _ in E})
    s = io.BytesIO()
    with zipfile.ZipFile(s, 'w', zipfile.ZIP_DEFLATED) as z:
        for n, o in F.items():
            e = zipfile.ZipInfo(f'{i}-grist/{n}', (2026, 1, 1, 0, 0, 0)); e.compress_type = zipfile.ZIP_DEFLATED; e.external_attr = 0o644 << 16; z.writestr(e, o)
    return s.getvalue()


def site():
    """Accueil du site : la même liste, en une page, sans script ni appel extérieur."""
    cartes = []
    for c in C:
        i, b = c['id'], lire(c['id']); _, base, skill = liens(i)
        cartes.append(f"""<article id="{i}"><a class="vue" href="essayer/?base={i}" tabindex="-1" aria-hidden="true"><img src="bases/{i}/apercu.png" alt="" width="800" height="500" loading="lazy"></a>
<div class="corps"><h2><span aria-hidden="true">{c['signe']}</span> {html.escape(c['titre'])}</h2><p>{html.escape(c['pour'])}</p>
<details><summary>Que regarder ?</summary><ul>{''.join('<li>' + html.escape(x) + '</li>' for x in b['a_essayer'])}</ul></details>
<p class="btn"><a class="go" href="essayer/?base={i}">Essayer en ligne<span class="x"> : {html.escape(c['titre'])}</span></a><a class="dl" href="construire-base-grist/assets/bases-types/{i}.grist" download>Télécharger la base Grist<span class="x"> : {html.escape(c['titre'])}</span></a></p>
<p class="res">{'<a href="' + c['grist'] + '">L’ouvrir sur getgrist.com</a>, dans un bac à sable à soi. ' if 'grist' in c else ''}Pour la refaire : <a href="{DEPOT}/blob/main/bases/{i}/README.md#je-débute--la-refaire-pas-à-pas">pas à pas</a> · <a href="bases/{i}/{i}-grist.skill" download>la skill</a> · <a href="{DEPOT}/tree/main/bases/{i}/ecrans">les écrans</a> · <a href="{DEPOT}/blob/main/construire-base-grist/assets/bases-types/{i}.json">le code</a></p></div></article>""")
    return (ICI / 'accueil-modele.html').read_text(encoding='utf-8').replace('<!-- CARTES -->', '\n'.join(cartes)).replace('{{DEPOT}}', DEPOT)


def tout():
    """Tout ce qui est fabriqué : {chemin relatif au dépôt: octets}."""
    S = {'bases/README.md': sommaire().encode(), 'index.html': site().encode(),
         'essayer/catalogue.js': ('/* Fabriqué par bases/assembler.py */\nwindow.BASES = ' + json.dumps([{'id': c['id'], 'signe': c['signe'], 'titre': c['titre'], 'essayer': lire(c['id'])['a_essayer']} for c in C], ensure_ascii=False, indent=1) + ';\n').encode()}
    for c in C:
        i = c['id']; S[f'bases/{i}/README.md'] = page(c).encode(); S[f'bases/{i}/{i}-grist.skill'] = skill_zip(c)
        if i != 'budget-collectivite':
            S[f'bases/{i}/SKILL.md'] = skill_md(c).encode()
        E = ecrans(i); S.update({f'bases/{i}/ecrans/{f}': h.encode() for _, f, h, _ in E}); S.update({f'bases/{i}/ecrans/{f}': v.encode() for f, v in publier(i, E).items()})
    return S


def pareil(f, o):
    """Une skill se compare par son contenu : d'une version de Python à l'autre, la même archive n'a pas les mêmes octets."""
    p = RACINE / f
    if not p.exists():
        return False
    if not f.endswith('.skill'):
        return p.read_bytes() == o
    a, b = zipfile.ZipFile(p), zipfile.ZipFile(io.BytesIO(o))
    return a.namelist() == b.namelist() and all(a.read(n) == b.read(n) for n in a.namelist())


def main():
    S, essai = tout(), '--controle' in sys.argv; retard = [f for f, o in S.items() if not pareil(f, o)]
    trop = [p.relative_to(RACINE).as_posix() for p in ICI.glob('*/ecrans/*.html') if p.relative_to(RACINE).as_posix() not in S]
    for f in [] if essai else retard:
        (RACINE / f).parent.mkdir(parents=True, exist_ok=True); (RACINE / f).write_bytes(S[f])
    for f in [] if essai else trop:
        (RACINE / f).unlink()
    print(f"{len(S)} fichiers, {len(retard + trop)} {'en retard' if essai else 'refaits'}" + (' : ' + ', '.join((retard + trop)[:8]) if essai and retard + trop else ''))
    return 1 if essai and retard + trop else 0


if __name__ == '__main__':
    sys.exit(main())
