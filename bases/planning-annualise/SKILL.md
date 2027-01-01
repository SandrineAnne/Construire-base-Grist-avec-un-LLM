---
name: planning-annualise-grist
description: "Refait et adapte la base Grist « Planning en temps annualisé » pour une collectivité ou une association : Équipes au temps de travail annualisé : la semaine à tenir, qui peut remplacer, et le compte des heures de chacun, expliqué ligne par ligne. Utiliser dès que quelqu'un veut remplacer le fichier Excel du planning, celui des compteurs d'heures et les feuilles collées au mur, refaire cette base avec ses propres mots et ses propres données, l'adapter à des équipes périscolaires et des ATSEM, ou parle de : temps annualisé, 1607 heures, planning, piscine, office de tourisme, ATSEM, remplacement, repos."
license: EUPL-1.2
---

# Planning en temps annualisé : refaire et adapter la base

Piscine, office de tourisme, ATSEM : des semaines hautes, des semaines basses, et 1 607 heures à tenir. La base montre qui manque et qui peut venir sans gêner un repos. Chaque agent a sa page : ses jours, ses heures, ses congés, ses demandes. L'année est déjà dans Excel ? Une page la reprend, et remplace chaque nom par un numéro.

Tout est dans ce dossier : la base avec des données inventées (`assets/bases-types/planning-annualise.grist`), sa description complète (`assets/bases-types/planning-annualise.json`), le code final de ses écrans (`ecrans/`), leurs modèles réglables et les scripts.

## Règles
1. **Les vraies données ne passent jamais par l'assistant.** On construit avec des données inventées ; la personne importe les siennes sur son poste. Ne jamais demander un fichier rempli : ses titres de colonnes suffisent.
2. **Une question à la fois**, avec une proposition par défaut. Des mots du métier : jamais « clé étrangère » ni « schéma ».
3. **Rien n'est construit avant l'accord** sur un résumé d'une page.
4. Clé d'API : dans la variable `GRIST_API_KEY`, jamais dans une commande ni dans la conversation.
5. Dire ce qui a été vérifié et ce qui ne l'a pas été.

## Ce que contient la base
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

Écrans : « 👋 PLANNING D’UN AGENT » (`ecrans/planning-dun-agent.html`) ; « ▪ Règles du temps » (`ecrans/regles-du-temps.html`) ; « 📅 PRÉPARER LA SEMAINE » (`ecrans/preparer-la-semaine.html`) ; « 🔹 Congés et absences » (`ecrans/conges-et-absences.html`) ; « ⚖ SUIVRE LES HEURES » (`ecrans/suivre-les-heures.html`) ; « 📆 ORGANISER L’ANNÉE » (`ecrans/organiser-lannee.html`) ; « ▪ Semaines types » (`ecrans/semaines-types.html`) ; « ▪ Reprendre un Excel » (`ecrans/reprendre-un-excel.html`) ; « GUICHET UNIQUE » (`ecrans/guichet-unique.html`) ; « 🔧 ENTRETENIR LA BASE » (`ecrans/entretenir-la-base.html`) ; « 🔐 GÉRER LA BASE » (`ecrans/gerer-la-base.html`) ; « 🔹 Listes et réglages » (`ecrans/listes-et-reglages.html`).
Actions du guichet : « voir », « demande », « absence », « journee », « agent », « horaire », « ferme », « importer », « dossier-entier ».

## Déroulé
### 1. Montrer
Remettre `assets/bases-types/planning-annualise.grist` (dans Grist : **Ajouter > Importer un document**), ou l'essai sans compte : https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=planning-annualise
À faire essayer :
- « Planning d’un agent » : choisir l’agent 8, lire ses prochains jours, demander un congé
- « Préparer la semaine » : répondre à une demande, puis choisir qui remplace sur un créneau à pourvoir
- « Suivre les heures » : voir en un coup d’œil qui a des heures ou des congés à placer, copier le tableau
- « Organiser l’année » : choisir une semaine type, glisser sur les semaines, les heures de l’équipe changent
- « Règles du temps » : lire ce que la délibération fixe, et décider des deux points qui restent
- « Reprendre un Excel » : y déposer un planning inventé, répondre à une question, lire l’année retrouvée

Demander : « Qu'est-ce qui vous va tel quel, qu'est-ce qui manque, qu'est-ce qui est en trop ? » Si tout va, passer à l'étape 4.

### 2. Questionner
1. Quels services sont au temps annualisé, et quand commence l'année de décompte ?
2. Quelles semaines types dans l'année : scolaire, vacances, été, fermeture ?
3. Combien de personnes faut-il à chaque poste, et à quelles heures ?
4. Avez-vous la délibération sur le temps de travail ? Que dit-elle des absences, des heures en plus, du préavis et des bornes horaires ?
5. Qui tient le planning ? Les agents auront-ils un compte, pour lire le leur et demander un congé ?
6. Un agent peut-il voir les horaires de ses collègues ?
7. Avez-vous déjà un tableau ? Quels sont ses titres de colonnes ?
8. Qui saisira, qui regardera seulement ? Y a-t-il une information que quelqu'un, ici, ne devrait pas voir ? Laquelle, qui, dans quel cas ? (`references/droits.md`)
9. Qui tiendra la base dans un an, et qui remplacera cette personne ? (`references/gerer-la-base.md`)

Puis résumer en une page : ce qu'on suit, les listes, ce qui alerte, les écrans, qui fait quoi. Attendre l'accord. Pour creuser : `references/questionnaire.md`.

