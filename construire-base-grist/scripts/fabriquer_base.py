# SPDX-License-Identifier: EUPL-1.2
"""Fabrique une base Grist COMPLÈTE à partir d'un seul fichier : tables, formules, listes en couleur, guichet, tableaux de
bord, menu rangé et données fictives. C'est le code qui reconstruit chacune des bases de assets/bases-types/.

Usage :
  export GRIST_API_KEY=...            (Windows : set GRIST_API_KEY=... ; dans Grist : Profil > Clé d'API)
  python3 fabriquer_base.py ../assets/bases-types/subventions.json --serveur https://docs.getgrist.com --espace 12345
          [--nom "Suivi des subventions"] [--sans-donnees] [--sortie subventions.grist] [--supprimer] [--cafile certificat.pem]

  python3 fabriquer_base.py ../assets/bases-types/subventions.json --controle      sans réseau ni clé : vérifie le fichier

  --sans-donnees  la structure et les widgets, sans les données fictives (les tables de listes gardent les leurs)
  --sortie        télécharge le document fabriqué, sans historique, prêt à transmettre
  --supprimer     supprime ensuite le document du serveur (pour ne garder que le fichier téléchargé)

Pour sa propre base : copier le fichier le plus proche, changer les tables, les textes du guichet et les données fictives,
puis --controle. Le fichier contient :
  base, resume, a_essayer, mots_cles   le nom et la présentation
  tables             format de valider_schema.py (types, formules, choix, couleurs, unite : "€")
  widgets            une page par widget : { page, modele (assets/widgets-modeles/), table, config (remplace ou complète CONFIG) }
                     modele avec un dossier (« ma-base/ecran.html ») : écran propre à cette base, rangé à côté du .json ; « icone » choisit le signe du menu
                     ou un écran : { page, ecran, table, dans } ; « ecran » est un réglage du moteur assets/ecrans/ (« ma-base/dossiers.js », à côté
                     du .json, ou « entretenir.js », commun à toutes les bases) ; « dans: 1 » range la page sous la précédente
  menu.sans_tableaux true : aucun tableau dans le menu, chaque geste a son écran (la règle : references/ecrans.md)
  menu.premier       sinon : les tables laissées au premier niveau ; les autres sont rangées sous « Pour aller plus loin »
  taille             qui s'en sert : "seul" (une personne : ni profils, ni page « Gérer la base »), "equipe" (quelques personnes, sans service informatique)
                     ou "organisation" (par défaut). Elle décide des pages, des contrôles et des fiches (references/gerer-la-base.md)
  equipe             les fonctions de l'équipe, jamais des noms : ["Instruction", …] ; pour une personne seule, ["Moi"] suffit
  controles          ce qui doit rester vrai : { cle, controle, que_faire, gravite, formule } ; la formule rend la liste de ce qui cloche
  entretien          les gestes à refaire : { geste, pourquoi, comment, tous_les, fonction, suppleant, fait_le }
                     Ces trois clés fabriquent les tables de « Entretenir la base », et une colonne « Exemple » qui permet de tout effacer d'un clic
  donnees_fictives   { Table: [ { Colonne: valeur } ] } ; pour une référence : numéro de ligne (1, 2…) ou texte de la colonne clé ;
                     pour une date : AAAA-MM-JJ, "J-12" (il y a 12 jours) ou "S+1.3" (mercredi de la semaine prochaine) ;
                     pour une pièce jointe : "fichier:chemin" (relatif au fichier de la base)
  droits             facultatif, lu par poser_droits.py : qui modifie quoi (aucune règle n'est posée ici)
Ne jamais y mettre de données réelles. Bibliothèque standard Python uniquement.
"""
import argparse
import datetime as dt
import functools
import importlib.util
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import unicodedata
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from creer_base_grist import Grist  # noqa: E402

ICI = pathlib.Path(__file__).resolve().parent
MODELES = ICI.parent / 'assets' / 'widgets-modeles'
BASES = ICI.parent / 'assets' / 'bases-types'
ECRANS = ICI.parent / 'assets' / 'ecrans'
SITE = 'https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/bases/'       # les écrans publiés, pour la mise à jour en un clic
# Icônes Unicode 6.0 au plus : les plus récentes s'affichent en carré vide sur les postes anciens.
ICONES = {'guichet.html': '🏠', 'indicateurs.html': '📊', 'statistiques.html': '📊', 'tableau-de-bord.html': '📊', 'carte-etiquettes.html': '📍',
          'carte-seances.html': '📍', 'planning-equipe.html': '📅', 'fiche-selection.html': '📋', 'analyseur-pdf.html': '📄', 'formulaire-saisie.html': '✏',
          'referentiel': '🔒', 'objet': '📁', 'evenement': '📝', 'suivi': '⏰', 'alerte': '⚠', 'document': '📄'}
CONFIG_REMPLACEE = {'guichet.html'}                      # CONFIG remplacé en entier ; pour les autres modèles, complété
SANS_CONFIG = {'tableau-de-bord.html', 'carte-etiquettes.html', 'fiche-selection.html', 'analyseur-pdf.html', 'formulaire-saisie.html'}
TECHNIQUES = {'Modeles_import': [('Titres', 'Text'), ('Cible', 'Text'), ('Correspondance', 'Text')],
              'Imports': [('Date_import', 'Date'), ('Fichier', 'Text'), ('Dossier', 'Text'), ('Empreinte', 'Text'), ('Bilan', 'Text'), ('Verifie', 'Bool')]}


TAILLES = ('seul', 'equipe', 'organisation')
PROFILS = {'Gestionnaire': 'orange', 'Responsable': 'bleu', 'Contributeur': 'vert', 'Lecteur': 'gris'}     # les mêmes que dans poser_droits.py
# Deux contrôles de plus dans chaque base. Ils comptent, sans jamais citer une adresse : tout le monde lit cette page.
GESTION = [
    {'cle': 'gestion', 'controle': 'Deux personnes au moins tiennent la base', 'que_faire': '« Gérer la base » : donner le profil « Gestionnaire » à une seconde personne.', 'gravite': 'À suivre',
     'formule': 'n = len(Acces.lookupRecords(Profil="Gestionnaire"))\nreturn [] if n > 1 else ["une seule personne, et personne pour la remplacer"] if n else ["personne"]'},
    {'cle': 'acces', 'controle': "Chaque personne n'est inscrite qu'une fois, avec un profil", 'que_faire': '« Gérer la base » : compléter le profil, fermer l\'accès en double.', 'gravite': 'À corriger',
     'formule': 'L = [(a.Courriel or "").strip().lower() for a in Acces.all]\nn, d = len([a for a in Acces.all if not a.Profil]), len(L) - len(set(L))\nreturn (["sans profil : %d" % n] if n else []) + (["en double : %d" % d] if d else [])'}]


