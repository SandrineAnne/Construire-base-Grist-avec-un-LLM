# SPDX-License-Identifier: EUPL-1.2
"""Fabrique une base Grist COMPLÈTE à partir d'un seul fichier : tables, formules, listes en couleur, guichet, tableaux de
bord, menu rangé et données fictives. C'est le code qui reconstruit chacune des bases de assets/bases-types/.

Usage :
  export GRIST_API_KEY=...            (Windows : set GRIST_API_KEY=... ; dans Grist : Profil > Clé d'API)
  python3 fabriquer_base.py ../assets/bases-types/subventions.json --serveur https://docs.getgrist.com --espace 12345
          [--nom "Suivi des subventions"] [--sans-donnees] [--sortie subventions.grist] [--supprimer] [--cafile certificat.pem]

  python3 fabriquer_base.py ../assets/bases-types/subventions.json --controle      sans réseau ni clé : vérifie le fichier

  --sans-donnees  la structure et les widgets, sans les données fictives (les tables de listes gardent les leurs)
  --sortie        télécharge le document fabriqué, sans historique, prêt à transmettre
  --supprimer     supprime ensuite le document du serveur (pour ne garder que le fichier téléchargé)

Pour sa propre base : copier le fichier le plus proche, changer les tables, les textes du guichet et les données fictives,
puis --controle. Le fichier contient :
  base, resume, a_essayer, mots_cles   le nom et la présentation
  tables             format de valider_schema.py (types, formules, choix, couleurs, unite : "€")
  widgets            une page par widget : { page, modele (assets/widgets-modeles/), table, config (remplace ou complète CONFIG) }
                     modele avec un dossier (« ma-base/ecran.html ») : écran propre à cette base, rangé à côté du .json ; « icone » choisit le signe du menu
  menu.premier       les tables laissées au premier niveau ; les autres sont rangées sous « Pour aller plus loin »
  donnees_fictives   { Table: [ { Colonne: valeur } ] } ; pour une référence : numéro de ligne (1, 2…) ou texte de la colonne clé ;
                     pour une date : AAAA-MM-JJ, "J-12" (il y a 12 jours) ou "S+1.3" (mercredi de la semaine prochaine) ;
                     pour une pièce jointe : "fichier:chemin" (relatif au fichier de la base)
  droits             facultatif, lu par poser_droits.py : qui modifie quoi (aucune règle n'est posée ici)
Ne jamais y mettre de données réelles. Bibliothèque standard Python uniquement.
"""
import argparse
import datetime as dt
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from creer_base_grist import Grist  # noqa: E402

ICI = pathlib.Path(__file__).resolve().parent
MODELES = ICI.parent / 'assets' / 'widgets-modeles'
BASES = ICI.parent / 'assets' / 'bases-types'
# Icônes Unicode 6.0 au plus : les plus récentes s'affichent en carré vide sur les postes anciens.
ICONES = {'guichet.html': '🏠', 'indicateurs.html': '📊', 'statistiques.html': '📊', 'tableau-de-bord.html': '📊', 'carte-etiquettes.html': '📍',
          'carte-seances.html': '📍', 'planning-equipe.html': '📅', 'fiche-selection.html': '📋', 'analyseur-pdf.html': '📄', 'formulaire-saisie.html': '✏',
          'referentiel': '🔒', 'objet': '📁', 'evenement': '📝', 'suivi': '⏰', 'alerte': '⚠', 'document': '📄'}
CONFIG_REMPLACEE = {'guichet.html'}                      # CONFIG remplacé en entier ; pour les autres modèles, complété
SANS_CONFIG = {'tableau-de-bord.html', 'carte-etiquettes.html', 'fiche-selection.html', 'analyseur-pdf.html', 'formulaire-saisie.html'}
TECHNIQUES = {'Modeles_import': [('Titres', 'Text'), ('Cible', 'Text'), ('Correspondance', 'Text')],
              'Imports': [('Date_import', 'Date'), ('Fichier', 'Text'), ('Dossier', 'Text'), ('Empreinte', 'Text'), ('Bilan', 'Text'), ('Verifie', 'Bool')]}


