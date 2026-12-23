# SPDX-License-Identifier: EUPL-1.2
"""Outil du navigateur « Préparer un import Grist » : mêmes résultats que scripts/preparer_import.py sur les mêmes fichiers,
parcours complet à l'écran (classeur Excel, choix à la main, ZIP), valeur piégée jamais exécutée, aucune connexion."""
import csv
import datetime as dt
import io
import random
import sys
import zipfile

import pytest

from test_outils_navigateur import LIVRES, ouvrir, version
from test_reprise import SC, lancer, modele_maintenance

pw = pytest.importorskip('playwright.sync_api')
openpyxl = pytest.importorskip('openpyxl')
sys.path.insert(0, str(SC))
import preparer_import as PY  # noqa: E402

FICHIER, APPLI = 'preparer-import-grist.html', 'preparer-import-grist'
SITES = ('Nom;Commune;Actif\nCollège Les Tilleuls (démo) ;Bourg-Test;Oui\nCOLLEGE  LES TILLEULS (DEMO);Autre-Test;x\nCollège du Lac (démo);Ville-Test;peut-être\n'
         'Gymnase Est (démo)\u200b;Ville-Test;non\nGymnase Est (démo);Ville-Test;non\n;;\n')
EQUIP = ('Site,Repère,Famille,Mise en service,Coût,Nombre,Âge,Observations\n'
         'Gymnase Est (démo),P 12,ascenseurs,12/03/2024,"1 234,50 €",2,,RAS\ngymnase est (demo),EXT 1,extincteur,12 janvier 2024,1.234,1,,\n'
         'Collège du Lac (démo),EXT 2,Extincteurs,45000,300,"2,5",,\nGymnase Nord (démo),A1,Ascenseurs,31/02/2024,environ 300,1,,\n'
         'Collège Les Tilleuls (démo),D1,Désenfumage,bientôt,10,1,,\nGymnase Est (démo),P 12,ascenseurs,12/03/2024,"1 234,50 €",2,,RAS\n'
         'Gymnase Est (démo),p-12,Ascenseurs,2024-03-12,,1,,\nCollÃ¨ge du Lac (dÃ©mo),EXT 3,Extincteurs,1/3/24,0,1,,\n')


def lire(octets, sep):
    return list(csv.reader(io.StringIO(octets.decode('utf-8-sig')), delimiter=sep))


def attendre(pg, condition):
    """La politique de sécurité de la page interdit wait_for_function (eval) : on interroge la page à la place."""
    for _ in range(100):
        if pg.evaluate(condition):
            return
        pg.wait_for_timeout(50)
    raise AssertionError('jamais vrai : ' + condition)


def nouvelle_page(p, moteur):
    return ouvrir(p, moteur, FICHIER, APPLI, version('preparer-import'))


@pytest.mark.parametrize('moteur', ['chromium', 'firefox'])
def test_memes_resultats_que_le_script(tmp_path, moteur):
    g = tmp_path / 'modele.grist'; modele_maintenance(g)
    (tmp_path / 'Sites.csv').write_text(SITES, encoding='utf-8')
    (tmp_path / 'Equipements.csv').write_bytes(EQUIP.encode('utf-8'))
    r = lancer(SC / 'preparer_import.py', g, tmp_path / 'Equipements.csv', tmp_path / 'Sites.csv', '--sortie', tmp_path / 'pret', '--cle', 'Equipements=Site+Repère')
    assert r.returncode == 1
    with pw.sync_playwright() as p:
        nav, pg, journal = nouvelle_page(p, moteur)
        pg.set_input_files('#fichier-modele', str(g))
        pg.set_input_files('#fichier-donnees', [str(tmp_path / 'Equipements.csv'), str(tmp_path / 'Sites.csv')])
        pg.wait_for_selector('#etape-tables:not([hidden])')
        assert pg.eval_on_selector_all('#liste-fichiers select', 'e => e.map(x => x.value)') == ['Equipements', 'Sites']
        pg.click('#lancer'); pg.wait_for_selector('#resultats:not([hidden])')
        pg.select_option('#cle-1-0', label='Site'); pg.wait_for_selector('#cle-1-1')
        pg.select_option('#cle-1-1', label='Repère')
        attendre(pg, "window.__preparer.S.R.problemes.some(p => p[2] === 'doublon de clé')")
        with pg.expect_download() as d:
            pg.click('#telecharger')
        z = zipfile.ZipFile(d.value.path())
        assert not journal, journal
        nav.close()
    noms = z.namelist()
    assert noms == ['1_Sites.csv', '2_Equipements.csv', 'preparation.md', 'a_corriger.csv', 'correspondances.csv']
    for n, t in ((noms[0], 'Sites'), (noms[1], 'Equipements')):
        assert lire(z.read(n), ',') == lire((tmp_path / 'pret' / f'{t}.csv').read_bytes(), ','), t
    assert sorted(lire(z.read('a_corriger.csv'), ';')) == sorted(lire((tmp_path / 'pret' / 'a_corriger.csv').read_bytes(), ';'))
    assert sorted(lire(z.read('correspondances.csv'), ';')) == sorted(lire((tmp_path / 'pret' / 'correspondances.csv').read_bytes(), ';'))
    rapport = z.read('preparation.md').decode()
    for nom in ('Tilleuls', 'Lac', 'Gymnase', 'P 12', 'environ', 'bientôt', 'peut-être'):            # aucune valeur des données dans le rapport
        assert nom not in rapport, nom
    assert 'Sites → Equipements' in rapport and f'**{sum(1 for x in lire((tmp_path / "pret" / "a_corriger.csv").read_bytes(), ";")[1:] if x[4] in PY.GRAVES)} point(s)' in rapport


