# Astuce — Préparer un classeur Excel avant de l'importer, et vérifier après

Un classeur tenu depuis des années cache souvent des pièges invisibles à l'ouverture : lignes masquées, totaux mêlés aux données, formules liées à un autre classeur, dates et nombres écrits comme du texte, lignes en double. Ces pièges font échouer l'import ou, pire, le laissent réussir avec des valeurs perdues.

L'**Atelier Excel** les repère et corrige une copie. C'est un seul fichier, [`atelier-excel.html`](../../construire-base-grist/assets/outils-navigateur/atelier-excel.html) : téléchargez-le, double-cliquez, il s'ouvre dans le navigateur. Rien à installer, et vos fichiers ne quittent pas votre poste.

![Accueil de l'Atelier Excel : six tuiles, une par outil](../images/atelier-accueil.png)

## Dans quel ordre
| Étape | Avec quoi |
|---|---|
| 1. Nettoyer le classeur | Atelier Excel, « Diagnostic » (ou « Import CSV » si c'est l'export d'un logiciel) |
| 2. Trouver les cases obligatoires vides | Atelier Excel, « Avant envoi » |
| 3. Mettre à plat : une ligne par chose, grilles converties | la skill (étape 7 : modèles d'import, `convertir_grille.py`) |
| 4. Vérifier par rapport à la base : listes de choix, références, lignes déjà présentes | base neuve, une ou plusieurs tables : « Préparer un import Grist » (ou `preparer_import.py`) ; table déjà remplie : le Comparateur Grist et Excel |
| 5. Importer dans Grist | la skill (étape 7) |
| 6. Vérifier que rien ne s'est perdu | exporter la table Grist en Excel, puis Atelier Excel, « Comparer », avec le fichier importé |

## Ce que l'Atelier ne fait pas
- Il **ne connaît pas votre base Grist** : il ne sait pas si « Extincteur » existe dans vos listes. C'est le rôle du Comparateur.
- Il **ne déplie pas** un planning ou un tableau croisé.
- Il contrôle la **forme** d'un courriel ou d'un SIRET, pas son existence.
- Pour « Comparer », choisissez la colonne qui identifie chaque ligne (numéro, code). Sans elle, une ligne très modifiée apparaît comme supprimée puis ajoutée.

![Comparaison de deux exports fictifs : deux cellules modifiées, une ligne ajoutée, une ligne supprimée](../images/atelier-comparer.png)
