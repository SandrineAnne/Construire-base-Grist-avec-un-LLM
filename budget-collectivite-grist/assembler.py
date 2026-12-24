# SPDX-License-Identifier: EUPL-1.2
"""Assemble budget-collectivite-grist.skill : le SKILL.md de ce dossier et, copiés de construire-base-grist/, la base, ses écrans et les scripts utiles.
Rien n'est écrit deux fois dans le dépôt : seul le fichier .skill, à refaire après toute modification (tests/test_budget_collectivite.py le vérifie).

    python3 budget-collectivite-grist/assembler.py            écrit budget-collectivite-grist/budget-collectivite-grist.skill
"""
import io
import pathlib
import sys
import zipfile

ICI = pathlib.Path(__file__).resolve().parent
SKILL = ICI.parent / 'construire-base-grist'
SORTIE = ICI / 'budget-collectivite-grist.skill'
REPRIS = ['LICENSE', 'references/base-budget.md', 'scripts/preparer_budget.py', 'scripts/fabriquer_base.py', 'scripts/creer_base_grist.py', 'scripts/valider_schema.py',
          'assets/bases-types/budget-collectivite.json', 'assets/bases-types/budget-collectivite.grist', 'assets/bases-types/budget-collectivite/directions.html',
          'assets/bases-types/budget-collectivite/consolidation.html', 'assets/bases-types/budget-collectivite/syntheses.html',
          'assets/widgets-modeles/guichet.html', 'assets/widgets-modeles/indicateurs.html', 'assets/exemples/extraction-budget-fictive.csv']


def contenu():
    return {'SKILL.md': (ICI / 'SKILL.md').read_bytes(), **{f: (SKILL / f).read_bytes() for f in REPRIS}}


def assembler():
    b = io.BytesIO()
    with zipfile.ZipFile(b, 'w', zipfile.ZIP_DEFLATED) as z:
        for nom, octets in contenu().items():                                                 # dates fixes : même contenu, même fichier
            i = zipfile.ZipInfo('budget-collectivite-grist/' + nom, (2026, 1, 1, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; i.external_attr = 0o644 << 16
            z.writestr(i, octets)
    return b.getvalue()


if __name__ == '__main__':
    SORTIE.write_bytes(assembler()); print(f'{SORTIE.name} : {SORTIE.stat().st_size} octets, {len(REPRIS) + 1} fichiers'); sys.exit(0)
