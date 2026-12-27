# SPDX-License-Identifier: EUPL-1.2
"""« Planning en temps annualisé », sans Grist ni réseau : les heures que les formules ont écrites dans le fichier livré sont recomptées ici, autrement, jour par jour ;
la règle des repos est la même aux deux endroits qui s'en servent ; rien, dans les données inventées, ne nomme une personne ni ne donne un motif.
Sur un vrai Grist : tests/test_planning_annualise_grist_reel.py."""
import collections
import datetime as dt
import json
import pathlib
import re
import sqlite3

import pytest

TYPES = pathlib.Path(__file__).resolve().parent.parent / 'construire-base-grist/assets/bases-types'
B = json.loads((TYPES / 'planning-annualise.json').read_text(encoding='utf-8'))
JOURS = ('Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi', 'Dimanche')
formule = lambda t, c: next(x['formule'] for y in B['tables'] if y['id'] == t for x in y['colonnes'] if x['id'] == c)
J = lambda s: dt.date(1970, 1, 1) + dt.timedelta(days=s // 86400) if s else None


@pytest.fixture(scope='module')
def base():
    c = sqlite3.connect(f'file:{TYPES / "planning-annualise.grist"}?mode=ro&immutable=1', uri=True); c.row_factory = sqlite3.Row
    yield {t['id']: {r['id']: dict(r) for r in c.execute(f'select * from "{t["id"]}" order by id')} for t in B['tables']}
    c.close()


def heures(texte):
    n = [int(h) + int(m or 0) / 60 for h, m in re.findall(r'(\d+)h(\d\d)?', texte)]; return sum(z - a for a, z in zip(n[::2], n[1::2]))


def journees(b, a):
    """(jour, travail, congé ou absence, horaire) : l'année d'un agent, relue depuis les tables saisies."""
    s = b['Services'][a['Service']]; j, fin = J(s['Debut']), J(s['Fin']); modele = {(x['Service'], J(x['Lundi'])): x['Semaine_type'] for x in b['Calendrier'].values()}; grille = {(x['Agent'], x['Semaine_type']): x for x in b['Grille'].values()}
    ferme = {(x['Service'], J(x['Jour_ferme'])) for x in b['Fermetures'].values()}; change = {(x['Agent'], J(x['Jour'])): x['Horaire'] for x in b['Changements'].values()}; parti = [x for x in b['Absences'].values() if x['Agent'] == a['id']]
    while j <= fin:
        g = grille.get((a['id'], modele.get((a['Service'], j - dt.timedelta(days=j.weekday()))))); h = change.get((a['id'], j), g[JOURS[j.weekday()]] if g else 0)
        if (a['Service'], j) not in ferme and not (a['Arrivee'] and j < J(a['Arrivee'])) and not (a['Depart'] and j > J(a['Depart'])):
            yield j, h, next((x['Nature'] for x in parti if J(x['Du']) <= j <= J(x['Au'] or x['Du'])), '')
        j += dt.timedelta(days=1)


def test_heures_recomptees(base):
    """Sans relire les formules : heures du planning, congés à zéro, forfait des absences, heures à faire, écart, situation."""
    assert len(base['Agents']) == 16
    for a in base['Agents'].values():
        s = base['Services'][a['Service']]; L = [(j, heures(base['Horaires'][h]['Heures']) if h else 0, n) for j, h, n in journees(base, a) if h]; duree = [h for _, h, n in L if n != 'Congé']; forfait = 7 if a['Temps'] >= 100 else round(sum(duree) / len(duree), 1)
        prevues = sum(h if not n else forfait if n == 'Absence' else 0 for _, h, n in L); hiver = sum(1 for j, _, n in L if n == 'Congé' and not 5 <= j.month <= 10); d, f = J(s['Debut']), J(s['Fin']); contrat = (min(f, J(a['Depart']) or f) - max(d, J(a['Arrivee']) or d)).days + 1
        faire = round(1607 * a['Temps'] / 100 * contrat / ((f - d).days + 1), 1) - (2 if hiver >= 8 else 1 if hiver >= 5 else 0) * 7 * a['Temps'] / 100
        assert abs(a['Prevues'] - prevues) < 0.01 and abs(a['A_faire'] - faire) < 0.11 and abs(a['Ecart'] - (a['Prevues'] - a['A_faire'])) < 0.01, a['Nom']
        assert a['Situation'] == ('Heures en trop' if a['Ecart'] > 15 else 'Heures à placer' if a['Ecart'] < -15 else 'Équilibré')
        E = collections.defaultdict(float); [E.__setitem__(l.split(' | ')[0], E[l.split(' | ')[0]] + float(l.split(' | ')[2])) for l in a['Explication'].split('\n')]; assert abs(E['À faire'] - a['A_faire']) < 0.02 and abs(E['Au planning'] - a['Prevues']) < 0.02       # le compte expliqué retombe sur le total


def test_effectif_recompte(base):
    """À chaque demi-heure de l'année, le minimum est tenu, sauf là où la base annonce un manque."""
    la = collections.defaultdict(list); plages = lambda t: [(a, z) for a, z in zip(*[iter([int(h) + int(m or 0) / 60 for h, m in re.findall(r'(\d+)h(\d\d)?', t)])] * 2)]
    for a in base['Agents'].values():
        for j, h, n in journees(base, a):
            if h and not n:
                la[a['Service'], j].append(base['Horaires'][h])
    annonces = {(c['Service'], *l.split(' | ')[:4]) for c in base['Calendrier'].values() for l in (c['Manques'] or '').split('\n') if l}; trouves = set()
    for c in base['Calendrier'].values():
        s = base['Services'][c['Service']]
        for q in range(7):
            j = J(c['Lundi']) + dt.timedelta(days=q)
            if not J(s['Debut']) <= j <= J(s['Fin']) or any(f['Service'] == s['id'] and J(f['Jour_ferme']) == j for f in base['Fermetures'].values()):
                continue
            for b in base['Besoins'].values():
                if b['Semaine_type'] == c['Semaine_type'] and JOURS[q] in b['Jours']:
                    for de, a in plages(b['Heures']):
                        for k in range(int(de * 2), int(a * 2)):
                            if sum(1 for h in la[s['id'], j] if h['Poste'] == b['Poste'] and any(d <= k / 2 and z >= k / 2 + .5 for d, z in plages(h['Heures']))) < b['Combien']:
                                x = next((y for y in annonces if y[0] == s['id'] and y[1] == j.isoformat() and int(y[2]) == b['Poste'] and float(y[3]) <= k / 2 < float(y[4])), None); assert x, (j, k / 2); trouves.add(x)
    assert trouves == annonces and annonces


def test_une_seule_regle_des_repos():
    """La règle contrôle l'année d'une personne et essaie un remplacement : les deux formules portent le même texte, au signe près."""
    bloc = lambda f: f[f.index('# --- la règle'):f.index('# --- fin de la règle')]; assert bloc(formule('Agents', 'Alertes')) == bloc(formule('Calendrier', 'Remplacants')) and len(bloc(formule('Agents', 'Alertes'))) > 1500


def test_donnees_sans_personne_ni_motif():
    D = B['donnees_fictives']; assert all(re.fullmatch(r'Agent \d+', a['Nom']) for a in D['Agents']) and {a['Nature'] for a in D['Absences']} == {'Congé', 'Absence'} and not any('otif' in c for a in D['Absences'] for c in a)
    assert not any(c['id'].lower().startswith(('motif', 'nom_de_famille', 'matricule')) for t in B['tables'] for c in t['colonnes'])


def test_chaque_seuil_a_son_texte():
    for r in B['donnees_fictives']['Reglages']:
        assert r['Source'] and re.fullmatch(r'\d{4}-\d\d-\d\d', r['Relu_le']) and (r['Cle'] == 'tolerance' or r['Adresse'].startswith('https://www.legifrance.gouv.fr/')), r['Regle']
