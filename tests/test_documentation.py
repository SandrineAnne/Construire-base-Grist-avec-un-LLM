# SPDX-License-Identifier: EUPL-1.2
"""La documentation publique tient ses promesses : trois lecteurs, trois portes (AGENTS.md).
- aucun lien, aucune ancre, aucune image cassés ; chaque image a un texte de remplacement ;
- l'accueil reste court et sans jargon ; tout mot technique de « Découvrir » est dans son lexique ;
- l'exemple de code de la page technique est valide, et les fichiers cités existent."""
import json
import pathlib
import re
import subprocess
import sys

import pytest

RACINE = pathlib.Path(__file__).resolve().parent.parent
SKILL = RACINE / 'construire-base-grist'
PAGES = sorted([*RACINE.glob('*.md'), *RACINE.glob('docs/**/*.md'), *RACINE.glob('bases/**/README.md'), RACINE / 'essayer' / 'LISEZMOI.md', RACINE / 'outils-navigateur' / 'README.md', *SKILL.glob('*.md'), *SKILL.glob('references/*.md')])
JARGON = re.compile(r'\b(API|JSON|CONFIG|CSV|widgets?|skill|instance|script|schéma|référentiel|prototype|dépôt|commit)\b', re.I)


def sans_code(t):
    return re.sub(r'`[^`\n]*`', '', re.sub(r'```.*?```', '', t, flags=re.S))


def ancres(t):
    """Ancres que GitHub donne aux titres."""
    r = set()
    for h in re.findall(r'^#{1,6} (.+)$', re.sub(r'```.*?```', '', t, flags=re.S), re.M):
        h = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', h).replace('`', '').replace('*', '').strip().lower()
        r.add(re.sub(r'[^\w\- ]', '', h).replace(' ', '-'))
    return r


def prose(t):
    """Ce que lit un humain : sans images, liens réduits à leur texte, ni balises."""
    t = re.sub(r'<[^>]+>|!\[[^\]]*\]\([^)]*\)', '', sans_code(t))
    return re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', t)


@pytest.mark.parametrize('page', PAGES, ids=lambda p: str(p.relative_to(RACINE)))
def test_liens_et_images(page):
    t = page.read_text(encoding='utf-8'); s = re.sub(r'```.*?```', '', t, flags=re.S)
    cibles = re.findall(r'\]\(([^)\s]+)\)', s) + re.findall(r'(?:href|src)="([^"]+)"', sans_code(s))
    for c in cibles:
        if c.startswith(('http', 'mailto:', '<')) or '…' in c or re.search(r'\.\./(releases|issues)$', c):
            continue
        chemin, _, ancre = c.partition('#'); f = (page.parent / chemin.split('?')[0]) if chemin else page
        assert f.exists(), f'{page.name} : {c}'
        if ancre and f.suffix == '.md':
            assert ancre in ancres(f.read_text(encoding='utf-8')), f'{page.name} : ancre {c}'
    for alt in re.findall(r'!\[([^\]]*)\]\(', s) + re.findall(r'<img[^>]*alt="([^"]*)"', s):
        assert len(alt) > 15, f'{page.name} : image sans vrai texte de remplacement « {alt} »'
    assert len(re.findall(r'<img', s)) == len(re.findall(r'<img[^>]*alt=', s))


def test_telechargements_directs():
    """GitHub intercepte « fichier?raw=true » et ouvre la page du fichier : le téléchargement doit viser raw.githubusercontent.com."""
    base, n = 'https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/', 0
    for p in PAGES:
        t = p.read_text(encoding='utf-8')
        assert '?raw=true' not in t, p.name
        for c in re.findall(re.escape(base) + r'([^)\s"]+)', t):
            assert (RACINE / c).exists(), c; n += 1
    assert n >= 13


def test_skill_autonome():
    """Livrée seule en .skill : son README ne renvoie à rien hors de son dossier."""
    for c in re.findall(r'\]\(([^)\s]+)\)', (SKILL / 'README.md').read_text(encoding='utf-8')):
        assert c.startswith('http') or not c.startswith('..'), c


def test_accueil_court_et_sans_jargon():
    t = (RACINE / 'README.md').read_text(encoding='utf-8')
    assert len(prose(t).split()) <= 700, 'README trop long : ranger l’ajout dans la page de son lecteur (AGENTS.md)'
    assert not JARGON.findall(prose(t)), JARGON.findall(prose(t))
    for porte in ('docs/decouvrir.md', 'docs/construire.md', 'docs/technique.md', 'docs/demonstrations.md'):
        assert porte in t, porte


def test_decouvrir_explique_ses_mots():
    t = prose((RACINE / 'docs' / 'decouvrir.md').read_text(encoding='utf-8'))
    avant, lexique = t.split('Petit lexique')
    assert {m.lower() for m in JARGON.findall(avant)} <= {m.lower() for m in JARGON.findall(lexique)}, JARGON.findall(avant)
    longues = [p for p in re.split(r'(?<=[.!?])\s+|\n', avant) if len(p.split()) > 32 and '|' not in p]
    assert not longues, longues


def test_exemple_de_la_page_technique_valide(tmp_path):
    t = (RACINE / 'docs' / 'technique.md').read_text(encoding='utf-8')
    b = json.loads(re.search(r'```json\n(.*?)```', t, re.S).group(1))
    (tmp_path / 'b.json').write_text(json.dumps(b, ensure_ascii=False), encoding='utf-8')
    r = subprocess.run([sys.executable, str(SKILL / 'scripts' / 'fabriquer_base.py'), str(tmp_path / 'b.json'), '--controle'], capture_output=True, text=True, encoding='utf-8')
    assert r.returncode == 0 and 'Fichier correct' in r.stdout, r.stdout + r.stderr
    for nom in re.findall(r'`(\w+\.(?:py|js))`', t):
        assert list(RACINE.rglob(nom)), nom


def test_la_skill_s_enregistre():
    """Une skill enregistrée dans Claude tient en 200 fichiers : au-delà, l'enregistrement est refusé. Les exemples fabriqués (dossiers « sortie ») sont les premiers à retirer."""
    n = sum(p.is_file() and '__pycache__' not in p.parts for p in (RACINE / 'construire-base-grist').rglob('*')); assert n <= 200, f'{n} fichiers'
