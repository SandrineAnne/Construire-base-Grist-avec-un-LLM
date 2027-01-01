<!-- Page fabriquée par bases/assembler.py : modifier catalogue.json ou la base, puis relancer. -->
# 🏊 Planning en temps annualisé

[Accueil](../../README.md) · [Les onze bases](../README.md)

Piscine, office de tourisme, ATSEM : des semaines hautes, des semaines basses, et 1 607 heures à tenir. La base montre qui manque et qui peut venir sans gêner un repos. Chaque agent a sa page : ses jours, ses heures, ses congés, ses demandes. L'année est déjà dans Excel ? Une page la reprend, et remplace chaque nom par un numéro.

[![Aperçu de la base « Planning en temps annualisé », avec des données inventées](apercu.png)](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=planning-annualise)

**[▶ Essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=planning-annualise)** · **[Télécharger la base Grist](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/planning-annualise.grist)** · **[Télécharger la skill](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/bases/planning-annualise/planning-annualise-grist.skill)** · [Le code](../../construire-base-grist/assets/bases-types/planning-annualise.json) · [Les écrans](ecrans/)

L'essai ouvre un vrai Grist dans le navigateur : ni compte, ni installation. Noms et montants sont inventés, rien n'est enregistré, on ne peut rien casser.

**[L'ouvrir sur getgrist.com](https://docs.getgrist.com/wGGpffLU7DqT/planning-annualise/m/fork)** : la même base, hébergée par Grist. Chaque visiteur reçoit son bac à sable, sans compte : tout s'y change, l'original ne bouge pas. N'y mettre aucune vraie donnée.

**À la place de** : le fichier Excel du planning, celui des compteurs d'heures et les feuilles collées au mur.

**À essayer**
- « Planning d’un agent » : choisir l’agent 8, lire ses prochains jours, demander un congé
- « Préparer la semaine » : répondre à une demande, puis choisir qui remplace sur un créneau à pourvoir
- « Suivre les heures » : voir en un coup d’œil qui a des heures ou des congés à placer, copier le tableau
- « Organiser l’année » : choisir une semaine type, glisser sur les semaines, les heures de l’équipe changent
- « Règles du temps » : lire ce que la délibération fixe, et décider des deux points qui restent
- « Reprendre un Excel » : y déposer un planning inventé, répondre à une question, lire l’année retrouvée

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
   - Avez-vous la délibération sur le temps de travail ? Que dit-elle des absences, des heures en plus, du préavis et des bornes horaires ?
   - Qui tient le planning ? Les agents auront-ils un compte, pour lire le leur et demander un congé ?
   - Un agent peut-il voir les horaires de ses collègues ?
5. **Mettre vos vraies données**, sur votre poste, sans les montrer à l'assistant. **L'année est déjà dans un planning Excel ?** Dans la base, page « Reprendre un Excel » : elle lit la grille, demande ce que veut dire chaque code, donne un numéro à chacun, puis remplit l'année entière. S'exercer d'abord avec [un planning inventé](../../docs/fichiers/planning-excel-invente.xlsx). Sinon, tout se saisit dans la base : une base vide dit par où commencer. Pour des listes (agents, congés), « Importer un fichier Excel » du guichet.

## Je connais un peu Grist : l'adapter
**D'abord les listes.** Remplacer les valeurs inventées de : « Fonctions ». Le reste suit. « Règles du temps » : ces seuils ne sont pas inventés, ils viennent des textes ; les comparer à la délibération, puis noter la date de relecture.

| Table | Ce que c'est | Colonnes | dont calculées |
|---|---|---|---|
| Règles du temps | liste de réglage | 8 | – |
| Services | ce qu'on suit | 7 | 3 |
| Postes | ce qu'on suit | 3 | – |
| Horaires | ce qu'on suit | 8 | 2 |
| Semaines types | ce qu'on suit | 5 | 2 |
| Agents | ce qu'on suit | 33 | 23 |
| Grille des semaines types | ce qu'on suit | 12 | 2 |
| Effectif minimum | ce qu'on suit | 8 | 2 |
| Calendrier | ce qui se passe | 10 | 5 |
| Jours fermés | ce qui se passe | 4 | – |
| Congés et absences | ce qui se passe | 7 | 2 |
| Journées changées | ce qui se passe | 11 | 5 |
| Signal des pages du service | liste de réglage | 2 | 1 |
| Demandes des agents | ce qui se passe | 11 | 1 |
| Délibérations et accords | ce qu'on suit | 11 | 1 |
| Accès | ce qu'on suit | 7 | 1 |
| Demandes d’évolution | ce qui se passe | 7 | – |
| Fonctions | liste de réglage | 2 | – |
| Contrôles | suivi | 8 | 4 |
| Entretien | ce qui se passe | 9 | 2 |

**Les écrans, à copier-coller.** Ouvrir le code, tout copier. Dans Grist : ajouter une vue « Widget Creator » (« Custom Widget Builder » sur une ancienne version), coller, choisir la table et donner l'accès complet. Les réglages (tables, colonnes, mots) sont dans le bloc `CONFIG`, en tête du code.

| Page | Ce qu'elle fait | Code prêt à coller | Modèle d'origine |
|---|---|---|---|
| 👋 PLANNING D’UN AGENT | Ses prochains jours, ses heures, ses congés ; demander un congé, signaler des heures | [`planning-dun-agent.html`](ecrans/planning-dun-agent.html) | [`releve.js`](../../construire-base-grist/assets/bases-types/planning-annualise/releve.js) |
| ▪ Règles du temps | Les seuils contrôlés, avec leur texte, et ce qui change selon le statut | [`regles-du-temps.html`](ecrans/regles-du-temps.html) | [`regles.js`](../../construire-base-grist/assets/bases-types/planning-annualise/regles.js) |
| 📅 PRÉPARER LA SEMAINE | Qui travaille quand, ce qui manque, qui peut remplacer, les demandes des agents | [`preparer-la-semaine.html`](ecrans/preparer-la-semaine.html) | [`semaine.js`](../../construire-base-grist/assets/bases-types/planning-annualise/semaine.js) |
| 🔹 Congés et absences | Des dates, jamais un motif ; qui est parti en même temps, et ce qu’il reste à poser | [`conges-et-absences.html`](ecrans/conges-et-absences.html) | [`absences.js`](../../construire-base-grist/assets/bases-types/planning-annualise/absences.js) |
| ⚖ SUIVRE LES HEURES | Pour les RH : l’année de chacun, ses congés, ses repos, à copier dans un tableur | [`suivre-les-heures.html`](ecrans/suivre-les-heures.html) | [`heures.js`](../../construire-base-grist/assets/bases-types/planning-annualise/heures.js) |
| 📆 ORGANISER L’ANNÉE | Une semaine type pour chaque semaine, les jours fermés, l’année suivante | [`organiser-lannee.html`](ecrans/organiser-lannee.html) | [`annee.js`](../../construire-base-grist/assets/bases-types/planning-annualise/annee.js) |
| ▪ Semaines types | Qui fait quoi chaque jour, les horaires, l’effectif minimum | [`semaines-types.html`](ecrans/semaines-types.html) | [`types.js`](../../construire-base-grist/assets/bases-types/planning-annualise/types.js) |
| ▪ Reprendre un Excel | Une année déjà écrite dans un tableur, mise dans la base sans la ressaisir ; chaque nom y devient un numéro | [`reprendre-un-excel.html`](ecrans/reprendre-un-excel.html) | [`reprise.js`](../../construire-base-grist/assets/bases-types/planning-annualise/reprise.js) |
| GUICHET UNIQUE | La page d'entrée : chercher, voir une fiche, saisir, suivre, importer un tableur | [`guichet-unique.html`](ecrans/guichet-unique.html) | [`guichet.html`](../../construire-base-grist/assets/widgets-modeles/guichet.html) |
| 🔧 ENTRETENIR LA BASE | Ce qui cloche, les gestes à refaire, la mise à jour des écrans, effacer les exemples | [`entretenir-la-base.html`](ecrans/entretenir-la-base.html) | [`entretenir.js`](../../construire-base-grist/assets/ecrans/ecrans/entretenir.js) |
| 🔐 GÉRER LA BASE | Qui a accès, avec quel profil, et ce qui doit évoluer | [`gerer-la-base.html`](ecrans/gerer-la-base.html) | [`gerer.js`](../../construire-base-grist/assets/ecrans/ecrans/gerer.js) |
| 🔹 Listes et réglages | Les fonctions du service. Les seuils sont dans « Règles du temps » | [`listes-et-reglages.html`](ecrans/listes-et-reglages.html) | [`listes.js`](../../construire-base-grist/assets/ecrans/ecrans/listes.js) |

Créer la structure sans les données inventées : `--sans-donnees`, voir ci-dessous. Avant d'inviter l'équipe : page « Gérer la base », **« Poser les droits »** ([qui voit quoi, jusqu'à la cellule](../../construire-base-grist/references/droits.md)).

**Déjà installée, déjà remplie ?** Dans la base, « Entretenir la base », « Chercher une mise à jour » : calculs, colonnes et écrans se posent sans toucher à ce qui a été saisi, et chaque ligne est relue après. La première fois, en deux temps. Un calcul changé sur place est montré, jamais écrasé. [Comment cela marche](../../construire-base-grist/references/maintenance-base-en-service.md).

**Les trois fiches à remettre**, tirées de la base : utilisateurs, gestionnaire, service informatique. `python3 scripts/fiches.py assets/bases-types/planning-annualise.json --dossier fiches`. Qui la tient : [« Gérer la base »](../../construire-base-grist/references/gerer-la-base.md) ; côté DSI : [« Maintenance de la base »](../../construire-base-grist/references/maintenance-dsi.md).

## Je développe : le code et les outils
**La base entière tient dans [`planning-annualise.json`](../../construire-base-grist/assets/bases-types/planning-annualise.json)** : 20 tables, 173 colonnes dont 56 calculées, 12 écrans, menu et données inventées. [Le format, sur un exemple de vingt lignes](../../docs/technique.md#une-base-dans-un-fichier).

```bash
cd construire-base-grist
python3 scripts/fabriquer_base.py assets/bases-types/planning-annualise.json --controle          # vérifie le fichier, sans réseau

export GRIST_API_KEY=…        # Windows : set GRIST_API_KEY=…      ne la donner à personne
python3 scripts/fabriquer_base.py assets/bases-types/planning-annualise.json --serveur https://docs.getgrist.com --espace 12345
```
`--sans-donnees` ne garde que la structure et les listes ; `--sortie base.grist` télécharge le résultat. Pour votre version : copier le `.json`, le modifier, contrôler, fabriquer.

- **Lire les formules** sans rien installer : [essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=planning-annualise), puis « Vue du code » dans le menu de gauche.
- **Reprendre une autre grille** : la première partie de [`reprise.js`](../../construire-base-grist/assets/bases-types/planning-annualise/reprise.js) (`window.RP`) lit un classeur, trouve le sens, les dates, la légende et les semaines types, sans rien savoir de l'écran ni de Grist.
- **Un habit à elle** : [`habit.css`](../../construire-base-grist/assets/bases-types/planning-annualise/habit.css) (couleurs, police, guichet) et [`commun.js`](../../construire-base-grist/assets/bases-types/planning-annualise/commun.js) (ce que ses écrans partagent). [Le mode d'emploi](../../construire-base-grist/references/bases-types.md#un-habit-du-code-partagé-une-mise-à-jour-complète).
- **Ce que lit une base déjà installée** : [`versions.json`](ecrans/versions.json) (l'empreinte de chaque écran, anciennes comprises) et [`structure.json`](ecrans/structure.json) (tables, calculs, textes livrés).
- **Tests** : `python3 -m pytest tests/test_bases_types.py -k planning-annualise` ; sur un vrai Grist, `tests/test_bases_types_grist_reel.py`. Propres à cette base : `test_planning_annualise.py` (les heures recomptées autrement), `test_reprise_planning.py` (six formes de plannings Excel, jour par jour) ; et, sur un vrai Grist, les mêmes avec `_grist_reel`, plus `test_mise_a_jour_grist_reel.py` (quatre versions publiées, remplies, mises à jour sans perte).
- **Contribuer** : [les règles](../../AGENTS.md), [comment proposer](../../CONTRIBUTING.md). Licence EUPL 1.2.

## Avant de se lancer
- Un prénom, ou même un numéro, reste une donnée personnelle dès qu'on peut reconnaître quelqu'un : prévenir l'équipe, et demander l'avis du délégué à la protection des données avant l'usage réel.
- Tant que les droits ne sont pas posés, qui ouvre la base voit les heures de tous. Dans « Gérer la base », chaque agent est « contributeur » avec sa ligne du planning : il ne voit alors que lui, et les horaires des autres si le service le veut bien.
- Un changement s'affiche aussitôt sur la page de l'agent, mais rien ne le prévient : ni courriel, ni message. Un changement de dernière minute se dit de vive voix.
- Jamais de motif d'absence, jamais de nom de famille : la base refuse le second et ne demande pas le premier.
- « Reprendre un Excel » remplace les noms par des numéros, ce n'est pas un anonymat : l'équipe reconnaît quelqu'un à ses horaires. La liste qui dit qui est qui se garde à part, comme un fichier du personnel. La page lit les couleurs posées à la main, pas celles d'une mise en forme conditionnelle.
- Les seuils viennent des textes en vigueur le 1er janvier 2027. La délibération, ou l'accord en droit privé, fixe le reste : tout relire chaque année.
- La base garde la délibération, elle ne la lit pas : reporter ses valeurs dans « Règles du temps », à la main. Sans délibération, rien n'autorise le temps annualisé ; un modèle se demande au centre de gestion.
- Elle prépare et explique. Elle ne remplace ni la paie, ni le logiciel des ressources humaines, ni une pointeuse : les heures faites se notent à la main.
- Ni juriste, ni équipe réelle ne l'ont encore éprouvée. Faire relire les règles par le centre de gestion avant de s'en servir pour une paie.
- **Aucun droit d'accès n'est posé au départ.** Décider qui voit, qui saisit, qui décide, puis « Poser les droits » dans « Gérer la base », avant d'inviter : [les cinq questions](../../construire-base-grist/references/droits.md).
- **Nommer un gestionnaire et son remplaçant.** Sans eux, la base se dégrade : [le rôle](../../construire-base-grist/references/gerer-la-base.md).

**La même base peut servir pour** : des équipes périscolaires et des ATSEM, des gymnases et des équipements sportifs, des espaces verts, un musée ou une médiathèque ouverts le week-end.
