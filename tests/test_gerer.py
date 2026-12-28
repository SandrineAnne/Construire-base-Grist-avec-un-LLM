# SPDX-License-Identifier: EUPL-1.2
"""« Gérer la base » : la taille du projet décide de ce qu'on met autour, les fiches parlent à leur lecteur, un fichier rempli est repéré avant d'être lu.
Deux projets de tests/projets/ n'ont rien à voir avec une collectivité : un atelier de poterie à trois, et les lectures d'une personne seule."""
import json
import pathlib
import re
import subprocess
import sys

import pytest

RACINE = pathlib.Path(__file__).resolve().parent.parent
SKILL, PROJETS = RACINE / 'construire-base-grist', RACINE / 'tests/projets'
sys.path.insert(0, str(SKILL / 'scripts'))
import fabriquer_base as fb  # noqa: E402

BASES = sorted(p.stem for p in (SKILL / 'assets/bases-types').glob('*.json'))
SECTEUR = re.compile(r'collectivit|mairie|\bélus?\b|délibér|département|commune\b|\bagents?\b|\bDSI\b', re.I)      # rien de propre au service public dans la base d'un artisan


def lancer(script, *a):
    r = subprocess.run([sys.executable, str(SKILL / 'scripts' / script), *map(str, a)], capture_output=True, text=True, encoding='utf-8', timeout=120); return r.returncode, r.stdout + r.stderr


def texte(h):
    return re.sub(r'<[^>]+>', ' ', re.sub(r'(?s)<(style|script)\b.*?</\1>', ' ', h))


def ecrire(tmp_path, nom, **c):
    """Le projet, modifié, à côté de ses écrans."""
    import shutil
    shutil.copytree(PROJETS / nom, tmp_path / nom, dirs_exist_ok=True); b = json.loads((PROJETS / f'{nom}.json').read_text(encoding='utf-8')); b.update(c); f = tmp_path / f'{nom}.json'
    f.write_text(json.dumps({k: v for k, v in b.items() if v is not None}, ensure_ascii=False), encoding='utf-8'); return f


@pytest.mark.parametrize('nom', ['poterie', 'lectures'])
def test_un_projet_sans_rapport_avec_une_collectivite(nom, tmp_path):
    f = PROJETS / f'{nom}.json'; assert lancer('fabriquer_base.py', f, '--controle')[0] == 0
    b = fb.etendre(json.loads(f.read_text(encoding='utf-8')))
    for w in b['widgets']:
        h = fb.code_page(w, b, f.parent, nom); assert len(h.encode()) < 65536 and not SECTEUR.search(re.sub(r'https?://\S+|user\.Agent|name: ?"Agent"', '', h)), w['page']
    assert not SECTEUR.search(json.dumps(b['tables'], ensure_ascii=False))
    c, s = lancer('fiches.py', f, '--dossier', tmp_path); assert c == 0, s
    for h in tmp_path.glob('fiche-*.html'):
        assert not SECTEUR.search(texte(h.read_text(encoding='utf-8'))), h.name


def test_une_personne_seule_n_a_ni_profils_ni_gestionnaire(tmp_path):
    b = fb.etendre(json.loads((PROJETS / 'lectures.json').read_text(encoding='utf-8'))); T = {t['id'] for t in b['tables']}; assert 'Entretien' in T and not T & {'Acces', 'Evolutions'} and b['equipe'] == ['Moi']
    cles = [c['Cle'] for c in b['donnees_fictives']['Controles_base']]; assert 'gestion' not in cles and 'acces' not in cles and 'exemples' in cles                   # sinon la page resterait orange pour toujours
    c, s = lancer('fiches.py', PROJETS / 'lectures.json', '--dossier', tmp_path); assert c == 0 and [p.name for p in tmp_path.glob('*.html')] == ['fiche-utilisateur-lectures.html'], s
    assert lancer('fiches.py', PROJETS / 'lectures.json', '--pour', 'dsi', '--dossier', tmp_path)[0] == 1
    c, s = lancer('poser_droits.py', '--base', PROJETS / 'lectures.json', '--simulation'); assert c == 0 and 'aucun droit à poser' in s


