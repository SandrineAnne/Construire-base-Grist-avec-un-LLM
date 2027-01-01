<!-- Page fabriquée par bases/assembler.py : modifier catalogue.json ou la base, puis relancer. -->
# 🎓 Ateliers et permanences

[Accueil](../../README.md) · [Les onze bases](../README.md)

Les séances, les inscrits, les présents, les salles. Et ce que les élus demandent toujours : combien de personnes, venues d'où, et quelles communes ne sont pas couvertes.

[![Aperçu de la base « Ateliers et permanences », avec des données inventées](apercu.png)](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=ateliers-permanences)

**[▶ Essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=ateliers-permanences)** · **[Télécharger la base Grist](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/ateliers-permanences.grist)** · **[Télécharger la skill](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/bases/ateliers-permanences/ateliers-permanences-grist.skill)** · [Le code](../../construire-base-grist/assets/bases-types/ateliers-permanences.json) · [Les écrans](ecrans/)

L'essai ouvre un vrai Grist dans le navigateur : ni compte, ni installation. Noms et montants sont inventés, rien n'est enregistré, on ne peut rien casser.

**À la place de** : la feuille d'inscription, la feuille de présence, le bilan annuel compté à la main.

**À essayer**
- « Inscrire » : une personne en attente, la bonne séance est déjà proposée
- « Faire l'appel » : « Tous présents », puis corriger un absent
- « Rendre compte » : zones blanches et bassin d'origine, puis le PDF A4 paysage
- « Carte des séances » : filtrer par dates, intervenant et thème

