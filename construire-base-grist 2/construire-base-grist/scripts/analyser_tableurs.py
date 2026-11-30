# SPDX-License-Identifier: EUPL-1.2
"""Analyse des tableurs existants (xlsx, xlsm, csv) pour préparer le modèle d'une base Grist.

Usage :
  python3 analyser_tableurs.py <fichier ou dossier> [...] [--sans-exemples] [--json rapport.json]

Pour chaque feuille : ligne d'en-tête détectée, nombre de lignes, et pour chaque colonne son type
probable, son taux de remplissage, son nombre de valeurs distinctes, et si elle ressemble à une
clé (identifiant unique), à une liste de choix ou à une référence vers une autre table.
Ensuite, sur l'ensemble des fichiers :
- les fichiers de MÊME STRUCTURE (mêmes colonnes) : à fusionner en une seule table, avec une
  colonne qui garde ce qui les distinguait (année, site, mainteneur… souvent dans le nom du fichier) ;
- les GROUPES DE COLONNES RÉPÉTÉES (« Contrôle 2024 », « Contrôle 2025 »…) : à transformer en
  table d'événements (une ligne par occurrence) ;
- les colonnes PARTAGÉES entre fichiers : candidates aux liens entre tables.

Données réelles : lancer le script sur le poste, avec --sans-exemples pour n'afficher aucune
valeur, et ne transmettre que le rapport. Nécessite : openpyxl (pip install openpyxl).
"""
import argparse
import csv
import datetime as dt
import json
import pathlib
import re
import sys
import unicodedata
from collections import Counter, defaultdict

EXTENSIONS = {'.xlsx', '.xlsm', '.csv'}


def norm(t) -> str:
    t = unicodedata.normalize('NFD', str(t or '')).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', ' ', t).strip()


def lire_feuilles(chemin: pathlib.Path):
    """Renvoie [(nom_feuille, lignes)] ; chaque ligne est une liste de valeurs."""
    if chemin.suffix.lower() == '.csv':
        brut = chemin.read_bytes()
        for enc in ('utf-8-sig', 'cp1252', 'latin-1'):
            try:
                texte = brut.decode(enc)
                break
            except UnicodeDecodeError:
                continue
        echantillon = texte[:5000]
        sep = max([';', ',', '\t', '|'], key=echantillon.count)
        lignes = list(csv.reader(texte.splitlines(), delimiter=sep))
        return [('csv', lignes, lignes)]
    import openpyxl
    classeur = openpyxl.load_workbook(chemin, read_only=True, data_only=True)
    brut = openpyxl.load_workbook(chemin, read_only=True, data_only=False)   # même classeur, formules visibles
    feuilles = []
    for ws, wf in zip(classeur.worksheets, brut.worksheets):
        feuilles.append((ws.title, [list(r) for r in ws.iter_rows(values_only=True)], [list(r) for r in wf.iter_rows(values_only=True)]))
    return feuilles


def ligne_entete(lignes) -> int:
    """Première ligne dont au moins la moitié des cellules non vides sont du texte non numérique, suivie de données."""
    for i, l in enumerate(lignes[:30]):
        cells = [c for c in l if c not in (None, '')]
        if len(cells) >= 2 and sum(isinstance(c, str) and not re.fullmatch(r'[\d\s.,/-]+', c) for c in cells) >= 0.5 * len(cells):
            if any(any(c not in (None, '') for c in r) for r in lignes[i + 1:i + 6]):
                return i
    return 0


def type_valeur(v):
    if v is None or (isinstance(v, str) and not v.strip()):
        return None
    if isinstance(v, bool):
        return 'Bool'
    if isinstance(v, (dt.datetime, dt.date)):
        return 'Date'
    if isinstance(v, int):
        return 'Int'
    if isinstance(v, float):
        return 'Int' if v.is_integer() else 'Numeric'
    s = str(v).strip()
    if s.lower() in ('oui', 'non', 'vrai', 'faux', 'true', 'false'):
        return 'Bool'
    if re.fullmatch(r'\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4}', s) or re.fullmatch(r'\d{4}-\d{2}-\d{2}', s):
        return 'Date'
    if re.fullmatch(r'-?\d+', s):
        return 'Int'
    if re.fullmatch(r'-?\d+[.,]\d+', s.replace(' ', '')):
        return 'Numeric'
    return 'Text'


