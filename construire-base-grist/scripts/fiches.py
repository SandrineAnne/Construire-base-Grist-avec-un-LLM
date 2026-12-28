# SPDX-License-Identifier: EUPL-1.2
"""Fabrique les fiches à remettre avec une base, d'après sa seule description. Chacune parle à son lecteur :

  utilisateur    une page : « ce qui arrive, et où cliquer » (la même que fiche_utilisateur.py)
  gestionnaire   « Gérer la base » : ouvrir à l'équipe, qui arrive, qui part, les gestes à refaire et qui les fait, qui voit quoi
  dsi            « Maintenance de la base » : ce que la base demande à l'instance, adresses extérieures, droits, sauvegarde, incidents

Selon « taille » : une personne seule n'a que la première ; une petite équipe, les deux premières, la seconde disant quoi faire sans informatique.

  python3 fiches.py ../assets/bases-types/subventions.json --dossier fiches
          [--pour gestionnaire] [--adresse "https://grist.exemple.fr/…"] [--gestionnaire "Prénom, poste 1234"] [--remplacant "…"] [--dsi "Assistance, poste 5678"]

Chaque fiche s'ouvre dans le navigateur : cliquer sur un texte pour le corriger, puis imprimer ou enregistrer. Ce qui est entre crochets est à compléter.
Ne jamais y mettre de données réelles. Bibliothèque standard Python uniquement.
"""
import argparse
import html
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fabriquer_base as fb  # noqa: E402
import fiche_utilisateur as fu  # noqa: E402
import poser_droits as pd  # noqa: E402

e = lambda s: html.escape(re.sub('« | »', lambda m: m[0].replace(' ', '\u00a0'), str(s).replace("'", '’')))
A_QUOI = {'cdnjs.cloudflare.com': 'bibliothèque de cartes (Leaflet), vérifiée par empreinte', 'cdn.jsdelivr.net': 'lecture des PDF (pdf.js), vérifiée par empreinte', 'data.geopf.fr': 'fond de carte de l’IGN',
          'tile.openstreetmap.org': 'fond de carte OpenStreetMap, en secours'}
PLUS = '<style>table.g td:last-child{font-weight:400;color:inherit;white-space:normal}table.g td:first-child{font-weight:700;color:#1f3a5f}h2{break-after:avoid}tr,.aide{break-inside:avoid}.r{font-size:10pt;color:#4d556a}ul{margin:0;padding-left:6mm}</style>'


def tableau(tetes, lignes):
    return '<table class="g"><thead><tr>' + ''.join(f'<th>{e(t)}</th>' for t in tetes) + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join(f'<td>{e(c)}</td>' for c in l) + '</tr>' for l in lignes) + '</tbody></table>'


def liste(L, o='ol'):
    return f'<{o}>' + ''.join(f'<li>{x}</li>' for x in L) + f'</{o}>'


def nom_base(b):
    return re.sub(r'\s*\(démo\)$', '', b['base'])


def rythme(n):
    return {7: 'chaque semaine', 14: 'tous les 15 jours', 30: 'chaque mois', 31: 'chaque mois', 90: 'tous les 3 mois', 180: 'tous les 6 mois', 365: 'chaque année'}.get(n, f'tous les {n} jours' if n else 'au besoin')


def droits(b):
    return tableau(['Table', 'Contributeur', 'Lecteur'], pd.matrice(b))


