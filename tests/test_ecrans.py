# SPDX-License-Identifier: EUPL-1.2
"""Les écrans d'une base (assets/ecrans/) : fabriqués, à jour, essayés, publiables, et la règle « des écrans, pas des tableaux » tenue."""
import hashlib
import importlib.util
import json
import pathlib
import re
import shutil
import subprocess
import sys

import pytest

RACINE = pathlib.Path(__file__).resolve().parent.parent
SKILL = RACINE / 'construire-base-grist'
E = SKILL / 'assets' / 'ecrans'


def copie(tmp_path):
    d = tmp_path / 'ecrans'
    shutil.copytree(E, d, ignore=shutil.ignore_patterns('sortie', '__pycache__')); (d / 'scripts').mkdir()                                  # comme le demande LISEZMOI.md
    for f in ('poser_droits.py', 'fabriquer_base.py', 'creer_base_grist.py'):
        shutil.copy(SKILL / 'scripts' / f, d / 'scripts')
    return d


def exemples(tmp_path):
    d = copie(tmp_path); r = lancer(d, 'assembler.py', '--types', 'exemple/types.json'); assert r.returncode == 0 and 'À revoir' not in r.stdout, r.stdout + r.stderr
    return d


def lancer(d, *args):
    return subprocess.run([sys.executable, *args], cwd=d, capture_output=True, text=True, timeout=600)


def test_exemples_fabriques(tmp_path):
    """Les écrans d'exemple se fabriquent d'une commande ; ils ne sont pas rangés dans la skill, limitée à 200 fichiers."""
    d = exemples(tmp_path); assert {p.stem for p in (d / 'sortie').glob('*.html')} == {m['ecran'] for m in json.loads((E / 'menu.json').read_text(encoding='utf-8'))['pages']}
    assert not subprocess.run(['git', 'ls-files', str(E / 'sortie')], cwd=RACINE, capture_output=True, text=True).stdout


def test_dossier_copie_sans_les_scripts(tmp_path):
    """Le dossier se copie dans un projet : sans les scripts, il dit quoi ajouter ; sans « Gérer la base », il s'en passe."""
    d = copie(tmp_path); shutil.rmtree(d / 'scripts'); r = lancer(d, 'assembler.py', '--types', 'exemple/types.json'); assert r.returncode and 'poser_droits.py' in r.stderr and 'Traceback' not in r.stderr, r.stderr
    m = json.loads((d / 'menu.json').read_text(encoding='utf-8')); m['pages'] = [x for x in m['pages'] if x['ecran'] != 'gerer']; (d / 'menu.json').write_text(json.dumps(m), encoding='utf-8'); assert lancer(d, 'assembler.py', '--types', 'exemple/types.json').returncode == 0


@pytest.mark.parametrize('nav', [[], ['--firefox']], ids=['chromium', 'firefox'])
def test_ecrans_essayes(tmp_path, nav):
    pytest.importorskip('playwright')
    d = exemples(tmp_path)
    r = lancer(d, 'tester.py', *nav)
    if "Executable doesn't exist" in r.stderr:
        pytest.skip('navigateur absent')
    assert r.returncode == 0 and ' 0 défaut' in r.stdout, r.stdout[-1500:] + r.stderr[-800:]


BASES = [p for p in sorted((SKILL / 'assets/bases-types').glob('*.json')) if '"sans_tableaux": true' in p.read_text(encoding='utf-8')]


@pytest.mark.parametrize('base', BASES, ids=lambda p: p.stem)
@pytest.mark.parametrize('nav', [[], ['--firefox']], ids=['chromium', 'firefox'])
def test_ecrans_des_bases(tmp_path, base, nav):
    """Les écrans de chaque base prête, avec ses données inventées et ses formules déjà calculées par Grist."""
    pytest.importorskip('playwright')
    r = lancer(SKILL / 'scripts', 'exporter_donnees_test.py', str(base.with_suffix('.grist')), '--dossier', str(tmp_path)); assert r.returncode == 0, r.stderr
    r = lancer(E, 'tester.py', '--donnees', str(tmp_path / 'donnees.json'), '--types', str(tmp_path / 'types.json'), '--ecrans', str(RACINE / 'bases' / base.stem / 'ecrans'), *nav)
    if "Executable doesn't exist" in r.stderr:
        pytest.skip('navigateur absent')
    assert r.returncode == 0 and ' 0 défaut' in r.stdout and r.stdout.count('✓') >= 3, r.stdout[-1500:] + r.stderr[-800:]


