# SPDX-License-Identifier: EUPL-1.2
"""Le lanceur à double-cliquer, sur un vrai Windows (sauté ailleurs ; tâche « windows » de l'intégration continue).
On répond au menu comme un agent : fichiers glissés dans la fenêtre (chemin entre guillemets), dossier dont le nom contient
des espaces et des accents. Aucune option qui demande une clé ou le réseau."""
import pathlib
import re
import shutil
import sys
import threading
import time

import pytest

from test_reprise import modele_maintenance

pytestmark = pytest.mark.skipif(sys.platform != 'win32', reason='test réservé à Windows')
SKILL = pathlib.Path(__file__).resolve().parent.parent / 'construire-base-grist'


def lancer(dossier, *reponses):
    """Une vraie console (ConPTY) : chaque réponse est tapée quand le lanceur attend, comme par un agent ; finit par 0 (Quitter).
    Un fichier redirigé ne conviendrait pas : cmd lit mal les accents hors d'une console."""
    winpty = pytest.importorskip('winpty')
    p = winpty.PtyProcess.spawn(['cmd', '/c', str(dossier / 'lanceurs' / 'assistant-donnees.bat')], dimensions=(200, 400))
    lu = []

    def lire():
        try:
            while True:
                lu.append(p.read(4096))
        except (EOFError, OSError):
            pass
    threading.Thread(target=lire, daemon=True).start()
    ecran = lambda: re.sub(r'\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(\x07|\x1b\\)', '', ''.join(lu))
    for r in [*map(str, reponses), '0']:
        stable, avant = 0, None
        for _ in range(600):                                                    # 60 s au plus par réponse
            time.sleep(0.1); t = ecran()
            stable = stable + 1 if t == avant else 0; avant = t
            if stable >= 8 and t.rstrip().endswith((':', '?', '(oui/non)')):
                break
        else:
            p.terminate(force=True); pytest.fail('le lanceur n’attend pas de réponse : ' + ecran()[-3000:])
        p.write(r + '\r')
    for _ in range(100):
        if not p.isalive():
            break
        time.sleep(0.1)
    else:
        p.terminate(force=True); pytest.fail('le lanceur ne se ferme pas : ' + ecran()[-3000:])
    t = ecran()
    assert 'Traceback' not in t and 'Python 3 est introuvable' not in t and 'UnicodeEncodeError' not in t and 'syntax' not in t, t
    return t


@pytest.fixture(params=['simple', 'Étude été 2026'])
def poste(tmp_path, request):
    """La skill copiée dans un dossier, une base et des données fictives à côté."""
    racine = tmp_path / request.param; racine.mkdir()
    for d in ('lanceurs', 'scripts'):
        shutil.copytree(SKILL / d, racine / 'skill' / d, ignore=shutil.ignore_patterns('__pycache__'))
    modele_maintenance(racine / 'modele.grist')
    shutil.copy(SKILL / 'assets' / 'bases-types' / 'conventions-contrats.grist', racine / 'conventions.grist')
    d = racine / 'mes données'; d.mkdir()
    (d / 'Sites.csv').write_text('Nom;Commune;Actif\nCollège du Lac (démo);Ville-Test;oui\n', encoding='utf-8')
    (d / 'Equipements.csv').write_text('Site;Repère;Famille;Mise en service;Coût;Nombre\ncollege du lac (demo);P 12;ascenseurs;12/03/2024;1 234,50 €;2\n', encoding='utf-8')
    return racine


def test_menu_et_choix_inconnu(poste):
    t = lancer(poste / 'skill', 'z')
    assert 'Assistant de reprise' in t and t.count('Choix inconnu') == 1, t


def test_preparer_controler_inspecter(poste):
    g, d = f'"{poste / "modele.grist"}"', f'"{poste / "mes données"}"'
    t = lancer(poste / 'skill', '4', g, '5', f'"{poste / "conventions.grist"}"', '7', g, d)
    assert 'RendezVous' in t, t                                                                       # option 5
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
