---
name: construire-base-grist
description: "Aide des agents non informaticiens à concevoir, construire puis alimenter une base Grist à partir de leurs besoins. Points de départ : réunion, captures, tableurs ou leurs en-têtes, formulaires, mails, dossiers, exports, base Grist existante à refondre (structure .grist, widgets gardés), simple idée. Construit le modèle avec des données fictives, l'installe dans l'instance cible puis reprend les données réelles sur le poste sans que l'assistant les voie, y compris depuis une ancienne base de structure différente (outil local de conversion en CSV et guide pas à pas). Utiliser dès que quelqu'un veut créer, structurer, refondre, faire évoluer ou alimenter une base, un suivi, un tableau de bord, une carte, un widget ou un guichet dans Grist, remplacer des tableurs, importer des données existantes, migrer une base vers une nouvelle structure ou rapatrier un document Grist."
---

# Construire une base Grist : partir du besoin, livrer un outil utilisé

> **Règle d'or.** Ce que l'agent doit faire ou décider est écrit pour lui, en mots simples. Ce qui relève de l'informatique (droits, clés, certificats, serveurs) est décidé par l'assistant ou écrit pour le service informatique dans `references/fiche-service-informatique.md`, que l'agent transmet sans avoir à le comprendre.

Méthode indépendante de l'assistant IA utilisé (en ligne ou local). Quand une étape demande d'agir (lire un fichier, lancer un script, créer la base), l'assistant le fait avec ses outils ; à défaut, il donne la commande ou le lanceur à double-cliquer (`lanceurs/`), et l'utilisateur lui rapporte ce qui s'affiche. Pour les assistants qui ne lisent pas les skills : `PROMPT-SYSTEME.md`.

## Principes
1. **Le besoin d'abord.** On demande ce qu'il faut suivre, ce qui doit alerter et ce qu'on veut voir ; on décide soi-même des tables, des types, des formules et des pages, et on les explique en une phrase (`references/questionnaire.md`).
2. **Une question à la fois**, avec une proposition par défaut, sans jamais redemander ce que les documents fournis disent déjà.
3. **Rien n'est construit avant l'accord** sur une fiche de cadrage d'une page (`references/fiche-cadrage.md`).
4. **Les données réelles ne passent jamais par l'assistant en ligne ni par un espace public.** Le modèle se construit avec des données fictives ; les vraies données sont converties et importées sur le poste, directement dans l'instance cible (`references/reprise-donnees.md`).
5. **L'humain valide** ce qu'un widget ou un script propose avant toute écriture ; ne jamais présenter comme fait ce qui ne l'est pas, et dire ce qui a été vérifié et ce qui ne l'a pas été.
6. **Un seul affichage par page** ; une sélection se fait par une liste déroulante intégrée au widget.
7. **Une base adoptée a une porte d'entrée** : dès qu'elle dépasse six ou sept pages ou que plusieurs personnes saisissent, un guichet propose les actions du métier et écrit dans les vraies tables, jamais dans une table « surcouche » (`references/guichet.md`).
8. **Tous les navigateurs**, y compris anciens (`references/compatibilite-navigateurs.md`).
9. **La base vit après la livraison** : ses gestionnaires font l'entretien courant eux-mêmes (listes, personnes, réglages des widgets, accès) et demandent les évolutions, que l'assistant prépare sans lire une seule donnée (copie sans données, report contrôlé : étape 8).
10. **Cousue main, facile à manier** : pages, boutons, messages et aides emploient les mots du métier ; aucun terme technique (table, colonne, référence, API) ne reste sous les yeux des utilisateurs ; un message d'erreur dit quoi faire ; ce qui se calcule n'est jamais à saisir.

## Déroulé

### 0. Repérer le parcours (une seule question)
« Où vivra la base, et avez-vous un assistant IA installé chez vous ? » Défaut : Grist de l'organisation, assistant en ligne. La réponse fixe le parcours (`references/parcours.md`) : où construire le prototype, comment l'installer, comment importer les données. Ne pas montrer le tableau des parcours à l'utilisateur ; lui dire seulement, en une phrase, comment on va procéder.