def gerer(b, D):
    """Les deux tables de « Gérer la base » : qui a accès, et ce qui doit évoluer. Leurs lignes d'exemple viennent des fonctions de l'équipe."""
    propre = lambda v: v.replace("'", '’'); court = lambda t: re.sub(r'[^a-z]+', '-', unicodedata.normalize('NFKD', t.replace('’', "'").lower()).encode('ascii', 'ignore').decode()).strip('-')
    per = ((b.get('droits') or {}).get('perimetre') or {}).get('table'); situation = {'Sans profil': 'rouge', 'À inviter': 'orange', 'À jour': 'vert'}; etat = {'À étudier': 'orange', 'Retenue': 'bleu', 'Faite': 'vert', 'Écartée': 'gris'}
    b['tables'] += [
        {'id': 'Acces', 'role': 'objet', 'libelle': 'Accès', 'description': 'Qui a accès, et avec quel profil. Une personne absente de cette liste ne voit rien, une fois les droits posés.', 'colonnes': [
            {'id': 'Courriel', 'libelle': 'Adresse de connexion', 'type': 'Text', 'cle': True}, {'id': 'Profil', 'libelle': 'Profil', 'type': 'Choice', 'choix': list(PROFILS), 'couleurs': PROFILS},
            *([{'id': 'Perimetre', 'libelle': 'Périmètre', 'type': 'Ref:' + per}] if per else []), {'id': 'Fonction', 'libelle': 'Fonction', 'type': 'Ref:Equipe'}, {'id': 'Invite_le', 'libelle': 'Invitée dans Grist le', 'type': 'Date'},
            {'id': 'Situation', 'libelle': 'Situation', 'type': 'Choice', 'choix': list(situation), 'couleurs': situation, 'formule': '"Sans profil" if not $Profil else "À jour" if $Invite_le else "À inviter"'}]},
        {'id': 'Evolutions', 'role': 'evenement', 'libelle': 'Demandes d’évolution', 'description': 'Ce que l’équipe voudrait voir changer dans la base, et ce qui a été décidé.', 'colonnes': [
            {'id': 'Demande', 'libelle': 'La demande', 'type': 'Text', 'cle': True}, {'id': 'Precision', 'libelle': 'Un exemple, inventé', 'type': 'Text'}, {'id': 'Fonction', 'libelle': 'Qui le demande', 'type': 'Ref:Equipe'},
            {'id': 'Demandee_le', 'libelle': 'Demandée le', 'type': 'Date'}, {'id': 'Etat', 'libelle': 'État', 'type': 'Choice', 'choix': list(etat), 'couleurs': etat}, {'id': 'Suite', 'libelle': 'Ce qui a été décidé', 'type': 'Text'}]}]
    revoir = next((e for e in b['entretien'] if 'accès' in e['geste']), b['entretien'][0]); tiennent = [b['equipe'][f - 1] if isinstance(f, int) else f for f in (revoir.get('fonction'), revoir.get('suppleant')) if f]
    tenus = (b.get('droits') or {}).get('profils', {})                     # une fonction dont le profil ne se devine pas à son nom
    D['Acces'] = [{'Courriel': court(f) + '@exemple.fr', 'Profil': 'Gestionnaire' if f in tiennent else tenus.get(f) or ('Responsable' if f.startswith('Responsable') else 'Contributeur'), 'Fonction': propre(f), 'Invite_le': 'J-60', **({'Perimetre': 1} if per and f not in tiennent and f not in tenus and not f.startswith('Responsable') else {})} for f in b['equipe']] \
        + (b.get('droits') or {}).get('acces', []) + [{'Courriel': 'direction@exemple.fr', 'Profil': 'Lecteur'}]
    D['Evolutions'] = b.pop('evolutions', None) or [{'Demande': 'Voir les retards site par site', 'Precision': 'Site A : 3 retards. Site B : aucun.', 'Fonction': propre(b['equipe'][0]), 'Demandee_le': 'J-12', 'Etat': 'Retenue', 'Suite': 'À faire avec la prochaine mise à jour.'},
                       {'Demande': 'Ajouter le numéro de téléphone', 'Fonction': propre(b['equipe'][-1]), 'Demandee_le': 'J-3', 'Etat': 'À étudier'}]


