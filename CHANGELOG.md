# Journal des versions

## 2.29.0 — 2027-01-01
- **« Planning en temps annualisé » 1.4.0 : la délibération a sa place** (skill 1.27.0). Elle autorise le temps annualisé et fixe ce que les textes laissent à décider ([décret n° 2001-623, article 4](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000043498472)). [Essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=planning-annualise), page « Règles du temps ».
- **Sept points, un par un** : fixé, pas encore, sans objet. En face de chacun, ce que la base compte vraiment. Un forfait d'absence, ou moins de 1 607 heures, que le texte ne prévoit pas se signale.
- **Le PDF se joint en un clic**, et chaque agent le télécharge depuis sa page. Il le lit, il ne le change pas.
- **En droit privé**, la même carte sert à l'accord collectif.
- **La base ne lit pas le texte** : les valeurs se reportent à la main, et c'est voulu.
- **Une base déjà remplie** reçoit tout cela par « Entretenir la base », « Chercher une mise à jour ». Si les droits sont posés, les refaire ensuite dans « Gérer la base » : d'ici là, seul le gestionnaire peut noter la délibération.
- **La méthode s'enrichit** : le tour de l'ergonome, personne par personne ; dessiner un habit ; vérifier une règle de droit. [Écrans, L et M](construire-base-grist/references/ecrans.md) · [Modéliser](construire-base-grist/references/modelisation.md).
- Tests : la délibération notée, le PDF joint puis relu à l'octet près, dans un vrai Grist ; un compte de chaque profil ; la mise à jour depuis les versions 1.0.0, 1.1.0, 1.2.0 et 1.3.0, remplies.
- **Connu** : aucun modèle de délibération n'est fourni ; le demander au centre de gestion.

## 2.28.0 — 2027-01-01
- **« Planning en temps annualisé » 1.3.0 : un planning Excel en grille entre dans la base, sans ressaisie et sans un nom** (skill 1.26.0). Page « Reprendre un Excel ». [Essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=planning-annualise) avec [un planning inventé](docs/fichiers/planning-excel-invente.xlsx).
- **Le fichier tel qu'il est** : une feuille par mois, par semaine ou pour l'année ; les personnes en lignes ou en colonnes ; des horaires écrits, des codes, des durées, ou seulement des couleurs ; des cases fusionnées ; une année scolaire. La légende du fichier est lue, et répond à la plupart des questions.
- **Une question par code, jamais par case.** La carte du fichier montre ce qui n'est pas encore compris. Un fichier qui ne note que les absences est reconnu : la page demande alors ce que vaut une case vide.
- **Chacun reçoit un numéro ou un prénom** avant toute écriture. La liste qui dit qui est qui se télécharge, se garde à part, et resservira l'an prochain. Le fichier est lu sur le poste.
- **Les semaines types se retrouvent seules** : les semaines qui se ressemblent sont réunies, le reste est noté jour par jour.
- **Vérifié avant, relu après** : le total du fichier est comparé à ce qui a été lu, puis chaque journée est relue dans la base. Repasser le même fichier n'ajoute rien. Tout peut se retirer d'un clic tant que la page reste ouverte.
- **Corrigé** : quand une mise à jour changeait aussi « Entretenir la base », Grist rechargeait cette page avant la fin, et une page nouvelle n'arrivait qu'au second clic. Elle se remplace maintenant en dernier, et redit le résultat. Depuis la 1.2.0, il faut encore deux clics.
- **Corrigé, dans les onze bases** : des écrans pourtant publiés n'étaient plus reconnus par « Entretenir la base », qui les croyait modifiés sur place et les laissait en l'état. Leurs empreintes sont ajoutées, et un essai relit toutes les versions de l'historique. Une base restée en partie ancienne se complète en cherchant de nouveau une mise à jour.
- **Guides relus pour les trois publics** : débutants (reprendre son Excel, garder ses données d'une version à l'autre), initiés (quel chemin pour quel planning, mettre à jour une base prête, ce que fait la personne qui la tient), experts (empreintes, grilles, pièges de Grist mesurés). Chaque page de base dit comment se mettre à jour. « Signal », une table technique, n'est plus annoncée comme une liste à remplir.
- Tests : six formes de plannings inventés, comparées jour par jour à ce qu'elles devaient dire, avec un Grist simulé et dans un vrai Grist ; une équipe de trente personnes, 10 950 journées, écrites et relues en moins de deux secondes.
- **Connu** : aucun vrai fichier de collectivité n'a encore été repris. Les couleurs d'une mise en forme conditionnelle ne se lisent pas, ni un ancien .xls, ni un horaire qui passe minuit. Un numéro n'est pas un anonymat.

## 2.27.0 — 2027-01-01
- **« Planning en temps annualisé » 1.2.0 : les règles corrigées, des écrans redessinés, et une page pour chaque agent** (skill 1.25.0). [L'essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=planning-annualise).
- **Quatre règles corrigées**, d'après les textes et les décisions : un jour de fractionnement vaut la durée moyenne des journées de la personne (Conseil d'État, 4 décembre 2023, n° 457244) ; un arrêt pendant un congé laisse le congé à prendre ; une absence compte les heures prévues ce jour-là, ou la durée moyenne en droit privé (Cour de cassation, 3 juin 2026, n° 24-19.545) ; les heures prévues ne sont plus confondues avec les heures vérifiées. S'y ajoutent les congés à poser, 31 jours de suite au plus, et le préavis avant de changer un horaire.
- **L'agent a sa page**, sur ordinateur et sur téléphone : ses jours, qui travaille avec lui, ses heures, ses congés. Il demande un congé, signale ses heures, fait vérifier un chiffre. Le service répond en un clic.
- **Chacun ne voit que lui** une fois les droits posés, et les horaires de ses collègues si le service le veut bien, sans savoir qui est en congé ou absent. Son menu n'a plus que deux pages. Essayé avec un compte de chaque profil.
- **Relue du point de vue de chacun** : le planning d'un téléphone est une liste, pas un tableau ; avant d'accepter un congé, le service voit les jours où il manquerait quelqu'un ; la semaine s'imprime pour le mur sans dire qui est en congé ou absent ; les ressources humaines n'affichent que les comptes à revoir ; une base vide dit par où commencer ; au clavier, les flèches parcourent l'année et la semaine.
- **Une base déjà remplie se met à jour** dans « Entretenir la base » : calculs, colonnes, pages et écrans, sans toucher à ce qui a été saisi, ni à une formule que le service a changée. En deux temps la première fois. [Comment cela marche](construire-base-grist/references/maintenance-base-en-service.md).
- **Un nouvel habit**, propre à cette base : l'année en ligne d'eau, une couleur par poste, des filets plutôt que des boîtes, la police Atkinson Hyperlegible. Clair et sombre, imprimable.
- Tests : la base et l'outil [Planning 1607](https://github.com/SandrineAnne/gerer-des-plannings-annualises) donnent le même résultat sur cinq plannings tirés au hasard, soit 34 898 valeurs ; `test_mise_a_jour_grist_reel.py` met à jour deux versions publiées, remplies, dans un vrai Grist.
- **Connu** : ni juriste, ni équipe réelle n'ont encore éprouvé ces règles. Un changement s'affiche aussitôt, mais aucun message ne part. Un planning Excel en grille ne se reprend pas encore.

