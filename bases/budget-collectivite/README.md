<!-- Page fabriquée par bases/assembler.py : modifier catalogue.json ou la base, puis relancer. -->
# 🏦 Budget d'une collectivité

[Accueil](../../README.md) · [Les onze bases](../README.md)

Le logiciel financier sait tout, mais seules les finances l'ouvrent. Ici, chaque direction lit en une phrase où en sont ses crédits et note ses besoins ; les finances arbitrent ; la feuille pour les élus se met à jour seule.

[![Aperçu de la base « Budget d'une collectivité », avec des données inventées](apercu.png)](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=budget-collectivite)

**[▶ Essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=budget-collectivite)** · **[Télécharger la base Grist](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/budget-collectivite.grist)** · **[Télécharger la skill](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/bases/budget-collectivite/budget-collectivite-grist.skill)** · [Le code](../../construire-base-grist/assets/bases-types/budget-collectivite.json) · [Les écrans](ecrans/)

L'essai ouvre un vrai Grist dans le navigateur : ni compte, ni installation. Noms et montants sont inventés, rien n'est enregistré, on ne peut rien casser.

> **Un cas d'usage complet est écrit pour cette base** : du problème de départ à la mise à jour mensuelle. **[Le lire](../../docs/cas-budget.md)**

**À la place de** : les tableaux de suivi de chaque direction, les fichiers de demandes à chaque décision modificative, la synthèse refaite à la main.

**À essayer**
- « Suivre le budget » : choisir une direction, puis « Points d'attention » et « Tendances »
- Ajouter un besoin sur une ligne, puis le retrouver dans « Arbitrer »
- « Calendrier des votes » : fermer les propositions de la DM n° 2
- « Synthèses, rapports » : la feuille pour les élus de la DM n° 2, puis un rapport en Word

| Je débute | Je connais un peu Grist | Je développe |
|---|---|---|
| [La refaire pas à pas](#je-débute--la-refaire-pas-à-pas) | [L'adapter à mon service](#je-connais-un-peu-grist--ladapter) | [Le code et les outils](#je-développe--le-code-et-les-outils) |

## Je débute : la refaire pas à pas
1. **[Essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=budget-collectivite)**, cinq minutes, en suivant « À essayer » ci-dessus.
2. **[Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/budget-collectivite.grist)**. Dans Grist, choisir **Ajouter > Importer un document** et prendre ce fichier. Elle est à vous. Pas encore de Grist ? [Comment en ouvrir un gratuitement](../../docs/decouvrir.md).
3. **Se faire aider par un assistant IA.** [Télécharger la skill](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/bases/budget-collectivite/budget-collectivite-grist.skill), l'ajouter aux skills de Claude, puis lui dire :
   > Je voudrais suivre le budget de ma collectivité avec cette base. Pose-moi tes questions une par une.

   Avec un autre assistant : lui joindre [`SKILL.md`](SKILL.md) et [le code de la base](../../construire-base-grist/assets/bases-types/budget-collectivite.json), puis dire la même phrase.
4. **Préparer vos réponses.** L'assistant vous demandera :
   - Quel logiciel financier, et qui peut en sortir une extraction ?
   - Quelles commissions, et quelle direction porte quelle action ?
   - Qui valide une demande avant qu'elle parte aux finances ?
   - Combien de décisions modificatives dans l'année ?
5. **Mettre vos vraies données**, sur votre poste, sans les montrer à l'assistant. `preparer_budget.py` fait tout le chemin, de l'extraction du logiciel financier à la base remplie : [mode d'emploi](../../construire-base-grist/references/base-budget.md).

## Je connais un peu Grist : l'adapter
**D'abord les listes.** Remplacer les valeurs inventées de : « Organisation », « Commissions », « Politiques », « Natures », « Directions », « Actions », « Thématiques », « Fonctions ». Le reste suit.

| Table | Ce que c'est | Colonnes | dont calculées |
|---|---|---|---|
| Organisation | liste de réglage | 5 | – |
| Commissions | liste de réglage | 3 | – |
| Politiques | liste de réglage | 2 | – |
| Natures | liste de réglage | 2 | – |
| Directions | liste de réglage | 2 | – |
| Actions | liste de réglage | 3 | – |
| Thématiques | liste de réglage | 4 | – |
| Lignes de crédits | ce qu'on suit | 30 | 4 |
| Lignes de lecture | ce qu'on suit | 3 | – |
| Ce qu’en dit le service | ce qu'on suit | 4 | – |
| Autorisations de programme | ce qu'on suit | 8 | – |
| Budgets et DM | ce qu'on suit | 13 | 2 |
| Propositions | ce qui se passe | 26 | 6 |
| Textes des rapports | textes et documents | 12 | – |
| Rapports de l’an dernier | textes et documents | 6 | – |
| Mises à jour des chiffres | suivi | 9 | – |
| Fil de l’année | suivi | 8 | 1 |
| Accès | ce qu'on suit | 7 | 1 |
| Demandes d’évolution | ce qui se passe | 7 | – |
| Fonctions | liste de réglage | 2 | – |
| Contrôles | suivi | 8 | 4 |
| Entretien | ce qui se passe | 9 | 2 |

**Les écrans, à copier-coller.** Ouvrir le code, tout copier. Dans Grist : ajouter une vue « Widget Creator » (« Custom Widget Builder » sur une ancienne version), coller, choisir la table et donner l'accès complet. Ces écrans lisent plusieurs tables : garder leurs noms et ceux de leurs colonnes.

| Page | Ce qu'elle fait | Code prêt à coller | Modèle d'origine |
|---|---|---|---|
| SUIVRE LE BUDGET | Où en est le budget, ligne par ligne, et ce qu'il faut demander | [`suivre-le-budget.html`](ecrans/suivre-le-budget.html) | [`directions.html`](../../construire-base-grist/assets/bases-types/budget-collectivite/directions.html) |
| Chercher une ligne | La page d'entrée : chercher, voir une fiche, saisir, suivre, importer un tableur | [`chercher-une-ligne.html`](ecrans/chercher-une-ligne.html) | [`guichet.html`](../../construire-base-grist/assets/widgets-modeles/guichet.html) |
| ARBITRER | Toutes les propositions, leur total, la décision | [`arbitrer.html`](ecrans/arbitrer.html) | [`consolidation.html`](../../construire-base-grist/assets/bases-types/budget-collectivite/consolidation.html) |
| 🔸 Calendrier des votes | Ouvrir, fermer, voter une décision modificative | [`calendrier-des-votes.html`](ecrans/calendrier-des-votes.html) | [`calendrier.js`](../../construire-base-grist/assets/bases-types/budget-collectivite/calendrier.js) |
| Bilan des propositions | Tableau de bord, territoires et cartes ; se règle tout seul sur la table choisie | [`bilan-des-propositions.html`](ecrans/bilan-des-propositions.html) | [`indicateurs.html`](../../construire-base-grist/assets/widgets-modeles/indicateurs.html) |
| SYNTHÈSES, RAPPORTS | La feuille des élus et les rapports en Word | [`syntheses-rapports.html`](ecrans/syntheses-rapports.html) | [`syntheses.html`](../../construire-base-grist/assets/bases-types/budget-collectivite/syntheses.html) |
| 🔹 Préparer la lecture | Expliquer les grosses lignes, réunir celles qui se lisent ensemble | [`preparer-la-lecture.html`](ecrans/preparer-la-lecture.html) | [`lecture.js`](../../construire-base-grist/assets/bases-types/budget-collectivite/lecture.js) |
| 🔧 ENTRETENIR LA BASE | Ce qui cloche, les gestes à refaire, la mise à jour des écrans, effacer les exemples | [`entretenir-la-base.html`](ecrans/entretenir-la-base.html) | [`entretenir.js`](../../construire-base-grist/assets/ecrans/ecrans/entretenir.js) |
| 🔐 GÉRER LA BASE | Qui a accès, avec quel profil, et ce qui doit évoluer | [`gerer-la-base.html`](ecrans/gerer-la-base.html) | [`gerer.js`](../../construire-base-grist/assets/ecrans/ecrans/gerer.js) |
| 🔹 Listes et réglages | Les listes que les autres pages proposent, et les fonctions du service | [`listes-et-reglages.html`](ecrans/listes-et-reglages.html) | [`listes.js`](../../construire-base-grist/assets/ecrans/ecrans/listes.js) |

Partir de votre extraction plutôt que des données inventées : [mode d’emploi](../../construire-base-grist/references/base-budget.md). Avant d'inviter l'équipe : page « Gérer la base », **« Poser les droits »** ([qui voit quoi, jusqu'à la cellule](../../construire-base-grist/references/droits.md)).

**Déjà installée ?** « Entretenir la base », « Chercher une mise à jour » remplace les écrans, sans toucher aux données. Les calculs et les colonnes, eux, se reportent [avec la notice](../../construire-base-grist/references/maintenance-base-en-service.md).

**Les trois fiches à remettre**, tirées de la base : utilisateurs, gestionnaire, service informatique. `python3 scripts/fiches.py assets/bases-types/budget-collectivite.json --dossier fiches`. Qui la tient : [« Gérer la base »](../../construire-base-grist/references/gerer-la-base.md) ; côté DSI : [« Maintenance de la base »](../../construire-base-grist/references/maintenance-dsi.md).

## Je développe : le code et les outils
**La base entière tient dans [`budget-collectivite.json`](../../construire-base-grist/assets/bases-types/budget-collectivite.json)** : 22 tables, 173 colonnes dont 20 calculées, 10 écrans, menu et données inventées. [Le format, sur un exemple de vingt lignes](../../docs/technique.md#une-base-dans-un-fichier).

```bash
cd construire-base-grist
python3 scripts/fabriquer_base.py assets/bases-types/budget-collectivite.json --controle          # vérifie le fichier, sans réseau

export GRIST_API_KEY=…        # Windows : set GRIST_API_KEY=…      ne la donner à personne
python3 scripts/fabriquer_base.py assets/bases-types/budget-collectivite.json --serveur https://docs.getgrist.com --espace 12345
```
`--sans-donnees` ne garde que la structure et les listes ; `--sortie base.grist` télécharge le résultat. Pour votre version : copier le `.json`, le modifier, contrôler, fabriquer.

- **Lire les formules** sans rien installer : [essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=budget-collectivite), puis « Vue du code » dans le menu de gauche.
- **Tests** : `python3 -m pytest tests/test_bases_types.py -k budget-collectivite` ; sur un vrai Grist, `tests/test_bases_types_grist_reel.py`.
- **Contribuer** : [les règles](../../AGENTS.md), [comment proposer](../../CONTRIBUTING.md). Licence EUPL 1.2.

## Avant de se lancer
- Un budget non voté est un document préparatoire : choisir l'hébergement et les invités avant d'y mettre de vrais chiffres.
- La base lit une extraction du logiciel financier ; elle ne le remplace pas et n'y renvoie rien.
- **Aucun droit d'accès n'est posé au départ.** Décider qui voit, qui saisit, qui décide, puis « Poser les droits » dans « Gérer la base », avant d'inviter : [les cinq questions](../../construire-base-grist/references/droits.md).
- **Nommer un gestionnaire et son remplaçant.** Sans eux, la base se dégrade : [le rôle](../../construire-base-grist/references/gerer-la-base.md).

**La même base peut servir pour** : le budget d'un établissement ou d'un syndicat, un plan pluriannuel d'investissement.