| Je débute | Je connais un peu Grist | Je développe |
|---|---|---|
| [La refaire pas à pas](#je-débute--la-refaire-pas-à-pas) | [L'adapter à mon service](#je-connais-un-peu-grist--ladapter) | [Le code et les outils](#je-développe--le-code-et-les-outils) |

## Je débute : la refaire pas à pas
1. **[Essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=ateliers-permanences)**, cinq minutes, en suivant « À essayer » ci-dessus.
2. **[Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/ateliers-permanences.grist)**. Dans Grist, choisir **Ajouter > Importer un document** et prendre ce fichier. Elle est à vous. Pas encore de Grist ? [Comment en ouvrir un gratuitement](../../docs/decouvrir.md).
3. **Se faire aider par un assistant IA.** [Télécharger la skill](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/bases/ateliers-permanences/ateliers-permanences-grist.skill), l'ajouter aux skills de Claude, puis lui dire :
   > Je voudrais adapter cette base à mon service. Pose-moi tes questions une par une, puis montre-moi un résumé avant de construire.

   Avec un autre assistant : lui joindre [`SKILL.md`](SKILL.md) et [le code de la base](../../construire-base-grist/assets/bases-types/ateliers-permanences.json), puis dire la même phrase.
4. **Préparer vos réponses.** L'assistant vous demandera :
   - Quels thèmes, quels lieux, combien de places ?
   - Faut-il se réinscrire à chaque séance ?
   - Que doit dire le bilan de fin d'année ?
   - Sur quel territoire dessiner les cartes ?
5. **Mettre vos vraies données**, sur votre poste, sans les montrer à l'assistant. [`preparer-import-grist.html`](../../construire-base-grist/assets/outils-navigateur/) prépare toutes les tables d'un coup, sur votre poste. [Comment s'en servir](../../construire-base-grist/references/reprise-donnees.md).

## Je connais un peu Grist : l'adapter
**D'abord les listes.** Remplacer les valeurs inventées de : « Salles », « Fonctions ». Le reste suit.

| Table | Ce que c'est | Colonnes | dont calculées |
|---|---|---|---|
| Thèmes | liste de réglage | 1 | – |
| Salles | liste de réglage | 4 | – |
| Habitants | ce qu'on suit | 8 | 1 |
| Séances | ce qui se passe | 13 | 5 |
| Inscriptions et présences | ce qui se passe | 18 | 13 |
| Demandes de salle | ce qui se passe | 7 | 1 |
| Notes entre intervenants | ce qui se passe | 6 | – |
| Accès | ce qu'on suit | 6 | 1 |
| Demandes d’évolution | ce qui se passe | 7 | – |
| Fonctions | liste de réglage | 2 | – |
| Contrôles | suivi | 8 | 4 |
| Entretien | ce qui se passe | 9 | 2 |

**Les écrans, à copier-coller.** Ouvrir le code, tout copier. Dans Grist : ajouter une vue « Widget Creator » (« Custom Widget Builder » sur une ancienne version), coller, choisir la table et donner l'accès complet. Les réglages (tables, colonnes, mots) sont dans le bloc `CONFIG`, en tête du code.

| Page | Ce qu'elle fait | Code prêt à coller | Modèle d'origine |
|---|---|---|---|
| GUICHET UNIQUE | La page d'entrée : chercher, voir une fiche, saisir, suivre, importer un tableur | [`guichet-unique.html`](ecrans/guichet-unique.html) | [`guichet.html`](../../construire-base-grist/assets/widgets-modeles/guichet.html) |
| 📅 SÉANCES | Le calendrier, et les places qui restent | [`seances.html`](ecrans/seances.html) | [`seances.js`](../../construire-base-grist/assets/bases-types/ateliers-permanences/seances.js) |
| 🔹 Inscrire | La bonne séance pour un habitant | [`inscrire.html`](ecrans/inscrire.html) | [`inscrire.js`](../../construire-base-grist/assets/bases-types/ateliers-permanences/inscrire.js) |
| 🔹 Faire l’appel | Qui est venu | [`faire-lappel.html`](ecrans/faire-lappel.html) | [`appel.js`](../../construire-base-grist/assets/bases-types/ateliers-permanences/appel.js) |
| 🔹 Préparer | Les salles à confirmer, et ce qui reste à faire | [`preparer.html`](ecrans/preparer.html) | [`preparer.js`](../../construire-base-grist/assets/bases-types/ateliers-permanences/preparer.js) |
| RENDRE COMPTE | Statistiques, zones blanches et cartes | [`rendre-compte.html`](ecrans/rendre-compte.html) | [`statistiques.html`](../../construire-base-grist/assets/widgets-modeles/statistiques.html) |
| Carte des séances | Où ont lieu les séances | [`carte-des-seances.html`](ecrans/carte-des-seances.html) | [`carte-seances.html`](../../construire-base-grist/assets/widgets-modeles/carte-seances.html) |
| 🔧 ENTRETENIR LA BASE | Ce qui cloche, les gestes à refaire, la mise à jour des écrans, effacer les exemples | [`entretenir-la-base.html`](ecrans/entretenir-la-base.html) | [`entretenir.js`](../../construire-base-grist/assets/ecrans/ecrans/entretenir.js) |
| 🔐 GÉRER LA BASE | Qui a accès, avec quel profil, et ce qui doit évoluer | [`gerer-la-base.html`](ecrans/gerer-la-base.html) | [`gerer.js`](../../construire-base-grist/assets/ecrans/ecrans/gerer.js) |
| 🔹 Listes et réglages | Les listes que les autres pages proposent, et les fonctions du service | [`listes-et-reglages.html`](ecrans/listes-et-reglages.html) | [`listes.js`](../../construire-base-grist/assets/ecrans/ecrans/listes.js) |

Créer la structure sans les données inventées : `--sans-donnees`, voir ci-dessous. Avant d'inviter l'équipe : page « Gérer la base », **« Poser les droits »** ([qui voit quoi, jusqu'à la cellule](../../construire-base-grist/references/droits.md)).

**Déjà installée ?** « Entretenir la base », « Chercher une mise à jour » remplace les écrans, sans toucher aux données. Les calculs et les colonnes, eux, se reportent [avec la notice](../../construire-base-grist/references/maintenance-base-en-service.md).

**Les trois fiches à remettre**, tirées de la base : utilisateurs, gestionnaire, service informatique. `python3 scripts/fiches.py assets/bases-types/ateliers-permanences.json --dossier fiches`. Qui la tient : [« Gérer la base »](../../construire-base-grist/references/gerer-la-base.md) ; côté DSI : [« Maintenance de la base »](../../construire-base-grist/references/maintenance-dsi.md).

## Je développe : le code et les outils
**La base entière tient dans [`ateliers-permanences.json`](../../construire-base-grist/assets/bases-types/ateliers-permanences.json)** : 12 tables, 89 colonnes dont 27 calculées, 10 écrans, menu et données inventées. [Le format, sur un exemple de vingt lignes](../../docs/technique.md#une-base-dans-un-fichier).

```bash
cd construire-base-grist
python3 scripts/fabriquer_base.py assets/bases-types/ateliers-permanences.json --controle          # vérifie le fichier, sans réseau

export GRIST_API_KEY=…        # Windows : set GRIST_API_KEY=…      ne la donner à personne
python3 scripts/fabriquer_base.py assets/bases-types/ateliers-permanences.json --serveur https://docs.getgrist.com --espace 12345
```
`--sans-donnees` ne garde que la structure et les listes ; `--sortie base.grist` télécharge le résultat. Pour votre version : copier le `.json`, le modifier, contrôler, fabriquer.

- **Lire les formules** sans rien installer : [essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=ateliers-permanences), puis « Vue du code » dans le menu de gauche.
- **Tests** : `python3 -m pytest tests/test_bases_types.py -k ateliers-permanences` ; sur un vrai Grist, `tests/test_bases_types_grist_reel.py`.
- **Contribuer** : [les règles](../../AGENTS.md), [comment proposer](../../CONTRIBUTING.md). Licence EUPL 1.2.

## Avant de se lancer
- Des habitants y figurent : prévenir votre délégué à la protection des données et fixer une durée de conservation.
- Les cartes masquent les petits nombres : garder ce réglage.
- **Aucun droit d'accès n'est posé au départ.** Décider qui voit, qui saisit, qui décide, puis « Poser les droits » dans « Gérer la base », avant d'inviter : [les cinq questions](../../construire-base-grist/references/droits.md).
- **Nommer un gestionnaire et son remplaçant.** Sans eux, la base se dégrade : [le rôle](../../construire-base-grist/references/gerer-la-base.md).

**La même base peut servir pour** : des permanences sociales, des formations internes, des animations en médiathèque.
