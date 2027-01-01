<!-- Page fabriquée par bases/assembler.py : modifier catalogue.json ou la base, puis relancer. -->
# 🏅 Subventions sportives, du dépôt au vote

[Accueil](../../README.md) · [Les onze bases](../README.md)

Le fichier de la plateforme arrive, le montant se calcule d'après le barème, la base dit ce qui cloche, une personne décide. Le rapport, l'annexe, la délibération et la convention sortent en Word, déjà remplis. En choisissant son département, ses vraies données publiques arrivent en un clic.

[![Aperçu de la base « Subventions sportives, du dépôt au vote », avec des données inventées](apercu.png)](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=subventions)

**[▶ Essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=subventions)** · **[Télécharger la base Grist](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/subventions.grist)** · **[Télécharger la skill](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/bases/subventions/subventions-grist.skill)** · [Le code](../../construire-base-grist/assets/bases-types/subventions.json) · [Les écrans](ecrans/)

L'essai ouvre un vrai Grist dans le navigateur : ni compte, ni installation. Noms et montants sont inventés, rien n'est enregistré, on ne peut rien casser.

> **Un cas d'usage complet est écrit pour cette base** : le problème de départ, la méthode en huit étapes, et comment la refaire avec votre territoire. **[Le lire](../../docs/cas-subventions.md)**

**À la place de** : le tableau d'instruction, la calculette du barème, le rapport et la délibération refaits à la main, et le diaporama de la séance.

**À essayer**
- « Guichet », « Importer », « Données publiques » : choisir son département, la base va chercher ses vraies données ouvertes
- « Guichet », onglet « Importer » : « Essayer avec un export inventé », six dossiers arrivent avec leurs points à vérifier
- « Guichet », onglet « Rapports » : télécharger le rapport, l’annexe et la délibération dans Word
- « Séance » : passer en plein écran, avancer avec les flèches
- « Cartes » : changer d’indicateur, puis cliquer un canton
- « Statistiques » : choisir « Toutes » pour suivre l’évolution d’une année à l’autre
- « Évaluation » : ce que les données disent, et ce qu’elles ne disent pas encore

