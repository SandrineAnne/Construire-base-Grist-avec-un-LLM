# Guide d'import des données existantes – [NOM DE LA BASE]

<!-- MODÈLE (construire-base-grist). Pour reprendre des TABLEURS existants (Excel, CSV) dans la base installée.
     Pour une ancienne base Grist de structure différente, utiliser guide-reprise-modele.md.
     L'assistant remplace tout ce qui est entre crochets, supprime les lignes sans objet et livre le guide comme un
     document que l'agent garde. Ne jamais y mettre de données réelles : les exemples sont inventés. -->

[date] · [auteur]

## En bref

Ce guide fait entrer vos fichiers existants dans la nouvelle base « [NOM] », sur [le Grist de l'organisation]. Comptez [une demi-journée] pour la première fois, puis quelques minutes par fichier.

Vos fichiers ne sont sans doute pas parfaits, et c'est normal : dates écrites de plusieurs façons, mêmes noms orthographiés autrement, lignes en double, cases remplies à la main. **Ce n'est pas à vous de tout nettoyer avant de commencer.** Un contrôle, fait sur votre poste, corrige seul ce qui est sûr, et vous pose une question par valeur douteuse, pas une par ligne.

**À avoir sous la main**

- Un compte **propriétaire** (ou éditeur) sur [le Grist de l'organisation].
- Le modèle installé, téléchargé : `[Modele_NOM.grist]` (menu de partage > Télécharger).
- Le dossier `construire-base-grist` avec son **assistant de reprise** (`lanceurs/assistant-donnees`, à double-cliquer).
- Python 3 sur le poste (sinon, demandez-le au service informatique : [contact]).
- Un dossier personnel, non partagé, par exemple `Documents\Import [NOM]`.

**Règles de sécurité**

- Tout se passe sur votre poste ; rien n'est envoyé ailleurs. Les fichiers d'origine ne sont jamais modifiés.
- Le rapport du contrôle (`rapport.md`) ne contient aucune donnée : vous pouvez le montrer à l'assistant IA pour qu'il vous aide. Les autres fichiers (`a_corriger.csv`, `correspondances.csv`, les CSV prêts) contiennent vos données : gardez-les dans votre dossier personnel, ne les envoyez à personne, supprimez-les à la fin.
- [Données sensibles : si les fichiers contiennent des informations de santé, sociales ou sur des mineurs, parlez-en au délégué à la protection des données avant l'ouverture de la base à tous.]

## Étape 1 – Préparer un fichier par table

1. Lancez l'assistant de reprise, choix **4** : glissez le modèle `.grist`. Il crée un fichier vide par table (`modele_[Table].csv`) et `LISEZMOI-import.md`, qui dit pour chaque colonne ce qu'il faut y mettre.
2. Pour chaque table, recopiez vos colonnes dans le fichier vide, **en gardant les en-têtes du modèle**. Une ligne par enregistrement ; pas de cellules fusionnées, pas de ligne de titre, pas de total.
3. Enregistrez chaque fichier sous le nom de sa table, au format CSV : `[Sites].csv`, `[Equipements].csv`… dans un même dossier.

> **Vos fichiers ont une forme particulière ?** Un planning en grille (personnes × jours) : choix **2** puis **3** de l'assistant. Beaucoup de petits fichiers, ou des dossiers entiers de tableurs : utilisez plutôt **« Importer un fichier Excel »** ou **« Importer un dossier entier »** du guichet de la base, qui fait ces contrôles lui-même.

## Étape 2 – Contrôler et remettre en forme

1. Assistant de reprise, choix **7** : glissez le modèle `.grist`, puis le dossier de vos CSV.
2. L'assistant affiche un résumé, sans aucune donnée :
   - **Corrigé automatiquement** : dates remises au format, nombres (« 1 234,50 € » devient 1234.5), oui/non, valeurs de liste et noms réécrits exactement comme dans la base, accents abîmés réparés, espaces invisibles retirés, lignes identiques retirées. Rien à faire.
   - **Points à décider** : ce que l'ordinateur ne peut pas trancher seul.
3. Ouvrez `import_pret\rapport.md` : pour chaque point, la table, la colonne, les numéros de ligne et **quoi faire**.

## Étape 3 – Décider, une valeur à la fois

Deux sortes de points :

**Une valeur inconnue** (une catégorie qui n'est pas dans la liste, un nom de site qui n'existe pas) : ouvrez `import_pret\correspondances.csv`. Une ligne par valeur, avec le nombre de lignes concernées et une **proposition**.

| valeur trouvée | nombre de lignes | proposition | valeur retenue |
| --- | --- | --- | --- |
| extincteur | 12 | Extincteurs | *Extincteurs* |
| Gymnase Nord | 3 | | *Gymnase Est* |
| à voir | 5 | | *(laisser vide)* |

- La proposition est juste : recopiez-la dans « valeur retenue ».
- Elle est fausse, ou absente : écrivez la bonne valeur, exactement comme dans la base.
- Vous ne savez pas : laissez vide. La ligne passera telle quelle, en rouge dans Grist, et vous la reprendrez plus tard.
- C'est un vrai cas nouveau (une catégorie qui manque) : demandez au gestionnaire de l'ajouter à la liste de la base, puis relancez.

**Un problème dans une ligne** (date impossible comme le 31/02, nombre avec du texte, même équipement saisi deux fois avec des détails différents) : corrigez **dans votre fichier d'origine**, à la ligne indiquée. Le détail des valeurs est dans `import_pret\a_corriger.csv`.

Puis relancez le choix **7** : vos décisions sont reprises, seuls les points nouveaux restent. Recommencez jusqu'à **« Prêt à importer »**. [Qui décide en cas de doute : le référent métier, [nom de la fonction].]

> **Pas besoin d'arriver à zéro.** Si quelques points restent sans réponse, vous pouvez importer quand même : ces valeurs seront en rouge dans Grist, faciles à retrouver et à corriger une par une. Ce qui compte, c'est de n'en laisser aucune par inattention.

## Étape 4 – Vider la démonstration, puis importer dans l'ordre

1. Dans Grist, ouvrez la base ; travaillez si possible d'abord dans une **copie** (Dupliquer le document) pour un essai.
2. Supprimez les lignes de démonstration, en commençant par les tables qui font référence aux autres : [ordre].
3. Importez **les fichiers du dossier `import_pret`** (pas vos fichiers d'origine), dans l'ordre du rapport : [Table 1 → Table 2 → …].
   Pour chacun : Ajouter nouveau > Importer depuis un fichier > le fichier > **destination : la table existante** ; « Mettre à jour les enregistrements existants » décoché ; vérifiez que chaque colonne va dans la bonne colonne ; Importer.

## Étape 5 – Contrôler

- Le nombre de lignes de chaque table est celui de la colonne « Lignes prêtes » du rapport.
- Aucune cellule rouge dans les colonnes de référence, sauf celles que vous avez choisi de laisser (étape 3).
- Trois lignes prises au hasard, comparées avec le fichier d'origine.
- Les chiffres de l'accueil et du tableau de bord ont l'ordre de grandeur attendu.

Puis supprimez le dossier `import_pret` et les CSV de travail : ils contiennent vos données.

## En cas de problème

| Ce que vous voyez | Cause probable | Solution |
| --- | --- | --- |
| « Python 3 est introuvable » | Python n'est pas installé | Demander son installation au service informatique |
| « Table inconnue pour … » ou « Ignoré : … » | Le fichier ne porte pas le nom d'une table | Renommer le fichier comme la table (`Sites.csv`) |
| « colonne inconnue » dans le rapport | En-tête différent du modèle | Renommer l'en-tête comme dans `LISEZMOI-import.md`, sinon la colonne est laissée de côté |
| Beaucoup de « date illisible » | Dates écrites en texte (« printemps 2024 », « ? ») | Mettre une date JJ/MM/AAAA, ou laisser vide si elle est inconnue |
| « libellé en double » | Deux sites (ou personnes…) portent le même nom | Les distinguer dans le fichier (ajouter la commune, un numéro), sinon les références seraient ambiguës |
| « doublon de clé » | La même chose saisie deux fois avec des détails différents | Garder la bonne ligne dans le fichier d'origine |
| Accents abîmés ou zéros disparus (01 23… devient 123…) | CSV ouvert puis enregistré dans Excel | Reprendre le CSV produit par l'assistant, sans l'enregistrer dans Excel |
| Cellules rouges après l'import | Table de référence importée après, ou valeur laissée sans réponse | Vérifier l'ordre ; corriger la valeur dans Grist ou dans `correspondances.csv` et réimporter |
| Nombre de lignes double de l'attendu | Fichier importé deux fois | Vider la table et réimporter une seule fois |

## Annexe – Ce que le contrôle corrige seul

| Dans vos fichiers | Dans la base |
| --- | --- |
| 12/03/24, 12-03-2024, 12 mars 2024, 2024-03-12, numéro de série Excel | 2024-03-12 |
| 1 234,50 € · 1.234,50 · 1234,5 | 1234.5 |
| Oui, x, O, 1, vrai / Non, 0, faux | vrai / faux |
| « extincteurs », « EXTINCTEURS » | Extincteurs (valeur exacte de la liste) |
| « college les tilleuls », « Collège  Les Tilleuls » | Collège Les Tilleuls (nom exact du site) |
| CollÃ¨ge, espaces insécables ou invisibles | Collège, espaces normaux |
| Deux lignes identiques | Une seule |
