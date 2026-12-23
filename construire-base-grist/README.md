# Construire une base Grist, en partant de vos besoins

![Deux points de départ, partir de zéro ou moderniser une base existante, mènent à un prototype en données fictives, installé dans votre Grist, alimenté avec vos données sur votre poste, puis qui évolue : l'assistant travaille sur une copie sans données et les changements sont reportés avec sauvegarde et contrôle](../docs/images/visuel-appel.svg)

Une méthode et des outils pour qu'un agent **non informaticien**, accompagné d'un assistant IA, remplace ses tableurs partagés et ses fichiers éparpillés par une vraie base de données [Grist](https://www.getgrist.com/) : pensée à partir de ce qu'il doit suivre, testée avec des données fictives, installée dans l'instance de son organisation, puis alimentée avec ses données réelles.

> Ce que l'agent doit faire ou décider est écrit pour lui. Ce qui relève de l'informatique est rassemblé dans une fiche à transmettre au service informatique.

## Pour qui, pour quoi
- Un service qui suit des équipements, des dossiers, des demandes, un planning, des contrôles… dans des fichiers Excel partagés, des mails ou des documents.
- Un point de départ quelconque : une réunion, des **captures d'écran**, des fichiers vides (Word, Excel), la ligne d'en-têtes d'un tableur, des exports, une base existante, ou simplement une idée.
- Toute infrastructure : Grist en ligne, Grist installé dans l'organisation, instance mutualisée (par exemple celle de l'État) ; assistant IA en ligne, modèle installé localement, ou pas d'assistant du tout.

## Comment ça se passe
1. **Le besoin** : l'assistant pose une question à la fois, propose toujours une réponse par défaut, puis résume tout sur une fiche d'une page. Rien n'est construit sans votre accord.
2. **Le prototype** : la base est construite avec des **données fictives** (tables, calculs, alertes, pages, formulaires, tableaux de bord), puis vous la testez.
3. **L'installation** : le modèle est installé dans l'instance de votre organisation, avec une notice.
4. **Vos données réelles** : elles sont remises en forme et importées **sur votre poste**, avec des contrôles avant toute écriture. L'assistant ne les voit jamais : il lit seulement les messages des outils, qui ne contiennent aucun nom.
5. **La vie de la base** : pour corriger ou faire évoluer la base en service, l'assistant travaille sur une copie sans données ; vous reportez les changements avec `reporter_evolutions.py` (sauvegarde, simulation, contrôle avant et après). Voir `references/maintenance-base-en-service.md`.

## Dix bases prêtes à ouvrir
Subventions, aides aux étudiants et professionnels de santé, relation avec les communes (CRM), achats-stock-budget (petit ERP), bâtiments, ateliers, planning, conventions, prêt de matériel, véhicules. Dans `assets/bases-types/` : un `.grist` à importer dans Grist et un `.json` pour reproduire la base ou l'adapter (`scripts/fabriquer_base.py`). Données fictives. Ce qu'elles font, ce qu'elles ne remplacent pas : [`references/bases-types.md`](references/bases-types.md).

![Six des dix bases prêtes à ouvrir](../docs/images/bases-pretes.png)

## Des modèles prêts à régler
Chaque besoin courant a son modèle de widget, déjà protégé et testé ; on ne règle que son bloc `CONFIG` (noms des tables et des colonnes, textes). Démonstration avec des données fictives : ouvrir le fichier avec `?demo=1`.

| Ce que dit l'agent | Modèle |
|---|---|
| « Une seule page pour tout faire » | `guichet.html` : consulter, saisir, suivre, importer un fichier ou un dossier, aide intégrée, aucun doublon |
| « Qui est là quand ? » | `planning-equipe.html` : grille de l'équipe avec présents et effectif minimum, pose des jours, tableau de bord des absences |
| « Des chiffres, une carte » sur n'importe quelle table | `indicateurs.html` |
| « Le bilan de nos ateliers pour les élus » | `statistiques.html`, `carte-seances.html` |
| « Voir nos sites sur une carte » | `carte-etiquettes.html` |
| « Saisir sans passer par les tables », « la fiche d'un site », « les anomalies des rapports PDF » | `formulaire-saisie.html`, `fiche-selection.html`, `analyseur-pdf.html` (exemples complets d'un suivi d'équipements, à réécrire) |
| « Mon fichier Excel est abîmé, trop lourd, mal importé », « est-ce que tout est passé ? » | `assets/outils-navigateur/atelier-excel.html` (page autonome, hors de Grist) |
| « Remplir ma base neuve avec mes fichiers » | `assets/outils-navigateur/preparer-import-grist.html` (page autonome, hors de Grist) |
| « Verser mon Excel dans la table existante » | `assets/outils-navigateur/comparateur-grist-excel.html` (page autonome, hors de Grist) |

Détail : [`references/widgets.md`](references/widgets.md). Exemples de structure : `assets/exemples/schema-exemple.json` (suivi d'équipements) et `assets/exemples/schema-planning-equipe.json` (planning d'équipe, avec un classeur Excel fictif à convertir).

## Pour les gestionnaires : faire vivre la base
La base livrée n'est pas figée. Pour corriger une formule, ajouter une colonne, améliorer un widget ou répondre à un nouveau besoin : décrire ce qui ne va pas ou ce qui manque (le message d'erreur exact, sans les valeurs), puis faire travailler l'assistant sur une **copie sans données**. La personne habilitée reporte ensuite les changements avec `reporter_evolutions.py` (lanceur, option 8) : comparer, simuler, appliquer d'abord sur une copie. Rien n'est supprimé ni renommé, les droits ne sont jamais touchés, une sauvegarde est faite avant d'écrire et l'inventaire est contrôlé avant et après. Détail : [`references/maintenance-base-en-service.md`](references/maintenance-base-en-service.md).