def test_memes_regles_valeur_par_valeur():
    """Dates, nombres, nettoyage et ressemblances : le script et la page doivent rendre la même chose, y compris sur des cas tordus."""
    al = random.Random(12)
    dates = ['12/03/2024', '1/3/24', '1-3-75', '31/02/2024', '2024-3-1', '2024-02-29 10:30', '2023-02-29', '45000', '45000.0', '45000.5', '19999', '80000', '80001', '1er mars 2024', 'mars 2024', '3 févr. 24', '12 aout 2023',
             '00/05/2024', '12.03.2024', '12 03 2024', 'demain', '12/2024', '0000-01-01', '9999-12-31', '12/03/2024 14:00', '2024/3/1T00:00', 'sept 2023', '32 mars 2024', '1/1/1850']
    nombres = ['1 234,50 €', '1.234', '1.234,5', '1,234', '1,234.5', '12,5', '-3', '+4', '0', '-0', '3 h', '12 %', '45 kg', '12 m²', '1e5', 'nan', 'inf', '', '.5', '5.', '1 000 000', '12 HT', '1,2,3', '--3', 'environ 3', '1_000',
               '0,1', '123456789012', '3.10', '2 euros', '2 EUR']
    dates += [f'{al.randint(0, 33)}{s}{al.randint(0, 13)}{s}{al.choice([al.randint(0, 99), al.randint(1890, 2060)])}' for s in '/-. ' for _ in range(40)]
    nombres += [f'{al.choice(["", "-"])}{al.randint(0, 9999)}{al.choice([".", ",", " ", ""])}{al.randint(0, 9999)}{al.choice(["", " €", " h", "x"])}' for _ in range(150)]
    textes = ['  a  b ', 'CollÃ¨ge dÃ©mo', 'l’Ã©cole', 'dâ€™eau', 'Ã', 'Ã©€Ā', 'a\u00a0b\u202fc\u200b', 'a\tb\nc', 'Ã©t\u0081', 'NoÃ«l', 'Ã\u00a0 vendre']
    listes = ['Extincteurs', 'Ascenseurs', 'Désenfumage', 'Chauffage', 'Ventilation', 'Alarme incendie', 'Alarme intrusion', 'Bon état', 'Bon-Etat', 'Moyen']
    mots = ['extincteur', 'Ascenceur', 'ascenseurs', 'DESENFUMAGE', 'alarme', 'alarme incendi', 'alarme intrusions', 'bon etat', 'moyens', 'moyenne', 'chaufage', 'ventilateur', 'zzz', '']
    mots += [''.join(c for c in al.choice(listes) if al.random() > .15) for _ in range(150)]
    attendu = {'d': [[x[0].isoformat() if x[0] else None, x[1]] for x in map(PY.lire_date, dates)],
               'n': [list(PY.lire_nombre(v, e)) for v in nombres for e in (False, True)],
               't': [list(PY.nettoyer(v)) for v in textes], 'p': [list(PY.proposer(m, listes)) for m in mots]}
    with pw.sync_playwright() as p:
        nav, pg, _ = nouvelle_page(p, 'chromium')
        lu = pg.evaluate("""([d, n, t, m, l]) => ({ d: d.map(v => { const r = PI.lireDate(v); return [r[0] ? r[0].iso : null, r[1]]; }),
            n: n.flatMap(v => [PI.lireNombre(v, false), PI.lireNombre(v, true)]), t: t.map(PI.nettoyer), p: m.map(x => PI.proposer(x, l)) })""", [dates, nombres, textes, mots, listes])
        nav.close()
    for k, cas in (('d', dates), ('n', [v for v in nombres for _ in (0, 1)]), ('t', textes), ('p', mots)):
        ecarts = [(c, a, b) for c, a, b in zip(cas, attendu[k], lu[k]) if a != b]
        assert not ecarts, ecarts[:8]


