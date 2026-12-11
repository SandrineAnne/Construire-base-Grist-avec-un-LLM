# SPDX-License-Identifier: EUPL-1.2
"""Reporte dans la base en service les évolutions de structure faites sur une copie sans données.

Pour quoi faire : l'assistant IA travaille sur une COPIE de la base (« Dupliquer le document »,
case « Comme modèle », remplie de données fictives) ; il n'a jamais accès à la base en service.
Ce script, lancé sur le poste par la personne habilitée, compare la copie modifiée et la base
en service, structure contre structure, et reporte les évolutions sans toucher aux données.

Usage :
  1. Lister les évolutions, sans réseau ni clé (la base est un .grist téléchargé « sans historique ») :
       python3 reporter_evolutions.py copie.grist --base base.grist
  2. Simulation sur la base en service (télécharge une sauvegarde, n'écrit rien) :
       export GRIST_API_KEY=...        (Windows : set GRIST_API_KEY=...)
       python3 reporter_evolutions.py copie.grist --serveur https://grist.exemple.fr --doc ID_DOCUMENT
  3. Application (d'abord sur une copie de la base en service, puis sur la vraie, base fermée) :
       python3 reporter_evolutions.py copie.grist --serveur ... --doc ... --appliquer

Options : --sortie DOSSIER (défaut « evolutions »), --cafile certificat.pem, --oui (sans question),
--essai-controle (réservé aux essais : retire une ligne du contrôle final pour vérifier que l'écart
est bien signalé).

Ce que le script reporte seul : tables et colonnes nouvelles, formules, types des colonnes
calculées, libellés, descriptions, listes de choix (les valeurs ajoutées par les utilisateurs
sont gardées), colonne affichée des références, code des widgets Widget Creator déjà présents.
Une colonne de saisie qui devient calculée est d'abord recopiée dans une colonne de secours
« <colonne>_avant_evol_<date> », contrôlée avant que la formule soit posée.
Ce qu'il ne fait jamais : supprimer ou renommer une table, une colonne, une page ou une ligne,
changer le type d'une colonne de saisie, toucher aux droits d'accès ou aux pages. Ces gestes sont
listés « à faire à la main », avec le code des widgets nouveaux prêt à coller.

Protections : sauvegarde complète téléchargée avant toute écriture (sinon arrêt) ; inventaire
de chaque table avant et après (nombre de lignes, valeurs remplies et empreinte de chaque colonne
de saisie) ; message « ⚠ ARRÊT » si une ligne ou une valeur a disparu ou changé.
Les messages et le plan ne contiennent aucune valeur des données (courriels et téléphones écrits
dans les formules sont masqués) : ils peuvent être transmis à l'assistant.
Bibliothèque standard Python uniquement (3.9+). Les données ne quittent jamais le poste et l'instance.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import pathlib
import re
import sqlite3
import ssl
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

COURRIEL = re.compile(r'[\w.+-]+@[\w-]+\.[\w.-]+')
TELEPHONE = re.compile(r'\b0[1-9](?:[ .]?\d{2}){4}\b')
EXCLUES = ('manualSort',)


def masquer(texte):
    return TELEPHONE.sub('«téléphone»', COURRIEL.sub('«courriel»', texte or ''))


def court(texte, n=90):
    t = ' '.join(masquer(texte).split())
    return t if len(t) <= n else t[:n - 1] + '…'


def reflist(v):
    if not v:
        return []
    try:
        v = json.loads(v) if isinstance(v, str) else v
    except ValueError:
        return []
    return [x for x in v[1:] if isinstance(x, int)] if isinstance(v, list) and v[:1] == ['L'] else []


# ---------------------------------------------------------------- lecture de la structure

def lire_structure(chemin):
    chemin = pathlib.Path(chemin)
    if chemin.read_bytes()[:15] != b'SQLite format 3':
        raise SystemExit(f"{chemin.name} n'est pas un document Grist (.grist).")
    c = sqlite3.connect(f'file:{chemin}?mode=ro', uri=True)

    def dispo(table):
        return {r[1] for r in c.execute(f'pragma table_info("{table}")')}

    def lire(table, champs, defauts):
        ok = dispo(table)
        if not ok:
            return []
        sel = ', '.join(f'"{x}"' if x in ok else '?' for x in champs)
        return [dict(zip(champs, r)) for r in c.execute(f'select {sel} from "{table}"', [defauts.get(x) for x in champs if x not in ok])]

    s = {'schema': (c.execute('select schemaVersion from _grist_DocInfo').fetchone() or [0])[0], 'fichier': chemin.name}
    tables = {r['id']: r['tableId'] for r in lire('_grist_Tables', ['id', 'tableId', 'summarySourceTable'], {'summarySourceTable': 0}) if not r['summarySourceTable']}
    s['ids_tables'] = {v: k for k, v in tables.items()}
    tous = lire('_grist_Tables_column', ['id', 'parentId', 'colId', 'type', 'isFormula', 'formula', 'label', 'description', 'untieColIdFromLabel',
                                         'widgetOptions', 'visibleCol', 'rules', 'recalcWhen', 'recalcDeps'],
                {'description': '', 'untieColIdFromLabel': 0, 'widgetOptions': '', 'visibleCol': 0, 'rules': None, 'recalcWhen': 0, 'recalcDeps': None})
    par_id = {r['id']: r for r in tous}
    s['tables'] = {t: {} for t in tables.values()}
    for r in tous:
        t = tables.get(r['parentId'])
        if not t or r['colId'] in EXCLUES or r['colId'].startswith('gristHelper_'):
            continue
        try:
            wo = json.loads(r['widgetOptions']) if r['widgetOptions'] else {}
        except ValueError:
            wo = {}
        vis = par_id.get(r['visibleCol'] or 0)
        s['tables'][t][r['colId']] = {
            'ref': r['id'], 'table': t, 'colId': r['colId'], 'type': r['type'] or 'Any', 'formule': bool(r['isFormula']),
            'formula': r['formula'] or '', 'label': r['label'] or r['colId'], 'description': r['description'] or '',
            'untie': bool(r['untieColIdFromLabel']), 'wo': wo if isinstance(wo, dict) else {},
            'visible': (tables.get(vis['parentId']), vis['colId']) if vis else None,
            'regles': [par_id[x]['formula'] or '' for x in reflist(r['rules']) if x in par_id],
            'recalcWhen': r['recalcWhen'] or 0,
            'deps': [par_id[x]['colId'] for x in reflist(r['recalcDeps']) if x in par_id]}
    pages = {r['id']: r['name'] for r in lire('_grist_Views', ['id', 'name'], {})}
    s['pages'] = pages
    s['sections'] = []
    for r in lire('_grist_Views_section', ['id', 'parentId', 'tableRef', 'parentKey', 'title', 'options'], {'title': '', 'options': ''}):
        if r['parentId'] not in pages:
            continue                                   # affichages « données brutes » et fiches : hors pages
        try:
            o = json.loads(r['options']) if r['options'] else {}
        except ValueError:
            o = {}
        s['sections'].append({'id': r['id'], 'page': pages[r['parentId']], 'table': tables.get(r['tableRef'], ''),
                              'type': r['parentKey'], 'titre': r['title'] or '', 'html': o.get('html') if isinstance(o, dict) else None,
                              'acces': (json.loads(o['customView']).get('access') if isinstance(o, dict) and o.get('customView') else None),
                              'options': o if isinstance(o, dict) else {}})
    ressources = {r['id']: (r['tableId'], r['colIds']) for r in lire('_grist_ACLResources', ['id', 'tableId', 'colIds'], {})}
    s['acces'] = sorted({(ressources.get(r['resource'], ('', ''))[0] or '*', ressources.get(r['resource'], ('', ''))[1] or '*',
                          r['permissionsText'] or '', r['aclFormula'] or '', r['userAttributes'] or '')
                         for r in lire('_grist_ACLRules', ['resource', 'permissionsText', 'aclFormula', 'userAttributes'], {'userAttributes': ''})
                         if (r['permissionsText'] or r['userAttributes'])})
    c.close()
    return s


# ---------------------------------------------------------------- comparaison

def fusion_options(base, copie):
    """Options d'affichage de la copie, en gardant les valeurs de liste ajoutées dans la base."""
    o = dict(base)
    o.update(copie)
    gardees = []
    if 'choices' in base or 'choices' in copie:
        c = list(copie.get('choices') or [])
        gardees = [x for x in (base.get('choices') or []) if x not in c]
        o['choices'] = c + gardees
        co = dict(base.get('choiceOptions') or {})
        co.update(copie.get('choiceOptions') or {})
        if co:
            o['choiceOptions'] = co
    return o, gardees