@pytest.mark.parametrize('base', BASES, ids=lambda p: p.stem)
def test_mise_a_jour_publiee(base):
    """Le dépôt publie les écrans de chaque base : la page « Entretenir la base » les compare à ceux en service."""
    d = RACINE / 'bases' / base.stem / 'ecrans'; v = json.loads((d / 'versions.json').read_text(encoding='utf-8')); t = (d / 'entretenir-la-base.html').read_text(encoding='utf-8')
    assert f'https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/bases/{base.stem}/ecrans/' in t and v['dit']
    if 'tout' in v:                                                          # une base qui met aussi à jour ses calculs : les anciennes versions n'y voient qu'« Entretenir la base », et la consigne
        s = (d / v['structure']['fichier']).read_bytes(); assert [e['titre'] for e in v['ecrans']] == ['Entretenir la base'] and not v['colonnes'] and hashlib.sha256(s).hexdigest() == v['structure']['sha256'] and len(s) < 390000
        S = json.loads(s); assert {t['id'] for t in S['tables']} >= {t['id'] for t in json.loads(base.read_text(encoding='utf-8'))['tables']} and not {'lignes', 'donnees'} & {k for t in S['tables'] for k in t} and {p['ecran'] for p in S['pages']} == {e['titre'] for e in v['tout']}
        v['ecrans'] = v['tout']
    for e in v['ecrans']:
        assert hashlib.sha256((d / e['fichier']).read_bytes()).hexdigest() == e['sha256'] and f"<title>{e['titre']}</title>" in (d / e['fichier']).read_text(encoding='utf-8')
    assert len(v['ecrans']) == len({e['titre'] for e in v['ecrans']}) == len(list(d.glob('*.html')))


@pytest.mark.parametrize('base', BASES, ids=lambda p: p.stem)
def test_chaque_ecran_porte_le_nom_de_sa_page(base):
    """Le titre sert à reconnaître l'écran à la mise à jour : c'est celui de la page, pas celui d'un champ écrit plus haut dans le réglage."""
    b = json.loads(base.read_text(encoding='utf-8')); D = RACINE / 'bases' / base.stem / 'ecrans'; v = json.loads((D / 'versions.json').read_text(encoding='utf-8')); T = {e['titre'] for e in v.get('tout') or v['ecrans']}
    assert {'Entretenir la base', 'Gérer la base', 'Listes et réglages'} <= T, T
    for w in b['widgets']:
        if 'ecran' in w:
            q = (SKILL / 'assets/bases-types' / w['ecran'] if '/' in w['ecran'] else E / 'ecrans' / w['ecran']).read_text(encoding='utf-8'); assert re.search(r"ECRAN\(\{\s*nom: '([^']+)'", q)[1] in T, (w['page'], T)


def test_publication_et_empreintes(tmp_path):
    d, site = copie(tmp_path), tmp_path / 'site'
    assert lancer(d, 'assembler.py', '--types', 'exemple/types.json', '--publier', str(site)).returncode == 0
    v = json.loads((site / 'ecrans' / 'versions.json').read_text(encoding='utf-8'))
    assert v['version'] == json.loads((d / 'reglages.json').read_text(encoding='utf-8'))['version'] and v['dit']
    for e in v['ecrans']:
        assert hashlib.sha256((site / 'ecrans' / e['fichier']).read_bytes()).hexdigest() == e['sha256']
    # Une version suivante garde l'empreinte d'avant : la page reconnaît un écran resté à l'ancienne version.
    m = d / 'ecrans' / 'anomalies.js'
    m.write_text(m.read_text(encoding='utf-8').replace('Signaler un problème', 'Signaler un défaut', 1), encoding='utf-8')
    assert lancer(d, 'assembler.py', '--types', 'exemple/types.json', '--publier', str(site)).returncode == 0
    w = {e['fichier']: e for e in json.loads((site / 'ecrans' / 'versions.json').read_text(encoding='utf-8'))['ecrans']}
    avant = {e['fichier']: e['sha256'] for e in v['ecrans']}
    assert w['anomalies.html']['anciens'] == [avant['anomalies.html']] and w['equipements.html']['anciens'] == []


def test_menu_relu():
    """Grist coupe un nom trop long et affiche une lettre à une page sans icône."""
    s = importlib.util.spec_from_file_location('assembler_ecrans', E / 'assembler.py')
    a = importlib.util.module_from_spec(s)
    s.loader.exec_module(a)
    import contextlib
    import io
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        a.lire_menu([{'nom': 'Équipements', 'ecran': 'x'}, {'nom': '🛠️ SUIVRE LES ÉQUIPEMENTS', 'ecran': 'y'}])
    t = f.getvalue()
    assert 'une lettre' in t and 'sera coupé' in t and 'Entretenir la base' in t


def test_aucun_appel_a_une_ia_ni_au_dehors(tmp_path):
    """L'IA fabrique, l'outil tourne sans elle. Seule sortie : l'adresse des écrans, dans « Entretenir la base »."""
    for f in (exemples(tmp_path) / 'sortie').glob('*.html'):
        t = f.read_text(encoding='utf-8')
        assert not re.search(r'anthropic|openai|mistral|claude|chatgpt|gemini', t, re.I), f.name
        adresses = {u for u in re.findall(r'https?://[^\s"\'`<>)]+', t) if 'w3.org' not in u}
        assert adresses <= ({'https://exemple.fr/ma-base/ecrans/'} if f.name == 'entretenir.html' else set()), (f.name, adresses)


def test_la_regle_est_partout():
    """Skill, consignes et référence disent la même chose, et la page d'entretien est livrée."""
    for f in ('SKILL.md', 'PROMPT-SYSTEME.md', 'references/ecrans.md'):
        t = (SKILL / f).read_text(encoding='utf-8')
        assert 'comprendre la base pour faire son travail' in t and 'Entretenir la base' in t, f
    assert (E / 'ecrans' / 'entretenir.js').exists()
