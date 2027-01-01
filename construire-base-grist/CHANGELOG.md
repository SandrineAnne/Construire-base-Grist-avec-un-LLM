# Journal des versions

## 1.27.0 — 2027-01-01
**Trois façons de faire, apprises sur le planning annualisé, deviennent des étapes de la méthode.**
- **Le tour de l'ergonome** (`references/ecrans.md`, L) : prendre la place de chaque personne, six questions, et ce qu'elles ont changé pour de vrai.
- **Dessiner un habit** (même fichier, M) : une idée tirée du métier, des couleurs qui ont un sens, et ce qui se mesure.
- **Quand un calcul vient d'une règle de droit** (`references/modelisation.md`) : où chercher, dans quel ordre, quoi écrire dans la base, quoi dire quand on ne sait pas.
- **« Planning en temps annualisé » 1.4.0** : la délibération a sa place dans « Règles du temps » (table `Deliberations`, lien, PDF, sept points), et sur la page de l'agent. Deux contrôles de plus. Dans `commun.js` et `regles.js` : joindre et télécharger un PDF depuis un écran, avec les droits de la personne.
- **Corrigé** : dans « Règles du temps », la valeur d'un seuil passait sous sa ligne.

## 1.26.0 — 2027-01-01
**Reprendre une grille de tableur depuis une page de la base.**
- **« Reprendre un Excel »** (`bases-types/planning-annualise/reprise.js`) : lecture du classeur sans bibliothèque (textes, dates, heures, couleurs, cases fusionnées), sens de la grille, mois et année déduits des titres ou des jours de la semaine, légende, semaines types retrouvées par regroupement, écriture en un seul lot, relecture jour par jour, retrait. La première partie ne sait rien de l'écran : elle peut servir à une autre grille.
- **« Entretenir la base » se remplace en dernier** (`maj.js`, seconde partie) : Grist recharge une page dont le code change, et ce qui restait à faire était perdu.
- **Une page de base avec son habit peut peser 192 Ko.**
- **Notices complétées** : quel chemin pour une grille au temps annualisé, pourquoi aucune empreinte publiée ne doit être oubliée, le vrai poids permis à une page. La skill de chaque base dit comment la mettre à jour.
- `nouveautes.json` est réuni à `reglages.json` (dossier `assets/ecrans`) : la skill reste à 200 fichiers.
- **À retenir** : un tableau d'absences laisse vide la case d'une personne présente. Ne jamais prendre une case vide pour un repos sans regarder ce que le fichier note.

## 1.25.0 — 2027-01-01
**Une base publiée, déjà remplie ailleurs, se met à jour ; une base peut avoir son habit.**
- **Clé `mise_a_jour`**, seconde partie de `assets/ecrans/maj.js` : « Entretenir la base » pose aussi tables, colonnes, calculs, textes livrés et pages. Une formule changée sur place est montrée, jamais écrasée ; une valeur réglée par le service devient une case à cocher ; ce qui a été saisi est relu avant et après. `references/maintenance-base-en-service.md`.
- **`habit.css` et `commun.js`** à côté des écrans d'une base.
- **Droits** : un périmètre peut être une personne (« Sa ligne du planning ») ; clés `profils`, `acces`, `dit`, `aide` ; `assume` accepte `"Table.*"`. Montrer qui travaille sans dire pourquoi quelqu'un n'est pas là : une colonne calculée qui ne garde que l'utile.
- **Un menu par profil** : une page rattachée à une table qu'un profil ne lit pas disparaît de son menu. Une petite table « Signal », qui change quand le planning change, porte les pages du service et les rafraîchit. `references/droits.md`.
- **Un écran pour qui regarde** : sans droit d'écrire, les boutons s'en vont, et la page dit où faire sa demande.
- **« Planning en temps annualisé » 1.2.0** : règles corrigées, page de l'agent, demandes et réponses.
- **À retenir** : une date de démonstration glisse avec le jour de fabrication. Ne jamais l'appeler « jour férié ».
- **Limites** : la mise à jour ne change pas le type d'une colonne saisie, ne renomme rien, ne retire rien.

## 1.24.0 — 2026-12-30
**« Subventions sportives » : le territoire et les données de l'année, sans script.**
- **Au guichet, « Importer », « Données publiques »** : choisir un département ou une intercommunalité ; la base lit les sites publics, montre, attend l'accord. Deux tables de plus : « Fond de carte » et « Sources des données ».
- **Un vrai territoire retire les exemples inventés.** À reprendre partout où une démonstration peut recevoir un vrai nom.
- **Chaque année** : chiffres officiels relus en un clic ; classeur prérempli et prompt pour les barèmes, les dates et les crédits ; états des comités rapprochés des dossiers.
- **Montrer un chiffre à des élus** : une phrase, puis un dessin qui part de zéro. Modèle : `fiches.js`, dans les sources de la base.
- **`scripts/preparer_subventions.py`** sert désormais quand le réseau bloque ces sites ; il écrit l'année et la source de chaque donnée.
- **Limites** : licences par commune publiées avec deux ans de retard ; Mayotte absente du recensement.

## 1.23.0 — 2026-12-28
**« Subventions sportives, du dépôt au vote »** remplace « Subventions, de la demande au bilan ».
- **`assets/bases-types/subventions.json`** : 29 tables, onze pages. Cinq grands écrans propres à la base (guichet, séance, cartes, statistiques, évaluation), fabriqués à partir de sources qui sont dans le dépôt, `bases/subventions/sources/`.
- **`scripts/preparer_subventions.py`** : la même base pour un autre département ou une intercommunalité, avec les communes, cantons, licences, clubs et équipements tirés des données publiques.
- **Une règle de calcul n'est écrite qu'une fois** : le guichet, les documents Word, les cartes et les données inventées lisent le même fichier. À reprendre pour toute base dont plusieurs écrans affichent un même calcul.
- **`scripts/poser_droits.py`** : une table « Imports » décrite par la base ne reçoit plus deux jeux de règles.
- **`assets/automatique/exemple/sortie/` n'est plus livré** : `python3 robot.py exemple/robot.json` le fabrique.
- **Limites** : le modèle de convention est un exemple ; le paiement reste dans le logiciel financier ; pas encore employée en production.

