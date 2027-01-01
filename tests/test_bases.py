# SPDX-License-Identifier: EUPL-1.2
"""Un dossier par base, avec tout pour la refaire : page, écrans, skill.
- rien n'est en retard sur les bases, les modèles ni les scripts ;
- chaque skill marche seule, sortie de son archive : fichiers cités présents, base contrôlée sans réseau ;
- les écrans extraits sont ceux de la base ; aucun nom réel ni clé."""
import json
import pathlib
import re
import subprocess
import sys
import zipfile

import pytest

RACINE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / 'bases'))
import assembler  # noqa: E402

C = {c['id']: c for c in assembler.C}


def test_toutes_les_bases_et_rien_en_retard():
    assert set(C) == {p.stem for p in assembler.TYPES.glob('*.json')}
    r = subprocess.run([sys.executable, str(RACINE / 'bases/assembler.py'), '--controle'], capture_output=True, text=True, encoding='utf-8')
    assert r.returncode == 0, r.stdout + 'relancer python3 bases/assembler.py'


@pytest.mark.parametrize('i', C)
def test_dossier_complet(i):
    d = RACINE / 'bases' / i; t = (d / 'README.md').read_text(encoding='utf-8')
    for titre in ('## Je débute', '## Je connais un peu Grist', '## Je développe', '## Avant de se lancer'):
        assert titre in t
    assert (d / 'apercu.png').stat().st_size > 10_000 and (d / 'SKILL.md').exists()
    E = assembler.ecrans(i); assert E and all((d / 'ecrans' / f).read_text(encoding='utf-8') == h for _, f, h, _ in E)
    assert len(C[i]['questions']) >= 3 and C[i]['vigilance'] and C[i]['aussi']


@pytest.mark.parametrize('i', C)
def test_skill_seule(i, tmp_path):
    z = zipfile.ZipFile(RACINE / f'bases/{i}/{i}-grist.skill'); z.extractall(tmp_path); d = tmp_path / f'{i}-grist'; t = (d / 'SKILL.md').read_text(encoding='utf-8')
    e = re.match(r'---\nname: ([\w-]+)\ndescription: "([^"\n]+)"\n', t); assert e and e[1] == f'{i}-grist' and 80 < len(e[2]) < 1024
    assert (RACINE / f'bases/{i}/SKILL.md').read_text(encoding='utf-8') == t
    for f in re.findall(r'`((?:assets|scripts|references|ecrans)/[\w./-]+)', t):
        assert (d / f).exists() or 'ma-base' in f, f
    r = subprocess.run([sys.executable, 'scripts/fabriquer_base.py', f'assets/bases-types/{i}.json', '--controle'], cwd=d, capture_output=True, text=True, encoding='utf-8')
    assert r.returncode == 0, r.stdout + r.stderr
    assert not re.search('loi' + 'ret|cd' + '45', ' '.join(z.namelist()) + t.replace('SandrineAnne', ''), re.I)


def test_accueil_du_site():
    t = (RACINE / 'index.html').read_text(encoding='utf-8')
    for i in C:
        assert f'href="essayer/?base={i}"' in t and f'href="construire-base-grist/assets/bases-types/{i}.grist" download' in t
    for h in re.findall(r'(?:href|src)="([^"#][^"]*)"', t):
        assert h.startswith('https://') or (RACINE / h.split('?')[0]).exists(), h
    for h in re.findall(r'href="' + re.escape(assembler.DEPOT) + r'/(?:blob|tree)/main/([^"#]+)', t):
        assert (RACINE / h).exists(), h
    assert '<script' not in t and json.loads(re.search(r'BASES = (.*);', (RACINE / 'essayer/catalogue.js').read_text(encoding='utf-8'), re.S)[1])


def test_une_base_partagee_sur_grist_s_ouvre_en_copie():
    """Une adresse sans « /m/fork » laisserait le visiteur devant une base qu'il ne peut pas essayer ; elle est dite aux trois endroits où l'on choisit sa base."""
    C = [c for c in json.loads((RACINE / 'bases/catalogue.json').read_text(encoding='utf-8')) if 'grist' in c]; assert C
    for c in C:
        assert re.fullmatch(r'https://docs\.getgrist\.com/\w+/[\w-]+/m/fork', c['grist']), c['id']
        for f in ('index.html', 'bases/README.md', f"bases/{c['id']}/README.md", 'docs/demonstrations.md'):
            assert c['grist'] in (RACINE / f).read_text(encoding='utf-8'), (c['id'], f)


def test_toute_version_publiee_est_reconnue():
    """« Entretenir la base » compare chaque écran installé aux empreintes de « versions.json ». Une version oubliée passe pour un écran modifié sur place, et n'est plus jamais mise à jour : c'est arrivé aux onze bases, puis à une base bien réelle."""
    import hashlib, sqlite3, subprocess, tempfile
    g = lambda *a: subprocess.run(['git', *a], cwd=RACINE, capture_output=True)
    if g('rev-parse', '--is-shallow-repository').stdout.strip() != b'false':
        import pytest
        pytest.skip('historique du dépôt absent')
    oubliees = []
    for v in sorted((RACINE / 'bases').glob('*/ecrans/versions.json')):
        b = v.parent.parent.name; V = json.loads(v.read_text(encoding='utf-8')); L = V.get('tout') or V['ecrans']; p = f'construire-base-grist/assets/bases-types/{b}.grist'
        for c in g('log', '--format=%h', '--', p).stdout.decode().split():
            o = g('show', f'{c}:{p}').stdout
            if not o:
                continue
            with tempfile.NamedTemporaryFile(suffix='.grist') as f:
                f.write(o); f.flush(); q = sqlite3.connect(f.name); R = q.execute("select options from _grist_Views_section where parentKey = 'creator'").fetchall(); q.close()
            for (x,) in R:
                h = json.loads(x).get('html') or ''; t = (re.search('<title>([^<]*)', h) or ['', ''])[1]; e = next((e for e in L if t == e['titre'] or t in (e.get('autres') or [])), None); s = hashlib.sha256(h.encode()).hexdigest()
                if e and s != e['sha256'] and s not in e['anciens']:
                    oubliees.append((b, c, t))
    assert not oubliees, f'{len(oubliees)} écrans publiés que la mise à jour ne reconnaîtrait pas : ajouter leur empreinte à « anciens ». {oubliees[:5]}'
