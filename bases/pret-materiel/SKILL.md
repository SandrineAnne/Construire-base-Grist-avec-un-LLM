---
name: pret-materiel-grist
description: "Refait et adapte la base Grist « Prêt de matériel » pour une collectivité ou une association : Barnums, tables, sonorisation : savoir ce qui part, ce qui revient, et ne plus promettre deux fois la même table. Utiliser dès que quelqu'un veut remplacer le cahier des prêts, et le tableau où deux associations ont la même sono, refaire cette base avec ses propres mots et ses propres données, l'adapter à des clés et badges, ou parle de : prêt, matériel, réservation, association, stock."
license: EUPL-1.2
---

# Prêt de matériel : refaire et adapter la base

Barnums, tables, sonorisation : ce qui est réservé, sorti, en retard, et ce qu'il reste vraiment pour samedi.

Tout est dans ce dossier : la base avec des données inventées (`assets/bases-types/pret-materiel.grist`), sa description complète (`assets/bases-types/pret-materiel.json`), le code final de ses écrans (`ecrans/`), leurs modèles réglables et les scripts.

## Règles
1. **Les vraies données ne passent jamais par l'assistant.** On construit avec des données inventées ; la personne importe les siennes sur son poste. Ne jamais demander un fichier rempli : ses titres de colonnes suffisent.
2. **Une question à la fois**, avec une proposition par défaut. Des mots du métier : jamais « clé étrangère » ni « schéma ».
3. **Rien n'est construit avant l'accord** sur un résumé d'une page.
4. Clé d'API : dans la variable `GRIST_API_KEY`, jamais dans une commande ni dans la conversation.
5. Dire ce qui a été vérifié et ce qui ne l'a pas été.

## Ce que contient la base
| Table | Ce que c'est | Colonnes | dont calculées |
|---|---|---|---|
| Emprunteurs | ce qu'on suit | 4 | 1 |
| Matériel | ce qu'on suit | 7 | 3 |
| Prêts | ce qui se passe | 11 | 2 |
| Fonctions | liste de réglage | 2 | – |
| Contrôles | suivi | 8 | 4 |
| Entretien | ce qui se passe | 9 | 2 |

Écrans : « GUICHET UNIQUE » (`ecrans/guichet-unique.html`) ; « 📦 SORTIR ET RENDRE » (`ecrans/sortir-et-rendre.html`) ; « 🔹 Matériel » (`ecrans/materiel.html`) ; « RENDRE COMPTE » (`ecrans/rendre-compte.html`) ; « 🔧 ENTRETENIR LA BASE » (`ecrans/entretenir-la-base.html`) ; « 🔹 Listes et réglages » (`ecrans/listes-et-reglages.html`).
Actions du guichet : « voir », « voir-emprunteur », « preter », « materiel », « emprunteur », « rendre », « importer », « dossier ».

## Déroulé
### 1. Montrer
Remettre `assets/bases-types/pret-materiel.grist` (dans Grist : **Ajouter > Importer un document**), ou l'essai sans compte : https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=pret-materiel
À faire essayer :
- Réserver 50 tables alors qu'il y en a 40 : la page dit combien il en reste ces jours-là
- Cliquer « Rendu, en bon état » : le matériel est de nouveau disponible
- « Matériel » : une barre par matériel, dehors, réservé, sur l'étagère

Demander : « Qu'est-ce qui vous va tel quel, qu'est-ce qui manque, qu'est-ce qui est en trop ? » Si tout va, passer à l'étape 4.

### 2. Questionner
1. Quel matériel, en quelle quantité ?
2. Qui peut emprunter, et avec quelle caution ?
3. Combien de temps entre deux prêts ?
4. Qui prépare, qui vérifie au retour ?
5. Avez-vous déjà un tableau ? Quels sont ses titres de colonnes ?
6. Qui saisira, qui regardera seulement ?

Puis résumer en une page : ce qu'on suit, les listes, ce qui alerte, les écrans, qui fait quoi. Attendre l'accord. Pour creuser : `references/questionnaire.md`.

### 3. Adapter
Copier `assets/bases-types/pret-materiel.json` sous un autre nom, à côté, et modifier la copie :
- **les listes d'abord** : « Fonctions » ;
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
python3 scripts/fiche_utilisateur.py assets/bases-types/ma-base.json -o fiche.html
```
Sans clé d'API : garder la base importée et la modifier dans Grist (listes, libellés), puis coller les écrans modifiés (menu ⋯ de la vue, « Edit source »). Donner à la personne trois choses à essayer et le résultat attendu.

### 5. Reprendre les vraies données
Sur le poste de la personne, dans l'instance de son organisation, base fabriquée avec `--sans-donnees` : `references/reprise-donnees.md`. `scripts/modeles_import.py` donne un fichier vide par table ; `scripts/preparer_import.py` contrôle avant tout import, et son `rapport.md`, sans donnée, est le seul fichier à lire.

### 6. Ouvrir à l'équipe
Aucun droit n'est posé dans la base livrée. Montrer à la personne ce que chacun pourra faire, en discuter, puis poser les règles :
```bash
python3 scripts/poser_droits.py --base assets/bases-types/ma-base.json --simulation
python3 scripts/poser_droits.py --base assets/bases-types/ma-base.json --serveur https://… --doc IDENTIFIANT --responsable prenom.nom@exemple.fr
```
Un formulaire ou une page masquée simplifie, mais ne protège pas. Essayer avec un compte de chaque profil avant d'inviter (`references/droits.md`). Informatique interne : `references/fiche-service-informatique.md`.

## À dire avant de se lancer
- La disponibilité tient compte de ce qui est saisi : un prêt fait par téléphone et oublié n'y est pas.
- La même base sert aussi pour : des clés et badges, des ordinateurs portables, les malles d'une médiathèque.

Un besoin plus large, une refonte, une carte d'un autre territoire : skill `construire-base-grist`, même dépôt. Certaines références citées dans ce dossier en viennent et peuvent renvoyer à des fichiers qui n'y sont pas.
Source, tests et versions : https://github.com/SandrineAnne/construire-base-grist-avec-un-llm