## 1.22.0 — 2026-12-28
**Quatre rôles, trois tailles, des droits jusqu'à la cellule.**
- **La taille d'abord** (`"taille"` : `seul`, `equipe`, `organisation`) : posée à l'étape 0, elle décide des droits, de la page « Gérer la base », des contrôles et des fiches. Une personne seule n'a ni profils, ni remplaçant.
- **`references/gerer-la-base.md`** : utilisateur, responsable, gestionnaire, DSI ou hébergeur. Un seul mot par rôle, partout. Premier jour, départ.
- **`references/maintenance-dsi.md`** : sauvegarder, restaurer, tenir Grist à jour, incidents, données de personnes, fin de vie. Première section : « Sans service informatique ».
- **`references/droits.md`** réécrit autour de cinq questions, avec un tableau « de la réponse à la règle » et trois niveaux pour toute information sur une personne.
- **`assets/ecrans/ecrans/gerer.js`** : accès, droits en un clic, demandes d'évolution. Tables `Acces` et `Evolutions`, fabriquées par `fabriquer_base.py`.
- **`scripts/poser_droits.py`** : clé `cache` (table, colonne, lignes, cellules, périmètre, auteur) ; profil « Gestionnaire » ; un tableau « qui voit quoi » ; **les formules qui répètent ce qu'on cache**, suivies de proche en proche. Un contributeur peut noter un geste d'entretien fait.
- **`scripts/fiches.py`** : utilisateurs, gestionnaire, DSI, tirées de la base.
- **`scripts/cartographier_grist.py --vide`** : ce fichier contient-il des données ? Il compte, sans lire une valeur.
- **Le moteur d'écrans** reconnaît une colonne, une cellule ou une table cachée, le dit, et ne l'envoie jamais à l'enregistrement : ni « NaN jours » pour une date cachée, ni carte sans titre pour un nom caché. Ses textes ne supposent plus un service public.
- **Limites** : rien ne vérifie les droits d'une base modifiée à la main dans Grist ; après une évolution, « Refaire les droits ». Un lecteur voit encore le bouton « Ajouter » : son enregistrement est refusé, avec une explication. « Planning d'équipe » et « Prêt de salles » n'ont pas l'aide intégrée des autres guichets.

## 1.21.1 — 2026-12-27
- **« Planning en temps annualisé »** : « Relu le » porte la vraie date de lecture des textes, et non la veille de la fabrication. À retenir pour toute base qui cite un texte : une date de relecture ne s'écrit jamais en date relative (`J-1`).

## 1.21.0 — 2026-12-27
**« Planning en temps annualisé »**, onzième base prête.
- **`assets/bases-types/planning-annualise.json`** et son dossier de sept écrans : préparer la semaine, congés et absences, suivre les heures, relevé d'un agent, organiser l'année, semaines types, règles du temps.
- **Les calculs sont des formules** : l'année d'un agent, un code par jour ; son compte ; ce qui l'explique ; les repos et les durées à revoir ; ce qui manque, demi-heure par demi-heure ; qui peut remplacer, et pourquoi pas les autres. Les écrans ne font que les lire.
- **Trois statuts** : fonctionnaire, contractuel public, droit privé. Douze seuils, chacun avec son texte, son adresse et sa date de relecture, modifiables d'un nombre.
- **Des images à reprendre ailleurs** (`references/ecrans.md`, D) : la semaine au mur, la balance, l'année semaine par semaine, le calcul expliqué.
- **`assets/ecrans/sortie/` n'est plus livré** : `python3 assembler.py --types exemple/types.json` le fabrique. La skill reste sous la limite de 200 fichiers.
- **Limites** : ni heures pointées, ni majorations, ni jours fériés locaux, ni règles des moins de 18 ans. Les droits d'accès restent à poser : sans eux, chacun voit les heures de tous.

## 1.20.0 — 2026-12-27
**Dix bases, dix questions.** Toutes passent aux écrans, chacune selon son usage.
- **Conventions et contrats** : « Décider à temps » range chaque convention au mois où il faut décider, pas au mois où elle finit ; rendez-vous de suivi ; partenaires.
- **Parc de véhicules** : « Suivre le parc », « Problèmes signalés ». **Prêt de matériel** : « Sortir et rendre » calcule ce qui reste aux dates demandées, « Matériel ».
- **Bâtiments** : « Ce qui arrive », « Anomalies », « Connaître un site », visite de sécurité, relevé sur place, lecture d'un rapport PDF, carte.
- **Aides en santé** : « Instruire les aides » dit ce qu'il resterait dans l'enveloppe, « Versements », « Accompagner ».
- **Ateliers et permanences** : « Séances », « Inscrire », « Faire l'appel », « Préparer ». **Planning d'équipe** : « Valider les absences » dit qui resterait présent, « Agents ».
- **Prêt de salles** (nouvelle base) : « Réserver » montre les dix week-ends à venir, salle par salle, et dit ce qui est libre à la place ; créneaux des associations, pièces à recevoir, clés et état des lieux, tarifs votés.
- **Retirées** : « Achats, stock et budget », trop éloignée du quotidien des collectivités, et « Relation avec les communes », dont on ne voyait pas d'emblée l'utilité. Elles restent dans l'historique du dépôt (version 2.21.0).
- **Budget d'une collectivité** : « Calendrier des votes », « Préparer la lecture » ; les écrans des directions, des finances et des élus gardent leurs fonctions.
- **`ecrans/listes.js`** (nouveau) : la page « Listes et réglages » se fabrique toute seule d'après les tables. **Moteur** : `ECRAN.mois`, tri alphabétique sûr, champ couleur, cases libres ou prises (`o.cases`), un clic sur un point mène à sa carte quand il n'y a pas de fiche.
- **Une seule charte** : fiche de visite, relevé sur place, lecture de PDF, carte et planning prennent celle des écrans (`habillage-*.css`), sans changer leurs modèles.
- **Guichet** : action `discrete`, proposée seulement depuis une fiche.
- **Mise à jour en un clic** : chaque écran porte le nom de sa page. Avant, deux tableaux de bord dans la même base portaient le même titre et pouvaient être confondus.
- **`preparer_budget.py`** : emporte les nouveaux écrans ; une base d'une autre année que 2027 ne propose pas de mise à jour en un clic (ses colonnes sont différentes).
- **Corrigé** : trier une liste dont un nom est vide arrêtait l'écran. « Suivre le budget » : la recherche d'une direction s'effaçait quand la base se relisait.

