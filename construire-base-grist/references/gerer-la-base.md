# Gérer la base : une personne, un écran, une fiche

> Une base sans gestionnaire se dégrade en silence. Ce rôle se nomme **avant** de construire, il a son écran, sa fiche, et un remplaçant.

## D'abord, la taille
La méthode vaut pour une personne seule comme pour une grande organisation. Ce qui change, c'est ce qu'on met autour. Clé `"taille"` du `.json`.

| | Une personne seule | Une petite équipe | Une organisation |
|---|---|---|---|
| Exemples | un indépendant, un étudiant, un trésorier | un club, une association, un commerce, un cabinet, une classe | une collectivité, une entreprise, un établissement |
| `"taille"` | `"seul"` | `"equipe"` | `"organisation"`, ou rien |
| Profils et droits | aucun | oui : deux gestionnaires, des contributeurs, parfois des lecteurs | oui, jusqu'à la cellule si besoin |
| « Entretenir la base » | oui | oui | oui |
| « Gérer la base » | non | oui | oui |
| Fiches | un mémo d'une page | utilisateurs ; gestionnaire, avec « Sans service informatique » | utilisateurs, gestionnaire, DSI |
| Qui tient Grist | l'hébergeur | l'hébergeur (`maintenance-dsi.md`, « Sans service informatique ») | la DSI |

**La taille peut monter.** Le jour où une base « seul » se partage : retirer la clé, ajouter la page, faire évoluer la base, poser les droits, **puis** inviter.

## Quatre rôles, et leurs mots
Partout les mêmes mots : dans la base, dans les fiches, dans les réponses de l'assistant.

| Rôle | Ce qu'il fait | Où | Ce qu'on lui remet |
|---|---|---|---|
| **Utilisateur** (contributeur ou lecteur) | son travail | guichet, écrans du métier | la fiche d'une page |
| **Responsable** | décide dans le métier, tient les listes | les mêmes, et « Listes et réglages » | la même fiche |
| **Gestionnaire**, et son remplaçant | tient la base : accès, listes, entretien, demandes d'évolution | **« Gérer la base »**, « Entretenir la base » | la fiche « Gérer la base » |
| **DSI**, ou l'hébergeur | tient l'instance : versions, sauvegarde, incidents | hors de la base | la fiche « Maintenance de la base », `maintenance-dsi.md` |

Une même personne peut tenir deux rôles. Dans Grist, le gestionnaire est « propriétaire » du document : c'est le seul endroit où ce mot apparaît. Ne plus écrire « mainteneur », « administrateur de la base » ni « référent ».

**L'entretien n'est pas réservé au gestionnaire.** Chaque geste d'« Entretenir la base » a une fonction qui s'en charge et une qui la remplace. Le gestionnaire vérifie que c'est fait.

## Nommer le gestionnaire, dès le cadrage
« Qui tiendra cette base dans un an, et qui la remplacera pendant ses congés ? » *Défaut : la personne qui demande la base, et quelqu'un qui s'en sert avec elle.*
- **Personne ne se propose ?** Le dire franchement : le prototype peut se faire, mais la base ne s'ouvre pas à l'équipe.
- Les noms vont dans la fiche de cadrage, jamais dans un fichier public.

## La page « Gérer la base » (`assets/ecrans/ecrans/gerer.js`)
Dans toutes les bases, juste après « Entretenir la base ». « Listes et réglages » est rangée dessous. Trois choses :
1. **Les droits, en un clic.** La page dit s'ils sont posés. « Poser les droits » écrit toutes les règles d'un coup, sans clé ni commande ; « Refaire les droits » apparaît quand une évolution les a dépassés. Mêmes règles que `scripts/poser_droits.py` (`droits.md`).
2. **Qui a accès.** Une carte par personne : adresse, profil, fonction. « Ouvrir un accès », « Fermer l'accès ». Deux gestes restent dans Grist, la carte les rappelle : inviter, et retirer du partage. Le dernier gestionnaire ne peut pas se retirer.
3. **Ce qui doit évoluer.** Tout le monde note, un responsable ou un gestionnaire retient. « Copier pour l'assistant » prépare le message, avec la consigne : copie sans données, exemples inventés.

Ce que voient les autres : leur propre ligne, et les demandes. Deux contrôles s'ajoutent dans « Entretenir la base » : deux personnes au moins tiennent la base ; chacune est inscrite une seule fois, avec un profil. Ils comptent, sans citer d'adresse.

Rien à écrire à la main : `fabriquer_base.py` fabrique les tables `Acces` et `Evolutions` et la page, à partir de `equipe` et `droits`. Dans `widgets` :
```json
{"page": "🔐 GÉRER LA BASE", "ecran": "gerer.js", "table": "Acces"},
{"page": "🔹 Listes et réglages", "ecran": "listes.js", "table": "Equipe", "dans": 1}
```

## Les fiches, tirées de la base
```bash
python3 scripts/fiches.py ma-base.json --dossier fiches --gestionnaire "…" --remplacant "…" --dsi "…"
```
Utilisateur, gestionnaire, DSI, selon la taille. Elles parlent les vrais noms de pages, de listes et de fonctions. Les relire avec chacun. À refaire après une évolution.

## Le premier jour du gestionnaire
Avec lui, dans l'ordre : poser les droits ; inscrire les deux gestionnaires ; remplacer les valeurs des listes ; effacer les exemples ; garder une copie ; inscrire les autres ; regarder la base avec un compte de chaque profil. S'il n'y arrive pas seul la fois suivante, c'est l'écran qui est à revoir, pas lui.

## Quand il part
Un mois avant : son remplaçant devient « propriétaire » dans Grist et reçoit le profil « Gestionnaire » ; une troisième personne devient remplaçante ; les gestes à son nom changent de fonction. Le jour du départ : fermer son accès, le retirer du partage, supprimer sa clé d'API s'il en avait une. **Plus aucun gestionnaire ?** La DSI, ou le propriétaire du site d'équipe, rend l'accès (`maintenance-dsi.md`, 8).

## Une base plus ancienne, sans cette page
La faire évoluer sur une copie sans données (`maintenance-base-en-service.md`) : ajouter les tables `Acces` et `Evolutions`, puis la page. En attendant, `scripts/poser_droits.py --gestionnaire …` pose les droits et crée la table `Acces`.
