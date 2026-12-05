# Le guichet : une seule page d'entrée pour faire adopter la base

Une base bien construite compte vite quinze ou vingt pages. Pour un utilisateur occasionnel, c'est un labyrinthe : il ne sait pas dans quelle table saisir, il recrée ce qui existe déjà, il abandonne. Le **guichet** est une page unique qui propose des actions dans les mots du métier (« ajouter un équipement », « enregistrer un contrôle », « signaler une anomalie »). Chaque action ouvre un court formulaire qui **écrit directement dans les vraies tables**. Les autres pages restent là, rangées sous « Pour aller plus loin ».

Modèle prêt à adapter : `assets/widgets-modeles/guichet.html` (on ne modifie que son bloc `CONFIG`). Test : `tests/test_guichet.py`.

## Pourquoi pas une table « surcouche »
L'idée revient souvent : « une seule table où l'on saisit tout ». Elle ne tient pas :
| Table surcouche | Guichet (widget) |
|---|---|
| une copie des données, qu'il faut recopier dans les vraies tables (formules ou script) : deux versions qui divergent | aucune copie : la ligne est créée dans la vraie table |
| des colonnes pour tous les cas, presque toutes vides | un formulaire par action, avec seulement ses champs |
| les liens (site, équipement) et les listes de choix sont à refaire | les listes viennent des tables de référence |
| aucun contrôle des doublons au moment de la saisie | doublon refusé ou signalé avant d'écrire |
| une correction faite dans la vraie table n'y remonte pas | ce qu'on voit est la base elle-même |

## Quand le proposer
- dès que la base dépasse six ou sept pages, ou que plusieurs personnes saisissent de temps en temps ;
- quand d'autres utilisateurs viendront plus tard (agents sur le terrain, techniciens qui signalent un problème) ;
- quand l'utilisateur dit « c'est compliqué », « je ne sais pas où saisir ».
Inutile pour une base de deux ou trois tables utilisée par une seule personne.

## Recueillir le besoin (une question à la fois, avec une proposition par défaut)
1. **Les actions**, dans les mots de l'utilisateur. *Défaut : une action par objet (« ajouter un site ») et par événement ou alerte du modèle (« enregistrer un contrôle », « signaler une anomalie »), plus les tâches qui demandent aujourd'hui d'ouvrir plusieurs tables (« préparer une commission »).*
2. **Qui s'en servira, maintenant et plus tard** (ex. deux chargés de suivi aujourd'hui, les techniciens des sites demain). La réponse décide des droits (plus bas).
3. **Ce qui doit se créer tout seul** quand on enregistre (ex. les échéances calculées depuis un référentiel quand on ajoute un équipement).
4. **Ce que devient un signalement** : qui le traite, et l'auteur voit-il la suite donnée ?
5. **Les pages peu utilisées**, à ranger sous « Pour aller plus loin ».
6. **Qui gère les comptes** des utilisateurs.
Consigner les réponses dans une fiche de besoin, avec deux dessins : le parcours (action → tables écrites) et le schéma de la base (tables et liens). Ces dessins servent ensuite à celui qui maintiendra la base.

