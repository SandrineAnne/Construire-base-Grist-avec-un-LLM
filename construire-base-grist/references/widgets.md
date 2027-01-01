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
| `grist.onRecords(lignes)` (colonnes affichées) | **nom affiché** (texte) | objet `Date` (minuit UTC) | liste |
| … avec `{ expandRefs: false }` | `{ tableId: 'Sites', rowId: 12 }` | objet `Date` | liste |
| … avec `{ keepEncoded: true }` | nom affiché (texte) | `['d', secondes]` | `['L', id…]` |
| … avec les deux options | `['R', 'Sites', 12]` | `['d', secondes]` | `['L', id…]` |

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

## Quel modèle pour quel besoin
On part toujours d'un modèle de `assets/widgets-modeles/` et on ne règle que son bloc `CONFIG` (noms des tables et des colonnes, textes, couleurs) : ses protections et ses tests sont déjà faits.

| Besoin, dit par la personne | Modèle | Ce qu'il fait |
|---|---|---|
| Remplacer un tableau du menu, quel qu'il soit | `assets/ecrans/` (`ecrans.md`) | un écran par geste, un court réglage par page ; ajouter, corriger, retirer, annuler |
| « Où en est chaque demande ? », un statut et deux dates | `suivi.html` | un fil par demande, trois colonnes, relances, sujets qui reviennent |
| « Une seule page pour tout faire », plusieurs personnes saisissent | `guichet.html` | page d'entrée : consulter, saisir, suivre, importer un fichier ou un dossier ; aide intégrée ; aucun doublon |
| « Des chiffres », « un tableau de bord », « une carte », quelle que soit la table | `indicateurs.html` | reconnaît seul la commune (même dans une table liée), les dates, catégories, nombres, alertes ; tableau de bord, territoires, cartes, PDF |
| Une activité faite de séances et de participants | `statistiques.html`, `carte-seances.html` | statistiques d'activité prêtes pour les élus, zones blanches, bassin d'origine, PDF |
| « Qui est là quand ? », un planning d'équipe partagé dans Excel | `planning-equipe.html` | grille de l'équipe avec présents et effectif minimum, pose des jours en deux clics, tableau de bord des absences |
| Des lieux à situer, noms toujours lisibles | `carte-etiquettes.html` | carte à points sur fond Plan IGN ou OpenStreetMap |
| Un tableau de bord sur mesure d'un suivi d'équipements | `tableau-de-bord.html` | exemple complet (indicateurs, priorités, graphiques) à réécrire pour une autre base ; sinon `indicateurs.html` |
| Saisir sans passer par les tables | `formulaire-saisie.html` | formulaire à onglets (objet, événement, alerte), saisie annulable |
| Voir la fiche d'un objet choisi dans une liste | `fiche-selection.html` | fiche complète (exemple : préparer une commission de sécurité) |
| Tirer des anomalies de rapports PDF joints | `analyseur-pdf.html` | détection par règles dans le navigateur, validation humaine, écriture dans une table d'alertes |

## Adapter un modèle
- Renommer les tables et colonnes lues (`fetchTable('…')`, `x.Colonne`) ; garder la structure.
- Le cœur d'analyse de `analyseur-pdf.html` (bloc `AnalyseCoeur`) est générique (rapports de contrôle) : les règles de détection, de gravité et les sections écartées sont des expressions régulières en tête du bloc, à ajuster au type de documents.
- `carte-etiquettes.html` : colonnes `Nom`, `Latitude`, `Longitude` + compteurs pour la couleur ; message quand la carte est vide et liste de secours si Leaflet ne se charge pas (à garder) ; fond Plan IGN de la Géoplateforme (France, `data.geopf.fr/wmts`, couche `GEOGRAPHICALGRIDSYSTEMS.PLANIGNV2`) et OpenStreetMap au choix ; hors de France, garder OpenStreetMap seul.
- `indicateurs.html`, `statistiques.html`, `carte-seances.html` et `planning-equipe.html` : voir les sections suivantes.