## 1.19.0 — 2026-12-27
**La base « Subventions » montre l'exemple** : sept pages, aucun tableau au menu.
- **`assets/bases-types/subventions/`** (nouveau) : quatre écrans réglés, suivre les dossiers, commission, versements, organismes. Une demande va de l'arrivée au solde sans ouvrir un tableau.
- **`scripts/fabriquer_base.py`** : écrans propres à une base (`ecran`), menu par familles (`dans`, `sans_tableaux`), et « Entretenir la base » en trois clés (`equipe`, `controles`, `entretien`). `--controle` refuse une page sans icône, un nom trop long, une table sans écran, deux actions du guichet qui portent le même nom.
- **Moteur d'écrans** : barres (enveloppes, stocks), montants en euros, un geste qui ouvre une saisie déjà remplie, un geste à confirmer, un bouton pour toute une section, les exemples effacés d'un clic et remis d'un clic (un exemple dont une vraie ligne se sert reste : aucun lien ne casse).
- **Une seule charte** : le guichet et le tableau de bord prennent celle des écrans (`habillage-*.css`), sans changer leurs modèles.
- **Corrigé, « Subventions »** : « Importer un dossier entier » ouvrait « Nouvelle demande ». L'enveloppe d'un dossier est maintenant un vrai lien, plus un mot à recopier ; l'enveloppe ne se vide plus au 1er janvier sans prévenir. Exemples plus crédibles.
- **`assets/automatique/`** (nouveau) : un robot de nuit, sans module à installer ni IA. Il publie une page tirée de la base avec sa recherche, surveille les contrôles, relève un fichier public. Un refus garde l'ancienne version. Tâches GitHub et GitLab.
- **Quatre écrans d'exemple de plus** : calendrier de l'année, ligne « aujourd'hui » avec relecture par une autre personne, aperçu pendant la frappe, réglage qui dit ce qu'il change.
- **Corrigé, moteur d'écrans** : l'aperçu affichait `${esc(TX.apercu)}` au lieu de « Aperçu » (depuis la 1.18.0 ; aucune base livrée ne s'en servait). `tester.py` lit maintenant aussi les fiches ouvertes.
- **Connu** : les dix autres bases montrent encore des tableaux dans leur menu. GitLab : jamais essayé.

## 1.18.0 — 2026-12-26
**Des écrans, pas des tableaux.** Personne ne doit avoir à comprendre la base pour faire son travail.
- **`references/ecrans.md`** (nouveau) : partir du geste, trois niveaux d'interface, quand un guichet est justifié, ce que contient chaque écran, l'image juste selon la question, la première utilisation, le menu, « Entretenir la base » dans toutes les bases, la mise à jour en un clic, ce qui doit rester dans Grist.
- **`assets/ecrans/`** (nouveau) : un moteur commun et un court réglage par page. Trois écrans d'exemple, la charte en un seul fichier, l'assembleur, l'essai automatique (Chrome, Edge, Firefox ; clair et sombre ; de 320 à 1920 pixels ; contraste ; refus ; code piégé ; colonne perdue ou ajoutée), la publication pour GitHub ou GitLab.
- **Le premier écran s'essaie avec de vraies personnes** avant de faire les autres (`SKILL.md`, étape 4). Questionnaire et fiche de cadrage : qui ouvre, quand, pour quel geste, et qui essaiera.
- **`references/clarte-et-liens.md`** (nouveau) : le rôle de chaque page en une seconde, un même nombre partout, des liens solides. `scripts/verifier_liens.py` et `scripts/nettoyer_modele.py`.
- **`assets/widgets-modeles/suivi.html`** (nouveau) : où en est chaque demande, un fil par demande, relances, sujets qui reviennent. `bandeau-role.html` : dépannage, au-dessus d'une page qu'on ne peut pas encore remplacer.
- **Widgets** (`references/widgets.md`) : répondre pendant la frappe, un message d'expert rempli par la base, limites du cadre et parades.
- **Connecteur** (`references/connecteur-grist.md`) : refaire le menu, poser des écrans dans l'ordre, l'accès d'un widget, les icônes et le repli du menu, changer un texte en Référence.
- **Une seule lignée** : la version publique et la version interne d'une organisation partent maintenant du même code.
- **Connu** : les onze bases prêtes montrent encore des tableaux dans leur menu et n'ont pas la page « Entretenir la base ».

## 1.17.0 — 2026-12-24
- **`poser_droits.py` et `references/droits.md`** : les règles d'accès d'une base, posées d'après sa description et vérifiables profil par profil. Clé `"droits"` du `.json` : lecture, périmètre, étape figée, colonnes réservées.
- Base budget : assistant « Une question ? », recherche au début des mots.

## 1.16.0 — 2026-12-24
- **Onzième base prête : le budget d'une collectivité**, données fictives. Cinq pages : écran des directions (suivi ligne à ligne, points d'attention, tendances depuis 2019, besoins pour la DM et le BP suivant), consolidation des finances, synthèses pour les élus et rapports en Word, guichet, statistiques. Mode d'emploi et adaptation : `references/base-budget.md`.
- **`preparer_budget.py`** : de l'extraction d'un logiciel financier (CSV ou Excel, commune, intercommunalité ou département) à la base remplie, puis mises à jour des seuls montants. Aucun montant dans les messages, contrôle d'équilibre, totaux relus. Exemple fourni : une ville inventée.
- **`fabriquer_base.py`** : une base peut avoir ses propres écrans (`"modele": "ma-base/ecran.html"`, `"icone"`) ; dates et heures relatives aussi dans les colonnes DateTime.
- **Valeurs proposées** dans un schéma (`"defaut"`, `"defaut_suit"`) : une colonne se remplit d'après une autre et reste modifiable. Listes de références dans les données fictives.
- Tests : `test_base_budget.py` (totaux affichés égaux aux données, aucune injection, base vide), geste ajouté aux essais sur un vrai Grist.

