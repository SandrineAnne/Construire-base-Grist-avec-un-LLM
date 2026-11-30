# Widgets Grist (Widget Creator) : écrire, adapter, tester

## Poser un widget
À la main : ajouter un widget « Widget Creator » (ou « Custom Widget Builder » sur une ancienne instance), coller le code, choisir la table, l'accès et les colonnes. Avec le connecteur Grist :
1. `grist_add_page_widget` avec `type: "creator"` et la table du widget.
2. `grist_set_custom_widget_settings` : `access` = `read table` (lecture de la table du widget) ou `full` (lecture d'autres tables, pièces jointes, écriture).
3. `grist_set_widget_fields` : afficher les colonnes dont le widget a besoin (et celles qui doivent déclencher son rafraîchissement : les colonnes masquées ne le déclenchent pas forcément).
4. `grist_set_creator_html` : le code complet (lire d'abord `grist_get_creator_help`). Le code est remplacé en entier à chaque envoi.

## Données renvoyées par l'API
| Source | Références | Dates | Pièces jointes |
|---|---|---|---|
| `grist.docApi.fetchTable(nom)` (accès complet) | identifiant de ligne (nombre) | secondes depuis 1970 | `['L', id, id…]` |
| `grist.onRecords(lignes)` (colonnes affichées) | objet | objet `Date` (minuit UTC) | liste |

- Toujours repartir des identifiants : `fetchTable` sur les tables utiles, puis relier par `id`.
- Écrire : `grist.getTable('Anomalies').create([{ fields: {...} }])` ; références = identifiants ; dates = secondes.
- Pièce jointe : `const j = await grist.docApi.getAccessToken({ readOnly: true }); fetch(j.baseUrl + '/attachments/' + id + '/download?auth=' + encodeURIComponent(j.token))`.
- Nom du fichier joint : `fetchTable('_grist_Attachments')` (colonne `fileName`), dans un try/catch.

## Limites à connaître (et à dire à l'utilisateur avant de promettre)
- **Identité** : un widget ne connaît pas la personne connectée (ni nom ni courriel). Un formulaire « personnel » se fait par une liste déroulante de noms ; restreindre la modification à ses propres lignes relève des règles d'accès de Grist (service informatique), pas du widget.
- **Mémoire** : pas de `localStorage`, de cookies ni d'`indexedDB` dans le cadre isolé du Widget Creator. Les options du widget (`grist.setOption`) sont communes à tous les utilisateurs : ne pas s'en servir pour des préférences personnelles.
- **Pas de nouvelle fenêtre** ni de lien qui s'ouvre ailleurs ; `fetch` seulement vers des services qui l'autorisent (CORS).
- **Colonnes** : le widget ne reçoit que les colonnes visibles ; en accès complet, `fetchTable` lit tout.

## Règles d'écriture
- Première ligne : `<script src="grist-plugin-api.js"></script>`, telle quelle (Grist fournit le fichier).
- Pas de `alert`, `confirm`, `print` (cadre isolé) : messages dans la page, zone `role="status"`.
- **Échapper toute valeur venant des données** (`esc()`), y compris les nombres et les compteurs : Grist accepte du texte dans une colonne numérique, et un widget à accès complet qui exécuterait ce texte donnerait la main sur tout le document (XSS stockée). Le test `tests/test_securite.py` piège tous les champs et doit passer.
- **Bibliothèques extérieures vérifiées** : balise `<script>` avec `integrity` (SRI) et `crossorigin`, ou, pour un module chargé par `import()`, la fonction `importerVerifie()` de l'analyseur (empreinte SHA-384 contrôlée avant exécution). Mieux encore : héberger les fichiers en interne, en gardant les empreintes.
- **Couleurs venant des données** (colonne « couleur » d'un référentiel) : ne jamais les insérer telles quelles dans un attribut `style` ; n'accepter qu'un code hexadécimal (`/^#[0-9a-fA-F]{3,8}$/`) et sinon une couleur par défaut. Sinon une valeur comme `red;background-image:url(https://…)` fait partir une requête vers l'extérieur à chaque affichage.
- **Aucune autre sortie réseau** que la bibliothèque et le serveur Grist lui-même ; pas de `localStorage`, pas de cookie ; jeton d'API en lecture seule quand c'est possible.
- Couleurs : celles de l'organisation, rangées dans les variables CSS en tête de chaque widget (les modèles utilisent bleu foncé #283583, turquoise #44BDD0, saumon #ED6E6C pour retard et critique, jaune #FAB40A pour « à surveiller ») ; variables de thème Grist pour le fond et le texte (mode sombre).
- Sélection intégrée (liste déroulante) plutôt qu'un tableau lié ; choix par défaut utile (ex. commission la plus proche, contrôle le plus récent avec un rapport).
- Le widget qui écrit : marquer ce qui est « déjà enregistré », éviter les doublons, dire ce qui a été écrit.
- Mentionner la version du widget dans ce qu'il écrit (`Suite : Source …, produit avec le widget vX.Y`).

## Adapter un modèle
- Renommer les tables et colonnes lues (`fetchTable('…')`, `x.Colonne`) ; garder la structure.
- Le cœur d'analyse de `analyseur-pdf.html` (bloc `AnalyseCoeur`) est générique (rapports de contrôle) : les règles de détection, de gravité et les sections écartées sont des expressions régulières en tête du bloc, à ajuster au type de documents.
- `carte-etiquettes.html` : colonnes `Nom`, `Latitude`, `Longitude` + compteurs pour la couleur ; fond Plan IGN de la Géoplateforme (France, `data.geopf.fr/wmts`, couche `GEOGRAPHICALGRIDSYSTEMS.PLANIGNV2`) et OpenStreetMap au choix ; hors de France, garder OpenStreetMap seul.

## Tester avant de poser
`python3 scripts/tester_widget.py widget.html donnees.json [--ancien] [--capture sortie.png] [--cliquer SELECTEUR]`
- `donnees.json` : `{"NomTable": {"id": [...], "Colonne": [...]}, ...}` au format de `fetchTable` (colonnes).
- `--ancien` : retire les fonctions récentes du navigateur (voir `compatibilite-navigateurs.md`).
- Le script signale les erreurs JavaScript, le texte affiché et les lignes créées. Le Grist simulé **garde les écritures** : après une création, `fetchTable` et `onRecords` voient la nouvelle ligne, ce qui permet de tester un formulaire qui enregistre puis réaffiche.
- Vérifier la syntaxe : `node --check` sur chaque bloc `<script>` (le script le fait).
