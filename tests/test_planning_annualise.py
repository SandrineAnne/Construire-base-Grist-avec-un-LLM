# SPDX-License-Identifier: EUPL-1.2
"""« Planning en temps annualisé », sans Grist ni réseau : les heures que les formules ont écrites dans le fichier livré sont recomptées ici, autrement, jour par jour ;
la règle des repos est la même aux deux endroits qui s'en servent ; rien, dans les données inventées, ne nomme une personne ni ne donne un motif.
Sur un vrai Grist : tests/test_planning_annualise_grist_reel.py."""
import collections
import datetime as dt
import json
import math
import pathlib
import re
import sqlite3
import sys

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
    """(jour, horaire prévu, heures réellement faites, congé ou absence) : l'année d'un agent, relue depuis les tables saisies. Une absence l'emporte sur un congé ; un congé posé un jour de fermeture compte, sauf un jour férié."""
    s = b['Services'][a['Service']]; j, fin = J(s['Debut']), J(s['Fin']); modele = {(x['Service'], J(x['Lundi'])): x['Semaine_type'] for x in b['Calendrier'].values()}; grille = {(x['Agent'], x['Semaine_type']): x for x in b['Grille'].values()}; feries = {l[:10] for l in (s['Feries'] or '').split('\n')}
    ferme = {(x['Service'], J(x['Jour_ferme'])) for x in b['Fermetures'].values()}; change = {(x['Agent'], J(x['Jour'])): x for x in b['Changements'].values()}; parti = [x for x in b['Absences'].values() if x['Agent'] == a['id']]
    while j <= fin:
        g = grille.get((a['id'], modele.get((a['Service'], j - dt.timedelta(days=j.weekday()))))); c = change.get((a['id'], j)); h = c['Horaire'] if c else g[JOURS[j.weekday()]] if g else 0; N = {x['Nature'] for x in parti if J(x['Du']) <= j <= J(x['Au'] or x['Du'])}; n = 'Absence' if 'Absence' in N else 'Congé' if N else ''
        if not ((a['Service'], j) in ferme and not (n == 'Congé' and j.isoformat() not in feries)) and not (a['Arrivee'] and j < J(a['Arrivee'])) and not (a['Depart'] and j > J(a['Depart'])):
            yield j, h, c['Heures_faites'] if c else '', n
        j += dt.timedelta(days=1)


def test_heures_recomptees(base):
    """Sans relire les formules : heures prévues, absence aux heures du jour, congé à zéro, jour de fractionnement à la durée moyenne, droits à congé, situation."""
    assert len(base['Agents']) == 16; R = {r['Cle']: r['Valeur'] for r in base['Reglages'].values()}; assert R['absence_jour'] == 0 and R['tolerance'] == 15
    for a in base['Agents'].values():
        s = base['Services'][a['Service']]; L = [(j, heures(f or base['Horaires'][h]['Heures']), heures(base['Horaires'][h]['Heures']), n) for j, h, f, n in journees(base, a) if h]; d, f = J(s['Debut']), J(s['Fin'])
        prevues = sum(h if not n else p if n == 'Absence' else 0 for _, h, p, n in L); pleins = [h if not n else p for _, h, p, n in L if n != 'Congé']; valeur = round(sum(pleins) / len(pleins) * 60) / 60; conges = [j for j, _, _, n in L if n == 'Congé']; hiver = sum(not 5 <= j.month <= 10 for j in conges)
        debut, fin = max(d, J(a['Arrivee']) or d), min(f, J(a['Depart']) or f); part = ((fin - debut).days + 1) / ((f - d).days + 1); plus = 2 if hiver >= 8 else 1 if hiver >= 5 else 0; faire = round(1607 * a['Temps'] / 100 * part, 1) - plus * valeur
        assert abs(a['Prevues'] - prevues) < 0.01 and abs(a['A_faire'] - faire) < 0.06 and abs(a['Ecart'] - (a['Prevues'] - a['A_faire'])) < 0.01 and abs(a['Valeur_jour'] - valeur) < 0.01, a['Nom']
        # cinq fois les jours travaillés par semaine, en moyenne sur les semaines où la personne travaille (décret n° 85-1250, article 1)
        nb = {x['Semaine_type']: sum(bool(x[q]) for q in JOURS) for x in base['Grille'].values() if x['Agent'] == a['id']}; S = [nb.get(c['Semaine_type'], 0) for c in base['Calendrier'].values() if c['Service'] == s['id'] and J(c['Lundi']) + dt.timedelta(days=6) >= debut and J(c['Lundi']) <= fin]; S = [x for x in S if x]
        droits = math.ceil(10 * sum(S) / len(S) * part - 1e-6) / 2 + plus; assert a['Conges_droits'] == droits and a['Conges_poses'] == len(conges) and a['Conges_a_poser'] == max(0, droits - len(conges)), (a['Nom'], droits, len(conges))
        net = a['Ecart'] - max(0, min(a['Ecart'], a['Conges_a_poser'] * valeur)); assert a['Situation'] == ('Heures en trop' if net > 15 else 'Congés à poser' if a['Ecart'] > 15 else 'Heures à placer' if a['Ecart'] < -15 else 'Équilibré'), a['Nom']
        E = collections.defaultdict(float); [E.__setitem__(l.split(' | ')[0], E[l.split(' | ')[0]] + float(l.split(' | ')[2])) for l in a['Explication'].split('\n')]; assert abs(E['À faire'] - a['A_faire']) < 0.02 and abs(E['Au planning'] - a['Prevues']) < 0.02       # le compte expliqué retombe sur le total
        assert 0 <= a['Verifiees'] <= a['Faites'] <= a['Prevues'] + 0.01


