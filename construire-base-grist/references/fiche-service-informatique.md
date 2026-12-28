# Fiche pour le service informatique

> À remettre au service informatique (ou à l'administrateur de l'instance Grist). Elle résume ce qui relève de l'infrastructure ; le reste du projet est porté par l'agent et son service.

## Le projet en bref
Une base Grist conçue avec un assistant IA à partir des besoins d'un service, construite avec des données fictives, puis installée dans votre instance et alimentée avec les données réelles par l'agent, sur son poste. Les données réelles ne transitent pas par l'assistant en ligne.

## Ce que nous vous demandons de vérifier ou de régler
| Sujet | Question | Pourquoi |
|---|---|---|
| Version de Grist | L'instance accepte-t-elle un document créé sur getgrist.com (version de schéma indiquée par l'inspection du .grist) ? | Sinon l'import du modèle est refusé |
| Widgets personnalisés | Les widgets « Widget Creator » (code HTML / JavaScript enregistré dans le document) sont-ils autorisés ? Peuvent-ils charger des bibliothèques depuis un CDN, ou faut-il les héberger en interne ? | Formulaire de saisie, tableaux de bord, cartes |
| Clé d'API | La personne peut-elle générer une clé d'API personnelle et l'utiliser depuis son poste ? | Import par script (facultatif : l'import par l'interface reste possible) |
| Certificat | L'instance utilise-t-elle une autorité de certification interne ? Si oui, fournir le fichier .pem | Option `--cafile` des scripts |
| Python | Python 3.9 ou plus et la bibliothèque `openpyxl` sont-ils disponibles sur le poste ? | Scripts de conversion et d'import, lancés en local |
| Comptes | Qui crée les comptes des utilisateurs de la base ? | Ouverture aux équipes |
| Règles d'accès | Faut-il restreindre la modification (chacun ses lignes, gestionnaires) ou la lecture de certaines colonnes ? Quatre profils : gestionnaire (« propriétaire » dans Grist, deux au moins), responsable, contributeur, lecteur ; une personne hors de la liste ne voit rien ; « on ne supprime que ce qu'on a créé » par une colonne « Créé par ». La page « Gérer la base » pose les règles, jusqu'à la cellule (`droits.md`) | Données de personnes, ouverture à d'autres équipes |
| Sauvegarde | Le document est-il couvert par la sauvegarde de l'instance ? | Remplacement d'un fichier partagé |

## Points de vigilance
- **Historique du fichier .grist** : un document téléchargé avec son historique conserve d'anciennes valeurs et l'adresse des comptes qui l'ont modifié. Le modèle doit être téléchargé sans historique ; `scripts/inspecter_grist.py` le vérifie.
- **Identité dans les widgets** : un widget ne connaît pas la personne connectée. Si la saisie doit être limitée à ses propres lignes, cela passe par les règles d'accès de Grist (par exemple, comparer le courriel de connexion `user.Email` à une colonne courriel de la table des personnes), à concevoir et tester par vos soins.
- **Widgets et règles d'accès** : un widget à accès complet (guichet, analyseur) lit et écrit avec les droits de la personne connectée ; pour un profil restreint il peut échouer. Tester avec un compte de chaque profil avant l'ouverture ; prévoir une entrée à part pour les contributeurs restreints si besoin.
- **Code des widgets** : il est enregistré dans le document, lisible dans l'éditeur de widget, et sans appel réseau autre que les bibliothèques listées dans `NOTICE-tiers.md`. Une relecture est recommandée avant la mise en service.
- **Données sensibles** : le DPO peut avoir à se prononcer (absences pour raison de santé, données sociales…).

## Après la mise en service
Le prototype en ligne peut être supprimé. La suite, pour la DSI : **`maintenance-dsi.md`** (sauvegarde, restauration, versions, incidents, données de personnes, fin de vie), et la fiche propre à la base : `python3 scripts/fiches.py ma-base.json --pour dsi`. Côté service : un gestionnaire et son remplaçant (`gerer-la-base.md`).
