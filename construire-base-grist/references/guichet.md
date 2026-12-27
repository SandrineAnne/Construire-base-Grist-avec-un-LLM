# Le guichet : une seule page d'entrée pour faire adopter la base

Une base bien construite compte vite quinze ou vingt pages. Pour un utilisateur occasionnel, c'est un labyrinthe : il ne sait pas dans quelle table saisir, il recrée ce qui existe déjà, il abandonne. Le **guichet** est une page unique qui propose des actions dans les mots du métier (« ajouter un équipement », « enregistrer un contrôle », « signaler une anomalie »). Chaque action ouvre un court formulaire qui **écrit directement dans les vraies tables**. Les autres pages restent là, rangées sous « Pour aller plus loin ».

Modèle prêt à adapter : `assets/widgets-modeles/guichet.html` (on ne modifie que son bloc `CONFIG`). Il fait tout ce que décrit cette fiche : consulter, saisir, suivre, importer un tableur, accueillir un nouvel arrivant. Tests : `tests/test_guichet.py` (Grist simulé, trois navigateurs) et `tests/test_guichet_grist_reel.py` (vrai Grist de test).

## Pourquoi pas une table « surcouche »
L'idée revient souvent : « une seule table où l'on saisit tout ». Elle ne tient pas :
| Table surcouche | Guichet (widget) |
|---|---|
| une copie des données, qu'il faut recopier dans les vraies tables (formules ou script) : deux versions qui divergent | aucune copie : la ligne est créée dans la vraie table |
| des colonnes pour tous les cas, presque toutes vides | un formulaire par action, avec seulement ses champs |
| les liens (site, équipement) et les listes de choix sont à refaire | les listes viennent des tables de référence |
| aucun contrôle des doublons au moment de la saisie | doublon refusé ou signalé avant d'écrire |
| une correction faite dans la vraie table n'y remonte pas | ce qu'on voit est la base elle-même |

## Voir des guichets complets
Neuf des onze bases de `assets/bases-types/` ont le leur, réglé pour un métier : partir du plus proche (`bases-types.md`).

## Quand le faire
**Justifié**, il passe en premier et reçoit le plus de soin :
- une même personne fait au moins trois gestes différents ;
- ou elle vient rarement : elle a oublié où sont les choses ;
- ou d'autres services viendront signaler, demander, déposer.

**Inutile** si la base ne sert qu'à un geste : la première page est alors l'écran de ce geste. Un guichet ajouterait un clic.

Signes dans la conversation : « c'est compliqué », « je ne sais pas où saisir », « et les collègues du terrain ? ».

## Recueillir le besoin (une question à la fois, avec une proposition par défaut)
1. **Les actions**, dans les mots de l'utilisateur. *Défaut : une action par objet (« ajouter un site ») et par événement ou alerte du modèle (« enregistrer un contrôle », « signaler une anomalie »), plus les tâches qui demandent aujourd'hui d'ouvrir plusieurs tables (« préparer une commission »).*
2. **Qui s'en servira, maintenant et plus tard** (ex. deux chargés de suivi aujourd'hui, les techniciens des sites demain). La réponse décide des droits (plus bas).
3. **Ce qui doit se créer tout seul** quand on enregistre (ex. les échéances calculées depuis un référentiel quand on ajoute un équipement).
4. **Ce que devient un signalement** : qui le traite, et l'auteur voit-il la suite donnée ?
5. **Les pages peu utilisées**, à ranger sous « Pour aller plus loin ».
6. **Qui gère les comptes** des utilisateurs.
Consigner les réponses dans une fiche de besoin, avec deux dessins : le parcours (action → tables écrites) et le schéma de la base (tables et liens). Ces dessins servent ensuite à celui qui maintiendra la base.

