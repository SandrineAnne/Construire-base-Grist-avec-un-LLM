#!/usr/bin/env python3
"""Contrôle les liens entre les tables d'une base Grist téléchargée. Ne modifie rien.

    python3 scripts/verifier_liens.py base.grist

Pour chaque colonne « Référence » : la ligne visée existe, aucun texte à la place d'un lien, le libellé affiché existe.
Pour chaque table : codes en double, formules en erreur, lignes vides. Puis la carte des liens. Aucune donnée n'est affichée, sauf les libellés en double et les valeurs hors liste : à lancer sur le poste si la base contient des données réelles.
"""
import json, marshal, re, sqlite3, sys
from collections import Counter

c = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True); c.row_factory = sqlite3.Row
T = {r['id']: r['tableId'] for r in c.execute("select id, tableId from _grist_Tables where tableId <> ''")}
resume = {r['id'] for r in c.execute("select id from _grist_Tables where summarySourceTable <> 0")}
C = [dict(r) for r in c.execute("select * from _grist_Tables_column where colId <> 'manualSort' order by parentId, parentPos")]
par = {x['id']: x for x in C}; defauts, liens = [], []
lire = lambda v: json.loads(v) if isinstance(v, str) and v.startswith('[') else v
decode = lambda v: marshal.loads(v) if isinstance(v, bytes) else v   # comme Grist : une valeur peut être rangée sous forme codée
for x in C:
    t = T.get(x['parentId']); 
    if not t: continue
    col = x['colId']; V = [(r[0], decode(r[1])) for r in c.execute(f'select id, "{col}" from "{t}"')]
    err = [i for i, v in V if isinstance(v, list) and v and v[0] in ('E', b'E')]   # Grist range une erreur sous la forme ['E', …], une liste sous la forme ['L', …]
    if err: defauts.append(f"{t}.{col} : {len(err)} valeur(s) en erreur, lignes {err[:5]}")
    m = re.match(r'(Ref|RefList):(\w+)', x['type'] or '')
    if not m or col.startswith('gristHelper'): continue
    cible = m[2]
    if cible not in T.values(): defauts.append(f"{t}.{col} vise une table absente : {cible}"); continue
    ids = {r[0] for r in c.execute(f'select id from "{cible}"')}; perdus, textes, vides, n = [], [], 0, 0
    for i, v in V:
        if v in (None, 0, ''): vides += 1; continue
        L = (v[1:] if isinstance(v, list) else lire(v)) if m[1] == 'RefList' else [v]
        if isinstance(L, str): textes.append(i); continue
        for y in L:
            if isinstance(y, int): n += 1; perdus += [] if y in ids else [i]
            else: textes.append(i)
    if perdus: defauts.append(f"{t}.{col} : {len(perdus)} lien(s) vers une ligne absente de {cible}, lignes {perdus[:5]}")
    if textes: defauts.append(f"{t}.{col} : {len(textes)} texte(s) à la place d'un lien, lignes {textes[:5]}")
    vis = par.get(x['visibleCol'] or 0)
    if not vis or T.get(vis['parentId']) != cible: defauts.append(f"{t}.{col} : aucun libellé choisi, un numéro s'affiche")
    liens.append((t, col, m[1], cible, vis['colId'] if vis else '?', n, vides, 'calculé' if x['isFormula'] else 'saisi'))
print(f"{len([t for i, t in T.items() if i not in resume])} tables, {len(liens)} liens\n")
for l in liens: print(f"  {l[0]}.{l[1]} → {l[3]} (affiche {l[4]}) : {l[5]} liens, {l[6]} vides, {l[7]}")
print()
for x in C:   # une colonne de texte dont toutes les valeurs existent dans une autre table devrait être un lien
    t = T.get(x['parentId'])
    if not t or x['parentId'] in resume or x['type'] not in ('Text', 'Any', 'Choice') or x['colId'].startswith('gristHelper'): continue
    V = {r[0] for r in c.execute(f'select distinct "{x["colId"]}" from "{t}"') if isinstance(r[0], str) and r[0].strip()}
    if len(V) < 3: continue
    for y in C:
        u = T.get(y['parentId'])
        if not u or u == t or y['parentId'] in resume or y['type'] not in ('Text', 'Any') or y['colId'].startswith('gristHelper'): continue
        W = {r[0] for r in c.execute(f'select "{y["colId"]}" from "{u}"') if isinstance(r[0], str)}
        if len(V & W) >= .8 * len(V): print(f"  à regarder : {t}.{x['colId']} reprend {len(V & W)}/{len(V)} valeurs de {u}.{y['colId']} ({'calculé' if x['isFormula'] else 'saisi'})")
choix = lambda x: json.loads(x['widgetOptions'] or '{}').get('choices') if x['type'] == 'Choice' else None
for x in C:
    t, L = T.get(x['parentId']), choix(x)
    if t and L and x['parentId'] not in resume:
        faux = {r[0] for r in c.execute(f'select distinct "{x["colId"]}" from "{t}"') if r[0] not in (None, '')} - set(L)
        if faux: defauts.append(f"{t}.{x['colId']} : valeur hors de la liste, {sorted(faux)[:4]}")
print()
for i, t in T.items():
    if i in resume: continue
    for x in (y for y in C if y['parentId'] == i and re.match(r'(?i)(code|cle$|cle_|nom|titre|libelle|numero|reference|intitule)', y['colId']) and not y['type'].startswith('Ref') and not y['isFormula']):
        K = Counter(re.sub(r'\s+', ' ', str(r[0])).strip().lower() for r in c.execute(f'select "{x["colId"]}" from "{t}"') if r[0] not in (None, ''))
        d = [k for k, n in K.items() if n > 1]; print(f"  {t}.{x['colId']} : {len(K)} valeurs" + (f", {len(d)} EN DOUBLE {d[:4]}" if d else ', toutes différentes'))
print('\n' + (f"{len(defauts)} défaut(s) :\n  " + '\n  '.join(defauts) if defauts else 'Aucun lien cassé, aucune formule en erreur.'))
sys.exit(1 if defauts else 0)