def etendre(base):
    """Ajoute à la description ce que « equipe », « controles » et « entretien » résument : les tables d'« Entretenir la base » et de « Gérer la base », et la colonne « Exemple »."""
    if 'controles' not in base:
        return base
    b = json.loads(json.dumps(base)); D = b.setdefault('donnees_fictives', {}); seul = b.get('taille') == 'seul'
    b.setdefault('equipe', ['Moi'] if seul else ['À nommer'])               # « À nommer » : le contrôle le refuse
    if not seul:
        gerer(b, D)
    exemples = [t for t in b['tables'] if t.get('role') != 'referentiel']
    for t in exemples:
        t['colonnes'].append({'id': 'Exemple', 'libelle': 'Exemple inventé', 'type': 'Bool'})
        for l in D.get(t['id'], []):
            l['Exemple'] = True
    texte = lambda i, l: {'id': i, 'libelle': l, 'type': 'Text'}; corps = []
    noms = [(t['id'], next((c['id'] for c in t['colonnes'] if c.get('cle')), t['colonnes'][0]['id'])) for t in exemples]
    C = b['controles'] + ([] if seul else GESTION) + [{'cle': 'exemples', 'controle': "Il ne reste aucune ligne d'exemple", 'que_faire': 'Quand on commence pour de vrai : « Effacer tous les exemples ». Un exemple dont une vraie ligne se sert reste.', 'gravite': 'À suivre',
                           'formule': 'return ' + ' + '.join(f'["%s" % x.{c} for x in {t}.lookupRecords(Exemple=True)]' for t, c in noms)}]
    for c in C:
        corps.append(f'if $Cle == "{c["cle"]}":\n' + '\n'.join('  ' + l for l in c['formule'].split('\n')))
    etat = {'À corriger': 'rouge', 'À suivre': 'orange', 'Tout va bien': 'vert'}; rythme = {'En retard': 'rouge', 'Première fois': 'orange', 'Bientôt': 'orange', 'À jour': 'vert', 'À la demande': 'gris'}
    b['tables'] += [
        {'id': 'Equipe', 'role': 'referentiel', 'libelle': 'Fonctions', 'ajouter': 'Ajouter une fonction', 'description': 'Les fonctions de l’équipe, jamais des noms.', 'colonnes': [dict(texte('Fonction', 'Fonction'), cle=True), {'id': 'Ne_sert_plus', 'libelle': 'Ne sert plus', 'type': 'Bool'}]},
        {'id': 'Controles_base', 'role': 'suivi', 'libelle': 'Contrôles', 'description': 'Ce qui doit rester vrai. Rempli de formules : ne rien y écrire.', 'colonnes': [
            dict(texte('Controle', 'Ce qui doit être vrai'), cle=True), texte('Cle', 'Clé'), texte('Que_faire', 'Que faire'), {'id': 'Gravite', 'libelle': 'Gravité', 'type': 'Choice', 'choix': ['À corriger', 'À suivre']},
            {'id': 'Constat', 'libelle': 'Constat', 'type': 'Any', 'formule': '\n'.join(corps) + '\nreturn []'}, {'id': 'Nombre', 'libelle': 'Nombre', 'type': 'Int', 'formule': 'len($Constat or [])'},
            {'id': 'Detail', 'libelle': 'Détail', 'type': 'Text', 'formule': '", ".join(str(x) for x in ($Constat or [])[:6]) + (" et %d autres" % (len($Constat) - 6) if len($Constat or []) > 6 else "")'},
            {'id': 'Etat', 'libelle': 'État', 'type': 'Choice', 'choix': list(etat), 'couleurs': etat, 'formule': '$Gravite if $Nombre else "Tout va bien"'}]},
        {'id': 'Entretien', 'role': 'evenement', 'libelle': 'Entretien', 'description': 'Les gestes à refaire, et qui les fait.', 'colonnes': [
            dict(texte('Geste', 'Le geste'), cle=True), texte('Pourquoi', 'Pourquoi'), texte('Comment', 'Comment'), {'id': 'Tous_les', 'libelle': 'Tous les … jours', 'type': 'Int'}, {'id': 'Fonction', 'libelle': "Qui s'en charge", 'type': 'Ref:Equipe'},
            {'id': 'Suppleant', 'libelle': 'Qui le remplace', 'type': 'Ref:Equipe'}, {'id': 'Fait_le', 'libelle': 'Fait le', 'type': 'Date'},
            {'id': 'Prochaine_fois', 'libelle': 'Prochaine fois', 'type': 'Date', 'formule': '$Fait_le + datetime.timedelta(days=$Tous_les) if $Fait_le and $Tous_les else None'},
            {'id': 'Etat', 'libelle': 'État', 'type': 'Choice', 'choix': list(rythme), 'couleurs': rythme,
             'formule': 'if not $Tous_les:\n  return "À la demande"\nif not $Fait_le:\n  return "Première fois"\nj = ($Prochaine_fois - TODAY()).days\nreturn "En retard" if j < 0 else "Bientôt" if j <= 10 else "À jour"'}]}]
    propre = lambda v: v.replace("'", '’') if isinstance(v, str) else v
    D['Equipe'] = [{'Fonction': propre(f)} for f in b['equipe']]
    D['Controles_base'] = [{'Controle': propre(c['controle']), 'Cle': c['cle'], 'Que_faire': propre(c['que_faire']), 'Gravite': c['gravite']} for c in C]
    D['Entretien'] = [{k: propre(v) for k, v in {'Geste': e['geste'], 'Pourquoi': e['pourquoi'], 'Comment': e['comment'], 'Tous_les': e.get('tous_les'), 'Fonction': e.get('fonction'), 'Suppleant': e.get('suppleant'), 'Fait_le': e.get('fait_le')}.items() if v} for e in b['entretien']]
    return b


DE_LA_BASE = ('Equipe', 'Controles_base', 'Entretien')                    # elles restent quand on demande la structure sans les données fictives


def exemples(base):
    """Les tables qui portent des lignes d'exemple, les plus dépendantes d'abord."""
    return [t['id'] for t in reversed(base['tables']) if any(c['id'] == 'Exemple' for c in t['colonnes'])]