def test_effectif_recompte(base):
    """À chaque demi-heure de l'année, le minimum est tenu, sauf là où la base annonce un manque."""
    la = collections.defaultdict(list); plages = lambda t: [(a, z) for a, z in zip(*[iter([int(h) + int(m or 0) / 60 for h, m in re.findall(r'(\d+)h(\d\d)?', t)])] * 2)]
    for a in base['Agents'].values():
        for j, h, _, n in journees(base, a):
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


def test_l_equipe_voit_qui_travaille_jamais_pourquoi(base):
    """Ce que l'équipe lit de chacun : un horaire, ou rien. Un congé, une absence et un repos y sont pareils."""
    vrai = collections.defaultdict(dict); [vrai[a['Service'], j].__setitem__(a['id'], h) for a in base['Agents'].values() for j, h, _, n in journees(base, a) if h and not n]
    for c in base['Calendrier'].values():
        L = [l.split(' | ') for l in (c['Equipe'] or '').split('\n') if l]; assert all(len(l) == 3 and re.fullmatch(r'\d+( \d+){6}', l[2]) and l[1] == base['Agents'][int(l[0])]['Nom'] for l in L)
        for q in range(7):
            assert {int(l[0]): int(l[2].split()[q]) for l in L if l[2].split()[q] != '0'} == vrai[c['Service'], J(c['Lundi']) + dt.timedelta(days=q)], (c['Libelle'], q)


def test_une_seule_regle_des_repos():
    """La règle contrôle l'année d'une personne et essaie un remplacement : les deux formules portent le même texte, au signe près."""
    bloc = lambda f: f[f.index('# --- la règle'):f.index('# --- fin de la règle')]; assert bloc(formule('Agents', 'Alertes')) == bloc(formule('Calendrier', 'Remplacants')) and len(bloc(formule('Agents', 'Alertes'))) > 1500


def test_donnees_sans_personne_ni_motif():
    D = B['donnees_fictives']; assert all(re.fullmatch(r'Agent \d+', a['Nom']) for a in D['Agents']) and {a['Nature'] for a in D['Absences']} == {'Congé', 'Absence'} and not any('otif' in c for a in D['Absences'] for c in a)
    assert not any(c['id'].lower().startswith(('motif', 'nom_de_famille', 'matricule')) for t in B['tables'] for c in t['colonnes'])
    T = next(t for t in B['tables'] if t['id'] == 'Demandes'); assert {c['id'] for c in T['colonnes'] if c['type'] == 'Text'} == {'Libelle', 'Heures'}                                # une demande n'a pas de texte libre : personne n'y écrit une raison


def test_chacun_ne_voit_que_soi():
    """Un agent est « contributeur », avec sa ligne du planning : il ne lit que ses heures, n'écrit que ses demandes, et n'y répond pas lui-même. Aucune colonne ne laisse voir ce qu'on lui cache."""
    sys.path.insert(0, str(TYPES.parent.parent / 'scripts')); import fabriquer_base, poser_droits; b = fabriquer_base.etendre(B); D = B['droits']
    assert poser_droits.verifier(b) == [] and poser_droits.fuites(b) == [] and poser_droits.tables_saisies(b) == ['Demandes'] and D['reserve']['Demandes'] == ['Reponse', 'Repondu_le']
    # le menu d'un agent n'a que deux pages : les autres sont rattachées à une table qu'il ne lit pas, et Grist les retire
    rien = {x['table'] for x in D['cache'] if set(x) == {'table', 'a'} and x['a'] == ['Contributeur']}; assert [w['page'].split(' ', 1)[1] for w in B['widgets'] if w['table'] not in rien] == ['PLANNING D’UN AGENT', 'Règles du temps']
    assert {x['table'] for x in D['cache'] if x.get('hors_perimetre')} == {'Agents', 'Grille', 'Absences', 'Changements', 'Demandes'} and all(len(x) > 20 for x in D['assume'].values())


def test_chaque_seuil_a_son_texte():
    for r in B['donnees_fictives']['Reglages']:
        assert r['Source'] and re.fullmatch(r'\d{4}-\d\d-\d\d', r['Relu_le']) and (r['Cle'] in ('tolerance', 'equipe_visible') or r['Adresse'].startswith(('https://www.legifrance.gouv.fr/', 'https://www.courdecassation.fr/decision/'))), r['Regle']