def gestionnaire(b, a):
    qui = lambda f: b['equipe'][f - 1] if isinstance(f, int) else f or '[à confier]'; listes = [t['libelle'] for t in b['tables'] if t['role'] == 'referentiel' and t['id'] != 'Equipe']
    return [f'<h1>Gérer la base « {e(nom_base(b))} »</h1>', f'<p class="ouvrir"><b>Ouvrir la base :</b> {e(a.adresse)}<br><b>Gestionnaire :</b> {e(a.gestionnaire)} · <b>Remplaçant :</b> {e(a.remplacant)}</p>',
            '<h2>Une fois, avant d’ouvrir à l’équipe</h2>', liste([
                '<b>« Gérer la base » : poser les droits.</b> Sans eux, une personne invitée peut tout changer.', '<b>Inscrire deux gestionnaires</b>, puis les inviter dans Grist comme « propriétaire ».',
                '<b>« Listes et réglages »</b> : remplacer les valeurs inventées' + (f' ({e(", ".join(listes[:4]))}{"…" if len(listes) > 4 else ""}).' if listes else '.'), '<b>« Entretenir la base »</b> : effacer tous les exemples.', '<b>Inscrire les autres</b>, les inviter, puis regarder la base avec un compte de chaque profil.']),
            '<h2>Au fil de l’eau</h2>', tableau(['Quand…', 'Où, et quoi faire'], [
                ('Une personne arrive', '« Gérer la base », « Ouvrir un accès ». Puis l’inviter dans Grist : partage, « Gérer les accès ».'), ('Une personne part', '« Gérer la base », « Fermer l’accès ». Puis la retirer aussi du partage de Grist.'),
                ('Une liste change', '« Listes et réglages ». Cocher « Ne sert plus » plutôt que supprimer.'), ('Un contrôle est rouge', '« Entretenir la base » : la carte dit où corriger.'), ('Une saisie est fausse, une ligne a disparu', 'Flèche « Annuler », en haut. Sinon « Historique du document », menu de gauche.'),
                ('L’équipe voudrait autre chose', '« Gérer la base », « Noter une demande ». Regrouper, retenir, puis copier pour l’assistant IA.'), ('Une version des écrans est annoncée', '« Entretenir la base », « Chercher une mise à jour ». D’abord garder une copie.')]),
            '<h2>Les gestes à refaire</h2>', tableau(['Geste', 'Quand', 'Qui', 'Remplacé par'], [(g['geste'], rythme(g.get('tous_les')), qui(g.get('fonction')), qui(g.get('suppleant'))) for g in b['entretien'] if g.get('tous_les')]),
            '<h2>Qui voit quoi, qui change quoi</h2>', '<p>Gestionnaires et responsables voient et modifient tout. Une personne absente de la liste ne voit rien.</p>', droits(b),
            *(['<h2>Ce qui est caché</h2>', liste([f'<b>{e(p)}</b> {e(d)}' for *_, q, _, d in pd.caches(b) for p in q], 'ul')] if pd.caches(b) else []),
            '<p class="r">Cacher une page ou ranger un tableau dans « Données source » ne protège rien : seuls les droits protègent. Après toute évolution, les refaire en un clic et regarder de nouveau chaque profil.</p>',
            *([f'<p class="aide"><b>Appeler l’informatique</b> ({e(a.dsi)}) : Grist ne s’ouvre plus, une connexion est refusée, la base est devenue lente, il faut revenir à une copie d’hier, ou plus aucun gestionnaire ne peut l’ouvrir.</p>'] if b.get('taille') != 'equipe' else sans_informatique())]


def sans_informatique():
    """Une petite équipe n'a personne à appeler : ce que ferait une DSI, réduit à ce qui compte."""
    return ['<h2>Sans service informatique</h2>', tableau(['Quand…', 'Quoi faire'], [
        ('Chaque mois', 'Partage, « Télécharger » le document. Ranger la copie ailleurs que dans Grist, à l’abri : elle contient tout.'), ('Une fois par an', 'Rouvrir une copie : « Ajouter », « Importer un document ». Compter les lignes, puis supprimer cet essai.'),
        ('Des lignes ont disparu', 'Plus personne ne saisit. « Historique du document », onglet « Instantanés », ou la copie du mois importée à côté. Comparer, puis remplacer.'), ('La base ne s’ouvre plus', 'Un gestionnaire choisit « Passer en mode récupération » dans le message d’erreur. Sinon, importer la dernière copie.'),
        ('Un gestionnaire part, ou perd son compte', 'L’autre inscrit un remplaçant le jour même.')]), '<p class="aide"><b>Choisir un Grist hébergé</b> plutôt que l’installer soi-même : les versions, les pannes et les certificats sont alors l’affaire de l’hébergeur.</p>']


def adresses(b, dossier):
    """Les adresses que les écrans peuvent appeler, lues dans leur code : [(adresse, pour quoi, page)]."""
    L = {}
    for w in b.get('widgets', []):
        f = fb.reglage_ecran(w['ecran'], dossier) if 'ecran' in w else fb.chemin_widget(w['modele'], dossier)
        for h in re.findall(r'https://([a-z0-9.-]+\.[a-z]{2,})/', f.read_text(encoding='utf-8')):
            if h in A_QUOI:
                L.setdefault(h, []).append(fb.nom_page(w['page']))
        if w.get('ecran') == 'entretenir.js':
            L.setdefault((b.get('adresse') or fb.SITE).split('/')[2], []).append(fb.nom_page(w['page']))
    return [(h, A_QUOI.get(h, 'mise à jour des écrans, quand un gestionnaire clique ; peut pointer vers une copie interne'), ', '.join(dict.fromkeys(P))) for h, P in L.items()]


