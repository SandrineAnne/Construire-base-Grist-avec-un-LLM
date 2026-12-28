<!-- Page fabriquée par bases/assembler.py : modifier catalogue.json ou la base, puis relancer. -->
# 💶 Subventions, de la demande au bilan

[Accueil](../../README.md) · [Les onze bases](../README.md)

Une demande arrive, on l'instruit, la commission décide, on verse, on réclame le bilan. Le dossier change de situation tout seul, et l'enveloppe se vide sous vos yeux.

[![Aperçu de la base « Subventions, de la demande au bilan », avec des données inventées](apercu.png)](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=subventions)

**[▶ Essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=subventions)** · **[Télécharger la base Grist](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/subventions.grist)** · **[Télécharger la skill](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/bases/subventions/subventions-grist.skill)** · [Le code](../../construire-base-grist/assets/bases-types/subventions.json) · [Les écrans](ecrans/)

L'essai ouvre un vrai Grist dans le navigateur : ni compte, ni installation. Noms et montants sont inventés, rien n'est enregistré, on ne peut rien casser.

**À la place de** : le tableau des demandes, celui de la commission, celui des versements, et le pense-bête des bilans à réclamer.

**À essayer**
- « Suivre les dossiers » : cliquer « Dossier complet », il part en commission tout seul
- « Commission » : « Noter la décision », l'enveloppe se vide et le versement à faire apparaît
- « Organismes » : ouvrir un nom, toutes ses aides sont là
- « Rendre compte », onglet « Cartes » : montants par commune ou intercommunalité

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
   - Quels dispositifs, avec quelle enveloppe chacun ?
   - Qui décide : commission, bureau, président ?
   - Versement en une fois, ou acompte puis solde ?
   - Quelles pièces faut-il pour qu'un dossier soit complet ?
