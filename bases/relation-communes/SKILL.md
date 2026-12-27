---
name: relation-communes-grist
description: "Refait et adapte la base Grist « Relation avec les communes et partenaires » pour une collectivité ou une association : Répondre à temps, tenir ses promesses de rappel, et ne jamais arriver chez un maire sans savoir ce qu'il attend. Utiliser dès que quelqu'un veut remplacer le carnet d'adresses partagé, le tableau des demandes, les comptes rendus de visite éparpillés, refaire cette base avec ses propres mots et ses propres données, l'adapter à le suivi des usagers d'un service, ou parle de : crm, commune, partenaire, maire, demande, relance, projet, contact."
license: EUPL-1.2
---

# Relation avec les communes et partenaires : refaire et adapter la base

Tout ce qu'on sait d'une commune sur une seule fiche : contacts, demandes, projets, échanges. Les réponses en retard et les communes sans nouvelles depuis six mois remontent seules.

Tout est dans ce dossier : la base avec des données inventées (`assets/bases-types/relation-communes.grist`), sa description complète (`assets/bases-types/relation-communes.json`), le code final de ses écrans (`ecrans/`), leurs modèles réglables et les scripts.

## Règles
1. **Les vraies données ne passent jamais par l'assistant.** On construit avec des données inventées ; la personne importe les siennes sur son poste. Ne jamais demander un fichier rempli : ses titres de colonnes suffisent.
2. **Une question à la fois**, avec une proposition par défaut. Des mots du métier : jamais « clé étrangère » ni « schéma ».
3. **Rien n'est construit avant l'accord** sur un résumé d'une page.
4. Clé d'API : dans la variable `GRIST_API_KEY`, jamais dans une commande ni dans la conversation.
5. Dire ce qui a été vérifié et ce qui ne l'a pas été.

## Ce que contient la base
| Table | Ce que c'est | Colonnes | dont calculées |
|---|---|---|---|
| Thèmes et délais | liste de réglage | 2 | – |
| Organisations | ce qu'on suit | 8 | 4 |
| Contacts | ce qu'on suit | 6 | – |
| Demandes | ce qui se passe | 12 | 4 |
| Projets accompagnés | ce qu'on suit | 9 | – |
| Échanges et relances | ce qui se passe | 10 | 1 |
| Fonctions | liste de réglage | 2 | – |
| Contrôles | suivi | 8 | 4 |
| Entretien | ce qui se passe | 9 | 2 |

Écrans : « GUICHET UNIQUE » (`ecrans/guichet-unique.html`) ; « 📬 RÉPONDRE » (`ecrans/repondre.html`) ; « 🔹 Échanges et relances » (`ecrans/echanges-et-relances.html`) ; « 🤝 PRÉPARER UNE VISITE » (`ecrans/preparer-une-visite.html`) ; « 🔸 Projets » (`ecrans/projets.html`) ; « RENDRE COMPTE » (`ecrans/rendre-compte.html`) ; « Chiffres des projets » (`ecrans/chiffres-des-projets.html`) ; « 🔧 ENTRETENIR LA BASE » (`ecrans/entretenir-la-base.html`) ; « 🔹 Listes et réglages » (`ecrans/listes-et-reglages.html`).
Actions du guichet : « voir », « voir-contact », « demande », « echange », « projet », « contact », « organisation », « repondre », « relancer », « avancer », « importer », « dossier ».

## Déroulé
### 1. Montrer
Remettre `assets/bases-types/relation-communes.grist` (dans Grist : **Ajouter > Importer un document**), ou l'essai sans compte : https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=relation-communes
À faire essayer :
- « Préparer une visite » : « Copier la fiche de visite », puis la coller dans un message
- « Répondre » : prendre une demande en charge, puis y répondre
- « Projets » : faire passer un projet à l'étape suivante

Demander : « Qu'est-ce qui vous va tel quel, qu'est-ce qui manque, qu'est-ce qui est en trop ? » Si tout va, passer à l'étape 4.

### 2. Questionner
1. Qui suivez-vous : communes, intercommunalités, associations, entreprises ?
2. Quels thèmes de demande, et quel délai de réponse pour chacun ?
3. Par quelles étapes passe un projet accompagné ?
4. Au bout de combien de temps sans échange faut-il s'inquiéter ?
5. Avez-vous déjà un tableau ? Quels sont ses titres de colonnes ?
6. Qui saisira, qui regardera seulement ?

Puis résumer en une page : ce qu'on suit, les listes, ce qui alerte, les écrans, qui fait quoi. Attendre l'accord. Pour creuser : `references/questionnaire.md`.

### 3. Adapter
Copier `assets/bases-types/relation-communes.json` sous un autre nom, à côté, et modifier la copie :
- **les listes d'abord** : « Thèmes et délais », « Fonctions » ;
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
- Contacts et comptes rendus : des faits, jamais d'appréciation sur une personne. Chacun peut demander à lire sa fiche.
- Prévoir qui supprime les contacts qui ont quitté leurs fonctions.
- La même base sert aussi pour : le suivi des usagers d'un service, un réseau de partenaires, des entreprises accompagnées.

Un besoin plus large, une refonte, une carte d'un autre territoire : skill `construire-base-grist`, même dépôt. Certaines références citées dans ce dossier en viennent et peuvent renvoyer à des fichiers qui n'y sont pas.
Source, tests et versions : https://github.com/SandrineAnne/construire-base-grist-avec-un-llm