def en_date(v, jour):
    """AAAA-MM-JJ, J±n ou S±n.j (semaine relative, jour 1 = lundi) → secondes, comme les stocke Grist."""
    m = re.fullmatch(r'J([+-]\d+)', v)
    if m:
        d = jour + dt.timedelta(days=int(m[1]))
    else:
        m = re.fullmatch(r'S([+-]\d+)\.([1-7])', v)
        d = jour - dt.timedelta(days=jour.weekday()) + dt.timedelta(weeks=int(m[1]), days=int(m[2]) - 1) if m else dt.date.fromisoformat(v)
    return int(dt.datetime(d.year, d.month, d.day, tzinfo=dt.timezone.utc).timestamp())


def chemin_widget(modele, dossier=None):
    """Un modèle partagé (« guichet.html »), ou un écran propre à la base (« budget-collectivite/directions.html »), à côté de son .json."""
    if '/' not in modele:
        return MODELES / modele
    racine = pathlib.Path(dossier or BASES).resolve(); f = (racine / modele).resolve()
    if racine not in f.parents:
        raise ValueError(f'{modele} : hors du dossier de la base.')
    return f


def code_widget(modele, config, dossier=None):
    """Le modèle, avec son bloc CONFIG remplacé (guichet) ou complété (autres modèles). « </ » est neutralisé."""
    html = chemin_widget(modele, dossier).read_text(encoding='utf-8')
    if not config:
        return html
    if '/' in modele:
        raise ValueError(f'{modele} est un écran propre à cette base : il se règle dans ses tables, pas par « config ».')
    if modele in SANS_CONFIG:
        raise ValueError(f'{modele} n\'a pas de bloc CONFIG à régler.')
    m = re.search(r'^( *)(const|var) CONFIG = \{.*?^\1\};\n', html, re.S | re.M)
    if not m:
        raise ValueError(f'Bloc CONFIG introuvable dans {modele}.')
    objet = json.dumps(config, ensure_ascii=False, indent=1).replace('</', '<\\/')
    bloc = f'{m[1]}{m[2]} CONFIG = {objet};\n' if modele in CONFIG_REMPLACEE else m[0] + f'{m[1]}/* Réglage de cette base */\n{m[1]}Object.assign(CONFIG, {objet});\n'
    return html[:m.start()] + bloc + html[m.end():]