## 2.26.0 — 2026-12-30
- **« Subventions sportives » : choisir son département, et ses vraies données publiques arrivent** (skill 1.24.0). Au guichet, « Importer », « Données publiques » : communes, cantons, population, contours de la carte, licences, clubs, équipements sportifs. Un département entier ou une intercommunalité. Sans compte, sans clé, sans script. Rien n'est écrit sans accord, et les dossiers inventés partent en même temps. [L'essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=subventions).
- **Chaque année, trois gestes** : relire les chiffres officiels en un clic ; reprendre barèmes, dates et crédits avec un classeur prérempli et un prompt pour l'assistant IA ; comparer les licenciés déclarés à l'état de chaque comité. Une ligne sans source est refusée.
- **Toutes les années** : statistiques, cartes et évaluation se lisent sur une année ou sur toutes ; ce qui monte, ce qui baisse, qui est nouveau, qui n'est plus là. La démonstration a trois années de plus.
- **La page « Évaluation » est refaite** : une phrase par objectif, une fiche par indicateur, cent carrés pour une part, des colonnes qui partent de zéro pour un nombre. Les petites courbes sans échelle ont disparu : elles exagéraient.
- **D'où vient chaque chiffre** : la base dit sa source, son année, et le jour où il a été relu.
- Corrigé : la version 3.0.0 de la base était annoncée sept fois dans « Entretenir la base ». La carte se redessine quand le territoire change. Un barème sans année reste valable quand un barème daté arrive pour d'autres lignes. `preparer_subventions.py` écrit l'année et la source des données.
- Tests : les sites publics sont imités, champ pour champ, y compris en panne ; le classeur fait l'aller-retour ; le guichet et le script disent la même chose. Essayé pour de vrai avec six territoires, dont le Pas-de-Calais dans un vrai Grist.
- **Connu** : les licences par commune ont deux ans de retard, et le dernier recensement est semi-définitif ; Mayotte n'y figure pas. L'état d'un vrai comité et le prompt d'une vraie délibération restent à essayer.

