# SPDX-License-Identifier: EUPL-1.2
"""Les droits de poser_droits.py, essayés avec un vrai compte de chaque profil dans un VRAI Grist de test.
Il faut un Grist qui identifie la personne par un en-tête (GRIST_FORWARD_AUTH_HEADER=X-Forwarded-User et GRIST_IGNORE_SESSION=true) :
    GRIST_DROITS_URL=http://localhost:8485 GRIST_CLE=… GRIST_ESPACE=2 python3 -m pytest tests/test_droits_grist_reel.py
Sauté sans GRIST_DROITS_URL."""
import json
import os
import pathlib
import subprocess
import sys
import urllib.error
import urllib.request
import uuid

import pytest

BASE, CLE, ESPACE = os.environ.get('GRIST_DROITS_URL', '').rstrip('/'), os.environ.get('GRIST_CLE'), os.environ.get('GRIST_ESPACE')
pytestmark = pytest.mark.skipif(not (BASE and CLE and ESPACE), reason='GRIST_DROITS_URL, GRIST_CLE et GRIST_ESPACE absents : test réservé à un Grist de test')
SKILL = pathlib.Path(__file__).resolve().parent.parent / 'construire-base-grist'
QUI = {p: f'{p}@essai.test' for p in ('responsable', 'contributeur', 'voisin', 'lecteur', 'absent')}


def api(methode, chemin, corps=None, qui=None, brut=None):
    h = {'X-Forwarded-User': qui, 'X-Requested-With': 'XMLHttpRequest'} if qui else {'Authorization': 'Bearer ' + CLE}
    q = urllib.request.Request(BASE + '/api' + chemin, data=brut[0] if brut else json.dumps(corps).encode() if corps is not None else None, method=methode, headers=dict(h, **{'Content-Type': brut[1] if brut else 'application/json'}))
    with urllib.request.urlopen(q, timeout=90) as r:
        return json.loads(r.read() or b'null')


@pytest.fixture(scope='module', params=['subventions', 'budget-collectivite', 'planning-equipe'])
def base(request):
    n = request.param; f = (SKILL / f'assets/bases-types/{n}.grist').read_bytes(); b = uuid.uuid4().hex
    corps = (f'--{b}\r\nContent-Disposition: form-data; name="upload"; filename="{n}.grist"\r\nContent-Type: application/octet-stream\r\n\r\n').encode() + f + f'\r\n--{b}--\r\n'.encode()
    doc = api('POST', f'/workspaces/{ESPACE}/import', brut=(corps, 'multipart/form-data; boundary=' + b))['id']
    r = subprocess.run([sys.executable, str(SKILL / 'scripts/poser_droits.py'), '--base', str(SKILL / f'assets/bases-types/{n}.json'), '--serveur', BASE, '--doc', doc, '--responsable', QUI['responsable'].upper()],
                       capture_output=True, text=True, encoding='utf-8', env=dict(os.environ, GRIST_API_KEY=CLE), timeout=200)
    assert r.returncode == 0 and 'règle(s) posée(s)' in r.stdout, r.stdout + r.stderr
    api('PATCH', f'/docs/{doc}/access', {'delta': {'users': {u: 'editors' for u in QUI.values()}}})
    P = [{'fields': {'Courriel': QUI[q], 'Profil': p}} for q, p in (('contributeur', 'Contributeur'), ('voisin', 'Contributeur'), ('lecteur', 'Lecteur'))]
    if n == 'budget-collectivite':
        P[0]['fields']['Perimetre'], P[1]['fields']['Perimetre'] = 1, 2
    api('POST', f'/docs/{doc}/tables/Acces/records', {'records': P})
    yield n, doc
    api('DELETE', f'/docs/{doc}')


def faire(doc, qui, *action):
    """L'action telle que la lance un écran ; None si Grist la refuse."""
    try:
        return api('POST', f'/docs/{doc}/apply', [list(action)], qui=QUI[qui])['retValues'][0] or True
    except urllib.error.HTTPError as e:
        t = e.read().decode(); assert e.code in (403, 404) or 'Only owners' in t, (e.code, t[:300]); return None


