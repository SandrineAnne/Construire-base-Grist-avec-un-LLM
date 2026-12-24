# SPDX-License-Identifier: EUPL-1.2
"""Construit la base dans Grist par son API REST, à partir du plan produit par valider_schema.py.

Utilisable avec n'importe quel assistant IA (ou sans assistant) : il suffit d'une clé d'API Grist.

Usage :
  export GRIST_API_KEY=...            (Profil > Clé d'API, dans Grist)
  python3 creer_base_grist.py plan.json --serveur https://docs.getgrist.com --espace 12345 --nom "Ma base" \\
          [--donnees donnees.json] [--simulation]

- plan.json : produit par `valider_schema.py schema.json --plan plan.json` (tables dans l'ordre,
  colonnes, formules en second passage).
- --serveur : adresse de Grist (en ligne ou instance de votre organisation).
- --espace : numéro de l'espace de travail (visible dans l'adresse de l'espace, ou par GET /api/orgs/{org}/workspaces).
- --donnees : données FICTIVES à saisir, au format {"Table": [{"Colonne": valeur, ...}, ...]} ; pour une
  référence, donner la valeur de la colonne clé de la table visée (ex. "Site": "Collège A (démo)").
- --simulation : affiche les requêtes sans rien envoyer (à faire d'abord).

Étapes : création du document, des tables (dans l'ordre), des colonnes de second passage, choix de la
colonne affichée pour chaque référence, suppression de la table vide « Table1 », saisie des données.
Bibliothèque standard Python uniquement. Testé contre un vrai Grist (1.7.23) : vérifier tout de même le
résultat dans Grist (en particulier l'affichage des références) lors du premier usage.
"""
import argparse
import json
import os
import pathlib
import ssl
import sys
import urllib.error
import urllib.request


# Teintes des listes de choix : fond et texte, contraste supérieur à 4,5 pour 1.
TEINTES = {'rouge': ('#FAD1CB', '#7A1410'), 'orange': ('#FFE0B8', '#6B3300'), 'jaune': ('#FFF3B8', '#5C4500'),
           'vert': ('#CDEFD8', '#0F4D2A'), 'bleu': ('#D3E4FB', '#123B73'), 'gris': ('#E6E8EE', '#3A4152')}


class Grist:
    def __init__(self, serveur, cle, simulation, cafile=None):
        self.base = serveur.rstrip('/') + '/api'
        self.cle, self.simulation, self.compteur = cle, simulation, 100
        self.ctx = ssl.create_default_context(cafile=cafile) if cafile else None

    def appel(self, methode, chemin, corps=None):
        url = self.base + chemin
        if self.simulation:
            apercu = json.dumps(corps, ensure_ascii=False)[:160] if corps is not None else ''
            print(f'  {methode} {chemin} {apercu}')
            self.compteur += 1
            if chemin.endswith('/docs') and methode == 'POST':
                return 'DOC_SIMULE'
            if chemin.endswith('/records') and methode == 'POST':
                return {'records': [{'id': self.compteur * 100 + i} for i in range(len(corps['records']))]}
            if chemin.endswith('/columns') and methode == 'GET':
                return {'columns': []}
            return {}
        donnees = json.dumps(corps).encode('utf-8') if corps is not None else None
        req = urllib.request.Request(url, data=donnees, method=methode,
                                     headers={'Authorization': f'Bearer {self.cle}', 'Content-Type': 'application/json'})
        try:
            with urllib.request.urlopen(req, timeout=60, context=self.ctx) as r:
                texte = r.read().decode('utf-8')
                return json.loads(texte) if texte else {}
        except urllib.error.HTTPError as e:
            raise SystemExit(f'Erreur Grist {e.code} sur {methode} {chemin} : {e.read().decode("utf-8", "replace")[:500]}')
        except urllib.error.URLError as e:
            if 'CERTIFICATE' in str(e.reason).upper():
                raise SystemExit(f'Certificat du serveur non reconnu ({e.reason}) : relancez avec --cafile certificat_interne.pem (fourni par le service informatique).')
            raise SystemExit(f'Serveur injoignable ({e.reason}) : vérifiez --serveur, le VPN ou le proxy.')


