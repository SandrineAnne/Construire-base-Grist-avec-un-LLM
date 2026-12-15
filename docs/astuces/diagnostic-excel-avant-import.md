# Astuce — Faire diagnostiquer un classeur Excel avant de l'importer

Un classeur tenu depuis des années cache souvent des pièges que l'on ne voit pas en l'ouvrant : lignes masquées ou filtre actif (un copier-coller ne prend alors que les lignes visibles), lignes de total mêlées aux données, formules en erreur ou liées à un autre classeur, dates enregistrées « depuis 1904 » (décalées de 4 ans une fois copiées ailleurs), nombres et dates écrits comme du texte, fichier qu'Excel « répare » en supprimant des valeurs.

Ces pièges font échouer l'import ou, pire, le laissent réussir avec des valeurs perdues. Un **outil de diagnostic local** les repère avant l'import, propose des corrections sur une copie et dresse la liste de ce qu'il reste à reprendre à la main. Il tient dans **un seul fichier HTML** qui s'ouvre dans le navigateur : ni Python, ni terminal, ni installation, et le classeur ne quitte pas le poste.

Cette astuce donne le prompt pour faire fabriquer cet outil par votre assistant IA. Elle complète la skill sans la modifier.

## Où il se place dans la démarche

| Étape | Qui s'en charge |
|---|---|
| 1. Réparer le classeur : lignes masquées, filtres, formules, liens, types, fichier abîmé | **l'outil de diagnostic** (cette astuce) |
| 2. Mettre les données à plat : une ligne par chose, cellules fusionnées dépliées, grilles converties | la skill (étape 7 : modèles d'import, `convertir_grille.py`, import du guichet) |
| 3. Vérifier par rapport à la base : listes de choix, références, doublons | la skill (`preparer_import.py`) |
| 4. Importer dans Grist, puis contrôler | la skill (étape 7) |

L'outil de diagnostic **ne réorganise pas** les données (il ne déplace aucune cellule et ne supprime aucune ligne) et **ne connaît pas la base Grist** visée. Il prépare le terrain : un classeur sain se met à plat et s'importe beaucoup plus facilement.

## Le prompt, prêt à l'emploi

À coller tel quel dans votre assistant, de préférence un assistant qui sait écrire et tester du code (Claude avec les outils de code, un agent de code). Complétez seulement les deux lignes entre crochets. Ne joignez **aucun classeur réel** : l'assistant teste avec des classeurs fictifs qu'il fabrique lui-même.

````text
Fabrique un outil local « Diagnostic de classeur Excel », destiné à des agents non informaticiens,
pour repérer et corriger ce qui abîme un classeur avant de reprendre ses données dans une base.

Organisation : [nom de l'organisation et du service, pour l'en-tête]
Couleurs : [couleurs principales en hexadécimal, ou « sobres, fond blanc »]

FORME
- Un seul fichier HTML autonome, qui fonctionne hors connexion en l'ouvrant dans le navigateur
  (Edge, Chrome, Firefox, y compris des versions de plusieurs années).
- Aucun appel réseau : politique de sécurité du contenu avec connect-src 'none'. La bibliothèque
  de lecture des archives (.xlsx = archive ZIP, par exemple JSZip sous licence MIT) est incluse
  dans le fichier, avec sa licence en commentaire.
- Rien n'est gardé dans le navigateur (ni localStorage, ni cookie) ; rien n'est envoyé.
- Le fichier d'origine n'est jamais modifié : l'outil produit une copie « nom_corrigé.xlsx »
  que l'agent télécharge.
- Textes en français simple, sans jargon ; utilisable au clavier et avec un lecteur d'écran.

SÉCURITÉ (le classeur reçu est suspect)
- Refuser un fichier vide, trop gros (40 Mo), au vieux format .xls ou protégé par mot de passe
  (message clair : l'enregistrer en .xlsx dans Excel), une archive anormale (trop de parties,
  taille décompressée démesurée).
- Refuser tout XML contenant DOCTYPE ou ENTITY.
- Insérer tout ce qui vient du classeur avec textContent, jamais innerHTML.
- Dans la liste exportée en CSV, faire précéder d'une apostrophe toute valeur qui commence
  par = + - @ (sinon Excel l'exécuterait comme une formule).

PARCOURS EN SEPT ÉTAPES (chacune s'ouvre quand la précédente est faite)
1. Analyse : déposer le classeur. S'il a plusieurs onglets, laisser choisir ceux à analyser
   (les autres ne sont pas lus). Résumé par gravité, puis la liste des problèmes, filtrable
   par gravité, feuille, catégorie et texte ; chaque problème montre les cellules concernées.
2. Propositions : chaque correction possible avec un exemple avant / après.
   Les corrections « sûres » sont cochées d'office, celles « à valider » ne le sont jamais.
3. Correction : appliquer les corrections cochées sur une copie, journal cellule par cellule.
4. Deuxième vérification : RELIRE le fichier produit, tel qu'il sera téléchargé, et refaire
   toute l'analyse.
5. Comparaison avant / après : problèmes résolus, restants, nouveaux ; contrôle chiffré par
   feuille : cellules remplies avant / après, formules avant / après, somme des nombres avant,
   effet des conversions, somme attendue, somme après, ÉCART INEXPLIQUÉ (doit être 0).
6. À faire dans Excel : pour chaque problème restant, feuille, cellule, gravité, problème,
   valeur actuelle et geste précis à faire ; téléchargeable en CSV (point-virgule, UTF-8 avec
   BOM), copiable, imprimable.
7. Export : télécharger la copie corrigée.

CE QUE L'OUTIL CONTRÔLE (gravités : critique = Excel répare ou refuse le fichier ;
important = données ou calculs possiblement faux ; à surveiller)
- Fichier et structure : lignes ou cellules en double ou dans le désordre, mise en forme
  introuvable, texte partagé introuvable, valeur illisible dans une cellule numérique, étendue
  de feuille mal déclarée, fusions qui se chevauchent, tableaux Excel dont un titre de colonne
  ne correspond plus à la cellule d'en-tête, feuilles masquées ou très masquées, feuilles vides
  ou protégées, lignes masquées contenant des données, filtre actif, colonnes masquées, calcul
  en mode manuel, dates « système 1904 », macros, nombre excessif de mises en forme.
- Liens et noms : liaisons vers d'autres classeurs, noms définis cassés (#REF!), liens vers un
  disque local, règles de validation ou de mise en forme conditionnelle cassées.
- En-têtes : repérer la ligne de titres (première ligne assez large et surtout textuelle) ;
  colonnes sans titre, titres en double (sans tenir compte des accents ni de la casse), titres
  qui sont des nombres, espaces parasites.
- Types de données, colonne par colonne (le type de la colonne est celui de la majorité de
  ses cellules ; écarter les lignes de total et de notes) : nombres écrits comme du texte,
  séparateur ambigu (« 1.234 » ou « 1,234 » : jamais converti sans validation), nombres avec
  une unité (« 12 € »), texte dans une colonne de nombres, dates écrites comme du texte (ordre
  jour/mois décidé pour toute la colonne ; « à valider » si jour et mois sont inversables),
  nombres sans format de date dans une colonne de dates, dates improbables (bornes réglables),
  formats d'affichage différents dans une même colonne, même valeur écrite de plusieurs façons,
  espaces et caractères invisibles en trop, identifiants à garder en texte (codes postaux,
  codes INSEE, SIRET, numéros avec zéro initial : ne jamais les convertir en nombres).
- Formules : cellules en erreur (#DIV/0!, #N/A, #REF!…) avec une explication simple, formules
  contenant #REF!, formules qui citent une feuille inexistante, formules écrites comme du texte,
  valeur tapée à la main au milieu d'une colonne de formules, formule différente de ses voisines,
  totaux qui oublient les dernières lignes, références circulaires (recherche sautée et signalée
  au-delà de 40 000 formules).
- Données manquantes et doublons : cellule vide dans une colonne remplie à plus de 85 %
  (réglable, et désactivable pour les lignes volontairement incomplètes), lignes vides au
  milieu du tableau, lignes entièrement identiques.

RÈGLES DE CORRECTION
- « Sûre » seulement si une seule lecture est possible ; sinon « à valider ».
- Ne jamais déplacer une cellule, supprimer une ligne, ni fabriquer une formule à partir
  d'un texte.
- Ne toucher à une cellule que si elle a encore la valeur analysée.
- Réécrire seulement les parties modifiées du fichier ; recopier tout le reste à l'identique
  (mises en forme, graphiques, macros).
- Remplacer une liaison externe par la dernière valeur connue seulement « à valider ».
- Les formules en erreur ne se corrigent pas automatiquement : elles vont dans la liste
  « À faire dans Excel ».

GROS CLASSEURS
- Lire une grande feuille par morceaux et rendre la main au navigateur entre deux morceaux ;
  afficher la phase en cours et le temps écoulé ; listes longues affichées par paquets.

TESTS (avant de me livrer l'outil)
- Fabrique des classeurs FICTIFS qui contiennent chacun des problèmes ci-dessus, plus un
  classeur sain, et vérifie automatiquement : chaque problème est trouvé ; un classeur sain
  ne donne aucun constat ; après correction l'écart inexpliqué vaut 0 et aucune cellule n'est
  perdue ; le fichier corrigé se relit sans erreur ; un .xls ou un fichier piégé (DOCTYPE)
  est refusé avec un message clair ; une valeur de cellule contenant du HTML n'est jamais
  interprétée.
- Dis-moi ce qui a été testé et ce qui ne l'a pas été (en particulier : ouverture du fichier
  corrigé dans Excel).

LIVRAISON
- Le fichier HTML, une page d'aide courte (déposer, lire, choisir, appliquer, vérifier,
  faire le reste dans Excel, télécharger) et la liste des réglages modifiables en tête du
  fichier (seuils, années plausibles, taille maximale).
````

## Ensuite, avec un classeur réel

1. Ouvrir l'outil sur le poste et déposer **une copie** du classeur.
2. Traiter d'abord les problèmes **critiques**, puis ceux qui gênent un import : lignes masquées, filtre actif, lignes de total, liaisons externes, formules en erreur, dates « 1904 », nombres et dates écrits comme du texte.
3. Appliquer les corrections sûres, lire la deuxième vérification et le contrôle chiffré : **écart inexpliqué à 0**.
4. Faire dans Excel ce que liste l'étape 6, puis repasser le classeur dans l'outil jusqu'à ce qu'il ne reste rien de critique ni d'important pour l'import.
5. Reprendre la démarche de la skill, étape 7 : mise à plat, contrôle par rapport à la base, import.

À l'assistant en ligne, ne montrer que **les compteurs** (« 3 critiques, 12 importants, écart inexpliqué 0 ») ou le titre d'un problème, jamais la liste de l'étape 6 : elle contient des extraits du classeur.

## Prompt complémentaire : un classeur de test piégé

Utile pour essayer l'outil, ou le faire tester par un collègue, sans données réelles :

```text
Fabrique un classeur Excel .xlsx entièrement fictif pour tester un outil de diagnostic :
une feuille « Inventaire » (site, commune, équipement, date de contrôle, montant) de 200 lignes
avec, à des endroits connus et listés dans une feuille « Pièges » : 5 nombres écrits en texte,
2 montants avec « € », 3 dates en texte jj/mm/aaaa dont une inversable, une date en 1902,
une ligne de total, une ligne vide au milieu, 2 lignes en double, 3 lignes masquées,
un filtre actif, une formule #DIV/0!, une formule avec #REF!, une valeur tapée dans une
colonne de formules, un code postal avec zéro initial, des espaces en trop dans des noms
de communes et deux écritures d'une même commune. Ajoute une feuille masquée et un nom
défini cassé. Donne-moi la liste des pièges attendus.
```
