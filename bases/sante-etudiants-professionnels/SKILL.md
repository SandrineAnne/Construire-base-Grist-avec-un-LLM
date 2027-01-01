---
name: sante-etudiants-professionnels-grist
description: "Refait et adapte la base Grist « Aides aux étudiants et professionnels de santé » pour une collectivité ou une association : Que les futurs soignants restent : décider vite, verser à temps, et ne perdre personne de vue entre la fac et l'installation. Utiliser dès que quelqu'un veut remplacer un tableau par dispositif, l'échéancier des versements, le suivi des engagements, refaire cette base avec ses propres mots et ses propres données, l'adapter à des bourses d'études, ou parle de : santé, bourse, installation, médecin, étudiant, aide, versement."
license: EUPL-1.2
---

# Aides aux étudiants et professionnels de santé : refaire et adapter la base

Bourses, aides à l'installation, forfaits kilométriques, projets : de la demande au dernier versement, avec l'engagement de service et l'enveloppe de chaque dispositif.

Tout est dans ce dossier : la base avec des données inventées (`assets/bases-types/sante-etudiants-professionnels.grist`), sa description complète (`assets/bases-types/sante-etudiants-professionnels.json`), le code final de ses écrans (`ecrans/`), leurs modèles réglables et les scripts.

## Règles
1. **Les vraies données ne passent jamais par l'assistant.** On construit avec des données inventées ; la personne importe les siennes sur son poste. Ne jamais demander un fichier rempli : ses titres de colonnes suffisent.
2. **Une question à la fois**, avec une proposition par défaut. Des mots du métier : jamais « clé étrangère » ni « schéma ».
3. **Rien n'est construit avant l'accord** sur un résumé d'une page.
4. Clé d'API : dans la variable `GRIST_API_KEY`, jamais dans une commande ni dans la conversation.
5. Dire ce qui a été vérifié et ce qui ne l'a pas été.

## Ce que contient la base
| Table | Ce que c'est | Colonnes | dont calculées |
|---|---|---|---|
| Universités | liste de réglage | 1 | – |
| Lieux d’exercice | liste de réglage | 3 | – |
| Dispositifs et enveloppes | liste de réglage | 5 | 3 |
| Personnes accompagnées | ce qu'on suit | 13 | 3 |
| Aides | ce qui se passe | 14 | 5 |
| Versements | ce qui se passe | 10 | 3 |
| Demandes et contacts | ce qui se passe | 8 | – |
| Accès | ce qu'on suit | 6 | 1 |
| Demandes d’évolution | ce qui se passe | 7 | – |
| Fonctions | liste de réglage | 2 | – |
| Contrôles | suivi | 8 | 4 |
| Entretien | ce qui se passe | 9 | 2 |

Écrans : « GUICHET UNIQUE » (`ecrans/guichet-unique.html`) ; « 📁 INSTRUIRE LES AIDES » (`ecrans/instruire-les-aides.html`) ; « 🔹 Versements » (`ecrans/versements.html`) ; « 🎓 ACCOMPAGNER » (`ecrans/accompagner.html`) ; « RENDRE COMPTE » (`ecrans/rendre-compte.html`) ; « 🔧 ENTRETENIR LA BASE » (`ecrans/entretenir-la-base.html`) ; « 🔐 GÉRER LA BASE » (`ecrans/gerer-la-base.html`) ; « 🔹 Listes et réglages » (`ecrans/listes-et-reglages.html`).
Actions du guichet : « voir », « bourse », « installation », « forfait », « projet », « personne », « contact », « prevoir », « instruire », « verser », « rappeler », « importer », « dossier ».

## Déroulé
### 1. Montrer
Remettre `assets/bases-types/sante-etudiants-professionnels.grist` (dans Grist : **Ajouter > Importer un document**), ou l'essai sans compte : https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=sante-etudiants-professionnels
À faire essayer :
- « Instruire les aides » : cliquer « Accorder », la page dit ce qu'il resterait avant de confirmer
- « Versements » : prévoir douze mensualités en deux clics
- « Accompagner » : ouvrir une personne, ses aides et ses appels sont là

Demander : « Qu'est-ce qui vous va tel quel, qu'est-ce qui manque, qu'est-ce qui est en trop ? » Si tout va, passer à l'étape 4.

### 2. Questionner
1. Quels dispositifs, quels montants, quelles enveloppes ?
2. Combien de versements par aide, et à quel rythme ?
3. Quel engagement en échange, et combien d'années ?
4. Qui rappelle les personnes, et à quel moment ?
5. Avez-vous déjà un tableau ? Quels sont ses titres de colonnes ?
6. Qui saisira, qui regardera seulement ? Y a-t-il une information que quelqu'un, ici, ne devrait pas voir ? Laquelle, qui, dans quel cas ? (`references/droits.md`)
7. Qui tiendra la base dans un an, et qui remplacera cette personne ? (`references/gerer-la-base.md`)

Puis résumer en une page : ce qu'on suit, les listes, ce qui alerte, les écrans, qui fait quoi. Attendre l'accord. Pour creuser : `references/questionnaire.md`.

### 3. Adapter
Copier `assets/bases-types/sante-etudiants-professionnels.json` sous un autre nom, à côté, et modifier la copie :
- **les listes d'abord** : « Lieux d’exercice », « Dispositifs et enveloppes », « Fonctions » ;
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
- Des personnes et des montants d'aide : registre des traitements et avis du délégué à la protection des données avant toute vraie donnée.
- Aucune information médicale n'a sa place dans cette base.
- La même base sert aussi pour : des bourses d'études, des aides à l'emploi, toute aide versée en plusieurs fois contre un engagement.

Un besoin plus large, une refonte, une carte d'un autre territoire : skill `construire-base-grist`, même dépôt. Certaines références citées dans ce dossier en viennent et peuvent renvoyer à des fichiers qui n'y sont pas.
Source, tests et versions : https://github.com/SandrineAnne/construire-base-grist-avec-un-llm