def test_parcours_excel_et_valeur_piegee(tmp_path):
    """Un classeur de deux feuilles, titres sous une ligne d'intitulé, liens résolus entre feuilles, choix à la main, reprise des choix."""
    g = tmp_path / 'modele.grist'; modele_maintenance(g)
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Sites'
    for l in (['Liste fictive des sites'], [], ['Nom', 'Commune', 'Actif'], ['Gymnase Est (démo)', 'Ville-Test', 'oui'], ['<img src=x onerror=window.__xss=1>', 'Ville-Test', 'non']):
        ws.append(l)
    w2 = wb.create_sheet('Matériel')
    for l in (['Site', 'Repère', 'Famille', 'Mise en service', 'Coût', 'Nombre'], ['Gymnase Est', '=1+1', 'Extincteur', dt.date(2024, 3, 12), 1234.5, 2], ['gymnase est (démo)', '-a', 'Ascenseurs', '', '', 1]):
        w2.append(l)
    w2['D2'].number_format = 'DD/MM/YYYY'; w2['B2'].data_type = 's'
    wb.create_sheet('Vide'); wb.save(tmp_path / 'donnees.xlsx')
    with pw.sync_playwright() as p:
        nav, pg, journal = nouvelle_page(p, 'chromium')
        pg.set_input_files('#fichier-donnees', str(tmp_path / 'donnees.xlsx'))                      # dans le désordre : les données avant la base
        assert pg.is_disabled('#lancer')
        pg.set_input_files('#fichier-modele', str(g)); pg.wait_for_selector('#table-1')
        assert pg.input_value('#table-0') == 'Sites' and pg.input_value('#titres-0') == '3' and pg.input_value('#table-1') == '' and pg.locator('.fichier').count() == 2
        pg.select_option('#table-1', 'Sites'); pg.click('#lancer')
        assert 'Deux feuilles' in pg.inner_text('#erreur')
        pg.select_option('#table-1', 'Equipements'); pg.click('#lancer'); pg.wait_for_selector('#accepter')
        assert 'à décider' in pg.inner_text('.bloque')
        assert pg.evaluate("window.__preparer.S.R.tables.Equipements[2][0]") == 'Gymnase Est (démo)'
        pg.click('#accepter'); attendre(pg, "document.activeElement.id === 'titre-resultats'")
        reste = pg.evaluate("window.__preparer.S.R.graves")
        if reste:                                                                                      # « Gymnase Est » est trop court pour être proposé : choix à la main
            i = pg.locator('[id^=val-]').evaluate_all("e => e.findIndex(x => !x.value)")
            pg.select_option(f'#val-{i}', 'Gymnase Est (démo)')
        pg.wait_for_selector('.pret')
        F = pg.evaluate('window.__preparer.fichiersPrets()')
        assert F['2_Equipements.csv'].splitlines()[1] == 'Gymnase Est (démo),=1+1,Extincteurs,2024-03-12,1234.5,2'
        assert pg.evaluate('window.__xss') is None and not journal, journal
        (tmp_path / 'correspondances.csv').write_text(F['correspondances.csv'], encoding='utf-8')
        pg.evaluate('() => { window.__preparer.S.retenues = {}; }')
        pg.set_input_files('#fichier-donnees', str(tmp_path / 'correspondances.csv')); attendre(pg, "document.querySelector('#statut').textContent.includes('repris')")
        pg.click('#lancer'); pg.wait_for_selector('.pret')
        pg.set_viewport_size({'width': 390, 'height': 800})
        assert pg.evaluate('document.documentElement.scrollWidth') <= 390
        nav.close()


def test_fichiers_refuses_avec_un_message_clair(tmp_path):
    g = tmp_path / 'modele.grist'; modele_maintenance(g)
    (tmp_path / 'faux.grist').write_text('bonjour'); (tmp_path / 'abime.xlsx').write_bytes(b'PK\x03\x04abc')
    with pw.sync_playwright() as p:
        nav, pg, _ = nouvelle_page(p, 'chromium')
        pg.set_input_files('#fichier-modele', str(tmp_path / 'faux.grist'))
        pg.wait_for_selector('#erreur:not([hidden])'); assert 'n’est pas un document Grist' in pg.inner_text('#erreur')
        pg.set_input_files('#fichier-donnees', [str(tmp_path / 'abime.xlsx'), str(g)])
        attendre(pg, "document.querySelector('#erreur').textContent.includes('illisible')")
        assert 'premier cadre' in pg.inner_text('#erreur')
        nav.close()
