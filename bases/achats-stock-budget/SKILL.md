---
name: achats-stock-budget-grist
description: "Refait et adapte la base Grist « Achats, stock et budget » pour une collectivité ou une association : Une petite gestion intégrée : la commande validée engage le budget, la réception remplit le stock, la facture est rapprochée de la commande. Utiliser dès que quelqu'un veut remplacer le tableau des commandes, l'inventaire du magasin, le suivi des crédits du service, refaire cette base avec ses propres mots et ses propres données, l'adapter à un magasin d'atelier, ou parle de : erp, achat, commande, stock, facture, budget, fournisseur."
license: EUPL-1.2
---

# Achats, stock et budget : refaire et adapter la base

Une seule chaîne : on demande, on valide, le budget s'engage, on reçoit, le stock monte, la facture est rapprochée. Rien n'est saisi deux fois.

Tout est dans ce dossier : la base avec des données inventées (`assets/bases-types/achats-stock-budget.grist`), sa description complète (`assets/bases-types/achats-stock-budget.json`), le code final de ses écrans (`ecrans/`), leurs modèles réglables et les scripts.

## Règles
1. **Les vraies données ne passent jamais par l'assistant.** On construit avec des données inventées ; la personne importe les siennes sur son poste. Ne jamais demander un fichier rempli : ses titres de colonnes suffisent.
2. **Une question à la fois**, avec une proposition par défaut. Des mots du métier : jamais « clé étrangère » ni « schéma ».
3. **Rien n'est construit avant l'accord** sur un résumé d'une page.
4. Clé d'API : dans la variable `GRIST_API_KEY`, jamais dans une commande ni dans la conversation.
5. Dire ce qui a été vérifié et ce qui ne l'a pas été.

## Ce que contient la base
| Table | Ce que c'est | Colonnes | dont calculées |
|---|---|---|---|
| Services | liste de réglage | 1 | – |
| Budget | suivi | 8 | 5 |
| Fournisseurs | ce qu'on suit | 5 | 2 |
| Stock | ce qu'on suit | 8 | 3 |
| Commandes | ce qui se passe | 15 | 4 |
| Sorties de stock | ce qui se passe | 6 | 1 |
| Factures | ce qui se passe | 13 | 6 |

Écrans : « Guichet unique » (`ecrans/guichet-unique.html`) ; « Tableau de bord » (`ecrans/tableau-de-bord.html`).
Actions du guichet : « voir-article », « voir-fournisseur », « voir-budget », « commande », « sortie », « facture », « article », « fournisseur », « valider », « payer », « importer », « dossier ».

## Déroulé
### 1. Montrer
Remettre `assets/bases-types/achats-stock-budget.grist` (dans Grist : **Ajouter > Importer un document**), ou l'essai sans compte : https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=achats-stock-budget
À faire essayer :
- « Demander un achat », puis « Valider et réceptionner » : le budget et le stock bougent
- « Voir un article » : stock réel, commandes et sorties
- « Contrôler et payer les factures » : l’écart avec la commande est signalé

Demander : « Qu'est-ce qui vous va tel quel, qu'est-ce qui manque, qu'est-ce qui est en trop ? » Si tout va, passer à l'étape 4.

### 2. Questionner
1. Quels services commandent, et sur quelles lignes de crédits ?
2. Qui valide, et à partir de quel montant ?
3. Quels articles gardez-vous en stock, avec quel seuil d'alerte ?
4. Qui rapproche la facture de la commande ?
5. Avez-vous déjà un tableau ? Quels sont ses titres de colonnes ?
6. Qui saisira, qui regardera seulement ?

Puis résumer en une page : ce qu'on suit, les listes, ce qui alerte, les écrans, qui fait quoi. Attendre l'accord. Pour creuser : `references/questionnaire.md`.

### 3. Adapter
Copier `assets/bases-types/achats-stock-budget.json` sous un autre nom, à côté, et modifier la copie :
- **les listes d'abord** : « Services » ;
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
- Les montants engagés n'ont pas valeur d'engagement comptable.
- Un statut « validé » est une cellule : qui peut la changer se règle par les droits de Grist.
- La même base sert aussi pour : un magasin d'atelier, des fournitures scolaires, une banque alimentaire.

Un besoin plus large, une refonte, une carte d'un autre territoire : skill `construire-base-grist`, même dépôt. Certaines références citées dans ce dossier en viennent et peuvent renvoyer à des fichiers qui n'y sont pas.
Source, tests et versions : https://github.com/SandrineAnne/construire-base-grist-avec-un-llm