## Refondre une base existante et reprendre ses données
Vous avez déjà une base Grist, devenue difficile à utiliser (une table de 135 colonnes, des colonnes répétées « Atelier 1 … Atelier 30 », des calculs saisis à la main) ? Donnez-en la **structure** (le fichier .grist vidé de ses lignes suffit) :
1. **Cartographie** de l'existant sans lire les valeurs (`cartographier_grist.py`) : tables, défauts repérés, widgets à garder.
2. **Nouvelle structure** proposée et validée sur une fiche d'une page : tables logiques, menus et sous-menus, widgets réécrits sans perdre une fonction, carte ajoutée si les données ont un lieu. Tout est construit avec des données fictives.
3. **Reprise des données sur le poste** : un outil en un seul fichier HTML, qui fonctionne sans connexion, lit l'ancienne base, fait un **essai à blanc** et prépare un fichier CSV par table, dans l'ordre d'import. Son rapport ne cite que des références (`L-0004`, `S-0003`), jamais de noms : on peut le montrer à l'assistant sans exposer personne.
4. **Guide pas à pas** pour la personne qui importe : installer le modèle, vider la démonstration, importer dans l'ordre, contrôler, que faire en cas de problème.

## Sans Python : trois outils dans le navigateur
Pas de Python sur le poste, ou un classeur Excel à verser dans une table qui existe déjà ? Trois pages, dans `assets/outils-navigateur/`, qui s'ouvrent par un double-clic, sans installation ni connexion, et ne modifient jamais vos fichiers :
- **`atelier-excel.html`** réunit six outils : *diagnostiquer* et nettoyer un classeur (accents cassés, espaces, doublons, dates et nombres écrits en texte, formules cassées), *vérifier avant envoi* (cases obligatoires, courriels, SIRET), *réparer un import CSV*, *alléger*, *découper*, et *comparer deux fichiers*. Ce dernier sert surtout après l'import : l'export de la table Grist, comparé au fichier d'origine, dit ce qui manque ou diffère ;
- **`preparer-import-grist.html`** remplit une **base neuve**, toutes les tables ensemble : chaque fichier ou feuille est relié à sa table, les liens entre tables sont vérifiés dans les fichiers eux-mêmes, une décision par valeur douteuse, puis un fichier par table, numéroté dans l'ordre d'import ;
- **`comparateur-grist-excel.html`** complète une table déjà remplie : il confronte le classeur au document Grist (.grist) : colonnes reliées par leur titre ou à la main, valeurs vérifiées contre les listes de choix et les tables liées, dates, nombres et cases à cocher, doublons et lignes déjà présentes (clé), contrôles propres au métier ; une décision par valeur douteuse, puis un classeur prêt à importer, avec la trace de chaque correction. Un **réglage** enregistré (sans aucune donnée) retient tout cela pour la fois suivante.