def nom(col):
    return f"{col['table']}.{col['colId']}" + (f" (« {col['label']} »)" if col['label'] != col['colId'] else '')


def comparer(copie, base, suffixe):
    auto, main, info = [], [], []
    ops = {'renommages': 0, 'tables': [], 'tables_cols': [], 'colonnes': [], 'secours': [], 'figer': [], 'modifier': [], 'visibles': [], 'widgets': [], 'fichiers_widgets': []}
    if copie['schema'] > base['schema']:
        info.append(f"La copie vient d'un Grist plus récent (schéma {copie['schema']}) que la base (schéma {base['schema']}) : "
                    "faire l'essai sur une copie de la base en service avant la vraie.")
    communes = set(copie['tables']) & set(base['tables'])
    if copie['tables'] and base['tables'] and len(communes) * 2 < len(base['tables']):
        raise SystemExit("La copie et la base n'ont presque aucune table en commun : la copie ne semble pas venir de cette base. Rien n'est fait.")

    # tables renommées (même numéro interne, nom différent, colonnes en grande partie communes)
    renommees = {}
    for t in sorted(set(copie['tables']) - set(base['tables'])):
        idc = copie['ids_tables'][t]
        tb = next((x for x, i in base['ids_tables'].items() if i == idc and x not in copie['tables']), None)
        if tb and len(set(copie['tables'][t]) & set(base['tables'][tb])) * 2 >= max(1, len(copie['tables'][t])):
            renommees[t] = tb
            ops['renommages'] += 1
            main.append(f"Renommer la table « {tb} » en « {t} » (Données brutes), puis relancer le script : il reportera le reste de ses évolutions.")
    nouvelles = [t for t in copie['tables'] if t not in base['tables'] and t not in renommees]
    for t in nouvelles:
        cols = list(copie['tables'][t].values())
        ops['tables'].append({'table': t, 'colonnes': [c for c in cols if not c['formule'] and not c['type'].startswith(('Ref:', 'RefList:'))]})
        ops['tables_cols'] += [c for c in cols if not c['formule'] and not c['type'].startswith(('Ref:', 'RefList:'))]
        ops['colonnes'] += [c for c in cols if c['formule'] or c['type'].startswith(('Ref:', 'RefList:'))]
        auto.append(f"Ajouter la table « {t} » ({len(cols)} colonne(s) : {', '.join(c['colId'] for c in cols[:8])}{'…' if len(cols) > 8 else ''}).")
        main.append(f"La table « {t} » arrive avec une page à son nom : la renommer, la ranger ou la retirer du menu comme dans la copie.")
    for t in [x for x in base['tables'] if x not in copie['tables'] and x not in renommees.values()]:
        info.append(f"La table « {t} » existe dans la base mais pas dans la copie : laissée telle quelle (la supprimer reste un geste manuel, après sauvegarde).")

    for t in sorted(communes):
        cc, cb = copie['tables'][t], base['tables'][t]
        renom = {}
        for k, c in cc.items():
            if k in cb:
                continue
            b = next((x for x in cb.values() if x['ref'] == c['ref'] and x['colId'] not in cc and x['type'] == c['type']), None)
            if b:
                renom[k] = b['colId']
                ops['renommages'] += 1
                main.append(f"Renommer la colonne {t}.{b['colId']} en {k} (Grist met à jour les formules), puis relancer le script.")
        for k, c in cc.items():
            if k not in cb and k not in renom:
                ops['colonnes'].append(c)
                auto.append(f"Ajouter la colonne {nom(c)} ({c['type']}{', calculée : = ' + court(c['formula']) if c['formule'] and c['formula'] else ''}).")
        for k, b in cb.items():
            if k not in cc and k not in renom.values():
                info.append(f"La colonne {nom(b)} existe dans la base mais pas dans la copie : laissée telle quelle.")
        for k in sorted(set(cc) & set(cb)):
            c, b = cc[k], cb[k]
            champs, quoi = {}, []
            if c['formule'] and c['formula'] and not b['formule']:
                sec = f'{k}_avant_evol_{suffixe}'
                ops['secours'].append({'table': t, 'col': k, 'secours': sec, 'type': b['type'], 'label': f"{b['label']} (avant évolution)"})
                champs.update({'isFormula': True, 'formula': c['formula'], 'type': c['type']})
                quoi.append(f"devient calculée (= {court(c['formula'])}) ; ses valeurs sont d'abord recopiées dans {sec}")
            elif b['formule'] and b['formula'] and not c['formule']:
                ops['figer'].append({'table': t, 'col': k})
                quoi.append('devient une colonne de saisie (les valeurs calculées sont gardées)')
                if c['formula']:
                    champs.update({'formula': c['formula'], 'recalcWhen': c['recalcWhen']})
            elif c['formule'] or (b['formule'] and not b['formula']):
                if c['formula'] != b['formula'] or c['formule'] != b['formule']:
                    champs.update({'isFormula': c['formule'], 'formula': c['formula']})
                    quoi.append(f"nouvelle formule : {court(c['formula'])}")
            elif c['formula'] != b['formula'] or c['recalcWhen'] != b['recalcWhen']:
                champs.update({'formula': c['formula'], 'recalcWhen': c['recalcWhen']})
                quoi.append(f"formule de saisie automatique : {court(c['formula']) or '(retirée)'}")
            if c['type'] != b['type']:
                if c['formule']:
                    champs['type'] = c['type']
                    quoi.append(f"type {b['type']} → {c['type']}")
                else:
                    main.append(f"Changer le type de la colonne de saisie {nom(b)} : {b['type']} → {c['type']} (Grist convertit les valeurs : vérifier ensuite les cases en erreur).")
            if c['deps'] != b['deps'] and not c['formule']:
                champs['recalcDeps'] = c['deps']
                quoi.append('colonnes qui déclenchent le recalcul : ' + (', '.join(c['deps']) or 'aucune'))
            if c['label'] != b['label']:
                champs.update({'label': c['label'], 'untieColIdFromLabel': True})
                quoi.append(f"libellé « {b['label']} » → « {c['label']} »")
            if c['description'] != b['description']:
                champs['description'] = c['description']
                quoi.append('description mise à jour')
            if c['wo'] != b['wo']:
                o, gardees = fusion_options(b['wo'], c['wo'])
                if o != b['wo']:
                    champs['widgetOptions'] = json.dumps(o, ensure_ascii=False)
                    quoi.append(('liste de choix mise à jour' if o.get('choices') != b['wo'].get('choices') else 'options d\'affichage')
                                + (f" ({len(gardees)} valeur(s) ajoutée(s) dans la base, gardée(s))" if gardees else ''))
            if c['visible'] and c['visible'] != b['visible'] and (c['type'] == b['type'] or c['formule']):
                ops['visibles'].append({'table': t, 'col': k, 'visible': c['visible']})
                quoi.append(f"affiche {c['visible'][1]}")
            if c['regles'] != b['regles']:
                main.append(f"Couleurs conditionnelles de {nom(c)} : à reporter à la main (Colonne > Style > Règles).")
            if champs:
                ops['modifier'].append({'table': t, 'col': k, 'champs': champs})
            if quoi:
                auto.append(f"Colonne {nom(c)} : " + ' ; '.join(quoi) + '.')
    for c in ops['colonnes']:
        if c['visible']:
            ops['visibles'].append({'table': c['table'], 'col': c['colId'], 'visible': c['visible']})

    # pages et widgets
    pages_base = set(base['pages'].values())
    for p in sorted(set(copie['pages'].values()) - pages_base):
        sect = [s for s in copie['sections'] if s['page'] == p]
        detail = '; '.join(f"{'Widget Creator' if s['type'] == 'creator' else s['type']} sur {s['table'] or '?'}" + (f" « {s['titre']} »" if s['titre'] else '') for s in sect)
        main.append(f"Créer la page « {p} » : {detail or 'vide'}.")
    for p in sorted(pages_base - set(copie['pages'].values())):
        info.append(f"La page « {p} » existe dans la base mais pas dans la copie : laissée telle quelle.")
    for s in copie['sections']:
        if s['type'] != 'creator' or not s['html']:
            continue
        meme = [b for b in base['sections'] if b['id'] == s['id'] and b['page'] == s['page'] and b['table'] == s['table'] and b['type'] == 'creator']
        if not meme:
            meme = [b for b in base['sections'] if b['page'] == s['page'] and b['table'] == s['table'] and b['titre'] == s['titre'] and b['type'] == 'creator']
        fichier = f"widgets/{s['id']}-{re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFKD', (s['titre'] or s['page']).lower()).encode('ascii', 'ignore').decode()).strip('-') or 'widget'}.html"
        if len(meme) == 1:
            b = meme[0]
            if b['html'] != s['html']:
                ops['widgets'].append({'section': b['id'], 'html': s['html'], 'options': b['options']})
                ops['fichiers_widgets'].append((fichier, s['html']))
                auto.append(f"Widget « {s['titre'] or s['page']} » (page « {s['page']} ») : nouveau code ({len(s['html'])} caractères, copie dans {fichier}).")
            if (b['acces'] or '') != (s['acces'] or ''):
                main.append(f"Widget « {s['titre'] or s['page']} » : régler l'accès sur « {s['acces']} » (Panneau de droite > Accès), puis accepter.")
        else:
            ops['fichiers_widgets'].append((fichier, s['html']))
            if s['page'] in pages_base:
                main.append(f"Ajouter à la page « {s['page']} » un Widget Creator sur {s['table']} « {s['titre']} », y coller le code de {fichier}, accès « {s['acces']} ».")
            else:
                main.append(f"Dans la nouvelle page « {s['page']} », coller dans le Widget Creator « {s['titre']} » le code de {fichier}, accès « {s['acces']} ».")
    ecarts = set(copie['acces']) ^ set(base['acces'])
    if ecarts:
        main.append(f"Droits d'accès : {len(ecarts)} règle(s) différente(s) entre la copie et la base, à reporter à la main (Gérer les accès) ; le script n'y touche jamais.")
    return auto, main, info, ops


