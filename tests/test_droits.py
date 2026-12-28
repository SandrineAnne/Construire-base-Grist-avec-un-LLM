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
from fabriquer_base import etendre  # noqa: E402

BASES = {p.stem: etendre(json.loads(p.read_text(encoding='utf-8'))) for p in sorted((SKILL / 'assets/bases-types').glob('*.json'))}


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
    assert r.returncode == 0 and 'Personne absente de la liste : ne voit rien' in r.stdout and 'À relire' not in r.stdout                    # aucune formule d'une base livrée ne répète ce qu'on y cache


def test_budget():
    b = BASES['budget-collectivite']; P = {(t, c): L for t, c, L in pd.regles(b)}; assert pd.tables_saisies(b) == ['Propositions', 'Evolutions']
    L = [x[0] for x in P[('Propositions', '*')]]; assert any('newRec.Etat in' in x for x in L) and any('newRec.Direction != user.Agent.Perimetre and newRec.Exprimee_par != user.Agent.Perimetre' in x for x in L)
    assert P[('Propositions', 'Ajustement_retenu,Commentaire_arbitrage')][-1][:2] == ('', '-U')


def test_cle_droits_fausse_refusee(tmp_path):
    b = json.loads(json.dumps(BASES['subventions'])); b['droits'] = {'lecture': ['Zut'], 'fige': {'Dossiers': {'colonne': 'Rien', 'valeurs': ['x']}}, 'perimetre': {'table': 'Nulle', 'colonnes': {'Dossiers': 'Absente'}}}
    f = tmp_path / 'b.json'; f.write_text(json.dumps(b), encoding='utf-8')
    r = subprocess.run([sys.executable, str(SKILL / 'scripts/poser_droits.py'), '--base', str(f), '--simulation'], capture_output=True, text=True, encoding='utf-8')
    assert r.returncode == 2 and all(x in r.stdout for x in ('Zut', 'Dossiers.Rien', 'Nulle', 'Dossiers.Absente'))


def vers(b, **droits):
    c = json.loads(json.dumps(b)); c['droits'] = droits; return c


def test_cacher_jusqu_a_la_cellule():
    """Une table, une colonne, des lignes, des cellules : chaque réponse du cadrage donne la règle attendue, avant toutes les autres."""
    b = BASES['subventions']; P = lambda *k: {(t, c): L for t, c, L in pd.regles(vers(b, cache=list(k)))}
    x = P({'table': 'Versements', 'a': ['Lecteur']})[('Versements', '*')][0]; assert x[1] == '-CRUD' and '"Lecteur"' in x[0] and 'Contributeur' not in x[0]
    x = P({'table': 'Dossiers', 'quand': {'colonne': 'Statut', 'valeurs': ['Refusé']}})[('Dossiers', '*')][0]; assert x[1] == '-RUD' and 'rec.Statut' in x[0] and 'Refusé' in x[0] and '"Contributeur"' in x[0]
    c = next(c['id'] for t in b['tables'] if t['id'] == 'Dossiers' for c in t['colonnes'] if c['type'] == 'Text' and not c.get('formule') and not c.get('cle'))
    x = P({'table': 'Dossiers', 'colonnes': [c], 'quand': {'colonne': 'Statut', 'valeurs': ['Refusé']}})[('Dossiers', c)][0]; assert x[1] == '-RU' and 'rec.Statut' in x[0]
    assert ('Lecteur', 'ne modifie rien. Il lit tout.') in pd.en_clair(vers(b)) and any('ne voit pas' in d for q, d in pd.en_clair(vers(b, cache=[{'table': 'Versements'}])) if q == 'Lecteur')


def test_une_colonne_n_a_qu_un_jeu_de_regles():
    """Grist refuse deux jeux de règles sur la même colonne : cacher et réserver la même se retrouvent ensemble."""
    b = BASES['budget-collectivite']; d = dict(b['droits'], cache=[{'table': 'Propositions', 'colonnes': ['Ajustement_retenu'], 'a': ['Lecteur']}]); vues = [(t, c) for t, C, _ in pd.regles(vers(b, **d)) for c in C.split(',')]
    assert len(vues) == len(set(vues))
    for n in BASES:
        vues = [(t, c) for t, C, _ in pd.regles(BASES[n], pd.TECHNIQUES) for c in C.split(',')]; assert len(vues) == len(set(vues)), n


def test_formules_qui_repetent_ce_qu_on_cache():
    """Une formule lit tout : une colonne calculée ou une référence qui montre un nom caché est signalée, en chaîne, et le bon remède la fait taire."""
    b = {'tables': [{'id': 'Personnes', 'role': 'objet', 'colonnes': [{'id': 'Nom', 'type': 'Text', 'cle': True}, {'id': 'Ville', 'type': 'Text'}]},
                    {'id': 'Aides', 'role': 'evenement', 'colonnes': [{'id': 'Libelle', 'type': 'Text', 'cle': True, 'formule': '"%s" % $Personne.Nom'}, {'id': 'Personne', 'type': 'Ref:Personnes'}, {'id': 'Ville', 'type': 'Text', 'formule': '$Personne.Ville'}]},
                    {'id': 'Versements', 'role': 'evenement', 'colonnes': [{'id': 'Aide', 'type': 'Ref:Aides'}, {'id': 'Montant', 'type': 'Numeric'}]}],
         'droits': {'cache': [{'table': 'Personnes', 'colonnes': ['Nom'], 'a': ['Lecteur']}]}}
    F = {(t, c) for t, c, *_ in pd.fuites(b)}; assert {('Aides', 'Libelle'), ('Aides', 'Personne'), ('Versements', 'Aide')} <= F and ('Versements', 'Montant') not in F                       # Versements.Aide : la fuite que l'œil oublie
    b['droits']['cache'] += [{'table': 'Aides', 'colonnes': ['Libelle', 'Personne'], 'a': ['Lecteur']}, {'table': 'Versements', 'colonnes': ['Aide'], 'a': ['Lecteur']}]; reste = {(t, c) for t, c, *_ in pd.fuites(b)}; assert reste <= {('Aides', 'Ville')}
    b['droits']['assume'] = {'Aides.Ville': 'par ville, sans nom'}; assert pd.fuites(b) == []


def test_qui_voit_quoi():
    M = {t: (c, l) for t, c, l in pd.matrice(vers(BASES['subventions'], cache=[{'table': 'Versements', 'a': ['Lecteur']}]))}; assert any('ne voit pas' == l for c, l in M.values()) and any('saisit' in c for c, l in M.values())


def test_cache_mal_ecrit_refuse():
    e = ' '.join(pd.verifier(vers(BASES['subventions'], cache=[{'table': 'Nulle'}, {'table': 'Dossiers', 'colonnes': ['Rien']}, {'table': 'Dossiers', 'a': ['Voisin']}]))); assert e.count('cache :') == 3 and 'Nulle' in e and 'Rien' in e, e
