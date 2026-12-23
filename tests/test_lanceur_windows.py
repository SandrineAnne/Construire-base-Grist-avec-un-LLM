# SPDX-License-Identifier: EUPL-1.2
"""Le lanceur à double-cliquer, sur un vrai Windows (sauté ailleurs ; tâche « windows » de l'intégration continue).
On répond au menu comme un agent : fichiers glissés dans la fenêtre (chemin entre guillemets), dossier dont le nom contient
des espaces et des accents. Aucune option qui demande une clé ou le réseau."""
import pathlib
import shutil
import subprocess
import sys

import pytest

from test_reprise import modele_maintenance

pytestmark = pytest.mark.skipif(sys.platform != 'win32', reason='test réservé à Windows')
SKILL = pathlib.Path(__file__).resolve().parent.parent / 'construire-base-grist'


def lancer(dossier, *reponses):
    """Réponses tapées une à une ; se termine toujours par 0 (Quitter)."""
    entree = dossier / 'reponses.txt'; entree.write_bytes('\r\n'.join([*map(str, reponses), '0', '']).encode('utf-8'))
    with open(entree, 'rb') as f:
        try:
            r = subprocess.run(['cmd', '/c', str(dossier / 'lanceurs' / 'assistant-donnees.bat')], stdin=f, capture_output=True, timeout=60)
        except subprocess.TimeoutExpired as e:
            pytest.fail('le lanceur ne rend pas la main : ' + (e.stdout or b'').decode('utf-8', 'replace')[:3000])
    t = (r.stdout + r.stderr).decode('utf-8', 'replace')
    assert r.returncode == 0 and 'Traceback' not in t and 'Python 3 est introuvable' not in t and 'UnicodeEncodeError' not in t, t
    return t


@pytest.fixture(params=['simple', 'Étude été 2026'])
def poste(tmp_path, request):
    """La skill copiée dans un dossier, une base et des données fictives à côté."""
    racine = tmp_path / request.param; racine.mkdir()
    for d in ('lanceurs', 'scripts'):
        shutil.copytree(SKILL / d, racine / 'skill' / d, ignore=shutil.ignore_patterns('__pycache__'))
    modele_maintenance(racine / 'modele.grist')
    d = racine / 'mes données'; d.mkdir()
    (d / 'Sites.csv').write_text('Nom;Commune;Actif\nCollège du Lac (démo);Ville-Test;oui\n', encoding='utf-8')
    (d / 'Equipements.csv').write_text('Site;Repère;Famille;Mise en service;Coût;Nombre\ncollege du lac (demo);P 12;ascenseurs;12/03/2024;1 234,50 €;2\n', encoding='utf-8')
    return racine


def test_menu_et_choix_inconnu(poste):
    t = lancer(poste / 'skill', 'z')
    assert 'Assistant de reprise' in t and 'Choix inconnu' in t


def test_preparer_controler_inspecter(poste):
    g, d = f'"{poste / "modele.grist"}"', f'"{poste / "mes données"}"'
    t = lancer(poste / 'skill', '4', g, '5', g, '7', g, d)
    assert list((poste / 'skill' / 'scripts' / 'modeles_import').glob('*.csv')), t                    # option 4
    pret = poste / 'mes données' / 'import_pret'
    assert (pret / 'rapport.md').exists() and 'Prêt à importer' in t, t                              # option 7
    assert 'Collège du Lac (démo),P 12,Ascenseurs,2024-03-12,1234.5,2' in (pret / 'Equipements.csv').read_text(encoding='utf-8-sig')
    t = lancer(poste / 'skill', '7', g, d)                                                             # second passage : décisions reprises
    assert (pret / 'correspondances-precedentes.csv').exists() and 'Prêt à importer' in t, t


def test_analyser_un_tableur(poste):
    openpyxl = pytest.importorskip('openpyxl')
    wb = openpyxl.Workbook(); wb.active.append(['Nom', 'Commune']); wb.active.append(['Site secret (démo)', 'Ville-Test']); wb.save(poste / 'suivi équipements.xlsx')
    t = lancer(poste / 'skill', '1', f'"{poste / "suivi équipements.xlsx"}"')
    assert 'Commune' in t and 'Site secret' not in t, t