def dsi(b, a, dossier):
    T, n = b['tables'], sum(len(t['colonnes']) for t in b['tables']); calc = sum(bool(c.get('formule')) for t in T for c in t['colonnes']); H = adresses(b, dossier); pj = any(c['type'] == 'Attachments' for t in T for c in t['colonnes'])
    return [f'<h1>Maintenance de la base « {e(nom_base(b))} »</h1>', '<p>Pour la direction des systèmes d’information. La méthode complète : <b>references/maintenance-dsi.md</b>.</p>',
            f'<p class="ouvrir"><b>Adresse :</b> {e(a.adresse)}<br><b>Gestionnaire :</b> {e(a.gestionnaire)} · <b>Remplaçant :</b> {e(a.remplacant)}<br><b>Mise en service le</b> [date] · <b>Classe</b> [essentielle, importante, confort] · <b>Données de personnes</b> [oui, non ; avis du DPO du …]<br><b>Assistance :</b> {e(a.dsi)}</p>',
            '<h2>Carte d’identité</h2>', tableau(['Quoi', 'Combien'], [('Version des écrans', b.get('version', '–')), ('Tables, colonnes, dont calculées', f'{len(T)}, {n}, {calc}'), ('Pages, toutes faites d’écrans HTML enregistrés dans le document', len(b.get('widgets', []))),
                ('Pièces jointes', 'oui : à surveiller, elles font grossir le document' if pj else 'non prévues'), ('Contrôles automatiques, gestes d’entretien', f'{len(b.get("controles", [])) + 2}, {len(b.get("entretien", []))}'), ('Version de Grist', '1.7.23 au moins pour le fichier livré ; « Widget Creator » autorisé')]),
            '<h2>Ce que les postes doivent pouvoir joindre</h2>', tableau(['Adresse', 'Pour quoi', 'Page'], H) if H else '<p>Rien, hors du serveur Grist.</p>', '<p class="r">Une adresse bloquée n’arrête pas la base : la carte, le PDF ou la mise à jour ne s’affichent pas. Les bibliothèques peuvent être hébergées en interne.</p>',
            '<h2>À vérifier par la DSI</h2>', tableau(['Quoi', 'Quand', 'Fait le, par'], [('Le document et la base centrale de Grist sont dans la sauvegarde', 'mise en service', '[…]'), ('Une copie a été restaurée et ouverte, pour de vrai', 'mise en service, puis chaque année', '[…]'), ('Version de Grist, failles annoncées', 'chaque mois', '[…]'),
                ('Deux propriétaires présents dans l’organisation', 'tous les 6 mois', '[…]'), ('Clés d’API encore utiles, comptes partis', 'tous les 6 mois', '[…]'), ('Taille du document, lenteurs', 'tous les 6 mois', '[…]')]),
            '<h2>En cas d’incident</h2>', tableau(['Ce qu’on voit', 'D’abord', 'Ensuite'], [
                ('Grist ne répond plus', 'Relancer le service ; prévenir le gestionnaire', 'Journal du serveur, place sur le disque, mémoire'), ('Ce document seul ne s’ouvre plus', 'Un gestionnaire l’ouvre et choisit « Passer en mode récupération » dans le message d’erreur', 'Corriger la formule en cause, recharger ; sinon restaurer la dernière copie saine'),
                ('Une page reste blanche', 'F5, puis un autre navigateur', 'Accès complet du widget, adresse bloquée ci-dessus, navigateur trop ancien'), ('« Ce compte peut lire, pas modifier »', 'Le profil de la personne, dans « Gérer la base »', 'Son rôle dans le partage de Grist'),
                ('Des lignes ont disparu', 'Ne plus rien saisir ; « Historique du document »', 'Restaurer à côté, comparer, puis remplacer'), ('Plus aucun propriétaire', 'Rendre l’accès depuis le site d’équipe qui contient le document', 'Inscrire deux gestionnaires, noter l’incident'), ('Un compte ou une clé a fui', 'Fermer l’accès, supprimer la clé', 'RSSI ; DPO sans attendre si des personnes sont concernées')]),
            '<h2>Les droits, en clair</h2>', droits(b), '<p class="r">Rappel : aucun assistant IA n’est branché sur la base en service, et aucune donnée réelle ne sort dans un ticket.</p>']


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('base'); ap.add_argument('--dossier', default='.'); ap.add_argument('--pour', choices=['utilisateur', 'gestionnaire', 'dsi']); ap.add_argument('--adresse', default='[adresse de la base]')
    ap.add_argument('--gestionnaire', default='[nom et poste]'); ap.add_argument('--remplacant', default='[nom et poste]'); ap.add_argument('--dsi', default='[assistance informatique, poste]')
    a = ap.parse_args(); f = pathlib.Path(a.base); brut = json.loads(f.read_text(encoding='utf-8')); b = fb.etendre(brut); d = pathlib.Path(a.dossier); d.mkdir(parents=True, exist_ok=True)
    if 'controles' not in brut:
        print('Cette description n\'a ni « equipe », ni « controles », ni « entretien » : seule la fiche des utilisateurs est possible (references/gerer-la-base.md).')
    P = {'seul': ['utilisateur'], 'equipe': ['utilisateur', 'gestionnaire']}.get(b.get('taille'), ['utilisateur', 'gestionnaire', 'dsi'])
    if a.pour and a.pour not in P:
        print(f'Base « {b["taille"]} » : pas de fiche « {a.pour} » (references/gerer-la-base.md).'); return 1
    for p in [a.pour] if a.pour else P:
        if p == 'utilisateur':
            t = fu.fiche(brut, a.adresse, a.gestionnaire)
        elif 'controles' not in brut:
            continue
        else:
            corps = gestionnaire(b, a) if p == 'gestionnaire' else dsi(b, a, f.parent); t = fu.PAGE.format(titre=e(('Gérer la base ' if p == 'gestionnaire' else 'Maintenance de la base ') + nom_base(b)), corps=PLUS + '\n'.join(corps), fichier=json.dumps(f'fiche-{p}-{f.stem}.html'))
        s = d / f'fiche-{p}-{f.stem}.html'; s.write_text(t, encoding='utf-8'); print(f'{s} : à ouvrir dans le navigateur, compléter, imprimer.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
