# Guide de reprise des données – [NOM DE LA BASE]

<!-- MODÈLE (construire-base-grist). L'assistant remplace tout ce qui est entre crochets, supprime les
     lignes sans objet et livre le guide comme un document que l'agent garde (type « Docs » s'il existe,
     sinon fichier Word ou Markdown). Les nombres de démonstration et les noms de fichiers viennent du
     modèle installé et de l'outil assemblé ; ne jamais y mettre de données réelles. -->

[date] · [auteur]

## En bref

Ce guide fait passer toutes les données de l'ancienne base « [ANCIEN NOM] » dans la nouvelle base, sur [le Grist de l'organisation]. Comptez environ [deux heures], sans compétence informatique particulière.

Le principe : un petit outil, ouvert dans votre navigateur, lit l'ancienne base et prépare un fichier CSV par table de la nouvelle base. Vous importez ensuite ces fichiers dans Grist, dans un ordre précis.

**À avoir sous la main**

- Un compte avec le rôle de **propriétaire** sur [le Grist de l'organisation].
- Le fichier du nouveau modèle : `[Modele_NOM_v2.grist]`.
- L'outil de conversion : `[Reprise_donnees_NOM.html]`.
- Un navigateur récent : Edge, Chrome ou Firefox.
- Un dossier personnel sur votre poste, non partagé, par exemple `Documents\Reprise [NOM]`.

**Règles de sécurité**

- L'outil fonctionne entièrement sur votre poste : il n'envoie rien sur Internet, à personne.
- L'ancienne base n'est jamais modifiée. Elle reste la sauvegarde jusqu'à la fin des contrôles.
- Les fichiers CSV contiennent des données personnelles. Gardez-les dans votre dossier personnel et supprimez-les à l'étape 6.
- Prévenez l'équipe : plus aucune saisie dans l'ancienne base entre l'étape 3 et la mise en service. Sinon, ces saisies seraient perdues.

## Étape 1 – Installer le nouveau modèle

Le modèle arrive avec des données fictives de démonstration, qui seront vidées à l'étape 2.

1. Ouvrez [le Grist de l'organisation] et placez-vous dans l'espace de travail du service.
2. Cliquez sur le bouton vert en haut à gauche (« Nouveau » ou « Ajouter »), puis sur **« Importer un document »**.
3. Choisissez le fichier `[Modele_NOM_v2.grist]`.
4. Renommez le document « [NOM DE LA BASE] » : clic sur son nom en haut de l'écran.
5. Vérifiez que le menu de gauche affiche les rubriques [rubriques principales] et que la page [page avec widget] montre [ce que montre le widget].

Si une page affiche un cadre vide ou un message sur le « Widget Creator », prévenez le service informatique : cette fonction doit être activée sur l'instance. Continuez quand même la reprise, elle n'en dépend pas.

## Étape 2 – Vider les données de démonstration

Les [N] tables du modèle doivent être vides avant l'import. On les vide toutes depuis la page « Données brutes », dans l'ordre ci-dessous.

**Pour vider une table**

1. En bas du menu de gauche, cliquez sur **« Données brutes »** : la liste des tables s'affiche avec leur nombre de lignes.
2. Cliquez sur le nom de la table : elle s'ouvre en grand.
3. Cliquez dans n'importe quelle cellule, puis faites **Ctrl + A** pour tout sélectionner.
4. Faites **Ctrl + Suppr** (ou clic droit, « Supprimer les lignes »).
5. Fermez la fenêtre : la table doit afficher **0 ligne**.

**Ordre à respecter** (les tables qui en citent d'autres d'abord : l'ordre inverse de l'import)

| Ordre | Table | Lignes de démonstration à supprimer |
| --- | --- | --- |
| 1 | [table d'événements] | [n] |
| … | … | … |
| [N] | [référentiel] | [n] |

Les tables « …_summary_… » se vident toutes seules.

## Étape 3 – Télécharger l'ancienne base et lancer l'outil de conversion

L'outil fait d'abord un essai à blanc : il lit tout, signale ce qui pose problème, et ne produit les fichiers qu'à votre demande.

**3.1 Télécharger l'ancienne base**

1. Ouvrez l'ancienne base « [ANCIEN NOM] » dans Grist.
2. Cliquez sur l'icône de partage en haut à droite, puis sur **« Télécharger le document »** (format `.grist`).
3. Enregistrez le fichier dans votre dossier personnel.

**3.2 Lancer l'outil**

1. Copiez `[Reprise_donnees_NOM.html]` dans le même dossier, puis double-cliquez dessus : il s'ouvre dans le navigateur.
2. Glissez le fichier `.grist` dans le cadre en pointillé (ou « Choisir un fichier »).
3. Le rapport s'affiche en quelques secondes.

**3.3 Lire le rapport et corriger**

| Niveau | Ce que cela veut dire | Que faire |
| --- | --- | --- |
| À corriger | Une information serait perdue ou incomplète | Corriger dans l'ancienne base, la retélécharger, relancer l'outil |
| À vérifier | La donnée passe, mais mérite un coup d'œil | Noter la référence, vérifier dans la nouvelle base après l'import (étape 6) |
| Pour information | Transformation automatique, rien à faire | Lire une fois |

Chaque point donne une référence : `[L-0042]` = [la fiche n°42 de l'ancienne base], `[S-0105]` = [la ligne n°105 de …]. Dans l'ancienne base, ce numéro est celui de la colonne de gauche.

Corrections les plus fréquentes : [liste tirée des catégories « À corriger » du moteur : participant introuvable, ligne sans date, fiche sans nom, même nom sur plusieurs fiches…].

Un rapport détaillé (`anomalies.csv`) peut être enregistré pour travailler les corrections. Il contient des noms : ne le transmettez pas.

**3.4 Enregistrer les fichiers**

Quand il ne reste plus de point « À corriger » (ou seulement ceux que vous acceptez), cliquez sur **« Tout enregistrer en une fois (.zip) »**. Dans votre dossier, clic droit sur le fichier `.zip`, puis **« Extraire tout »**. Vous obtenez [N] fichiers numérotés.

Notez le nombre de lignes de chaque fichier, affiché dans l'outil : il sert aux contrôles. N'ouvrez pas ces fichiers avec Excel avant l'import : Excel peut abîmer les accents, les dates et les zéros des numéros de téléphone.

## Étape 4 – Importer les fichiers dans l'ordre

**4.1 Procédure d'import (pour chaque fichier)**

1. Cliquez sur le bouton vert en haut à gauche, puis sur **« Importer depuis un fichier »**, et choisissez le fichier.
2. Dans la fenêtre d'import, partie **« Destination »** : choisissez la table indiquée en 4.3, jamais « Nouvelle table ».
3. Laissez **décochée** l'option « Mettre à jour les enregistrements existants ».
4. Vérifiez la correspondance des colonnes : chaque colonne de la table doit être reliée à la colonne du fichier qui porte le même nom. Si l'une affiche « Ignorer » alors que le fichier contient cette colonne, choisissez-la à la main. Les colonnes calculées par Grist ne sont pas proposées : c'est normal.
5. Cliquez sur **« Importer »**.
6. Contrôle immédiat : dans « Données brutes », le nombre de lignes de la table doit être celui affiché par l'outil.

Un fichier à 0 ligne ne s'importe pas : passez au suivant.

**4.2 Le réglage d'affichage provisoire** [à garder seulement si une table est reliée par un code de reprise]

[Les inscriptions…] désignent [la personne et la séance] par leur code de reprise (`[L-0042]`, `[S-0105]`). C'est le seul repère sûr : deux personnes peuvent porter le même nom. Or Grist relie une valeur importée à la ligne qui affiche la même chose. On affiche donc le code pendant l'import.

1. Dans « Données brutes », ouvrez la table de destination.
2. Clic droit sur l'en-tête de la colonne, puis **« Options de colonne »** : le panneau de droite s'ouvre.
3. Dans la partie « Type de colonne » (Référence), au champ **« Afficher la colonne »**, choisissez **« Code de reprise »**.

L'affichage normal sera remis à l'étape 6.

**4.3 Ordre des imports**

| Ordre | Fichier | Table de destination | Juste avant d'importer |
| --- | --- | --- | --- |
| 1 | [01_….csv] | [Table] | — |
| … | … | … | [colonne : afficher « Code de reprise »] |

L'ordre compte : une table doit être remplie avant celles qui la citent.

## Étape 5 – Contrôler après l'import

- [ ] **Les comptes** : dans « Données brutes », chaque table a le nombre de lignes affiché par l'outil.
- [ ] **Aucune cellule rouge** dans les colonnes qui renvoient à une autre table : [liste table → colonnes]. Une cellule rouge est une valeur que Grist n'a pas reliée.
- [ ] **Trois fiches au hasard** comparées avec l'ancienne base.
- [ ] **Les pages de synthèse** donnent des chiffres du bon ordre de grandeur.
- [ ] [**La carte** place les éléments sur les bonnes communes. S'il n'y a rien « à venir », elle montre d'elle-même une période passée et le dit. Une carte vide affiche la raison en haut : voir « En cas de problème ».]

## Étape 6 – Finir et mettre en service

**6.1 Remettre l'affichage normal** (même manipulation qu'en 4.2)

| Table | Colonne | Afficher à nouveau |
| --- | --- | --- |
| [Table] | [Colonne] | [colonne d'affichage d'origine] |

La colonne « Code de reprise » reste dans les tables, masquée des pages : ne la modifiez pas.

**6.2 Traiter les points « À vérifier »** : retrouver chaque fiche dans « Données brutes » (Ctrl + F, puis le code).

**6.3 Supprimer les fichiers intermédiaires** : les CSV, le `.zip`, `anomalies.csv` et le `.grist` téléchargé ; vider la corbeille. Garder l'outil HTML, il ne contient aucune donnée.

**6.4 Mettre en service**

- Donner les accès à l'équipe sur la nouvelle base ([profils]).
- Passer l'ancienne base en lecture seule et la garder [3 mois] comme référence, puis l'archiver ou la supprimer selon les règles du service.
- Annoncer la date à partir de laquelle on saisit uniquement dans la nouvelle base.

## En cas de problème

Une table mal importée se rattrape toujours : on la vide (étape 2) et on réimporte son fichier. Si elle est citée par d'autres tables déjà importées, videz et réimportez aussi celles-ci, dans l'ordre.

| Ce que vous voyez | Cause probable | Solution |
| --- | --- | --- |
| Cellules rouges dans une colonne reliée par code | Le réglage 4.2 n'était pas fait | Vider la table, faire le réglage, réimporter |
| Cellules rouges dans une autre colonne de référence | Une table citée n'était pas encore importée, ou incomplètement | Vérifier les comptes, réimporter dans l'ordre |
| Nombre de lignes double de l'attendu | Fichier importé deux fois | Vider la table, réimporter une seule fois |
| Une colonne vide après l'import | Correspondance restée sur « Ignorer » | Vider, réimporter en choisissant la colonne |
| Accents abîmés, zéros des téléphones disparus | Fichier ouvert et enregistré dans Excel | Reprendre le fichier d'origine (ré-extraire le .zip) |
| « n'est pas un document Grist lisible » | Mauvais fichier ou téléchargement incomplet | Retélécharger l'ancienne base au format .grist |
| « table(s) introuvable(s) » | Le fichier choisi n'est pas l'ancienne base | Choisir le fichier téléchargé en 3.1 |
| L'outil reste sur « Préparation de l'outil » | Navigateur trop ancien | Edge, Chrome ou Firefox à jour |
| [Carte : liste des communes avec « La carte ne peut pas s'afficher sur ce poste »] | [Bibliothèque de carte bloquée par le réseau (cdnjs.cloudflare.com)] | [Demander au service informatique de l'autoriser ou d'héberger Leaflet sur le serveur Grist] |
| [Carte : fond gris, « Fond de carte indisponible »] | [data.geopf.fr et openstreetmap.org bloqués] | [Même demande ; les lieux restent cliquables] |
| [Carte : « … n'ont pas de position »] | [Communes sans latitude ni longitude, salles sans commune] | [Les renseigner dans Paramètres > Communes ; l'outil les signale dans « À vérifier »] |
| [Carte : « Colonnes non visibles dans ce widget »] | [Colonnes masquées dans le widget] | [Onglet Widget, « Colonnes visibles » : remettre les colonnes citées] |
| Une page de la base reste blanche | Widget Creator non activé, ou accès du widget insuffisant | Prévenir le service informatique |

Si un message ne figure pas ici, notez-le mot pour mot avec le numéro de l'étape, sans recopier de noms de personnes.

## Annexe – Ce que devient chaque donnée de l'ancienne base

| Ancienne base | Nouvelle base | Ce que fait l'outil |
| --- | --- | --- |
| [table ou colonnes] | [table] | [recopie, éclatement en lignes, recalcul, non reprise…] |