| Je débute | Je connais un peu Grist | Je développe |
|---|---|---|
| [La refaire pas à pas](#je-débute--la-refaire-pas-à-pas) | [L'adapter à mon service](#je-connais-un-peu-grist--ladapter) | [Le code et les outils](#je-développe--le-code-et-les-outils) |

## Je débute : la refaire pas à pas
1. **[Essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=subventions)**, cinq minutes, en suivant « À essayer » ci-dessus.
2. **[Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/subventions.grist)**. Dans Grist, choisir **Ajouter > Importer un document** et prendre ce fichier. Elle est à vous. Pas encore de Grist ? [Comment en ouvrir un gratuitement](../../docs/decouvrir.md).
3. **Se faire aider par un assistant IA.** [Télécharger la skill](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/bases/subventions/subventions-grist.skill), l'ajouter aux skills de Claude, puis lui dire :
   > Je voudrais adapter cette base à mon service. Pose-moi tes questions une par une, puis montre-moi un résumé avant de construire.

   Avec un autre assistant : lui joindre [`SKILL.md`](SKILL.md) et [le code de la base](../../construire-base-grist/assets/bases-types/subventions.json), puis dire la même phrase.
4. **Préparer vos réponses.** L'assistant vous demandera :
   - Quelles aides, et comment se calcule chacune : barème, pourcentage, forfait, nombre de licenciés ?
   - Avez-vous une délibération votée et son annexe, déjà publiées ? Elles donnent la forme des documents.
   - Sur quelle plateforme les associations déposent-elles leur demande ? Quels sont les titres de colonnes de l'export ?
   - Qui vote : commission permanente, conseil municipal, bureau ?
   - À partir de quel montant versez-vous en deux fois ?
5. **Mettre vos vraies données**, sur votre poste, sans les montrer à l'assistant. D'abord votre territoire : au guichet, « Importer », « Données publiques », choisir son département ou son intercommunalité ; la base lit elle-même les sites publics. Ensuite, les dossiers : ils arrivent au même endroit, depuis l'export de votre plateforme. [Le pas à pas](../../docs/cas-subventions.md#la-refaire-chez-vous).

## Je connais un peu Grist : l'adapter
**D'abord les listes.** Remplacer les valeurs inventées de : « La collectivité », « Règles de calcul », « Textes des documents », « Aides », « Barèmes », « Objectifs », « Indicateurs », « Questions d’évaluation », « Pratique sportive », « Fédérations », « Communes », « Fond de carte », « Sources des données », « Fonctions ». Le reste suit.

| Table | Ce que c'est | Colonnes | dont calculées |
|---|---|---|---|
| La collectivité | liste de réglage | 16 | – |
| Règles de calcul | liste de réglage | 5 | – |
| Textes des documents | liste de réglage | 4 | – |
| Aides | liste de réglage | 24 | – |
| Barèmes | liste de réglage | 12 | – |
| Structures | ce qu'on suit | 15 | – |
| Rapports | ce qu'on suit | 19 | – |
| Dossiers | ce qu'on suit | 39 | 1 |
| Crédits | ce qui se passe | 7 | – |
| Réductions | ce qui se passe | 7 | – |
| Imports | ce qui se passe | 8 | – |
| Bilans | ce qui se passe | 10 | – |
| Élus | ce qu'on suit | 6 | – |
| Absences | ce qui se passe | 4 | – |
| Élus et associations | ce qui se passe | 5 | – |
| Autres aides publiques | ce qui se passe | 7 | – |
| Moyens | ce qui se passe | 6 | – |
| Objectifs | liste de réglage | 4 | – |
| Indicateurs | liste de réglage | 12 | – |
| Questions d’évaluation | liste de réglage | 6 | – |
| Mesures figées | ce qui se passe | 6 | – |
| Pratique sportive | liste de réglage | 7 | – |
| Fédérations | liste de réglage | 10 | – |
| Communes | liste de réglage | 11 | – |
| Fond de carte | liste de réglage | 6 | – |
| Sources des données | liste de réglage | 8 | – |
| Accès | ce qu'on suit | 6 | 1 |
| Demandes d’évolution | ce qui se passe | 7 | – |
| Fonctions | liste de réglage | 2 | – |
| Contrôles | suivi | 8 | 4 |
| Entretien | ce qui se passe | 9 | 2 |

**Les écrans, à copier-coller.** Ouvrir le code, tout copier. Dans Grist : ajouter une vue « Widget Creator » (« Custom Widget Builder » sur une ancienne version), coller, choisir la table et donner l'accès complet. Ces écrans lisent plusieurs tables : garder leurs noms et ceux de leurs colonnes.

| Page | Ce qu'elle fait | Code prêt à coller | Modèle d'origine |
|---|---|---|---|
| GUICHET | Importer, instruire, reporter, faire le rapport et suivre les bilans | [`guichet.html`](ecrans/guichet.html) | [`guichet.html`](../../construire-base-grist/assets/bases-types/subventions/guichet.html) |
| SÉANCE | Présenter un rapport aux élus, écran après écran | [`seance.html`](ecrans/seance.html) | [`seance.html`](../../construire-base-grist/assets/bases-types/subventions/seance.html) |
| CARTES | Les aides, les licences et les équipements, par canton, commune ou intercommunalité | [`cartes.html`](ecrans/cartes.html) | [`cartes.html`](../../construire-base-grist/assets/bases-types/subventions/cartes.html) |
| STATISTIQUES | Les aides par discipline, par territoire, par taille, et les autres financeurs | [`statistiques.html`](ecrans/statistiques.html) | [`statistiques.html`](../../construire-base-grist/assets/bases-types/subventions/statistiques.html) |
| ÉVALUATION | Six objectifs, vingt indicateurs, et les questions sans réponse | [`evaluation.html`](ecrans/evaluation.html) | [`evaluation.html`](../../construire-base-grist/assets/bases-types/subventions/evaluation.html) |
| 📁 STRUCTURES | Une fiche par association, avec toutes ses demandes | [`structures.html`](ecrans/structures.html) | [`structures.js`](../../construire-base-grist/assets/bases-types/subventions/structures.js) |
| 💶 Crédits et barèmes | Crédits, virements, aides, barèmes et nombres du règlement | [`credits-et-baremes.html`](ecrans/credits-et-baremes.html) | [`credits.js`](../../construire-base-grist/assets/bases-types/subventions/credits.js) |
| 📝 La collectivité | Le nom, les élus, le modèle de convention | [`la-collectivite.html`](ecrans/la-collectivite.html) | [`collectivite.js`](../../construire-base-grist/assets/bases-types/subventions/collectivite.js) |
| 🔧 ENTRETENIR LA BASE | Ce qui cloche, les gestes à refaire, effacer les exemples | [`entretenir-la-base.html`](ecrans/entretenir-la-base.html) | [`entretenir.js`](../../construire-base-grist/assets/ecrans/ecrans/entretenir.js) |
| 🔐 GÉRER LA BASE | Qui a accès, avec quel profil, et ce qui doit évoluer | [`gerer-la-base.html`](ecrans/gerer-la-base.html) | [`gerer.js`](../../construire-base-grist/assets/ecrans/ecrans/gerer.js) |
| 🔹 Listes et réglages | Les autres listes de référence | [`listes-et-reglages.html`](ecrans/listes-et-reglages.html) | [`listes.js`](../../construire-base-grist/assets/ecrans/ecrans/listes.js) |

Créer la structure sans les données inventées : `--sans-donnees`, voir ci-dessous. Avant d'inviter l'équipe : page « Gérer la base », **« Poser les droits »** ([qui voit quoi, jusqu'à la cellule](../../construire-base-grist/references/droits.md)).

**Déjà installée ?** « Entretenir la base », « Chercher une mise à jour » remplace les écrans, sans toucher aux données. Les calculs et les colonnes, eux, se reportent [avec la notice](../../construire-base-grist/references/maintenance-base-en-service.md).

**Les trois fiches à remettre**, tirées de la base : utilisateurs, gestionnaire, service informatique. `python3 scripts/fiches.py assets/bases-types/subventions.json --dossier fiches`. Qui la tient : [« Gérer la base »](../../construire-base-grist/references/gerer-la-base.md) ; côté DSI : [« Maintenance de la base »](../../construire-base-grist/references/maintenance-dsi.md).

## Je développe : le code et les outils
**La base entière tient dans [`subventions.json`](../../construire-base-grist/assets/bases-types/subventions.json)** : 31 tables, 296 colonnes dont 8 calculées, 11 écrans, menu et données inventées. [Le format, sur un exemple de vingt lignes](../../docs/technique.md#une-base-dans-un-fichier).

```bash
cd construire-base-grist
python3 scripts/fabriquer_base.py assets/bases-types/subventions.json --controle          # vérifie le fichier, sans réseau

export GRIST_API_KEY=…        # Windows : set GRIST_API_KEY=…      ne la donner à personne
python3 scripts/fabriquer_base.py assets/bases-types/subventions.json --serveur https://docs.getgrist.com --espace 12345
```
`--sans-donnees` ne garde que la structure et les listes ; `--sortie base.grist` télécharge le résultat. Pour votre version : copier le `.json`, le modifier, contrôler, fabriquer.

- **Lire les formules** sans rien installer : [essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=subventions), puis « Vue du code » dans le menu de gauche.
- **Les cinq grands écrans** s'assemblent à partir de [`sources/`](sources/) : `python3 bases/subventions/assembler.py`. Une règle de calcul n'est écrite qu'une fois, dans [`regles.js`](sources/regles.js).
- **Les données inventées** viennent de [`donnees_fictives.js`](donnees_fictives.js), avec les règles de l'outil : `node bases/subventions/donnees_fictives.js`.
- **Les essais de cette base** : `tests/test_subventions.py`, et `tests/test_subventions_grist_reel.py` sur un vrai Grist.
- **Tests** : `python3 -m pytest tests/test_bases_types.py -k subventions` ; sur un vrai Grist, `tests/test_bases_types_grist_reel.py`.
- **Contribuer** : [les règles](../../AGENTS.md), [comment proposer](../../CONTRIBUTING.md). Licence EUPL 1.2.

## Avant de se lancer
- Les noms et coordonnées des responsables d'associations sont des données personnelles : l'import les laisse de côté. Pour les aides à de jeunes sportifs, seul le club est repris.
- Le modèle de convention est un exemple : le service juridique l'approuve avant tout envoi.
- La base prépare, contrôle et suit ; le paiement reste dans le logiciel financier.
- **Aucun droit d'accès n'est posé au départ.** Décider qui voit, qui saisit, qui décide, puis « Poser les droits » dans « Gérer la base », avant d'inviter : [les cinq questions](../../construire-base-grist/references/droits.md).
- **Nommer un gestionnaire et son remplaçant.** Sans eux, la base se dégrade : [le rôle](../../construire-base-grist/references/gerer-la-base.md).

**La même base peut servir pour** : des aides à la culture, des aides à la vie associative, des appels à projets, toute demande qui finit par une délibération.