## 2.25.0 — 2026-12-28
- **« Subventions » laisse la place à « Subventions sportives, du dépôt au vote »** (skill 1.23.0), née du besoin d'un vrai service. Les écrans, les règles de calcul et les documents sont ceux de l'outil ; le département, les clubs et les montants sont inventés. [L'essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=subventions).
- **La chaîne entière** : l'export de la plateforme arrive au guichet, le montant se calcule d'après le barème, la base signale ce qui cloche, une personne décide. Le rapport, l'annexe, la délibération et les conventions sortent en Word. Puis la séance, les cartes, les statistiques et l'évaluation.
- **Tout pour la refaire** : [`docs/cas-subventions.md`](docs/cas-subventions.md) donne la méthode en sept étapes, ce qu'il faut réunir, les phrases à dire à l'assistant, et la commande qui prépare la base avec les communes, les licences et les équipements de votre territoire (données publiques).
- **Les sources des écrans** sont dans `bases/subventions/sources/`, et dans la skill de la base.
- **L'exemple du robot de nuit** est rangé dans `docs/robot/`, hors de la skill, limitée à 200 fichiers.
- **Droits** : dans cette base, un vote enregistré ne se modifie plus que par un responsable ou un gestionnaire. Corrigé : `poser_droits.py` écrivait deux fois les règles d'une table « Imports » décrite par la base.
- **L'ancienne base** (enveloppes, versements, aides de toutes sortes, plus simple pour une petite commune) reste dans [la version 2.23.1](https://github.com/SandrineAnne/construire-base-grist-avec-un-llm/tree/8ed4b937751ff6e477bebfe75d438727a45eb73f/bases/subventions). Une base déjà installée continue de marcher ; ses écrans ne se mettent plus à jour depuis ce dépôt.
- Tests : `test_subventions.py` (règles, import, documents, effacement, injection), `test_subventions_grist_reel.py` (de l'export au vote, dans un vrai Grist), droits essayés avec cinq comptes.
- **Connu** : pas encore employée en production. Le modèle de convention est à faire approuver par un juriste. Le titre des colonnes varie d'une plateforme à l'autre : essayer l'import avec les vôtres.

## 2.24.0 — 2026-12-28
- **Qui tient la base, qui voit quoi** (skill 1.22.0). Page illustrée : `docs/gerer.md`.
- **« Gérer la base », dans les onze bases** : une carte par personne, les droits posés en deux clics sans clé, les demandes d'évolution. Un gestionnaire, un remplaçant.
- **Droits jusqu'à la cellule** : l'assistant pose cinq questions, en tire les règles et les relit en français. Il signale les formules qui répéteraient ce qu'on cache. Les écrans disent « 🔒 réservé » au lieu de paraître vides.
- **Maintenance pour la DSI**, et cinq gestes pour qui n'a pas de service informatique.
- **Pour tout projet** : seul, en petite équipe, dans une organisation. La taille décide des pages, des droits et des fiches.
- **Un fichier « structure » rempli de vraies données est repéré avant d'être lu.**
- Corrigé : la page « Semaines types » s'appelait « De quand à quand ? » dans la mise à jour en un clic ; les bases déjà installées sont reconnues. Le moteur d'écrans copié dans un projet dit quels scripts lui ajouter.
- Tests : `test_gerer.py`, sur deux projets sans rapport avec une collectivité ; `test_gerer_grist_reel.py`, cinq comptes dans un vrai Grist.
- **Connu** : pas encore essayé par une équipe qui ne connaît pas le projet, ni sur une base en service. Une base installée avant cette version reçoit la page par une évolution, pas par la mise à jour en un clic.

## 2.23.1 — 2026-12-27
- **« Planning en temps annualisé »** : la date de relecture des textes est une vraie date, le 27 décembre 2026. Elle était calculée le jour de la fabrication : refabriquer la base faisait croire à une relecture.
- Au bout d'un an, « Entretenir la base » demande de relire les textes.

## 2.23.0 — 2026-12-27
- **Onzième base : « Planning en temps annualisé »** (skill 1.21.0), pour une piscine, un office de tourisme, des ATSEM. La semaine à tenir, qui peut remplacer sans gêner un repos, et les 1 607 heures de chacun, expliquées ligne par ligne sur une feuille à remettre. [L'essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=planning-annualise).
- Dix pages, treize contrôles, sept gestes d'entretien. Chaque seuil contrôlé porte son texte, relu sur Légifrance le 27 décembre 2026.
- Tests : `test_planning_annualise.py` recompte les heures et les manques sans lire les formules ; `test_planning_annualise_grist_reel.py`, parcours complet dans un vrai Grist, jusqu'à repartir d'une base vide.
- **Les écrans d'exemple du moteur ne sont plus rangés dans la skill** : `assembler.py` les fabrique d'une commande. Une skill s'enregistre jusqu'à 200 fichiers ; il en reste six.
- **Connu** : les jours fériés locaux, les majorations et les heures réellement pointées ne sont pas gérés. Pas encore essayée par une équipe réelle.

## 2.22.0 — 2026-12-27
- **Les dix bases suivent la règle « des écrans, pas des tableaux »** (skill 1.20.0). Aucune n'est la copie d'une autre : pour chacune, on est parti de qui l'ouvre, quand, et avec quelle question. Les essayer : `docs/ecrans.md`, « Dix bases, dix questions ».
- **Nouvelle base : « Prêt de salles »**, de l'appel téléphonique à la clé rendue. Deux bases sont retirées : « Achats, stock et budget », trop loin du quotidien des collectivités, et « Relation avec les communes », dont on ne voyait pas d'emblée l'utilité. Elles restent dans l'historique (2.21.0).
- **Partout** : « Entretenir la base » (contrôles, gestes du mois, exemples effacés d'un clic, écrans mis à jour en un clic) et « Listes et réglages ».
- **Trois images de plus** dans `docs/trouvailles.md` : ce qui est libre, les prochains jours, qui resterait présent.
- Aperçus et captures refaits. Exemples inventés rendus plus crédibles.
- Tests : `test_ecrans_bases_grist_reel.py`, dans un vrai Grist. Chaque page de chaque base s'ouvre, un geste de tous les jours est suivi jusque dans les formules, puis les exemples sont effacés et la base vide s'ouvre encore.
- **Connu** : ces écrans n'ont pas encore été essayés par des agents qui ne les connaissent pas. GitLab : toujours pas essayé.

## 2.21.0 — 2026-12-27
- **« Subventions », première base sans aucun tableau au menu** (skill 1.19.0) : sept pages, chacune pour une personne et un moment. [L'essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=subventions).
- **De quoi refaire les autres** : écrans, menu et « Entretenir la base » se décrivent dans le `.json` de la base.
- **Les écrans d'une base se mettent à jour en un clic** depuis ce dépôt : `bases/subventions/ecrans/versions.json`.
- Corrigé : au guichet des subventions, « Importer un dossier entier » ouvrait « Nouvelle demande ». Détail : `construire-base-grist/CHANGELOG.md`.
- **Un robot de nuit** pour n'importe quelle base : page publique à jour au matin, courriel si la base cloche. Présentation : `docs/automatiser.md`.
- **Neuf images qui remplacent un tableau** : `docs/trouvailles.md`, avec le code de chacune.
- Tests : écrans de chaque base sous deux navigateurs, contrôles de la règle, robot (`test_automatique.py`), parcours complet dans un vrai Grist (`test_subventions_grist_reel.py`).
- **Connu** : les dix autres bases ne suivent pas encore la règle.

## 2.20.0 — 2026-12-26
- **Des écrans, pas des tableaux** (skill 1.18.0) : la règle, son garde-fou, un moteur d'écrans prêt à régler avec trois exemples, et la page « Entretenir la base ». Page illustrée : `docs/ecrans.md`.
- **Mise à jour des écrans en un clic**, depuis GitHub, un GitLab ou tout site qui se laisse lire depuis Grist. Essayée sur une vraie base avec GitHub ; GitLab reste à essayer.
- **`.gitlab-ci.yml`** : annoncé par `PUBLIER.md`, il manquait. Contrôles et site d'essai, pour qui tient sa propre copie.
- Nouveau modèle « suivi des demandes », contrôle des liens d'une base, nettoyage d'un modèle avant de le partager. Détail : `construire-base-grist/CHANGELOG.md`.
- Tests : `test_ecrans.py`, `test_suivi.py`.
- **Connu** : les onze bases prêtes ne suivent pas encore la nouvelle règle.
- Page d'accueil du site : protection contre le code injecté (politique de sécurité du contenu), sans aucun script autorisé.
- Contrôles automatiques : actions GitHub figées sur une version vérifiée.

## 2.19.0 — 2026-12-24
- **Les droits, prêts à poser** (skill 1.17.0) : `poser_droits.py` lit la description d'une base et pose les règles d'accès (propriétaire, responsable, contributeur, lecteur ; personne absente de la table « Accès » : rien). Périmètre par direction, étape figée, colonnes réservées. Guide : `references/droits.md`, dont la question « et si on ne donnait que les formulaires ? ». Dans la skill générale et dans chaque skill de base.
- **Base budget : « Une question ? »**, l'assistant de l'écran des directions. Sans IA : il lit les montants de la base, n'en invente aucun, n'envoie rien.
- Base budget : la recherche se fait au début des mots (« apa » ne trouve plus « capacité »).
- Tests : `test_droits.py`, `test_droits_grist_reel.py` (quatre bases, cinq comptes, un vrai Grist), questions à l'assistant dans `test_base_budget.py`.

## 2.18.0 — 2026-12-24
- **Les onze bases s'essaient en ligne**, dans un vrai Grist, sans compte ni installation : page d'accueil `index.html`, un bouton « Essayer en ligne » et un bouton « Télécharger la base Grist » par base. Tout se passe dans le navigateur, rien n'est enregistré. Le moteur (grist-static 0.1.6, Grist Labs) est hébergé avec le site, version figée.
- **Un dossier par base** (`bases/`), avec tout pour la refaire à trois niveaux : pas à pas pour débuter, tables et écrans prêts à coller pour adapter, code et commandes pour développer.
- **Une skill par base**, téléchargeable en un fichier, qui se suffit à elle-même. Celle du budget passe de `budget-collectivite-grist/` à `bases/budget-collectivite/`.
- Tests : `test_bases.py` (dossiers à jour, skills essayées seules), `test_essayer.py` (les onze bases ouvertes, saisie et recalcul, trois navigateurs).

## 2.17.0 — 2026-12-24
- **Onzième base prête : le budget d'une collectivité** (skill 1.16.0), données fictives. Cinq pages : écran des directions (suivi ligne à ligne, points d'attention, tendances depuis 2019, besoins pour la DM et le BP suivant), consolidation des finances, synthèses pour les élus et rapports en Word, guichet, statistiques. Mode d'emploi et adaptation : `references/base-budget.md`.
- **Skill dédiée `budget-collectivite-grist`** : refaire la base avec les chiffres de sa collectivité, sans que l'assistant les voie. Cas d'usage complet : `docs/cas-budget.md`.
- **`preparer_budget.py`** : de l'extraction d'un logiciel financier (CSV ou Excel, commune, intercommunalité ou département) à la base remplie, puis mises à jour des seuls montants. Aucun montant dans les messages, contrôle d'équilibre, totaux relus. Exemple fourni : une ville inventée.
- **`fabriquer_base.py`** : une base peut avoir ses propres écrans (`"modele": "ma-base/ecran.html"`, `"icone"`) ; dates et heures relatives aussi dans les colonnes DateTime.
- **Valeurs proposées** dans un schéma (`"defaut"`, `"defaut_suit"`) : une colonne se remplit d'après une autre et reste modifiable. Listes de références dans les données fictives.
- Tests : `test_base_budget.py` (totaux affichés égaux aux données, aucune injection, base vide), geste ajouté aux essais sur un vrai Grist.

## 2.16.1 — 2026-12-23
- **Documentation refaite pour trois lecteurs.** Le README passe de 4 300 à moins de 700 mots et n'est plus qu'un accueil : une image avant / après, trois portes, les dix bases, les limites.
  - `docs/decouvrir.md` : pour qui ne connaît rien. Essayer en trois gestes, les questions qu'on n'ose pas poser, un lexique.
  - `docs/construire.md` : pour qui a un besoin. Quoi dire à l'assistant, les étapes, les données, la liste à cocher avant d'ouvrir à l'équipe.
  - `docs/technique.md` : pour les personnes techniques. Trois commandes, architecture, choix de conception, pièges de Grist mesurés, tests, sécurité, limites.
  - Les exemples illustrés, inchangés, sont dans `docs/exemples.md`.
  - L'Atelier Excel a son encart sur l'accueil et sa page : où le récupérer, quel outil pour quel souci.
- README de la skill (1.15.1) ramené à l'essentiel, liens valables hors du dépôt.
- `tests/test_documentation.py` : liens et images, longueur et vocabulaire de l'accueil, exemple de code réellement valide.

## 2.16.0 — 2026-12-23
- **Dix bases prêtes à ouvrir** (skill 1.15.0), données fictives, en `.grist` à importer et en `.json` à reproduire ou adapter : aides aux étudiants et professionnels de santé, subventions, relation avec les communes (CRM), achats-stock-budget (petit ERP), bâtiments, ateliers, planning, conventions, prêt de matériel, véhicules. Vitrine de toutes les possibilités, avec les limites : `docs/demonstrations.md`.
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

## 2.15.0 — 2026-12-23
- **Atelier Excel** (0.9.1, skill 1.14.0), qui **remplace `diagnostic-excel.html`** : toutes les fonctions du Diagnostic y sont, plus cinq outils (allègement, import CSV, découpe, vérification avant envoi, comparaison de deux fichiers) et le nettoyage des accents, téléphones, doublons et écritures différentes. Réglages d'accessibilité (texte plus grand, contraste renforcé, lecture vocale locale). Sources séparées, JSZip 3.10.2 officiel vérifié par empreinte, politique de sécurité resserrée.
- Nouvel usage : **vérifier après l'import** que rien ne s'est perdu, en comparant l'export de la table Grist avec le fichier d'origine.
- Corrigé : deux lignes identiques n'étaient pas signalées comme doublon dès que le tableau contenait une colonne calculée.
- **Chaîne complète éprouvée sur un vrai Grist** (1.7.23) : nouveau test `tests/test_chaine_grist_reel.py` (création par l'API, préparation, import, report d'évolutions, comparaison). `tests/test_guichet_grist_reel.py` ferme la visite d'accueil que Grist montre aux comptes neufs.
- `creer_base_grist.py` : le message final ne demande plus de créer des pages que Grist a déjà créées.
- Astuce sur la préparation d'un classeur réécrite : l'outil est fourni, le prompt pour le faire fabriquer est retiré. `PUBLIER.md` : numéros de version à jour, vérifier que le fichier `.skill` est bien joint.

## 2.14.0 — 2026-12-15
- **Outils du navigateur** (skill 1.13.0), pour reprendre des données Excel sans Python : deux pages autonomes, hors ligne, livrées dans `construire-base-grist/assets/outils-navigateur/`, sources dans `outils-navigateur/`.
  - **Diagnostic Excel** (0.2.0) : nettoie un classeur quelconque, corrections « sûres » ou « à valider », deuxième vérification, comparaison avant / après, copie corrigée.
  - **Comparateur Grist et Excel** (7.0.0), rendu générique à partir d'un outil écrit pour une base d'ateliers : colonnes reliées par leur titre ou à la main (choix gardés), valeurs contre listes de choix et tables liées, conversions de type, clé au choix (doublons, lignes déjà dans Grist et leurs écarts), séries numérotées, réglages métier enregistrables sans aucune donnée (exemple fourni : activité faite de séances) ; classeur à importer sans formule, avec traçabilité.
  - Sécurité : aucune connexion possible, bibliothèques embarquées vérifiées par empreinte (SheetJS passé de 0.18.5 à 0.20.3 : failles connues de lecture de fichiers piégés corrigées), valeurs des fichiers insérées comme du texte, exports CSV neutralisés.
  - `outils-navigateur/assembler_outil.py` : assemblage à l'identité d'une organisation (nom, référent, contact, couleurs) ; identité piégée refusée.
  - Nouveaux tests `tests/test_outils_navigateur.py` (Chromium et Firefox, fichiers fictifs de `tests/outils_navigateur_fictifs.py`).
- README : section « Sans Python, dans le navigateur » et captures ; tableau « quel modèle pour quel besoin » ; sécurité ; composants tiers. AGENTS.md : règles des outils du navigateur.

## 2.13.0 — 2026-12-15
- **Planning d'équipe** (skill 1.12.0) : nouveau modèle `planning-equipe.html`, pour remplacer le tableau Excel partagé où chacun colorie ses jours.
  - Grille du mois par équipe : présents du jour, en rouge sous l'effectif minimum ; week-ends, jours fériés (calculés) et fermetures grisés, vacances soulignées, demandes en attente marquées.
  - Pose des jours : clic ou glissé sur le calendrier, journée, matin ou après-midi, code, précision, statut ; solde de congés ; une seule ligne par agent et par jour (relecture avant et après l'écriture, saisies simultanées réunies) ; annulation de chaque saisie.
  - Tableau de bord : congés par mois et par statut, taux d'absence, familles de codes, équipes, jours en tension, soldes.
  - Fonctionne avec des colonnes Référence ou texte ; démonstration `?demo=1`.
  - Saisie par les agents en trois temps (qui êtes-vous, quels jours, quoi) avec un grand calendrier lisible ; consigne propre au service (`aideSaisie`).
  - Structure `assets/exemples/schema-planning-equipe.json` et classeur fictif `assets/exemples/planning-excel-fictif.xlsx`, converti par `convertir_grille.py`.
  - Nouveaux tests `tests/test_planning.py` ; test d'injection étendu au planning.
- Recherche des listes déroulantes (modèle 2.7.5, recopié dans tous les widgets) : le nombre de choix annoncé ne compte plus la ligne vide « — Choisir — ».
- **Relecture d'ensemble** :
  - README réorganisé pour des non-informaticiens : ce que vous obtenez, comment ça se passe, exemples rangés par besoin (guichet, planning, indicateurs, statistiques, cartes, reprise), tableau « quel modèle pour quel besoin », partie pour les gestionnaires, puis la partie technique ; captures secondaires repliées.
  - SKILL.md : principe « la base vit après la livraison » ; étape 4 qui part toujours d'un modèle ; contenu à jour (10 modèles).
  - `references/widgets.md` : catalogue des modèles et section planning.
  - `PROMPT-SYSTEME.md` : planning et contrôle des fichiers avant import (`preparer_import.py`).
  - README de la skill : modèles prêts à régler, partie pour les gestionnaires.
  - Version de Python alignée (3.9 ou plus).

## 2.12.0 — 2026-12-14
- **Statistiques et cartes de n'importe quelle table** (skill 1.11.0) : nouveau modèle `indicateurs.html`, sur le moteur des statistiques d'activité.
  - Lit la structure de la table (types, libellés, colonnes Référence suivies jusqu'à la table liée : « Site › Commune ») et reconnaît seul commune, dates, échéance, nom, coordonnées, catégories, nombres, alertes et lignes qui décrivent des personnes.
  - Onglets : tableau de bord, territoires, cartes (indicateur par territoire, communes sans ligne, carte des lieux), détail, réglages gardés dans le widget.
  - Bloc `CONFIG` pour figer le réglage validé ; démonstrations `?demo=equipements`, `?demo=subventions`, `?demo=personnes`.
  - Nouveaux tests `tests/test_indicateurs.py` ; test d'injection étendu aux libellés de colonnes et aux tables liées.
- SKILL.md, `PROMPT-SYSTEME.md`, `references/widgets.md`, AGENTS.md : pour des chiffres et des cartes, on règle ce modèle au lieu d'écrire un tableau de bord à la main. Visuels du README.

## 2.11.0 — 2026-12-14
- **Statistiques et cartes d'une activité** (skill 1.10.0), repris de widgets en service et rendus génériques :
  - nouveau modèle `statistiques.html` : tableau de bord, intervenants, participants, territoires, cartes colorées (secret statistique, zones blanches et éloignement, bassin d'origine), PDF A4 paysage sans bibliothèque ;
  - nouveau modèle `carte-seances.html` : séances sur fond IGN ou OSM, regroupements du territoire ;
  - nouveau script `preparer_territoire.py` (lanceur, option 9) : fond de carte de tout département ou d'un GeoJSON, découpages de l'organisation, territoire fictif de démonstration ;
  - documentation et visuels du README.
- Défaut corrigé au passage : la valeur et le sous-titre d'un chiffre clé n'étaient pas échappés ; le test d'injection l'a montré.

## 2.10.0 — 2026-12-11
- **Maintenir et faire évoluer une base en service sans que l'assistant lise les données** (skill 1.9.0, étape 8) : l'assistant travaille sur une copie sans données (« Dupliquer le document », « Comme modèle ») ; nouveau `reporter_evolutions.py` (lanceur, option 8) qui compare la copie modifiée et la base en service structure contre structure, écrit un plan sans données, télécharge une sauvegarde, simule, puis applique avec inventaire avant et après. Ne supprime ni ne renomme rien, ne touche pas aux droits ; colonne de secours contrôlée quand une colonne de saisie devient calculée ; listes de choix fusionnées ; code des widgets existants remplacé, code des nouveaux widgets prêt à coller. Nouvelle référence `references/maintenance-base-en-service.md`, section du README.
- Visuel d'appel refait : « Construire une base Grist, puis la faire vivre », avec l'étape 4 (la base évolue sur une copie sans données) et le guichet avec aide intégrée.

## 2.9.0 — 2026-12-11
- **Guichet unique : aide intégrée** (skill 1.8.0, modèle 2.2.0) : « ? Prise en main » (visite guidée, guide) et assistant « Une question ? » qui répond avec les mots de l'agent et ouvre la bonne action. Sans IA ni connexion. Captures du guichet refaites avec l'assistant.
- **Reprise de données de mauvaise qualité** : `preparer_import.py` contrôle et remet en forme les CSV avant l'import (lanceur, option 7) ; une décision par valeur douteuse ; rapport sans données ; guide pas à pas pour l'agent. Testé sur un jeu de données volontairement sale.

## 2.8.0 — 2026-12-10
- **Moderniser une base Grist existante** (skill 1.7.0, étapes 1 bis et 7 bis) : cartographie de la structure, nouvelle structure avec menus et sous-menus, widgets réécrits sans perte de fonction et testés sur un banc, puis reprise des données d'une ancienne base de structure différente par un outil HTML hors ligne (essai à blanc, rapport sans noms, un CSV par table) et un guide pas à pas. Nouvelles références `refonte-base-existante.md` et `reprise-ancienne-base.md`, dossier `assets/reprise/`, sept nouveaux scripts.
- **Une carte vide dit pourquoi** : `carte-etiquettes.html` explique l'absence de points (aucune ligne, colonnes masquées, aucune coordonnée, fond bloqué) et affiche une liste si Leaflet ne se charge pas ; règle ajoutée à `references/widgets.md`. Leçon d'un cas réel : carte vide après une reprise dans une instance locale.
- README : visuel d'appel, parties « Deux points de départ » et « Cartes et tableaux de bord », captures sur données fictives (`docs/images/`).

## 2.7.4 — 2026-12-07
- **Recherche dans les listes déroulantes** (nouveau `assets/widgets-modeles/recherche-listes.js`, inclus dans les modèles guichet, formulaire de saisie, fiche de sélection et analyseur PDF) : un champ « Rechercher parmi les N choix… » au-dessus de chaque liste de 7 choix ou plus, mots dans le désordre, sans accents ni majuscules, Entrée pour le seul choix restant, Échap pour vider ; la vue reçoit le `change` habituel. Règle ajoutée à `references/widgets.md` et `references/guichet.md` ; `tests/verifier.py` contrôle que chaque modèle à listes en a la copie exacte. Leçon d'un cas réel, à la demande de l'utilisatrice.

## 2.7.3 — 2026-12-07
- **Analyseur de rapports PDF** (`assets/widgets-modeles/analyseur-pdf.html`), après une campagne sur 25 rapports fictifs aux mises en page variées : grilles C / NC / SO à croix et « Satisfaisant : Non », légende de couleurs ou de codes lue dans le rapport, parties de constats (« Anomalies relevées », « Réserves », « Points à corriger »…) dont chaque élément compte, priorités 1 / 2 / 3, recommandations en observation, constats corrigés sur place écartés, repère d'appareil après son nom (« chaudière CH2 »), garde-fou « aucune anomalie reconnue mais le rapport en mentionne peut-être ». Méthode de mesure en trois lots (variés, contrôle, aveugle) dans `references/connecteur-grist.md`.

## 2.7.2 — 2026-12-07
- **Analyseur de rapports PDF** (`assets/widgets-modeles/analyseur-pdf.html`) : lecture des rapports de bureau de contrôle au format « liste récapitulative » (point vérifié / action à entreprendre / code d'observation), même sans mot d'alerte ; appareil repris du « N° interne » de la fiche (gardé même quand il est en tête de chaque page) ; points répétés dans les fiches détaillées et la grille des avis regroupés ; gravité selon le danger signalé (usagers : critique, intervenants : majeure) ; phrases d'explication écartées ; organisme, site et date d'intervention lus dans l'en-tête. Leçon d'un essai sur des rapports réels, à la demande de l'utilisatrice (`references/connecteur-grist.md`).

## 2.7.1 — 2026-12-07
- **Reprendre des objets décrits en texte libre** (`references/reprise-donnees.md`, § 3) : quand les fichiers décrivent déjà les équipements dans une colonne de texte, les reprendre plutôt que laisser la table vide en attendant le relevé. Lecture prudente (une fiche quand l'objet est identifiable, un comptage sinon, rien quand le texte est flou), origine de chaque ligne donnée par une formule, relevé sur place qui remplace la reprise sans rien effacer, comparaisons faites sur la seule donnée vérifiée. Leçon d'un cas réel, à la demande de l'utilisatrice.

## 2.7.0 — 2026-12-06
- **Faire évoluer une base en service sans perdre aucune donnée** (nouvelle référence `references/evolution-sans-perte.md`, étape 8 de la méthode) : script de mise à jour qui ajoute sans rien effacer, sauvegarde avant de commencer, **inventaire de chaque table avant et après** (lignes, valeurs saisies et empreinte de leur contenu) avec arrêt en clair au moindre écart, recette avec la dernière sauvegarde réelle qui prouve aussi que le contrôle voit une perte, fiche d'une page pour le propriétaire avec le retour arrière. Leçon d'un cas réel, à la demande de l'utilisatrice.
- **Guichet : tout ce qui s'affiche s'ouvre** (`references/guichet.md`) : chaque objet ouvre sa fiche et ses objets liés, chaque chiffre de l'accueil se déplie jusqu'à la ligne et à l'action qui la règle, pile de retour (« ← Revenir à … », Échap), petites décisions prises dans la fiche. Lecture des images d'un classeur (flottantes et « dans la cellule »), dépôt de photos réduites en une seule écriture.
- `references/widgets.md` : ouvrir une pièce jointe par `fetch` et une adresse `blob:` (le cadre du widget n'ouvre pas toujours de nouvel onglet) ; `img.complete` est vrai pour une image sans adresse ; une liste de références se lit `[12,13]` en SQL et `["L", 12, 13]` en REST.

## 2.6.1 — 2026-12-06
- Deux leçons d'un cas réel (base de maintenance des bâtiments : contrats des mainteneurs lus au guichet, pénalités de retard calculées), dans `references/widgets.md` : dans un vrai Grist, une case Nombre, Entier ou Référence laissée vide se lit `0`, pas `null` (le Grist simulé des tests ne le montre pas) ; pdf.js rend inutilisable le tampon qu'il lit (calculer l'empreinte avant).

## 2.6.0 — 2026-12-06
- **Importer un dossier entier** (modèle de guichet 2.1.0, action de type `dossier`). Pour le cas le plus défavorable : des tableurs rangés partout, sur de nombreux niveaux de sous-dossiers, avec des copies, des anciennes versions, des fichiers protégés. Le navigateur lit le dossier sur le poste (rien n'est envoyé, aucun outil à installer) ; chaque fichier est classé avant toute écriture ; ce qui est sûr est importé d'un coup ; le reste s'ouvre dans l'import habituel puis ramène au bilan. Ce qui est appris sur un fichier (colonnes, nom rattaché) débloque les fichiers de même forme.
- **Rien n'est écrit sans certitude** : modèle de fichier déjà validé ou titres exactement attendus, tous les noms connus de la base, action à clé. Copies identiques importées une fois (empreinte du contenu), version la plus récente prioritaire, dossier repassé sans doublon, lecture et import interruptibles. Journal facultatif (table `Imports`) : un fichier vérifié à la main n'est plus proposé.
- **Un fichier par site** : « le nom du fichier » peut tenir lieu de colonne, comme « le nom de la feuille » ; la consigne est retenue avec le modèle de fichier.
- **« Imprimer » ne reste plus sans effet.** Leçon d'un cas réel : sur certaines instances, le cadre isolé du widget ignore la fenêtre d'impression, sans erreur. Le modèle le détecte et propose « Télécharger la fiche à imprimer » ; les rubriques repliées et les pastilles de couleur s'impriment. Le conseil « utilisez le menu du navigateur » est retiré (il imprimait toute la page Grist).
- Tests : `test_importer_un_dossier_entier` et `test_imprimer_ou_telecharger` (3 moteurs), dossier piégé dans le test d'injection, dossier et impression dans `tests/test_guichet_grist_reel.py`. Référence : `references/guichet.md` (« Importer un dossier entier », « Imprimer sans rester bloqué »).

## 2.5.0 — 2026-12-06
- **Le modèle de guichet fait désormais tout ce que décrit la méthode** (`assets/widgets-modeles/guichet.html`, version 2.0.0). Jusqu'ici, le modèle ne savait qu'ajouter des lignes ; le reste était à reconstruire à partir du texte. On n'adapte toujours que le bloc `CONFIG`.
- **Importer un fichier Excel, un CSV ou des cellules copiées-collées**, sans rien installer : lecteur `.xlsx` inclus dans le widget (aucune bibliothèque extérieure), ligne des titres et colonnes retrouvées d'après les synonymes (`syn`), feuilles aux mêmes titres importées d'un coup (un onglet par site ou par famille), « la même valeur pour toutes les lignes », noms écrits autrement reconnus, nom inconnu rattaché à la main puis appris, aperçu, une seule écriture. Fichier réimporté : rien à écrire ; valeur déjà saisie : jamais remplacée ; correspondance retenue dans une table `Modeles_import` (facultative).
- **Consulter** : action « Voir… » (fiche d'identité d'un objet, rubriques liées, bouton de l'action utile dans chaque rubrique, impression). **Suivre** : changer un statut, noter la suite donnée, date de clôture posée seule, sans écraser ce qu'un collègue vient de modifier.
- **Accueil pensé pour un nouvel arrivant** : encadré « Nouveau dans l'équipe ? » (situations du métier → action, lexique), recherche, chiffres du jour, « Je faisais ça dans mon tableur », actions rangées par intention, une phrase sous le titre de chaque action.
- **Retour toujours possible** : barre collée en haut, bouton en bas, touche Échap, confirmation si une saisie n'est pas enregistrée ; le site sur lequel on travaille est gardé d'une action à l'autre.
- Tests : `tests/test_guichet.py` étendu (nouvel arrivant, « Voir », retour, suivi, import d'un classeur à deux feuilles, d'un CSV, de cellules collées, import simultané d'un collègue, dates des tableurs) sur Chromium, Firefox et WebKit ; test d'injection étendu à toutes les vues et vérifié par des failles volontaires ; nouveau `tests/test_guichet_grist_reel.py`, à lancer contre un Grist de test.
- README : captures d'écran du modèle (accueil, import, fiche), sur les données fictives.

## 2.4.0 — 2026-12-06
- **Tout se termine au guichet.** Nouvelle règle dans `references/guichet.md`, tirée d'une impasse rencontrée en service : le guichet reconnaissait un fichier puis renvoyait vers une autre page, sans rien importer. Une page existante s'affiche désormais dans le guichet : `assets/pages-integrees/pont.html` (remplace l'accès direct à Grist dans la page) et `hote.js` (cadre côté guichet, messages limités à trois appels et acceptés du seul cadre ouvert). Test `tests/test_pages_integrees.py` sur Chromium, Firefox et WebKit.
- **Importer n'importe quel tableur au guichet** : méthode de l'assistant (ligne des titres, nature des lignes, correspondance des colonnes par synonymes, colonnes sans équivalent gardées en commentaire, valeurs saisies jamais remplacées, modèle de fichier retenu) et pièges rencontrés (motifs trop larges, fiche prise pour un tableau de suivi).
- Guichet : suivre autant que créer (lever une anomalie, noter un contrôle), **consulter** (action « Voir… » : fiche d'identité d'un objet et tout ce qui s'y rattache), retour toujours visible, recherche et chiffres du jour à l'accueil, encadré « Je faisais ça dans mon tableur ».
- **Relire le guichet avec les yeux d'un nouvel arrivant** : encadré « Nouveau dans l'équipe ? Commencez ici » (situations du métier → action), lexique court, une phrase sous le titre de chaque action, actions rangées par intention, choix d'un site sans connaître son code, mentions techniques en bas de page.
- README : deux captures d'écran d'un guichet (accueil, « Voir un site »), avec des données inventées.
- Icônes : symboles Unicode 6.0 seulement (carrés vides sur les postes sous Windows ancien), dans `compatibilite-navigateurs.md`.

## 2.3.0 — 2026-12-05
- **Guichet : une seule page d'entrée pour faire adopter la base.** Nouveau modèle `assets/widgets-modeles/guichet.html` : des actions dans les mots du métier (ajouter un site, un équipement, enregistrer un contrôle avec son rapport, signaler une anomalie) qui écrivent directement dans les vraies tables, sans table « surcouche ». On n'adapte que le bloc `CONFIG` (tables, champs, clé métier, cas proches) ; les colonnes absentes de la base sont ignorées et signalées.
- **Aucun doublon, en deux vérifications** : avant d'écrire, relecture de la base et comparaison sur une clé simplifiée (« P 12 », « p-12 » et « P12 » sont égaux) : doublon exact refusé, date à quelques jours près, texte très proche ou fichier du même nom à confirmer ; après avoir écrit, nouvelle relecture : si un collègue a enregistré la même chose au même instant, les deux lignes sont réunies (la plus ancienne reste, chacun ne retire que la sienne). Double clic sans effet, écriture en une seule action (Ctrl+Z).
- Nouvelle fiche `references/guichet.md` : pourquoi pas une table surcouche, quand proposer un guichet, questions à poser (actions, utilisateurs d'aujourd'hui et de demain, ce qui se crée tout seul, suite des signalements), clés métier, pièces jointes (en-tête `X-Requested-With` exigé par Grist), menu « Pour aller plus loin », droits par profil (mainteneur, chargé, lecteur, contributeur) et leurs limites avec les widgets.
- Méthode : étape 4 bis dans `SKILL.md`, principe « une base adoptée a une porte d'entrée », question et signaux dans le questionnaire, ordre du menu et clé métier dans la modélisation, rubriques guichet et utilisateurs dans la fiche de cadrage, profils et règles d'accès dans la fiche pour le service informatique, `PROMPT-SYSTEME.md`.
- `widgets.md` : dépôt d'un fichier en pièce jointe ; règle « vérifier encore après avoir écrit ».
- Tests : `tests/test_guichet.py` (même chose écrite autrement, double clic, deux enregistrements simultanés, date proche, texte proche, fichier déjà déposé, colonnes absentes) sur Chromium, Firefox et WebKit ; test d'injection étendu au guichet ; `verifier.py` contrôle les 6 widgets.

## 2.2.0 — 2026-12-04
- **Analyseur de rapports (widget 0.3.0) : relancer l'analyse d'un même rapport remplace la précédente au lieu de s'y ajouter.** Les constats sont rapprochés un pour un des anomalies déjà produites par le widget et les mettent à jour (texte, gravité, équipement) sans changer leur statut ni le commentaire du bureau ; une anomalie du même rapport qui n'est plus retenue est retirée, sauf si elle est déjà suivie (statut changé, date de levée, commentaire) ; une anomalie saisie à la main n'est jamais touchée. Bandeau qui annonce les ajouts, mises à jour, retraits et anomalies gardées ; écriture en une seule action (un seul Ctrl+Z) ; garde contre le double clic ; relecture de la table avant d'analyser et avant d'écrire (un statut changé entre-temps par un collègue est pris en compte).
- Règles « widget qui écrit » (`references/widgets.md`) : relire avant d'écrire, clé tolérante, refaire remplace au lieu d'ajouter, ne jamais toucher à ce qu'un humain a saisi ou suivi, annoncer puis dire ce qui a été écrit, un seul enregistrement à la fois ; écriture groupée par `applyUserActions`. Même règle dans `SKILL.md` et `PROMPT-SYSTEME.md`.
- Reprise des données (`references/reprise-donnees.md`) : import par vagues d'une base en service, sans vider ni dupliquer (mise à jour sur une clé stable, réimport testé deux fois), repérage des doublons venus d'une saisie à la main.
- `tester_widget.py` : `applyUserActions` simulé (tout ou rien, colonne inconnue refusée comme dans Grist) ; page de test déclarée en UTF-8 (accents corrects sous WebKit).
- Schéma d'exemple et données de test : colonnes `Famille`, `Date_constat`, `Date_levee` et `Suite` de la table Anomalies, que les widgets modèles écrivaient déjà (une base construite d'après l'exemple refusait l'enregistrement).
- Test de non-régression `tests/test_relance_sans_doublon.py`.

## 2.1.0 — 2026-12-01
- **Parcours selon l'infrastructure** : assistant en ligne, local ou absent ; Grist en ligne, auto-hébergé ou instance mutualisée ; une seule question posée à l'agent (`references/parcours.md`).
- **Étape 7 « Reprendre les données réelles »** (`references/reprise-donnees.md`) et nouveaux outils : `modeles_import.py`, `convertir_grille.py` (grilles calendrier, jours fériés calculés), `importer_grist.py` (contrôles avant écriture, rapprochement des écarts de casse et d'accents, comptes vérifiés).
- **Lanceurs à double-cliquer** (Mac, Linux, Windows) et **fiche pour le service informatique**.
- Point de départ « captures d'écran », avec rappel de masquer les noms.
- `inspecter_grist.py` : historique, adresses de courriel, langue et fuseau signalés avant partage. `creer_base_grist.py` : `--cafile`, erreurs réseau expliquées, fuseau, références non trouvées signalées, clé de table reprise du schéma. `tester_widget.py` : Grist simulé qui garde les écritures. `analyser_tableurs.py` : repère les grilles calendrier.
- Sécurité : règle sur les couleurs venant des données (code hexadécimal uniquement), limites des widgets documentées (identité, mémoire).
- Correction : la reconnaissance des codes respecte d'abord la casse (« TTEL » et « Ttel » sont deux codes).
- Tests : `tests/test_reprise.py` (conversion, modèles d'import, import par l'API contre un serveur simulé, inspection de l'historique).
- **Licence : passage à l'EUPL 1.2** ; les versions jusqu'à 2.0.0 restent sous MIT.

## 2.0.0 — 2026-11-30
- Indépendante de l'assistant IA : `PROMPT-SYSTEME.md` (ChatGPT, Mistral, modèles locaux), `AGENTS.md`, trois voies de construction (connecteur, API, à la main).
- Nouveau script `creer_base_grist.py` : construit la base par l'API REST de Grist à partir du plan (mode simulation).
- Nouveau script `analyser_formats.py` : JSON, XML, structure SQL (CREATE TABLE), ODS ; `analyser_documents.py` lit aussi les .odt.
- Tous navigateurs : widgets testés sur Chromium, Firefox et WebKit ; suppression des expressions régulières non prises en charge par les anciens Safari ; `tester_widget.py --navigateur`.
- Vérification automatique pour GitHub (Actions) et GitLab (CI).
- Sécurité : audit et tests d'attaque des widgets ; injection de code par les données corrigée dans 4 widgets (valeurs numériques désormais échappées) ; bibliothèques vérifiées par empreinte SHA-384 (SRI pour Leaflet, import vérifié pour pdf.js) ; `tests/test_securite.py`.
- Tests : suite pytest (62 tests) et essai réel dans Grist. Défauts trouvés et corrigés : structure SQL sans point-virgule final, listes JSON de valeurs simples, objets JSON vides, « x » pris pour un booléen, formules Excel ignorées, clé d'affichage de type référence (désormais signalée ; libellé lisible ajouté à l'exemple), points de carte en (0, 0) pour des coordonnées vides.

## 1.2.0 — 2026-11-30
- Points de départ non tabulaires : fiches et formulaires (Word, PDF, papier en photo), mails, rapports, dossiers de documents.
- Nouveau script `analyser_documents.py` : rubriques « Libellé : valeur », cases à cocher, tableaux internes à lignes répétées (table liée), regroupement par type de document, lecture d'une arborescence (`tree /F`) sans ouvrir les fichiers, brouillon de schéma.
- `analyser_structure.py` accepte aussi une liste de rubriques collée, une par ligne.

## 1.1.0 — 2026-11-30
- Nouveau point de départ « structure des fichiers seulement » : coller la ligne des en-têtes de chaque fichier Excel (et une ou deux lignes fictives), la liste des noms de fichiers ou une capture d'écran ; aucune donnée ne circule.
- Nouveau script `analyser_structure.py` : types devinés d'après les noms de colonnes, colonnes répétées, références probables, ce qui varie dans les noms de fichiers (année, site), brouillon de schéma au format de `valider_schema.py`.

## 1.0.0 — 2026-11-30
- Première version publique : questionnaire selon le point de départ, modélisation, fiche de cadrage, construction dans Grist public, rapatriement vers une instance auto-hébergée.
- Scripts : analyse de tableurs, validation de schéma et plan de création, inspection de documents .grist, banc d'essai des widgets (Grist et navigateur ancien simulés).
- 5 widgets modèles issus d'un cas réel, compatibles avec les navigateurs anciens.
