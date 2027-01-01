# SPDX-License-Identifier: EUPL-1.2
"""Essaie tous les écrans de sortie/ avec un Grist simulé et des données inventées. À lancer avant chaque livraison.

    python3 tester.py                                  les écrans d'exemple
    python3 tester.py --donnees test/donnees.json --types test/types.json      ceux d'une base (scripts/exporter_donnees_test.py)
    python3 tester.py --firefox --captures dossier

Pour chaque écran : erreurs, mots techniques, boutons sans nom, filtres qui comptent juste, fiche qui s'ouvre et se ferme, texte commencé protégé,
refus de Grist expliqué, colonne ajoutée, colonne perdue, lignes vides, tables vides, code piégé dans les textes, contraste, taille du bandeau, débordements, même charte partout.
Les règles propres à la base (qui signe, ce qui est refusé) demandent un essai à part, écrit pour elle.
Nécessite : pip install playwright, puis playwright install chromium (et firefox).
"""
import argparse, copy, json, pathlib, re, shutil, sys
from playwright.sync_api import sync_playwright
R = pathlib.Path(__file__).resolve().parent; a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('--donnees', default=str(R / 'exemple/donnees.json')); a.add_argument('--types', default=str(R / 'exemple/types.json')); a.add_argument('--firefox', action='store_true'); a.add_argument('--ecrans', default=str(R / 'sortie'), help='dossier des écrans fabriqués'); a.add_argument('--captures'); a = a.parse_args(); D0 = json.loads(pathlib.Path(a.donnees).read_text(encoding='utf-8')); TY = json.loads(pathlib.Path(a.types).read_text(encoding='utf-8')); n = 0; ko = []
def ok(v, m):
    global n; n += 1
    if not v: ko.append(m); print('  ✗', m)
def meta(D, TY):
    """Les tables internes que lisent les écrans : la structure du document."""
    A = dict(id=[], tableId=[]); C = {k: [] for k in ('id', 'colId', 'parentId', 'label', 'type', 'isFormula', 'formula', 'description', 'widgetOptions', 'visibleCol')}; i = 0
    for t, (nom, cols) in enumerate(TY.items(), 1):
        A['id'].append(t); A['tableId'].append(nom)
        for c, ty in cols.items():
            i += 1
            for k, v in dict(id=i, colId=c, parentId=t, label=c.replace('_', ' '), type=ty, isFormula=False, formula='', description='', widgetOptions='', visibleCol=0).items(): C[k].append(v)
    return {**D, '_grist_Tables': A, '_grist_Tables_column': C, '_grist_Views_section': dict(id=[], parentKey=[], options=[]),
            '_grist_ACLResources': dict(id=[1], tableId=[''], colIds=['']), '_grist_ACLRules': dict(id=[1], resource=[1], aclFormula=[''], permissionsText=[''], memo=[''], userAttributes=[''], rulePos=[None])}
FAUX = (R / 'exemple/faux_grist.js').read_text(encoding='utf-8'); net = lambda s: (s or '').replace('\u00a0', ' ').strip(); LAID = r'undefined|NaN|\[object|\bnull\b|Invalid|Infinity|1970|\$\{'
CONTRASTE = '''() => { const lum = c => { const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }; return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2]); }, lire = s => { const m = (s.match(/[\\d.]+/g) || []).map(Number); return m.length ? [m[0], m[1], m[2], m[3] === undefined ? 1 : m[3]] : null; }, sur = (a, b) => [0, 1, 2].map(i => a[i] * a[3] + b[i] * (1 - a[3])).concat(1);
 const fond = e => { const pile = []; for (let x = e; x; x = x.parentElement) { const c = getComputedStyle(x), d = c.backgroundImage.match(/rgba?\\([^)]*\\)/g), k = lire(c.backgroundColor); if (d) { pile.push(d.map(lire).sort((a, b) => lum(b) - lum(a))[0]); break; } if (k && k[3]) { pile.push(k); if (k[3] === 1) break; } } let r = [255, 255, 255, 1]; for (const c of pile.reverse()) r = sur(c, r); return r; };
 const mal = [], w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let t; while ((t = w.nextNode())) { const e = t.parentElement; if (!t.data.trim() || !e.offsetParent || e.closest('svg, script, style, [aria-hidden=true], option, [disabled]')) continue; const c = getComputedStyle(e); if (c.visibility === 'hidden') continue; const b = fond(e), a = sur(lire(c.color), b), x = lum(a), y = lum(b), r = (Math.max(x, y) + .05) / (Math.min(x, y) + .05), g = parseFloat(c.fontSize) >= 24 || (parseFloat(c.fontSize) >= 18.6 && +c.fontWeight >= 700); if (r < (g ? 3 : 4.5)) mal.push(t.data.trim().slice(0, 30) + ' ' + r.toFixed(2)); } return [...new Set(mal)]; }'''
