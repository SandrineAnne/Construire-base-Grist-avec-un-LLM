# SPDX-License-Identifier: EUPL-1.2
"""Analyse la STRUCTURE de fichiers Excel à remplacer, sans leurs données, et propose un brouillon de schéma.

Usage :
  python3 analyser_structure.py structure.txt [--noms noms_fichiers.txt] [--schema brouillon.json]
  (ou le texte sur l'entrée standard : python3 analyser_structure.py - < structure.txt)

structure.txt : la ligne des en-têtes copiée depuis Excel, ou la liste des rubriques d'un formulaire
(une par ligne, « Libellé : » accepté) (colonnes séparées par des tabulations,
des points-virgules ou des virgules). Plusieurs fichiers : un bloc par fichier, séparés par une
ligne vide, avec si possible le nom du fichier sur la première ligne du bloc, suivi de « : ».
Exemple :
    maintenance_College-A_2024.xlsx :
    Équipement	Type	Mainteneur	Date contrôle	Résultat	Observations

    inventaire.xlsx :
    Site;Équipement;Type;Contrôle 2024;Contrôle 2025;Contrôle 2026
Une ou deux lignes d'exemple (fictives ou anonymisées) peuvent suivre l'en-tête : elles affinent
les types devinés.

noms_fichiers.txt : la liste des noms de fichiers (une capture du dossier recopiée, ou `dir /b`,
`ls`). Le script y repère ce qui varie (année, site, prestataire…) : ces morceaux deviennent des
colonnes, au lieu d'un fichier par valeur.

Le script devine les types d'après les noms de colonnes (et les exemples s'il y en a), repère les
colonnes répétées (« Contrôle 2024 », « Contrôle 2025 ») à transformer en table d'événements,
les colonnes qui renvoient sans doute à une autre table (site, prestataire, agent…) et les fichiers
de même structure à fusionner. Avec --schema, il écrit un BROUILLON de schéma au format de
valider_schema.py : un point de départ à discuter avec l'utilisateur, pas une décision.
"""
import argparse
import json
import pathlib
import re
import sys
import unicodedata
from collections import Counter, defaultdict, OrderedDict


def norm(t) -> str:
    t = unicodedata.normalize('NFD', str(t or '')).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', ' ', t).strip()


def ident(t, majuscule=False) -> str:
    """Identifiant Grist : lettres, chiffres, _ ; sans accent."""
    base = unicodedata.normalize('NFD', str(t)).encode('ascii', 'ignore').decode()
    base = re.sub(r'[^A-Za-z0-9]+', '_', base).strip('_') or 'Colonne'
    if not base[0].isalpha():
        base = 'C_' + base
    return base[0].upper() + base[1:] if majuscule else base[0].upper() + base[1:]


# Mots du nom de colonne -> type ou rôle probable
REGLES = [
    (r'\b(date|jour|echeance|deadline|depuis le|jusqu au|naissance)\b', 'Date'),
    (r'\b(nb|nombre|qte|quantite|montant|cout|prix|total|ht|ttc|euros?|surface|m2|age|duree|heures?|km|pourcentage|taux)\b', 'Numeric'),
    (r'\b(oui non|fait|recu|valide|actif|present|conforme)\b\s*\??$', 'Bool'),
    (r'\b(type|statut|etat|categorie|resultat|famille|nature|niveau|gravite|priorite|lot|avis|motif)\b', 'Choice'),
    (r'\b(photo|photos|pj|piece jointe|pieces jointes|document|rapport pdf|fichier|scan)\b', 'Attachments'),
    (r'\b(signature|visa|commentaire|observations?|description|remarques?)\b', 'Text'),
    (r'\b(latitude|longitude|lat|lon|lng)\b', 'Numeric'),
]
# Mots qui désignent une autre table (référence probable) -> nom de la table proposée
REFERENCES = OrderedDict([
    (r'\b(site|batiment|etablissement|college|ecole|local)\b', 'Sites'),
    (r'\b(mainteneur|prestataire|entreprise|fournisseur|societe|titulaire)\b', 'Prestataires'),
    (r'\b(agent|technicien|responsable|referent|gestionnaire|intervenant)\b', 'Personnes'),
    (r'\b(commune|ville)\b', 'Communes'),
    (r'\b(equipement|materiel|appareil)\b', 'Equipements'),
    (r'\b(contrat|marche)\b', 'Contrats'),
    (r'\b(client|usager|beneficiaire)\b', 'Usagers'),
])


def type_exemple(v: str):
    v = v.strip()
    if not v:
        return None
    if re.fullmatch(r'\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4}|\d{4}-\d{2}-\d{2}', v):
        return 'Date'
    if re.fullmatch(r'-?[\d\s]+([.,]\d+)?\s*(€|%)?', v):
        return 'Numeric'
    if norm(v) in ('oui', 'non', 'x', 'vrai', 'faux'):
        return 'Bool'
    return 'Text'