5. **Mettre vos vraies données**, sur votre poste, sans les montrer à l'assistant. [`preparer-import-grist.html`](../../construire-base-grist/assets/outils-navigateur/) prépare toutes les tables d'un coup, sur votre poste. [Comment s'en servir](../../construire-base-grist/references/reprise-donnees.md).

## Je connais un peu Grist : l'adapter
**D'abord les listes.** Remplacer les valeurs inventées de : « Enveloppes », « Fonctions ». Le reste suit.

| Table | Ce que c'est | Colonnes | dont calculées |
|---|---|---|---|
| Enveloppes | liste de réglage | 6 | 3 |
| Organismes | ce qu'on suit | 7 | 2 |
| Dossiers | ce qu'on suit | 18 | 9 |
| Décisions de commission | ce qui se passe | 6 | 1 |
| Versements | ce qui se passe | 7 | 2 |
| Accès | ce qu'on suit | 6 | 1 |
| Demandes d’évolution | ce qui se passe | 7 | – |
| Fonctions | liste de réglage | 2 | – |
| Contrôles | suivi | 8 | 4 |
| Entretien | ce qui se passe | 9 | 2 |

**Les écrans, à copier-coller.** Ouvrir le code, tout copier. Dans Grist : ajouter une vue « Widget Creator » (« Custom Widget Builder » sur une ancienne version), coller, choisir la table et donner l'accès complet. Les réglages (tables, colonnes, mots) sont dans le bloc `CONFIG`, en tête du code.

| Page | Ce qu'elle fait | Code prêt à coller | Modèle d'origine |
|---|---|---|---|
| GUICHET UNIQUE | La page d'entrée : chercher, voir une fiche, saisir, suivre, importer un tableur | [`guichet-unique.html`](ecrans/guichet-unique.html) | [`guichet.html`](../../construire-base-grist/assets/widgets-modeles/guichet.html) |
| 📁 SUIVRE LES DOSSIERS | Où en est chaque demande, et le geste suivant | [`suivre-les-dossiers.html`](ecrans/suivre-les-dossiers.html) | [`dossiers.js`](../../construire-base-grist/assets/bases-types/subventions/dossiers.js) |
| 🔹 Commission | L'ordre du jour, les décisions, et ce qui resterait dans chaque enveloppe | [`commission.html`](ecrans/commission.html) | [`commission.js`](../../construire-base-grist/assets/bases-types/subventions/commission.js) |
| 🔹 Versements | Ce qui est à payer, et ce qui est payé, mois par mois | [`versements.html`](ecrans/versements.html) | [`versements.js`](../../construire-base-grist/assets/bases-types/subventions/versements.js) |
| 🔹 Organismes | Un organisme, son contact, tout ce qu'il a reçu | [`organismes.html`](ecrans/organismes.html) | [`organismes.js`](../../construire-base-grist/assets/bases-types/subventions/organismes.js) |
| RENDRE COMPTE | Tableau de bord, territoires et cartes ; se règle tout seul sur la table choisie | [`rendre-compte.html`](ecrans/rendre-compte.html) | [`indicateurs.html`](../../construire-base-grist/assets/widgets-modeles/indicateurs.html) |
| 🔧 ENTRETENIR LA BASE | Ce qui cloche, les gestes à refaire, la mise à jour des écrans, effacer les exemples | [`entretenir-la-base.html`](ecrans/entretenir-la-base.html) | [`entretenir.js`](../../construire-base-grist/assets/ecrans/ecrans/entretenir.js) |
| 🔐 GÉRER LA BASE | Qui a accès, avec quel profil, et ce qui doit évoluer | [`gerer-la-base.html`](ecrans/gerer-la-base.html) | [`gerer.js`](../../construire-base-grist/assets/ecrans/ecrans/gerer.js) |
| 🔹 Listes et réglages | Les listes que les autres pages proposent, et les fonctions du service | [`listes-et-reglages.html`](ecrans/listes-et-reglages.html) | [`listes.js`](../../construire-base-grist/assets/ecrans/ecrans/listes.js) |

Créer la structure sans les données inventées : `--sans-donnees`, voir ci-dessous. Avant d'inviter l'équipe : page « Gérer la base », **« Poser les droits »** ([qui voit quoi, jusqu'à la cellule](../../construire-base-grist/references/droits.md)).

**Les trois fiches à remettre**, tirées de la base : utilisateurs, gestionnaire, service informatique. `python3 scripts/fiches.py assets/bases-types/subventions.json --dossier fiches`. Qui la tient : [« Gérer la base »](../../construire-base-grist/references/gerer-la-base.md) ; côté DSI : [« Maintenance de la base »](../../construire-base-grist/references/maintenance-dsi.md).

## Je développe : le code et les outils
**La base entière tient dans [`subventions.json`](../../construire-base-grist/assets/bases-types/subventions.json)** : 10 tables, 76 colonnes dont 24 calculées, 9 écrans, menu et données inventées. [Le format, sur un exemple de vingt lignes](../../docs/technique.md#une-base-dans-un-fichier).

```bash
cd construire-base-grist
python3 scripts/fabriquer_base.py assets/bases-types/subventions.json --controle          # vérifie le fichier, sans réseau

export GRIST_API_KEY=…        # Windows : set GRIST_API_KEY=…      ne la donner à personne
python3 scripts/fabriquer_base.py assets/bases-types/subventions.json --serveur https://docs.getgrist.com --espace 12345
```
`--sans-donnees` ne garde que la structure et les listes ; `--sortie base.grist` télécharge le résultat. Pour votre version : copier le `.json`, le modifier, contrôler, fabriquer.

- **Lire les formules** sans rien installer : [essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=subventions), puis « Vue du code » dans le menu de gauche.
- **Tests** : `python3 -m pytest tests/test_bases_types.py -k subventions` ; sur un vrai Grist, `tests/test_bases_types_grist_reel.py`.
- **Contribuer** : [les règles](../../AGENTS.md), [comment proposer](../../CONTRIBUTING.md). Licence EUPL 1.2.

## Avant de se lancer
- Les noms et coordonnées des responsables d'associations sont des données personnelles : ne garder que l'utile.
- La base prépare et suit ; le paiement reste dans le logiciel financier.
- **Aucun droit d'accès n'est posé au départ.** Décider qui voit, qui saisit, qui décide, puis « Poser les droits » dans « Gérer la base », avant d'inviter : [les cinq questions](../../construire-base-grist/references/droits.md).
- **Nommer un gestionnaire et son remplaçant.** Sans eux, la base se dégrade : [le rôle](../../construire-base-grist/references/gerer-la-base.md).

**La même base peut servir pour** : des appels à projets, des bourses, des aides aux communes, toute demande qu'on instruit puis qu'on décide.
