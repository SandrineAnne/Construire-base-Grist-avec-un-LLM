---
name: planning-equipe-grist
description: "Refait et adapte la base Grist « Planning d'équipe » pour une collectivité ou une association : Fini le tableau que chacun colorie : on pose ses jours en trois temps, le responsable valide en voyant qui reste. Utiliser dès que quelqu'un veut remplacer le fichier Excel des congés que tout le monde ouvre en même temps, refaire cette base avec ses propres mots et ses propres données, l'adapter à un tableau d'astreintes, ou parle de : planning, congés, équipe, télétravail, présence, absence."
license: EUPL-1.2
---

# Planning d'équipe : refaire et adapter la base

Le tableau où chacun colorie ses jours, en mieux : on voit qui est là, l'effectif minimum passe en rouge quand il n'est plus tenu, et le solde est annoncé avant de poser.

Tout est dans ce dossier : la base avec des données inventées (`assets/bases-types/planning-equipe.grist`), sa description complète (`assets/bases-types/planning-equipe.json`), le code final de ses écrans (`ecrans/`), leurs modèles réglables et les scripts.

## Règles
1. **Les vraies données ne passent jamais par l'assistant.** On construit avec des données inventées ; la personne importe les siennes sur son poste. Ne jamais demander un fichier rempli : ses titres de colonnes suffisent.
2. **Une question à la fois**, avec une proposition par défaut. Des mots du métier : jamais « clé étrangère » ni « schéma ».
3. **Rien n'est construit avant l'accord** sur un résumé d'une page.
4. Clé d'API : dans la variable `GRIST_API_KEY`, jamais dans une commande ni dans la conversation.
5. Dire ce qui a été vérifié et ce qui ne l'a pas été.

## Ce que contient la base
| Table | Ce que c'est | Colonnes | dont calculées |
|---|---|---|---|
| Équipes | liste de réglage | 4 | – |
| Codes (légende) | liste de réglage | 7 | – |
| Agents | ce qu'on suit | 6 | – |
| Calendrier (fermetures et vacances) | liste de réglage | 5 | – |
| Planning (une ligne par agent et par jour) | ce qui se passe | 10 | 3 |
| Fonctions | liste de réglage | 2 | – |
| Contrôles | suivi | 8 | 4 |
| Entretien | ce qui se passe | 9 | 2 |

Écrans : « PLANNING DE L’ÉQUIPE » (`ecrans/planning-de-lequipe.html`) ; « 🔹 Valider les absences » (`ecrans/valider-les-absences.html`) ; « 🔹 Agents » (`ecrans/agents.html`) ; « 🔧 ENTRETENIR LA BASE » (`ecrans/entretenir-la-base.html`) ; « 🔹 Listes et réglages » (`ecrans/listes-et-reglages.html`).

## Déroulé
### 1. Montrer
Remettre `assets/bases-types/planning-equipe.grist` (dans Grist : **Ajouter > Importer un document**), ou l'essai sans compte : https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=planning-equipe
À faire essayer :
- « Planning de l'équipe », « Poser des jours » : trois temps, le solde est annoncé avant d'enregistrer
- « Valider les absences » : la page dit qui resterait présent
- « Agents » : une barre par personne, les congés qui restent

Demander : « Qu'est-ce qui vous va tel quel, qu'est-ce qui manque, qu'est-ce qui est en trop ? » Si tout va, passer à l'étape 4.

### 2. Questionner
1. Quelles équipes, et quel effectif minimum ?
2. Quels codes : congés, télétravail, formation… ?
3. Qui pose, qui valide ?
4. Quels jours de fermeture dans l'année ?
5. Avez-vous déjà un tableau ? Quels sont ses titres de colonnes ?
6. Qui saisira, qui regardera seulement ?

Puis résumer en une page : ce qu'on suit, les listes, ce qui alerte, les écrans, qui fait quoi. Attendre l'accord. Pour creuser : `references/questionnaire.md`.

### 3. Adapter
Copier `assets/bases-types/planning-equipe.json` sous un autre nom, à côté, et modifier la copie :
- **les listes d'abord** : « Équipes », « Codes (légende) », « Calendrier (fermetures et vacances) », « Fonctions » ;
- **les mots** : libellés des tables, des colonnes, des actions du guichet (`widgets[0].config`, `references/guichet.md`) ;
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
- Ce n'est pas le logiciel des ressources humaines : les soldes officiels restent chez elles.
- Jamais de motif d'absence médical : « absent » suffit.
- La même base sert aussi pour : un tableau d'astreintes, l'accueil d'une maison de services, l'occupation de salles ou de véhicules.

Un besoin plus large, une refonte, une carte d'un autre territoire : skill `construire-base-grist`, même dépôt. Certaines références citées dans ce dossier en viennent et peuvent renvoyer à des fichiers qui n'y sont pas.
Source, tests et versions : https://github.com/SandrineAnne/construire-base-grist-avec-un-llm