STYLE = '''() => { const g = (s, ps) => { const e = [...document.querySelectorAll(s)].find(x => x.offsetParent); if (!e) return ''; const c = getComputedStyle(e); return ps.map(p => c[p]).join(' | '); }; return [g('body > header', ['backgroundImage', 'color']), g('h1', ['fontSize', 'fontWeight', 'color']), g('#pour', ['fontSize', 'borderRadius', 'backgroundColor']), g('main .b:not(.l)', ['backgroundColor', 'color', 'borderRadius']), g('.fic', ['backgroundColor', 'borderRadius', 'boxShadow'])]; }'''
def ouvrir(b, f, D, l=1000, h=800, sombre=False):
    p = b.new_context(viewport=dict(width=l, height=h), locale='fr-FR', timezone_id='Europe/Paris', reduced_motion='reduce').new_page(); p.err = []; p.dehors = []; p.on('pageerror', lambda x: p.err.append(str(x))); corps = f.read_text(encoding='utf-8'); faux = FAUX.replace('__DONNEES__', json.dumps(D, ensure_ascii=False))
    def rep(r):
        u = r.request.url
        if u.endswith('w.html'): r.fulfill(body=corps, content_type='text/html; charset=utf-8')
        elif u.endswith('plugin-api.js'): r.fulfill(body=faux, content_type='text/javascript; charset=utf-8')
        else: p.dehors.append(u); r.abort()
    p.route('**/*', rep); p.goto('http://localhost/w.html'); p.wait_for_timeout(350)
    if sombre: p.evaluate("document.documentElement.setAttribute('data-grist-appearance', 'dark')"); p.wait_for_timeout(100)
    return p
faux = lambda p: net(p.inner_text('#faux')) if p.query_selector('#faux') else ''; ouverte = lambda p: p.evaluate("document.querySelector('#fiche').open")
def premier(p):
    x = next((y for s in ('main .fic button[data-o]', 'main .pnt') for y in p.query_selector_all(s) if y.is_visible()), None)          # une carte d'abord ; un point de l'image, à défaut
    if x: x.click()
    return bool(x)
