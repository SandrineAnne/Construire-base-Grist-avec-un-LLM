<!-- Page fabriquée par bases/assembler.py : modifier catalogue.json ou la base, puis relancer. -->
# 🏊 Planning en temps annualisé

[Accueil](../../README.md) · [Les onze bases](../README.md)

Piscine, office de tourisme, ATSEM : des semaines hautes, des semaines basses, et 1 607 heures à tenir. La base montre qui manque, propose qui peut venir sans gêner un repos, et chacun lit d'où viennent ses heures, ligne par ligne.

[![Aperçu de la base « Planning en temps annualisé », avec des données inventées](apercu.png)](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=planning-annualise)

**[▶ Essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=planning-annualise)** · **[Télécharger la base Grist](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/planning-annualise.grist)** · **[Télécharger la skill](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/bases/planning-annualise/planning-annualise-grist.skill)** · [Le code](../../construire-base-grist/assets/bases-types/planning-annualise.json) · [Les écrans](ecrans/)

L'essai ouvre un vrai Grist dans le navigateur : ni compte, ni installation. Noms et montants sont inventés, rien n'est enregistré, on ne peut rien casser.

**À la place de** : le fichier Excel du planning, celui des compteurs d'heures et les feuilles collées au mur.

**À essayer**
- « Préparer la semaine » : deux créneaux sont à pourvoir, cliquer sur un remplaçant proposé
- « Relevé d’un agent » : choisir l’agent 8, lire d’où viennent ses heures, puis imprimer
- « Organiser l’année » : choisir une semaine type, cliquer sur une semaine, les heures de l’équipe changent
- « Règles du temps » : passer le repos entre deux journées de 11 à 13 heures, les alertes suivent