## Statistiques et cartes de n'importe quelle table (`indicateurs.html`)
Le modèle à prendre dès qu'on veut des chiffres et des cartes sur une table, quelle qu'elle soit : équipements et échéances de contrôle, anomalies, subventions, dossiers, demandes, bénéficiaires. Même moteur et même rendu que les statistiques d'activité (cartes colorées, classements, secret statistique, PDF A4 paysage, effets), sans rien de propre aux séances. **Ne pas réécrire un tableau de bord ou une carte à la main : régler ce modèle.**
- **Il lit la structure de la table** (accès complet) : types, libellés des colonnes, et les **colonnes Référence, suivies jusqu'à la table liée** : la commune d'un contrôle est « Site › Commune », ses coordonnées « Site › Latitude ». Deux niveaux de tables sont suivis (Suivi → Sites → Communes). Sans accès complet, les rôles sont devinés d'après le contenu (une colonne Référence est alors un numéro : ajouter une colonne formule `$Site.Commune`).
- **Il reconnaît seul** : la commune (la plupart des valeurs sont des communes du fond de carte, par nom ou code INSEE ; « St » = Saint ; anciens noms par les alias), la date principale, l'**échéance** (« Échéance », « Prochain… », « Limite »), le nom de la ligne ou du lieu, la latitude et la longitude, jusqu'à six **catégories** (choix, références, peu de valeurs distinctes) et six **nombres** (« total » ; « moyenne » pour un taux, une durée, des jours), l'unité € d'un montant, et les **alertes** : échéance dépassée et valeurs parlantes (« En retard », « Critique », « Non conforme », « Manquant »…). Les lignes qui décrivent des **personnes** (colonne « Bénéficiaire », « Usager », « Prénom », « Date de naissance »…) passent en mode protégé.
- **Onglets** : tableau de bord (chiffres clés, évolution par mois ou par année, échéances à venir, répartitions cliquables qui filtrent tout, nombres par catégorie, lignes en alerte, remplissage des colonnes) ; territoires (intercommunalités, cantons, découpages de l'organisation, communes ; population, taux pour 1 000 habitants, nombres et alertes ; croisement catégorie × territoire ; valeurs de commune non reconnues) ; cartes (indicateur au choix par territoire : nombre, pour 1 000 habitants, part en % ; communes sans ligne et éloignement ; **carte des lieux** : un point par lieu, couleur selon l'alerte ou une catégorie, taille selon le nombre de lignes, noms affichés sans chevauchement ou toujours) ; détail (recherche dans les lignes) ; réglages.
- **Onglet « Réglages »** : rôle de chaque colonne, catégories, nombres (total ou moyenne), alertes à cocher, ce que représente une ligne (« équipement », « échéance de contrôle »), mode personnes ; gardé dans le widget (options Grist) pour tous les utilisateurs du document, « Revenir à la reconnaissance automatique » à tout moment. La liste des dates impossibles s'y trouve, avec la correction par l'humain (écrite au format de la colonne, puis relue).
- **Ce que l'assistant règle** : le bloc `CONFIG` pour figer ce que la personne a validé : `titre`, `organisation`, `source`, `logo`, `objet: { un, des }`, `colonnes` (`'Site.Commune'` ; `''` = automatique, `false` = aucune), `dimensions`, `mesures` (`{ col, l, agg: 'somme' | 'moyenne', unite }`), `alertes` (`{ l, col, valeurs: [...] }`, `{ l, col, avant: 'aujourdhui' }`, `{ l, col, sup: 30 }`, `{ l, col, vide: true }`), `personnes`, `couverture` (`false` retire la carte des communes sans ligne, peu parlante pour un inventaire). Une colonne du `CONFIG` absente de la table est ignorée sans erreur. Puis le **fond de carte** : `scripts/preparer_territoire.py --dep 45 --widget indicateurs.html` (lanceur, option 9).
- **Mode personnes** : effectifs de 1 à `seuil − 1` masqués sur les cartes et dans les tableaux par territoire, taux et moyennes masqués sous le seuil, pas de carte des lieux (un point par adresse permettrait de reconnaître quelqu'un), listes nominatives (lignes en alerte, détail) affichées à l'écran mais jamais dans le PDF.
- **Démonstration** (données fictives) : `?demo=equipements` (contrôles d'équipements reliés à des sites et à des communes par des colonnes Référence), `?demo=subventions` (sans la structure du document, rôles devinés), `?demo=personnes` (mode protégé).
- **Tests** : `tests/test_indicateurs.py` (rôles reconnus sur trois tables différentes, chiffres recalculés, réglages gardés et relus, structure illisible, alertes cochées, `CONFIG`, secret statistique, PDF, dates) et le test d'injection (valeurs, libellés de colonnes et tables liées piégés).

## Statistiques et cartes d'une activité (séances, ateliers, permanences, interventions)
Deux modèles issus de widgets utilisés en service, pour toute activité faite de séances, avec des participants et un lieu. Pour toute autre table : `indicateurs.html` (section précédente).
- **`statistiques.html`** : tableau de bord, onglets Intervenants, Participants (fiche d'une personne, parcours type), Territoires (intercommunalités, cantons, communes d'accueil et de résidence, flux habitation → accueil, communes sans séance, noms de communes à vérifier) et Cartes (indicateur par territoire, zones blanches classées par éloignement à vol d'oiseau, bassin d'origine d'une commune d'accueil). Bouton **PDF A4 paysage** sans bibliothèque (Helvetica, logo facultatif). Aucune dépendance : rien ne quitte le navigateur.
- **`carte-seances.html`** : les séances sur un fond IGN ou OpenStreetMap (Leaflet vérifié par empreinte), filtres de dates, statuts, intervenant et thème, regroupement par commune ou par regroupement du territoire, halo des séances des 7 prochains jours, liste de secours si la carte ne se charge pas.
- **Ce qu'on règle** : le bloc `CONFIG` en tête (titre, organisation et source pour le PDF, logo en `data:image/png;base64,…`, noms possibles de chaque colonne, libellés des onglets, seuil du secret statistique, année minimale d'une date), et le **fond de carte** : `scripts/preparer_territoire.py --dep 45 --widget statistiques.html --widget carte-seances.html` sur le poste (API publique Découpage administratif) ; `--geojson` hors ligne ; `--referentiel communes.csv --niveau canton=CANTON --niveau secteur=Secteur` pour ajouter les découpages de l'organisation (export CSV de la table de référence : code INSEE et colonnes de regroupement seulement). Les modèles sont livrés avec un territoire **fictif** (`--exemple`) et une démonstration : ouvrir le fichier avec `?demo=1`, ou `?demo=presence`.
- **Deux formes de table lues** : 1 ligne = 1 séance avec participants numérotés (`Participant_1`, `1_Presence`, `1_Ville_habitation`, `1_Tranche_age`, `1_Participation`… : la forme des anciens tableurs), ou **1 ligne = 1 présence** (une ligne par participant et par séance, la forme d'une base refondue) ; les deux donnent les mêmes chiffres (test). Une colonne Référence arrive comme un numéro : donner au widget une colonne formule qui renvoie le texte (`$Commune.Nom`).
- **Titres qui disent le résultat** (« Atelier le plus suivi : … »), sous-titre qui explique, bascule **Graphique / Tableau** sur chaque carte (lecture d'écran, copie), **filtres croisés** en cliquant une barre ou une ligne, valeurs non reconnues signalées (« présent », « réalisé »…).
- **Secret statistique** : sur les cartes, un effectif de personnes de 1 à `seuil − 1` (5 par défaut) n'est jamais affiché ; taux et moyennes masqués sous le seuil de séances ; mises en garde écrites (une zone blanche peut venir d'une commune mal saisie ; un taux sur une petite commune varie fort).
- **Données nominatives** : la fiche d'un participant et la liste des plus assidus s'affichent à l'écran mais **n'entrent jamais dans le PDF** (option `nominatif` d'une carte ; test : aucun nom dans le PDF décompressé). Une carte nouvelle qui nomme des personnes doit porter `nominatif: true`.
- **Dates à vérifier** : chaque date impossible ou invraisemblable est listée avec sa raison (jour et mois inversés, date zéro d'Excel, numéro de série, année incomplète…). L'humain saisit la date corrigée et valide : elle est écrite (en texte `AAAA-MM-JJ` si la colonne est en texte, en date sinon), puis **relue** ; une date encore douteuse est signalée.
- **Effets** (verre dépoli, apparitions, compteurs) : bouton « Effets », coupés si le système demande de réduire les animations et à l'impression ; le choix n'est pas mémorisé (un widget ne garde rien dans le navigateur).
- Défaut corrigé en reprenant ces widgets : la valeur et le sous-titre d'un chiffre clé étaient insérés sans échappement (« animé par » + nom de l'intervenant) ; le test d'injection l'a montré. Toute valeur d'un chiffre clé est maintenant échappée.

- **Une case vide n'est pas toujours `null`.** Dans un vrai Grist, une ligne ajoutée sans valeur pour une colonne Nombre, Entier ou Référence reçoit `0` (et `''` pour un texte) ; seul un `null` écrit explicitement reste vide. Tester `> 0` plutôt que `!== null` (« un montant est-il saisi ? »), et écrire `null` dans les colonnes numériques qu'on veut laisser vides, sinon l'utilisateur voit « 0,00 € ». Le Grist simulé des tests renvoie `null` : seule la recette en vrai Grist montre l'écart (cas réel : des pénalités calculées à 0 € au lieu de « montant à renseigner »).
- **Lire un PDF avec pdf.js « consomme » le tampon** (il est transféré, puis inutilisable : « detached ArrayBuffer »). Calculer l'empreinte du fichier ou toute autre lecture **avant**, ou passer une copie (`tampon.slice(0)`).

- **Ouvrir une pièce jointe depuis un widget** : jeton `grist.docApi.getAccessToken({ readOnly: true })` (il expire en quelques minutes : le redemander), puis `fetch(baseUrl + '/attachments/' + id + '/download?auth=' + jeton)` → `blob` → `URL.createObjectURL`. Afficher une photo depuis cette adresse et l'agrandir dans le widget ; télécharger un PDF par un lien `download` sur cette adresse. **Ne pas compter sur un nouvel onglet** (`target="_blank"`, `window.open`) : sur une instance réelle, le cadre du widget n'avait pas `allow-popups` (`allow-scripts allow-modals allow-downloads allow-forms`), et rien ne s'ouvre, sans erreur.
- **Tester qu'une image est affichée** : `img.complete` vaut `true` pour une image **sans adresse** ; attendre une adresse posée et `naturalWidth > 0`, sinon le test conclut trop tôt (cas réel : un contrôle en échec à tort, puis réussi).
- **Lire une liste de références ou de pièces jointes** : l'API REST renvoie `["L", 12, 13]`, le point d'accès SQL renvoie `[12,13]` (texte JSON, sans `"L"`). Ne garder que les nombres.
- **Ce que le cadre d'un widget ne sait pas faire** (`sandbox="allow-scripts allow-modals allow-downloads allow-forms"`) : ouvrir un onglet, changer d'adresse, ouvrir une autre page de la base, garder quelque chose d'une visite à l'autre. Ne pas écrire « cliquer pour aller à la page X » : dire le nom de la page, ou faire le geste sur place.
- **Afficher une page extérieure dans un widget** : une `iframe` dans un `<dialog>` fonctionne, et les deux pages se parlent par `postMessage`. L'origine reçue vaut « null » : contrôler `e.source === iframe.contentWindow`, donner une forme fixe aux messages, limiter la longueur du texte rendu. Rien ne part sur le réseau. Dire d'où vient la page, et prévoir le cas où elle ne s'ouvre pas.
- **Un message dans une fenêtre ouverte** (`showModal`) : tout ce qui est hors de la fenêtre est inerte. Un bouton « Annuler » placé dans la page ne se clique plus : déplacer la zone de message dans la fenêtre ouverte, puis la remettre à la fermeture.
- **Glisser-déposer** : dans Firefox, un `<button>` ne se glisse pas. Mettre `draggable` sur l'élément de liste et un `div role="button" tabindex="0"` dedans, avec Entrée et Espace. Offrir toujours le même geste au clavier, dans la fiche.
- **64 Ko par widget** par le connecteur (pas dans un `.grist`, ni en collant le code à la main) : si la page dépasse, raccourcir avec terser (deux ou trois passes), retirer les commentaires, et surtout **en faire deux pages** quand elles répondent à deux questions.
- **L'ouvrir pour de vrai avant de dire « en ligne »** : relire le code enregistré ne suffit pas. Si le document n'est plus public, l'essai sans compte affiche « Accès refusé » : le dire à la personne, elle seule règle le partage.

## Suivre des demandes : le modèle `suivi.html`
Pour tout ce qui arrive, attend, puis se termine : demandes de communes, signalements, dossiers, anomalies, réservations. À proposer dès qu'une base a un statut et deux dates.
- **Ce que la page montre** : une phrase (« 12 questions en cours, dont 1 en retard et 1 à relancer »), **un fil par demande** du jour d'arrivée au jour de réponse, trois colonnes (à faire, attend l'autre, terminé), les sujets qui reviennent. Un clic ouvre la fiche : le parcours de la demande, la réponse, les réponses déjà données sur le même sujet.
- **Ce qu'on règle** : le bloc `CONFIG` seulement (table, colonnes, états, délais, textes). Sans état d'attente, la colonne disparaît ; une colonne Texte ou Choix remplace une Référence. Accès « complet » au document. Essayé avec une base de demandes et une base d'anomalies, Chrome et Firefox.
- **Les règles à garder** :
  - une demande qui attend l'autre a **une date de relance** ; à cette date elle remonte, avec le message prêt à copier. Sans date, elle s'oublie ;
  - « terminé » exige un texte : c'est lui qu'on retrouvera la prochaine fois ;
  - **relire la ligne avant d'écrire** : si un collègue l'a changée, ne rien écraser et garder le texte saisi ;
  - chaque geste **s'annule d'un clic** ; un texte commencé ne se perd pas en fermant ;
  - le délai affiché est la **médiane de l'équipe**. Jamais par personne, et aucun classement des demandeurs ;
  - une ancienne réponse **prévient** si la règle a changé depuis (table des changements, date d'effet postérieure à la réponse) ;
  - ne pas y noter ce qui ne doit pas laisser de trace (nom d'agent, santé, situation de danger) : le refuser dans la page où l'on saisit.
- **Avant de le poser, demander ce qui existe** : beaucoup de services ont déjà un logiciel de suivi. Ne pas le refaire : question à poser au cadrage (`questionnaire.md`, 7 bis).

## Répondre pendant la frappe (barre de recherche en tête d'une base)

Quand des personnes répondent au téléphone, la base commence par **une seule barre**. On tape deux mots, la bonne fiche s'affiche avec son essentiel, sans clic.

- **La fiche d'abord, entière** : les cas (« fonctionnaire », « contractuel »…), puis les étapes avec leur source. Jamais une liste de titres à ouvrir. Autour, sur une seconde colonne : documents, réponses déjà données, autres fiches.
- **Rien trouvé : le dire**, et vider la zone. Une ancienne réponse qui reste affichée trompe plus qu'une page vide. À essayer : taper une question connue, puis un mot sans réponse.
- **Comparer sans accent, sans majuscule**, avec les mots des gens (« enfant malade » mène à « absence pour la famille ») et les fautes courantes. Viser moins de 40 ms par frappe : préparer l'index une fois, au chargement.
- **Deux sujets dans une phrase** : « Ladon arrêt maladie » donne la commune et la fiche.
- **Beaucoup de contenu public** (fiches, modèles) : un fichier JSON publié à côté, lu une fois avec `fetch`, évite de recopier des centaines de lignes dans la base. Le site doit autoriser la lecture depuis ailleurs (GitHub Pages le fait). Prévoir le message quand il est injoignable. Jamais de donnée interne dans ce fichier.
- **Ordre d'arrivée** : le fichier peut arriver avant les tables, ou après. Ne rien calculer tant que les deux ne sont pas là, et essayer avec une base lente (retarder `fetchTable` de 700 ms dans le Grist simulé).
- **Un lien ne s'ouvre pas** depuis un widget : copier l'adresse et le dire.

## Un prompt d'expert, rempli par la base

Pour une question que la base ne sait pas trancher : une table `Prompts_experts` (Ordre, Prompt, Quand s'en servir, Texte, Clé) et une page qui remplit les mots entre accolades (`{question}`, `{fiche}`, `{textes}`…) puis copie le tout. Le widget n'appelle aucune IA.

- **Les règles communes sur une seule ligne** (`{regles}`), reprises par tous les prompts : jamais de mémoire, sources ouvertes, arrêt si l'IA n'y a pas accès, lecture entière, avis contraire montré, niveau de certitude, aucun nom.
- **Une chaîne complète** : analyser, faire contrôler dans une conversation neuve, relire, écrire la réponse simple. La personne décide.
- **Ce qui part est écrit** : la page liste ce que le prompt contient déjà, retire le nom de l'organisme concerné et refuse un nom de personne.
- **Le remplacement se fait par une fonction**, pas par une chaîne : un « $& » dans une question abîmerait le texte.
- **Essayer le prompt sur un vrai cas difficile avant de le livrer.** L'essai trouve souvent un oubli dans la base elle-même.

## Planning d'équipe (`planning-equipe.html`)
Remplace le tableau Excel partagé où chacun colorie ses cases (agents en lignes, jours en colonnes, matin et après-midi). Un seul widget, trois onglets, posé sur la table du planning avec l'accès complet :
- **Planning de l'équipe** : le mois en grille, regroupé par équipe ; sur la ligne de chaque équipe, le nombre de présents du jour, **en rouge sous l'effectif minimum** ; week-ends, jours fériés (calculés) et fermetures hachurés, vacances soulignées ; un point de couleur pour une demande pas encore validée. Cliquer une case ouvre la saisie sur ce jour.
- **Poser des jours** (« Poser mes jours », en trois temps : qui êtes-vous, quels jours, quoi) : choisir son nom (liste : le widget ne connaît pas la personne connectée), cliquer ou glisser sur le calendrier, choisir journée, matin ou après-midi, puis le code ; le solde de congés et l'effet de la saisie sont affichés. **Aucun doublon** : une ligne par agent et par jour, table relue avant d'écrire et après (deux saisies simultanées du même jour sont réunies, la plus ancienne reste, les demi-journées de chacun sont gardées) ; chaque saisie de la session s'annule d'un clic.
- **Tableau de bord** : congés par mois et par statut, taux d'absence, familles de codes, équipes, **jours en tension**, soldes à suivre.

Structure attendue : `assets/exemples/schema-planning-equipe.json` (Équipes, Codes, Agents, Calendrier facultatif, Planning : une ligne par agent et par jour avec Matin et Après-midi). Les noms se règlent dans `CONFIG` (plusieurs noms possibles par colonne : `Equipe`, `Pole`, `Service`…) ; une base où l'agent, le code ou la date sont écrits en texte fonctionne aussi, le widget écrit alors des textes. Familles qui comptent comme absents, famille décomptée du solde, droits par défaut, statuts proposés à la saisie : `CONFIG`. Consultation seule : `saisie: false`. Une consigne propre au service sous le titre de « Poser mes jours » (« Pensez à les déposer ensuite dans le logiciel RH ») : `aideSaisie`. Les couleurs des codes ne sont acceptées qu'en code hexadécimal.

Reprise de l'Excel existant : `scripts/convertir_grille.py planning.xlsx --annee 2026 --col-personne Agent --col-groupe Equipe --col-matin Matin --col-apres-midi Apres_midi --col-precision Precision` (diagnostic, essai, conversion), puis `preparer_import.py`. Exemple fictif : `assets/exemples/planning-excel-fictif.xlsx`.

Points à dire à la personne : les codes d'absence pour raison de santé sont visibles de toute l'équipe si on les crée ; préférer un code « Absence » générique et en parler au délégué à la protection des données. Démonstration : `?demo=1` (données fictives, écritures en mémoire). Tests : `tests/test_planning.py` et le test d'injection.

## Tester avant de poser
`python3 scripts/tester_widget.py widget.html donnees.json [--ancien] [--capture sortie.png] [--cliquer SELECTEUR]`
- `donnees.json` : `{"NomTable": {"id": [...], "Colonne": [...]}, ...}` au format de `fetchTable` (colonnes).
- `--ancien` : retire les fonctions récentes du navigateur (voir `compatibilite-navigateurs.md`).
- Le script signale les erreurs JavaScript, le texte affiché et les lignes créées. Le Grist simulé **garde les écritures** : après une création, `fetchTable` et `onRecords` voient la nouvelle ligne, ce qui permet de tester un formulaire qui enregistre puis réaffiche. `applyUserActions` est simulé de la même façon (tout ou rien) et refuse une colonne inconnue, comme Grist.
- Pour un widget qui écrit, tester aussi la relance : traiter, enregistrer, relancer (un résultat corrigé, un décoché), enregistrer : aucune ligne en double, la ligne suivie est gardée (exemple : `tests/test_relance_sans_doublon.py`).
- Vérifier la syntaxe : `node --check` sur chaque bloc `<script>` (le script le fait).
