# Exemples : ce que chaque modèle sait faire

[Accueil](../README.md) · [Découvrir](decouvrir.md) · [Construire sa base](construire.md) · [Qui tient la base](gerer.md) · **Exemples** · [Onze bases à ouvrir](demonstrations.md) · [Technique](technique.md)

Toutes les captures montrent des **données inventées**. Chaque exemple est un **modèle prêt à régler** : on change les noms et les textes dans un seul bloc (`CONFIG`), jamais le reste du code.

## Quel modèle pour quel besoin
| Ce que dit l'agent | Modèle |
|---|---|
| « Personne ne comprend nos tableaux » | [des écrans à la place des tableaux](ecrans.md) (`assets/ecrans/`) |
| « Une seule page pour tout faire » | `guichet.html` |
| « Où en est chaque demande ? » | `suivi.html` |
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

Détail et réglages : [`references/widgets.md`](../construire-base-grist/references/widgets.md).

## 1. Une seule porte d'entrée : le guichet
Une page d'accueil avec un encadré pour le nouvel arrivant, une recherche, les chiffres du jour et des actions dans les mots du métier : consulter, saisir, suivre, importer un fichier Excel ou un dossier entier. Tout se termine au guichet, sans chercher la bonne page. L'aide est intégrée : l'assistant « Une question ? » répond avec les mots de l'agent et ouvre la bonne action (sans IA ni connexion : la question reste dans le navigateur).