def lire(doc, qui, t):
    try:
        return len(api('GET', f'/docs/{doc}/tables/{t}/records', qui=QUI[qui])['records'])
    except urllib.error.HTTPError as e:
        assert e.code in (403, 404); return None


CAS = {'subventions': ('Dossiers', {'Objet': 'Essai'}, 'Aides', {'Plafond': 1}),
       'planning-equipe': ('Planning', {'Precision': 'Essai'}, 'Agents', {'Quotite': 50}), 'budget-collectivite': ('Propositions', {'Objet': 'Essai', 'Budget': 2, 'Direction': 1, 'Etat': 'Brouillon'}, 'Cles', {'Vote_2027': 1})}


def test_chaque_profil(base):
    n, doc = base; t, neuf, ref, change = CAS[n]
    col = {c['id'] for x in json.loads((SKILL / f'assets/bases-types/{n}.json').read_text(encoding='utf-8'))['tables'] if x['id'] == t for c in x['colonnes']}
    neuf = {k: v for k, v in neuf.items() if k in col}; cref = {c['id']: c for x in json.loads((SKILL / f'assets/bases-types/{n}.json').read_text(encoding='utf-8'))['tables'] if x['id'] == ref for c in x['colonnes'] if 'formule' not in c}
    if not set(change) <= set(cref):
        change = {next(k for k, c in cref.items() if c['type'] == 'Text'): 'Essai'}
    total = len(api('GET', f'/docs/{doc}/tables/{t}/records')['records']); assert total
    assert [lire(doc, q, t) for q in ('responsable', 'contributeur', 'lecteur')] == [total] * 3 and not lire(doc, 'absent', t)                       # partagé avec le document, mais sans ligne dans « Accès »
    # saisir et corriger
    a = faire(doc, 'contributeur', 'AddRecord', t, None, neuf); assert a and faire(doc, 'responsable', 'AddRecord', t, None, neuf)
    assert faire(doc, 'lecteur', 'AddRecord', t, None, neuf) is None and faire(doc, 'absent', 'AddRecord', t, None, neuf) is None
    un = next(iter(neuf)); assert faire(doc, 'contributeur', 'UpdateRecord', t, a, {un: 'Corrigé'}) and faire(doc, 'lecteur', 'UpdateRecord', t, a, {un: 'x'}) is None
    # supprimer : seulement ce qu'on a créé
    v = faire(doc, 'voisin', 'AddRecord', t, None, dict(neuf, **({'Direction': 2} if n.startswith('budget') else {}))); assert v
    assert faire(doc, 'contributeur', 'RemoveRecord', t, v) is None and faire(doc, 'contributeur', 'RemoveRecord', t, 1) is None and faire(doc, 'voisin', 'RemoveRecord', t, v) and faire(doc, 'responsable', 'RemoveRecord', t, a)
    # listes de réglage et chiffres : les responsables seulement ; structure et droits : le propriétaire seulement
    assert faire(doc, 'contributeur', 'UpdateRecord', ref, 1, change) is None and faire(doc, 'lecteur', 'UpdateRecord', ref, 1, change) is None and faire(doc, 'responsable', 'UpdateRecord', ref, 1, change)
    for q in QUI:
        assert faire(doc, q, 'AddColumn', t, 'Pirate', {}) is None and faire(doc, q, 'AddRecord', 'Acces', None, {'Courriel': QUI[q], 'Profil': 'Responsable'}) is None, q
        assert faire(doc, q, 'AddRecord', '_grist_ACLRules', None, {'resource': 1, 'permissionsText': 'all'}) is None, q
    assert lire(doc, 'contributeur', 'Acces') == 1 and lire(doc, 'responsable', 'Acces') == 1 and not lire(doc, 'absent', 'Acces')


