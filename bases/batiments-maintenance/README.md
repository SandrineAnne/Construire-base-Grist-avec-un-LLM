<!-- Page fabriquée par bases/assembler.py : modifier catalogue.json ou la base, puis relancer. -->
# 🏫 Bâtiments : maintenance et sécurité

[Accueil](../../README.md) · [Les onze bases](../README.md)

Chaque site, ses équipements, ses contrôles obligatoires, ses anomalies. Ce qui est en retard se voit sur la carte, et la fiche pour la commission de sécurité s'imprime en une page.

[![Aperçu de la base « Bâtiments : maintenance et sécurité », avec des données inventées](apercu.png)](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=batiments-maintenance)

**[▶ Essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=batiments-maintenance)** · **[Télécharger la base Grist](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/batiments-maintenance.grist)** · **[Télécharger la skill](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/bases/batiments-maintenance/batiments-maintenance-grist.skill)** · [Le code](../../construire-base-grist/assets/bases-types/batiments-maintenance.json) · [Les écrans](ecrans/)

L'essai ouvre un vrai Grist dans le navigateur : ni compte, ni installation. Noms et montants sont inventés, rien n'est enregistré, on ne peut rien casser.

**À la place de** : un tableur par bâtiment, les rapports PDF qu'on relit un par un, le tableau des échéances.

**À essayer**
- « Ce qui arrive » : noter un contrôle en retard, la prochaine échéance se calcule
- « Connaître un site » : ses équipements, ses échéances, ses anomalies, en une fiche
- « Visite de sécurité » : la fiche d'un site en une page, à emporter
- « Lire un rapport PDF » : un rapport inventé est déjà joint
- Au guichet, « Importer un fichier Excel », avec un tableur inventé