![Accueil du guichet avec l'assistant ouvert : à « j'ai vu un défaut sur une porte », il répond « Signaler une anomalie » et propose de l'ouvrir](images/guichet-accueil.png)

<details><summary>Voir la visite guidée, l'import d'un fichier ou d'un dossier, la fiche d'un site</summary>

Le bouton « ? Prise en main » ouvre une visite guidée et un guide imprimable ; l'accueil ne s'ouvre seul qu'à la toute première utilisation.

![Visite guidée : l'écran s'assombrit, la recherche est éclairée et expliquée en une bulle](images/guichet-visite.png)

« Importer un fichier Excel » : le fichier est lu sur le poste, tel qu'il est. Le guichet retrouve la ligne des titres, propose où va chaque colonne, puis montre ce qui sera écrit avant d'écrire. Un fichier importé deux fois n'écrit rien la seconde fois.

![Import d'un classeur Excel : feuille, ligne des titres, correspondance des colonnes, noms à rattacher, aperçu de ce qui sera écrit](images/guichet-importer.png)

« Importer un dossier entier » : tous les tableurs d'un dossier et de ses sous-dossiers sont lus sur le poste et classés ; ce qui est sûr est importé d'un coup, le reste est proposé fichier par fichier.

![Importer un dossier entier : bilan par état et par sous-dossier](images/guichet-dossier.png)

« Voir un site » : la fiche d'identité et tout ce qui s'y rattache, avec dans chaque rubrique le bouton de l'action utile.

![Voir un site : fiche d'identité, équipements, contrôles, anomalies](images/guichet-voir.png)
</details>

Méthode : [`references/guichet.md`](../construire-base-grist/references/guichet.md).

## 2. Un planning d'équipe à la place du tableau Excel partagé
« Qui est là quand ? » Le tableau où chacun colorie ses cases devient une grille par équipe : le nombre de présents s'affiche chaque jour, **en rouge sous l'effectif minimum** ; week-ends, jours fériés et fermetures sont grisés. On pose ses jours en deux clics, sans doublon possible, et le tableau de bord montre les congés par mois, le taux d'absence et les jours en tension. L'Excel existant se reprend avec un outil de conversion.

![Avant : le tableau Excel partagé, agents en lignes et jours en colonnes. Après : la même équipe dans Grist, avec le nombre de présents par équipe et les jours sous l'effectif minimum en rouge](images/planning-avant-apres.png)

Chaque agent pose lui-même ses jours, en trois temps : qui êtes-vous, quels jours, quoi. Son solde de congés s'affiche, les week-ends, jours fériés et fermetures ne se sélectionnent pas, et l'effet sur le solde est annoncé avant d'enregistrer.

![Poser mes jours : 1. Qui êtes-vous ? (nom et solde de congés) ; 2. Quels jours ? (calendrier du mois, jours déjà posés en couleur, trois jours sélectionnés, week-ends et fermeture hachurés, vacances soulignées) ; 3. Quoi ? (journée entière, matin ou après-midi, codes rangés par famille)](images/planning-poser-des-jours.png)

<details><summary>Voir la grille du mois et le tableau de bord</summary>

![Grille du mois regroupée par équipe : codes de chaque demi-journée, présents par équipe, jours sous l'effectif minimum en rouge, week-ends et jours fériés grisés](images/planning-grille-equipe.png)

![Tableau de bord du planning : congés posés par statut, taux d'absence par mois, répartition par famille de codes, équipes, jours en tension, soldes à suivre](images/planning-tableau-de-bord.png)
</details>

## 3. Des chiffres et des cartes pour n'importe quelle table
Équipements et échéances de contrôle, anomalies, subventions, dossiers, bénéficiaires… Le widget **lit la structure de la table** et reconnaît seul la commune (même dans une table liée : « Site › Commune »), les dates, l'échéance, les catégories, les nombres et les alertes (« En retard », « Critique », échéance dépassée). On corrige d'un clic dans l'onglet « Réglages ». Tableau de bord, cartes par commune, intercommunalité, canton ou découpage de l'organisation, carte des lieux, PDF A4 paysage.

![Tableau de bord d'un suivi de contrôles d'équipements : chiffres clés (contrôles, communes, jours de retard, pénalités, échéances dépassées), contrôles par mois, échéances à venir, répartitions par statut, famille et typologie de site](images/indicateurs-tableau-de-bord.png)

<details><summary>Voir la carte des lieux et l'onglet Réglages</summary>

![Carte des lieux : un point par site, orange s'il a un contrôle en alerte, vert sinon, taille selon le nombre de contrôles, noms affichés sans chevauchement ; classement des sites ayant le plus de contrôles en alerte](images/indicateurs-carte-des-lieux.png)

![Onglet Réglages : la commune est reconnue dans la table des sites (« Site › Commune »), de même que la latitude et la longitude ; dates, échéance et nom du lieu reconnus automatiquement](images/indicateurs-reglages.png)
</details>

## 4. Des statistiques d'activité prêtes pour les élus
Pour une activité faite de séances et de participants (ateliers, permanences, interventions) : tableau de bord, intervenants, participants, territoires, cartes colorées, **zones blanches classées selon l'éloignement**, **bassin d'origine** des participants, et un **PDF A4 paysage**. Aucun effectif de 1 à 4 personnes n'apparaît sur une carte ; les données nominatives s'affichent à l'écran mais n'entrent jamais dans le PDF.

![Tableau de bord statistique : six chiffres clés, onglets Intervenants, Participants, Territoires et Cartes, filtres par année, territoire, thème et intervenant](images/statistiques-tableau-de-bord.png)

<details><summary>Voir les zones blanches, le PDF et le tableau de bord d'origine</summary>

![Carte des zones blanches : communes d'accueil, communes sans séance à moins de 10 km, de 10 à 20 km ; classement des plus grandes communes sans séance avec leur distance ; part des communes sans séance par intercommunalité](images/statistiques-zones-blanches.png)

![Page du PDF A4 paysage : chiffres clés, carte des séances par intercommunalité, légende, classement, notes de méthode et pied de page « données nominatives exclues »](images/statistiques-pdf-carte.png)

![Tableau de bord des ateliers du cas d'origine : six chiffres clés, séances et présents par mois, statut des séances, présents par séance, premières participations](images/tableau-de-bord-ateliers.png)
</details>

Le fond de carte de n'importe quel département se prépare en une commande à partir des données publiques (`preparer_territoire.py --dep 45`) ; la démonstration du dépôt est un territoire fictif.

## 5. Des lieux sur une carte, toujours lisibles
Toute table qui porte un lieu devient une carte : noms toujours lisibles sans se chevaucher, couleur selon l'état, clic pour le détail, fond Plan IGN ou OpenStreetMap. Une carte vide dit pourquoi (séances toutes passées, communes sans coordonnées, réseau qui bloque la bibliothèque) et propose une solution.

![Carte de sites : noms lisibles sans chevauchement, couleur selon l'état des contrôles, légende](images/carte-sites-etiquettes.png)

<details><summary>Voir la carte des ateliers et les cas de carte vide</summary>

![Carte des ateliers : panneau de filtres, ronds proportionnels au nombre de séances, message « Aucune séance à venir : la carte montre les 12 derniers mois »](images/carte-ateliers.png)

![Quatre cas de la carte : séances à venir ; bascule automatique sur les 12 derniers mois ; séances sans position, avec l'endroit où les renseigner ; bibliothèque bloquée, liste de secours](images/carte-vide-dit-pourquoi.png)
</details>

Limites : la bibliothèque Leaflet et les tuiles des cartes à points viennent d'Internet, sauf hébergement interne (voir [Sécurité](technique.md#sécurité)) ; les cartes colorées et le PDF n'en ont pas besoin. Les distances sont à vol d'oiseau, pas des temps de trajet.

## 6. Vos données existantes reprises, sans que l'assistant les voie
Les données réelles sont rarement propres. Sur votre poste, les outils remettent en forme vos fichiers (grilles de planning comprises), corrigent seuls ce qui est sûr, posent une seule question par valeur douteuse avec une proposition, et produisent un rapport **sans aucune donnée** que l'assistant peut lire pour vous accompagner. Depuis une ancienne base, un outil en un seul fichier HTML fait un essai à blanc et prépare un fichier par table, avec un guide pas à pas.

![Outil de reprise, essai à blanc sur une ancienne base fictive : chiffres clés, points à corriger et à vérifier avec leurs références, fichiers d'import dans l'ordre](images/reprise-rapport-essai-a-blanc.png)

**Sans Python, dans le navigateur.** Trois pages qui s'ouvrent par un double-clic, sans installation ni connexion. **Préparer un import Grist** remplit une base neuve : toutes les tables sont contrôlées ensemble, les liens entre elles compris, et ressortent numérotées dans l'ordre d'import. L'**Atelier Excel** réunit six outils pour préparer un tableur, puis pour vérifier après coup que rien ne s'est perdu. Le **Comparateur Grist et Excel** confronte le classeur au document Grist : colonnes reliées par leur titre ou à la main, valeurs vérifiées contre les listes de choix et les tables liées, lignes déjà présentes repérées, une décision par valeur douteuse, et un classeur prêt à importer avec la trace de chaque correction.

![Accueil de l'Atelier Excel : six tuiles, diagnostiquer un classeur, faire maigrir un fichier lourd, réparer un import CSV, découper un gros fichier, vérifier avant envoi, comparer deux fichiers](images/atelier-accueil.png)

| À quel moment | Outil de l'Atelier | Ce que cela évite |
|---|---|---|
| Avant l'import | **Diagnostiquer** : accents cassés, espaces, doublons, dates et nombres écrits en texte, formules cassées | des valeurs rouges ou perdues dans Grist |
| Avant l'import | **Vérifier avant envoi** : cases obligatoires vides, courriels et SIRET mal formés | découvrir les manques une fois la base en service |
| Export d'un logiciel qui s'ouvre mal | **Réparer un import CSV** | des codes sans leur zéro initial, jour et mois inversés |
| Fichier trop lourd | **Alléger**, **Découper** | un envoi ou un import refusé |
| Après l'import | **Comparer** l'export de la table Grist avec le fichier d'origine | croire que tout est passé alors qu'il manque des lignes |

<details><summary>Voir une comparaison : ce qui a changé entre deux exports de la même table</summary>

![Comparaison de deux exports fictifs d'une table Grist : deux cellules modifiées, une ligne ajoutée, une ligne supprimée, avec la valeur avant et après](images/atelier-comparer.png)
</details>

<details><summary>Voir la préparation d'un import de plusieurs tables</summary>

![Préparer un import Grist sur des fichiers fictifs : deux tables reconnues, points à décider, valeurs à rapprocher avec une proposition, ce qu'il faut regarder et où](images/preparer-import.png)
</details>

![Comparateur Grist et Excel sur des fichiers fictifs : synthèse avec colonnes reliées, valeurs hors liste ou référentiel, valeurs de type incorrect, lignes déjà dans Grist et alertes](images/comparateur-synthese.png)

<details><summary>La table de correspondance : une décision par valeur, propositions à cliquer</summary>

![Table de correspondance du comparateur : valeur Excel, méthode (même numéro, normalisé), propositions de Grist et valeur retenue modifiable](images/comparateur-correspondance.png)
</details>

Méthode : [`references/reprise-donnees.md`](../construire-base-grist/references/reprise-donnees.md) et [`references/reprise-ancienne-base.md`](../construire-base-grist/references/reprise-ancienne-base.md). Sources et identité de votre organisation : [`outils-navigateur/`](../outils-navigateur/README.md).