def analyser_colonne(nom, valeurs, sans_exemples, formules=None):
    remplies = [v for v in valeurs if type_valeur(v) is not None]
    types = Counter(type_valeur(v) for v in remplies)
    principal = types.most_common(1)[0][0] if types else 'Text'
    if remplies and all(str(v).strip().lower() == 'x' for v in remplies):
        principal = 'Bool'   # colonne de croix : case à cocher
    if principal == 'Int' and types.get('Numeric'):
        principal = 'Numeric'
    textes = [str(v).strip() for v in remplies]
    distinctes = Counter(textes)
    n, d = len(remplies), len(distinctes)
    taux = round(100 * n / len(valeurs)) if valeurs else 0
    roles = []
    if n and d == n and taux == 100 and principal in ('Text', 'Int'):
        roles.append('clé possible (valeurs uniques)')
    if principal == 'Text' and 1 < d <= 15 and n >= 2 * d:
        roles.append(f'liste de choix possible ({d} valeurs)')
    if principal == 'Text' and d > 15 and n > d * 1.5:
        roles.append('référence possible vers une autre table (valeurs répétées nombreuses)')
    if re.search(r'\b(date|le|du|jour)\b', norm(nom)) and principal != 'Date':
        roles.append('dates mal saisies ? (nom de colonne évoquant une date)')
    formules = [f for f in (formules or []) if isinstance(f, str) and f.startswith('=')]
    if formules:
        roles.insert(0, f'colonne calculée par une formule Excel ({formules[0][:40]}) → formule Grist')
    info = {'colonne': str(nom), 'type': principal, 'remplissage_pct': taux, 'distinctes': d, 'roles': roles}
    if not sans_exemples:
        info['exemples'] = [t[:40] for t, _ in distinctes.most_common(3)]
    return info


