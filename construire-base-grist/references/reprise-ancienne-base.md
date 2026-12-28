# Reprendre les données d'une ancienne base de structure différente (outil local + guide pas à pas)

> Pour l'assistant. Cas : une base existe déjà (Grist ou tableurs), le nouveau modèle a une autre structure (refonte : `refonte-base-existante.md`), et les données doivent passer de l'une à l'autre **dans l'instance locale**, par la personne du service, **sans que l'assistant voie les données**. Livrables : un **outil de conversion** (un fichier HTML autonome qui marche hors ligne), le **modèle .grist** à installer, et un **guide pas à pas** (modèle : `assets/reprise/guide-reprise-modele.md`). Cas réel de référence : « Suivi des participants et ateliers », décembre 2026.

## Pourquoi un outil local plutôt que des scripts
- La personne n'a souvent ni Python ni droits d'installation : un fichier HTML s'ouvre par double-clic dans Edge, Chrome ou Firefox.
- Il lit le .grist (base SQLite) dans le navigateur avec **sql.js** embarqué (aucun téléchargement), produit un CSV par table et un rapport ; une règle de sécurité de la page interdit toute connexion (`connect-src 'none'`).
- L'assistant écrit et teste le moteur sur une **ancienne base fictive** construite à partir de la structure : il ne voit jamais les vraies données, seulement, au besoin, les compteurs du rapport.

## Si l'instance a une clé d'API
`importer_grist.py` reste possible (`reprise-donnees.md`). Le chemin ci-dessous, **par CSV et import dans l'interface**, est celui à suivre quand la personne n'a pas de clé ou préfère importer elle-même (« fichier CSV »).