### 1. Reconnaître le point de départ et questionner
Lire ce qui est fourni, puis suivre `references/questionnaire.md`. Selon le cas :
- **captures d'écran** : lire la structure (en-têtes, légendes, couleurs, codes) ; rappeler de masquer ou couper les noms avant envoi ;
- **transcription ou compte rendu** : objets, événements, irritants, alertes, documents ;
- **structure des tableurs seulement** : `scripts/analyser_structure.py` (en-têtes collés, noms de fichiers) ;
- **tableurs** : `scripts/analyser_tableurs.py --sans-exemples`, lancé sur le poste ; il signale aussi les grilles calendrier ;
- **documents vides** (formulaire Word, fiche, PDF) ou **dossiers de documents** : `scripts/analyser_documents.py` ;
- **exports** (JSON, XML, SQL, ODS) : `scripts/analyser_formats.py` ;
- **base Grist existante à refondre** (structure .grist, widgets à garder) : `scripts/cartographier_grist.py` et `scripts/inspecter_grist.py`, puis l'étape 1 bis ;
- **une idée** : le tronc commun de questions.

### 1 bis. Refondre une base existante (structure fournie par l'utilisateur)
Quand l'utilisateur donne une base Grist existante et veut une structure logique, des menus et sous-menus, en gardant ses widgets : `references/refonte-base-existante.md`.
1. Cartographier sans lire les valeurs : `scripts/cartographier_grist.py ancienne.grist` (colonnes répétées, table fourre-tout, choix qui désignent des personnes, valeurs en dur dans les formules, calculs saisis, widgets et colonnes qu'ils citent) ; extraire le code des widgets (`scripts/inspecter_grist.py ancienne.grist widgets/`) et **inventorier chaque fonction** de chaque widget.
2. Remodéliser (colonnes répétées → table d'événements, fourre-tout → une table par liste, calculs → formules, une seule source par information), prévoir la reprise (`Code_reprise` dans les tables citées par un libellé non unique), ranger les pages en 3 à 5 rubriques avec sous-menus.
3. Réécrire l'accès aux données des widgets sans toucher à leur apparence ni à leurs fonctions ; tester sur les données fictives avec `scripts/exporter_donnees_test.py` et `scripts/banc_widget.py` ; compacter les gros widgets (`scripts/compacter_widget.js`) et vérifier ce qui est enregistré (`scripts/verifier_widgets.py`).
4. Enchaîner sur l'installation (étape 6) et la reprise depuis l'ancienne base (étape 7 bis).

### 2. Modéliser et valider
- Appliquer `references/modelisation.md` (référentiels, objets, événements, suivi calculé, alertes).
- Écrire le schéma JSON (`assets/exemples/schema-exemple.json`) et le contrôler : `scripts/valider_schema.py schema.json --plan plan.json`.
- Restituer la fiche de cadrage et attendre l'accord.

### 3. Construire le prototype (données fictives)
Selon le parcours : dans Grist en ligne, ou directement dans l'instance cible si les données fictives y sont acceptées.
- **Connecteur Grist** de l'assistant : tables dans l'ordre du plan, données fictives, statuts colorés, pages ; plan de repli si un outil manque (`references/connecteur-grist.md`).
- **API** : `scripts/creer_base_grist.py plan.json … --simulation`, puis pour de bon.
- **À la main** : plan table par table.
Régler la langue (fr-FR) et le fuseau (Europe/Paris) du document. Données fictives réalistes couvrant tous les cas.

### 4. Ajouter les widgets
**Partir d'un modèle, ne jamais réécrire à la main ce qu'un modèle sait faire.** Le tableau « Quel modèle pour quel besoin » de `references/widgets.md` relie les mots de l'agent au modèle : guichet (page d'entrée), indicateurs (chiffres et cartes de n'importe quelle table), statistiques d'activité, planning d'équipe, carte de lieux, tableau de bord, formulaire, fiche, analyseur de PDF.
Adapter `assets/widgets-modeles/` en gardant leurs protections : toute valeur venant des données est échappée, y compris les nombres, et une couleur n'est acceptée qu'en code hexadécimal ; bibliothèques extérieures vérifiées par empreinte (`references/widgets.md`). Un widget qui écrit doit pouvoir être relancé sans créer de doublon : il relit la table avant d'écrire, refaire un traitement remplace le précédent, et rien de ce qu'un humain a saisi ou suivi n'est touché. Tester avec `scripts/tester_widget.py` (Grist simulé qui garde les écritures ; `--navigateur`, `--ancien`). Limites à connaître et à dire à l'utilisateur : `references/widgets.md` (un widget ne connaît pas l'identité de la personne connectée et ne mémorise rien).
**Statistiques et cartes, pour n'importe quelle table** (équipements, contrôles, anomalies, subventions, dossiers, bénéficiaires…) : partir de `indicateurs.html` (tableau de bord, territoires, cartes par commune et par regroupement, zones blanches, carte des lieux, détail, PDF A4 paysage, sans bibliothèque). Il lit la structure de la table et reconnaît seul la commune, y compris à travers une colonne Référence (« Site › Commune »), les dates, l'échéance, le nom, les coordonnées, les catégories, les nombres et les alertes ; l'utilisateur corrige dans l'onglet « Réglages », gardé dans le widget ; l'assistant fige le réglage dans le bloc `CONFIG` (ce que représente une ligne, colonnes, nombres, alertes). Ne pas réécrire de tableau de bord ni de carte à la main : régler ce modèle. Pour une activité faite de séances et de participants (ateliers, permanences) : `statistiques.html` et `carte-seances.html`. Dans tous les cas, fond de carte du territoire par `scripts/preparer_territoire.py` (lanceur, option 9). Secret statistique quand les lignes décrivent des personnes, données nominatives jamais dans le PDF, dates à vérifier corrigées par l'humain puis relues : `references/widgets.md`.
**Planning d'équipe** (« qui est là quand ? », tableau Excel où chacun colorie ses jours) : `planning-equipe.html` sur la structure `assets/exemples/schema-planning-equipe.json` ; grille de l'équipe avec présents et effectif minimum, pose des jours sans doublon, tableau de bord des absences ; reprise de l'Excel avec `scripts/convertir_grille.py`.

### 4 bis. Ouvrir la base par un guichet
Quand la base dépasse six ou sept pages, ou que d'autres utilisateurs viendront (terrain, contributeurs occasionnels) : recueillir les actions dans les mots du métier, qui s'en servira maintenant et plus tard, ce qui doit se créer tout seul, ce que devient un signalement ; adapter `assets/widgets-modeles/guichet.html` (bloc `CONFIG` seulement : tables, champs, clé qui désigne « la même chose », cas proches à confirmer, textes de l'accueil). Le modèle sait **consulter** (« Voir… »), **saisir**, **suivre** (lever une anomalie), **importer un tableur** (Excel `.xlsx`, CSV ou cellules collées, lus sur le poste sans bibliothèque) et **importer un dossier entier** (tous les tableurs d'un dossier et de ses sous-dossiers : ce qui est sûr est écrit, le reste est proposé fichier par fichier ; demander des captures de l'arborescence) : porter dans `syn` les vrais titres de colonnes des fichiers du service (`scripts/analyser_tableurs.py`). **Aucun doublon** : relecture et clé simplifiée avant d'écrire (« P 12 » = « p-12 »), puis relecture après avoir écrit (si un collègue a enregistré la même chose au même instant, les deux lignes sont réunies, la plus ancienne reste). **Tout se termine au guichet** : aucune action ne renvoie vers une autre page (une page existante s'affiche dans le guichet : `assets/pages-integrees/`), et « Importer un fichier » accepte tout tableur (formats connus, sinon assistant de correspondance des colonnes, modèle retenu). On doit pouvoir y **consulter** autant que saisir (action « Voir… » : la fiche d'un objet et tout ce qui s'y rattache). Avant de livrer, **relire le guichet avec les yeux d'un nouvel arrivant** : encadré « Nouveau dans l'équipe ? » (situations du métier → action), lexique court, une phrase sous le titre de chaque action. Le guichet a son **aide intégrée** (« ? Prise en main » et l'assistant « Une question ? », fabriqués d'après `CONFIG`, complétés par `CONFIG.aide` avec les questions réelles du service). Ranger le menu : guichet en tête, pages rares sous « Pour aller plus loin », icônes Unicode 6.0. Proposer les droits par profil (mainteneur, chargé, lecteur, contributeur) et les tester avec un compte de chaque profil. Détail : `references/guichet.md` ; test : `tests/test_guichet.py`.

### 5. Faire tester
Parcours de test court (quoi cliquer, résultat attendu), fait par une personne qui saisira vraiment, sans aide : là où elle hésite, renommer, simplifier ou ajouter une phrase d'aide ; corrections à partir des captures (masquées) et des messages d'erreur exacts.

### 6. Installer le modèle dans l'instance cible
Télécharger le .grist **sans historique**, l'inspecter (`scripts/inspecter_grist.py` : historique, adresses, version), composer le paquet et la notice, vérifier ce que l'instance accepte (version, widgets, clé d'API) : `references/rapatriement-local.md`. Remettre à l'utilisateur la fiche pour le service informatique et, pour les gestionnaires, la fiche « Faire vivre la base » (ce qu'ils font eux-mêmes, ce qui demande une évolution, comment la demander : `references/maintenance-base-en-service.md`).

### 7. Reprendre les données réelles
Sur le poste de l'utilisateur, jamais dans la conversation : `references/reprise-donnees.md`.
1. `scripts/modeles_import.py modele.grist` : un fichier d'import vide par table et la liste des valeurs acceptées.
2. Remettre les fichiers existants en forme : copier-coller dans les modèles (petits volumes), `scripts/convertir_grille.py` (grilles calendrier, plannings : diagnostic, essai, conversion ; exemple `assets/exemples/planning-excel-fictif.xlsx`), ou fusion de fichiers de même structure.
3. **Contrôler et remettre en forme avant tout import** : `scripts/preparer_import.py modele.grist dossier_des_csv` (lanceur, option 7). Les données réelles sont rarement propres : il corrige seul ce qui est sûr (dates, nombres, oui/non, valeurs de liste et noms écrits autrement, accents abîmés, espaces invisibles, lignes identiques), signale le reste ligne par ligne et propose une valeur pour chaque valeur inconnue (`correspondances.csv`, une décision par valeur et non par ligne, gardée d'un passage à l'autre). Son `rapport.md` ne contient aucune donnée : c'est lui que l'assistant lit pour accompagner. Remettre le guide `assets/reprise/guide-import-tableurs-modele.md`, rempli.
4. Importer **les fichiers prêts** : par l'interface de Grist (défaut, sans clé), ou `scripts/importer_grist.py` (clé d'API et accord du service informatique), toujours avec simulation, contrôle des comptes et des valeurs non reconnues.
5. Contrôles avec l'utilisateur (comptes, trois lignes au hasard, et si possible « Comparer » de l'Atelier Excel entre l'export de la table et le fichier importé), puis suppression des fichiers intermédiaires.
L'assistant en ligne ne lit que les messages des scripts (sans noms) ; il ne demande jamais les fichiers de données.

**Sans Python sur le poste** (cas fréquent dans les administrations), ou pour un classeur Excel à verser dans une table qui existe déjà : deux outils en un seul fichier HTML, qui s'ouvrent dans le navigateur, sans installation ni connexion (`assets/outils-navigateur/`, détail dans `references/reprise-donnees.md`, section « Sans Python ») :
- `atelier-excel.html`, six outils pour préparer le tableur puis contrôler le résultat :
  - avant : « Diagnostic » (accents, espaces, doublons, dates et nombres en texte, formules cassées ; une correction « à valider » n'est jamais cochée d'office), « Avant envoi » (cases obligatoires, courriels, SIRET), « Import CSV » (export d'un logiciel qui s'ouvre mal), « Allègement » et « Découpe » (fichier trop lourd) ;
  - après : « Comparer » l'export Excel de la table Grist avec le fichier importé ; attendu : aucune ligne supprimée ni modifiée ;
- `comparateur-grist-excel.html` : le comparer au document .grist (colonnes reliées par leur titre ou à la main, valeurs confrontées aux listes de choix et aux tables liées, dates, nombres et cases à cocher, lignes déjà dans Grist par une clé), choisir les valeurs une fois chacune, puis télécharger un classeur prêt à importer (titres de Grist, sans colonnes calculées, aucune formule) avec sa traçabilité. Un **réglage** (.json, sans aucune donnée) retient la correspondance, la clé et les contrôles propres au métier ; un réglage d'exemple est fourni pour une activité faite de séances (participants 1 à 10, salle × commune).
L'assistant ne voit ni les fichiers ni les écrans : il accompagne d'après les comptes que l'agent lui donne (« 15 valeurs introuvables dans la table liée »), sans les valeurs.

### 7 bis. Reprendre les données d'une ancienne base de structure différente (CSV, guide pas à pas)
Après une refonte, ou quand la personne veut importer elle-même par l'interface (pas de clé d'API) : `references/reprise-ancienne-base.md`.
1. Écrire le moteur de conversion d'après `assets/reprise/conv-exemple-ateliers.js` : lecture du .grist de l'ancienne base, un CSV par table (en-têtes = libellés de destination, références = libellé affiché ou code de reprise, dates ISO), rapport « À corriger / À vérifier / Info » avec des références sans noms.
2. Le tester sur une **ancienne base fictive** construite à partir de la structure, avec tous les cas pièges ; l'assembler en un fichier HTML autonome et hors ligne (`scripts/assembler_outil_reprise.py`, sql.js embarqué) ; le tester (`scripts/tester_outil_reprise.py` : aucune requête réseau, CSV identiques).
3. Livrer trois éléments : l'outil HTML, le modèle .grist à installer, et le **guide pas à pas** rédigé d'après `assets/reprise/guide-reprise-modele.md` comme un document que l'agent garde (installer le modèle, vider la démonstration, télécharger l'ancienne base, essai à blanc et corrections, imports dans l'ordre avec le réglage d'affichage provisoire, contrôles, remise de l'affichage, suppression des fichiers, mise en service, problèmes fréquents, correspondance ancienne → nouvelle).
4. Dire ce qui n'a pas pu être testé (import par l'interface de l'instance) et recommander une répétition sur une copie.

### 8. Maintenir et faire évoluer la base en service
L'entretien courant (valeurs de listes, personnes, réglages des widgets, accès) est fait par les gestionnaires eux-mêmes, d'après leur fiche « Faire vivre la base ». Pour une évolution :
**L'assistant ne lit jamais la base en service et n'y est jamais branché** (des droits « structure sans données » ne sont pas étanches : une formule de recherche peut recopier des valeurs cachées). Il travaille sur une **copie sans données** (« Dupliquer le document », case « Comme modèle »), remplie de données fictives : correction, colonne, table, formule, widget, tout est testé sur la copie. Un défaut qui n'apparaît qu'avec les vraies données se décrit sans les valeurs (message d'erreur exact, « une date vide ») et se reproduit sur la copie. La personne habilitée reporte ensuite sur son poste avec `scripts/reporter_evolutions.py` (lanceur, option 8) : comparaison structure contre structure, plan sans données, simulation, puis application, d'abord sur une copie de la base en service ; le script ajoute et remplace ce qui est calculé ou affiché, ne supprime ni ne renomme rien, ne touche pas aux droits, et liste les gestes à faire à la main avec le code des nouveaux widgets prêt à coller : `references/maintenance-base-en-service.md`.
Les protections viennent de `references/evolution-sans-perte.md` : sauvegarde avant de commencer, inventaire de chaque table avant et après, arrêt en le disant si une ligne ou une valeur saisie manque, colonne de secours pour une colonne de saisie qui devient calculée, recette sur une copie, fiche d'une page pour le propriétaire, retour arrière compris.

## Adapter à votre organisation
- **Règles sur les données** : si l'organisation impose une confirmation (« aucune donnée personnelle »), la demander au démarrage.
- **Couleurs** : variables CSS en tête de chaque widget.
- **Fond de carte** : Plan IGN (France) ou OpenStreetMap dans `carte-etiquettes.html`.
- **Méthode interne** : si l'organisation a sa propre démarche pour les outils partagés, l'appliquer en plus.

## Contenu
| Dossier | Contenu |
|---|---|
| `references/` | parcours, questionnaire, modélisation, fiche de cadrage, connecteur Grist, widgets, guichet (page d'entrée, doublons, menu, droits), compatibilité navigateurs, refonte d'une base existante, installation dans l'instance, reprise des données, reprise depuis une ancienne base (outil local et guide), maintenance sans lecture des données et évolution sans perte, fiche pour le service informatique |
| `scripts/` | analyse (`analyser_*`), schéma (`valider_schema`), construction (`creer_base_grist`), refonte (`cartographier_grist`), widgets (`tester_widget`, `exporter_donnees_test`, `banc_widget`, `compacter_widget.js`, `verifier_widgets`), inspection (`inspecter_grist`), données réelles (`modeles_import`, `convertir_grille`, `preparer_import`, `importer_grist`, `assembler_outil_reprise`, `tester_outil_reprise`), maintenance (`reporter_evolutions`), fond de carte (`preparer_territoire`) |
| `lanceurs/` | menus à double-cliquer (Mac et Linux, Windows) pour lancer les scripts sans taper de commande |
| `assets/` | 10 widgets modèles (dont le guichet, les indicateurs et cartes de toute table, les statistiques d'activité, la carte des séances et le planning d'équipe), pont et hôte des pages intégrées au guichet, outil de reprise (`reprise/` : coque HTML, moteur d'exemple, modèle de guide pas à pas, coordonnées des mairies du département 45 (exemple)), exemples (schémas d'un suivi d'équipements et d'un planning d'équipe, données fictives, classeur de planning fictif, rapport PDF fictif), compléments pour navigateurs anciens |