def groupes_repetes(colonnes):
    """Colonnes de même racine suivie d'une année ou d'un numéro : « Contrôle 2024 », « Contrôle 2025 »."""
    groupes = defaultdict(list)
    for c in colonnes:
        m = re.match(r'^(.*?)[\s_-]*((?:19|20)\d{2}|\d{1,2})$', norm(c))
        if m and m.group(1):
            groupes[m.group(1)].append(c)
    return {k: v for k, v in groupes.items() if len(v) >= 2}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('chemins', nargs='+')
    ap.add_argument('--sans-exemples', action='store_true', help="n'affiche aucune valeur des fichiers")
    ap.add_argument('--json')
    a = ap.parse_args()

    fichiers = []
    for c in a.chemins:
        p = pathlib.Path(c)
        fichiers += sorted(f for f in (p.rglob('*') if p.is_dir() else [p]) if f.suffix.lower() in EXTENSIONS and not f.name.startswith('~$'))
    if not fichiers:
        print('Aucun fichier xlsx, xlsm ou csv trouvé.')
        return 1

    rapport, structures, colonnes_par_fichier = [], defaultdict(list), {}
    for f in fichiers:
        try:
            feuilles = lire_feuilles(f)
        except Exception as e:  # fichier protégé, abîmé…
            print(f'! {f.name} : lecture impossible ({e})')
            continue
        for nom_feuille, lignes, formules in feuilles:
            gardees = [n for n, l in enumerate(formules) if any(c not in (None, '') for c in l)]
            numeros = [n + 1 for n in gardees]   # numéros de ligne d'origine
            lignes = [lignes[n] if n < len(lignes) else formules[n] for n in gardees]
            formules = [formules[n] for n in gardees]
            if len(lignes) < 2:
                continue
            grille = any(sum(1 for c in l if norm(c) in ('m', 'a')) >= 10 or sum(1 for c in l if isinstance(c, (int, float)) and 1 <= c <= 31) >= 20 for l in lignes[:30])
            if grille:
                print(f"\n== {f.name} [{nom_feuille}] : GRILLE CALENDRIER probable (jours en colonnes, éventuellement matin / après-midi).")
                print("   → Ne pas l'analyser comme un tableau : une ligne par personne et par jour dans la base (table d'événements).")
                print("   → Pour la reprise des données : scripts/convertir_grille.py (d'abord avec --diagnostic).")
                continue
            i = ligne_entete(lignes)
            entete = [str(c).strip() if c not in (None, '') else f'(colonne {k + 1})' for k, c in enumerate(lignes[i])]
            donnees = lignes[i + 1:]
            donnees_f = formules[i + 1:]
            cols = []
            for k, nom in enumerate(entete):
                vals = [l[k] if k < len(l) else None for l in donnees]
                fvals = [l[k] if k < len(l) else None for l in donnees_f]
                if all(type_valeur(v) is None for v in vals) and all(type_valeur(v) is None for v in fvals) and nom.startswith('(colonne'):
                    continue
                cols.append(analyser_colonne(nom, vals, a.sans_exemples, fvals))
            cle = f'{f.name} [{nom_feuille}]'
            rapport.append({'fichier': f.name, 'feuille': nom_feuille, 'ligne_entete': numeros[i], 'lignes': len(donnees),
                            'colonnes': cols, 'colonnes_repetees': groupes_repetes([c['colonne'] for c in cols])})
            signature = tuple(sorted(norm(c['colonne']) for c in cols))
            structures[signature].append(cle)
            colonnes_par_fichier[cle] = {norm(c['colonne']) for c in cols}

    for r in rapport:
        print(f"\n== {r['fichier']} [{r['feuille']}] : {r['lignes']} lignes (en-tête ligne {r['ligne_entete']})")
        for c in r['colonnes']:
            ex = f"  ex. {', '.join(c['exemples'])}" if c.get('exemples') else ''
            roles = f"  → {' ; '.join(c['roles'])}" if c['roles'] else ''
            print(f"   - {c['colonne'][:40]:<40} {c['type']:<8} {c['remplissage_pct']:>3} % rempli, {c['distinctes']} distinctes{roles}{ex}")
        for racine, cols in r['colonnes_repetees'].items():
            print(f"   ⚠ colonnes répétées « {racine} » ({len(cols)}) : en faire une table d'événements (une ligne par occurrence)")

    print('\n== Synthèse')
    memes = [v for v in structures.values() if len(v) > 1]
    for groupe in memes:
        print(f'   ⚠ {len(groupe)} feuilles de même structure, à fusionner en une seule table (garder dans une colonne ce qui les distingue : année, site…) :')
        for g in groupe[:10]:
            print(f'       {g}')
        if len(groupe) > 10:
            print(f'       … et {len(groupe) - 10} autres')
    # Une feuille représentante par structure, puis les colonnes communes à plusieurs structures différentes
    representantes = [v[0] for v in structures.values()]
    compte = Counter(c for r in representantes for c in colonnes_par_fichier[r])
    partagees = [c for c, n in compte.most_common() if n >= 2]
    if partagees:
        print('   Colonnes présentes dans plusieurs feuilles (liens possibles entre tables) : ' + ', '.join(partagees[:15]))
    if not memes and not partagees:
        print('   Pas de feuilles de même structure ni de colonnes partagées détectées.')
    if a.json:
        pathlib.Path(a.json).write_text(json.dumps({'feuilles': rapport, 'memes_structures': memes, 'colonnes_partagees': partagees}, ensure_ascii=False, indent=1), encoding='utf-8')
        print(f'\nRapport JSON : {a.json}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