### 3. Adapter
Copier `assets/bases-types/planning-annualise.json` sous un autre nom, à côté, et modifier la copie :
- **les listes d'abord** : « Fonctions » ;
- **« Règles du temps »** : ces seuils ne sont pas inventés, ils viennent des textes ; les comparer à la délibération, puis noter la date de relecture ;
- **les mots** : libellés des tables et des colonnes, des actions du guichet (`widgets[0].config`, `references/guichet.md`) ;
- **les colonnes** : en ajouter ou en retirer ; une colonne citée par une formule ou par un écran se retire aussi là ;
- **les données inventées** : au moins un cas en retard, un incomplet, un à jour.

Contrôler sans réseau, corriger jusqu'à ce que tout passe :
```bash
python3 scripts/fabriquer_base.py assets/bases-types/ma-base.json --controle
```
Le format complet et les pièges : `references/bases-types.md`.

### 4. Fabriquer et faire essayer
```bash
python3 scripts/fabriquer_base.py assets/bases-types/ma-base.json --serveur https://… --espace 12345
python3 scripts/fiches.py assets/bases-types/ma-base.json --dossier fiches
```
Sans clé d'API : garder la base importée et la modifier dans Grist (listes, libellés), puis coller les écrans modifiés (menu ⋯ de la vue, « Edit source »). Donner à la personne trois choses à essayer et le résultat attendu. Trois fiches sortent du même fichier : utilisateurs, gestionnaire, DSI.

### 5. Reprendre les vraies données
Sur le poste de la personne, dans l'instance de son organisation, base fabriquée avec `--sans-donnees` : `references/reprise-donnees.md`. `scripts/modeles_import.py` donne un fichier vide par table ; `scripts/preparer_import.py` contrôle avant tout import, et son `rapport.md`, sans donnée, est le seul fichier à lire.

**Un planning Excel en grille ?** Ne pas le convertir, ne pas le demander : la personne l'ouvre elle-même dans la page « Reprendre un Excel » de la base, sur son poste. Elle y répond une fois par code (horaire, repos, congé, absence, jour fermé), remplace chaque nom par un numéro ou un prénom, et garde à part la liste qui dit qui est qui. Un code qui résiste ? Demander ce qu'il veut dire, jamais le fichier. Une forme de grille mal lue se décrit sans données : où sont les jours, où sont les personnes, ce que contient une case.

### 6. Ouvrir à l'équipe
Aucun droit n'est posé dans la base livrée. Écrire les réponses de l'étape 2 dans la clé `droits`, puis montrer à la personne ce que chacun pourra faire, et ce qu'une formule laisserait voir :
```bash
python3 scripts/poser_droits.py --base assets/bases-types/ma-base.json --simulation
```
Dans la base, page « Gérer la base » : **« Poser les droits »**, en deux clics, sans clé. Un formulaire, une page masquée ou un tableau rangé dans « Données source » simplifie, mais ne protège pas. Essayer avec un compte de chaque profil avant d'inviter (`references/droits.md`).

Le premier jour du gestionnaire se fait avec lui (`references/gerer-la-base.md`). La DSI reçoit sa fiche et `references/maintenance-dsi.md` ; avant l'installation, `references/fiche-service-informatique.md`.

### 7. Plus tard, mettre à jour
Dans la base, « Entretenir la base », « Chercher une mise à jour » : les calculs, les colonnes et les écrans se posent sans toucher à ce qui a été saisi (`references/maintenance-base-en-service.md`). Une personne « propriétaire » du document le fait, après avoir gardé une copie. « Modifié ici » à côté d'un écran : il a été changé sur place ; le cocher remplace ce changement.

## À dire avant de se lancer
- Un prénom, ou même un numéro, reste une donnée personnelle dès qu'on peut reconnaître quelqu'un : prévenir l'équipe, et demander l'avis du délégué à la protection des données avant l'usage réel.
- Tant que les droits ne sont pas posés, qui ouvre la base voit les heures de tous. Dans « Gérer la base », chaque agent est « contributeur » avec sa ligne du planning : il ne voit alors que lui, et les horaires des autres si le service le veut bien.
- Un changement s'affiche aussitôt sur la page de l'agent, mais rien ne le prévient : ni courriel, ni message. Un changement de dernière minute se dit de vive voix.
- Jamais de motif d'absence, jamais de nom de famille : la base refuse le second et ne demande pas le premier.
- « Reprendre un Excel » remplace les noms par des numéros, ce n'est pas un anonymat : l'équipe reconnaît quelqu'un à ses horaires. La liste qui dit qui est qui se garde à part, comme un fichier du personnel. La page lit les couleurs posées à la main, pas celles d'une mise en forme conditionnelle.
- Les seuils viennent des textes en vigueur le 1er janvier 2027. La délibération, ou l'accord en droit privé, fixe le reste : tout relire chaque année.
- La base garde la délibération, elle ne la lit pas : reporter ses valeurs dans « Règles du temps », à la main. Sans délibération, rien n'autorise le temps annualisé ; un modèle se demande au centre de gestion.
- Elle prépare et explique. Elle ne remplace ni la paie, ni le logiciel des ressources humaines, ni une pointeuse : les heures faites se notent à la main.
- Ni juriste, ni équipe réelle ne l'ont encore éprouvée. Faire relire les règles par le centre de gestion avant de s'en servir pour une paie.
- La même base sert aussi pour : des équipes périscolaires et des ATSEM, des gymnases et des équipements sportifs, des espaces verts, un musée ou une médiathèque ouverts le week-end.

Un besoin plus large, une refonte, une carte d'un autre territoire : skill `construire-base-grist`, même dépôt. Certaines références citées dans ce dossier en viennent et peuvent renvoyer à des fichiers qui n'y sont pas.
Source, tests et versions : https://github.com/SandrineAnne/construire-base-grist-avec-un-llm
