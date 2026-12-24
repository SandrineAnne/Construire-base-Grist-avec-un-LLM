# SPDX-License-Identifier: EUPL-1.2
"""De l'extraction à une base remplie, puis mise à jour, dans un VRAI Grist de test (jamais la production).
Les chiffres changent, ce que les humains ont corrigé ou saisi reste, et une extraction douteuse n'écrit rien.
Sauté sans GRIST_URL, GRIST_CLE et GRIST_ESPACE."""
import csv
import json
import os
import pathlib
import re
import subprocess
import sys
import urllib.request

import pytest

BASE, CLE, ESPACE = os.environ.get('GRIST_URL', '').rstrip('/'), os.environ.get('GRIST_CLE'), os.environ.get('GRIST_ESPACE')
pytestmark = pytest.mark.skipif(not (BASE and CLE and ESPACE), reason='GRIST_URL, GRIST_CLE et GRIST_ESPACE absents : test réservé à un Grist de test')
SKILL = pathlib.Path(__file__).resolve().parent.parent / 'construire-base-grist'
EXEMPLE = SKILL / 'assets/exemples/extraction-budget-fictive.csv'


def api(methode, chemin, corps=None):
    q = urllib.request.Request(BASE + '/api' + chemin, data=json.dumps(corps).encode() if corps is not None else None, method=methode, headers={'Authorization': 'Bearer ' + CLE, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(q, timeout=60) as r:
        return json.loads(r.read() or b'null')


def lignes(doc, t):
    return [dict(r['fields'], id=r['id']) for r in api('GET', f'/docs/{doc}/tables/{t}/records')['records']]


def lancer(tmp_path, fichier, date, *options, annee='2027'):
    r = subprocess.run([sys.executable, str(SKILL / 'scripts/preparer_budget.py'), str(fichier), '--annee', annee, '--date', date, '--sortie', str(tmp_path / 's'), '--serveur', BASE, *options], capture_output=True, text=True, encoding='utf-8', env=dict(os.environ, GRIST_API_KEY=CLE), timeout=300)
    return r.returncode, r.stdout + r.stderr


def test_creer_puis_mettre_a_jour(tmp_path):
    code, t = lancer(tmp_path, EXEMPLE, '2027-04-30', '--espace', ESPACE); doc = re.search(r'/doc/(\w+)', t)
    assert code == 0 and 'identiques à l\'extraction' in t and doc, t
    doc = doc[1]
    try:
        K0 = {k['Cle']: k for k in lignes(doc, 'Cles')}; assert len(K0) == 43 and len(lignes(doc, 'Budgets')) == 3
        # des humains travaillent dans la base
        c = next(k for k in K0.values() if k['Nature'] and k['Descriptif'] == 'Fête de la musique'); p = next(k for k in K0.values() if k['Descriptif'] == 'Tonte et élagage')
        api('PATCH', f'/docs/{doc}/tables/Cles/records', {'records': [{'id': c['id'], 'fields': {'Descriptif': 'Fête de la musique et bal', 'Direction': 1}}]})
        api('POST', f'/docs/{doc}/tables/Propositions/records', {'records': [{'fields': {'Budget': 2, 'Ligne': p['id'], 'Objet': 'Essai', 'Ajustement_demande': 5000}}]})
        x = lignes(doc, 'Propositions')[0]; assert x['Direction'] == p['Direction'] and x['Montant_demande'] == p['Vote_2027'] + 5000 and x['Etat'] == 'Brouillon'
        # l'extraction du mois suivant : un montant change, une ligne disparaît, une autre arrive
        with open(EXEMPLE, encoding='cp1252', newline='') as f:
            L = list(csv.reader(f, delimiter=';'))
        h = L[2]; i = {n: h.index(n) for n in h}
        for l in L[3:]:
            if l[i['Libellé']] == 'Tonte et élagage':
                l[i['Mandaté']] = '77 777,77'
        L = L[:3] + [l for l in L[3:] if l[i['Libellé']] != 'Achat de livres']
        neuve = list(L[3]); neuve[i['Article']], neuve[i['Libellé article']], neuve[i['Fonction']], neuve[i['Libellé fonction']], neuve[i['Libellé']], neuve[i['Budget total']] = '6184', 'Formation', '930', 'Ligne nouvelle', 'Formation des agents', '1 234,00'
        f2 = tmp_path / 'mai.csv'
        with open(f2, 'w', encoding='cp1252', newline='') as f:
            csv.writer(f, delimiter=';').writerows(L + [neuve])
        code, t = lancer(tmp_path, f2, '2027-05-31', '--doc', doc, '--simulation'); assert code == 0 and 'rien n\'a été écrit' in t and '1 nouvelle(s), 1 modifiée(s), 1 disparue(s)' in t, t
        assert {k['Cle']: k for k in lignes(doc, 'Cles')}[p['Cle']]['Realise_2027'] == p['Realise_2027']                                      # l'essai à blanc n'écrit rien
        code, t = lancer(tmp_path, f2, '2027-05-31', '--doc', doc); assert code == 0 and 'identiques à l\'extraction' in t, t
        K = {k['Cle']: k for k in lignes(doc, 'Cles')}; livres = next(k for k in K.values() if k['Descriptif'] == 'Achat de livres'); formation = next(k for k in K.values() if k['Descriptif'] == 'Formation des agents')
        assert len(K) == 44 and K[p['Cle']]['Realise_2027'] == 77777.77 and (livres['Vote_2027'], livres['Engage_2027']) == (0, 0) and livres['Realise_2026'] > 0     # l'historique reste
        assert (K[c['Cle']]['Descriptif'], K[c['Cle']]['Direction']) == ('Fête de la musique et bal', 1) and len(lignes(doc, 'Propositions')) == 1               # le travail humain reste
        assert formation['Action'] and formation['Thematique'] and formation['Vote_2027'] == 1234
        assert [c['Date_arrete'] for c in lignes(doc, 'Chargements')] == sorted(c['Date_arrete'] for c in lignes(doc, 'Chargements')) and len(lignes(doc, 'Chargements')) == 2
        # le même fichier une seconde fois ne change rien ; un fichier douteux est refusé
        avant = lignes(doc, 'Cles'); code, t = lancer(tmp_path, f2, '2027-05-31', '--doc', doc); assert code == 0 and '0 nouvelle(s), 0 modifiée(s), 0 disparue(s)' in t and lignes(doc, 'Cles') == avant
        court = tmp_path / 'court.csv'
        with open(court, 'w', encoding='cp1252', newline='') as f:
            csv.writer(f, delimiter=';').writerows(L[:12])
        for fichier, date, an, motif in ((court, '2027-06-30', '2027', 'beaucoup moins de lignes'), (EXEMPLE, '2027-01-31', '2027', 'plus ancienne'), (EXEMPLE, '2028-01-31', '2028', 'année')):
            code, t = lancer(tmp_path, fichier, date, '--doc', doc, *(['--colonne', 'vote=Budget total'] if an == '2028' else []), annee=an); assert code == 2 and motif in t, t
        assert lignes(doc, 'Cles') == avant and len(lignes(doc, 'Historique')) == 10                                     # cinq directions, deux dates
    finally:
        api('DELETE', f'/docs/{doc}')
