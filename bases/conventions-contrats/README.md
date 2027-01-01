<!-- Page fabriquée par bases/assembler.py : modifier catalogue.json ou la base, puis relancer. -->
# 📜 Conventions et contrats

[Accueil](../../README.md) · [Les onze bases](../README.md)

Ne plus découvrir une reconduction trop tard. La date limite pour se décider est calculée, et les rendez-vous de suivi sont là où on les cherche.

[![Aperçu de la base « Conventions et contrats », avec des données inventées](apercu.png)](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=conventions-contrats)

**[▶ Essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=conventions-contrats)** · **[Télécharger la base Grist](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/conventions-contrats.grist)** · **[Télécharger la skill](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/bases/conventions-contrats/conventions-contrats-grist.skill)** · [Le code](../../construire-base-grist/assets/bases-types/conventions-contrats.json) · [Les écrans](ecrans/)

L'essai ouvre un vrai Grist dans le navigateur : ni compte, ni installation. Noms et montants sont inventés, rien n'est enregistré, on ne peut rien casser.

**À la place de** : le tableau des conventions, et les rappels dans l'agenda de la personne qui est partie.

**À essayer**
- « Renouveler » une convention : la nouvelle période se calcule
- « Rendez-vous de suivi » : le comité oublié est en rouge
- « Partenaires » : tout ce qui lie à lui, pendant qu'il est au téléphone