| Je débute | Je connais un peu Grist | Je développe |
|---|---|---|
| [La refaire pas à pas](#je-débute--la-refaire-pas-à-pas) | [L'adapter à mon service](#je-connais-un-peu-grist--ladapter) | [Le code et les outils](#je-développe--le-code-et-les-outils) |

## Je débute : la refaire pas à pas
1. **[Essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=batiments-maintenance)**, cinq minutes, en suivant « À essayer » ci-dessus.
2. **[Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/batiments-maintenance.grist)**. Dans Grist, choisir **Ajouter > Importer un document** et prendre ce fichier. Elle est à vous. Pas encore de Grist ? [Comment en ouvrir un gratuitement](../../docs/decouvrir.md).
3. **Se faire aider par un assistant IA.** [Télécharger la skill](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/bases/batiments-maintenance/batiments-maintenance-grist.skill), l'ajouter aux skills de Claude, puis lui dire :
   > Je voudrais adapter cette base à mon service. Pose-moi tes questions une par une, puis montre-moi un résumé avant de construire.

   Avec un autre assistant : lui joindre [`SKILL.md`](SKILL.md) et [le code de la base](../../construire-base-grist/assets/bases-types/batiments-maintenance.json), puis dire la même phrase.
4. **Préparer vos réponses.** L'assistant vous demandera :
   - Quelles familles d'équipements, et quel contrôle tous les combien ?
   - Qui intervient sur place, et avec quel appareil ?
   - Vos sites ont-ils un code et des coordonnées ?
   - Que se passe-t-il quand une anomalie est signalée ?
5. **Mettre vos vraies données**, sur votre poste, sans les montrer à l'assistant. [`preparer-import-grist.html`](../../construire-base-grist/assets/outils-navigateur/) prépare toutes les tables d'un coup, sur votre poste. [Comment s'en servir](../../construire-base-grist/references/reprise-donnees.md).

## Je connais un peu Grist : l'adapter
**D'abord les listes.** Remplacer les valeurs inventées de : « Familles d’équipements », « Fonctions ». Le reste suit.

| Table | Ce que c'est | Colonnes | dont calculées |
|---|---|---|---|
| Familles d’équipements | liste de réglage | 3 | – |
| Mainteneurs | liste de réglage | 1 | – |
| Sites | ce qu'on suit | 16 | 4 |
| Équipements | ce qu'on suit | 15 | – |
| Contrôles | ce qui se passe | 13 | 2 |
| Échéances de contrôle | suivi | 12 | 9 |
| Anomalies | alertes | 11 | – |
| Accès | ce qu'on suit | 6 | 1 |
| Demandes d’évolution | ce qui se passe | 7 | – |
| Fonctions | liste de réglage | 2 | – |
| Contrôles | suivi | 8 | 4 |
| Entretien | ce qui se passe | 9 | 2 |

**Les écrans, à copier-coller.** Ouvrir le code, tout copier. Dans Grist : ajouter une vue « Widget Creator » (« Custom Widget Builder » sur une ancienne version), coller, choisir la table et donner l'accès complet. Les réglages (tables, colonnes, mots) sont dans le bloc `CONFIG`, en tête du code.

| Page | Ce qu'elle fait | Code prêt à coller | Modèle d'origine |
|---|---|---|---|
| GUICHET UNIQUE | La page d'entrée : chercher, voir une fiche, saisir, suivre, importer un tableur | [`guichet-unique.html`](ecrans/guichet-unique.html) | [`guichet.html`](../../construire-base-grist/assets/widgets-modeles/guichet.html) |
| 📅 CE QUI ARRIVE | Les contrôles en retard et à venir, et ceux qui sont faits | [`ce-qui-arrive.html`](ecrans/ce-qui-arrive.html) | [`echeances.js`](../../construire-base-grist/assets/bases-types/batiments-maintenance/echeances.js) |
| 🔹 Anomalies | Ce qui ne marche pas, qui s'en occupe | [`anomalies.html`](ecrans/anomalies.html) | [`a-reparer.js`](../../construire-base-grist/assets/bases-types/batiments-maintenance/a-reparer.js) |
| Lire un rapport PDF | Un rapport de contrôle, lu sur le poste et rangé dans la base | [`lire-un-rapport-pdf.html`](ecrans/lire-un-rapport-pdf.html) | [`analyseur-pdf.html`](../../construire-base-grist/assets/widgets-modeles/analyseur-pdf.html) |
| 🏫 CONNAÎTRE UN SITE | Un site, ses équipements, et ce qui cloche | [`connaitre-un-site.html`](ecrans/connaitre-un-site.html) | [`sites.js`](../../construire-base-grist/assets/bases-types/batiments-maintenance/sites.js) |
| Visite de sécurité | La fiche d'un site en une page, à emporter à la commission | [`visite-de-securite.html`](ecrans/visite-de-securite.html) | [`fiche-selection.html`](../../construire-base-grist/assets/widgets-modeles/fiche-selection.html) |
| Relevé sur place | Ajouter un équipement depuis un téléphone | [`releve-sur-place.html`](ecrans/releve-sur-place.html) | [`formulaire-saisie.html`](../../construire-base-grist/assets/widgets-modeles/formulaire-saisie.html) |
| Carte des sites | Où sont les sites, et lesquels ont un retard | [`carte-des-sites.html`](ecrans/carte-des-sites.html) | [`carte-etiquettes.html`](../../construire-base-grist/assets/widgets-modeles/carte-etiquettes.html) |
| RENDRE COMPTE | Tableau de bord, territoires et cartes ; se règle tout seul sur la table choisie | [`rendre-compte.html`](ecrans/rendre-compte.html) | [`indicateurs.html`](../../construire-base-grist/assets/widgets-modeles/indicateurs.html) |
| 🔧 ENTRETENIR LA BASE | Ce qui cloche, les gestes à refaire, la mise à jour des écrans, effacer les exemples | [`entretenir-la-base.html`](ecrans/entretenir-la-base.html) | [`entretenir.js`](../../construire-base-grist/assets/ecrans/ecrans/entretenir.js) |
| 🔐 GÉRER LA BASE | Qui a accès, avec quel profil, et ce qui doit évoluer | [`gerer-la-base.html`](ecrans/gerer-la-base.html) | [`gerer.js`](../../construire-base-grist/assets/ecrans/ecrans/gerer.js) |
| 🔹 Listes et réglages | Les listes que les autres pages proposent, et les fonctions du service | [`listes-et-reglages.html`](ecrans/listes-et-reglages.html) | [`listes.js`](../../construire-base-grist/assets/ecrans/ecrans/listes.js) |

Créer la structure sans les données inventées : `--sans-donnees`, voir ci-dessous. Avant d'inviter l'équipe : page « Gérer la base », **« Poser les droits »** ([qui voit quoi, jusqu'à la cellule](../../construire-base-grist/references/droits.md)).

**Déjà installée ?** « Entretenir la base », « Chercher une mise à jour » remplace les écrans, sans toucher aux données. Les calculs et les colonnes, eux, se reportent [avec la notice](../../construire-base-grist/references/maintenance-base-en-service.md).

**Les trois fiches à remettre**, tirées de la base : utilisateurs, gestionnaire, service informatique. `python3 scripts/fiches.py assets/bases-types/batiments-maintenance.json --dossier fiches`. Qui la tient : [« Gérer la base »](../../construire-base-grist/references/gerer-la-base.md) ; côté DSI : [« Maintenance de la base »](../../construire-base-grist/references/maintenance-dsi.md).

## Je développe : le code et les outils
**La base entière tient dans [`batiments-maintenance.json`](../../construire-base-grist/assets/bases-types/batiments-maintenance.json)** : 12 tables, 103 colonnes dont 22 calculées, 12 écrans, menu et données inventées. [Le format, sur un exemple de vingt lignes](../../docs/technique.md#une-base-dans-un-fichier).

```bash
cd construire-base-grist
python3 scripts/fabriquer_base.py assets/bases-types/batiments-maintenance.json --controle          # vérifie le fichier, sans réseau

export GRIST_API_KEY=…        # Windows : set GRIST_API_KEY=…      ne la donner à personne
python3 scripts/fabriquer_base.py assets/bases-types/batiments-maintenance.json --serveur https://docs.getgrist.com --espace 12345
```
`--sans-donnees` ne garde que la structure et les listes ; `--sortie base.grist` télécharge le résultat. Pour votre version : copier le `.json`, le modifier, contrôler, fabriquer.

- **Lire les formules** sans rien installer : [essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=batiments-maintenance), puis « Vue du code » dans le menu de gauche.
- **Tests** : `python3 -m pytest tests/test_bases_types.py -k batiments-maintenance` ; sur un vrai Grist, `tests/test_bases_types_grist_reel.py`.
- **Contribuer** : [les règles](../../AGENTS.md), [comment proposer](../../CONTRIBUTING.md). Licence EUPL 1.2.

## Avant de se lancer
- La base rappelle les échéances ; la liste des contrôles obligatoires reste à établir avec votre préventeur.
- Un rapport lu automatiquement se relit : c'est l'agent qui valide les anomalies trouvées.
- **Aucun droit d'accès n'est posé au départ.** Décider qui voit, qui saisit, qui décide, puis « Poser les droits » dans « Gérer la base », avant d'inviter : [les cinq questions](../../construire-base-grist/references/droits.md).
- **Nommer un gestionnaire et son remplaçant.** Sans eux, la base se dégrade : [le rôle](../../construire-base-grist/references/gerer-la-base.md).

**La même base peut servir pour** : des aires de jeux, des ouvrages d'art, des poteaux d'incendie, tout ce qu'on contrôle à date fixe.