![Accueil de l'Atelier Excel : six tuiles, une par outil](../docs/images/atelier-accueil.png)

![Comparateur Grist et Excel sur des fichiers fictifs : synthèse avec colonnes reliées, valeurs hors liste ou référentiel, valeurs de type incorrect, lignes déjà dans Grist et alertes](../docs/images/comparateur-synthese.png)

Mode d'emploi : [`references/reprise-donnees.md`](references/reprise-donnees.md), section « Sans Python ».

![Rapport de l'outil de reprise sur une ancienne base fictive : chiffres clés, points à corriger et à vérifier avec leurs références, fichiers d'import dans l'ordre](../docs/images/reprise-rapport-essai-a-blanc.png)
*Outil de reprise, essai à blanc sur une ancienne base fictive : rien n'est écrit tant que les points « À corriger » ne sont pas traités.*

**Une page vide doit dire pourquoi.** Après une reprise, une carte peut ne rien afficher alors que tout est importé : séances toutes passées et filtre « À venir », communes sans coordonnées, réseau qui bloque la bibliothèque de carte. Les widgets de la skill l'expliquent et s'adaptent :

![Quatre cas de la carte des ateliers : séances à venir ; aucune séance à venir, bascule automatique sur les 12 derniers mois ; séances sans position, message qui dit où les renseigner ; bibliothèque bloquée, liste de secours](../docs/images/carte-vide-dit-pourquoi.png)
*Carte des ateliers (données fictives) : à venir · bascule sur les 12 derniers mois · séances sans position · réseau filtré, liste de secours.*

Méthode : [`references/refonte-base-existante.md`](references/refonte-base-existante.md) et [`references/reprise-ancienne-base.md`](references/reprise-ancienne-base.md).

## Utiliser la skill
- **Avec Claude** : ajoutez le dossier `construire-base-grist` comme skill (dans les réglages de Claude, rubrique des skills, ou dans le dossier de skills de Claude Code / Cowork). Demandez ensuite simplement : « Je voudrais remplacer notre fichier Excel de suivi par une base Grist ».
- **Avec un autre assistant** (ChatGPT, Le Chat, Copilot, modèle local via Open WebUI, AnythingLLM, LibreChat…) : collez le contenu de [`PROMPT-SYSTEME.md`](PROMPT-SYSTEME.md) dans ses instructions et joignez les fichiers de `references/`.
- **Sans assistant** : suivez [`SKILL.md`](SKILL.md) étape par étape ; les outils se lancent avec les menus de `lanceurs/`.

## Les outils (dossier `scripts/`)
| Outil | À quoi il sert |
|---|---|
| `analyser_tableurs.py`, `analyser_structure.py`, `analyser_documents.py`, `analyser_formats.py` | Comprendre l'existant (tableurs, en-têtes collés, formulaires, dossiers, exports) sans transmettre de données |
| `valider_schema.py` | Contrôler le modèle avant de le construire |
| `fabriquer_base.py` | Fabriquer une base complète (tables, guichet, tableaux de bord, menu, données fictives) à partir d'un seul fichier |
| `fiche_utilisateur.py` | La fiche d'une page à remettre aux agents qui utiliseront la base |
| `creer_base_grist.py` | Construire les tables par l'API de Grist |
| `tester_widget.py` | Tester un widget dans un Grist simulé, sur plusieurs navigateurs |
| `inspecter_grist.py` | Vérifier un fichier .grist avant de l'installer ou de le partager (historique, adresses, version) ; extraire le code des widgets |
| `cartographier_grist.py` | Cartographier une base existante avant une refonte (colonnes répétées, table fourre-tout, calculs saisis, widgets), sans lire les valeurs |
| `exporter_donnees_test.py`, `banc_widget.py` | Tester un widget réécrit sur les données fictives du prototype, avec un Grist simulé complet |
| `compacter_widget.js`, `verifier_widgets.py` | Réduire un gros widget avant de l'envoyer par le connecteur, puis vérifier que le code enregistré est bien celui testé |
| `assembler_outil_reprise.py`, `tester_outil_reprise.py` | Fabriquer et tester l'outil local de reprise (fichier HTML hors ligne qui convertit une ancienne base en fichiers d'import) |
| `modeles_import.py` | Préparer les fichiers d'import vides et la liste des valeurs acceptées |
| `convertir_grille.py` | Convertir une grille calendrier ou un planning (personnes × jours, avec ou sans matin et après-midi) en une ligne par personne et par jour |
| `preparer_import.py` | Contrôler et remettre en forme les CSV avant l'import (dates, nombres, listes, noms écrits autrement, doublons, accents abîmés) : rapport sans données, une décision par valeur douteuse ; sans clé d'API |
| `importer_grist.py` | Importer des CSV dans la base par l'API, avec contrôles (clé d'API nécessaire ; sinon import par l'interface de Grist) |
| `preparer_territoire.py` | Fond de carte d'un département (ou d'un fichier GeoJSON) pour les widgets indicateurs, statistiques et carte des séances : communes, population, intercommunalités, vos découpages ; données publiques, aucune donnée de la base |
| `reporter_evolutions.py` | Reporter dans la base en service les évolutions faites par l'assistant sur une copie sans données : plan sans données, sauvegarde, simulation, contrôle avant et après ; ne supprime ni ne renomme rien |