def controler(base, dossier):
    """Ce que valider_schema.py ne voit pas : widgets, guichet et données fictives. Renvoie la liste des erreurs."""
    err, tables = [], {t['id']: {c['id']: c for c in t['colonnes']} for t in base['tables']}
    a_col = lambda t, c, ou: err.append(f'{ou} : colonne « {t}.{c} » inconnue.') if t in tables and c not in tables[t] else None
    a_table = lambda t, ou: t in tables or t in TECHNIQUES or err.append(f'{ou} : table « {t} » inconnue.')
    for w in base.get('widgets', []):
        ou = f'Page « {w.get("page")} »'
        try:
            connu = chemin_widget(w['modele'], dossier).exists()
        except ValueError:
            connu = False
        if not connu:
            err.append(f'{ou} : modèle « {w["modele"]} » inconnu.'); continue
        a_table(w['table'], ou)
        try:
            code_widget(w['modele'], w.get('config'), dossier)
        except ValueError as e:
            err.append(f'{ou} : {e}')
        if w['modele'] != 'guichet.html':
            continue
        g = w['config']; ids = {a['id'] for a in g['actions']}
        for a in g['actions']:
            o = f'Guichet, action « {a["id"]} »'
            if a.get('table'):
                a_table(a['table'], o)
            cols = [c['col'] for c in a.get('champs', []) + a.get('fiche', [])] + a.get('cle', []) + a.get('chercher', []) + list(a.get('fixes') or {})
            cols += [a['statut']['col'], a['suite']['col'], a['texte'], a['etiquette'], a['date']] if a.get('type') == 'suivre' else []
            cols += [a['dateClos']] if a.get('dateClos') else []
            cols += [a['par']['col']] if a.get('par') else []
            for c in cols:
                a_col(a.get('table'), c, o)
            for c in a.get('champs', []):
                k = tables.get(a['table'], {}).get(c['col'], {})
                if k.get('formule'):
                    err.append(f'{o} : « {c["col"]} » est calculée, elle ne se saisit pas.')
                if c['type'] == 'choix' and set(c['choix']) - set(k.get('choix') or c['choix']):
                    err.append(f'{o} : choix de « {c["col"]} » absents de la table.')
                if c['type'] == 'ref' and k.get('type') != 'Ref:' + c['table']:
                    err.append(f'{o} : « {c["col"]} » n\'est pas une référence vers {c["table"]}.')
            if a.get('type') == 'suivre':
                hors = set(a['statut']['choix']) - set(tables[a['table']][a['statut']['col']].get('choix') or [])
                if hors:
                    err.append(f'{o} : statuts absents de la table : {", ".join(sorted(hors))}.')
            for r in a.get('rubriques', []):
                a_table(r['table'], o)
                for c in [r['lien']] + [x['col'] for x in r['colonnes']]:
                    a_col(r['table'], c, f'{o}, rubrique « {r["titre"]} »')
                for x in r.get('actions', []):
                    if x not in ids:
                        err.append(f'{o} : action « {x} » inconnue.')
            for x in a.get('cibles', []):
                if x not in ids:
                    err.append(f'{o} : cible « {x} » inconnue.')
        for x in g['chiffres'] + g['tableur'] + g['debut']['situations'] + g['aide'].get('questions', []):
            if (x.get('action') or x.get('ouvrir')) not in ids:
                err.append(f'Guichet : action « {x.get("action") or x.get("ouvrir")} » inconnue.')
            if x.get('si'):
                a_col(x['table'], x['si']['col'], 'Guichet, chiffres')
        for x in [i for _, l in g['groupes'] for i in l]:
            if x not in ids:
                err.append(f'Guichet : action « {x} » inconnue dans les groupes.')
        for t, c in g['affichage'].items():
            a_table(t, 'Guichet, affichage'); a_col(t, c, 'Guichet, affichage')
    for t in base.get('menu', {}).get('premier', []):
        a_table(t, 'Menu')
    donnees = base.get('donnees_fictives', {})
    for t, lignes in donnees.items():
        if t not in tables:
            err.append(f'Données : table « {t} » inconnue.'); continue
        for i, l in enumerate(lignes, 1):
            for c, v in l.items():
                k = tables[t].get(c); ou = f'Données, {t} ligne {i}'
                if k is None:
                    err.append(f'{ou} : colonne « {c} » inconnue.'); continue
                if k.get('formule'):
                    err.append(f'{ou} : « {c} » est calculée.')
                if v in ('', None):
                    continue
                if k['type'].startswith('RefList:'):
                    cle = next((x['id'] for x in tables[k['type'][8:]].values() if x.get('cle')), None); connus = {x.get(cle) for x in donnees.get(k['type'][8:], [])}
                    absents = [x for x in v if isinstance(x, str) and x not in connus] if isinstance(v, list) else [v]
                    if absents:
                        err.append(f'{ou} : {c} cite « {absents[0]} », absent de {k["type"][8:]}.')
                elif k['type'] in ('Date', 'DateTime'):
                    try:
                        en_date(v, dt.date.today())
                    except (ValueError, TypeError):
                        err.append(f'{ou} : date « {v} » illisible.')
                elif k['type'] == 'Choice' and v not in k['choix']:
                    err.append(f'{ou} : « {v} » n\'est pas un choix de {c}.')
                elif k['type'].startswith('Ref:') and isinstance(v, int) and not 0 <= v <= len(donnees.get(k['type'][4:], [])):
                    err.append(f'{ou} : {c} vise la ligne {v} de {k["type"][4:]}, qui n\'existe pas.')
                elif k['type'] == 'Attachments' and not (str(v).startswith('fichier:') and (dossier / str(v)[8:]).exists()):
                    err.append(f'{ou} : fichier « {v} » introuvable.')
    return err