| Je débute | Je connais un peu Grist | Je développe |
|---|---|---|
| [La refaire pas à pas](#je-débute--la-refaire-pas-à-pas) | [L'adapter à mon service](#je-connais-un-peu-grist--ladapter) | [Le code et les outils](#je-développe--le-code-et-les-outils) |

## Je débute : la refaire pas à pas
1. **[Essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=conventions-contrats)**, cinq minutes, en suivant « À essayer » ci-dessus.
2. **[Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/conventions-contrats.grist)**. Dans Grist, choisir **Ajouter > Importer un document** et prendre ce fichier. Elle est à vous. Pas encore de Grist ? [Comment en ouvrir un gratuitement](../../docs/decouvrir.md).
3. **Se faire aider par un assistant IA.** [Télécharger la skill](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/bases/conventions-contrats/conventions-contrats-grist.skill), l'ajouter aux skills de Claude, puis lui dire :
   > Je voudrais adapter cette base à mon service. Pose-moi tes questions une par une, puis montre-moi un résumé avant de construire.

   Avec un autre assistant : lui joindre [`SKILL.md`](SKILL.md) et [le code de la base](../../construire-base-grist/assets/bases-types/conventions-contrats.json), puis dire la même phrase.
4. **Préparer vos réponses.** L'assistant vous demandera :
   - Quels types d'engagements : conventions, baux, contrats ?
   - Quel préavis, et qui décide de reconduire ?
   - Quels rendez-vous de suivi dans l'année ?
   - Où sont rangés les documents signés ?
5. **Mettre vos vraies données**, sur votre poste, sans les montrer à l'assistant. [`preparer-import-grist.html`](../../construire-base-grist/assets/outils-navigateur/) prépare toutes les tables d'un coup, sur votre poste. [Comment s'en servir](../../construire-base-grist/references/reprise-donnees.md).

## Je connais un peu Grist : l'adapter
**D'abord les listes.** Remplacer les valeurs inventées de : « Fonctions ». Le reste suit.

| Table | Ce que c'est | Colonnes | dont calculées |
|---|---|---|---|
| Partenaires | ce qu'on suit | 4 | 1 |
| Conventions et contrats | ce qu'on suit | 14 | 2 |
| Rendez-vous de suivi | ce qui se passe | 7 | 1 |
| Accès | ce qu'on suit | 6 | 1 |
| Demandes d’évolution | ce qui se passe | 7 | – |
| Fonctions | liste de réglage | 2 | – |
| Contrôles | suivi | 8 | 4 |
| Entretien | ce qui se passe | 9 | 2 |

**Les écrans, à copier-coller.** Ouvrir le code, tout copier. Dans Grist : ajouter une vue « Widget Creator » (« Custom Widget Builder » sur une ancienne version), coller, choisir la table et donner l'accès complet. Les réglages (tables, colonnes, mots) sont dans le bloc `CONFIG`, en tête du code.

| Page | Ce qu'elle fait | Code prêt à coller | Modèle d'origine |
|---|---|---|---|
| 📅 DÉCIDER À TEMPS | Quelle convention réclame une décision, avant la fin du préavis | [`decider-a-temps.html`](ecrans/decider-a-temps.html) | [`decider.js`](../../construire-base-grist/assets/bases-types/conventions-contrats/decider.js) |
| 🔹 Rendez-vous de suivi | Comités, bilans et paiements, mois par mois | [`rendez-vous-de-suivi.html`](ecrans/rendez-vous-de-suivi.html) | [`rendez-vous.js`](../../construire-base-grist/assets/bases-types/conventions-contrats/rendez-vous.js) |
| 🔹 Partenaires | Un partenaire, et tout ce qui lie à lui | [`partenaires.html`](ecrans/partenaires.html) | [`partenaires.js`](../../construire-base-grist/assets/bases-types/conventions-contrats/partenaires.js) |
| RENDRE COMPTE | Tableau de bord, territoires et cartes ; se règle tout seul sur la table choisie | [`rendre-compte.html`](ecrans/rendre-compte.html) | [`indicateurs.html`](../../construire-base-grist/assets/widgets-modeles/indicateurs.html) |
| 🔧 ENTRETENIR LA BASE | Ce qui cloche, les gestes à refaire, la mise à jour des écrans, effacer les exemples | [`entretenir-la-base.html`](ecrans/entretenir-la-base.html) | [`entretenir.js`](../../construire-base-grist/assets/ecrans/ecrans/entretenir.js) |
| 🔐 GÉRER LA BASE | Qui a accès, avec quel profil, et ce qui doit évoluer | [`gerer-la-base.html`](ecrans/gerer-la-base.html) | [`gerer.js`](../../construire-base-grist/assets/ecrans/ecrans/gerer.js) |
| 🔹 Listes et réglages | Les listes que les autres pages proposent, et les fonctions du service | [`listes-et-reglages.html`](ecrans/listes-et-reglages.html) | [`listes.js`](../../construire-base-grist/assets/ecrans/ecrans/listes.js) |
| Reprendre un Excel | La page d'entrée : chercher, voir une fiche, saisir, suivre, importer un tableur | [`reprendre-un-excel.html`](ecrans/reprendre-un-excel.html) | [`guichet.html`](../../construire-base-grist/assets/widgets-modeles/guichet.html) |

Créer la structure sans les données inventées : `--sans-donnees`, voir ci-dessous. Avant d'inviter l'équipe : page « Gérer la base », **« Poser les droits »** ([qui voit quoi, jusqu'à la cellule](../../construire-base-grist/references/droits.md)).

**Déjà installée ?** « Entretenir la base », « Chercher une mise à jour » remplace les écrans, sans toucher aux données. Les calculs et les colonnes, eux, se reportent [avec la notice](../../construire-base-grist/references/maintenance-base-en-service.md).

**Les trois fiches à remettre**, tirées de la base : utilisateurs, gestionnaire, service informatique. `python3 scripts/fiches.py assets/bases-types/conventions-contrats.json --dossier fiches`. Qui la tient : [« Gérer la base »](../../construire-base-grist/references/gerer-la-base.md) ; côté DSI : [« Maintenance de la base »](../../construire-base-grist/references/maintenance-dsi.md).

## Je développe : le code et les outils
**La base entière tient dans [`conventions-contrats.json`](../../construire-base-grist/assets/bases-types/conventions-contrats.json)** : 8 tables, 57 colonnes dont 11 calculées, 8 écrans, menu et données inventées. [Le format, sur un exemple de vingt lignes](../../docs/technique.md#une-base-dans-un-fichier).

```bash
cd construire-base-grist
python3 scripts/fabriquer_base.py assets/bases-types/conventions-contrats.json --controle          # vérifie le fichier, sans réseau

export GRIST_API_KEY=…        # Windows : set GRIST_API_KEY=…      ne la donner à personne
python3 scripts/fabriquer_base.py assets/bases-types/conventions-contrats.json --serveur https://docs.getgrist.com --espace 12345
```
`--sans-donnees` ne garde que la structure et les listes ; `--sortie base.grist` télécharge le résultat. Pour votre version : copier le `.json`, le modifier, contrôler, fabriquer.

- **Lire les formules** sans rien installer : [essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=conventions-contrats), puis « Vue du code » dans le menu de gauche.
- **Tests** : `python3 -m pytest tests/test_bases_types.py -k conventions-contrats` ; sur un vrai Grist, `tests/test_bases_types_grist_reel.py`.
- **Contribuer** : [les règles](../../AGENTS.md), [comment proposer](../../CONTRIBUTING.md). Licence EUPL 1.2.

## Avant de se lancer
- La date de préavis est calculée d'après ce qui est saisi : relire l'article du contrat avant de décider.
- Les pièces signées restent dans votre gestion documentaire ; la base en garde le lien.
- **Aucun droit d'accès n'est posé au départ.** Décider qui voit, qui saisit, qui décide, puis « Poser les droits » dans « Gérer la base », avant d'inviter : [les cinq questions](../../construire-base-grist/references/droits.md).
- **Nommer un gestionnaire et son remplaçant.** Sans eux, la base se dégrade : [le rôle](../../construire-base-grist/references/gerer-la-base.md).

**La même base peut servir pour** : des assurances, des abonnements et licences, des mises à disposition de locaux.
