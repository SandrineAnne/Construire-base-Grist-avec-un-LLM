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
- Écrire plusieurs choses d'un coup (ajouts, mises à jour, retraits) : une seule liste d'actions, `grist.docApi.applyUserActions([['AddRecord', 'Anomalies', null, {...}], ['UpdateRecord', 'Anomalies', id, {...}], ['BulkRemoveRecord', 'Anomalies', [id, id]]])` : tout passe ou rien ne passe, et un seul Ctrl+Z annule l'ensemble.
- Pièce jointe : `const j = await grist.docApi.getAccessToken({ readOnly: true }); fetch(j.baseUrl + '/attachments/' + id + '/download?auth=' + encodeURIComponent(j.token))`.
- Nom du fichier joint : `fetchTable('_grist_Attachments')` (colonne `fileName`), dans un try/catch.
- Déposer un fichier : `const j = await grist.docApi.getAccessToken({ readOnly: false }); const fd = new FormData(); fd.append('upload', fichier, fichier.name); const ids = await (await fetch(j.baseUrl + '/attachments?auth=' + encodeURIComponent(j.token), { method: 'POST', body: fd, headers: { 'X-Requested-With': 'XMLHttpRequest' } })).json();` puis écrire `['L', ids[0]]` dans la colonne. L'en-tête `X-Requested-With` est exigé par Grist (sans lui, « Failed to fetch »). Modèle : fonction `deposer` de `guichet.html`.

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
- **Une recherche au-dessus de chaque longue liste déroulante** (7 choix ou plus : sites, équipements, prestations, colonnes d'un fichier) : recopier tel quel `assets/widgets-modeles/recherche-listes.js` dans un `<script>` juste après celui de `grist-plugin-api.js`, comme dans les modèles. Il équipe tout seul chaque liste, même créée ou remplie plus tard : on tape quelques mots, dans le désordre, sans accents ni majuscules ; la liste se déplie avec les seuls choix qui conviennent ; Entrée choisit le seul restant, Échap vide la recherche ; le choix fait déclenche le `change` habituel, la vue n'a rien à adapter. Une liste qui a déjà sa propre recherche s'en dispense par l'attribut `data-sans-recherche`. Leçon d'un cas réel : l'utilisatrice l'a demandé « partout où il y a des listes déroulantes, c'est beaucoup plus confortable » ; `tests/verifier.py` refuse un modèle à listes qui n'a pas la copie exacte.
- Le widget qui écrit doit pouvoir être relancé sans créer de doublon (l'utilisateur se trompe, relance, double-clique) :
  - **relire la table juste avant d'écrire** (`fetchTable`) : une modification faite ailleurs (autre page, collègue) ne parvient pas toujours au widget ; comparer avec une clé tolérante (texte sans accents, sans majuscules ni espaces en trop) : même équipement et même nature, même événement et même date… ;
  - **refaire un traitement remplace le précédent, il ne s'y ajoute pas** : reconnaître ce que le widget a lui-même écrit (mention de la source et du widget), apparier un pour un avec le nouveau résultat (les plus ressemblants d'abord), mettre à jour ce qui correspond, retirer ce qui n'est plus retenu ;
  - **ne jamais toucher à ce qu'un humain a fait** : une ligne saisie à la main n'est ni modifiée ni retirée ; une ligne déjà suivie (statut changé, date de levée, commentaire ajouté) est gardée, et sa mise à jour conserve statut et commentaire ;
  - **annoncer avant d'écrire** combien de lignes seront ajoutées, mises à jour, retirées ou gardées, puis **dire ce qui a été écrit** ; tout écrire en une seule action (Ctrl+Z) ;
  - **un seul enregistrement à la fois** : un drapeau `occupe` (ou le bouton désactivé) pendant l'écriture, pour qu'un double clic n'écrive qu'une fois.
  - **vérifier encore après avoir écrit** quand deux personnes peuvent créer la même chose (saisie) : relire ; si une ligne plus ancienne porte la même clé, la compléter, retirer la sienne et le dire (« la plus ancienne reste », chacun ne retire que ce qu'il vient de créer).
  Le modèle `analyseur-pdf.html` applique ces règles à une analyse relancée (fonctions `rapprocher`, `bilan`, `enregistrer`), le modèle `guichet.html` à la saisie (fonctions `plan`, `enregistrer`, `verifierApres` ; `references/guichet.md`).
- **Une carte ou un tableau de bord vide dit toujours pourquoi**, en une phrase et avec l'endroit où agir : aucune ligne reçue, colonnes masquées dans le widget (`Colonnes visibles`), aucune coordonnée (où les renseigner), filtres trop étroits. Le filtre par défaut doit montrer quelque chose : « À venir » sur une base reprise ne montre rien (toutes les dates sont passées) ; s'il est vide à l'ouverture, basculer seul sur une période plus large et l'annoncer. Cas rencontré : une carte importée dans l'instance locale « ne ramenait aucune donnée » après la reprise, sans un mot d'explication.
- **Bibliothèque ou fond de carte bloqué** (réseau filtré, `cdnjs`, `data.geopf.fr`) : tester `typeof L === 'undefined'` et afficher les données en liste avec un message pour le service informatique ; compter les erreurs de tuiles (`tileerror`) et prévenir que le fond est indisponible. Le banc le vérifie : `banc_widget.py … --bloquer cdnjs.cloudflare.com` puis `--bloquer data.geopf.fr openstreetmap.org`.
- Mentionner la version du widget dans ce qu'il écrit (`Suite : Source …, produit avec le widget vX.Y`).

## Réécrire un widget existant (refonte d'une base)
Garder l'apparence et toutes les fonctions, ne réécrire que l'accès aux données ; colonnes de formule texte et JSON pour l'affichage et les listes liées ; banc d'essai sur les données fictives (`exporter_donnees_test.py`, `banc_widget.py`) ; gros code compacté avant l'envoi (`compacter_widget.js`) puis vérifié une fois enregistré (`verifier_widgets.py`). Détail : `refonte-base-existante.md`, parties 5 et 6.

## Adapter un modèle
- Renommer les tables et colonnes lues (`fetchTable('…')`, `x.Colonne`) ; garder la structure.
- Le cœur d'analyse de `analyseur-pdf.html` (bloc `AnalyseCoeur`) est générique (rapports de contrôle) : les règles de détection, de gravité et les sections écartées sont des expressions régulières en tête du bloc, à ajuster au type de documents.
- `carte-etiquettes.html` : colonnes `Nom`, `Latitude`, `Longitude` + compteurs pour la couleur ; message quand la carte est vide et liste de secours si Leaflet ne se charge pas (à garder) ; fond Plan IGN de la Géoplateforme (France, `data.geopf.fr/wmts`, couche `GEOGRAPHICALGRIDSYSTEMS.PLANIGNV2`) et OpenStreetMap au choix ; hors de France, garder OpenStreetMap seul.

- **Une case vide n'est pas toujours `null`.** Dans un vrai Grist, une ligne ajoutée sans valeur pour une colonne Nombre, Entier ou Référence reçoit `0` (et `''` pour un texte) ; seul un `null` écrit explicitement reste vide. Tester `> 0` plutôt que `!== null` (« un montant est-il saisi ? »), et écrire `null` dans les colonnes numériques qu'on veut laisser vides, sinon l'utilisateur voit « 0,00 € ». Le Grist simulé des tests renvoie `null` : seule la recette en vrai Grist montre l'écart (cas réel : des pénalités calculées à 0 € au lieu de « montant à renseigner »).
- **Lire un PDF avec pdf.js « consomme » le tampon** (il est transféré, puis inutilisable : « detached ArrayBuffer »). Calculer l'empreinte du fichier ou toute autre lecture **avant**, ou passer une copie (`tampon.slice(0)`).

- **Ouvrir une pièce jointe depuis un widget** : jeton `grist.docApi.getAccessToken({ readOnly: true })` (il expire en quelques minutes : le redemander), puis `fetch(baseUrl + '/attachments/' + id + '/download?auth=' + jeton)` → `blob` → `URL.createObjectURL`. Afficher une photo depuis cette adresse et l'agrandir dans le widget ; télécharger un PDF par un lien `download` sur cette adresse. **Ne pas compter sur un nouvel onglet** (`target="_blank"`, `window.open`) : sur une instance réelle, le cadre du widget n'avait pas `allow-popups` (`allow-scripts allow-modals allow-downloads allow-forms`), et rien ne s'ouvre, sans erreur.
- **Tester qu'une image est affichée** : `img.complete` vaut `true` pour une image **sans adresse** ; attendre une adresse posée et `naturalWidth > 0`, sinon le test conclut trop tôt (cas réel : un contrôle en échec à tort, puis réussi).
- **Lire une liste de références ou de pièces jointes** : l'API REST renvoie `["L", 12, 13]`, le point d'accès SQL renvoie `[12,13]` (texte JSON, sans `"L"`). Ne garder que les nombres.

## Tester avant de poser
`python3 scripts/tester_widget.py widget.html donnees.json [--ancien] [--capture sortie.png] [--cliquer SELECTEUR]`
- `donnees.json` : `{"NomTable": {"id": [...], "Colonne": [...]}, ...}` au format de `fetchTable` (colonnes).
- `--ancien` : retire les fonctions récentes du navigateur (voir `compatibilite-navigateurs.md`).
- Le script signale les erreurs JavaScript, le texte affiché et les lignes créées. Le Grist simulé **garde les écritures** : après une création, `fetchTable` et `onRecords` voient la nouvelle ligne, ce qui permet de tester un formulaire qui enregistre puis réaffiche. `applyUserActions` est simulé de la même façon (tout ou rien) et refuse une colonne inconnue, comme Grist.
- Pour un widget qui écrit, tester aussi la relance : traiter, enregistrer, relancer (un résultat corrigé, un décoché), enregistrer : aucune ligne en double, la ligne suivie est gardée (exemple : `tests/test_relance_sans_doublon.py`).
- Vérifier la syntaxe : `node --check` sur chaque bloc `<script>` (le script le fait).