**Outils du navigateur** (`assets/outils-navigateur/`) : `atelier-excel.html` et `comparateur-grist-excel.html`, un seul fichier HTML chacun, sans installation ni connexion ; leurs sources et l'assemblage à l'identité d'une organisation sont dans le dossier `outils-navigateur/` du dépôt.

**Lanceurs à double-cliquer** : `lanceurs/assistant-donnees.command` (Mac, Linux) et `lanceurs/assistant-donnees.bat` (Windows). Sur Mac, si le double-clic est refusé : clic droit > Ouvrir, ou dans un terminal `bash lanceurs/assistant-donnees.command`.

## Prérequis
- Rien pour les deux outils du navigateur : un navigateur récent suffit (Edge, Chrome, Firefox ; compléments pour les navigateurs anciens inclus).
- Python 3.9 ou plus sur le poste ; `openpyxl` pour lire Excel (`python3 -m pip install -r requirements.txt`, ou installé automatiquement par le lanceur).
- Pour tester les widgets : `playwright` et ses navigateurs (`python3 -m playwright install chromium firefox webkit`).
- Pour compacter un widget ou fabriquer l'outil de reprise (assistant seulement) : `node` et `npm install terser@5 clean-css@5 sql.js@1.12.0`. L'outil de reprise remis à l'agent n'a besoin que d'un navigateur.
- Pour l'import par l'API : une clé d'API Grist et l'accord du service informatique (facultatif).

## Données personnelles
La méthode est conçue pour que les données réelles ne passent ni par l'assistant en ligne, ni par un espace public : prototype en données fictives, conversion et import sur le poste, rapports sans noms, suppression des fichiers intermédiaires. Pour des données sensibles (santé, social…), parlez-en à votre délégué à la protection des données avant d'ouvrir la base à tous.

## Limites connues
- Un widget Grist ne connaît pas la personne connectée et ne mémorise rien d'une visite à l'autre.
- Certaines instances n'autorisent pas les widgets personnalisés ou les clés d'API : la méthode prévoit des solutions de repli.
- `convertir_grille.py` traite les grilles avec les personnes en lignes et les jours en colonnes (plannings compris).
- Le lanceur Windows n'a pas été éprouvé sur toutes les configurations : signalez les problèmes.

## Contribuer
Les retours d'usage, corrections et nouveaux modèles de widgets sont les bienvenus (tickets ou demandes de fusion). Merci de ne jamais joindre de données réelles ni de captures non masquées.

## Licence
© 2026 [titulaire des droits à compléter]. Distribué sous la **Licence publique de l'Union européenne (EUPL) v1.2** : voir [`LICENSE`](LICENSE). L'EUPL existe dans toutes les langues officielles de l'Union, toutes les versions ayant la même valeur (texte français : [EUR-Lex, décision d'exécution (UE) 2017/863](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX:32017D0863)).
Composants et services tiers : voir [`NOTICE-tiers.md`](NOTICE-tiers.md).
