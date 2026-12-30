#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Assemble les cinq grands écrans de la base « Subventions » à partir des sources.

  python3 bases/subventions/assembler.py                             écrit les écrans dans la skill
  python3 bases/subventions/assembler.py --controle                  dit si un écran n'est plus à jour, sans rien écrire
  python3 bases/subventions/assembler.py --territoire territoire.js --sortie mes-ecrans
                                                                     les mêmes, avec le fond de carte de sa collectivité

Chaque écran est un seul fichier HTML : rien à installer, rien à aller chercher ailleurs. On modifie « sources », jamais les écrans assemblés.
Bibliothèque standard Python uniquement (3.9+). Aucun appel réseau.
"""
import argparse
import json
import pathlib
import re
import sys

ICI = pathlib.Path(__file__).resolve().parent
SOURCES = ICI / 'sources'
SKILL = next(p for p in (ICI.parents[1] / 'construire-base-grist', ICI.parent) if (p / 'scripts/preparer_territoire.py').exists())     # dans le dépôt, ou dans la skill de la base
SORTIE = SKILL / 'assets/bases-types/subventions'
DEBUT, FIN = '/* TERRITOIRE:DEBUT */', '/* TERRITOIRE:FIN */'
# Un écran : sa feuille de style et ses morceaux, dans l'ordre. « regles.js » est commun à tous : une règle n'est écrite qu'une fois.
ECRANS = {
    'guichet': ('guichet.css', ['regles', 'pictos', 'commun', 'lecture', 'documents', 'etats', 'annuelles', 'guichet']),
    'seance': ('seance.css', ['regles', 'pictos', 'commun', 'fond', 'seance']),
    'cartes': ('observatoire.css', ['regles', 'pictos', 'commun', 'stats', 'fond', 'cartes']),
    'statistiques': ('observatoire.css', ['regles', 'pictos', 'commun', 'stats', 'statistiques']),
    'evaluation': ('observatoire.css', ['regles', 'pictos', 'commun', 'stats', 'documents', 'fiches', 'evaluation']),
}


def fond_exemple():
    """Le territoire inventé de la démonstration, fabriqué par le script de la skill."""
    sys.path.insert(0, str(SKILL / 'scripts'))
    import preparer_territoire as p
    return p.bloc(p.construire(*p.exemple()))


def alleger(territoire):
    """Ne garde que ce que ces écrans dessinent : les noms, les rattachements, les contours."""
    T = json.loads(re.search(r'const TERRITOIRE = (.*?);?\s*' + re.escape(FIN), territoire, re.S)[1])
    T = {k: T[k] for k in ('nom', 'source', 'communes', 'groupes', 'contours') if k in T}
    return f'{DEBUT}\nconst TERRITOIRE = {json.dumps(T, ensure_ascii=False, separators=(",", ":"))};\n{FIN}'


def lire(nom):
    # la ligne « module.exports » ne sert qu'aux essais, dans Node
    return re.sub(r"if \(typeof module !== 'undefined'\) module\.exports = \w+;\n?", '', (SOURCES / nom).read_text(encoding='utf-8'))


def assembler(nom, territoire):
    css, morceaux = ECRANS[nom]
    js = '\n'.join(lire(m + '.js') for m in morceaux)
    if DEBUT in js:
        js = js[:js.index(DEBUT)] + territoire.strip() + js[js.index(FIN) + len(FIN):]
    page = lire(nom + '.html')
    for repere, contenu in (('/*CSS*/', lire(css)), ('/*JS*/', re.sub(r'</(script)', r'<\\/\1', js, flags=re.I))):
        avant, apres = page.split(repere)
        page = avant + contenu.strip() + apres
    return page


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--territoire', help='fichier .js écrit par preparer_territoire.py (défaut : le territoire inventé)')
    ap.add_argument('--sortie', default=str(SORTIE), help='dossier où écrire les écrans')
    ap.add_argument('--controle', action='store_true', help='vérifier sans écrire')
    a = ap.parse_args()
    territoire = pathlib.Path(a.territoire).read_text(encoding='utf-8') if a.territoire else fond_exemple()
    if DEBUT not in territoire or FIN not in territoire:
        sys.exit(f'{a.territoire} : ce fichier ne contient pas de bloc TERRITOIRE. Le fabriquer avec preparer_territoire.py --sortie.')
    territoire = alleger(territoire)
    dossier, perimes = pathlib.Path(a.sortie), []
    for nom in ECRANS:
        page, f = assembler(nom, territoire), dossier / (nom + '.html')
        if a.controle:
            perimes += [] if f.exists() and f.read_text(encoding='utf-8') == page else [nom]
            continue
        dossier.mkdir(parents=True, exist_ok=True)
        f.write_text(page, encoding='utf-8')
        print(f'{f.name} : {len(page.encode()) // 1024} Ko')
    if perimes:
        sys.exit('Écrans à refaire : ' + ', '.join(perimes) + '. Lancer « python3 bases/subventions/assembler.py ».')
    if a.controle:
        print('Les cinq écrans sont à jour.')


if __name__ == '__main__':
    main()