def ecrire_plan(sortie, copie, base, auto, main, info, ops, entete):
    sortie.mkdir(parents=True, exist_ok=True)
    for fichier, code in ops['fichiers_widgets']:
        (sortie / fichier).parent.mkdir(parents=True, exist_ok=True)
        (sortie / fichier).write_text(code, encoding='utf-8')
    L = ['# Évolutions à reporter dans la base en service', '', f"Copie modifiée : `{copie['fichier']}` — base : {entete}.",
         "Structure seulement : aucune valeur des données n'apparaît ici.", '',
         f'## 1. Reporté par le script ({len(auto)})', ''] + [f'{i}. {x}' for i, x in enumerate(auto, 1)]
    L += ['', f'## 2. À faire à la main, dans Grist, après le script ({len(main)})', ''] + [f'- [ ] {x}' for x in main]
    L += ['', f'## 3. Laissé tel quel ({len(info)})', ''] + [f'- {x}' for x in info]
    (sortie / 'plan-evolutions.md').write_text('\n'.join(L) + '\n', encoding='utf-8')


# ---------------------------------------------------------------- application

class Grist:
    def __init__(self, serveur, doc, cle, cafile=None):
        self.base = serveur.rstrip('/') + '/api/docs/' + urllib.parse.quote(doc)
        self.cle = cle
        self.ctx = ssl.create_default_context(cafile=cafile) if cafile else None

    def brut(self, methode, chemin, corps=None):
        donnees = json.dumps(corps).encode('utf-8') if corps is not None else None
        req = urllib.request.Request(self.base + chemin, data=donnees, method=methode,
                                     headers={'Authorization': f'Bearer {self.cle}', 'Content-Type': 'application/json'})
        try:
            with urllib.request.urlopen(req, timeout=300, context=self.ctx) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            aide = {401: "clé d'API absente ou invalide", 403: 'droits insuffisants (il faut être propriétaire du document)',
                    404: 'document introuvable : vérifiez --doc'}.get(e.code, '')
            raise RuntimeError(f"Grist a refusé {methode} {chemin.split('?')[0]} (erreur {e.code}{', ' + aide if aide else ''}) : "
                               f"{masquer(e.read().decode('utf-8', 'replace'))[:300]}")
        except urllib.error.URLError as e:
            if 'CERTIFICATE' in str(e.reason).upper():
                raise RuntimeError(f'Certificat du serveur non reconnu ({e.reason}) : relancez avec --cafile certificat.pem (fourni par le service informatique).')
            raise RuntimeError(f'Serveur injoignable ({e.reason}) : vérifiez --serveur, le VPN ou le proxy.')

    def appel(self, methode, chemin, corps=None):
        t = self.brut(methode, chemin, corps).decode('utf-8')
        return json.loads(t) if t else {}

    def appliquer(self, actions):
        return self.appel('POST', '/apply', actions) if actions else {}

    def colrefs(self, table):
        return {c['id']: c['fields'].get('colRef') for c in self.appel('GET', f'/tables/{urllib.parse.quote(table)}/columns?hidden=true').get('columns', [])}

    def lignes(self, table):
        return self.appel('GET', f'/tables/{urllib.parse.quote(table)}/records').get('records', [])