def deviner(nom: str, exemples: list):
    n = norm(nom)
    ref = next((t for motif, t in REFERENCES.items() if re.search(motif, n)), None)
    typ = next((t for motif, t in REGLES if re.search(motif, n)), None)
    ex = [t for t in (type_exemple(e) for e in exemples) if t]
    if ex:
        majoritaire = Counter(ex).most_common(1)[0][0]
        if typ is None or (typ in ('Choice',) and majoritaire in ('Date', 'Numeric')):
            typ = majoritaire
    return typ or 'Text', ref


def decouper(ligne: str):
    sep = max(['\t', ';', ','], key=ligne.count)
    return [c.strip() for c in ligne.split(sep)] if ligne.count(sep) else [ligne.strip()]


def lire_blocs(texte: str):
    """[(nom_fichier, en-têtes, lignes_exemples)]"""
    blocs, courant = [], []
    for l in texte.splitlines() + ['']:
        if l.strip():
            courant.append(l.rstrip('\r'))
        elif courant:
            blocs.append(courant)
            courant = []
    sortie = []
    for i, b in enumerate(blocs):
        nom = f'fichier {i + 1}'
        if re.search(r'\.(xlsx?|xlsm|csv|ods)\s*:?\s*$', b[0], re.I) or (b[0].rstrip().endswith(':') and len(decouper(b[0])) <= 1):
            nom = b[0].rstrip(' :')
            b = b[1:]
        if not b:
            continue
        if len(b) >= 2 and not any('\t' in l or ';' in l for l in b) and all(len(l) <= 80 and l.count(',') <= 1 for l in b):
            # liste verticale de rubriques (formulaire, fiche) : une rubrique par ligne
            entetes = [re.sub(r'\s*(:|\.{3,}|_{3,}|…+).*$', '', l).strip(' -•*') for l in b]
            sortie.append((nom, [e for e in entetes if e], []))
            continue
        entetes = [c for c in decouper(b[0]) if c]
        exemples = [decouper(l) for l in b[1:3]]
        sortie.append((nom, entetes, exemples))
    return sortie


def groupes_repetes(colonnes):
    g = defaultdict(list)
    for c in colonnes:
        m = re.match(r'^(.*?)[\s_-]*((?:19|20)\d{2}|n?\s?\d{1,2})$', norm(c))
        if m and m.group(1):
            g[m.group(1)].append(c)
    return {k: v for k, v in g.items() if len(v) >= 2}