## 1.15.1 — 2026-12-23
- `README.md` ramené à l'essentiel, liens valables hors du dépôt ; mention de licence complétée. `references/bases-types.md` : limite de la formule gratuite de Grist en ligne.

## 1.15.0 — 2026-12-23
- **Dix bases prêtes à ouvrir**, données fictives, en `.grist` à importer et en `.json` à reproduire ou adapter : aides aux étudiants et professionnels de santé, subventions, relation avec les communes (CRM), achats-stock-budget (petit ERP), bâtiments, ateliers, planning, conventions, prêt de matériel, véhicules. Mode d’emploi et limites : `references/bases-types.md`.
- **`fabriquer_base.py`** : une base complète (tables, formules, couleurs, guichet, tableaux de bord, menu, données) à partir d'un seul fichier ; `--controle` sans réseau. **`fiche_utilisateur.py`** : la fiche d'une page à remettre aux agents.
- **« Préparer un import Grist »** (1.0.0), troisième outil du navigateur : contrôler toutes les tables d'une base neuve sans installer Python.
- **Skill raccourcie de moitié** : démarrage en cinq minutes, le détail dans les références.
- Guichet 2.3.0 : champs numériques, une fiche par table, noms cliquables d'une fiche à l'autre.
- **Corrigé, à reprendre dans les bases déjà installées** :
  - `creer_base_grist.py` : les colonnes de lien affichaient un **numéro** au lieu du nom dans un vrai Grist ;
  - `indicateurs.html` : les colonnes prises dans une table liée (« Site › Commune », thème) restaient vides dans un vrai Grist (« 0 commune concernée ») ;
  - lanceur Windows : fins de ligne Unix, et menu sans fin si la saisie est coupée ;
  - `preparer_import.py` : « nan » et « 1e5 » ne sont plus pris pour des nombres.
- Les Grist simulés des tests envoient désormais les références sous les formes relevées sur un vrai Grist. Lanceur Windows essayé dans une vraie console en intégration continue.

## 1.14.0 — 2026-12-23
- **`assets/outils-navigateur/atelier-excel.html`** (0.9.1) remplace `diagnostic-excel.html` et en reprend toutes les fonctions : diagnostic, allègement, import CSV, découpe, vérification avant envoi, comparaison de deux fichiers.
- Étape 7 et `references/reprise-donnees.md` : quel outil pour quelle demande ; contrôle après import en comparant l'export de la table au fichier d'origine.
- `creer_base_grist.py`, `importer_grist.py`, `reporter_evolutions.py` éprouvés sur un vrai Grist (1.7.23) ; message final de `creer_base_grist.py` corrigé.
- `comparateur-grist-excel.html` 7.0.1 : l'aide renvoie à l'Atelier Excel.

## 1.13.0 — 2026-12-15
- **`assets/outils-navigateur/`** (nouveau) : deux outils en un seul fichier HTML, sans installation ni connexion, pour reprendre des données Excel quand Python n'est pas disponible.
  - `diagnostic-excel.html` (0.2.0) : diagnostic et correction d'un classeur quelconque (structure, liens, titres, types, formats, formules, valeurs manquantes, doublons), copie corrigée, liste à faire dans Excel.
  - `comparateur-grist-excel.html` (7.0.0) : comparaison d'un classeur avec un document .grist ; correspondance des colonnes modifiable, valeurs contre listes de choix et tables liées (exact, normalisé, mots permutés, même numéro, approximatif), dates, nombres, cases à cocher, colonnes « liste », clé au choix (doublons, lignes déjà dans Grist, écarts), séries numérotées, réglages métier sans données (règles `obligatoire`, `perime`, `serie`, `couple`) ; classeur prêt à importer sans formule, avec traçabilité et valeurs à créer dans Grist.
- SKILL.md (étape 7), `references/reprise-donnees.md` (section « Sans Python »), `PROMPT-SYSTEME.md`, README, `NOTICE-tiers.md` (SheetJS, sql.js, JSZip).