def inventaire(g, base, ids_avant=None):
    """Par table : identifiants des lignes ; par colonne de saisie : valeurs remplies et empreinte (aucune valeur gardée)."""
    inv = {}
    for t, cols in base['tables'].items():
        lignes = sorted(g.lignes(t), key=lambda l: l['id'])
        garde = ids_avant.get(t, {}).get('ids') if ids_avant else None
        if garde is not None:
            lignes = [l for l in lignes if l['id'] in garde]
        inv[t] = {'ids': {l['id'] for l in lignes}, 'cols': {}}
        for k in list(cols) + [x for x in (lignes[0]['fields'] if lignes else {}) if '_avant_evol_' in x and x not in cols]:
            h, n = hashlib.sha256(), 0
            for l in lignes:
                v = l['fields'].get(k)
                if not (v is None or v == '' or v is False or v == 0 or (isinstance(v, list) and len(v) <= 1)):
                    n += 1
                h.update(f"{l['id']}={json.dumps(v, ensure_ascii=False, sort_keys=True)}\n".encode('utf-8'))
            inv[t]['cols'][k] = (n, h.hexdigest(), k in lignes[0]['fields'] if lignes else True)
    return inv


def comparer_inventaires(avant, apres, base, secours):
    ecarts = []
    for t, a in avant.items():
        p = apres.get(t)
        if p is None:
            ecarts.append(f'table {t} introuvable après la mise à jour')
            continue
        if len(p['ids']) < len(a['ids']):
            ecarts.append(f"table {t} : {len(a['ids'])} lignes avant, {len(p['ids'])} après")
        for k in base['tables'][t]:
            if base['tables'][t][k]['formule']:
                continue
            cible = secours.get((t, k), k)
            n0, h0, _ = a['cols'][k]
            n1, h1, present = p['cols'].get(cible, (0, '', False))
            if not present and n0:
                ecarts.append(f'table {t}, colonne {k} : introuvable après la mise à jour')
            elif n1 < n0:
                ecarts.append(f'table {t}, colonne {cible} : {n0} valeurs avant, {n1} après')
            elif h1 != h0:
                ecarts.append(f'table {t}, colonne {cible} : valeurs modifiées ({n0} avant, {n1} après)')
    return ecarts


