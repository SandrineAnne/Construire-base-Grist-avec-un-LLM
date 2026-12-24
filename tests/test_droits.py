# SPDX-License-Identifier: EUPL-1.2
"""Les règles d'accès que poser_droits.py prépare, pour chaque base, sans Grist : personne n'est oublié, rien n'est ouvert par défaut."""
import json
import pathlib
import subprocess
import sys

import pytest

SKILL = pathlib.Path(__file__).resolve().parent.parent / 'construire-base-grist'
sys.path.insert(0, str(SKILL / 'scripts'))
import poser_droits as pd  # noqa: E402

BASES = {p.stem: json.loads(p.read_text(encoding='utf-8')) for p in sorted((SKILL / 'assets/bases-types').glob('*.json'))}


@pytest.mark.parametrize('n', BASES)
def test_regles_de_chaque_base(n):
    b = BASES[n]; assert pd.verifier(b) == []
    P = pd.regles(b, ['Imports']); generale = P[0]; assert generale[:2] == ('*', '*')
    assert generale[2][0][1] == 'none' and 'not user.Agent.Profil' in generale[2][0][0]                                     # d'abord : absent de la table, rien
    assert generale[2][-1][:2] == ('', '+R-CUDS')                                                                       # à défaut : lecture seule
    S = pd.tables_saisies(b); assert S and {t for t, *_ in P} >= {*S, 'Acces'}
    for t in b['tables']:
        if t['role'] in ('referentiel', 'suivi', 'document'):
            assert t['id'] not in S                                                                                      # réglages, suivis calculés et textes : pas pour un contributeur
    for t, c, L in P[1:]:
        for f, p, m in L:
            assert 'S' not in p and p != 'all' and m, (t, f, p)                                                         # la structure n'est jamais donnée
            compile(f.replace('user.', 'user_').replace('newRec.', 'n_').replace('rec.', 'r_') or 'True', t, 'eval')
        if t in S and c == '*':
            assert L[-1][:2] == (pd.CO, '+CRU-D') and 'Cree_par' in L[-2][0]
    r = subprocess.run([sys.executable, str(SKILL / 'scripts/poser_droits.py'), '--base', str(SKILL / f'assets/bases-types/{n}.json'), '--simulation'], capture_output=True, text=True, encoding='utf-8')
    assert r.returncode == 0 and 'Absent de la table « Accès » : rien' in r.stdout


def test_budget():
    b = BASES['budget-collectivite']; P = {(t, c): L for t, c, L in pd.regles(b)}; assert pd.tables_saisies(b) == ['Propositions']
    L = [x[0] for x in P[('Propositions', '*')]]; assert any('newRec.Etat in' in x for x in L) and any('newRec.Direction != user.Agent.Perimetre and newRec.Exprimee_par != user.Agent.Perimetre' in x for x in L)
    assert P[('Propositions', 'Ajustement_retenu,Commentaire_arbitrage')][-1][:2] == ('', '-U')


def test_cle_droits_fausse_refusee(tmp_path):
    b = json.loads(json.dumps(BASES['subventions'])); b['droits'] = {'lecture': ['Zut'], 'fige': {'Dossiers': {'colonne': 'Rien', 'valeurs': ['x']}}, 'perimetre': {'table': 'Nulle', 'colonnes': {'Dossiers': 'Absente'}}}
    f = tmp_path / 'b.json'; f.write_text(json.dumps(b), encoding='utf-8')
    r = subprocess.run([sys.executable, str(SKILL / 'scripts/poser_droits.py'), '--base', str(f), '--simulation'], capture_output=True, text=True, encoding='utf-8')
    assert r.returncode == 2 and all(x in r.stdout for x in ('Zut', 'Dossiers.Rien', 'Nulle', 'Dossiers.Absente'))