## Construire à partir du modèle
`CONFIG` contient la liste des `actions` et les textes de l'accueil. Le `type` d'une action dit ce qu'elle fait :
| `type` | Ce que fait l'action | À déclarer |
|---|---|---|
| absent | **ajouter** une ligne par un court formulaire | `table`, `champs`, `cle` (ci-dessous) |
| `voir` | **consulter** un objet et tout ce qui s'y rattache | `table`, `chercher`, `parcourir`, `fiche` (colonnes de la fiche d'identité), `rubriques` (table liée, colonne de lien, colonnes montrées, ce qui mérite une alerte, actions proposées) |
| `suivre` | **faire avancer** des lignes existantes | `table`, `statut` (colonne, valeurs, valeurs qui terminent le suivi), `suite`, `dateClos`, `par` (filtre) |
| `importer` | **reprendre un tableur** | `cibles` (les actions « ajouter » qu'un fichier peut alimenter), `memoire` (table où la correspondance est retenue) |
Chaque action a aussi : `icone`, `libelle`, `aide` (une ligne sur la tuile), `intro` (une phrase une fois l'action ouverte), `mots` (pour la recherche). Les textes de l'accueil : `groupes` (tuiles rangées par intention), `debut` (situations du métier → action, lexique), `chiffres` (chacun ouvre l'action qui le fait baisser), `tableur` (« Je faisais ça dans mon tableur »).

Une action qui **ajoute** déclare :
- `table` et `champs` (texte, texte long, date, nombre, choix, liste tirée d'une table, fichier) ; `oblig`, `def: 'aujourdhui'`, `filtre` (ex. les équipements du site choisi), `garder` (la valeur reste pour la saisie suivante) ;
- `fixes` (ex. Statut « Ouverte ») et `deduire` (ex. la famille recopiée depuis l'équipement choisi) ;
- `cle` : les colonnes qui, ensemble, désignent **la même chose** pour le métier. Exemples : équipement = site + repère ; contrôle = site + famille + date ; anomalie = site + équipement + texte ; commission = site + date. C'est le choix le plus important : le valider avec l'utilisateur ;
- `proche` (même chose à quelques jours près) et `semblable` (texte très ressemblant) : une **confirmation** est demandée, jamais un refus ;
- pour l'import : `unite` (ce qu'est une ligne : « un équipement »), `syn` sur chaque champ (les autres titres que cette colonne porte dans les tableurs du service) et `reste` (colonne de commentaire qui reçoit les colonnes du tableur sans équivalent).
- un champ `nombre` accepte « 1 234,50 € » et écrit un vrai nombre ; `unite: '€'` à l'affichage. Une saisie illisible est expliquée et bloque l'enregistrement.

**Plusieurs actions `voir`**, une par table (un organisme, un contact, un projet) : le guichet retient l'objet en cours de chacune, et tout nom qui a sa fiche devient cliquable dans les autres. C'est ce qui fait la fiche à 360° d'un CRM. Pour un lien sur une colonne de `fiche` ou de `rubriques`, y déclarer `table` ; la première colonne d'une rubrique ouvre la fiche de la ligne si sa table a une action `voir`.

**`discrete: true`** sur une action : elle ne figure pas sur l'accueil, mais reste proposée depuis une fiche. Utile quand un écran du menu fait déjà le même geste : le guichet reste court, rien ne se perd.

Les colonnes absentes de la base sont ignorées et signalées en bas de page : le modèle fonctionne sur une base qui n'a pas toutes les colonnes de l'exemple.

Pour aller plus loin que le modèle :
- **Plusieurs lignes d'un coup** (un équipement et ses échéances) : une seule liste d'actions `applyUserActions`, donc un seul Ctrl+Z. Pour qu'une ligne en désigne une autre créée dans le même envoi, donner des identifiants explicites (`['AddRecord', 'Equipements', 501, {...}]`, à partir du plus grand identifiant relu + 1) ; si un collègue a pris cet identifiant entre-temps, Grist refuse tout l'envoi : relire, recalculer, réessayer une fois.
- **Pièces jointes** : déposer le fichier puis écrire `['L', id]` dans la colonne (fonction `deposer` du modèle). Le dépôt se fait sur le serveur Grist lui-même, avec un jeton qui n'est **pas** en lecture seule et l'en-tête `X-Requested-With: XMLHttpRequest`, exigé par Grist (sans lui : « Failed to fetch » ou refus). Un fichier déposé dont l'enregistrement échoue reste orphelin ; Grist retire plus tard les pièces jointes inutilisées.
- **Un autre outil écrit dans les mêmes tables** (application de saisie sur téléphone, import de relevés) : le guichet doit calculer les clés **exactement** comme lui. Réutiliser son code (le même fichier inséré au moment de construire le widget) plutôt que de le réécrire.
- **Analyser un rapport dans le guichet** : reprendre le moteur de `analyseur-pdf.html` tel quel (même code pour les deux pages), et ses règles de relance sans doublon (`widgets.md`).

## Tout se termine au guichet
Règle : **une action commencée au guichet s'y termine**. Un message du type « ce fichier s'importe dans la page X du menu » est une impasse : l'utilisateur croit avoir importé, rien n'est écrit, et il repart vers son tableur. Leçon du cas réel : le guichet reconnaissait un format de fichier, puis renvoyait vers la page d'import d'origine ; l'utilisatrice a demandé « il se passe quoi ? ».
- Le modèle offre lui-même : consulter (`voir`), saisir, suivre (`suivre`), importer un fichier (`importer`) ou tout un dossier (`dossier`), imprimer une fiche. Le site sur lequel on travaille est gardé d'une action à l'autre.
- Quand une page de la base sait déjà faire le travail (import d'un format très particulier, fiche à imprimer), **l'afficher dans le guichet** plutôt que d'y renvoyer ou de recopier son code : `assets/pages-integrees/pont.html` remplace `grist-plugin-api.js` dans la page, et `assets/pages-integrees/hote.js` l'affiche dans un cadre du guichet. Le cadre n'a pas accès à Grist : ses appels passent par des messages que le guichet n'accepte que de ce cadre, pour trois appels seulement (lire une table, écrire, jeton de pièce jointe). Une seule source de code, deux endroits où elle sert. Test : `tests/test_pages_integrees.py`.
- Le cadre vit **hors de la zone que le guichet réécrit** à chaque affichage (un cadre réécrit se recharge et perd la saisie) ; il est fermé au retour, au changement d'action ou de site.
- Ce que le guichet doit offrir pour qu'on n'ait pas à en sortir : créer, **mais aussi suivre** (lever une anomalie, noter la date d'un contrôle), importer, imprimer. Relire chaque chiffre affiché à l'accueil : l'action qu'il ouvre doit permettre de le faire baisser.
- **Consulter aussi** : une action « Voir… » (un site, un équipement) affiche la fiche d'identité de l'objet et tout ce qui s'y rattache, avec dans chaque rubrique le bouton de l'action utile. C'est ce que l'utilisateur faisait en ouvrant « le classeur du site » : s'il ne le retrouve pas au guichet, il rouvre son tableur.
- Le menu de gauche reste là pour les tableaux complets ; aucune saisie ni consultation courante ne doit l'exiger.
- À tester, pour **chaque type de fichier** que les utilisateurs possèdent : déposé au guichet, il aboutit à des lignes écrites (ou à « rien à écrire » la seconde fois), jamais à une consigne d'aller ailleurs. Demander tôt un exemplaire de chaque fichier réel (l'assistant ne les lit pas : ce sont les scripts et les widgets, sur le poste, qui les lisent).

## Tout ce qui s'affiche s'ouvre
Leçon d'un cas réel : l'accueil d'un guichet affichait « 723 prestations en retard » et la liste des sites concernés, mais rien ne s'ouvrait ; l'utilisatrice a demandé des « liaisons, pour que les anomalies puissent être ouvertes ». Les liens existaient dans les données (colonnes Référence) : il manquait de pouvoir cliquer.
- **Chaque objet affiché est un bouton qui ouvre sa fiche** : une anomalie, une prestation, une visite, un équipement, un contrat, une pénalité… La fiche montre ce qui s'y rattache (d'où vient l'anomalie : site, équipement, rapport et son PDF), cliquable à son tour, et le bouton de l'action utile (lever, saisir la visite, décider).
- **Chaque chiffre de l'accueil se déplie** site par site, puis ligne par ligne, avec sur la ligne même l'action qui fait baisser le chiffre (« Saisir la visite » : une visite faite mais pas notée est la cause la plus fréquente d'un retard affiché).
- **Une pile garde les écrans traversés** : « ← Revenir à … » (le libellé dit où) et Échap remontent d'un cran ; « Retour au guichet » vide la pile. L'état de l'accueil (chiffre ouvert, détail déplié) est gardé au retour. Pas de second bouton « Revenir au guichet » à côté de « Retour au guichet ».
- **Les petites décisions se prennent dans la fiche**, en une écriture : statut et suite donnée d'une anomalie, décision et motif d'une pénalité. Une saisie non enregistrée empêche d'ouvrir une autre fiche (message), pour ne rien perdre.
- **Pièces jointes** (photo, PDF) : lues par le widget avec un jeton de lecture, la photo affichée et agrandie dans le guichet, le PDF téléchargé (`widgets.md` : le cadre n'ouvre pas toujours de nouvel onglet).
- Tests, dans les trois moteurs : ouvrir une anomalie depuis le détail d'un chiffre, passer à sa visite, revenir, la lever, revenir à l'accueil (état gardé) ; trois Échap de suite remontent trois fiches ; une photo s'affiche (adresse `blob:` et largeur non nulle) ; un PDF se télécharge.

## Importer n'importe quel tableur au guichet
Les collègues n'abandonnent leurs tableurs que si leur contenu entre sans ressaisie : c'est la promesse à tenir en premier. L'action `importer` du modèle la tient sans rien installer :
- **Ce qu'elle lit**, sur le poste : un fichier Excel `.xlsx` (lecteur inclus dans le widget, aucune bibliothèque extérieure), un fichier CSV (y compris enregistré par Excel en français), ou des **cellules copiées-collées** depuis n'importe quel tableur. Un ancien `.xls` ou un `.ods` est refusé avec la marche à suivre (enregistrer en `.xlsx`, ou copier-coller).
- **Ce qu'elle retrouve seule** : la ligne des titres (même sous un titre de tableau), la nature des lignes (un équipement, un contrôle…) et la destination de chaque colonne, d'après `syn`. Tout reste modifiable.
- **Un classeur à plusieurs onglets** (un par site, par famille…) : les feuilles qui portent les mêmes titres s'importent d'un coup ; le nom de l'onglet peut donner une information (« le nom de la feuille » pour la famille ou le site).
- **Un fichier par site** : « la même valeur pour toutes les lignes » remplace la colonne absente.
- **Un nom écrit autrement** est reconnu (casse, accents, ponctuation) ; un nom inconnu se rattache à la main, et ce rattachement est **appris** si la table a une colonne d'autres noms (`CONFIG.alias`).
- **Aperçu avant d'écrire**, puis une seule écriture (un seul Ctrl+Z), revérifiée après coup comme une saisie.
Pour qu'elle reconnaisse les fichiers du service : relever leurs **vrais titres de colonnes** (`scripts/analyser_tableurs.py`, sur le poste, sans que l'assistant lise les données) et les porter dans `syn`. Pour retenir les correspondances, ajouter au schéma une table `Modeles_import` (colonnes texte `Titres`, `Cible`, `Correspondance`) ; pour apprendre les rattachements, une colonne texte `Autres_noms` dans la table des objets. Sans elles, l'import fonctionne, sans mémoire.
Limite : l'assistant importe des **tableaux** (une ligne par chose). Un classeur en forme de fiche (cases dispersées, blocs) demande un import dédié, à afficher dans le guichet (page intégrée).

Les règles qu'elle applique, à reprendre pour tout import écrit à la main. Une action « Importer un fichier » unique, qui trie elle-même :
| Fichier déposé | Traitement |
|---|---|
| format déjà connu (export d'une appli, fiches d'un modèle précis) | l'import dédié, sur place (page intégrée si elle existe) |
| tout autre tableau | un assistant en cinq temps : ligne des titres trouvée ; nature d'une ligne devinée et modifiable ; correspondance des colonnes proposée d'après des synonymes et corrigeable ; lignes sans site (ou sans objet de rattachement) à choisir ; aperçu, puis une seule écriture |
Règles de l'assistant : une colonne sans équivalent part **en commentaire** (rien n'est perdu) ; une valeur déjà saisie dans la base n'est **jamais remplacée**, seules les cases vides sont complétées ; même ligne deux fois dans le fichier : réunie ; fichier réimporté : « rien à écrire » ; un libellé rattaché à la main est **appris** ; la correspondance est **retenue** dans une table (titres des colonnes comme repère) et le même modèle de fichier est reconnu la fois suivante, avec un bouton pour l'oublier ; chaque import laisse une ligne d'historique. Une valeur qui ne rentre pas dans le type (« 3 (dont 1 levée) » pour un nombre) : le nombre est lu, le texte gardé en commentaire.
Pièges rencontrés : un motif trop large qui range une prestation dans une autre (« alarmes intrusion » prise pour l'alarme incendie) : mettre les motifs précis avant les généraux et tester la liste réelle des libellés ; une fiche d'inventaire prise pour un tableau de suivi parce qu'une ligne de données cite un mot connu : exiger au moins deux titres reconnus sur la ligne des titres.

- **Les images d'un classeur** (photos posées dans un inventaire) se lisent aussi dans le navigateur : images flottantes (`xl/drawings/…`, ancre `from` = colonne et ligne, à partir de 0) et images « dans la cellule » d'Excel 365 (cellule `vm="n"`, puis `xl/metadata.xml`, `xl/richData/…`). Rattacher chaque image à la ligne du bloc où elle est posée (la dernière ligne remplie au-dessus), dans la colonne « PHOTO » seulement ; une image au-dessus du tableau (logo) ou à côté d'une ligne sans clé n'est pas reprise.
- **Déposer des photos au guichet** : les réduire sur le poste au-delà de quelques centaines de ko (`createImageBitmap`, canevas, 1 280 px, JPEG), les déposer juste avant l'écriture et ne mettre leurs numéros de pièce jointe dans l'action qu'après dépôt (marqueurs remplacés), pour garder **une seule écriture** ; ne pas redéposer une photo de même nom déjà jointe ; annoncer le poids avant l'envoi.

## Importer un dossier entier
Le cas le plus défavorable, et le plus fréquent : des années de tableurs rangés sur un lecteur partagé, sur de nombreux niveaux de sous-dossiers, avec des copies, des anciennes versions, des fichiers protégés, des PDF au milieu. Importer fichier par fichier ne sera jamais fait jusqu'au bout. L'action `dossier` du modèle reprend tout d'un coup, **sans installer d'outil ni brancher un assistant sur le répertoire** : le navigateur lit le dossier sur le poste, le widget écrit dans Grist.
- **Lecture** : on choisit un dossier, tous ses sous-dossiers sont lus. Les fichiers de travail (`~$…`, `Thumbs.db`) sont ignorés ; ce qui n'est pas un tableur est seulement compté ; `.xls`, `.xlsb`, `.ods` sont listés avec la marche à suivre ; un fichier protégé, abîmé ou vide est signalé sans arrêter la lecture.
- **Bilan avant toute écriture** : chaque fichier est classé (prêt, à vérifier, forme inconnue, déjà dans la base, copie identique…), avec la raison. Une case par sous-dossier permet d'en laisser de côté (archives, brouillons).
- **« Prêt » veut dire sûr**, et rien d'autre n'est écrit sans la personne : le modèle du fichier a déjà été validé à la main (table des correspondances) ou tous ses titres sont exactement ceux attendus ; tous les noms cités existent dans la base (aucun objet n'est créé pour rattacher une ligne) ; l'action visée a une clé.
- **Le reste se traite au même endroit** : « Vérifier et importer » ouvre le fichier dans l'import habituel, puis ramène au bilan. Ce qui vient d'être appris (correspondance des colonnes, nom rattaché) débloque les autres fichiers de même forme : on en traite un, les suivants deviennent « prêts ».
- **Un fichier par site** : « le nom du fichier » peut tenir lieu de colonne (comme « le nom de la feuille »), et cette consigne est retenue avec le modèle.
- **Copies et versions** : deux fichiers de même contenu ne sont importés qu'une fois (empreinte du contenu). Les fichiers sont traités du plus récent au plus ancien : une valeur écrite n'étant jamais remplacée, la version la plus récente a le dernier mot.
- **On peut repasser le même dossier** autant de fois qu'on veut : les clés font qu'un fichier déjà entré n'écrit rien. La lecture et l'import s'arrêtent et se reprennent.
- **Journal** (facultatif, table `Imports` : `Date_import`, `Fichier`, `Dossier`, `Empreinte`, `Bilan`, `Verifie` en case à cocher) : une ligne par fichier importé. Un fichier vérifié à la main (importé depuis le bilan, ou marqué « C'est vérifié ») n'est plus proposé ; supprimer sa ligne le fait revenir.
Conseils à donner aux utilisateurs : télécharger une sauvegarde avant le premier import ; commencer par un seul sous-dossier ; le navigateur demande de confirmer « importer N fichiers » (c'est la lecture, rien n'est envoyé). Ce qui reste hors de portée : les anciens `.xls`, les fichiers protégés, et les classeurs en forme de fiche (import dédié).
Avant de proposer cette action, demander **des captures d'écran de l'arborescence** (noms de dossiers seulement, sans données) : elles disent combien de niveaux, quelles familles de fichiers, quelles archives écarter.
À tester (`tests/test_guichet.py`, `test_importer_un_dossier_entier`) : deux versions d'un même tableau, une copie rangée ailleurs, un classeur dont une seule feuille est sûre, une forme inconnue traitée une fois puis reconnue, un fichier par site, un nom inconnu (rien n'est écrit), le même dossier deux fois, un double clic.

## Imprimer sans rester bloqué
Leçon du cas réel : sur l'instance des utilisateurs, « Imprimer » ne faisait rien. Selon la version de Grist, le cadre isolé d'un widget n'autorise pas la fenêtre d'impression (attribut `sandbox` sans `allow-modals`) : `window.print()` est alors **ignoré sans erreur**, et un `try/catch` ne voit rien.
- Le modèle écoute `beforeprint` : sans cet événement une seconde et demie après l'appel, il propose **« Télécharger la fiche à imprimer »** (un fichier autonome, sans bouton ni lien avec Grist, qui lance l'impression à l'ouverture).
- Ne jamais conseiller « le menu du navigateur » ni Ctrl+P : ils impriment toute la page Grist, pas la fiche.
- Avant d'imprimer, déplier ce qui est replié (`<details>`), et garder les couleurs des pastilles (`print-color-adjust: exact`) : sinon une rubrique manque et un texte blanc sur fond coloré devient illisible.
- À vérifier **dans l'instance cible**, pas seulement en test : un Grist plus récent peut imprimer là où celui des utilisateurs ne le fait pas.

## Les deux vérifications contre les doublons
Grist n'a pas de contrainte d'unicité, un widget peut avoir une image un peu ancienne des données, et deux personnes peuvent enregistrer la même chose à la même seconde. D'où deux vérifications :
| Quand | Ce qui est fait | Résultat |
|---|---|---|
| **avant d'écrire** (et à chaque frappe) | relecture de la base (`fetchTable`), comparaison sur une clé simplifiée : sans accents, majuscules, espaces ni ponctuation (« P 12 », « p-12 » et « P12 » sont égaux) | doublon exact : refusé, rien n'est écrit ; cas proche : case « j'ai vérifié » à cocher |
| **juste après avoir écrit** | nouvelle relecture : une ligne **plus ancienne** porte-t-elle la même clé que celle qu'on vient de créer ? | si oui, on y verse les valeurs qui lui manquent, on retire **notre** ligne et on le dit (« les deux fiches ont été réunies ») |
Règles qui rendent la seconde vérification sûre : **la plus ancienne reste** ; chacun ne retire **que la ligne qu'il vient de créer** (deux pages ne peuvent pas se supprimer mutuellement) ; on ne remplace jamais une valeur existante, on complète seulement ; si des lignes liées ont été créées dans le même envoi, on les rattache à la ligne qui reste avant de retirer la nôtre.
Plus : un seul enregistrement à la fois (double clic sans effet), annonce de ce qui sera écrit, puis de ce qui l'a été.

À tester (modèle : `tests/test_guichet.py`) : la même chose écrite autrement, le double clic, deux enregistrements simultanés (un « collègue » simulé écrit pendant l'envoi), une date à quelques jours près, un texte très proche, un fichier déjà déposé ; pour l'import : fichier réimporté, doublon dans le fichier, valeur saisie jamais remplacée, import simultané d'un collègue. Puis dans un vrai Grist de test : `tests/test_guichet_grist_reel.py` (le cadre isolé du widget, les écritures groupées, la lecture d'un fichier du poste ne se prouvent que là).

## Ranger le menu
Les règles du menu valent pour toutes les bases : `ecrans.md`, F. En plus, avec un guichet :
- **Il est en tête**, nommé par ce qu'il promet, avec les mots du métier.
- **Retour au guichet toujours visible** quand une action est ouverte : barre collée en haut, même bouton en bas, touche Échap ; confirmation si une saisie n'est pas enregistrée ; « C'est enregistré » après chaque écriture.
- **Son accueil** : une recherche, les chiffres du jour qui ouvrent l'action utile, un encadré « Je faisais ça dans mon tableur : où est-ce ici ? ».
- **Une question courante = une page qui porte son nom.** Si quelqu'un demande « où est… ? », la réponse n'est pas une explication : créer la page, ou la renommer avec les mots de la question.
- **Icônes** : des symboles Unicode 6.0 (2010) ; les plus récents s'affichent comme un carré vide sur les postes anciens (`compatibilite-navigateurs.md`).
- **Changer un nom de page, c'est le changer partout** : visite guidée (`GristDocTour`), textes des écrans, contrôles, gestes d'entretien, notices, images. Chercher l'ancien nom avant de livrer.
- **Relire le menu à voix haute**, de haut en bas : il raconte la journée de la personne, pas la liste des tables.

Comment le faire par le connecteur : `connecteur-grist.md`, « Refaire le menu ».

## Relire le guichet avec les yeux d'un nouvel arrivant
Les auteurs de la base connaissent les sigles, les tables et l'ordre des gestes ; la personne qui arrive dans l'équipe, non. Avant de livrer, refaire tout le parcours comme si l'on arrivait le matin même, sans rien connaître du service. Ce que ce regard a fait ajouter dans le cas réel, et que le modèle contient (les textes sont dans `CONFIG.debut`, `tableur`, `intro` : les écrire avec les mots du service) :
- **Un encadré « Nouveau dans l'équipe ? Commencez ici »**, replié, en tête du guichet : ce qu'est la base en deux phrases, puis les situations du métier, chacune avec le bouton de l'action à ouvrir (« Je reviens d'une visite sur un site », « J'ai reçu le rapport d'un bureau de contrôle », « Une commission de sécurité approche », « On me demande où en est un site »). On part de ce qui arrive à la personne, pas du nom des tables.
- **Un lexique court** des mots du service (sigles, noms des documents, niveaux de fiche), dans le même encadré. Le faire relire par quelqu'un du métier : un mot mal défini est pire qu'un mot absent.
- **Une phrase sous le titre de chaque action** : ce qu'on y fait et ce qui se passe quand on enregistre (« Les échéances se créent toutes seules »).
- **Des actions rangées par intention** : consulter, saisir, contrôles et fichiers, tâches rares. « Consulter » vient en premier : un nouvel arrivant regarde avant de saisir.
- **Choisir un site sans connaître son code** : recherche par nom ou commune, et liste par famille de sites à parcourir.
- **Aucune longue liste à faire défiler** : chaque liste déroulante de 7 choix ou plus a son champ de recherche (`recherche-listes.js`, déjà inclus dans le modèle ; voir `widgets.md`).
- **Les mentions techniques en bas de page** (version, date du référentiel) : en tête, elles font écran.
- **Aucun mot de la base** dans les libellés : ni nom de table, ni nom de colonne, ni « enregistrement ».
Limite à connaître : un widget ne peut pas compter sur une mémoire d'une visite à l'autre (`widgets.md`) ; l'encadré ne sait donc pas qu'il a déjà été lu. Le laisser replié par défaut : il reste à un clic, sans gêner l'habitué.

## L'aide intégrée : prise en main et assistant « Une question ? »
Le modèle embarque le module de prise en main de la fabrique d'outils (`assets/prise-en-main/`, recopié tel quel, aucune bibliothèque extérieure ni appel réseau) :
- **« ? Prise en main »** dans l'en-tête : une fenêtre d'accueil (ouverte seule à la toute première utilisation, si le navigateur peut s'en souvenir ; jamais à chaque ouverture), une **visite guidée** de l'accueil (encadré du nouvel arrivant, recherche, chiffres du jour, chaque groupe d'actions, « Je faisais ça dans mon tableur », Ctrl+Z) et un **guide** imprimable ;
- **« Une question ? »** en bas à droite : l'agent tape sa question avec ses mots, l'assistant retrouve la réponse, l'éclaire sur l'écran (« Montre-moi ») et **ouvre l'action au guichet** (bouton « Ouvrir … »), jamais par-dessus une saisie non enregistrée. Ce n'est pas une IA : il cherche dans des réponses écrites à l'avance, tolère fautes et synonymes, et dit « je n'ai pas trouvé » plutôt que de répondre à côté.

Tout est **fabriqué à partir de `CONFIG`** : une question par action, par situation du nouvel arrivant, par geste du tableur, par mot du lexique, plus les questions courantes (annuler, doublon refusé, revenir à l'accueil, chercher dans une liste, droits, imprimer, sécurité de l'import). Bien écrire `debut`, `tableur` et les `intro` suffit donc à le rendre utile dès le premier jour. `CONFIG.aide` ajoute : `appli` (identifiant propre à la base), `referent`, `suppleant`, `lienDoc`, `signalement`, `synonymes` (les mots du service), `questions` (celles qui reviennent vraiment : essais, recette, tickets ; jamais inventées), `nouveautes`. `aide: false` pour s'en passer.
À tester (`tests/test_guichet.py`) : une liste de questions écrites comme un agent les taperait, dont deux hors sujet qui doivent rester sans réponse (`PriseEnMain.assistant.verifier`).
Dans les tests, un bouton de l'encadré replié porte le même repère que la tuile visible : viser la tuile (`.action[data-action="…"]`), sinon le test clique un bouton caché.
- **Sur un écran de chiffres**, le même bouton répond avec les montants de la base (« combien reste-t-il pour… ? », « qu'est-ce qui dépasse ? ») : modèle dans `assets/bases-types/budget-collectivite/directions.html` (`repondre()`). Trois règles : il ne lit que ce que l'écran a déjà calculé, il dit la date des chiffres, il avoue quand il n'a pas compris. Le contrôler en recalculant chaque réponse d'après la table, pas à l'œil.

## Les droits des utilisateurs
Le guide complet, et le script qui pose les règles : `droits.md`. À proposer dès que d'autres personnes que les auteurs utiliseront la base. Profils types (à adapter, à faire valider par l'organisation) :
| Profil | Rôle Grist | Peut |
|---|---|---|
| Mainteneur | propriétaire | tout, y compris la structure et les règles d'accès ; deux personnes au moins |
| Chargé de suivi | éditeur | saisir et corriger dans toutes les tables métier ; gérer les comptes des contributeurs si c'est décidé |
| Lecteur | lecteur | consulter ; tables sensibles masquées si besoin (tarifs, vidéoprotection…) |
| Contributeur occasionnel (ex. technicien d'un site) | éditeur avec règles | créer un signalement pour son site, voir la suite donnée à ses signalements, rien d'autre |
Points d'attention :
- **« On ne supprime que ce qu'on a créé soi-même »** : ajouter une colonne « Créé par » remplie à la création (formule de déclenchement `user.Email`, à la création seulement) et une règle d'accès sur la suppression. Cette règle est compatible avec la seconde vérification, qui ne retire que la ligne qu'on vient de créer.
- **Les règles d'accès s'appliquent aussi aux widgets** : un widget ne lit et n'écrit que ce que la personne connectée a le droit de lire et d'écrire. Un widget à accès complet qui lit plusieurs tables peut donc échouer pour un profil restreint ; certaines fonctions demandent un accès complet en lecture au document. Pour un profil restreint, prévoir une entrée à part (formulaire Grist, ou petit guichet qui ne lit que ce qui est permis) et **tester avec un vrai compte de chaque profil** avant de promettre.
- Les règles se décident avec l'organisation et vont dans la fiche pour le service informatique ; ne pas les activer par défaut dans un modèle diffusé, mais dire comment les poser.