def champs_colonne(c, avec_formule=False):
    f = {'type': c['type'], 'label': c['label'], 'isFormula': c['formule'], 'untieColIdFromLabel': c['untie'] or c['label'] != c['colId']}
    if c['wo']:
        f['widgetOptions'] = json.dumps(c['wo'], ensure_ascii=False)
    if c['description']:
        f['description'] = c['description']
    if avec_formule:
        f['formula'] = c['formula']
    return f


def executer(g, ops, base, journal):
    """Applique les étapes dans l'ordre ; lève RuntimeError à la première étape refusée."""
    def etape(titre, actions):
        if actions:
            journal.append(f'- {titre} ({len(actions)} action(s))')
            print(f'   {titre} ({len(actions)} action(s))')
            g.appliquer(actions)

    etape('Tables nouvelles', [['AddTable', o['table'], [dict(champs_colonne(c), id=c['colId']) for c in o['colonnes']]] for o in ops['tables']])
    etape('Colonnes nouvelles', [['AddColumn', c['table'], c['colId'], dict(champs_colonne(c), formula='')] for c in ops['colonnes']])
    for s in ops['secours']:
        etape(f"Copie de secours de {s['table']}.{s['col']}", [['AddColumn', s['table'], s['secours'], {'type': s['type'], 'label': s['label'], 'isFormula': True, 'formula': f"${s['col']}"}]])
        etape(f"Copie de secours figée ({s['secours']})", [['ModifyColumn', s['table'], s['secours'], {'isFormula': False}]])
        lignes = g.lignes(s['table'])
        if any(json.dumps(l['fields'].get(s['col']), sort_keys=True) != json.dumps(l['fields'].get(s['secours']), sort_keys=True) for l in lignes):
            raise RuntimeError(f"la copie de secours {s['table']}.{s['secours']} ne correspond pas à la colonne {s['col']} : formule non posée")
        journal.append(f"  copie de secours contrôlée : {len(lignes)} lignes identiques")
    etape('Colonnes calculées qui deviennent des colonnes de saisie', [['ModifyColumn', o['table'], o['col'], {'isFormula': False}] for o in ops['figer']])
    nouv = [{'table': c['table'], 'col': c['colId'], 'champs': dict({'formula': c['formula'], 'recalcWhen': c['recalcWhen']}, **({'recalcDeps': c['deps']} if c['deps'] else {}))}
            for c in ops['tables_cols'] + ops['colonnes'] if c['formula'] or c['deps']]
    besoin = {o['table'] for o in nouv + ops['modifier'] if 'recalcDeps' in o['champs']} | {o['visible'][0] for o in ops['visibles']} | {o['table'] for o in ops['visibles']}
    refs = {t: g.colrefs(t) for t in sorted(besoin)}
    modifs = []
    for o in nouv + ops['modifier']:
        ch = dict(o['champs'])
        if 'recalcDeps' in ch:
            ch['recalcDeps'] = ['L'] + [refs[o['table']][x] for x in ch['recalcDeps'] if refs[o['table']].get(x)] if ch['recalcDeps'] else None
        modifs.append(['ModifyColumn', o['table'], o['col'], ch])
    etape('Formules, types, libellés et options', modifs)
    vis = []
    for o in ops['visibles']:
        cible = refs.get(o['visible'][0], {}).get(o['visible'][1])
        moi = refs.get(o['table'], {}).get(o['col'])
        if cible and moi:
            vis += [['ModifyColumn', o['table'], o['col'], {'visibleCol': cible}],
                    ['SetDisplayFormula', o['table'], None, moi, f"${o['col']}.{o['visible'][1]}"]]
    etape('Colonne affichée des références', vis)
    etape('Code des widgets', [['UpdateRecord', '_grist_Views_section', o['section'], {'options': json.dumps(dict(o['options'], html=o['html']), ensure_ascii=False)}]
                               for o in ops['widgets']])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('copie', help='copie modifiée (.grist), téléchargée sans historique')
    ap.add_argument('--base', help='base en service (.grist) : liste seulement, sans réseau')
    ap.add_argument('--serveur')
    ap.add_argument('--doc', help='identifiant du document en service (ou d\'une copie de celui-ci pour l\'essai)')
    ap.add_argument('--appliquer', action='store_true', help='écrire (sinon : simulation)')
    ap.add_argument('--oui', action='store_true', help='ne pas demander de confirmation')
    ap.add_argument('--sortie', default='evolutions')
    ap.add_argument('--cafile')
    ap.add_argument('--essai-controle', action='store_true', help=argparse.SUPPRESS)
    a = ap.parse_args()
    if not a.base and not (a.serveur and a.doc):
        ap.error('indiquer --base base.grist, ou --serveur et --doc')
    sortie = pathlib.Path(a.sortie)
    suffixe = dt.date.today().strftime('%Y%m%d')
    copie = lire_structure(a.copie)
    g = None
    if a.base:
        base, entete = lire_structure(a.base), f'`{pathlib.Path(a.base).name}` (fichier)'
    else:
        cle = os.environ.get('GRIST_API_KEY', '')
        if not cle:
            print("Définir la variable GRIST_API_KEY (Profil > Clé d'API, dans Grist) : elle reste sur ce poste.")
            return 2
        g = Grist(a.serveur, a.doc, cle, a.cafile)
        sortie.mkdir(parents=True, exist_ok=True)
        sauvegarde = sortie / f"sauvegarde-avant-evolution-{dt.datetime.now().strftime('%Y%m%d-%H%M')}.grist"
        print('1. Sauvegarde complète de la base en service')
        try:
            contenu = g.brut('GET', '/download?nohistory=true')
        except RuntimeError as e:
            print(f'   ⚠ ARRÊT : sauvegarde impossible, rien n\'est modifié. {e}')
            return 1
        if contenu[:15] != b'SQLite format 3':
            print("   ⚠ ARRÊT : le serveur n'a pas renvoyé un document Grist ; rien n'est modifié.")
            return 1
        sauvegarde.write_bytes(contenu)
        print(f'   gardée dans {sauvegarde} ({len(contenu) // 1024} Ko) : à conserver au moins trois mois, hors messagerie.')
        base, entete = lire_structure(sauvegarde), f'document `{a.doc}` (sauvegarde du {dt.datetime.now():%d/%m/%Y à %H:%M})'
    auto, main_, info, ops = comparer(copie, base, suffixe)
    ecrire_plan(sortie, copie, base, auto, main_, info, ops, entete)
    print(f"{'2. ' if g else ''}Comparaison : {len(auto)} évolution(s) reportée(s) par le script, {len(main_)} à faire à la main, {len(info)} laissée(s) telle(s) quelle(s).")
    for x in auto:
        print('   +', x)
    for x in main_:
        print('   ✋', x)
    print(f'   Plan détaillé : {sortie / "plan-evolutions.md"}')
    if not g:
        print('Rien n\'a été modifié (comparaison de fichiers).')
        return 0
    if not a.appliquer:
        print('Simulation : rien n\'a été modifié. Relancer avec --appliquer, d\'abord sur une copie de la base en service.')
        return 0
    if ops['renommages']:
        print(f"Renommage(s) à faire d'abord dans la base ({ops['renommages']}, voir ✋) : les formules de la copie utilisent déjà les nouveaux noms. "
              "Rien n'a été modifié ; relancer le script une fois les renommages faits.")
        return 0
    if not auto:
        print('Rien à reporter par le script.')
        return 0
    if not a.oui:
        print('\nPendant la mise à jour, personne ne doit travailler dans la base (une saisie serait vue comme un écart).')
        if input('Tapez OUI pour appliquer : ').strip().upper() != 'OUI':
            print('Abandon : rien n\'a été modifié.')
            return 0
    journal = [f"# Journal de la mise à jour du {dt.datetime.now():%d/%m/%Y à %H:%M}", '', f'Base : {entete}', '', '## Étapes']
    print('3. Inventaire des données avant')
    avant = inventaire(g, base)
    print(f"   {len(avant)} tables, {sum(len(x['ids']) for x in avant.values())} lignes")
    print('4. Report des évolutions')
    erreur = None
    try:
        executer(g, ops, base, journal)
    except RuntimeError as e:
        erreur = str(e)
        print(f'   ⚠ étape refusée : {erreur}')
        journal.append(f'- ⚠ étape refusée : {erreur}')
    print('5. Contrôle des données')
    apres = inventaire(g, base, avant)
    if a.essai_controle:
        t = next((x for x in apres if apres[x]['ids']), None)
        if t:
            apres[t]['ids'].discard(min(apres[t]['ids']))
    ecarts = comparer_inventaires(avant, apres, base, {(s['table'], s['col']): s['secours'] for s in ops['secours']})
    journal += ['', '## Contrôle des données'] + ([f'- ⚠ {x}' for x in ecarts] or ['- aucune perte'])
    (sortie / 'journal-evolutions.md').write_text('\n'.join(journal) + '\n', encoding='utf-8')
    if ecarts or erreur:
        for x in ecarts:
            print(f'   ⚠ ARRÊT : {x}')
        print('   ⚠ ARRÊT : que personne ne travaille dans la base ; restaurer la sauvegarde (voir la procédure de retour arrière).')
        return 1
    print('   Contrôle des données : aucune perte.')
    print(f"Terminé. Faire maintenant les gestes « à faire à la main » ({len(main_)}) du plan, puis F5 et contrôle de cinq minutes.")
    return 0


if __name__ == '__main__':
    sys.exit(main())