## 1. Préparer le modèle pour l'import CSV
- Le libellé affiché de chaque référence doit être **unique** dans sa table : Grist relie une valeur importée à la ligne qui **affiche** la même chose (vérifié : une salle importée avec la commune « Gien » est bien reliée à la ligne Gien).
- Tables citées par un libellé non unique (personnes, séances) : colonne **`Code_reprise`** (texte, donnée), masquée des pages. Pendant l'import des tables qui les citent, la colonne de référence affiche **provisoirement** `Code_reprise` (« Afficher la colonne »), puis on remet l'affichage normal.
- Une colonne ajoutée par le connecteur sans formule est créée comme « colonne vide » (formule vide) : la passer en donnée (`isFormula = false` dans `_grist_Tables_column`), sinon l'import peut la traiter comme calculée.
- Relever pour le guide : le **libellé** de chaque colonne saisie (les en-têtes des CSV sont les libellés : l'import les rapproche par nom), le nombre de lignes de démonstration par table, la colonne affichée d'origine de chaque référence basculée.

## 2. Écrire le moteur de conversion (`conv.js`)
Partir de `assets/reprise/conv-exemple-ateliers.js` (cas complet, commenté) et garder sa forme :
`Reprise.convert(db, opts)` → `{files: [{name, table, rows, csv, bascule}], anomalies: [{niveau, categorie, ref, detail}], stats: {kpis}}`.

Lecture du .grist (SQLite) :
- une table = une table SQLite du même nom ; une colonne = une colonne SQLite (`colId`) ;
- **référence** : identifiant entier, **0 = vide** (ne jamais lire 0 comme une valeur) ; texte s'il s'agit d'une référence cassée ;
- **date** : secondes depuis 1970 (UTC) ; **booléen** : 0 / 1 ; **liste** : chaîne JSON ; valeurs complexes : blob (à ignorer) ;
- une référence vers une table fourre-tout : lire la colonne qu'affichait l'ancienne référence (`visibleCol`, donnée par `cartographier_grist.py`).

Écriture des CSV :
- une ligne d'en-têtes = **libellés** des colonnes de destination ; séparateur virgule, guillemets si besoin, UTF-8 sans BOM, fins de ligne `\r\n` ;
- dates `AAAA-MM-JJ` ; booléens `true` / `false` ; nombres avec un point ; références = **libellé affiché** (ou code de reprise) ; numéros de téléphone en texte (zéro initial gardé) ;
- fichiers numérotés dans l'**ordre d'import** : référentiels, puis objets, puis événements (`01_Communes.csv` … `10_Envois_mail.csv`) ; champ `bascule` = le réglage d'affichage à faire juste avant.

Transformations types : colonnes répétées → une ligne par occurrence ; statuts sur la fiche → souhaits ou inscriptions ; participations notées seulement sur une fiche, sans séance → séances « historiques » regroupées par atelier et date (code `H-…`) ; valeurs Oui/Non libres normalisées ; listes fourre-tout éclatées ; libellés non uniques rendus uniques (« Salle des fêtes (Gien) ») ; information portée deux fois : garder la source retenue et signaler les écarts.

Rapport : trois niveaux, **À corriger** (une information serait perdue : à corriger dans l'ancienne base puis relancer), **À vérifier** (passe, à revoir après l'import), **Info** (transformation automatique). Chaque point a une **référence** (ancien numéro, `L-0042`) et pas de nom dans le libellé de catégorie. Ne rien perdre en silence : toute valeur non reprise est comptée (« colonne recalculée », « liste non reprise »).

Données fixes utiles : coordonnées des mairies du département 45 (exemple) (`assets/reprise/communes-45-coordonnees-mairie.csv`, 325 communes, data.gouv.fr « Liste des communes de France 2026 », colonnes `latitude_mairie`, `longitude_mairie`) pour la carte. Pour un autre département : API tabulaire de data.gouv.fr, ressource `c63fd0b1-7987-46f6-b779-8b3ed889090c`, `?dep_code__exact=XX&columns=code_insee,latitude_mairie,longitude_mairie&page_size=200` (2 pages pour ~330 communes). Le fichier porte aussi le **nom** de la commune (`code_insee,nom,latitude_mairie,longitude_mairie`) : l'outil reçoit `coords` (code → position) et `coordsNoms` (nom simplifié → code) pour retrouver une commune dont l'ancien code INSEE est vide ou vaut `0` (valeur par défaut de Grist).

**La carte de la nouvelle base doit montrer quelque chose après la reprise.** Pièges vus en service : position calculée vide (commune sans code INSEE, salle sans commune), période par défaut « À venir » alors que toutes les séances reprises sont passées, bibliothèque de carte bloquée sur le réseau interne. Le moteur doit : retrouver la commune par son nom à défaut de code ; donner à une salle sans commune la commune la plus fréquente de ses séances (« Info ») ; signaler « Commune sans position sur la carte » (« À vérifier »). Le widget doit dire pourquoi il est vide (`widgets.md`).

## 3. Tester sur une ancienne base fictive
1. Copier le .grist de **structure** de l'ancienne base et y insérer des lignes fictives (SQLite, petit script) couvrant les pièges : homonymes, fiche sans nom, participant inexistant ou saisi en texte, participant en double, séance sans date / sans salle / avec une commune différente de la salle, statut inconnu, atelier absent du catalogue, valeurs Oui/Non libres, ligne vide, doublon dans une liste de référence, liste prioritaire avec thème inconnu. Ne pas remplir les colonnes non citées : Grist y met ses valeurs par défaut (0, chaîne vide), comme dans la vraie base.
2. Lancer le moteur avec node (`require` de sql.js) et relire **chaque CSV** : en-têtes, dates, références, codes.
3. Assembler puis tester la page :
```bash
npm install sql.js@1.12.0
python3 scripts/assembler_outil_reprise.py conv.js --sqljs node_modules/sql.js/dist -o Reprise_donnees_NOM.html \
        --titre "Reprise des données – NOM" --nom-base "NOM" --pied "Département du …" --zip Fichiers_reprise_NOM.zip \
        --logo logo.png --coords assets/reprise/communes-45-coordonnees-mairie.csv
python3 scripts/tester_outil_reprise.py Reprise_donnees_NOM.html ancienne_fictive.grist --attendus sortie_node/ --capture rapport.png
```
Le test vérifie : aucune erreur, **aucune requête réseau**, rapport affiché, archive lisible, CSV identiques à ceux du moteur, message clair sur un mauvais fichier. Tester aussi la structure vide (0 ligne partout) et le nouveau modèle (refusé : « déjà au nouveau format »).
4. Si possible, tester la logique de liaison sur le prototype : ajouter une ligne par l'API avec une référence en texte, vérifier qu'elle est reliée, la supprimer. L'import par l'interface, lui, ne peut pas être testé par l'assistant : le dire, et recommander une **répétition complète sur une copie** avant la vraie reprise.

## 4. Livrer le modèle à installer
Télécharger le prototype (après ajout des codes de reprise), le contrôler (`inspecter_grist.py`, `verifier_widgets.py`), l'appeler `Modele_NOM_v2.grist`. Il garde ses données fictives : le guide les fait vider (étape 2) dans l'instance, table par table, dans l'ordre inverse de l'import (« Données brutes », Ctrl + A, Ctrl + Suppr).

## 5. Rédiger le guide pas à pas
Partir de `assets/reprise/guide-reprise-modele.md` et le livrer comme un **document** que la personne garde et peut annoter (type « Docs » quand il existe ; sinon Word ou Markdown). Remplacer chaque crochet : noms des fichiers, tables et nombres de démonstration, tableau d'ordre d'import avec les bascules, tableau de remise de l'affichage, colonnes de référence à contrôler, corrections fréquentes tirées des catégories « À corriger » du moteur, annexe de correspondance ancienne → nouvelle. Écrire pour une personne non informaticienne : une action par ligne, le nom exact des boutons, ce qu'on doit voir après.

## 6. Accompagner sans voir les données
- L'assistant ne demande ni le .grist, ni les CSV, ni `anomalies.csv`. Il peut interpréter les **compteurs** du rapport (« 14 participants introuvables, 3 séances sans date ») et dire quoi corriger.
- Après l'import : contrôle des comptes, aucune cellule rouge, trois fiches comparées, pages de synthèse plausibles ; puis remise de l'affichage, suppression des fichiers intermédiaires, ancienne base en lecture seule.

**Second contrôle, facultatif.** Les CSV produits par l'outil (`01_Table.csv`…) peuvent passer par `scripts/preparer_import.py` (lanceur, option 7) avant l'import : il reconnaît la table d'après le nom du fichier et vérifie dates, listes et références contre le modèle installé. Utile quand le modèle a changé après l'écriture du moteur.