def test_la_taille_et_le_menu_se_repondent(tmp_path):
    """Partager une base « seul » sans la page des droits, ou la garder pour rien : le contrôle le dit."""
    c, s = lancer('fabriquer_base.py', ecrire(tmp_path, 'lectures', taille=None), '--controle'); assert c and '« Gérer la base » manque' in s
    c, s = lancer('fabriquer_base.py', ecrire(tmp_path, 'poterie', taille='seul'), '--controle'); assert c and 'retirer la page « Gérer la base »' in s
    c, s = lancer('fabriquer_base.py', ecrire(tmp_path, 'poterie', taille='grande'), '--controle'); assert c and 'taille' in s


def test_une_petite_equipe_sait_quoi_faire_sans_informatique(tmp_path):
    c, s = lancer('fiches.py', PROJETS / 'poterie.json', '--dossier', tmp_path); g = texte((tmp_path / 'fiche-gestionnaire-poterie.html').read_text(encoding='utf-8'))
    assert c == 0 and {p.name for p in tmp_path.glob('*.html')} == {'fiche-utilisateur-poterie.html', 'fiche-gestionnaire-poterie.html'} and 'Sans service informatique' in g and 'Appeler l’informatique' not in g and 'Prix' in g


@pytest.mark.parametrize('nom', BASES)
def test_trois_fiches_pour_une_organisation(nom, tmp_path):
    f = SKILL / f'assets/bases-types/{nom}.json'; c, s = lancer('fiches.py', f, '--dossier', tmp_path, '--gestionnaire', '<img src=x onerror=alert(1)>'); assert c == 0, s
    F = {p.name.split('-')[1]: p.read_text(encoding='utf-8') for p in tmp_path.glob('fiche-*.html')}; assert set(F) == {'utilisateur', 'gestionnaire', 'dsi'} and not any('<img src=x' in h for h in F.values())
    b = fb.etendre(json.loads(f.read_text(encoding='utf-8'))); g, d = texte(F['gestionnaire']), texte(F['dsi'])
    assert all(e['geste'].replace("'", '’') in g.replace("'", '’').replace('&#x27;', '’') for e in b['entretien'] if e.get('tous_les')) and 'Appeler l’informatique' in g and 'En cas d’incident' in d and b['version'] in d
    pw = pytest.importorskip('playwright.sync_api')
    with pw.sync_playwright() as p:
        n = p.chromium.launch(); pg = n.new_page(); pages = {}
        for q in F:
            pg.goto((tmp_path / f'fiche-{q}-{nom}.html').as_uri()); pages[q] = len(re.findall(rb'/Type\s*/Page[^s]', pg.pdf(prefer_css_page_size=True)))
        n.close()
    assert pages['utilisateur'] == 1 and pages['gestionnaire'] <= 3 and pages['dsi'] <= 3, pages


def test_un_fichier_rempli_est_repere_sans_etre_lu(tmp_path):
    """Un fichier nommé « structure » peut être plein : on compte, on ne montre aucune valeur."""
    c, s = lancer('cartographier_grist.py', SKILL / 'assets/bases-types/subventions.grist', '--vide'); assert c == 3 and 'PAS VIDE' in s and 'Comme modèle' in s and '@exemple.fr' not in s, s
    import shutil, sqlite3
    v = tmp_path / 'vide.grist'; shutil.copy(SKILL / 'assets/bases-types/subventions.grist', v); q = sqlite3.connect(v)
    for (t,) in q.execute("select name from sqlite_master where type='table' and substr(name, 1, 1) <> '_' and name not like 'sqlite%'").fetchall():
        q.execute(f'delete from "{t}"')
    q.commit(); q.close(); c, s = lancer('cartographier_grist.py', v, '--vide'); assert c == 0 and 'PAS VIDE' not in s and 'VIDE' in s, s
