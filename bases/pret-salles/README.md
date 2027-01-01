<!-- Page fabriquée par bases/assembler.py : modifier catalogue.json ou la base, puis relancer. -->
# 🔑 Prêt de salles

[Accueil](../../README.md) · [Les onze bases](../README.md)

« La salle est libre le 13 ? » La réponse se voit pendant l'appel, avec le prix. Ensuite, rien ne s'oublie : la convention, l'assurance, le paiement, la clé, l'état de la salle au retour.

[![Aperçu de la base « Prêt de salles », avec des données inventées](apercu.png)](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=pret-salles)

**[▶ Essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=pret-salles)** · **[Télécharger la base Grist](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/pret-salles.grist)** · **[Télécharger la skill](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/bases/pret-salles/pret-salles-grist.skill)** · [Le code](../../construire-base-grist/assets/bases-types/pret-salles.json) · [Les écrans](ecrans/)

L'essai ouvre un vrai Grist dans le navigateur : ni compte, ni installation. Noms et montants sont inventés, rien n'est enregistré, on ne peut rien casser.

**À la place de** : l'agenda papier de l'accueil, le tableau des locations, le cahier des clés, et la liste des créneaux des associations.

**À essayer**
- « Réserver » : cliquer sur un week-end libre, l'option s'ouvre déjà remplie
- Réserver la même salle le même jour : la page dit laquelle est libre à la place
- « Dossiers en cours » : cliquer « Assurance reçue », la barre se remplit
- « Remettre les clés » : « Rendue, avec un souci », puis « C'est réglé »