def dimensions_noms(noms):
    """Ce qui varie dans les noms de fichiers : années, et morceaux qui changent d'un fichier à l'autre."""
    if not noms:
        return []
    morceaux = [re.split(r'[\s_.]+', re.sub(r'\.(xlsx?|xlsm|csv|ods)$', '', n, flags=re.I)) for n in noms]   # le tiret reste dans le morceau (« College-A »)
    dims = []
    if sum(bool(re.search(r'(19|20)\d{2}', n)) for n in noms) >= max(2, len(noms) // 2):
        dims.append(('Annee', 'Année', sorted({m for n in noms for m in re.findall(r'(?:19|20)\d{2}', n)})))
    longueur = Counter(len(m) for m in morceaux).most_common(1)[0][0]
    alignes = [m for m in morceaux if len(m) == longueur]
    for pos in range(longueur):
        valeurs = {m[pos] for m in alignes}
        if 1 < len(valeurs) < len(alignes) + 1 and not all(re.fullmatch(r'(19|20)\d{2}', v) for v in valeurs):
            if len(valeurs) <= max(30, len(alignes)):
                lettre = 'ABCDEFGHIJ'[min(pos, 9)]
                dims.append((f'Partie_{lettre}', f'Partie {lettre} du nom de fichier (site, prestataire… ?)', sorted(valeurs)[:12]))
    return dims


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('structure', help='fichier texte, ou - pour l\'entrée standard')
    ap.add_argument('--noms', help='liste des noms de fichiers (une par ligne)')
    ap.add_argument('--schema', help='écrire un brouillon de schéma (format valider_schema.py)')
    a = ap.parse_args()
    texte = sys.stdin.read() if a.structure == '-' else pathlib.Path(a.structure).read_text(encoding='utf-8-sig')
    blocs = lire_blocs(texte)
    noms = [l.strip() for l in pathlib.Path(a.noms).read_text(encoding='utf-8-sig').splitlines() if l.strip()] if a.noms else []
    if not blocs:
        print('Aucune ligne d\'en-tête trouvée.')
        return 1

    structures = defaultdict(list)
    analyses = []
    for nom, entetes, exemples in blocs:
        cols = []
        for k, c in enumerate(entetes):
            ex = [e[k] for e in exemples if k < len(e)]
            typ, ref = deviner(c, ex)
            cols.append({'nom': c, 'type': typ, 'ref': ref})
        rep = groupes_repetes(entetes)
        analyses.append((nom, cols, rep))
        structures[tuple(norm(c) for c in entetes)].append(nom)

    for nom, cols, rep in analyses:
        print(f'\n== {nom} : {len(cols)} colonnes')
        for c in cols:
            extra = f'  → référence probable vers une table « {c["ref"]} »' if c['ref'] else ''
            print(f'   - {c["nom"][:40]:<40} {c["type"]:<11}{extra}')
        for racine, liste in rep.items():
            print(f'   ⚠ colonnes répétées « {racine} » ({len(liste)}) : en faire une table d\'événements (une ligne par occurrence)')
    print('\n== Synthèse')
    for groupe in [v for v in structures.values() if len(v) > 1]:
        print(f'   ⚠ {len(groupe)} fichiers de même structure, à fusionner en une seule table : {", ".join(groupe[:6])}{"…" if len(groupe) > 6 else ""}')
    dims = dimensions_noms(noms)
    for cid, lib, valeurs in dims:
        print(f'   Dans les noms de fichiers, « {lib} » varie ({", ".join(valeurs[:8])}{"…" if len(valeurs) > 8 else ""}) : en faire une colonne.')
    refs = Counter(c['ref'] for _, cols, _ in analyses for c in cols if c['ref'])
    if refs:
        print('   Tables de référence probables : ' + ', '.join(f'{t} ({n} colonne(s))' for t, n in refs.most_common()))

    if a.schema:
        tables, deja = OrderedDict(), set()
        for t in refs:  # référentiels / objets devinés
            tables[t] = {'id': t, 'role': 'objet' if t in ('Sites', 'Equipements') else 'referentiel', 'libelle': t,
                         'colonnes': [{'id': 'Nom', 'libelle': 'Nom', 'type': 'Text', 'cle': True}]}
        vus = set()
        for nom, cols, rep in analyses:
            sig = tuple(norm(c['nom']) for c in cols)
            if sig in vus:
                continue
            vus.add(sig)
            tid = ident(re.sub(r'\.(xlsx?|xlsm|csv|ods)$', '', re.split(r'[_\-\s]', nom)[0], flags=re.I) if not nom.startswith('fichier ') else 'Table_' + str(len(tables) + 1), True)
            while tid in tables:
                tid += '_2'
            repetees = {c for liste in rep.values() for c in liste}
            colonnes, cle_mise = [], False
            for c in cols:
                if c['nom'] in repetees:
                    continue
                cid = ident(c['nom'])
                if c['ref'] and c['ref'] != tid:
                    col = {'id': cid, 'libelle': c['nom'], 'type': 'Ref:' + c['ref']}
                else:
                    col = {'id': cid, 'libelle': c['nom'], 'type': c['type']}
                    if c['type'] == 'Choice':
                        col['choix'] = ['À préciser']
                    if not cle_mise and c['type'] == 'Text':
                        col['cle'] = True
                        cle_mise = True
                if cid in {x['id'] for x in colonnes}:
                    col['id'] = cid + '_2'
                colonnes.append(col)
            prefixes = {re.split(r'[\s_.]+', n)[0].lower() for n in noms}
            concerne = any(re.split(r'[\s_.]+', x)[0].lower() in prefixes for x in structures[sig])
            for cid, lib, valeurs in (dims if concerne else []):
                colonnes.append({'id': cid, 'libelle': lib, 'type': 'Choice', 'choix': valeurs[:20] or ['À préciser']})
            if not colonnes:
                colonnes = [{'id': 'Nom', 'type': 'Text', 'cle': True}]
            if not any(c.get('cle') for c in colonnes):
                colonnes[0]['cle'] = True
            tables[tid] = {'id': tid, 'role': 'objet', 'libelle': nom, 'colonnes': colonnes}
            for racine, liste in rep.items():
                eid = ident(racine, True) + '_evenements'
                tables[eid] = {'id': eid, 'role': 'evenement', 'libelle': f'{racine} (une ligne par occurrence)', 'colonnes': [
                    {'id': tid[:-1] if tid.endswith('s') else tid, 'type': 'Ref:' + tid, 'cle': True},
                    {'id': 'Date', 'type': 'Date'},
                    {'id': 'Valeur', 'libelle': f'{racine} (ancienne valeur de colonne)', 'type': 'Text'}]}
        schema = {'base': 'Brouillon à discuter', 'tables': list(tables.values()), 'pages': []}
        pathlib.Path(a.schema).write_text(json.dumps(schema, ensure_ascii=False, indent=1), encoding='utf-8')
        print(f'\nBrouillon de schéma : {a.schema} (à contrôler avec valider_schema.py, puis à discuter)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
