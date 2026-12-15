# Outils du navigateur : Diagnostic Excel et Comparateur Grist et Excel

Deux outils pour préparer des données Excel **sans rien installer** : chacun est un seul fichier HTML qui s'ouvre par un double-clic, fonctionne sans connexion (la page interdit toute requête réseau) et ne modifie jamais les fichiers d'origine. Les fichiers prêts à l'emploi sont dans la skill : `construire-base-grist/assets/outils-navigateur/`. Ce dossier-ci contient leurs **sources** et de quoi les **assembler** à l'identité d'une organisation.

| Outil | À quoi il sert |
|---|---|
| `diagnostic-excel.html` | Nettoyer un classeur Excel quelconque : structure abîmée (ce qui fait « réparer » le fichier par Excel), liens externes, titres vides ou en double, nombres et dates écrits en texte, formats mélangés, formules en erreur ou écrasées, références circulaires, valeurs manquantes, doublons. Corrections « sûres » ou « à valider », deuxième vérification, comparaison avant / après, liste de ce qui reste à faire dans Excel, copie corrigée. |
| `comparateur-grist-excel.html` | Avant de verser un classeur dans une table Grist existante : relier les colonnes (par leur titre ou à la main), confronter les valeurs aux listes de choix et aux tables liées, convertir dates, nombres et cases à cocher, repérer doublons et lignes déjà présentes (clé), appliquer les contrôles d'un métier, puis télécharger un classeur prêt à importer, avec sa traçabilité. |

Le mode d'emploi pour l'agent et l'assistant est dans `construire-base-grist/references/reprise-donnees.md` (section « Sans Python »).

## Contenu
```
outils-navigateur/
  assembler_outil.py            assemble un modèle et une identité en un fichier HTML autonome
  diagnostic-excel/
    modele.html                 page complète (moteur et JSZip inclus), balises {{…}} pour l'identité
    identite-neutre.json        identité de la version publique
  comparateur-grist-excel/
    modele.html                 page, styles, et inclusions
    src/coeur.js                lecture des fichiers, correspondances, contrôles, fichier d'import (aucun écran)
    src/ecran.js                écran
    src/profils.js              réglages fournis (format commenté en tête)
    src/visite.js               visite guidée « ? Prise en main »
    vendor/                     SheetJS CE 0.20.3, sql.js 1.12.0, et EMPREINTES.sha256
    identite-neutre.json
```
Les deux outils reprennent le module de prise en main et les compléments pour navigateurs anciens de la skill (`construire-base-grist/assets/prise-en-main/`, `construire-base-grist/assets/complements-navigateurs.js`).

## Assembler à l'identité de votre organisation
1. Copier `identite-neutre.json` en `identite-mon-organisation.json` et remplir : nom de l'organisation, référent, suppléant, contact, lien vers la documentation et vers le signalement des problèmes (facultatifs), couleurs. Pas de guillemet droit, d'apostrophe droite ni de chevron dans les textes : utiliser l'apostrophe typographique ’.
2. Assembler :
```bash
python3 outils-navigateur/assembler_outil.py outils-navigateur/comparateur-grist-excel/modele.html identite-mon-organisation.json -o Comparateur_Grist_Excel.html
python3 outils-navigateur/assembler_outil.py outils-navigateur/diagnostic-excel/modele.html identite-mon-organisation.json -o Diagnostic_Excel.html
```
Le script vérifie l'empreinte de chaque bibliothèque embarquée et refuse une valeur d'identité qui contiendrait du code. Pour mettre à jour les fichiers livrés dans la skill, assembler avec `identite-neutre.json` vers `construire-base-grist/assets/outils-navigateur/` (un test vérifie qu'ils sont à jour).

## Ajouter un réglage métier
Un réglage ne contient que des noms de tables et de colonnes et des règles, jamais de données. Le plus simple : régler les colonnes et la clé à l'écran, puis « Enregistrer le réglage ». Pour l'offrir à tous, l'ajouter à `src/profils.js` (règles `obligatoire`, `perime`, `serie`, `couple`), ajouter le cas au test et réassembler.

## Règles de gestion (Comparateur)
- RG-01 : rien de ce qui vient d'un fichier n'est interprété comme du code ni inséré comme du HTML.
- RG-02 : chaque constat renvoie à un onglet et une ligne Excel, ou à une ligne Grist.
- RG-03 : un rapprochement approximatif n'est jamais appliqué sans accord, sauf, si l'agent le laisse coché, sur une liste de choix.
- RG-04 : le fichier produit ne contient que des valeurs (aucune formule) ; les exports CSV neutralisent `=`, `+`, `-`, `@` en tête de cellule.
- RG-05 : un réglage (.json) ne contient aucune donnée.
- Les choix faits à la main dans la correspondance des colonnes et la clé sont gardés quand on change la ligne des titres ou les onglets.

## Tests
`python3 -m pytest tests/test_outils_navigateur.py -q` : fichiers livrés à jour, empreintes, identité piégée refusée, aucune connexion possible, scénarios complets sur des fichiers fictifs fabriqués par `tests/outils_navigateur_fictifs.py` (Chromium et Firefox ; valeur piégée jamais exécutée ; fichier produit sans formule ; réglage sans donnée).

## Historique
- Comparateur 7.0.0 (2026-12-15) : version générique d'un comparateur écrit pour une base d'ateliers numériques (versions 1 à 6) ; SheetJS passé de 0.18.5 (failles connues à la lecture de fichiers piégés : CVE-2023-30533, CVE-2024-22363) à 0.20.3 ; exports CSV neutralisés ; correspondance des colonnes modifiable, clé au choix, réglages, prise en main.
- Diagnostic 0.2.0 (2026-12-15) : identité réglable (nom, référent, contact, couleurs) ; moteur inchangé depuis la 0.1.6.

## Composants embarqués
SheetJS Community Edition 0.20.3 (Apache 2.0), sql.js 1.12.0 (MIT, SQLite dans le domaine public), JSZip 3.10 (MIT ou GPLv3 au choix, utilisé sous MIT). Voir `NOTICE-tiers.md`.