def champs(col):
    o = col['column_options']
    f = {'label': o.get('label', col['id'])}
    typ = o.get('type', 'Text')
    f['type'] = f"{typ}:{o['reference_table_id']}" if typ in ('Ref', 'RefList') and o.get('reference_table_id') else typ
    if o.get('formula'):
        f.update({'isFormula': True, 'formula': o['formula']})
    if o.get('choices'):
        w = {'choices': o['choices']}
        if o.get('couleurs'):
            w['choiceOptions'] = {v: dict(zip(('fillColor', 'textColor'), TEINTES[t])) for v, t in o['couleurs'].items()}
        f['widgetOptions'] = json.dumps(w, ensure_ascii=False)
    if typ == 'Date':
        f['widgetOptions'] = json.dumps({'dateFormat': 'DD/MM/YYYY', 'isCustomDateFormat': False})
    if o.get('unite') == '€':
        f['widgetOptions'] = json.dumps({'numMode': 'currency', 'currency': 'EUR', 'maxDecimals': 2})
    if o.get('description'):
        f['description'] = o['description']
    return f


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('plan')
    ap.add_argument('--serveur', default='https://docs.getgrist.com')
    ap.add_argument('--espace', required=True)
    ap.add_argument('--nom', required=True)
    ap.add_argument('--donnees')
    ap.add_argument('--simulation', action='store_true')
    ap.add_argument('--cafile', help='certificat de l\'autorité interne, si l\'instance n\'est pas reconnue')
    ap.add_argument('--fuseau', default='Europe/Paris', help='fuseau horaire du document (défaut Europe/Paris)')
    a = ap.parse_args()
    cle = os.environ.get('GRIST_API_KEY', '')
    if not cle and not a.simulation:
        print('Définir la variable GRIST_API_KEY (Profil > Clé d\'API dans Grist), ou lancer avec --simulation.')
        return 1
    plan = json.loads(pathlib.Path(a.plan).read_text(encoding='utf-8'))
    g = Grist(a.serveur, cle, a.simulation, a.cafile)

    print('1. Création du document')
    doc = g.appel('POST', f'/workspaces/{a.espace}/docs', {'name': a.nom})
    doc = doc if isinstance(doc, str) else doc.get('id', doc)
    print(f'   document : {doc}')

    print('2. Tables, dans l\'ordre des références')
    for t in plan:
        g.appel('POST', f'/docs/{doc}/tables', {'tables': [{'id': t['table_id'], 'columns': [{'id': c['id'], 'fields': champs(c)} for c in t['columns']]}]})

    print('3. Formules qui lisent des tables créées après (second passage)')
    for t in plan:
        if t.get('colonnes_second_passage'):
            g.appel('POST', f'/docs/{doc}/tables/{t["table_id"]}/columns', {'columns': [{'id': c['id'], 'fields': champs(c)} for c in t['colonnes_second_passage']]})

    print('4. Colonne affichée pour chaque référence')
    colrefs = {}
    for t in plan:
        cols = g.appel('GET', f'/docs/{doc}/tables/{t["table_id"]}/columns?hidden=true').get('columns', [])
        colrefs[t['table_id']] = {c['id']: c['fields'].get('colRef') for c in cols}
    for t in plan:
        maj, affiche = [], []
        for c in t['columns'] + t.get('colonnes_second_passage', []):
            o = c['column_options']
            if o.get('type') in ('Ref', 'RefList') and o.get('reference_show_column_id'):
                ref = colrefs.get(o['reference_table_id'], {}).get(o['reference_show_column_id'])
                if ref:
                    maj.append({'id': c['id'], 'fields': {'visibleCol': ref}})
                    # visibleCol dit QUOI afficher ; sans cette formule d'affichage, Grist montre le numéro de la ligne
                    affiche.append(['SetDisplayFormula', t['table_id'], None, colrefs[t['table_id']].get(c['id']), f"${c['id']}.{o['reference_show_column_id']}"])
        if maj:
            g.appel('PATCH', f'/docs/{doc}/tables/{t["table_id"]}/columns', {'columns': maj})
            g.appel('POST', f'/docs/{doc}/apply', affiche)

    defauts = [(t['table_id'], c['id'], c['column_options']) for t in plan for c in t['columns'] + t.get('colonnes_second_passage', []) if c['column_options'].get('defaut')]

    print('5. Suppression de la table vide « Table1 » et fuseau horaire')
    g.appel('POST', f'/docs/{doc}/apply', [['RemoveTable', 'Table1'], ['UpdateRecord', '_grist_DocInfo', 1, {'timezone': a.fuseau}]])

    if a.donnees:
        print('6. Données (fictives)')
        donnees = json.loads(pathlib.Path(a.donnees).read_text(encoding='utf-8'))
        ids = {}
        cles = {t['table_id']: t.get('cle') or next((c['id'] for c in t['columns'] if c['column_options'].get('type') == 'Text'), None) for t in plan}
        non_resolues = 0
        types = {t['table_id']: {c['id']: c['column_options'] for c in t['columns'] + t.get('colonnes_second_passage', [])} for t in plan}
        for t in plan:
            lignes = donnees.get(t['table_id'], [])
            if not lignes:
                continue
            records = []
            for l in lignes:
                f = {}
                for k, v in l.items():
                    o = types[t['table_id']].get(k, {})
                    if o.get('type') == 'Ref' and isinstance(v, str):
                        trouve = ids.get(o['reference_table_id'], {}).get(v)
                        if trouve is None and not a.simulation:
                            non_resolues += 1
                            print(f'   ⚠ {t["table_id"]}.{k} : « {v} » introuvable dans {o["reference_table_id"]} (colonne clé) : laissé vide')
                        v = trouve or 0
                    elif o.get('type') == 'RefList' and isinstance(v, list) and v and v[0] != 'L':        # noms de la colonne clé, ou numéros de ligne
                        table = ids.get(o['reference_table_id'], {})
                        absents = [x for x in v if isinstance(x, str) and x not in table]
                        if absents and not a.simulation:
                            non_resolues += len(absents)
                            print(f'   ⚠ {t["table_id"]}.{k} : {", ".join(absents[:5])} introuvable(s) dans {o["reference_table_id"]} : laissé(s) de côté')
                        v = ['L'] + [table.get(x) if isinstance(x, str) else x for x in v if not isinstance(x, str) or x in table]
                    f[k] = v
                records.append({'fields': f})
            rep = g.appel('POST', f'/docs/{doc}/tables/{t["table_id"]}/records', {'records': records})
            cle_t = cles.get(t['table_id'])
            ids[t['table_id']] = {l.get(cle_t): r['id'] for l, r in zip(lignes, rep.get('records', [])) if cle_t}
            print(f'   {t["table_id"]} : {len(records)} ligne(s)')
    if defauts:
        print('7. Valeurs proposées à la création d\'une ligne')                     # après les données : elles gardent les valeurs fournies
        # tables internes : ModifyColumn refuse « recalcDeps »
        g.appel('POST', f'/docs/{doc}/apply', [['UpdateRecord', '_grist_Tables_column', colrefs[t].get(c), {'formula': o['defaut'], 'isFormula': False, **({'recalcWhen': 2} if o.get('defaut_suit') == 'tout' else
                {'recalcDeps': ['L'] + [colrefs[t].get(x) for x in o['defaut_suit']]} if o.get('defaut_suit') else {})}] for t, c, o in defauts])
    print(f'\nTerminé. Ouvrir le document {doc} dans Grist : vérifier l\'affichage des références, régler la langue (Paramètres du document).')
    print('Grist a créé une page par table : les renommer, les ranger, retirer du menu celles qui ne servent pas, puis ajouter les pages métier de la fiche de cadrage.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
