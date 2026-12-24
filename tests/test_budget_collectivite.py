# SPDX-License-Identifier: EUPL-1.2
"""De l'extraction financière à la base (preparer_budget.py) et la skill « budget-collectivite-grist », sans Grist ni réseau :
colonnes reconnues sous plusieurs vocabulaires, opérations d'ordre écartées, montants à la française, rien de perdu en silence,
aucun montant dans les messages, structure valable pour toute année, skill complète et à jour."""
import csv
import io
import json
import pathlib
import subprocess
import sys
import zipfile

import pytest

RACINE = pathlib.Path(__file__).resolve().parent.parent
SKILL = RACINE / 'construire-base-grist'
sys.path[:0] = [str(SKILL / 'scripts'), str(RACINE / 'budget-collectivite-grist')]
import assembler  # noqa: E402
import preparer_budget as pb  # noqa: E402

EXEMPLE = SKILL / 'assets/exemples/extraction-budget-fictive.csv'


def lancer(tmp_path, fichier, *options, annee=2027, script=SKILL / 'scripts/preparer_budget.py'):
    r = subprocess.run([sys.executable, str(script), str(fichier), '--annee', str(annee), '--date', f'{annee}-04-30', '--sortie', str(tmp_path / 's'), *options], capture_output=True, text=True, encoding='utf-8')
    return r, tmp_path / 's'


def lire_csv(f):
    return list(csv.DictReader(io.StringIO(f.read_text(encoding='utf-8-sig')), delimiter=';'))


def ecrire(tmp_path, titres, *lignes, nom='x.csv', encodage='utf-8', sep=';'):
    f = tmp_path / nom; f.write_text('\n'.join(sep.join(map(str, l)) for l in (titres, *lignes)), encoding=encodage); return f


def test_ville_fictive(tmp_path):
    r, s = lancer(tmp_path, EXEMPLE, '--organisation', 'Ville inventée')
    assert r.returncode == 0 and '43 lignes de crédits, 4 opération(s) d\'ordre écartée(s)' in r.stdout and 'Budget équilibré : oui' in r.stdout, r.stdout + r.stderr
    K = lire_csv(s / 'import/Cles.csv'); tot = lambda sens: sum(float(k['BP 2027'] or 0) for k in K if k['Sens'] == sens)
    assert tot('D') == tot('R') > 1e6 and len({k['Clé'] for k in K}) == len(K)
    assert any(k['Nature'] == '21831' for k in K)                                                       # le chapitre 21 (équipements) n'est pas le 021 (virement)
    b = json.loads((s / 'budget-2027.json').read_text(encoding='utf-8'))
    assert set(b['donnees_fictives']) == {'Organisation', 'Commissions', 'Politiques', 'Natures', 'Directions', 'Actions', 'Thematiques'}          # des listes, aucun montant
    assert b['donnees_fictives']['Organisation'][0]['Assemblee'] == 'Conseil municipal'
    pols = {p['Code'] for p in b['donnees_fictives']['Politiques']}
    assert all(a['Politique'] in pols and a['Code'].startswith(a['Politique']) for a in b['donnees_fictives']['Actions'])


def test_messages_sans_montant_ni_libelle(tmp_path):
    f = ecrire(tmp_path, ['Sens', 'Nature', 'Libellé', 'Service', 'Voté 2027', 'Engagé 2027'], ['D', 6156, 'ZZSECRET', 'YYSECRET', '987654,32', '12 345,67'], ['D', 6156, 'ZZSECRET2', 'YYSECRET', 'abc987654', ''], ['X', 1641, 'ZZSECRET3', 'YYSECRET', '55555', ''])
    r, s = lancer(tmp_path, f)
    assert r.returncode == 0 and not any(x in r.stdout + r.stderr for x in ('SECRET', '987', '12345', '55555', '345,67')), r.stdout
    assert 'montant illisible' in r.stdout and 'ni sens ni nature' in r.stdout and 'lignes 2' in r.stdout and 'lignes 3' in r.stdout                   # rien de perdu en silence
    assert '987 654,32' in (s / 'controle.md').read_text(encoding='utf-8')                                 # les totaux, sur le poste seulement


@pytest.mark.parametrize('titres', [
    ['Clé d\'imputation', 'Sens', 'Section', 'Action', 'Nature', 'BP 2027', 'Voté 2027', 'Engagé 2027', 'Réalisé 2027', '2026'],
    ['Code ligne', 'Dépense/Recette', 'Section budgétaire', 'Code opération', 'Compte', 'Budget primitif', 'Crédits ouverts', 'Montant engagé', 'Mandaté', 'CA 2026'],
    ['imputation', 'sens', 'section', 'programme', 'article', 'bp n', 'budget total', 'engage n', 'realise n', 'compte administratif 2026']])
def test_plusieurs_vocabulaires(tmp_path, titres):
    f = ecrire(tmp_path, titres, ['K1', 'Dépense', 'Fonctionnement', 'A0101', '6156 - Maintenance', '1 000,50', '1.100,50', '600', '(20)', '950'], ['K2', 'Recette', 'F', 'A0101', '74718', '1000.50', '1,100.50', '', '300', '900'], encodage='cp1252')
    r, s = lancer(tmp_path, f); assert r.returncode == 0, r.stdout
    a, b = lire_csv(s / 'import/Cles.csv')
    assert [float(a[c]) for c in ('BP 2027', 'Voté 2027', 'Engagé 2027', 'Payé 2027', 'Réalisé 2026')] == [1000.5, 1100.5, 600, -20, 950] and (a['Nature'], b['Voté 2027']) == ('6156', '1100.5')
    assert 'Maintenance' in (s / 'import/Natures.csv').read_text(encoding='utf-8-sig')


