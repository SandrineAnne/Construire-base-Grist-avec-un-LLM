---
name: subventions-grist
description: "Refait et adapte la base Grist « Subventions sportives, du dépôt au vote » pour une collectivité ou une association : Import des dossiers déposés en ligne, calcul et contrôle, rapport, annexe, délibération et convention dans Word, séance, cartes, statistiques et évaluation. Les données publiques de son territoire se chargent en un clic. Onze pages, aucun tableau à déchiffrer. Utiliser dès que quelqu'un veut remplacer le tableau d'instruction, la calculette du barème, le rapport et la délibération refaits à la main, et le diaporama de la séance, refaire cette base avec ses propres mots et ses propres données, l'adapter à des aides à la culture, ou parle de : subvention, sport, association, commission permanente, délibération, convention, barème, évaluation."
license: EUPL-1.2
---

# Subventions sportives, du dépôt au vote : refaire et adapter la base

Le fichier de la plateforme arrive, le montant se calcule d'après le barème, la base dit ce qui cloche, une personne décide. Le rapport, l'annexe, la délibération et la convention sortent en Word, déjà remplis. En choisissant son département, ses vraies données publiques arrivent en un clic.

Tout est dans ce dossier : la base avec des données inventées (`assets/bases-types/subventions.grist`), sa description complète (`assets/bases-types/subventions.json`), le code final de ses écrans (`ecrans/`), leurs modèles réglables et les scripts.

## Règles
1. **Les vraies données ne passent jamais par l'assistant.** On construit avec des données inventées ; la personne importe les siennes sur son poste. Ne jamais demander un fichier rempli : ses titres de colonnes suffisent.
2. **Une question à la fois**, avec une proposition par défaut. Des mots du métier : jamais « clé étrangère » ni « schéma ».
3. **Rien n'est construit avant l'accord** sur un résumé d'une page.
4. Clé d'API : dans la variable `GRIST_API_KEY`, jamais dans une commande ni dans la conversation.
5. Dire ce qui a été vérifié et ce qui ne l'a pas été.

## Ce que contient la base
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

Écrans : « GUICHET » (`ecrans/guichet.html`) ; « SÉANCE » (`ecrans/seance.html`) ; « CARTES » (`ecrans/cartes.html`) ; « STATISTIQUES » (`ecrans/statistiques.html`) ; « ÉVALUATION » (`ecrans/evaluation.html`) ; « 📁 STRUCTURES » (`ecrans/structures.html`) ; « 💶 Crédits et barèmes » (`ecrans/credits-et-baremes.html`) ; « 📝 La collectivité » (`ecrans/la-collectivite.html`) ; « 🔧 ENTRETENIR LA BASE » (`ecrans/entretenir-la-base.html`) ; « 🔐 GÉRER LA BASE » (`ecrans/gerer-la-base.html`) ; « 🔹 Listes et réglages » (`ecrans/listes-et-reglages.html`).

## Déroulé
### 1. Montrer
Remettre `assets/bases-types/subventions.grist` (dans Grist : **Ajouter > Importer un document**), ou l'essai sans compte : https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=subventions
À faire essayer :
- « Guichet », « Importer », « Données publiques » : choisir son département, la base va chercher ses vraies données ouvertes
- « Guichet », onglet « Importer » : « Essayer avec un export inventé », six dossiers arrivent avec leurs points à vérifier
- « Guichet », onglet « Rapports » : télécharger le rapport, l’annexe et la délibération dans Word
- « Séance » : passer en plein écran, avancer avec les flèches
- « Cartes » : changer d’indicateur, puis cliquer un canton
- « Statistiques » : choisir « Toutes » pour suivre l’évolution d’une année à l’autre
- « Évaluation » : ce que les données disent, et ce qu’elles ne disent pas encore

Demander : « Qu'est-ce qui vous va tel quel, qu'est-ce qui manque, qu'est-ce qui est en trop ? » Si tout va, passer à l'étape 4.

### 2. Questionner
1. Quelles aides, et comment se calcule chacune : barème, pourcentage, forfait, nombre de licenciés ?
2. Avez-vous une délibération votée et son annexe, déjà publiées ? Elles donnent la forme des documents.
3. Sur quelle plateforme les associations déposent-elles leur demande ? Quels sont les titres de colonnes de l'export ?
4. Qui vote : commission permanente, conseil municipal, bureau ?
5. À partir de quel montant versez-vous en deux fois ?
6. Avez-vous déjà un tableau ? Quels sont ses titres de colonnes ?
7. Qui saisira, qui regardera seulement ? Y a-t-il une information que quelqu'un, ici, ne devrait pas voir ? Laquelle, qui, dans quel cas ? (`references/droits.md`)
8. Qui tiendra la base dans un an, et qui remplacera cette personne ? (`references/gerer-la-base.md`)

Puis résumer en une page : ce qu'on suit, les listes, ce qui alerte, les écrans, qui fait quoi. Attendre l'accord. Pour creuser : `references/questionnaire.md`.

### 3. Adapter
Copier `assets/bases-types/subventions.json` sous un autre nom, à côté, et modifier la copie :
- **les listes d'abord** : « La collectivité », « Règles de calcul », « Textes des documents », « Aides », « Barèmes », « Objectifs », « Indicateurs », « Questions d’évaluation », « Pratique sportive », « Fédérations », « Communes », « Fond de carte », « Sources des données », « Fonctions » ;
- **les mots** : libellés des tables et des colonnes ; ceux des écrans sont dans leurs sources (3 bis) ;
- **les colonnes** : en ajouter ou en retirer ; une colonne citée par une formule ou par un écran se retire aussi là ;
- **les données inventées** : au moins un cas en retard, un incomplet, un à jour.