def test_budget_par_direction(base):
    n, doc = base
    if n != 'budget-collectivite':
        pytest.skip('propre au budget')
    f = {'Objet': 'Essai', 'Budget': 2, 'Direction': 1, 'Etat': 'Brouillon'}; a = faire(doc, 'contributeur', 'AddRecord', 'Propositions', None, f); assert a
    assert faire(doc, 'voisin', 'UpdateRecord', 'Propositions', a, {'Objet': 'x'}) is None and faire(doc, 'contributeur', 'AddRecord', 'Propositions', None, dict(f, Direction=2)) is None
    assert faire(doc, 'contributeur', 'AddRecord', 'Propositions', None, dict(f, Direction=2, Exprimee_par=1))                                          # noté pour une autre direction, en son nom
    assert faire(doc, 'contributeur', 'UpdateRecord', 'Propositions', a, {'Direction': 2}) is None and faire(doc, 'contributeur', 'UpdateRecord', 'Propositions', a, {'Etat': 'Proposée'})
    assert faire(doc, 'contributeur', 'UpdateRecord', 'Propositions', a, {'Ajustement_retenu': 5}) is None and faire(doc, 'contributeur', 'UpdateRecord', 'Propositions', a, {'Etat': 'Arbitrée'}) is None
    assert faire(doc, 'responsable', 'UpdateRecord', 'Propositions', a, {'Etat': 'Arbitrée', 'Ajustement_retenu': 800})
    assert faire(doc, 'contributeur', 'UpdateRecord', 'Propositions', a, {'Objet': 'après'}) is None and faire(doc, 'contributeur', 'RemoveRecord', 'Propositions', a) is None


def test_vote_protege(base):
    n, doc = base
    if n != 'subventions':
        pytest.skip('propre aux subventions')
    a = faire(doc, 'contributeur', 'AddRecord', 'Dossiers', None, {'Objet': 'Essai', 'Etape': 'À instruire'}); assert a and faire(doc, 'contributeur', 'UpdateRecord', 'Dossiers', a, {'Etape': 'Proposé', 'Propose': 100})
    assert faire(doc, 'contributeur', 'UpdateRecord', 'Dossiers', a, {'Etape': 'Voté', 'Vote': 100}) is None and faire(doc, 'responsable', 'UpdateRecord', 'Dossiers', a, {'Etape': 'Voté', 'Vote': 100})
    assert faire(doc, 'contributeur', 'UpdateRecord', 'Dossiers', a, {'Vote': 9999}) is None and faire(doc, 'contributeur', 'AddRecord', 'Credits', None, {'Montant': 1}) is None
    assert faire(doc, 'contributeur', 'AddRecord', 'Bilans', None, {'Dossier': a}) and faire(doc, 'contributeur', 'AddRecord', 'Imports', None, {'Fichier': 'essai.csv'})


def test_reposer_puis_retirer(base):
    n, doc = base
    def lancer(*o):
        return subprocess.run([sys.executable, str(SKILL / 'scripts/poser_droits.py'), '--base', str(SKILL / f'assets/bases-types/{n}.json'), '--serveur', BASE, '--doc', doc, *o], capture_output=True, text=True, encoding='utf-8', env=dict(os.environ, GRIST_API_KEY=CLE), timeout=200)
    nb = len(api('GET', f'/docs/{doc}/tables/_grist_ACLRules/records')['records']); r = lancer(); assert r.returncode == 0 and 'remplacée' in r.stdout, r.stdout + r.stderr
    assert len(api('GET', f'/docs/{doc}/tables/_grist_ACLRules/records')['records']) == nb
    r = lancer('--retirer'); assert r.returncode == 0 and lire(doc, 'absent', CAS[n][0]), r.stdout                                                  # rouverte selon les seuls partages
    tout = next(r['id'] for r in api('GET', f'/docs/{doc}/tables/_grist_ACLResources/records')['records'] if r['fields']['tableId'] == '*')
    api('POST', f'/docs/{doc}/apply', [['AddRecord', '_grist_ACLRules', None, {'resource': tout, 'rulePos': 50, 'aclFormula': 'user.Access == OWNER', 'permissionsText': 'all', 'memo': 'à la main'}]])
    r = lancer(); assert r.returncode == 2 and 'posée(s) autrement' in r.stdout                                                                   # ne touche jamais aux règles des autres