def page_plus_loin(base, rangees):
    """Page d'orientation : à quoi sert la base, quoi essayer, et une phrase par page rangée. Aucun accès aux données."""
    esc = lambda s: str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    return ('<meta charset="utf-8"><style>body{font:15px/1.55 Arial,Helvetica,sans-serif;color:#262633;background:#fff;margin:0;padding:22px 26px;max-width:900px}'
            'h1{font-size:21px;color:#1f3a5f;margin:0 0 6px}h2{font-size:16px;color:#1f3a5f;margin:20px 0 6px}dt{font-weight:bold;margin-top:8px}dd{margin:0}li{margin:4px 0}</style>'
            f'<h1>{esc(base["base"])}</h1><p>{esc(base.get("resume", ""))}</p>'
            + ('<h2>À essayer</h2><ul>' + ''.join(f'<li>{esc(x)}</li>' for x in base['a_essayer']) + '</ul>' if base.get('a_essayer') else '')
            + '<h2>Les pages rangées ici</h2><p>Les tableaux complets et les listes de réglage. Au quotidien, tout se fait depuis les premières pages du menu.</p><dl>'
            + ''.join(f'<dt>{esc(t["libelle"])}</dt><dd>{esc(t.get("description") or ("Liste de réglage : une ligne ajoutée ici apparaît dans les choix." if t.get("role") == "referentiel" else "Tableau complet."))}</dd>' for t in rangees) + '</dl>')


def televerser(g, doc, chemin):
    """Dépose une pièce jointe ; renvoie son numéro."""
    limite = 'limite-fabriquer-base'
    corps = (f'--{limite}\r\nContent-Disposition: form-data; name="upload"; filename="{chemin.name}"\r\nContent-Type: application/octet-stream\r\n\r\n').encode() + chemin.read_bytes() + f'\r\n--{limite}--\r\n'.encode()
    req = urllib.request.Request(f'{g.base}/docs/{doc}/attachments', data=corps, method='POST',
                                 headers={'Authorization': f'Bearer {g.cle}', 'Content-Type': f'multipart/form-data; boundary={limite}', 'X-Requested-With': 'XMLHttpRequest'})
    with urllib.request.urlopen(req, timeout=60, context=g.ctx) as r:
        return json.loads(r.read())[0]