Contrôler sans réseau, corriger jusqu'à ce que tout passe :
```bash
python3 scripts/fabriquer_base.py assets/bases-types/ma-base.json --controle
```
Le format complet et les pièges : `references/bases-types.md`.

### 3 bis. Le territoire, les règles, les écrans
**Commencer par les documents déjà publiés** : une délibération votée, son annexe, le règlement des aides. Lister les aides et la règle de chacune (barème, pourcentage, forfait, effectifs, comité, au cas par cas), puis **recalculer les montants votés l'an dernier et expliquer chaque écart** avant d'aller plus loin. C'est ce qui prouve que les règles sont comprises.

**Le territoire** se choisit dans la base, sans script : au guichet, « Importer », « Données publiques ». Elle lit les sites publics, montre ce qu'elle a trouvé, attend l'accord, et retire les dossiers inventés. **Les aides, les barèmes et la convention restent des exemples à remplacer** : le dire.

**Chaque année**, au même endroit : « Chercher les nouveautés » pour les chiffres officiels ; un classeur et un prompt pour les barèmes, les dates et les crédits. Quand la personne apporte ce classeur et ses délibérations, suivre le prompt à la lettre : une source et une page par ligne, rien d'inventé, « à confirmer » quand le document ne dit rien.

**Si le réseau bloque ces sites**, le script fait la même chose ailleurs :
```bash
python3 scripts/preparer_subventions.py --dep 58 --nom "Département de …" --court "…" --dossier ma-base
python3 scripts/fabriquer_base.py ma-base/subventions.json --controle
```
`--epci` et un numéro SIREN pour une intercommunalité. La base obtenue n'a aucun dossier ni élu inventé.

**Une règle de calcul** : la table « Règles de calcul » suffit pour changer un nombre. Pour une règle nouvelle, modifier `fabrique/sources/regles.js`, puis réassembler. Les écrans de `assets/bases-types/subventions/` sont fabriqués : ne pas les modifier à la main.
```bash
python3 fabrique/assembler.py --territoire territoire.js --sortie assets/bases-types/subventions
```
Sans `--territoire`, la carte est celle du territoire inventé. Le fichier s'obtient par `python3 scripts/preparer_territoire.py --dep 58 --sortie territoire.js`.

**L'export de la plateforme** : demander les titres de colonnes, jamais le fichier. Au guichet, « Copier les titres sans les données » les donne. Un titre mal reconnu s'ajoute dans `CHAMPS`, au milieu de `fabrique/sources/lecture.js`.

**Le droit** : quorum, pouvoirs et délais sont dans `DROIT`, en tête de `regles.js`. Relire les articles cités avant de livrer ; la convention se fait approuver par un juriste.

### 4. Fabriquer et faire essayer
```bash
python3 scripts/fabriquer_base.py assets/bases-types/ma-base.json --serveur https://… --espace 12345
python3 scripts/fiches.py assets/bases-types/ma-base.json --dossier fiches
```
Sans clé d'API : garder la base importée et la modifier dans Grist (listes, libellés), puis coller les écrans modifiés (menu ⋯ de la vue, « Edit source »). Donner à la personne trois choses à essayer et le résultat attendu. Trois fiches sortent du même fichier : utilisateurs, gestionnaire, DSI.

### 5. Reprendre les vraies données
Sur le poste de la personne, dans l'instance de son organisation, base fabriquée avec `--sans-donnees` : `references/reprise-donnees.md`. `scripts/modeles_import.py` donne un fichier vide par table ; `scripts/preparer_import.py` contrôle avant tout import, et son `rapport.md`, sans donnée, est le seul fichier à lire.

### 6. Ouvrir à l'équipe
Aucun droit n'est posé dans la base livrée. Écrire les réponses de l'étape 2 dans la clé `droits`, puis montrer à la personne ce que chacun pourra faire, et ce qu'une formule laisserait voir :
```bash
python3 scripts/poser_droits.py --base assets/bases-types/ma-base.json --simulation
```
Dans la base, page « Gérer la base » : **« Poser les droits »**, en deux clics, sans clé. Un formulaire, une page masquée ou un tableau rangé dans « Données source » simplifie, mais ne protège pas. Essayer avec un compte de chaque profil avant d'inviter (`references/droits.md`).

Le premier jour du gestionnaire se fait avec lui (`references/gerer-la-base.md`). La DSI reçoit sa fiche et `references/maintenance-dsi.md` ; avant l'installation, `references/fiche-service-informatique.md`.

### 7. Plus tard, mettre à jour
Dans la base, « Entretenir la base », « Chercher une mise à jour » : les écrans se remplacent, sans toucher aux données ; les calculs se reportent sur une copie, jamais à l’aveugle. Une personne « propriétaire » du document le fait, après avoir gardé une copie. « Modifié ici » à côté d'un écran : il a été changé sur place ; le cocher remplace ce changement.

## À dire avant de se lancer
- Les noms et coordonnées des responsables d'associations sont des données personnelles : l'import les laisse de côté. Pour les aides à de jeunes sportifs, seul le club est repris.
- Le modèle de convention est un exemple : le service juridique l'approuve avant tout envoi.
- La base prépare, contrôle et suit ; le paiement reste dans le logiciel financier.
- La même base sert aussi pour : des aides à la culture, des aides à la vie associative, des appels à projets, toute demande qui finit par une délibération.

Un besoin plus large, une refonte, une carte d'un autre territoire : skill `construire-base-grist`, même dépôt. Certaines références citées dans ce dossier en viennent et peuvent renvoyer à des fichiers qui n'y sont pas.
Source, tests et versions : https://github.com/SandrineAnne/construire-base-grist-avec-un-llm
