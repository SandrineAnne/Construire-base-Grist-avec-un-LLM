# Réparer un fichier Excel avec l'Atelier Excel

[Accueil](../../README.md) · [Découvrir](../decouvrir.md) · [Construire sa base](../construire.md) · [Exemples](../exemples.md) · [Onze bases à ouvrir](../demonstrations.md) · [Technique](../technique.md)

Un classeur tenu depuis des années cache souvent des pièges invisibles à l'ouverture : lignes masquées, totaux mêlés aux données, formules liées à un autre classeur, dates et nombres écrits comme du texte, lignes en double. Ces pièges font échouer l'import ou, pire, le laissent réussir avec des valeurs perdues.

L'**Atelier Excel** les repère et répare une copie. Il sert avant un passage à Grist, ou seul.

![Accueil de l'Atelier Excel : six tuiles, une par outil](../images/atelier-accueil.png)

## Le récupérer
1. Ouvrir [`atelier-excel.html`](../../construire-base-grist/assets/outils-navigateur/atelier-excel.html). La page montre du code : c'est normal.
2. Cliquer sur la **flèche de téléchargement**, en haut à droite du code.
3. Double-cliquer sur le fichier téléchargé : il s'ouvre dans le navigateur.

Rien à installer, aucune connexion nécessaire, et vos fichiers ne quittent pas votre poste.

## Que choisir
| Votre souci | L'outil |
|---|---|
| Accents cassés, espaces, doublons, dates et nombres bizarres | **Diagnostiquer un classeur** |
| Le fichier est lent ou trop lourd pour un courriel | **Faire maigrir un fichier lourd** |
| L'export d'un logiciel s'ouvre dans une seule colonne | **Réparer un import CSV** |
| Un fichier par service, par mois, ou de mille lignes au plus | **Découper un gros fichier** |
| Il manque peut-être des cases, un courriel est faux | **Vérifier avant envoi** |
| Qu'est-ce qui a changé entre deux versions ? | **Comparer deux fichiers** |

Il lit les `.xlsx`, les `.xlsm` et les fichiers texte (`.csv`, `.txt`, `.tsv`). Pour un ancien `.xls`, l'enregistrer d'abord en `.xlsx` depuis Excel.

## Avant un passage à Grist : dans quel ordre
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
- Il corrige la **forme**, pas le fond : une date plausible mais fausse passera.
- Il **n'anonymise pas** un fichier.
- Pour « Comparer », choisissez la colonne qui identifie chaque ligne (numéro, code). Sans elle, une ligne très modifiée apparaît comme supprimée puis ajoutée.

![Comparaison de deux exports fictifs : deux cellules modifiées, une ligne ajoutée, une ligne supprimée](../images/atelier-comparer.png)
