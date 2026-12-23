# construire-base-grist

![Deux points de départ, partir de zéro ou moderniser une base existante, mènent à un prototype en données fictives, installé dans votre Grist, alimenté avec vos données sur votre poste, puis qui évolue : l'assistant travaille sur une copie sans données et les changements sont reportés avec sauvegarde et contrôle](docs/images/visuel-appel.svg)

Une **méthode pour assistant IA** qui permet à un agent **non informaticien** de remplacer ses tableurs partagés et ses fichiers éparpillés par une base de données [Grist](https://www.getgrist.com/) **cousue main** : pensée à partir de ce qu'il doit suivre, testée avec des **données fictives**, installée dans l'instance de son organisation, alimentée avec ses **données réelles** traitées sur son poste, puis entretenue par ses gestionnaires **sans que l'assistant lise une seule donnée**.

Elle fonctionne avec tout assistant (Claude, ChatGPT, Le Chat, Copilot, modèle installé localement) ou sans assistant.

> **Règle d'or** : ce que l'agent doit faire ou décider est écrit pour lui, en mots simples ; ce qui relève de l'informatique est rassemblé dans une fiche à transmettre au service informatique.

Née d'un cas réel dans une collectivité : une trentaine de fichiers Excel de suivi de maintenance remplacés par une base unique, avec une page d'entrée pour tous, des tableaux de bord, des cartes, un formulaire de saisie et un analyseur de rapports PDF.

## Ce que vous obtenez
- **Une base facile pour celles et ceux qui l'utilisent** : une seule page d'entrée (le « guichet ») avec des actions dans les mots du métier, une aide intégrée, des tableaux de bord qui répondent aux questions, des cartes lisibles, et aucun doublon possible.
- **Une base rigoureuse pour celles et ceux qui la gèrent** : une structure propre (une information à un seul endroit, des calculs à la place des saisies), des données reprises avec contrôle, des évolutions reportées avec sauvegarde, simulation et contrôle avant et après.
- **Vos données restent chez vous** : l'assistant construit avec des données fictives et ne lit que les messages des outils, qui ne contiennent aucun nom.

## Dix bases à ouvrir tout de suite
Subventions, aides aux étudiants et professionnels de santé, relation avec les communes (**un CRM**), achats-stock-budget (**un petit ERP**), bâtiments, ateliers, planning, conventions, prêt de matériel, véhicules. Données inventées, code complet fourni.

[![Six des dix bases : aides aux étudiants et professionnels de santé, subventions, relation avec les communes, achats-stock-budget, bâtiments, planning d'équipe](docs/images/bases-pretes.png)](docs/demonstrations.md)

**[Les essayer, voir toutes les possibilités, prendre le code →](docs/demonstrations.md)** Cinq minutes suffisent : télécharger un fichier, l'importer dans Grist, cliquer. La page dit aussi ce que ces bases ne remplacent pas (comptabilité, paie, facturation légale).

## Comment ça se passe
| Étape | Ce que vous faites | Ce que fait l'assistant |
|---|---|---|
| 1. Dire votre besoin | Répondre à une question à la fois ; chaque question vient avec une proposition | Résume tout sur une fiche d'une page ; rien n'est construit sans votre accord |
| 2. Essayer le prototype | Cliquer, saisir, critiquer | Construit la base avec des données fictives : tables, calculs, alertes, pages, guichet, tableaux de bord |
| 3. L'installer chez vous | Transmettre la fiche au service informatique | Prépare le modèle, sa notice et la fiche pour le service informatique |
| 4. Y mettre vos données | Lancer un outil sur votre poste, par un double-clic | Vous guide d'après les messages des outils, sans jamais voir vos données |
| 5. La faire vivre | Décrire ce qui ne va pas ou ce qui manque | Corrige et fait évoluer une copie sans données ; vous reportez les changements avec contrôle |

**Deux points de départ** :
- **Partir de zéro** : une réunion, des tableurs, des captures d'écran, un formulaire vide, des courriels ou une simple idée suffisent.
- **Moderniser une base Grist existante** : sa structure suffit (le fichier .grist vidé de ses lignes). La skill repère les défauts (colonnes répétées « Atelier 1 … Atelier 30 », table fourre-tout, calculs saisis à la main), propose une structure logique avec des menus et sous-menus, **réécrit les widgets sans perdre une fonction**, puis fournit un outil pour reprendre les données sur le poste et un guide pas à pas pour la personne qui importe.

## Des exemples de ce que vous obtenez
Toutes les captures viennent de cas réels rejoués sur des **données fictives**. Chaque exemple est un **modèle prêt à régler** : on ne modifie que son bloc `CONFIG` (noms des tables et des colonnes, textes).

### 1. Une seule porte d'entrée : le guichet
Une page d'accueil avec un encadré pour le nouvel arrivant, une recherche, les chiffres du jour et des actions dans les mots du métier : consulter, saisir, suivre, importer un fichier Excel ou un dossier entier. Tout se termine au guichet, sans chercher la bonne page. L'aide est intégrée : l'assistant « Une question ? » répond avec les mots de l'agent et ouvre la bonne action (sans IA ni connexion : la question reste dans le navigateur).

![Accueil du guichet avec l'assistant ouvert : à « j'ai vu un défaut sur une porte », il répond « Signaler une anomalie » et propose de l'ouvrir](docs/images/guichet-accueil.png)

<details><summary>Voir la visite guidée, l'import d'un fichier ou d'un dossier, la fiche d'un site</summary>

Le bouton « ? Prise en main » ouvre une visite guidée et un guide imprimable ; l'accueil ne s'ouvre seul qu'à la toute première utilisation.

![Visite guidée : l'écran s'assombrit, la recherche est éclairée et expliquée en une bulle](docs/images/guichet-visite.png)

« Importer un fichier Excel » : le fichier est lu sur le poste, tel qu'il est. Le guichet retrouve la ligne des titres, propose où va chaque colonne, puis montre ce qui sera écrit avant d'écrire. Un fichier importé deux fois n'écrit rien la seconde fois.

![Import d'un classeur Excel : feuille, ligne des titres, correspondance des colonnes, noms à rattacher, aperçu de ce qui sera écrit](docs/images/guichet-importer.png)

« Importer un dossier entier » : tous les tableurs d'un dossier et de ses sous-dossiers sont lus sur le poste et classés ; ce qui est sûr est importé d'un coup, le reste est proposé fichier par fichier.

![Importer un dossier entier : bilan par état et par sous-dossier](docs/images/guichet-dossier.png)

« Voir un site » : la fiche d'identité et tout ce qui s'y rattache, avec dans chaque rubrique le bouton de l'action utile.

![Voir un site : fiche d'identité, équipements, contrôles, anomalies](docs/images/guichet-voir.png)
</details>

Méthode : [`references/guichet.md`](construire-base-grist/references/guichet.md).

### 2. Un planning d'équipe à la place du tableau Excel partagé
« Qui est là quand ? » Le tableau où chacun colorie ses cases devient une grille par équipe : le nombre de présents s'affiche chaque jour, **en rouge sous l'effectif minimum** ; week-ends, jours fériés et fermetures sont grisés. On pose ses jours en deux clics, sans doublon possible, et le tableau de bord montre les congés par mois, le taux d'absence et les jours en tension. L'Excel existant se reprend avec un outil de conversion.

![Avant : le tableau Excel partagé, agents en lignes et jours en colonnes. Après : la même équipe dans Grist, avec le nombre de présents par équipe et les jours sous l'effectif minimum en rouge](docs/images/planning-avant-apres.png)

Chaque agent pose lui-même ses jours, en trois temps : qui êtes-vous, quels jours, quoi. Son solde de congés s'affiche, les week-ends, jours fériés et fermetures ne se sélectionnent pas, et l'effet sur le solde est annoncé avant d'enregistrer.

![Poser mes jours : 1. Qui êtes-vous ? (nom et solde de congés) ; 2. Quels jours ? (calendrier du mois, jours déjà posés en couleur, trois jours sélectionnés, week-ends et fermeture hachurés, vacances soulignées) ; 3. Quoi ? (journée entière, matin ou après-midi, codes rangés par famille)](docs/images/planning-poser-des-jours.png)

<details><summary>Voir la grille du mois et le tableau de bord</summary>

![Grille du mois regroupée par équipe : codes de chaque demi-journée, présents par équipe, jours sous l'effectif minimum en rouge, week-ends et jours fériés grisés](docs/images/planning-grille-equipe.png)

![Tableau de bord du planning : congés posés par statut, taux d'absence par mois, répartition par famille de codes, équipes, jours en tension, soldes à suivre](docs/images/planning-tableau-de-bord.png)
</details>

### 3. Des chiffres et des cartes pour n'importe quelle table
Équipements et échéances de contrôle, anomalies, subventions, dossiers, bénéficiaires… Le widget **lit la structure de la table** et reconnaît seul la commune (même dans une table liée : « Site › Commune »), les dates, l'échéance, les catégories, les nombres et les alertes (« En retard », « Critique », échéance dépassée). On corrige d'un clic dans l'onglet « Réglages ». Tableau de bord, cartes par commune, intercommunalité, canton ou découpage de l'organisation, carte des lieux, PDF A4 paysage.

![Tableau de bord d'un suivi de contrôles d'équipements : chiffres clés (contrôles, communes, jours de retard, pénalités, échéances dépassées), contrôles par mois, échéances à venir, répartitions par statut, famille et typologie de site](docs/images/indicateurs-tableau-de-bord.png)

<details><summary>Voir la carte des lieux et l'onglet Réglages</summary>

![Carte des lieux : un point par site, orange s'il a un contrôle en alerte, vert sinon, taille selon le nombre de contrôles, noms affichés sans chevauchement ; classement des sites ayant le plus de contrôles en alerte](docs/images/indicateurs-carte-des-lieux.png)

![Onglet Réglages : la commune est reconnue dans la table des sites (« Site › Commune »), de même que la latitude et la longitude ; dates, échéance et nom du lieu reconnus automatiquement](docs/images/indicateurs-reglages.png)
</details>

### 4. Des statistiques d'activité prêtes pour les élus
Pour une activité faite de séances et de participants (ateliers, permanences, interventions) : tableau de bord, intervenants, participants, territoires, cartes colorées, **zones blanches classées selon l'éloignement**, **bassin d'origine** des participants, et un **PDF A4 paysage**. Aucun effectif de 1 à 4 personnes n'apparaît sur une carte ; les données nominatives s'affichent à l'écran mais n'entrent jamais dans le PDF.

![Tableau de bord statistique : six chiffres clés, onglets Intervenants, Participants, Territoires et Cartes, filtres par année, territoire, thème et intervenant](docs/images/statistiques-tableau-de-bord.png)

<details><summary>Voir les zones blanches, le PDF et le tableau de bord d'origine</summary>

![Carte des zones blanches : communes d'accueil, communes sans séance à moins de 10 km, de 10 à 20 km ; classement des plus grandes communes sans séance avec leur distance ; part des communes sans séance par intercommunalité](docs/images/statistiques-zones-blanches.png)

![Page du PDF A4 paysage : chiffres clés, carte des séances par intercommunalité, légende, classement, notes de méthode et pied de page « données nominatives exclues »](docs/images/statistiques-pdf-carte.png)

![Tableau de bord des ateliers du cas d'origine : six chiffres clés, séances et présents par mois, statut des séances, présents par séance, premières participations](docs/images/tableau-de-bord-ateliers.png)
</details>

Le fond de carte de n'importe quel département se prépare en une commande à partir des données publiques (`preparer_territoire.py --dep 45`) ; la démonstration du dépôt est un territoire fictif.

### 5. Des lieux sur une carte, toujours lisibles
Toute table qui porte un lieu devient une carte : noms toujours lisibles sans se chevaucher, couleur selon l'état, clic pour le détail, fond Plan IGN ou OpenStreetMap. Une carte vide dit pourquoi (séances toutes passées, communes sans coordonnées, réseau qui bloque la bibliothèque) et propose une solution.

![Carte de sites : noms lisibles sans chevauchement, couleur selon l'état des contrôles, légende](docs/images/carte-sites-etiquettes.png)

<details><summary>Voir la carte des ateliers et les cas de carte vide</summary>

![Carte des ateliers : panneau de filtres, ronds proportionnels au nombre de séances, message « Aucune séance à venir : la carte montre les 12 derniers mois »](docs/images/carte-ateliers.png)

![Quatre cas de la carte : séances à venir ; bascule automatique sur les 12 derniers mois ; séances sans position, avec l'endroit où les renseigner ; bibliothèque bloquée, liste de secours](docs/images/carte-vide-dit-pourquoi.png)
</details>

Limites : la bibliothèque Leaflet et les tuiles des cartes à points viennent d'Internet, sauf hébergement interne (voir « Sécurité ») ; les cartes colorées et le PDF n'en ont pas besoin. Les distances sont à vol d'oiseau, pas des temps de trajet.

### 6. Vos données existantes reprises, sans que l'assistant les voie
Les données réelles sont rarement propres. Sur votre poste, les outils remettent en forme vos fichiers (grilles de planning comprises), corrigent seuls ce qui est sûr, posent une seule question par valeur douteuse avec une proposition, et produisent un rapport **sans aucune donnée** que l'assistant peut lire pour vous accompagner. Depuis une ancienne base, un outil en un seul fichier HTML fait un essai à blanc et prépare un fichier par table, avec un guide pas à pas.

![Outil de reprise, essai à blanc sur une ancienne base fictive : chiffres clés, points à corriger et à vérifier avec leurs références, fichiers d'import dans l'ordre](docs/images/reprise-rapport-essai-a-blanc.png)

**Sans Python, dans le navigateur.** Trois pages qui s'ouvrent par un double-clic, sans installation ni connexion. **Préparer un import Grist** remplit une base neuve : toutes les tables sont contrôlées ensemble, les liens entre elles compris, et ressortent numérotées dans l'ordre d'import. L'**Atelier Excel** réunit six outils pour préparer un tableur, puis pour vérifier après coup que rien ne s'est perdu. Le **Comparateur Grist et Excel** confronte le classeur au document Grist : colonnes reliées par leur titre ou à la main, valeurs vérifiées contre les listes de choix et les tables liées, lignes déjà présentes repérées, une décision par valeur douteuse, et un classeur prêt à importer avec la trace de chaque correction.

![Accueil de l'Atelier Excel : six tuiles, diagnostiquer un classeur, faire maigrir un fichier lourd, réparer un import CSV, découper un gros fichier, vérifier avant envoi, comparer deux fichiers](docs/images/atelier-accueil.png)

| À quel moment | Outil de l'Atelier | Ce que cela évite |
|---|---|---|
| Avant l'import | **Diagnostiquer** : accents cassés, espaces, doublons, dates et nombres écrits en texte, formules cassées | des valeurs rouges ou perdues dans Grist |
| Avant l'import | **Vérifier avant envoi** : cases obligatoires vides, courriels et SIRET mal formés | découvrir les manques une fois la base en service |
| Export d'un logiciel qui s'ouvre mal | **Réparer un import CSV** | des codes sans leur zéro initial, jour et mois inversés |
| Fichier trop lourd | **Alléger**, **Découper** | un envoi ou un import refusé |
| Après l'import | **Comparer** l'export de la table Grist avec le fichier d'origine | croire que tout est passé alors qu'il manque des lignes |

<details><summary>Voir une comparaison : ce qui a changé entre deux exports de la même table</summary>

![Comparaison de deux exports fictifs d'une table Grist : deux cellules modifiées, une ligne ajoutée, une ligne supprimée, avec la valeur avant et après](docs/images/atelier-comparer.png)
</details>

<details><summary>Voir la préparation d'un import de plusieurs tables</summary>

![Préparer un import Grist sur des fichiers fictifs : deux tables reconnues, points à décider, valeurs à rapprocher avec une proposition, ce qu'il faut regarder et où](docs/images/preparer-import.png)
</details>

![Comparateur Grist et Excel sur des fichiers fictifs : synthèse avec colonnes reliées, valeurs hors liste ou référentiel, valeurs de type incorrect, lignes déjà dans Grist et alertes](docs/images/comparateur-synthese.png)

<details><summary>La table de correspondance : une décision par valeur, propositions à cliquer</summary>

![Table de correspondance du comparateur : valeur Excel, méthode (même numéro, normalisé), propositions de Grist et valeur retenue modifiable](docs/images/comparateur-correspondance.png)
</details>

Méthode : [`references/reprise-donnees.md`](construire-base-grist/references/reprise-donnees.md) et [`references/reprise-ancienne-base.md`](construire-base-grist/references/reprise-ancienne-base.md). Sources et identité de votre organisation : [`outils-navigateur/`](outils-navigateur/README.md).

### Quel modèle pour quel besoin
| Ce que dit l'agent | Modèle |
|---|---|
| « Une seule page pour tout faire » | `guichet.html` |
| « Qui est là quand ? » | `planning-equipe.html` |
| « Des chiffres, une carte » sur n'importe quelle table | `indicateurs.html` |
| « Le bilan de nos ateliers pour les élus » | `statistiques.html`, `carte-seances.html` |
| « Voir nos sites sur une carte » | `carte-etiquettes.html` |
| « Saisir sans passer par les tables » | `formulaire-saisie.html` |
| « La fiche complète d'un site » | `fiche-selection.html` |
| « Tirer les anomalies des rapports PDF » | `analyseur-pdf.html` |
| « Mon fichier Excel est abîmé, trop lourd, mal importé », « est-ce que tout est bien passé dans Grist ? » | `outils-navigateur/atelier-excel.html` |
| « Remplir ma base neuve avec mes fichiers », plusieurs tables liées | `outils-navigateur/preparer-import-grist.html` |
| « Verser mon Excel dans la table existante, sans doublons » | `outils-navigateur/comparateur-grist-excel.html` |

Détail et réglages : [`references/widgets.md`](construire-base-grist/references/widgets.md).

## Pour les gestionnaires : faire vivre la base
Une base adoptée continue d'évoluer : une formule à corriger, une colonne à ajouter, un widget à améliorer, un nouveau besoin. L'assistant fait ce travail **sur une copie sans données** (« Dupliquer le document », case « Comme modèle »), remplie de données fictives ; il n'est jamais branché sur la base en service. La personne habilitée reporte ensuite les changements sur son poste avec `reporter_evolutions.py` (lanceur, option 8) :
1. **Comparer** la copie modifiée et la base, structure contre structure : le plan dit ce que l'outil reportera, ce qui reste à faire à la main, ce qui est laissé tel quel. Il ne contient aucune valeur des données.
2. **Simuler** sur la base en service : sauvegarde complète téléchargée, rien n'est écrit.
3. **Appliquer**, d'abord sur une copie de la base en service : inventaire de chaque table avant et après, colonne de secours quand une colonne saisie devient calculée, « ⚠ ARRÊT » si une ligne ou une valeur manque. Rien n'est supprimé ni renommé, les droits ne sont jamais touchés.

Un défaut qui n'apparaît qu'avec les vraies données se décrit sans les valeurs (le message d'erreur exact, « une date vide ») et se reproduit sur la copie. Les droits se donnent par profil (gestionnaire, chargé, lecteur, contributeur) et se testent avec un compte de chaque profil. Détail : [`references/maintenance-base-en-service.md`](construire-base-grist/references/maintenance-base-en-service.md) et [`references/evolution-sans-perte.md`](construire-base-grist/references/evolution-sans-perte.md).

## Démarrer avec votre assistant IA
| Assistant | Comment |
|---|---|
| Claude (claude.ai, Claude Code, Cowork) | importer `construire-base-grist.skill` (*Releases*) ou copier le dossier `construire-base-grist/` dans les skills ; connecteur Grist conseillé |
| Assistants qui lisent le format Agent Skills | copier le dossier `construire-base-grist/` dans leur dossier de skills |
| ChatGPT (GPT personnalisé), Mistral Le Chat (agent), Copilot | coller `PROMPT-SYSTEME.md` dans les instructions, joindre les fichiers de `references/` comme connaissances |
| Modèle local (Open WebUI, AnythingLLM, LibreChat…) | même chose : instructions système + fichiers de `references/` en base de connaissances |
| Agents de code (Codex, Aider, Claude Code…) | lire `AGENTS.md` à la racine |
| Sans assistant | suivre `SKILL.md` ; lancer les outils avec les menus de `lanceurs/` |

Ensuite, il suffit de dire : « Je voudrais remplacer notre fichier Excel de suivi par une base Grist », ou « Pars de la base subventions et adapte-la à mon service ».

## Astuces
- **Préparer un classeur Excel avant de l'importer** : dans quel ordre utiliser les outils, et ce que chacun ne fait pas : [`docs/astuces/diagnostic-excel-avant-import.md`](docs/astuces/diagnostic-excel-avant-import.md).

## Données et confidentialité
- Prototype : **uniquement des données fictives**, dans Grist en ligne ou dans un document de test de l'instance.
- Données réelles : converties et importées sur le poste ; les rapports des outils ne contiennent pas de noms ; les fichiers intermédiaires sont à supprimer après l'import. L'assistant en ligne ne demande jamais les fichiers de données.
- Base en service : l'assistant n'y est jamais branché ; il travaille sur une copie sans données.
- Un .grist téléchargé avec son historique garde d'anciennes valeurs et l'adresse des auteurs : télécharger sans historique avant tout partage (`inspecter_grist.py` le vérifie).
- Données sensibles (santé, social…) : en parler au délégué à la protection des données avant d'ouvrir la base à tous.

## Pour les personnes techniques
### Les outils
| Script | Usage |
|---|---|
| `analyser_tableurs.py` | types, clés, listes de choix, fichiers à fusionner, colonnes répétées, **grilles calendrier** (`--sans-exemples` : aucune valeur affichée) |
| `analyser_structure.py` | à partir des seules lignes d'en-têtes collées et des noms de fichiers |
| `analyser_documents.py` | fiches, formulaires, mails, arborescences de dossiers |
| `analyser_formats.py` | JSON, XML, structure SQL, ODS |
| `valider_schema.py` | contrôles du modèle et plan de création |
| `fabriquer_base.py` | base complète à partir d'un seul fichier : tables, formules, couleurs, guichet, tableaux de bord, menu, données fictives ; `--controle` sans réseau |
| `fiche_utilisateur.py` | fiche d'une page pour les utilisateurs de la base, modifiable et imprimable |
| `creer_base_grist.py` | construction des tables par l'API (simulation, certificat interne, fuseau) |
| `tester_widget.py` | test d'un widget dans un Grist simulé qui garde les écritures ; plusieurs navigateurs |
| `inspecter_grist.py` | contenu d'un .grist et, avant partage : historique, adresses de courriel, langue et fuseau |
| `modeles_import.py` | fichiers d'import vides et valeurs acceptées, à partir du modèle |
| `convertir_grille.py` | grille « personnes × jours » (avec ou sans matin / après-midi), comme un planning → une ligne par personne et par jour |
| `preparer_import.py` | contrôle et remise en forme des CSV avant l'import, sur le poste et sans clé : corrige ce qui est sûr, propose une valeur pour chaque valeur douteuse, rapport sans données |
| `importer_grist.py` | import de CSV par l'API, contrôles avant écriture, références résolues, comptes vérifiés |
| `cartographier_grist.py` | structure d'une base existante et défauts repérés avant une refonte, sans lire les valeurs |
| `exporter_donnees_test.py`, `banc_widget.py` | banc d'essai d'un widget réécrit sur les données fictives (fiche, `fetchTable`, écritures ; `--bloquer` pour simuler un réseau filtré) |
| `compacter_widget.js`, `verifier_widgets.py` | réduire un gros widget avant de l'envoyer par le connecteur, puis vérifier le code enregistré |
| `assembler_outil_reprise.py`, `tester_outil_reprise.py` | fabriquer et tester l'outil local de reprise (HTML hors ligne, aucune requête réseau) |
| `preparer_territoire.py` | fond de carte d'un département pour les widgets indicateurs, statistiques et carte des séances (communes, population, intercommunalités, découpages de l'organisation ; données publiques) |
| `reporter_evolutions.py` | reporter dans la base en service les évolutions faites sur une copie sans données (structure contre structure, sauvegarde, simulation, inventaire avant et après, rien n'est supprimé ni renommé) |

**Outils du navigateur** (`construire-base-grist/assets/outils-navigateur/`, sources dans `outils-navigateur/`) : `atelier-excel.html` (nettoyer, alléger, découper, vérifier, comparer des tableurs), `preparer-import-grist.html` (contrôler toutes les tables d'une base neuve, mêmes règles que `preparer_import.py`) et `comparateur-grist-excel.html` (comparer un classeur à un document .grist et préparer l'import) ; un seul fichier HTML chacun, sans installation, sans connexion. Assemblage à l'identité d'une organisation : `outils-navigateur/assembler_outil.py`.

**Lanceurs à double-cliquer** : `construire-base-grist/lanceurs/assistant-donnees.command` (Mac, Linux ; sinon `bash assistant-donnees.command`) et `assistant-donnees.bat` (Windows).

Python 3.9 ou plus ; `openpyxl` (tableurs), `python-docx` et `pypdf` (documents), `playwright` (test des widgets) : `pip install -r requirements.txt`.

### Tests
- `python3 -m pytest tests/ -q` : cas normaux, cas limites, confidentialité, non-régression, sécurité des widgets (valeurs, libellés et couleurs piégés), relance d'une analyse sans doublon, guichet sans doublon (même chose écrite autrement, double clic, deux enregistrements simultanés), guichet complet, pages intégrées, reprise des données, indicateurs (trois tables différentes, chiffres recalculés, réglages relus), statistiques, planning d'équipe (aucun doublon, saisies simultanées réunies, annulation, base « en texte »), report des évolutions, outils du navigateur (fichiers livrés à jour, empreintes, scénarios complets sur Chromium et Firefox, valeur piégée jamais exécutée, fichier produit sans formule).
- `python3 tests/verifier.py` : parcours complet, dont les widgets sur Chromium, Firefox et WebKit.
- Contre un **vrai Grist** de test, sautés sans les variables `GRIST_URL` et `GRIST_CLE` : `tests/test_guichet_grist_reel.py` (le guichet : import d'un classeur Excel, saisie, suivi, fiche) `tests/test_bases_types_grist_reel.py` (les dix bases fabriquées, puis essayées comme par un visiteur ; variables `GRIST_ESPACE` et `GRIST_ETAT` en plus) et `tests/test_chaine_grist_reel.py` (création de la base, préparation et import de fichiers mal tenus, report d'une évolution sans perte, comparaison de l'export avec le fichier d'origine). Passés le 23/12/2026 sur Grist 1.7.23 auto-hébergé, avec Chromium.
- Lanceur Windows : essayé en intégration continue dans une vraie console (menu, chemins avec espaces et accents, options 1, 4, 5 et 7) ; les options qui écrivent dans Grist (6 et 8) et celle du fond de carte (9) ne le sont pas.

### Sécurité
- Les widgets échappent toutes les valeurs affichées, y compris les nombres (Grist accepte du texte dans une colonne numérique) ; une couleur venant des données n'est acceptée qu'en code hexadécimal.
- Les bibliothèques chargées depuis un CDN sont vérifiées par empreinte SHA-384 et refusées si elles ont été modifiées.
- Ce qui sort du navigateur : le téléchargement des bibliothèques (sans données) et, pour la carte à points, les tuiles du fond de plan (elles révèlent la zone affichée). Aucune donnée de la base ni aucun document n'est envoyé ailleurs qu'au serveur Grist. Pour supprimer ces sorties : héberger les bibliothèques et un serveur de tuiles en interne.
- Le guichet dépose les fichiers joints sur le serveur Grist lui-même (jeton d'écriture), jamais ailleurs. Un tableur importé est lu dans le navigateur, par du code inclus dans le widget ; seules les lignes validées dans l'aperçu sont écrites, dans Grist.
- Les widgets ne créent aucun service à l'écoute ; ils tournent dans le navigateur de l'utilisateur. Ceux qui ont un accès complet doivent être relus avant usage avec des données réelles.
- Les scripts de reprise ne communiquent qu'avec l'instance Grist indiquée (`importer_grist.py`) ; les autres n'ouvrent aucune connexion.
- Les outils du navigateur interdisent toute connexion (`connect-src 'none'`), embarquent leurs bibliothèques (vérifiées par empreinte SHA-256 à l'assemblage), insèrent les valeurs des fichiers comme du texte, et produisent des classeurs sans aucune formule.

### Composants tiers
Voir `NOTICE-tiers.md` (pdf.js, Leaflet, fonds de carte IGN et OpenStreetMap, SheetJS, sql.js, JSZip, openpyxl, Playwright).

## Contribuer
Voir `CONTRIBUTING.md`. Publication pas à pas : `PUBLIER.md`. Ne jamais joindre de données réelles ni de captures non masquées.

## Licence
Licence publique de l'Union européenne **EUPL 1.2** depuis la version 2.1.0 (voir `LICENSE` ; texte français sur [EUR-Lex](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX:32017D0863)). Les versions antérieures (jusqu'à 2.0.0) restent disponibles sous licence MIT.
© 2026 Les contributeurs de construire-base-grist.