def test_doublons_et_cles_partagees(tmp_path):
    f = ecrire(tmp_path, ['Clé', 'Sens', 'Nature', 'Voté'], ['K1', 'D', 6156, 100], ['K1', 'D', 6156, 50], ['K1', 'R', 7067, 30], ['', '', '', ''])
    r, s = lancer(tmp_path, f); K = {k['Clé']: k for k in lire_csv(s / 'import/Cles.csv')}
    assert float(K['K1']['Voté 2027']) == 150 and K['K1']['Sens'] == 'D' and [k['Sens'] for c, k in K.items() if c != 'K1'] == ['R'] and 'réunie(s)' in r.stdout


def test_colonne_a_designer_et_refus(tmp_path):
    f = ecrire(tmp_path, ['Sens', 'Nature', 'Libellé', 'Zut'], ['D', 6156, 'a', 10])
    r, _ = lancer(tmp_path, f); assert r.returncode == 2 and 'Aucune colonne de budget' in r.stdout
    r, s = lancer(tmp_path, f, '--colonne', 'vote=Zut'); assert r.returncode == 0 and lire_csv(s / 'import/Cles.csv')[0]['Voté 2027'] == '10.0'
    r, _ = lancer(tmp_path, f, '--colonne', 'vote=Absente'); assert r.returncode == 2 and 'Absente' in r.stdout
    r, _ = lancer(tmp_path, ecrire(tmp_path, ['a', 'b'], [1, 2], nom='y.csv')); assert r.returncode == 2 and 'Ligne de titres introuvable' in r.stdout


def test_repartition_reprise(tmp_path):
    _, s = lancer(tmp_path, EXEMPLE); L = lire_csv(s / 'repartition.csv')
    for l in L:
        l['Commission'] = 'A · Écoles' if l['Action'].startswith('F2') else 'G · Finances'; l['Thématique'] = 'Cantines' if l['Action'] == 'F281' else l['Thématique']
    f = tmp_path / 'r.csv'
    with open(f, 'w', encoding='cp1252', newline='') as h:                                                       # comme Excel l'enregistre
        w = csv.DictWriter(h, L[0], delimiter=';'); w.writeheader(); w.writerows(L[1:])                               # et une ligne a été effacée
    r, s = lancer(tmp_path, EXEMPLE, '--repartition', str(f)); assert r.returncode == 0 and '1 action(s) absente(s)' in r.stdout, r.stdout
    assert {c['Code']: c['Nom'] for c in lire_csv(s / 'import/Commissions.csv')} == {'A': 'Écoles', 'G': 'Finances'}
    T = {(t['Commission'], t['Thématique']): t['Débuts de codes d’action'] for t in lire_csv(s / 'import/Thematiques.csv')}
    assert T[('A', 'Cantines')] == 'F281' and 'F281' not in T[('A', 'Enseignement et formation')]


@pytest.mark.parametrize('annee', [2025, 2027, 2030])
def test_autres_annees(tmp_path, annee):
    f = ecrire(tmp_path, ['Sens', 'Nature', f'Voté {annee}', f'Engagé {annee}', f'CA {annee - 1}', f'CA {annee - 9}'], ['D', 6156, 10, 5, 9, 7])
    r, s = lancer(tmp_path, f, annee=annee); assert r.returncode == 0 and f'Realise_{annee - 9}' in r.stdout, r.stdout             # trop ancien pour la base : dit
    b = json.loads((s / f'budget-{annee}.json').read_text(encoding='utf-8')); C = {c['id'] for t in b['tables'] if t['id'] == 'Cles' for c in t['colonnes']}
    assert {f'Engage_{annee}', f'BP_{annee - 1}', f'Realise_{annee - 8}', f'Propose_{annee + 1}'} <= C and f'Engage_{annee + 1}' not in C


def test_classeur_excel(tmp_path):
    openpyxl = pytest.importorskip('openpyxl'); w = openpyxl.Workbook(); f = w.active
    f.append(['Extraction']); f.append([]); f.append(['Sens', 'Article', 'Fonction', 'Budget total', 'Engagé']); f.append(['Dépense', 60612, 212, 1234.5, None]); w.save(tmp_path / 'x.xlsx')
    r, s = lancer(tmp_path, tmp_path / 'x.xlsx'); assert r.returncode == 0, r.stdout
    k = lire_csv(s / 'import/Cles.csv')[0]; assert (k['Nature'], k['Action'], k['Voté 2027']) == ('60612', 'F212', '1234.5')


def test_skill_a_jour_et_autonome(tmp_path):
    """Le .skill livré correspond à ses sources et suffit à lui seul."""
    z = zipfile.ZipFile(assembler.SORTIE); noms = {n.split('/', 1)[1]: z.read(n) for n in z.namelist()}
    assert noms == assembler.contenu(), 'relancer python3 budget-collectivite-grist/assembler.py'
    z.extractall(tmp_path); d = tmp_path / 'budget-collectivite-grist'; t = (d / 'SKILL.md').read_text(encoding='utf-8')
    assert t.startswith('---\nname: budget-collectivite-grist\n') and len(t.split('description: ')[1].split('\n')[0]) < 1024
    import re
    for f in re.findall(r'`((?:assets|scripts|references)/[\w./-]+)', t):
        assert (d / f).exists(), f
    r, _ = lancer(tmp_path, d / 'assets/exemples/extraction-budget-fictive.csv', script=d / 'scripts/preparer_budget.py'); assert r.returncode == 0, r.stdout + r.stderr