def script(nom, args, cle=''):
    r = subprocess.run([sys.executable, str(ICI / nom), *map(str, args)], capture_output=True, text=True, encoding='utf-8',
                       env=dict(os.environ, GRIST_API_KEY=cle, PYTHONIOENCODING='utf-8'))
    if r.returncode:
        sys.exit(r.stdout + r.stderr)
    return r.stdout


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('fichier'); ap.add_argument('--serveur', default='https://docs.getgrist.com'); ap.add_argument('--espace')
    ap.add_argument('--nom'); ap.add_argument('--sans-donnees', action='store_true'); ap.add_argument('--controle', action='store_true')
    ap.add_argument('--sortie'); ap.add_argument('--supprimer', action='store_true'); ap.add_argument('--cafile')
    a = ap.parse_args()
    chemin = pathlib.Path(a.fichier); base = json.loads(chemin.read_text(encoding='utf-8'))
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        r = script('valider_schema.py', [chemin, '--plan', tmp / 'plan.json'])
        err = controler(base, chemin.parent)
        print(r.splitlines()[0])
        if err:
            print('\n'.join('ERREUR  ' + e for e in err)); return 1
        if a.controle:
            print('Fichier correct : tables, guichet, widgets et données fictives se répondent.'); return 0
        cle = os.environ.get('GRIST_API_KEY', '')
        if not cle or not a.espace:
            print('Il faut la variable GRIST_API_KEY et --espace (numéro de l\'espace de travail). Sans clé : importer le fichier .grist fourni, ou --controle.'); return 1

        # --- données : dates en secondes, pièces jointes mises de côté
        jour, types, jointes, donnees = dt.date.today(), {t['id']: {c['id']: c['type'] for c in t['colonnes']} for t in base['tables']}, [], {}
        listes = {t['id'] for t in base['tables'] if t.get('role') == 'referentiel'}
        for t, lignes in base.get('donnees_fictives', {}).items():
            if a.sans_donnees and t not in listes:
                continue
            donnees[t] = []
            for i, l in enumerate(lignes, 1):
                f = {}
                for c, v in l.items():
                    if v in ('', None):
                        continue
                    if types[t][c] == 'Attachments':
                        jointes.append((t, i, c, chemin.parent / v[8:]))
                    else:
                        f[c] = en_date(v, jour) if types[t][c] in ('Date', 'DateTime') else v
                donnees[t].append(f)
        vides = {t: [dict.fromkeys(sorted({c for l in ls for c in l})) | l for l in ls] for t, ls in donnees.items()}
        (tmp / 'donnees.json').write_text(json.dumps(vides, ensure_ascii=False), encoding='utf-8')
        args = [tmp / 'plan.json', '--serveur', a.serveur, '--espace', a.espace, '--nom', a.nom or base['base'], '--donnees', tmp / 'donnees.json'] + (['--cafile', a.cafile] if a.cafile else [])
        s = script('creer_base_grist.py', args, cle)
        if '⚠' in s:
            sys.exit(s)
    doc = re.search(r'document : (\w+)', s).group(1)
    g = Grist(a.serveur, cle, False, a.cafile)
    appliquer = lambda actions: g.appel('POST', f'/docs/{doc}/apply', actions)['retValues']
    meta = lambda t: g.appel('GET', f'/docs/{doc}/tables/{t}/records')['records']
    print(f'  {len(base["tables"])} tables créées dans le document {doc}')
    if jointes:
        appliquer([['UpdateRecord', t, i, {c: ['L', televerser(g, doc, f)]}] for t, i, c, f in jointes])

    # --- tables techniques du guichet (mémoire des imports), sans page au menu
    textes = json.dumps(base.get('widgets', []))
    tech = [t for t in TECHNIQUES if f'"table": "{t}"' in textes]
    for t in tech:
        appliquer([['AddTable', t, [{'id': c, 'type': ty, 'isFormula': False} for c, ty in TECHNIQUES[t]]]])
    tabs = {r['fields']['tableId']: r for r in meta('_grist_Tables')}
    if tech:
        appliquer([['RemoveView', tabs[t]['fields']['primaryViewId']] for t in tech])

    # --- pages des widgets
    ordre = []
    def ajouter_page(nom, table, html, acces):
        r = appliquer([['CreateViewSection', tabs[table]['id'], 0, 'custom', None, None]])[0]
        appliquer([['UpdateRecord', '_grist_Views_section', r['sectionRef'], {'parentKey': 'creator', 'title': nom.split(' ', 1)[-1], 'options': json.dumps({'customView': json.dumps({'access': acces}), 'html': html}, ensure_ascii=False)}],
                   ['UpdateRecord', '_grist_Views', r['viewRef'], {'name': nom}]])
        return r['viewRef']
    for w in base.get('widgets', []):
        ordre.append((ajouter_page((w.get('icone') or ICONES[w['modele']]) + ' ' + w['page'], w['table'], code_widget(w['modele'], w.get('config'), chemin.parent), 'read table' if w['modele'] == 'carte-etiquettes.html' else 'full'), 0))
        print(f'  page « {w["page"]} »')

    # --- pages des tables : nom clair, largeur des colonnes, rangement
    premier = base.get('menu', {}).get('premier', []); par_id = {t['id']: t for t in base['tables']}
    appliquer([['UpdateRecord', '_grist_Views', tabs[t]['fields']['primaryViewId'], {'name': f'{ICONES[par_id[t].get("role", "objet")]} {par_id[t]["libelle"]}'}] for t in par_id])
    colonnes = {r['id']: r['fields'] for r in meta('_grist_Tables_column')}
    largeur = lambda c: 280 if c['colId'] in ('Libelle', 'Objet', 'Description', 'Nom', 'Intitule', 'Designation') else max(110, min(230, 9 * len(c['label'] or '') + 34)) if c['type'] in ('Date', 'Numeric', 'Int', 'Bool') else 170
    fiches = {r['fields']['recordCardViewSectionRef'] for r in meta('_grist_Tables')}         # Grist refuse qu'on touche à ces fiches
    champs = [r for r in meta('_grist_Views_section_field') if r['fields']['colRef'] in colonnes and r['fields']['parentId'] not in fiches]
    appliquer([['BulkUpdateRecord', '_grist_Views_section_field', [r['id'] for r in champs], {'width': [largeur(colonnes[r['fields']['colRef']]) for r in champs]}]])
    ordre += [(tabs[t]['fields']['primaryViewId'], 0) for t in premier]
    rangees = [t for t in base['tables'] if t['id'] not in premier]
    if rangees:
        ordre.append((ajouter_page('📂 Pour aller plus loin', rangees[0]['id'], page_plus_loin(base, rangees), 'none'), 0))
        ordre += [(tabs[t['id']]['fields']['primaryViewId'], 1) for t in rangees]
    pages = {r['fields']['viewRef']: r['id'] for r in meta('_grist_Pages')}
    appliquer([['BulkUpdateRecord', '_grist_Pages', [pages[v] for v, _ in ordre], {'pagePos': [i + 1 for i in range(len(ordre))], 'indentation': [n for _, n in ordre]}],
               ['UpdateRecord', '_grist_DocInfo', 1, {'documentSettings': json.dumps({'locale': 'fr-FR', 'currency': 'EUR', 'engine': 'python3'})}]])

    # --- contrôle : aucune formule en erreur, chaque référence affiche un nom et non un numéro
    fautes = [f'{t}.{c["id"]} : affiche un numéro au lieu d\'un nom' for t in par_id for c in g.appel('GET', f'/docs/{doc}/tables/{t}/columns')['columns']
              if c['fields']['type'].startswith('Ref') and not c['fields'].get('displayCol')]
    for t in par_id:
        for r in g.appel('GET', f'/docs/{doc}/tables/{t}/records')['records']:
            fautes += [f'{t} ligne {r["id"]}, {c} : {e}' for c, e in (r.get('errors') or {}).items()]
    if fautes:
        print('\n'.join('ERREUR  ' + f for f in fautes[:20])); return 1
    print('  aucune formule en erreur')
    if a.sortie:
        req = urllib.request.Request(f'{g.base}/docs/{doc}/download?nohistory=true', headers={'Authorization': f'Bearer {cle}'})
        with urllib.request.urlopen(req, timeout=120, context=g.ctx) as r:
            pathlib.Path(a.sortie).write_bytes(r.read())
        print(f'  téléchargé sans historique : {a.sortie}')
    if a.supprimer:
        g.appel('DELETE', f'/docs/{doc}'); print('  document retiré du serveur')
    else:
        print(f'Terminé : {a.serveur.rstrip("/")}/doc/{doc}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