@functools.lru_cache
def moteur():
    """L'assembleur des écrans, chargé sous un nom à lui : d'autres dossiers ont aussi leur assembler.py."""
    s = importlib.util.spec_from_file_location('assembler_ecrans', ECRANS / 'assembler.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


def reglage_ecran(nom, dossier=None):
    """Le réglage d'un écran : commun (« entretenir.js ») ou propre à la base (« subventions/dossiers.js »)."""
    return ECRANS / 'ecrans' / nom if '/' not in nom else chemin_widget(nom, dossier)


def tables_des_ecrans(base, dossier):
    """Les tables qui ont leur écran."""
    return {t for w in base['widgets'] if 'ecran' in w and reglage_ecran(w['ecran'], dossier).exists() for t in re.findall(r"^\s*(?:}, )?\{?\s*table: '(\w+)'", reglage_ecran(w['ecran'], dossier).read_text(encoding='utf-8'), re.M)}


def listes(base, dossier):
    """La page « Listes et réglages » : chaque liste de référence sans écran à elle, puis les fonctions de l'équipe. Tout vient de la description."""
    a_part, T, L = tables_des_ecrans(base, dossier), {t['id']: t for t in base['tables']}, []; cle = lambda t: next((c['id'] for c in t['colonnes'] if c.get('cle')), t['colonnes'][0]['id']); propre = lambda s: s.replace("'", '’')
    genre = {'Text': 'texte', 'Int': 'nombre', 'Numeric': 'nombre', 'Bool': 'case', 'Date': 'date', 'Choice': 'choix', 'ChoiceList': 'puces', 'Ref': 'choix'}
    for t in base['tables']:
        if t.get('role') != 'referentiel' or t['id'] in a_part:
            continue
        champs = []
        for c in t['colonnes']:
            g, _, de = c['type'].partition(':')
            if c.get('formule') or g not in genre:
                continue
            champs.append({'c': c['id'], 'nom': propre(c.get('libelle') or c['id'].replace('_', ' ')), 'type': 'couleur' if g == 'Text' and c['id'].startswith('Couleur') else genre[g], **({'oblig': True, 'max': 80} if c['id'] == cle(t) else {}), **({'aide': propre(c['description'])} if c.get('description') else {}), **({'valeurs': c['choix']} if c.get('choix') else {}),
                           **({'ref': True, 'de': de, 'vu': cle(T[de]), 'aucun': 'Aucun'} if g == 'Ref' else {}), **({'min': -1e9, 'maxi': 1e9, 'pas': 'any' if g == 'Numeric' else 1} if genre[g] == 'nombre' else {})})
        L.append({'table': t['id'], 'titre': propre(t.get('libelle', t['id'])), 'aide': propre(t.get('description', '')), 'ajouter': propre(t.get('ajouter', 'Ajouter')) if t.get('ajouter') is not False else '', 'cle': cle(t), 'champs': champs,
                  'cites': [[u['id'], c['id']] for u in base['tables'] for c in u['colonnes'] if c['type'] in ('Ref:' + t['id'], 'RefList:' + t['id']) and not c.get('formule')]})
    return L


def gestion(base):
    """La page « Gérer la base » : les règles de poser_droits.py, tirées de la même description."""
    import poser_droits                                                    # ici seulement : poser_droits.py se sert aussi de ce fichier
    return poser_droits.pour_ecran(base)


AIDE_ROLES = 'Gestionnaire : tient la base. Responsable : décide, tient les listes. Contributeur : saisit et corrige. Lecteur : regarde.'
AIDE_PERIMETRE = 'Pour un contributeur : il ne modifie que ces lignes. Il lit les autres.'


def habit(dossier, ident, guichet=False):
    """L'habit d'une base, à côté de ses écrans : « habit.css ». Trois parties : les écrans, puis « ==== guichet ==== », puis « ==== police ==== », pour les deux. Vide si la base garde la charte commune."""
    f = pathlib.Path(dossier or BASES) / ident / 'habit.css'
    if not f.exists():
        return ''
    t, _, police = f.read_text(encoding='utf-8').partition('/* ==== police ==== */'); ecrans, _, g = t.partition('/* ==== guichet ==== */'); return police + (g if guichet else ecrans)


def commun(dossier, ident):
    """Le code que les écrans propres à une base se partagent : « commun.js »."""
    f = pathlib.Path(dossier or BASES) / ident / 'commun.js'
    return f.read_text(encoding='utf-8') + '\n' if f.exists() else ''


def code_ecran(w, base, dossier, ident):
    """Le fichier d'un écran : le réglage de la base, dans le moteur commun. « base » est la description étendue."""
    types = {t['id']: {c['id']: c['type'].split(':')[0] for c in t['colonnes']} for t in base['tables']}; q = reglage_ecran(w['ecran'], dossier).read_text(encoding='utf-8')
    aide, roles = ((base.get('droits') or {}).get('perimetre') or {}).get('aide'), (base.get('droits') or {}).get('roles')
    if roles and w['ecran'] == 'gerer.js':                                  # ce que fait un « contributeur » dépend de la base
        assert AIDE_ROLES in q; q = q.replace(AIDE_ROLES, roles)
    if aide and w['ecran'] == 'gerer.js':                                  # un périmètre qui cache aussi : le dire là où on le choisit
        assert AIDE_PERIMETRE in q; q = q.replace(AIDE_PERIMETRE, aide)
    return moteur().une_page(q, w['ecran'], {'version': base.get('version', '1.0.0'), 'adresse': base.get('adresse', f'{SITE}{ident}/ecrans/')}, types, exemples(base), listes=listes(base, dossier) if '__LISTES__' in q else (), gestion=gestion(base) if '__GESTION__' in q else None, habit=habit(dossier, ident), commun=commun(dossier, ident) if '/' in w['ecran'] else '',
                              **({'maj': moteur().court(moteur().maj_js(complete=True), 'maj.js')} if base.get('mise_a_jour') else {}))       # une base déjà remplie reçoit aussi ses calculs


def code_page(w, base, dossier, ident):
    """Le code d'une page, tel qu'il est posé dans la base : un écran, ou un modèle réglé, dans la charte des écrans si la base n'a pas de tableau au menu."""
    if 'ecran' in w:
        return code_ecran(w, base, dossier, ident)
    h = code_widget(w['modele'], w.get('config'), dossier); api = '<script src="grist-plugin-api.js"></script>'; assert api in h, w['modele']
    h = h.replace(api, api + '\n' + RESERVE, 1)
    return habiller(h, w['modele'], w['page'], w.get('dit', ''), habit(dossier, ident, guichet=True) if w['modele'] == 'guichet.html' else '') if base.get('menu', {}).get('sans_tableaux') else h


def en_date(v, jour):
    """AAAA-MM-JJ, J±n ou S±n.j (semaine relative, jour 1 = lundi) → secondes, comme les stocke Grist."""
    m = re.fullmatch(r'J([+-]\d+)', v)
    if m:
        d = jour + dt.timedelta(days=int(m[1]))
    else:
        m = re.fullmatch(r'S([+-]\d+)\.([1-7])', v)
        d = jour - dt.timedelta(days=jour.weekday()) + dt.timedelta(weeks=int(m[1]), days=int(m[2]) - 1) if m else dt.date.fromisoformat(v)
    return int(dt.datetime(d.year, d.month, d.day, tzinfo=dt.timezone.utc).timestamp())


def chemin_widget(modele, dossier=None):
    """Un modèle partagé (« guichet.html »), ou un écran propre à la base (« budget-collectivite/directions.html »), à côté de son .json."""
    if '/' not in modele:
        return MODELES / modele
    racine = pathlib.Path(dossier or BASES).resolve(); f = (racine / modele).resolve()
    if racine not in f.parents:
        raise ValueError(f'{modele} : hors du dossier de la base.')
    return f


def code_widget(modele, config, dossier=None):
    """Le modèle, avec son bloc CONFIG remplacé (guichet) ou complété (autres modèles). « </ » est neutralisé."""
    html = chemin_widget(modele, dossier).read_text(encoding='utf-8')
    if not config:
        return html
    if '/' in modele:
        raise ValueError(f'{modele} est un écran propre à cette base : il se règle dans ses tables, pas par « config ».')
    if modele in SANS_CONFIG:
        raise ValueError(f'{modele} n\'a pas de bloc CONFIG à régler.')
    m = re.search(r'^( *)(const|var) CONFIG = \{.*?^\1\};\n', html, re.S | re.M)
    if not m:
        raise ValueError(f'Bloc CONFIG introuvable dans {modele}.')
    objet = json.dumps(config, ensure_ascii=False, indent=1).replace('</', '<\\/')
    bloc = f'{m[1]}{m[2]} CONFIG = {objet};\n' if modele in CONFIG_REMPLACEE else m[0] + f'{m[1]}/* Réglage de cette base */\n{m[1]}Object.assign(CONFIG, {objet});\n'
    return html[:m.start()] + bloc + html[m.end():]


# Une cellule que les droits cachent arrive sous la forme ['C'], une colonne cachée n'arrive pas, et son nom est effacé de la structure.
# Les modèles la liraient comme un texte ou une panne : ces lignes en font une case vide, et le disent à la personne.
RESERVE = """<script>(function () { var d = window.grist && grist.docApi, lire = d && d.fetchTable, dit = false; if (!lire) return;
  function dire() { if (dit || !document.body) return; dit = true; var p = document.createElement('p'); p.setAttribute('role', 'note'); p.style.cssText = 'margin:0;padding:8px 16px;background:#fff4c2;color:#5c4a00;font:14px/1.4 Arial,sans-serif'; p.textContent = '\\uD83D\\uDD12 Ce profil ne voit pas tout. Ici, un vide ou un z\\u00e9ro peut \\u00eatre une information r\\u00e9serv\\u00e9e.'; document.body.insertBefore(p, document.body.firstChild); }
  d.fetchTable = function (t) { return lire.apply(d, arguments).then(function (T) { Object.keys(T).forEach(function (c) { if (c === 'id' || !Array.isArray(T[c])) return; T[c] = T[c].map(function (v) { if (Array.isArray(v) && v[0] === 'C') { dire(); return null; } return v; }); }); return T; }); };
  lire.call(d, '_grist_Tables_column').then(function (C) { if (C.colId.indexOf('') >= 0) dire(); }, function () {}); })();</script>"""
MEME_HABIT = {'statistiques.html': 'indicateurs.html', 'carte-seances.html': 'carte-etiquettes.html'}
SANS_TITRE = {'analyseur-pdf.html'}                                       # ces modèles n'ont pas de bandeau : la page en reçoit un


def nom_page(page):
    """Le nom d'une page sans son icône ni ses capitales : « RENDRE COMPTE » devient « Rendre compte »."""
    n = re.sub(r'^\W+', '', page)
    return n.capitalize() if n.isupper() else n


def habiller(html, modele, page='', dit='', habit=''):
    """Le guichet, le tableau de bord et les autres modèles dans la même charte que les écrans : une feuille de style de plus, le modèle ne change pas."""
    # La mise à jour en un clic reconnaît un écran à son titre : c'est le nom de la page, car deux pages peuvent avoir le même modèle.
    t = f'<title>{nom_page(page)}</title>'
    html = re.sub(r'<title>[^<]*</title>', t, html, count=1) if '<title>' in html else html.replace('<script src="grist-plugin-api.js"></script>', t + '\n<script src="grist-plugin-api.js"></script>', 1)
    f = ECRANS / f'habillage-{MEME_HABIT.get(modele, modele)}'.replace('.html', '.css')
    if not f.exists():
        return html
    charte = (ECRANS / 'charte.css').read_text(encoding='utf-8') if modele == 'guichet.html' else ''; bandeau = ''
    if modele in SANS_TITRE:
        bandeau = f'<header class="bandeau"><h1>{page}</h1><p>{dit}</p></header>'; charte = (ECRANS / 'habillage-bandeau.css').read_text(encoding='utf-8')
    i = html.rindex('</style>') + 8
    return html[:i] + '<style>' + moteur().serrer(charte + f.read_text(encoding='utf-8') + habit) + '</style>' + bandeau + html[i:]


def controler(base, dossier):
    """Ce que valider_schema.py ne voit pas : widgets, guichet et données fictives. Renvoie la liste des erreurs."""
    err, tables = [], {t['id']: {c['id']: c for c in t['colonnes']} for t in base['tables']}
    a_col = lambda t, c, ou: err.append(f'{ou} : colonne « {t}.{c} » inconnue.') if t in tables and c not in tables[t] else None
    a_table = lambda t, ou: t in tables or t in TECHNIQUES or t.startswith('_grist_') or err.append(f'{ou} : table « {t} » inconnue.')
    for w in base.get('widgets', []):
        ou = f'Page « {w.get("page")} »'
        if 'ecran' in w:
            a_table(w['table'], ou)
            try:
                q = reglage_ecran(w['ecran'], dossier).read_text(encoding='utf-8')
            except (ValueError, OSError):
                err.append(f'{ou} : écran « {w["ecran"]} » introuvable.'); continue
            lues = re.search(r'\btables: \{(.*?)\}', q, re.S)
            for t, c in re.findall(r"(\w+): '([^']*)'", lues[1] if lues else ''):
                a_table(t, ou)
                for x in c.split():
                    a_col(t, x, ou)
            nom = re.sub(r'^\W+', '', w['page'])
            if nom == w['page'] or len(nom) > (20 if nom.isupper() else 22):
                err.append(f'{ou} : il faut une icône devant le nom, et 22 signes au plus (20 en capitales), sinon Grist affiche une lettre ou coupe le nom.')
            continue
        try:
            connu = chemin_widget(w['modele'], dossier).exists()
        except ValueError:
            connu = False
        if not connu:
            err.append(f'{ou} : modèle « {w["modele"]} » inconnu.'); continue
        a_table(w['table'], ou)
        try:
            code_widget(w['modele'], w.get('config'), dossier)
        except ValueError as e:
            err.append(f'{ou} : {e}')
        if w['modele'] != 'guichet.html':
            continue
        g = w['config']; ids = {a['id'] for a in g['actions']}
        err += [f'Guichet : deux actions portent le nom « {x} », la seconde ne s\'ouvrirait jamais.' for x in sorted(ids) if sum(a['id'] == x for a in g['actions']) > 1]
        for a in g['actions']:
            o = f'Guichet, action « {a["id"]} »'
            if a.get('table'):
                a_table(a['table'], o)
            cols = [c['col'] for c in a.get('champs', []) + a.get('fiche', [])] + a.get('cle', []) + a.get('chercher', []) + list(a.get('fixes') or {})
            cols += [a['statut']['col'], a['suite']['col'], a['texte'], a['etiquette'], a['date']] if a.get('type') == 'suivre' else []
            cols += [a['dateClos']] if a.get('dateClos') else []
            cols += [a['par']['col']] if a.get('par') else []
            for c in cols:
                a_col(a.get('table'), c, o)
            for c in a.get('champs', []):
                k = tables.get(a['table'], {}).get(c['col'], {})
                if k.get('formule'):
                    err.append(f'{o} : « {c["col"]} » est calculée, elle ne se saisit pas.')
                if c['type'] == 'choix' and set(c['choix']) - set(k.get('choix') or c['choix']):
                    err.append(f'{o} : choix de « {c["col"]} » absents de la table.')
                if c['type'] == 'ref' and k.get('type') != 'Ref:' + c['table']:
                    err.append(f'{o} : « {c["col"]} » n\'est pas une référence vers {c["table"]}.')
            if a.get('type') == 'suivre':
                hors = set(a['statut']['choix']) - set(tables[a['table']][a['statut']['col']].get('choix') or [])
                if hors:
                    err.append(f'{o} : statuts absents de la table : {", ".join(sorted(hors))}.')
            for r in a.get('rubriques', []):
                a_table(r['table'], o)
                for c in [r['lien']] + [x['col'] for x in r['colonnes']]:
                    a_col(r['table'], c, f'{o}, rubrique « {r["titre"]} »')
                for x in r.get('actions', []):
                    if x not in ids:
                        err.append(f'{o} : action « {x} » inconnue.')
            for x in a.get('cibles', []):
                if x not in ids:
                    err.append(f'{o} : cible « {x} » inconnue.')
        for x in g['chiffres'] + g['tableur'] + g['debut']['situations'] + g['aide'].get('questions', []):
            if (x.get('action') or x.get('ouvrir')) not in ids:
                err.append(f'Guichet : action « {x.get("action") or x.get("ouvrir")} » inconnue.')
            if x.get('si'):
                a_col(x['table'], x['si']['col'], 'Guichet, chiffres')
        for x in [i for _, l in g['groupes'] for i in l]:
            if x not in ids:
                err.append(f'Guichet : action « {x} » inconnue dans les groupes.')
        for t, c in g['affichage'].items():
            a_table(t, 'Guichet, affichage'); a_col(t, c, 'Guichet, affichage')
    if base.get('equipe') == ['À nommer']:
        err.append('« equipe » manque : écrire les fonctions des personnes, comme "Accueil" ou "Trésorier", jamais des noms.')
    if base.get('taille', 'organisation') not in TAILLES:
        err.append(f'« taille » : {" ou ".join(TAILLES)}, pas « {base["taille"]} ».')
    if base.get('menu', {}).get('sans_tableaux'):
        if not any(w.get('ecran') == 'entretenir.js' for w in base['widgets']):
            err.append('Menu : la page « Entretenir la base » manque.')
        if any(w.get('ecran') == 'gerer.js' for w in base['widgets']) == (base.get('taille') == 'seul'):
            err.append('Menu : la page « Gérer la base » manque (ou écrire "taille": "seul" si une seule personne s\'en sert).' if base.get('taille') != 'seul' else 'Menu : base pour une personne seule, retirer la page « Gérer la base » ; ou retirer "taille" si d\'autres s\'en servent.')
        vus = {w['table'] for w in base['widgets']} | {t for w in base['widgets'] if w.get('modele') == 'guichet.html' for a in w['config']['actions'] for t in [a.get('table')] if t}
        vus |= tables_des_ecrans(base, dossier) | ({t['id'] for t in base['tables'] if t.get('role') == 'referentiel'} if any(w.get('ecran') == 'listes.js' for w in base['widgets']) else set())
        propres = ''.join(chemin_widget(w['modele'], dossier).read_text(encoding='utf-8') for w in base['widgets'] if '/' in w.get('modele', '')); vus |= {t for t in tables if re.search(rf'["\']{t}["\']', propres)}   # les tables lues par un écran propre à la base
        err += [f'Menu : la table « {t} » n\'a ni écran ni action au guichet, et le menu ne montre pas de tableau.' for t in tables if t not in vus and t != 'Equipe']
    for t in base.get('menu', {}).get('premier', []):
        a_table(t, 'Menu')
    donnees = base.get('donnees_fictives', {})
    for t, lignes in donnees.items():
        if t not in tables:
            err.append(f'Données : table « {t} » inconnue.'); continue
        for i, l in enumerate(lignes, 1):
            for c, v in l.items():
                k = tables[t].get(c); ou = f'Données, {t} ligne {i}'
                if k is None:
                    err.append(f'{ou} : colonne « {c} » inconnue.'); continue
                if k.get('formule'):
                    err.append(f'{ou} : « {c} » est calculée.')
                if v in ('', None):
                    continue
                if k['type'].startswith('RefList:'):
                    cle = next((x['id'] for x in tables[k['type'][8:]].values() if x.get('cle')), None); connus = {x.get(cle) for x in donnees.get(k['type'][8:], [])}
                    absents = [x for x in v if isinstance(x, str) and x not in connus] if isinstance(v, list) else [v]
                    if absents:
                        err.append(f'{ou} : {c} cite « {absents[0]} », absent de {k["type"][8:]}.')
                elif k['type'] in ('Date', 'DateTime'):
                    try:
                        en_date(v, dt.date.today())
                    except (ValueError, TypeError):
                        err.append(f'{ou} : date « {v} » illisible.')
                elif k['type'] == 'Choice' and v not in k['choix']:
                    err.append(f'{ou} : « {v} » n\'est pas un choix de {c}.')
                elif k['type'].startswith('Ref:') and isinstance(v, int) and not 0 <= v <= len(donnees.get(k['type'][4:], [])):
                    err.append(f'{ou} : {c} vise la ligne {v} de {k["type"][4:]}, qui n\'existe pas.')
                elif k['type'] == 'Attachments' and not (str(v).startswith('fichier:') and (dossier / str(v)[8:]).exists()):
                    err.append(f'{ou} : fichier « {v} » introuvable.')
    return err


def page_plus_loin(base, rangees):
    """Page d'orientation : à quoi sert la base, quoi essayer, et une phrase par page rangée. Aucun accès aux données."""
    esc = lambda s: str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    return ('<meta charset="utf-8"><style>body{font:15px/1.55 Arial,Helvetica,sans-serif;color:#262633;background:#fff;margin:0;padding:22px 26px;max-width:900px}'
            'h1{font-size:21px;color:#1f3a5f;margin:0 0 6px}h2{font-size:16px;color:#1f3a5f;margin:20px 0 6px}dt{font-weight:bold;margin-top:8px}dd{margin:0}li{margin:4px 0}</style>'
            f'<h1>{esc(base["base"])}</h1><p>{esc(base.get("resume", ""))}</p>'
            + ('<h2>À essayer</h2><ul>' + ''.join(f'<li>{esc(x)}</li>' for x in base['a_essayer']) + '</ul>' if base.get('a_essayer') else '')
            + '<h2>Les pages rangées ici</h2><p>Les tableaux complets et les listes de réglage. Au quotidien, tout se fait depuis les premières pages du menu.</p><dl>'
            + ''.join(f'<dt>{esc(t["libelle"])}</dt><dd>{esc(t.get("description") or ("Liste de réglage : une ligne ajoutée ici apparaît dans les choix." if t.get("role") == "referentiel" else "Tableau complet."))}</dd>' for t in rangees) + '</dl>')


def televerser(g, doc, chemin):
    """Dépose une pièce jointe ; renvoie son numéro."""
    limite = 'limite-fabriquer-base'
    corps = (f'--{limite}\r\nContent-Disposition: form-data; name="upload"; filename="{chemin.name}"\r\nContent-Type: application/octet-stream\r\n\r\n').encode() + chemin.read_bytes() + f'\r\n--{limite}--\r\n'.encode()
    req = urllib.request.Request(f'{g.base}/docs/{doc}/attachments', data=corps, method='POST',
                                 headers={'Authorization': f'Bearer {g.cle}', 'Content-Type': f'multipart/form-data; boundary={limite}', 'X-Requested-With': 'XMLHttpRequest'})
    with urllib.request.urlopen(req, timeout=60, context=g.ctx) as r:
        return json.loads(r.read())[0]


def script(nom, args, cle=''):
    r = subprocess.run([sys.executable, str(ICI / nom), *map(str, args)], capture_output=True, text=True, encoding='utf-8',
                       env=dict(os.environ, GRIST_API_KEY=cle, PYTHONIOENCODING='utf-8'))
    if r.returncode:
        sys.exit(r.stdout + r.stderr)
    return r.stdout


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('fichier'); ap.add_argument('--serveur', default='https://docs.getgrist.com'); ap.add_argument('--espace')
    ap.add_argument('--nom'); ap.add_argument('--sans-donnees', action='store_true'); ap.add_argument('--controle', action='store_true')
    ap.add_argument('--sortie'); ap.add_argument('--supprimer', action='store_true'); ap.add_argument('--cafile')
    a = ap.parse_args()
    chemin = pathlib.Path(a.fichier); base = etendre(json.loads(chemin.read_text(encoding='utf-8')))
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp); (tmp / 'base.json').write_text(json.dumps(base, ensure_ascii=False), encoding='utf-8')
        r = script('valider_schema.py', [tmp / 'base.json', '--plan', tmp / 'plan.json'])
        err = controler(base, chemin.parent)
        print(r.splitlines()[0])
        if err:
            print('\n'.join('ERREUR  ' + e for e in err)); return 1
        if a.controle:
            print('Fichier correct : tables, guichet, widgets et données fictives se répondent.'); return 0
        cle = os.environ.get('GRIST_API_KEY', '')
        if not cle or not a.espace:
            print('Il faut la variable GRIST_API_KEY et --espace (numéro de l\'espace de travail). Sans clé : importer le fichier .grist fourni, ou --controle.'); return 1

        # --- données : dates en secondes, pièces jointes mises de côté
        jour, types, jointes, donnees = dt.date.today(), {t['id']: {c['id']: c['type'] for c in t['colonnes']} for t in base['tables']}, [], {}
        listes = {t['id'] for t in base['tables'] if t.get('role') == 'referentiel'}
        for t, lignes in base.get('donnees_fictives', {}).items():
            if a.sans_donnees and t not in listes and not ('controles' in base and t in DE_LA_BASE):
                continue
            donnees[t] = []
            for i, l in enumerate(lignes, 1):
                f = {}
                for c, v in l.items():
                    if v in ('', None):
                        continue
                    if types[t][c] == 'Attachments':
                        jointes.append((t, i, c, chemin.parent / v[8:]))
                    else:
                        f[c] = en_date(v, jour) if types[t][c] in ('Date', 'DateTime') else v
                donnees[t].append(f)
        vides = {t: [dict.fromkeys(sorted({c for l in ls for c in l})) | l for l in ls] for t, ls in donnees.items()}
        (tmp / 'donnees.json').write_text(json.dumps(vides, ensure_ascii=False), encoding='utf-8')
        args = [tmp / 'plan.json', '--serveur', a.serveur, '--espace', a.espace, '--nom', a.nom or base['base'], '--donnees', tmp / 'donnees.json'] + (['--cafile', a.cafile] if a.cafile else [])
        s = script('creer_base_grist.py', args, cle)
        if '⚠' in s:
            sys.exit(s)
    doc = re.search(r'document : (\w+)', s).group(1)
    g = Grist(a.serveur, cle, False, a.cafile)
    appliquer = lambda actions: g.appel('POST', f'/docs/{doc}/apply', actions)['retValues']
    meta = lambda t: g.appel('GET', f'/docs/{doc}/tables/{t}/records')['records']
    print(f'  {len(base["tables"])} tables créées dans le document {doc}')
    if jointes:
        appliquer([['UpdateRecord', t, i, {c: ['L', televerser(g, doc, f)]}] for t, i, c, f in jointes])

    # --- tables techniques du guichet (mémoire des imports), sans page au menu
    textes = json.dumps(base.get('widgets', []))
    tech = [t for t in TECHNIQUES if f'"table": "{t}"' in textes]
    for t in tech:
        appliquer([['AddTable', t, [{'id': c, 'type': ty, 'isFormula': False} for c, ty in TECHNIQUES[t]]]])
    tabs = {r['fields']['tableId']: r for r in meta('_grist_Tables')}
    if tech:
        appliquer([['RemoveView', tabs[t]['fields']['primaryViewId']] for t in tech])

    # --- pages des widgets
    ordre = []
    def ajouter_page(nom, table, html, acces):
        r = appliquer([['CreateViewSection', tabs[table]['id'], 0, 'custom', None, None]])[0]
        appliquer([['UpdateRecord', '_grist_Views_section', r['sectionRef'], {'parentKey': 'creator', 'title': nom.split(' ', 1)[-1], 'options': json.dumps({'customView': json.dumps({'access': acces}), 'html': html}, ensure_ascii=False)}],
                   ['UpdateRecord', '_grist_Views', r['viewRef'], {'name': nom}]])
        return r['viewRef']
    for w in base.get('widgets', []):
        if 'ecran' in w:
            ordre.append((ajouter_page(w['page'], w['table'], code_page(w, base, chemin.parent, chemin.stem), 'full'), w.get('dans', 0)))
            print(f'  écran « {w["page"]} »'); continue
        ordre.append((ajouter_page((w.get('icone') or ICONES[w['modele']]) + ' ' + w['page'], w['table'], code_page(w, base, chemin.parent, chemin.stem), 'read table' if w['modele'] == 'carte-etiquettes.html' else 'full'), w.get('dans', 0)))
        print(f'  page « {w["page"]} »')

    # --- pages des tables : nom clair, largeur des colonnes, rangement
    premier = base.get('menu', {}).get('premier', []); par_id = {t['id']: t for t in base['tables']}
    appliquer([['UpdateRecord', '_grist_Views', tabs[t]['fields']['primaryViewId'], {'name': f'{ICONES[par_id[t].get("role", "objet")]} {par_id[t]["libelle"]}'}] for t in par_id])
    colonnes = {r['id']: r['fields'] for r in meta('_grist_Tables_column')}
    largeur = lambda c: 280 if c['colId'] in ('Libelle', 'Objet', 'Description', 'Nom', 'Intitule', 'Designation') else max(110, min(230, 9 * len(c['label'] or '') + 34)) if c['type'] in ('Date', 'Numeric', 'Int', 'Bool') else 170
    fiches = {r['fields']['recordCardViewSectionRef'] for r in meta('_grist_Tables')}         # Grist refuse qu'on touche à ces fiches
    champs = [r for r in meta('_grist_Views_section_field') if r['fields']['colRef'] in colonnes and r['fields']['parentId'] not in fiches]
    appliquer([['BulkUpdateRecord', '_grist_Views_section_field', [r['id'] for r in champs], {'width': [largeur(colonnes[r['fields']['colRef']]) for r in champs]}]])
    ordre += [(tabs[t]['fields']['primaryViewId'], 0) for t in premier]
    rangees = [t for t in base['tables'] if t['id'] not in premier]
    if base.get('menu', {}).get('sans_tableaux'):                         # les tableaux restent dans « Données source »
        appliquer([['RemoveView', tabs[t]['fields']['primaryViewId']] for t in par_id]); ordre = [x for x in ordre if x[0] not in {tabs[t]['fields']['primaryViewId'] for t in par_id}]
    elif rangees:
        ordre.append((ajouter_page('📂 Pour aller plus loin', rangees[0]['id'], page_plus_loin(base, rangees), 'none'), 0))
        ordre += [(tabs[t['id']]['fields']['primaryViewId'], 1) for t in rangees]
    pages = {r['fields']['viewRef']: r['id'] for r in meta('_grist_Pages')}
    appliquer([['BulkUpdateRecord', '_grist_Pages', [pages[v] for v, _ in ordre], {'pagePos': [i + 1 for i in range(len(ordre))], 'indentation': [n for _, n in ordre]}],
               ['UpdateRecord', '_grist_DocInfo', 1, {'documentSettings': json.dumps({'locale': 'fr-FR', 'currency': 'EUR', 'engine': 'python3'})}]])

    # --- contrôle : aucune formule en erreur, chaque référence affiche un nom et non un numéro
    fautes = [f'{t}.{c["id"]} : affiche un numéro au lieu d\'un nom' for t in par_id for c in g.appel('GET', f'/docs/{doc}/tables/{t}/columns')['columns']
              if c['fields']['type'].startswith('Ref') and not c['fields'].get('displayCol')]
    for t in par_id:
        for r in g.appel('GET', f'/docs/{doc}/tables/{t}/records')['records']:
            fautes += [f'{t} ligne {r["id"]}, {c} : {e}' for c, e in (r.get('errors') or {}).items()]
    if fautes:
        print('\n'.join('ERREUR  ' + f for f in fautes[:20])); return 1
    print('  aucune formule en erreur')
    if a.sortie:
        req = urllib.request.Request(f'{g.base}/docs/{doc}/download?nohistory=true', headers={'Authorization': f'Bearer {cle}'})
        with urllib.request.urlopen(req, timeout=120, context=g.ctx) as r:
            pathlib.Path(a.sortie).write_bytes(r.read())
        print(f'  téléchargé sans historique : {a.sortie}')
    if a.supprimer:
        g.appel('DELETE', f'/docs/{doc}'); print('  document retiré du serveur')
    else:
        print(f'Terminé : {a.serveur.rstrip("/")}/doc/{doc}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