with sync_playwright() as pw:
    nav = pw.firefox if a.firefox else pw.chromium; chrome = shutil.which('google-chrome'); b = nav.launch(**(dict(executable_path=chrome, args=['--no-sandbox']) if chrome and not a.firefox else {})); S = {}
    for f in sorted(x for x in pathlib.Path(a.ecrans).glob('*.html') if 'window.ECRAN' in x.read_text(encoding='utf-8')):
        e = f.stem; D = meta(copy.deepcopy(D0), TY); p = ouvrir(b, f, D); LU = p.evaluate('ECRAN.reglage.tables'); T = p.evaluate('ECRAN.reglage.sections.filter(s => s.champs).concat(ECRAN.reglage.sections).map(s => s.table)'); txt = net(p.inner_text('body')); S[e] = p.evaluate(STYLE)
        ok(not p.err, f'{e} : erreur {p.err[:1]}'); ok(not re.search(LAID, txt), f'{e} : mot technique {re.findall(".{0,20}(?:" + LAID + ").{0,10}", txt)[:2]}'); ok('charge…' not in net(p.inner_text('h1')), f'{e} : titre jamais rempli'); ok(not p.is_visible('#manque'), f'{e} : ' + net(p.inner_text('#manque'))); ok(net(p.inner_text('#role')).count('.') and len(net(p.inner_text('#role'))) < 130, f'{e} : le rôle tient en une phrase courte'); ok(not p.dehors, f'{e} : appel extérieur sans clic {p.dehors[:1]}'); ok('—' not in txt and "'" not in txt, f'{e} : tiret long ou apostrophe droite')
        ok(p.evaluate("[...document.querySelectorAll('button, input, select, textarea')].filter(x => x.offsetParent).every(x => (x.textContent || '').trim() || x.getAttribute('aria-label') || x.title || (x.labels && x.labels.length))"), f'{e} : un bouton ou un champ sans nom'); mal = p.evaluate(CONTRASTE); ok(not mal, f'{e} : texte peu lisible {mal[:4]}')
        for q in [x.get_attribute('data-f') for x in p.query_selector_all('.puce')][:8]:
            x = p.query_selector(f'.puce[data-f="{q}"]')
            if x: k = int(x.query_selector('b').inner_text()); x.click(); v = p.evaluate("i => document.querySelectorAll('main > section')[i].querySelectorAll('.fic').length", int(q.split(':')[0])); ok(v == min(k, 40), f'{e} : « {q} » annonce {k}, montre {v}')
        if a.captures: pathlib.Path(a.captures).mkdir(parents=True, exist_ok=True); p.screenshot(path=f'{a.captures}/{e}.png')
        p.context.close(); p = ouvrir(b, f, D)
        vu = premier(p)
        if vu and p.evaluate('ECRAN.reglage.sections.every(s => !s.champs)'): ok(p.query_selector('.fic.ici'), f'{e} : un point mène à sa carte')
        elif vu:
            ok(ouverte(p), f'{e} : la fiche s’ouvre'); m = re.findall('.{0,20}(?:' + LAID + ').{0,10}', net(p.inner_text('#corps'))); ok(not m, f'{e} : mot technique dans la fiche {m[:2]}'); p.keyboard.press('Escape'); ok(not ouverte(p), f'{e} : Échap ferme'); premier(p); c = next((x for x in p.query_selector_all('#corps textarea, #corps input[type=text]') if x.is_visible() and not x.get_attribute('list')), None)
            if c: c.fill('Un essai'); p.keyboard.press('Escape'); ok(ouverte(p) and 'enregistré' in faux(p), f'{e} : un texte commencé est protégé'); p.evaluate('REFUS = true'); p.click('#corps [type=submit]'); p.wait_for_timeout(150); ok(ouverte(p) and faux(p), f'{e} : un refus s’explique et la fiche reste ouverte')
        ok(not p.err, f'{e} : erreur en cours de route {p.err[:1]}'); p.context.close()
        # Les gestes qui ouvrent une saisie déjà remplie, et ceux qui demandent deux clics
        p = ouvrir(b, f, D); G = p.evaluate("ECRAN.reglage.sections.flatMap((s, i) => (s.gestes || []).map(g => [g.nom, !!g.ouvre, !!g.sur]))")
        for nom, ouvre, sur in G:
            x = next((y for y in p.query_selector_all('main .gestes button') if net(y.inner_text()) == nom), None)
            if x and ouvre: x.click(); ok(ouverte(p) and not faux(p), f'{e} : « {nom} » ouvre la saisie'); p.keyboard.press('Escape'); ok(not ouverte(p), f'{e} : « {nom} » se referme')
            elif x and sur:
                T0 = p.evaluate('JSON.stringify(T)'); N0 = p.evaluate('ACTES.length'); x.click(); ok(p.evaluate('ACTES.length') == N0 and 'confirmer' in net(p.inner_text('#mot')), f'{e} : « {nom} » demande confirmation'); p.click('main .gestes button:has-text("Oui, confirmer")'); p.wait_for_timeout(250); ok(p.evaluate('ACTES.length') > N0, f'{e} : « {nom} » s’exécute au second clic'); p.click('#mot button'); p.wait_for_timeout(250)
                ok(p.evaluate('Object.values(JSON.parse(%s)).every((t, i) => t.id.length === Object.values(T)[i].id.length)' % json.dumps(T0)), f'{e} : « {nom} » s’annule en entier'); ok(not p.err, f'{e} : « {nom} » {p.err[:1]}')
        q = p.query_selector('main .pnt')
        if q: q.click(); p.wait_for_timeout(120); ok(not p.err and (ouverte(p) or p.query_selector('.fic.ici')), f'{e} : un point de l’image ne mène nulle part {p.err[:1]}')
        p.context.close()
        for t in T[:1]:
            X = copy.deepcopy(D); X[t]['Colonne_neuve'] = ['' for _ in X[t]['id']]; C = X['_grist_Tables_column']
            for k, v in dict(id=99999, colId='Colonne_neuve', parentId=X['_grist_Tables']['tableId'].index(t) + 1, label='Colonne neuve', type='Text', isFormula=False, formula='', description='', widgetOptions='', visibleCol=0).items(): C[k].append(v)
            p = ouvrir(b, f, X)
            if premier(p) and ouverte(p): ok('Colonne neuve' in net(p.text_content('#corps')), f'{e} : une colonne ajoutée par le service apparaît seule')
            p.context.close(); X = copy.deepcopy(D); X[t].pop(LU[t].split(' ')[0]); p = ouvrir(b, f, X); ok(not p.err and p.is_visible('#manque'), f'{e} : une colonne perdue est signalée {p.err[:1]}'); p.context.close()
            # Les droits cachent une colonne, puis des cellules : ce n'est pas une panne, et rien de faux ne s'affiche.
            c = LU[t].split(' ')[0]; X = copy.deepcopy(D); X[t].pop(c); k = next(i for i, (q, y) in enumerate(zip(X['_grist_Tables_column']['colId'], X['_grist_Tables_column']['parentId'])) if q == c and X['_grist_Tables']['tableId'][y - 1] == t); X['_grist_Tables_column']['colId'][k] = ''; X['_grist_Tables_column']['parentId'][k] = 0
            p = ouvrir(b, f, X); ok(not p.err and not p.is_visible('#manque') and p.is_visible('#reserve') and not re.search(LAID, net(p.inner_text('body'))), f'{e} : une colonne cachée par les droits {p.err[:1]}')
            if premier(p) and ouverte(p): ok(not p.err and not re.search(LAID, net(p.inner_text('#corps'))), f'{e} : fiche avec une colonne cachée {p.err[:1]}')
            p.context.close(); X = copy.deepcopy(D); X[t] = {q: L if q == 'id' else [['C'] for _ in L] for q, L in X[t].items()}; p = ouvrir(b, f, X); ok(not p.err and p.is_visible('#reserve') and not re.search(LAID, net(p.inner_text('body'))), f'{e} : des cellules cachées par les droits {p.err[:1]}'); ok(p.evaluate("[...document.querySelectorAll('.fic strong:first-child')].every(x => x.textContent.trim())"), f'{e} : une carte sans titre quand son nom est caché')
            i = p.evaluate('t => ECRAN.reglage.sections.findIndex(s => s.champs && s.table === t)', t); x = p.query_selector(f'main .fic button[data-o^="{i}:"]') or p.query_selector(f'main .pnt[data-o^="{i}:"]')          # une fiche de cette table, pas la première venue
            if x: x.click()
            if x and ouverte(p): ok(not p.err and '🔒 réservé' in p.text_content('#corps') and net(p.inner_text('#fiche-t')), f'{e} : la fiche dit ce qui est réservé {p.err[:1]}')
            p.context.close()
        for nom, change in (('une ligne vide', lambda L, q: L and L.__setitem__(0, None)), ('tables vides', lambda L, q: L.clear())):
            X = copy.deepcopy(D)
            for t in T:
                for q, L in X[t].items():
                    if q != 'id' or nom == 'tables vides': change(L, q)
            p = ouvrir(b, f, X); txt = net(p.inner_text('body')); ok(not p.err and not re.search(LAID, txt), f'{e} : {nom} {p.err[:1]} {re.findall(".{0,20}(?:" + LAID + ").{0,10}", txt)[:2]}'); p.context.close()
        X = copy.deepcopy(D); M = '"><img src=x onerror="window.PIRATE=1">'
        for t, cols in TY.items():
            for q, ty in cols.items():
                if ty == 'Text' and t in X and q in X[t] and q != 'Cle': X[t][q] = [M for _ in X[t][q]]
        p = ouvrir(b, f, X); premier(p); p.wait_for_timeout(100); ok(not p.evaluate('window.PIRATE') and not p.err, f'{e} : du code écrit dans un texte s’exécute {p.err[:1]}'); p.context.close()
        for l, h2 in ((320, 700), (390, 800), (800, 900), (990, 475), (1280, 640), (1920, 1080)):
            p = ouvrir(b, f, D, l, h2, sombre=l == 800); d = p.evaluate('document.documentElement.scrollWidth - innerWidth'); ok(d <= 0, f'{e} : déborde de {d} px à {l}×{h2}')
            if l == 800: mal = p.evaluate(CONTRASTE); ok(not mal, f'{e} (sombre) : texte peu lisible {mal[:4]}')
            if l >= 990: r = p.evaluate("document.querySelector('body > header').getBoundingClientRect().height / innerHeight"); ok(r < .42, f'{e} : bandeau de {r:.0%} de la hauteur à {l}×{h2}')
            if premier(p): d = p.evaluate("(x => x.scrollWidth - x.clientWidth)(document.querySelector('#fiche'))"); ok(d <= 0, f'{e} : la fiche déborde de {d} px à {l}×{h2}')
            p.context.close()
        print('✓' if not [x for x in ko if x.startswith(e)] else '✗', e, flush=True)
    for i, nom in enumerate(('bandeau', 'titre', 'étiquette du rôle', 'bouton', 'carte')): V = {x[i] for x in S.values() if x[i]}; ok(len(V) <= 1, f'charte : {len(V)} styles de « {nom} »')
    b.close()
print(f"{'firefox' if a.firefox else 'chromium'} : {n} contrôles, {len(ko)} défaut(s)"); sys.exit(1 if ko else 0)