| Je débute | Je connais un peu Grist | Je développe |
|---|---|---|
| [La refaire pas à pas](#je-débute--la-refaire-pas-à-pas) | [L'adapter à mon service](#je-connais-un-peu-grist--ladapter) | [Le code et les outils](#je-développe--le-code-et-les-outils) |

## Je débute : la refaire pas à pas
1. **[Essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=pret-salles)**, cinq minutes, en suivant « À essayer » ci-dessus.
2. **[Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/pret-salles.grist)**. Dans Grist, choisir **Ajouter > Importer un document** et prendre ce fichier. Elle est à vous. Pas encore de Grist ? [Comment en ouvrir un gratuitement](../../docs/decouvrir.md).
3. **Se faire aider par un assistant IA.** [Télécharger la skill](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/bases/pret-salles/pret-salles-grist.skill), l'ajouter aux skills de Claude, puis lui dire :
   > Je voudrais adapter cette base à mon service. Pose-moi tes questions une par une, puis montre-moi un résumé avant de construire.

   Avec un autre assistant : lui joindre [`SKILL.md`](SKILL.md) et [le code de la base](../../construire-base-grist/assets/bases-types/pret-salles.json), puis dire la même phrase.
4. **Préparer vos réponses.** L'assistant vous demandera :
   - Quelles salles, avec quel effectif maximal et quelle garantie ?
   - Quels tarifs votés : pour qui, et pour quelle durée ?
   - Quelles pièces demandez-vous, et combien de jours avant ?
   - Qui remet la clé, qui la reprend, qui visite la salle ?
   - Quelles associations viennent chaque semaine ?
5. **Mettre vos vraies données**, sur votre poste, sans les montrer à l'assistant. [`preparer-import-grist.html`](../../construire-base-grist/assets/outils-navigateur/) prépare toutes les tables d'un coup, sur votre poste. [Comment s'en servir](../../construire-base-grist/references/reprise-donnees.md).

## Je connais un peu Grist : l'adapter
**D'abord les listes.** Remplacer les valeurs inventées de : « Qui peut emprunter », « Fonctions ». Le reste suit.

| Table | Ce que c'est | Colonnes | dont calculées |
|---|---|---|---|
| Qui peut emprunter | liste de réglage | 2 | – |
| Salles | ce qu'on suit | 8 | – |
| Tarifs votés | ce qu'on suit | 6 | 1 |
| Qui emprunte | ce qu'on suit | 7 | 2 |
| Réservations | ce qui se passe | 30 | 10 |
| Créneaux de chaque semaine | ce qui se passe | 10 | 1 |
| Fermetures et vacances | ce qui se passe | 6 | – |
| Accès | ce qu'on suit | 6 | 1 |
| Demandes d’évolution | ce qui se passe | 7 | – |
| Fonctions | liste de réglage | 2 | – |
| Contrôles | suivi | 8 | 4 |
| Entretien | ce qui se passe | 9 | 2 |

**Les écrans, à copier-coller.** Ouvrir le code, tout copier. Dans Grist : ajouter une vue « Widget Creator » (« Custom Widget Builder » sur une ancienne version), coller, choisir la table et donner l'accès complet. Les réglages (tables, colonnes, mots) sont dans le bloc `CONFIG`, en tête du code.

| Page | Ce qu'elle fait | Code prêt à coller | Modèle d'origine |
|---|---|---|---|
| 📅 RÉSERVER | Quelle salle est libre, quel week-end, et à quel prix | [`reserver.html`](ecrans/reserver.html) | [`reserver.js`](../../construire-base-grist/assets/bases-types/pret-salles/reserver.js) |
| 🔹 Chaque semaine | Les créneaux des associations, les fermetures, les vacances | [`chaque-semaine.html`](ecrans/chaque-semaine.html) | [`semaine.js`](../../construire-base-grist/assets/bases-types/pret-salles/semaine.js) |
| 📁 DOSSIERS EN COURS | Convention, assurance, paiement, garantie : ce qui manque | [`dossiers-en-cours.html`](ecrans/dossiers-en-cours.html) | [`dossiers.js`](../../construire-base-grist/assets/bases-types/pret-salles/dossiers.js) |
| 🔑 REMETTRE LES CLÉS | Quelle clé part, quelle clé doit revenir, dans quel état est la salle | [`remettre-les-cles.html`](ecrans/remettre-les-cles.html) | [`cles.js`](../../construire-base-grist/assets/bases-types/pret-salles/cles.js) |
| 💶 SALLES ET TARIFS | La fiche de chaque salle, ses prix votés, et ce qu'elle a servi | [`salles-et-tarifs.html`](ecrans/salles-et-tarifs.html) | [`salles.js`](../../construire-base-grist/assets/bases-types/pret-salles/salles.js) |
| RENDRE COMPTE | Tableau de bord, territoires et cartes ; se règle tout seul sur la table choisie | [`rendre-compte.html`](ecrans/rendre-compte.html) | [`indicateurs.html`](../../construire-base-grist/assets/widgets-modeles/indicateurs.html) |
| 🔧 ENTRETENIR LA BASE | Ce qui cloche, les gestes à refaire, la mise à jour des écrans, effacer les exemples | [`entretenir-la-base.html`](ecrans/entretenir-la-base.html) | [`entretenir.js`](../../construire-base-grist/assets/ecrans/ecrans/entretenir.js) |
| 🔐 GÉRER LA BASE | Qui a accès, avec quel profil, et ce qui doit évoluer | [`gerer-la-base.html`](ecrans/gerer-la-base.html) | [`gerer.js`](../../construire-base-grist/assets/ecrans/ecrans/gerer.js) |
| 🔹 Listes et réglages | Les listes que les autres pages proposent, et les fonctions du service | [`listes-et-reglages.html`](ecrans/listes-et-reglages.html) | [`listes.js`](../../construire-base-grist/assets/ecrans/ecrans/listes.js) |

Créer la structure sans les données inventées : `--sans-donnees`, voir ci-dessous. Avant d'inviter l'équipe : page « Gérer la base », **« Poser les droits »** ([qui voit quoi, jusqu'à la cellule](../../construire-base-grist/references/droits.md)).

**Déjà installée ?** « Entretenir la base », « Chercher une mise à jour » remplace les écrans, sans toucher aux données. Les calculs et les colonnes, eux, se reportent [avec la notice](../../construire-base-grist/references/maintenance-base-en-service.md).

**Les trois fiches à remettre**, tirées de la base : utilisateurs, gestionnaire, service informatique. `python3 scripts/fiches.py assets/bases-types/pret-salles.json --dossier fiches`. Qui la tient : [« Gérer la base »](../../construire-base-grist/references/gerer-la-base.md) ; côté DSI : [« Maintenance de la base »](../../construire-base-grist/references/maintenance-dsi.md).

## Je développe : le code et les outils
**La base entière tient dans [`pret-salles.json`](../../construire-base-grist/assets/bases-types/pret-salles.json)** : 12 tables, 101 colonnes dont 21 calculées, 9 écrans, menu et données inventées. [Le format, sur un exemple de vingt lignes](../../docs/technique.md#une-base-dans-un-fichier).

```bash
cd construire-base-grist
python3 scripts/fabriquer_base.py assets/bases-types/pret-salles.json --controle          # vérifie le fichier, sans réseau

export GRIST_API_KEY=…        # Windows : set GRIST_API_KEY=…      ne la donner à personne
python3 scripts/fabriquer_base.py assets/bases-types/pret-salles.json --serveur https://docs.getgrist.com --espace 12345
```
`--sans-donnees` ne garde que la structure et les listes ; `--sortie base.grist` télécharge le résultat. Pour votre version : copier le `.json`, le modifier, contrôler, fabriquer.

- **Lire les formules** sans rien installer : [essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=pret-salles), puis « Vue du code » dans le menu de gauche.
- **Tests** : `python3 -m pytest tests/test_bases_types.py -k pret-salles` ; sur un vrai Grist, `tests/test_bases_types_grist_reel.py`.
- **Contribuer** : [les règles](../../AGENTS.md), [comment proposer](../../CONTRIBUTING.md). Licence EUPL 1.2.

## Avant de se lancer
- Les tarifs se votent en conseil municipal, et le maire fixe les conditions d'utilisation (article L. 2144-3 du code général des collectivités territoriales).
- La convention reste celle de la commune : la base prépare les informations à y recopier, elle ne la rédige pas et n'encaisse rien.
- Des habitants y figurent : garder seulement de quoi les rappeler, et décider avec le délégué à la protection des données quand les effacer.
- **Aucun droit d'accès n'est posé au départ.** Décider qui voit, qui saisit, qui décide, puis « Poser les droits » dans « Gérer la base », avant d'inviter : [les cinq questions](../../construire-base-grist/references/droits.md).
- **Nommer un gestionnaire et son remplaçant.** Sans eux, la base se dégrade : [le rôle](../../construire-base-grist/references/gerer-la-base.md).

**La même base peut servir pour** : des gymnases et terrains, les salles d'une maison des associations, des jardins familiaux ou des emplacements de marché.