## 1.12.0 — 2026-12-15
- **`assets/widgets-modeles/planning-equipe.html`** (nouveau) : planning d'équipe en trois onglets (grille de l'équipe, poser des jours, tableau de bord), bloc `CONFIG` (noms possibles des tables et des colonnes, familles d'absence, famille décomptée, droits par défaut, statuts, fériés, saisie ou consultation seule).
  - Une ligne par agent et par jour : table relue avant et après l'écriture, doublons simultanés réunis (la plus ancienne ligne reste, les demi-journées de chacun sont gardées) ; journal des saisies avec annulation.
  - Écrit des références ou des textes selon le type des colonnes ; bandeau clair si une table manque.
- `assets/exemples/schema-planning-equipe.json` et `planning-excel-fictif.xlsx` (reprise avec `convertir_grille.py`).
- SKILL.md : principe 9 (la base vit après la livraison) ; étape 4 avec renvoi au catalogue des modèles ; planning ; contenu à jour.
- `references/widgets.md` : « Quel modèle pour quel besoin », section planning. `PROMPT-SYSTEME.md` : planning, `preparer_import.py`. README : modèles prêts à régler, partie gestionnaires.

## 1.11.0 — 2026-12-14
- **`assets/widgets-modeles/indicateurs.html`** (nouveau) : statistiques et cartes de n'importe quelle table, avec la qualité des statistiques d'activité (cartes colorées, classements, secret statistique, PDF A4 paysage, effets).
  - Reconnaissance automatique des rôles d'après la structure du document : commune (nom ou code INSEE, à travers une colonne Référence), date, échéance, nom, latitude et longitude, catégories, nombres (total ou moyenne, unité €), alertes (échéance dépassée, valeurs parlantes), mode personnes ; sans accès complet, d'après le contenu.
  - Onglet « Réglages » : rôles, catégories, nombres, alertes à cocher, ce que représente une ligne ; gardé dans les options du widget.
  - Carte des lieux : un point par lieu, couleur selon l'alerte ou une catégorie, noms sans chevauchement ; carte des communes sans ligne facultative (`couverture: false`).
  - Mode personnes : effectifs sous le seuil masqués, pas de carte des lieux, listes nominatives hors du PDF.
  - Dates à vérifier corrigées par l'humain, écrites au format de la colonne puis relues.
- SKILL.md (étape 4) et `references/widgets.md` : régler ce modèle pour toute demande de statistiques ou de cartes.

## 1.10.0 — 2026-12-14
- **`assets/widgets-modeles/statistiques.html`** (nouveau), repris de deux widgets statistiques en service et rendu générique par un bloc `CONFIG` (titre, organisation, source, logo facultatif, noms possibles des colonnes, onglets, seuil, année minimale).
  - Deux formes de table : 1 ligne = 1 séance avec participants numérotés, ou 1 ligne = 1 présence ; mêmes chiffres (test).
  - Onglets : tableau de bord, intervenants, participants (fiche d'une personne, parcours type, assiduité), territoires (intercommunalités, cantons, communes d'accueil et de résidence, flux, communes sans séance, noms à vérifier), cartes (indicateur par territoire, nombre ou pour 1 000 habitants ; zones blanches et éloignement à vol d'oiseau ; bassin d'origine).
  - Bascule graphique/tableau sur chaque carte, filtres croisés.
  - Export PDF A4 paysage écrit dans le navigateur (Helvetica, compression, logo).
  - Effets visuels désactivables, coupés si le système le demande.
  - Démonstration `?demo=1` et `?demo=presence`.
- **Règles de prudence**, chacune avec son test :
  - aucun effectif de personnes sous le seuil sur une carte ;
  - fiche d'un participant et liste des plus assidus jamais dans le PDF (option `nominatif`) ;
  - dates à vérifier : l'humain saisit la date corrigée, qui est écrite au format de la colonne, puis relue ;
  - aucune mémoire dans le navigateur, aucun appel réseau.
- **`assets/widgets-modeles/carte-seances.html`** (nouveau), repris d'une carte des ateliers en service.
  - Tables et colonnes dans `CONFIG`.
  - Position : la salle si elle a des coordonnées, sinon le centre de la commune, pris dans le fond de carte (plus d'appel à une API de géocodage, plus de mémoire locale).
  - Regroupement par les découpages du territoire ; diagnostic des communes non reconnues.
- **`scripts/preparer_territoire.py`** (nouveau, lanceur option 9) produit le bloc `TERRITOIRE` des deux modèles : communes, population, intercommunalités, contours simplifiés, centres, frontières des regroupements, contour.
  - Sources : `--dep` (API publique Découpage administratif), `--geojson`, ou `--exemple` (territoire fictif).
  - `--referentiel communes.csv --niveau canton=CANTON` ajoute les découpages de l'organisation.
  - `--widget` place le bloc dans le widget.
- **Défaut corrigé** dans le noyau repris : valeur et sous-titre d'un chiffre clé non échappés (le nom d'un intervenant pouvait injecter du code). Les deux modèles passent dans `tests/test_securite.py` avec des données piégées.
- Recherche dans les listes déroulantes ajoutée aux deux modèles.
- `scripts/tester_widget.py` et `scripts/banc_widget.py` n'attendent plus les tuiles du fond de carte et laissent 90 s au CDN de la bibliothèque de carte (un serveur lent faisait échouer les tests des cartes).
- Tests : `tests/test_statistiques.py`. Documentation : `references/widgets.md`, SKILL.md (étape 4), README et ses visuels, AGENTS.md.

## 1.9.0 — 2026-12-11
- **Maintenir et faire évoluer une base en service sans que l'assistant lise les données** (étape 8 réécrite). L'assistant n'est jamais branché sur la base en service : des droits « structure sans données » ne sont pas étanches (une formule de recherche peut recopier des valeurs cachées). Il travaille sur une copie sans données, remplie de données fictives ; un défaut vu avec les vraies données se décrit sans les valeurs et se reproduit sur la copie.
- Nouveau `scripts/reporter_evolutions.py` (lanceur, option 8), sur le poste de la personne habilitée. Compare la copie modifiée et la base (fichier, ou base en service par l'API) ; plan `plan-evolutions.md` en trois parties (reporté par le script, à faire à la main, laissé tel quel), sans aucune valeur des données, courriels et téléphones des formules masqués. Reporte : tables et colonnes nouvelles, formules, type des colonnes calculées, libellés sans renommer la colonne, descriptions, options, listes de choix (valeurs ajoutées dans la base gardées), colonne affichée des références, code des widgets Widget Creator existants. Colonne de saisie qui devient calculée : recopie dans `<colonne>_avant_evol_<date>`, figée et contrôlée avant de poser la formule. Ne fait jamais : supprimer, renommer (repéré et demandé d'abord, application refusée tant qu'il reste un renommage), changer le type d'une colonne de saisie, toucher aux droits ou aux pages. Protections de `evolution-sans-perte.md` : sauvegarde avant d'écrire, inventaire avant et après (lignes, valeurs remplies, empreinte), « ⚠ ARRÊT » et journal ; `--essai-controle` pour voir le contrôle en échec ; copie venue d'un Grist plus récent signalée ; copie d'une autre base refusée.
- Nouvelle référence `references/maintenance-base-en-service.md` ; `PROMPT-SYSTEME.md` (point 10) ; tests `tests/test_evolutions.py` (faux Grist qui garde les données) ; essai sur de vrais fichiers .grist de démonstration.

## 1.8.0 — 2026-12-11
- **Guichet : aide intégrée** (modèle 2.2.0). Bouton « ? Prise en main » (accueil à la première ouverture seulement, visite guidée de l'accueil, guide imprimable) et assistant « Une question ? » qui répond avec les mots de l'agent, éclaire l'élément sur l'écran et ouvre l'action au guichet, jamais par-dessus une saisie en cours. Sans IA ni appel réseau. Tout est fabriqué à partir de `CONFIG` ; `CONFIG.aide` ajoute les questions du service. Module `assets/prise-en-main/` (repris de la fabrique d'outils), recopié tel quel et contrôlé par `tests/verifier.py`. Section « L'aide intégrée » dans `references/guichet.md`.
- **Reprise de données de mauvaise qualité** : nouveau `scripts/preparer_import.py` (lanceur, option 7), sur le poste et sans clé d'API. Corrige seul ce qui est sûr (dates en tous formats et numéros de série Excel, nombres avec unités, oui/non, valeurs de liste et noms de référence écrits autrement, accents abîmés, espaces invisibles, lignes identiques), signale le reste ligne par ligne (date impossible, nombre illisible, valeur hors liste, référence introuvable ou ambiguë, doublon de clé, libellé en double, colonne inconnue), propose une valeur pour chaque valeur inconnue (`correspondances.csv` : une décision par valeur, gardée d'un passage à l'autre). Rapport sans aucune donnée, que l'assistant peut lire. Nouveau guide modèle `assets/reprise/guide-import-tableurs-modele.md` ; `references/reprise-donnees.md` (étape 2 bis) ; test sur un jeu de données volontairement sale.

## 1.7.0 — 2026-12-10
- **Une carte vide dit pourquoi.** Retour d'usage : après la reprise dans l'instance locale, la carte « ne ramenait aucune donnée ». Causes trouvées : filtre par défaut « À venir » alors que les séances reprises sont toutes passées, communes sans position (code INSEE vide ou à `0`), salles sans commune, bibliothèque de carte bloquée sur le réseau. Nouvelle règle dans `references/widgets.md` ; `carte-etiquettes.html` affiche la raison (aucune ligne, colonnes masquées, aucune coordonnée, fond de carte bloqué) et une liste de secours si Leaflet ne se charge pas.
- Reprise : coordonnées des communes avec leur nom (`communes-45-coordonnees-mairie.csv`, colonne `nom`) pour retrouver une commune sans code INSEE ; le moteur d'exemple déduit la commune d'une salle de ses séances et signale « Commune sans position sur la carte ». Guide modèle : contrôle de la carte et quatre lignes « Carte » dans « En cas de problème ».
- `banc_widget.py --bloquer MOTIF…` : essai d'un widget sur un poste filtré.
- README : partie « Refondre une base existante et reprendre ses données », avec deux captures sur données fictives (`docs/images/` du dépôt).
- README : visuel d'appel `docs/images/visuel-appel.svg` (et sa version `.png` pour l'aperçu de partage du dépôt, 1280 × 640) : les deux points de départ, puis prototype, installation et reprise des données.

- **Refondre une base existante en gardant ses widgets** (nouvelle étape 1 bis, `references/refonte-base-existante.md`), tirée d'un cas réel : une base de 7 tables (dont une de 135 colonnes) et 4 widgets de 85 à 160 Ko, refondue en 10 tables et 15 pages rangées en 4 rubriques avec sous-menus, widgets réécrits sans perdre une fonction, carte ajoutée. Défauts types et leur traitement (colonnes répétées, table fourre-tout, choix qui désignent des personnes, calculs saisis, information portée deux fois), menus par `_grist_Pages`, préparation de la reprise (`Code_reprise`).
- Nouveaux outils de refonte : `cartographier_grist.py` (structure et défauts repérés sans lire les valeurs, widgets « Custom widget builder » compris), `exporter_donnees_test.py` et `banc_widget.py` (banc d'essai d'un widget réécrit : enregistrement complet, `fetchTable`, `setCursorPos`, `applyUserActions`), `compacter_widget.js` et `verifier_widgets.py` (envoyer un gros widget par le connecteur, puis vérifier le code enregistré). `inspecter_grist.py` extrait aussi le code des widgets « Custom widget builder ».
- **Reprendre les données d'une ancienne base de structure différente, par CSV, avec un guide pas à pas** (nouvelle étape 7 bis, `references/reprise-ancienne-base.md`) : outil local de conversion en un seul fichier HTML qui marche hors ligne (lecture du .grist par sql.js embarqué, aucune connexion permise, essai à blanc, rapport « À corriger / À vérifier / Info » avec des références sans noms, un CSV par table dans l'ordre d'import, archive .zip) ; liaison des tables par code de reprise et réglage d'affichage provisoire ; test sur une ancienne base fictive pleine de cas pièges.
- `assets/reprise/` : coque de l'outil, moteur d'exemple complet (`conv-exemple-ateliers.js`), **modèle de guide pas à pas** pour la personne qui importe (installer, vider la démonstration, convertir, importer dans l'ordre, contrôler, finir, problèmes fréquents, correspondance ancienne → nouvelle), coordonnées des 325 mairies du département 45 (exemple) (data.gouv.fr). Outils `assembler_outil_reprise.py` et `tester_outil_reprise.py` (aucune requête réseau, CSV identiques au moteur, mauvais fichier refusé clairement).
- `connecteur-grist.md` : métadonnées utiles (pages et sous-menus, masquer une colonne, colonne créée « vide » à passer en donnée, code d'un Widget Creator, références données en texte).

## 1.6.0 — 2026-12-06
- **Faire évoluer une base en service sans perdre aucune donnée** (nouvelle référence `references/evolution-sans-perte.md`, étape 8 de la méthode) : script de mise à jour qui ajoute sans rien effacer, sauvegarde avant de commencer, **inventaire de chaque table avant et après** (lignes, valeurs saisies et empreinte de leur contenu) avec arrêt en clair au moindre écart, recette avec la dernière sauvegarde réelle qui prouve aussi que le contrôle voit une perte, fiche d'une page pour le propriétaire avec le retour arrière. Leçon d'un cas réel, à la demande de l'utilisatrice.
- **Guichet : tout ce qui s'affiche s'ouvre** (`references/guichet.md`) : chaque objet ouvre sa fiche et ses objets liés, chaque chiffre de l'accueil se déplie jusqu'à la ligne et à l'action qui la règle, pile de retour (« ← Revenir à … », Échap), petites décisions prises dans la fiche. Lecture des images d'un classeur (flottantes et « dans la cellule »), dépôt de photos réduites en une seule écriture.
- `references/widgets.md` : ouvrir une pièce jointe par `fetch` et une adresse `blob:` (le cadre du widget n'ouvre pas toujours de nouvel onglet) ; `img.complete` est vrai pour une image sans adresse ; une liste de références se lit `[12,13]` en SQL et `["L", 12, 13]` en REST.

## 1.5.1 — 2026-12-06
- Deux leçons d'un cas réel (base de maintenance des bâtiments : contrats des mainteneurs lus au guichet, pénalités de retard calculées), dans `references/widgets.md` : dans un vrai Grist, une case Nombre, Entier ou Référence laissée vide se lit `0`, pas `null` (le Grist simulé des tests ne le montre pas) ; pdf.js rend inutilisable le tampon qu'il lit (calculer l'empreinte avant).

## 1.5.0 — 2026-12-06
- **Importer un dossier entier** (modèle de guichet 2.1.0, action de type `dossier`). Pour le cas le plus défavorable : des tableurs rangés partout, sur de nombreux niveaux de sous-dossiers, avec des copies, des anciennes versions, des fichiers protégés. Le navigateur lit le dossier sur le poste (rien n'est envoyé, aucun outil à installer) ; chaque fichier est classé avant toute écriture ; ce qui est sûr est importé d'un coup ; le reste s'ouvre dans l'import habituel puis ramène au bilan. Ce qui est appris sur un fichier (colonnes, nom rattaché) débloque les fichiers de même forme.
- **Rien n'est écrit sans certitude** : modèle de fichier déjà validé ou titres exactement attendus, tous les noms connus de la base, action à clé. Copies identiques importées une fois (empreinte du contenu), version la plus récente prioritaire, dossier repassé sans doublon, lecture et import interruptibles. Journal facultatif (table `Imports`) : un fichier vérifié à la main n'est plus proposé.
- **Un fichier par site** : « le nom du fichier » peut tenir lieu de colonne, comme « le nom de la feuille » ; la consigne est retenue avec le modèle de fichier.
- **« Imprimer » ne reste plus sans effet.** Leçon d'un cas réel : sur certaines instances, le cadre isolé du widget ignore la fenêtre d'impression, sans erreur. Le modèle le détecte et propose « Télécharger la fiche à imprimer » ; les rubriques repliées et les pastilles de couleur s'impriment. Le conseil « utilisez le menu du navigateur » est retiré (il imprimait toute la page Grist).
- Tests : `test_importer_un_dossier_entier` et `test_imprimer_ou_telecharger` (3 moteurs), dossier piégé dans le test d'injection, dossier et impression dans `tests/test_guichet_grist_reel.py`. Référence : `references/guichet.md` (« Importer un dossier entier », « Imprimer sans rester bloqué »).

## 1.4.0 — 2026-12-06
- **Le modèle de guichet fait désormais tout ce que décrit la méthode** (`assets/widgets-modeles/guichet.html`, version 2.0.0). Jusqu'ici, le modèle ne savait qu'ajouter des lignes ; le reste était à reconstruire à partir du texte. On n'adapte toujours que le bloc `CONFIG`.
- **Importer un fichier Excel, un CSV ou des cellules copiées-collées**, sans rien installer : lecteur `.xlsx` inclus dans le widget (aucune bibliothèque extérieure), ligne des titres et colonnes retrouvées d'après les synonymes (`syn`), feuilles aux mêmes titres importées d'un coup (un onglet par site ou par famille), « la même valeur pour toutes les lignes », noms écrits autrement reconnus, nom inconnu rattaché à la main puis appris, aperçu, une seule écriture. Fichier réimporté : rien à écrire ; valeur déjà saisie : jamais remplacée ; correspondance retenue dans une table `Modeles_import` (facultative).
- **Consulter** : action « Voir… » (fiche d'identité d'un objet, rubriques liées, bouton de l'action utile dans chaque rubrique, impression). **Suivre** : changer un statut, noter la suite donnée, date de clôture posée seule, sans écraser ce qu'un collègue vient de modifier.
- **Accueil pensé pour un nouvel arrivant** : encadré « Nouveau dans l'équipe ? » (situations du métier → action, lexique), recherche, chiffres du jour, « Je faisais ça dans mon tableur », actions rangées par intention, une phrase sous le titre de chaque action.
- **Retour toujours possible** : barre collée en haut, bouton en bas, touche Échap, confirmation si une saisie n'est pas enregistrée ; le site sur lequel on travaille est gardé d'une action à l'autre.
- Tests : `tests/test_guichet.py` étendu (nouvel arrivant, « Voir », retour, suivi, import d'un classeur à deux feuilles, d'un CSV, de cellules collées, import simultané d'un collègue, dates des tableurs) sur Chromium, Firefox et WebKit ; test d'injection étendu à toutes les vues et vérifié par des failles volontaires ; nouveau `tests/test_guichet_grist_reel.py`, à lancer contre un Grist de test.
- README : captures d'écran du modèle (accueil, import, fiche), sur les données fictives.

## 1.3.0 — 2026-12-06
- **Tout se termine au guichet.** Nouvelle règle dans `references/guichet.md`, tirée d'une impasse rencontrée en service : le guichet reconnaissait un fichier puis renvoyait vers une autre page, sans rien importer. Une page existante s'affiche désormais dans le guichet : `assets/pages-integrees/pont.html` (remplace l'accès direct à Grist dans la page) et `hote.js` (cadre côté guichet, messages limités à trois appels et acceptés du seul cadre ouvert). Test `tests/test_pages_integrees.py` sur Chromium, Firefox et WebKit.
- **Importer n'importe quel tableur au guichet** : méthode de l'assistant (ligne des titres, nature des lignes, correspondance des colonnes par synonymes, colonnes sans équivalent gardées en commentaire, valeurs saisies jamais remplacées, modèle de fichier retenu) et pièges rencontrés (motifs trop larges, fiche prise pour un tableau de suivi).
- Guichet : suivre autant que créer (lever une anomalie, noter un contrôle), retour toujours visible, recherche et chiffres du jour à l'accueil, encadré « Je faisais ça dans mon tableur ».
- Icônes : symboles Unicode 6.0 seulement (carrés vides sur les postes sous Windows ancien), dans `compatibilite-navigateurs.md`.

## 1.2.0 — 2026-12-05
- **Guichet : une seule page d'entrée pour faire adopter la base.** Nouveau modèle `assets/widgets-modeles/guichet.html` : des actions dans les mots du métier (ajouter un site, un équipement, enregistrer un contrôle avec son rapport, signaler une anomalie) qui écrivent directement dans les vraies tables, sans table « surcouche ». On n'adapte que le bloc `CONFIG` (tables, champs, clé métier, cas proches) ; les colonnes absentes de la base sont ignorées et signalées.
- **Aucun doublon, en deux vérifications** : avant d'écrire, relecture de la base et comparaison sur une clé simplifiée (« P 12 », « p-12 » et « P12 » sont égaux) : doublon exact refusé, date à quelques jours près, texte très proche ou fichier du même nom à confirmer ; après avoir écrit, nouvelle relecture : si un collègue a enregistré la même chose au même instant, les deux lignes sont réunies (la plus ancienne reste, chacun ne retire que la sienne). Double clic sans effet, écriture en une seule action (Ctrl+Z).
- Nouvelle fiche `references/guichet.md` : pourquoi pas une table surcouche, quand proposer un guichet, questions à poser (actions, utilisateurs d'aujourd'hui et de demain, ce qui se crée tout seul, suite des signalements), clés métier, pièces jointes (en-tête `X-Requested-With` exigé par Grist), menu « Pour aller plus loin », droits par profil (mainteneur, chargé, lecteur, contributeur) et leurs limites avec les widgets.
- Méthode : étape 4 bis dans `SKILL.md`, principe « une base adoptée a une porte d'entrée », question et signaux dans le questionnaire, ordre du menu et clé métier dans la modélisation, rubriques guichet et utilisateurs dans la fiche de cadrage, profils et règles d'accès dans la fiche pour le service informatique, `PROMPT-SYSTEME.md`.
- `widgets.md` : dépôt d'un fichier en pièce jointe ; règle « vérifier encore après avoir écrit ».
- Tests : `tests/test_guichet.py` (même chose écrite autrement, double clic, deux enregistrements simultanés, date proche, texte proche, fichier déjà déposé, colonnes absentes) sur Chromium, Firefox et WebKit ; test d'injection étendu au guichet ; `verifier.py` contrôle les 6 widgets.

## 1.1.0 — 2026-12-04
- **Analyseur de rapports (widget 0.3.0) : relancer l'analyse d'un même rapport remplace la précédente au lieu de s'y ajouter.** Les constats sont rapprochés un pour un des anomalies déjà produites par le widget et les mettent à jour (texte, gravité, équipement) sans changer leur statut ni le commentaire du bureau ; une anomalie du même rapport qui n'est plus retenue est retirée, sauf si elle est déjà suivie (statut changé, date de levée, commentaire) ; une anomalie saisie à la main n'est jamais touchée. Bandeau qui annonce les ajouts, mises à jour, retraits et anomalies gardées ; écriture en une seule action (un seul Ctrl+Z) ; garde contre le double clic ; relecture de la table avant d'analyser et avant d'écrire (un statut changé entre-temps par un collègue est pris en compte).
- Règles « widget qui écrit » (`references/widgets.md`) : relire avant d'écrire, clé tolérante, refaire remplace au lieu d'ajouter, ne jamais toucher à ce qu'un humain a saisi ou suivi, annoncer puis dire ce qui a été écrit, un seul enregistrement à la fois ; écriture groupée par `applyUserActions`. Même règle dans `SKILL.md` et `PROMPT-SYSTEME.md`.
- Reprise des données (`references/reprise-donnees.md`) : import par vagues d'une base en service, sans vider ni dupliquer (mise à jour sur une clé stable, réimport testé deux fois), repérage des doublons venus d'une saisie à la main.
- `tester_widget.py` : `applyUserActions` simulé (tout ou rien, colonne inconnue refusée comme dans Grist) ; page de test déclarée en UTF-8 (accents corrects sous WebKit).
- Schéma d'exemple et données de test : colonnes `Famille`, `Date_constat`, `Date_levee` et `Suite` de la table Anomalies, que les widgets modèles écrivaient déjà (une base construite d'après l'exemple refusait l'enregistrement).

## 1.0.0 — 2026-12 (première publication)
- **Parcours selon l'infrastructure** : assistant en ligne ou local, Grist en ligne, auto-hébergé ou instance mutualisée ; une seule question posée à l'agent (`references/parcours.md`).
- **Nouvelle étape 7 « Reprendre les données réelles »** (`references/reprise-donnees.md`) : modèles d'import, remise en forme sur le poste, import par l'interface ou par l'API, contrôles.
- **Nouveaux outils** : `modeles_import.py`, `convertir_grille.py` (grilles calendrier, avec ou sans matin / après-midi, jours fériés calculés), `importer_grist.py` (contrôles avant écriture, références résolues, comptes vérifiés).
- **Lanceurs à double-cliquer** (Mac, Linux, Windows).
- **Fiche pour le service informatique** (`references/fiche-service-informatique.md`).
- **Point de départ « captures d'écran »**, avec rappel de masquer les noms.
- `inspecter_grist.py` : signale l'historique du document, les adresses de courriel présentes, la langue et le fuseau.
- `creer_base_grist.py` : certificat interne (`--cafile`), erreurs réseau expliquées, fuseau Europe/Paris, références non trouvées signalées, clé de table reprise du schéma.
- `tester_widget.py` : le Grist simulé garde les écritures.
- `analyser_tableurs.py` : repère les grilles calendrier.
- Documentation : limites des widgets (identité, mémoire), téléchargement sans historique, plan de repli quand le connecteur ne peut pas ajouter de colonne.
- Licence EUPL 1.2, mentions des composants tiers.
