# construire-base-grist

![Deux points de départ, partir de zéro ou moderniser une base existante, mènent à un prototype en données fictives, installé dans votre Grist, alimenté avec vos données sur votre poste, puis qui évolue : l'assistant travaille sur une copie sans données et les changements sont reportés avec sauvegarde et contrôle](docs/images/visuel-appel.svg)

Une **méthode pour assistant IA**, compatible avec tout assistant (Claude, ChatGPT, Le Chat, Copilot, modèle local) ou utilisable sans assistant, pour qu'un agent **non informaticien** remplace ses tableurs partagés et ses fichiers éparpillés par une vraie base de données [Grist](https://www.getgrist.com/) : conçue à partir de ses besoins, testée avec des **données fictives**, installée dans l'instance de son organisation, puis alimentée avec ses **données réelles**, traitées sur son poste.

> Règle d'or : ce que l'agent doit faire ou décider est écrit pour lui ; ce qui relève de l'informatique est rassemblé dans une fiche à transmettre au service informatique.

Née d'un cas réel dans une collectivité : une trentaine de fichiers Excel de suivi de maintenance remplacés par une base unique, avec tableau de bord, carte, formulaire de saisie, analyseur de rapports PDF intégré et un guichet qui sert de porte d'entrée unique aux utilisateurs.

## Deux points de départ
- **Partir de zéro** : une réunion, des tableurs, des captures d'écran, un formulaire vide, des courriels ou une simple idée suffisent.
- **Moderniser une base Grist existante** : sa structure suffit (le fichier .grist vidé de ses lignes). La skill repère les défauts (colonnes répétées « Atelier 1 … Atelier 30 », table fourre-tout, calculs saisis à la main), propose une structure logique avec des menus et sous-menus, **réécrit les widgets sans perdre une fonction**, puis fournit un outil pour reprendre les données sur le poste et un guide pas à pas pour la personne qui importe.

Dans les deux cas : prototype en données fictives, installation dans l'instance de l'organisation, puis données réelles traitées sur le poste.

## Cartes et tableaux de bord
Les captures ci-dessous viennent de deux cas réels, rejoués sur des **données fictives**.

**Situer ce qu'on suit.** Toute table qui porte un lieu devient une carte : noms toujours lisibles sans se chevaucher, couleur selon l'état (en retard, à surveiller, à jour), clic pour le détail. Fond Plan IGN ou OpenStreetMap.

![Carte de sites : noms lisibles sans chevauchement, couleur selon l'état des contrôles, légende](docs/images/carte-sites-etiquettes.png)

**Filtrer et comprendre l'activité.** Carte des ateliers : période, statut, médiateur, atelier ; taille du rond selon le nombre de séances ; liste des séances au clic, qui sélectionne la ligne dans Grist. Une simple liste de communes suffit : les coordonnées des mairies viennent de data.gouv.fr (fournies pour un département, méthode donnée pour les autres départements).

![Carte des ateliers : panneau de filtres, ronds proportionnels au nombre de séances, message « Aucune séance à venir : la carte montre les 12 derniers mois »](docs/images/carte-ateliers.png)

**Un tableau de bord qui répond aux questions.** Chiffres clés, évolution mois par mois, répartitions ; chaque titre énonce ce qu'il faut retenir, chaque graphique se lit aussi en tableau, les filtres (année, territoire, atelier) s'appliquent partout.

![Tableau de bord des ateliers : six chiffres clés, séances et présents par mois, statut des séances, présents par séance, premières participations](docs/images/tableau-de-bord-ateliers.png)

**Une carte vide dit pourquoi.** Séances toutes passées, communes sans coordonnées, colonnes masquées, réseau qui bloque la bibliothèque de carte : la carte l'explique, bascule d'elle-même sur une période utile ou affiche les lieux en liste.

![Quatre cas de la carte : séances à venir ; bascule automatique sur les 12 derniers mois ; séances sans position, avec l'endroit où les renseigner ; bibliothèque bloquée, liste de secours](docs/images/carte-vide-dit-pourquoi.png)

**Des chiffres et des cartes pour n'importe quelle table** (modèle `indicateurs.html`) : équipements et échéances de contrôle, anomalies, subventions, dossiers, bénéficiaires… Le widget **lit la structure de la table** et reconnaît seul la commune, y compris à travers une table liée (« Site › Commune »), les dates, l'échéance, les catégories, les nombres et les alertes (« En retard », « Critique », échéance dépassée). On corrige d'un clic dans l'onglet « Réglages », gardé dans le widget.
- **Tableau de bord** : chiffres clés, évolution, échéances à venir, répartitions qui filtrent tout d'un clic, lignes en alerte.
- **Cartes** : indicateur au choix par commune, intercommunalité, canton ou découpage de l'organisation (nombre, pour 1 000 habitants, part en %), communes sans ligne et éloignement, **carte des lieux** dont les noms restent lisibles.
- **Mêmes protections** que les statistiques d'activité : secret statistique si les lignes décrivent des personnes, listes nominatives jamais dans le PDF, PDF A4 paysage sans bibliothèque.

![Tableau de bord d'un suivi de contrôles d'équipements : chiffres clés (contrôles, communes, jours de retard, pénalités, échéances dépassées), contrôles par mois, échéances à venir, répartitions par statut, famille et typologie de site](docs/images/indicateurs-tableau-de-bord.png)

![Carte des lieux : un point par site, orange s'il a un contrôle en alerte, vert sinon, taille selon le nombre de contrôles, noms affichés sans chevauchement ; classement des sites ayant le plus de contrôles en alerte](docs/images/indicateurs-carte-des-lieux.png)

![Onglet Réglages : la commune est reconnue dans la table des sites (« Site › Commune »), de même que la latitude et la longitude ; dates, échéance et nom du lieu reconnus automatiquement](docs/images/indicateurs-reglages.png)

**Des statistiques d'activité complètes, prêtes pour les élus** (modèle `statistiques.html`). Tableau de bord, intervenants, participants, territoires et cartes **colorées par commune, intercommunalité, canton ou secteur** : nombre ou taux pour 1 000 habitants, **zones blanches classées selon l'éloignement** à la commune d'accueil la plus proche, **bassin d'origine** des participants d'une commune d'accueil. Un bouton fabrique un **PDF A4 paysage** sans aucune bibliothèque.
- **Secret statistique** : aucun effectif de 1 à 4 personnes n'apparaît sur une carte.
- **Données nominatives** : elles s'affichent à l'écran mais n'entrent **jamais** dans le PDF.
- **Fond de carte** : celui de n'importe quel département se prépare en une commande à partir des données publiques (`preparer_territoire.py --dep 45`). La démonstration du dépôt est un territoire fictif.

![Tableau de bord statistique : six chiffres clés, onglets Intervenants, Participants, Territoires et Cartes, filtres par année, territoire, thème et intervenant](docs/images/statistiques-tableau-de-bord.png)

![Carte des zones blanches : communes d'accueil, communes sans séance à moins de 10 km, de 10 à 20 km ; classement des plus grandes communes sans séance avec leur distance ; part des communes sans séance par intercommunalité](docs/images/statistiques-zones-blanches.png)

![Page du PDF A4 paysage : chiffres clés, carte des séances par intercommunalité, légende, classement, notes de méthode et pied de page « données nominatives exclues »](docs/images/statistiques-pdf-carte.png)

Limites : la bibliothèque Leaflet et les tuiles des cartes à points viennent d'Internet, sauf hébergement interne (voir « Sécurité ») ; les cartes colorées et le PDF n'en ont pas besoin. Les distances sont à vol d'oiseau, pas des temps de trajet.

## À quoi ressemble un guichet
Le modèle fourni (`construire-base-grist/assets/widgets-modeles/guichet.html`), ici sur les **données fictives** de l'exemple. On l'adapte à sa base en ne modifiant que son bloc `CONFIG`.

Une seule page d'entrée : un encadré pour le nouvel arrivant, une recherche, les chiffres du jour, des actions dans les mots du métier. Et une **aide intégrée** : l'assistant « Une question ? » répond avec les mots de l'agent et ouvre la bonne action (sans IA ni connexion : la question reste dans le navigateur).

![Accueil du guichet avec l'assistant ouvert : à « j'ai vu un défaut sur une porte », il répond « Signaler une anomalie » et propose de l'ouvrir](docs/images/guichet-accueil.png)

Le bouton « ? Prise en main » ouvre une visite guidée de l'accueil et un guide imprimable. L'accueil ne s'ouvre seul qu'à la toute première utilisation. Tout est fabriqué à partir du bloc `CONFIG` (actions, situations, lexique) ; on ajoute seulement les questions propres au service.

![Visite guidée : l'écran s'assombrit, la recherche est éclairée et expliquée en une bulle](docs/images/guichet-visite.png)

« Importer un fichier Excel » : le fichier est lu sur le poste, tel qu'il est. Le guichet retrouve la ligne des titres, propose où va chaque colonne, puis montre ce qui sera écrit avant d'écrire. Un fichier importé deux fois n'écrit rien la seconde fois.

![Import d'un classeur Excel : feuille, ligne des titres, correspondance des colonnes, noms à rattacher, aperçu de ce qui sera écrit](docs/images/guichet-importer.png)

« Voir un site » : la fiche d'identité et tout ce qui s'y rattache, avec dans chaque rubrique le bouton de l'action utile.

![Voir un site : fiche d'identité, équipements, contrôles, anomalies](docs/images/guichet-voir.png)

« Importer un dossier entier » : tous les tableurs d'un dossier et de ses sous-dossiers sont lus sur le poste et classés ; ce qui est sûr est importé d'un coup, le reste est proposé fichier par fichier.

![Importer un dossier entier : bilan par état et par sous-dossier](docs/images/guichet-dossier.png)

La méthode pour en construire un : [`construire-base-grist/references/guichet.md`](construire-base-grist/references/guichet.md).

## Ce que fait la skill
0. **Repère le parcours** par une seule question : où vivra la base (Grist en ligne, auto-hébergé, instance mutualisée), avec quel assistant (en ligne, local, aucun).
1. **Questionne selon le point de départ** (transcription, **captures d'écran**, tableurs ou leur ligne d'en-têtes, fiches et formulaires vides, mails, dossiers de documents, exports, base existante, simple idée), une question à la fois, avec une proposition par défaut.
2. **Modélise** et fait valider une fiche de cadrage d'une page. Pour une base existante à moderniser : cartographie de la structure sans lire les valeurs, nouvelle structure, widgets réécrits et testés sur un banc (y compris sur un poste au réseau filtré).
3. **Construit** le prototype avec des données fictives (connecteur Grist, API ou à la main).
4. **Ajoute des widgets** testés : tableau de bord, formulaire, fiche, carte, analyseur PDF, et un **guichet** : une seule page d'entrée où l'on consulte, saisit, suit et **importe ses fichiers Excel, un par un ou par dossier entier (sous-dossiers compris)** (lus sur le poste, sans bibliothèque), qui écrit dans les vraies tables et refuse les doublons (deux vérifications, même quand deux personnes enregistrent la même chose au même instant).
5. **Fait tester** par l'utilisateur.
6. **Installe** le modèle dans l'instance cible : téléchargement sans historique, inspection, notice, fiche pour le service informatique.
7. **Reprend les données réelles** sur le poste, en partant du principe qu'elles sont de mauvaise qualité : modèles d'import, conversion des grilles calendrier, **contrôle et remise en forme avant l'import** (ce qui est sûr est corrigé seul ; une seule question par valeur douteuse, avec une proposition), import par l'interface de Grist ou par l'API, contrôles. Depuis une ancienne base de structure différente : outil HTML hors ligne qui fait un essai à blanc, un rapport sans noms et un fichier CSV par table, avec un guide pas à pas. L'assistant ne voit jamais ces données.

![Outil de reprise, essai à blanc sur une ancienne base fictive : chiffres clés, points à corriger et à vérifier avec leurs références, fichiers d'import dans l'ordre](docs/images/reprise-rapport-essai-a-blanc.png)

## Utiliser avec votre assistant IA
| Assistant | Comment |
|---|---|
| Claude (claude.ai, Claude Code, Cowork) | importer `construire-base-grist.skill` (*Releases*) ou copier le dossier `construire-base-grist/` dans les skills ; connecteur Grist conseillé |
| Assistants qui lisent le format Agent Skills | copier le dossier `construire-base-grist/` dans leur dossier de skills |
| ChatGPT (GPT personnalisé), Mistral Le Chat (agent), Copilot | coller `PROMPT-SYSTEME.md` dans les instructions, joindre les fichiers de `references/` comme connaissances |
| Modèle local (Open WebUI, AnythingLLM, LibreChat…) | même chose : instructions système + fichiers de `references/` en base de connaissances |
| Agents de code (Codex, Aider, Claude Code…) | lire `AGENTS.md` à la racine |
| Sans assistant | suivre `SKILL.md` ; lancer les outils avec les menus de `lanceurs/` |

## Maintenir une base en service sans que l'assistant lise les données
Une base adoptée continue d'évoluer : une formule à corriger, une colonne à ajouter, un widget à améliorer. L'assistant fait ce travail **sur une copie sans données** (« Dupliquer le document », case « Comme modèle »), remplie de données fictives ; il n'est jamais branché sur la base en service. La personne habilitée reporte ensuite les changements sur son poste avec `reporter_evolutions.py` :
1. **Comparer** la copie modifiée et la base, structure contre structure : le plan dit ce que le script reportera, ce qui reste à faire à la main, ce qui est laissé tel quel. Il ne contient aucune valeur des données.
2. **Simuler** sur la base en service : sauvegarde complète téléchargée, rien n'est écrit.
3. **Appliquer**, d'abord sur une copie de la base en service : inventaire de chaque table avant et après, colonne de secours quand une colonne saisie devient calculée, « ⚠ ARRÊT » si une ligne ou une valeur manque. Rien n'est supprimé ni renommé, les droits ne sont jamais touchés.

Un défaut qui n'apparaît qu'avec les vraies données se décrit sans les valeurs (le message d'erreur exact, « une date vide ») et se reproduit sur la copie. Détail : [`references/maintenance-base-en-service.md`](construire-base-grist/references/maintenance-base-en-service.md).

## Astuces
- **Faire diagnostiquer un classeur Excel avant de l'importer** : un prompt prêt à l'emploi pour faire fabriquer par votre assistant un outil local (un fichier HTML, sans Python ni installation) qui repère lignes masquées, filtres, totaux, formules en erreur, liens, dates « 1904 » et types mal saisis, corrige une copie et prouve qu'aucune valeur n'a été perdue. À utiliser avant l'étape 7 de la skill : [`docs/astuces/diagnostic-excel-avant-import.md`](docs/astuces/diagnostic-excel-avant-import.md).

## Les outils
| Script | Usage |
|---|---|
| `analyser_tableurs.py` | types, clés, listes de choix, fichiers à fusionner, colonnes répétées, **grilles calendrier** (`--sans-exemples` : aucune valeur affichée) |
| `analyser_structure.py` | à partir des seules lignes d'en-têtes collées et des noms de fichiers |
| `analyser_documents.py` | fiches, formulaires, mails, arborescences de dossiers |
| `analyser_formats.py` | JSON, XML, structure SQL, ODS |
| `valider_schema.py` | contrôles du modèle et plan de création |
| `creer_base_grist.py` | construction par l'API (simulation, certificat interne, fuseau) |
| `tester_widget.py` | test d'un widget dans un Grist simulé qui garde les écritures ; plusieurs navigateurs |
| `inspecter_grist.py` | contenu d'un .grist et, avant partage : historique, adresses de courriel, langue et fuseau |
| `modeles_import.py` | fichiers d'import vides et valeurs acceptées, à partir du modèle |
| `convertir_grille.py` | grille « personnes × jours » (avec ou sans matin / après-midi) → table d'événements |
| `preparer_import.py` | contrôle et remise en forme des CSV avant l'import, sur le poste et sans clé : corrige ce qui est sûr, propose une valeur pour chaque valeur douteuse, rapport sans données |
| `importer_grist.py` | import de CSV par l'API, contrôles avant écriture, références résolues, comptes vérifiés |
| `cartographier_grist.py` | structure d'une base existante et défauts repérés avant une refonte, sans lire les valeurs |
| `exporter_donnees_test.py`, `banc_widget.py` | banc d'essai d'un widget réécrit sur les données fictives (fiche, `fetchTable`, écritures ; `--bloquer` pour simuler un réseau filtré) |
| `compacter_widget.js`, `verifier_widgets.py` | réduire un gros widget avant de l'envoyer par le connecteur, puis vérifier le code enregistré |
| `assembler_outil_reprise.py`, `tester_outil_reprise.py` | fabriquer et tester l'outil local de reprise (HTML hors ligne, aucune requête réseau) |
| `preparer_territoire.py` | fond de carte d'un département pour les widgets indicateurs, statistiques et carte des séances (communes, population, intercommunalités, découpages de l'organisation ; données publiques) |
| `reporter_evolutions.py` | reporter dans la base en service les évolutions faites sur une copie sans données (structure contre structure, sauvegarde, simulation, inventaire avant et après, rien n'est supprimé ni renommé) |

**Lanceurs à double-cliquer** : `construire-base-grist/lanceurs/assistant-donnees.command` (Mac, Linux ; sinon `bash assistant-donnees.command`) et `assistant-donnees.bat` (Windows).

Python 3.9 ou plus ; `openpyxl` (tableurs), `python-docx` et `pypdf` (documents), `playwright` (test des widgets) : `pip install -r requirements.txt`.

## Tests
- `python3 -m pytest tests/ -q` : cas normaux, cas limites, confidentialité, non-régression, sécurité des widgets, relance d'une analyse sans doublon, guichet sans doublon (même chose écrite autrement, double clic, deux enregistrements simultanés), guichet complet (nouvel arrivant, « Voir », retour, suivi, import d'un classeur Excel, d'un CSV et de cellules collées), pages intégrées au guichet, reprise des données (conversion de grilles, modèles d'import, import par l'API contre un serveur simulé).
- `python3 tests/verifier.py` : parcours complet, dont les widgets sur Chromium, Firefox et WebKit.
- `tests/test_guichet_grist_reel.py` : le guichet dans un vrai Grist de test (import d'un classeur Excel, saisie, suivi, fiche) ; sauté sans les variables `GRIST_URL` et `GRIST_CLE`. Passé par l'auteur le 06/12/2026 sur un Grist auto-hébergé, avec Chromium.
- Non testé contre un vrai serveur : `creer_base_grist.py` et `importer_grist.py` (serveur simulé). Lanceur Windows non éprouvé en intégration continue.

## Sécurité
- Les widgets échappent toutes les valeurs affichées, y compris les nombres (Grist accepte du texte dans une colonne numérique) ; une couleur venant des données n'est acceptée qu'en code hexadécimal.
- Les bibliothèques chargées depuis un CDN sont vérifiées par empreinte SHA-384 et refusées si elles ont été modifiées.
- Ce qui sort du navigateur : le téléchargement des bibliothèques (sans données) et, pour la carte, les tuiles du fond de plan (elles révèlent la zone affichée). Aucune donnée de la base ni aucun document n'est envoyé ailleurs qu'au serveur Grist. Pour supprimer ces sorties : héberger les bibliothèques et un serveur de tuiles en interne.
- Le guichet dépose les fichiers joints sur le serveur Grist lui-même (jeton d'écriture), jamais ailleurs. Un tableur importé est lu dans le navigateur, par du code inclus dans le widget ; seules les lignes validées dans l'aperçu sont écrites, dans Grist.
- Les widgets ne créent aucun service à l'écoute ; ils tournent dans le navigateur de l'utilisateur. Ceux qui ont un accès complet doivent être relus avant usage avec des données réelles.
- Les scripts de reprise ne communiquent qu'avec l'instance Grist indiquée (`importer_grist.py`) ; les autres n'ouvrent aucune connexion.

## Données et confidentialité
- Prototype : **uniquement des données fictives**, dans Grist en ligne ou dans un document de test de l'instance.
- Données réelles : converties et importées sur le poste ; les rapports des scripts ne contiennent pas de noms ; les fichiers intermédiaires sont à supprimer après l'import. L'assistant en ligne ne demande jamais les fichiers de données.
- Un .grist téléchargé avec son historique garde d'anciennes valeurs et l'adresse des auteurs : télécharger sans historique avant tout partage (`inspecter_grist.py` le vérifie).

## Composants tiers
Voir `NOTICE-tiers.md` (pdf.js, Leaflet, fonds de carte IGN et OpenStreetMap, openpyxl, Playwright).

## Contribuer
Voir `CONTRIBUTING.md`. Publication pas à pas : `PUBLIER.md`. Ne jamais joindre de données réelles ni de captures non masquées.

## Licence
Licence publique de l'Union européenne **EUPL 1.2** depuis la version 2.1.0 (voir `LICENSE` ; texte français sur [EUR-Lex](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX:32017D0863)). Les versions antérieures (jusqu'à 2.0.0) restent disponibles sous licence MIT.
© 2026 Les contributeurs de construire-base-grist.