## Construire à partir du modèle
Dans `CONFIG`, chaque action déclare :
- `table` et `champs` (texte, texte long, date, choix, liste tirée d'une table, fichier) ; `oblig`, `def: 'aujourdhui'`, `filtre` (ex. les équipements du site choisi), `garder` (la valeur reste pour la saisie suivante) ;
- `fixes` (ex. Statut « Ouverte ») et `deduire` (ex. la famille recopiée depuis l'équipement choisi) ;
- `cle` : les colonnes qui, ensemble, désignent **la même chose** pour le métier. Exemples : équipement = site + repère ; contrôle = site + famille + date ; anomalie = site + équipement + texte ; commission = site + date. C'est le choix le plus important : le valider avec l'utilisateur ;
- `proche` (même chose à quelques jours près) et `semblable` (texte très ressemblant) : une **confirmation** est demandée, jamais un refus.
Les colonnes absentes de la base sont ignorées et signalées en bas de page : le modèle fonctionne sur une base qui n'a pas toutes les colonnes de l'exemple.

Pour aller plus loin que le modèle :
- **Plusieurs lignes d'un coup** (un équipement et ses échéances) : une seule liste d'actions `applyUserActions`, donc un seul Ctrl+Z. Pour qu'une ligne en désigne une autre créée dans le même envoi, donner des identifiants explicites (`['AddRecord', 'Equipements', 501, {...}]`, à partir du plus grand identifiant relu + 1) ; si un collègue a pris cet identifiant entre-temps, Grist refuse tout l'envoi : relire, recalculer, réessayer une fois.
- **Pièces jointes** : déposer le fichier puis écrire `['L', id]` dans la colonne (fonction `deposer` du modèle). Le dépôt se fait sur le serveur Grist lui-même, avec un jeton qui n'est **pas** en lecture seule et l'en-tête `X-Requested-With: XMLHttpRequest`, exigé par Grist (sans lui : « Failed to fetch » ou refus). Un fichier déposé dont l'enregistrement échoue reste orphelin ; Grist retire plus tard les pièces jointes inutilisées.
- **Un autre outil écrit dans les mêmes tables** (application de saisie sur téléphone, import de relevés) : le guichet doit calculer les clés **exactement** comme lui. Réutiliser son code (le même fichier inséré au moment de construire le widget) plutôt que de le réécrire.
- **Analyser un rapport dans le guichet** : reprendre le moteur de `analyseur-pdf.html` tel quel (même code pour les deux pages), et ses règles de relance sans doublon (`widgets.md`).

## Les deux vérifications contre les doublons
Grist n'a pas de contrainte d'unicité, un widget peut avoir une image un peu ancienne des données, et deux personnes peuvent enregistrer la même chose à la même seconde. D'où deux vérifications :
| Quand | Ce qui est fait | Résultat |
|---|---|---|
| **avant d'écrire** (et à chaque frappe) | relecture de la base (`fetchTable`), comparaison sur une clé simplifiée : sans accents, majuscules, espaces ni ponctuation (« P 12 », « p-12 » et « P12 » sont égaux) | doublon exact : refusé, rien n'est écrit ; cas proche : case « j'ai vérifié » à cocher |
| **juste après avoir écrit** | nouvelle relecture : une ligne **plus ancienne** porte-t-elle la même clé que celle qu'on vient de créer ? | si oui, on y verse les valeurs qui lui manquent, on retire **notre** ligne et on le dit (« les deux fiches ont été réunies ») |
Règles qui rendent la seconde vérification sûre : **la plus ancienne reste** ; chacun ne retire **que la ligne qu'il vient de créer** (deux pages ne peuvent pas se supprimer mutuellement) ; on ne remplace jamais une valeur existante, on complète seulement ; si des lignes liées ont été créées dans le même envoi, on les rattache à la ligne qui reste avant de retirer la nôtre.
Plus : un seul enregistrement à la fois (double clic sans effet), annonce de ce qui sera écrit, puis de ce qui l'a été.

À tester (modèle : `tests/test_guichet.py`) : la même chose écrite autrement, le double clic, deux enregistrements simultanés (un « collègue » simulé écrit pendant l'envoi), une date à quelques jours près, un texte très proche, un fichier déjà déposé. Puis, si possible, dans un vrai Grist avec deux onglets qui enregistrent au même moment.

## Ranger le menu
- **Guichet** en tête du menu (ou juste après une page d'accueil ou un tableau de bord).
- Une page **« Pour aller plus loin »**, avec une phrase par sous-page, sous laquelle on range en retrait les pages rarement utiles : tables complètes, référentiels, imports, historique. Dans Grist, faire glisser une page vers la droite sous une autre la range en sous-page (colonne `indentation` de `_grist_Pages` par l'API).
- Garder les pages métier utiles au quotidien (retards, tableau de bord, carte) au premier niveau.

## Les droits des utilisateurs
À proposer dès que d'autres personnes que les auteurs utiliseront la base. Profils types (à adapter, à faire valider par l'organisation) :
| Profil | Rôle Grist | Peut |
|---|---|---|
| Mainteneur | propriétaire | tout, y compris la structure et les règles d'accès ; deux personnes au moins |
| Chargé de suivi | éditeur | saisir et corriger dans toutes les tables métier ; gérer les comptes des contributeurs si c'est décidé |
| Lecteur | lecteur | consulter ; tables sensibles masquées si besoin (tarifs, vidéoprotection…) |
| Contributeur occasionnel (ex. technicien d'un site) | éditeur avec règles | créer un signalement pour son site, voir la suite donnée à ses signalements, rien d'autre |
Points d'attention :
- **« On ne supprime que ce qu'on a créé soi-même »** : ajouter une colonne « Créé par » remplie à la création (formule de déclenchement `user.Email`, à la création seulement) et une règle d'accès sur la suppression. Cette règle est compatible avec la seconde vérification, qui ne retire que la ligne qu'on vient de créer.
- **Les règles d'accès s'appliquent aussi aux widgets** : un widget ne lit et n'écrit que ce que la personne connectée a le droit de lire et d'écrire. Un widget à accès complet qui lit plusieurs tables peut donc échouer pour un profil restreint ; certaines fonctions demandent un accès complet en lecture au document. Pour un profil restreint, prévoir une entrée à part (formulaire Grist, ou petit guichet qui ne lit que ce qui est permis) et **tester avec un vrai compte de chaque profil** avant de promettre.
- Les règles se décident avec l'organisation et vont dans la fiche pour le service informatique ; ne pas les activer par défaut dans un modèle diffusé.