| Je débute | Je connais un peu Grist | Je développe |
|---|---|---|
| [La refaire pas à pas](#je-débute--la-refaire-pas-à-pas) | [L'adapter à mon service](#je-connais-un-peu-grist--ladapter) | [Le code et les outils](#je-développe--le-code-et-les-outils) |

## Je débute : la refaire pas à pas
1. **[Essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=planning-annualise)**, cinq minutes, en suivant « À essayer » ci-dessus.
2. **[Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/planning-annualise.grist)**. Dans Grist, choisir **Ajouter > Importer un document** et prendre ce fichier. Elle est à vous. Pas encore de Grist ? [Comment en ouvrir un gratuitement](../../docs/decouvrir.md).
3. **Se faire aider par un assistant IA.** [Télécharger la skill](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/bases/planning-annualise/planning-annualise-grist.skill), l'ajouter aux skills de Claude, puis lui dire :
   > Je voudrais adapter cette base à mon service. Pose-moi tes questions une par une, puis montre-moi un résumé avant de construire.

   Avec un autre assistant : lui joindre [`SKILL.md`](SKILL.md) et [le code de la base](../../construire-base-grist/assets/bases-types/planning-annualise.json), puis dire la même phrase.
4. **Préparer vos réponses.** L'assistant vous demandera :
   - Quels services sont au temps annualisé, et quand commence l'année de décompte ?
   - Quelles semaines types dans l'année : scolaire, vacances, été, fermeture ?
   - Combien de personnes faut-il à chaque poste, et à quelles heures ?
   - Que dit la délibération sur les absences, les jours de fractionnement et les bornes horaires ?
   - Qui tient le planning, et comment chacun reçoit-il le sien ?
5. **Mettre vos vraies données**, sur votre poste, sans les montrer à l'assistant. [`preparer-import-grist.html`](../../construire-base-grist/assets/outils-navigateur/) prépare toutes les tables d'un coup, sur votre poste. [Comment s'en servir](../../construire-base-grist/references/reprise-donnees.md).

## Je connais un peu Grist : l'adapter
**D'abord les listes.** Remplacer les valeurs inventées de : « Fonctions ». Le reste suit. « Règles du temps » : ces seuils ne sont pas inventés, ils viennent des textes ; les comparer à la délibération, puis noter la date de relecture.

| Table | Ce que c'est | Colonnes | dont calculées |
|---|---|---|---|
| Règles du temps | liste de réglage | 8 | – |
| Services | ce qu'on suit | 7 | 3 |
| Postes | ce qu'on suit | 3 | – |
| Horaires | ce qu'on suit | 8 | 2 |
| Semaines types | ce qu'on suit | 5 | 2 |
| Agents | ce qu'on suit | 24 | 15 |
| Grille des semaines types | ce qu'on suit | 12 | 2 |
| Effectif minimum | ce qu'on suit | 8 | 2 |
| Calendrier | ce qui se passe | 8 | 4 |
| Jours fermés | ce qui se passe | 4 | – |
| Congés et absences | ce qui se passe | 7 | 2 |
| Journées changées | ce qui se passe | 8 | 3 |
| Accès | ce qu'on suit | 6 | 1 |
| Demandes d’évolution | ce qui se passe | 7 | – |
| Fonctions | liste de réglage | 2 | – |
| Contrôles | suivi | 8 | 4 |
| Entretien | ce qui se passe | 9 | 2 |

**Les écrans, à copier-coller.** Ouvrir le code, tout copier. Dans Grist : ajouter une vue « Widget Creator » (« Custom Widget Builder » sur une ancienne version), coller, choisir la table et donner l'accès complet. Les réglages (tables, colonnes, mots) sont dans le bloc `CONFIG`, en tête du code.

| Page | Ce qu'elle fait | Code prêt à coller | Modèle d'origine |
|---|---|---|---|
| GUICHET UNIQUE | La page d'entrée : chercher, voir une fiche, saisir, suivre, importer un tableur | [`guichet-unique.html`](ecrans/guichet-unique.html) | [`guichet.html`](../../construire-base-grist/assets/widgets-modeles/guichet.html) |
| 📅 PRÉPARER LA SEMAINE | Qui travaille quand, ce qui manque, et qui peut remplacer | [`preparer-la-semaine.html`](ecrans/preparer-la-semaine.html) | [`semaine.js`](../../construire-base-grist/assets/bases-types/planning-annualise/semaine.js) |
| 🔹 Congés et absences | Des dates, jamais un motif, et qui est parti en même temps | [`conges-et-absences.html`](ecrans/conges-et-absences.html) | [`absences.js`](../../construire-base-grist/assets/bases-types/planning-annualise/absences.js) |
| ⚖ SUIVRE LES HEURES | Les heures de l’année, agent par agent : faites, prévues, à placer | [`suivre-les-heures.html`](ecrans/suivre-les-heures.html) | [`heures.js`](../../construire-base-grist/assets/bases-types/planning-annualise/heures.js) |
| 🔸 Relevé d’un agent | Le compte expliqué ligne par ligne et l’année jour par jour, à imprimer | [`releve-dun-agent.html`](ecrans/releve-dun-agent.html) | [`releve.js`](../../construire-base-grist/assets/bases-types/planning-annualise/releve.js) |
| 📆 ORGANISER L’ANNÉE | Une semaine type pour chaque semaine, les jours fermés, l’année suivante | [`organiser-lannee.html`](ecrans/organiser-lannee.html) | [`annee.js`](../../construire-base-grist/assets/bases-types/planning-annualise/annee.js) |
| ▪ Semaines types | Qui fait quoi chaque jour, les horaires, l’effectif minimum | [`semaines-types.html`](ecrans/semaines-types.html) | [`types.js`](../../construire-base-grist/assets/bases-types/planning-annualise/types.js) |
| ▪ Règles du temps | Les seuils contrôlés, avec leur texte, et ce qui change selon le statut | [`regles-du-temps.html`](ecrans/regles-du-temps.html) | [`regles.js`](../../construire-base-grist/assets/bases-types/planning-annualise/regles.js) |
| 🔧 ENTRETENIR LA BASE | Ce qui cloche, les gestes à refaire, la mise à jour des écrans, effacer les exemples | [`entretenir-la-base.html`](ecrans/entretenir-la-base.html) | [`entretenir.js`](../../construire-base-grist/assets/ecrans/ecrans/entretenir.js) |
| 🔐 GÉRER LA BASE | Qui a accès, avec quel profil, et ce qui doit évoluer | [`gerer-la-base.html`](ecrans/gerer-la-base.html) | [`gerer.js`](../../construire-base-grist/assets/ecrans/ecrans/gerer.js) |
| 🔹 Listes et réglages | Les fonctions du service. Les seuils sont dans « Règles du temps » | [`listes-et-reglages.html`](ecrans/listes-et-reglages.html) | [`listes.js`](../../construire-base-grist/assets/ecrans/ecrans/listes.js) |

Créer la structure sans les données inventées : `--sans-donnees`, voir ci-dessous. Avant d'inviter l'équipe : page « Gérer la base », **« Poser les droits »** ([qui voit quoi, jusqu'à la cellule](../../construire-base-grist/references/droits.md)).

**Les trois fiches à remettre**, tirées de la base : utilisateurs, gestionnaire, service informatique. `python3 scripts/fiches.py assets/bases-types/planning-annualise.json --dossier fiches`. Qui la tient : [« Gérer la base »](../../construire-base-grist/references/gerer-la-base.md) ; côté DSI : [« Maintenance de la base »](../../construire-base-grist/references/maintenance-dsi.md).

## Je développe : le code et les outils
**La base entière tient dans [`planning-annualise.json`](../../construire-base-grist/assets/bases-types/planning-annualise.json)** : 17 tables, 134 colonnes dont 42 calculées, 11 écrans, menu et données inventées. [Le format, sur un exemple de vingt lignes](../../docs/technique.md#une-base-dans-un-fichier).

```bash
cd construire-base-grist
python3 scripts/fabriquer_base.py assets/bases-types/planning-annualise.json --controle          # vérifie le fichier, sans réseau

export GRIST_API_KEY=…        # Windows : set GRIST_API_KEY=…      ne la donner à personne
python3 scripts/fabriquer_base.py assets/bases-types/planning-annualise.json --serveur https://docs.getgrist.com --espace 12345
```
`--sans-donnees` ne garde que la structure et les listes ; `--sortie base.grist` télécharge le résultat. Pour votre version : copier le `.json`, le modifier, contrôler, fabriquer.

- **Lire les formules** sans rien installer : [essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=planning-annualise), puis « Vue du code » dans le menu de gauche.
- **Tests** : `python3 -m pytest tests/test_bases_types.py -k planning-annualise` ; sur un vrai Grist, `tests/test_bases_types_grist_reel.py`.
- **Contribuer** : [les règles](../../AGENTS.md), [comment proposer](../../CONTRIBUTING.md). Licence EUPL 1.2.

## Avant de se lancer
- Un prénom, ou même un numéro, reste une donnée personnelle dès qu'on peut reconnaître quelqu'un : prévenir l'équipe, et demander l'avis du délégué à la protection des données avant l'usage réel.
- Qui ouvre la base voit les heures de tous. Remettre à chacun son relevé, plutôt que d'inviter toute l'équipe.
- Jamais de motif d'absence, jamais de nom de famille : la base refuse le second et ne demande pas le premier.
- Les seuils viennent des textes en vigueur le 27 décembre 2026. La délibération, ou l'accord en droit privé, fixe le reste : tout relire chaque année.
- Elle prépare et explique. Elle ne remplace ni la paie, ni le logiciel des ressources humaines, ni les heures réellement pointées.
- **Aucun droit d'accès n'est posé au départ.** Décider qui voit, qui saisit, qui décide, puis « Poser les droits » dans « Gérer la base », avant d'inviter : [les cinq questions](../../construire-base-grist/references/droits.md).
- **Nommer un gestionnaire et son remplaçant.** Sans eux, la base se dégrade : [le rôle](../../construire-base-grist/references/gerer-la-base.md).

**La même base peut servir pour** : des équipes périscolaires et des ATSEM, des gymnases et des équipements sportifs, des espaces verts, un musée ou une médiathèque ouverts le week-end.
