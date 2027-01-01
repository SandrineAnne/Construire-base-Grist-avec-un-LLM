# Onze bases prêtes à ouvrir, à reproduire, à adapter

Chaque base de `assets/bases-types/` existe en deux fichiers :
- **`.grist`** : la base complète, à importer dans Grist (tables, calculs, guichet, tableaux de bord, données fictives). Aucune clé, aucune commande ;
- **`.json`** : tout ce qui sert à la fabriquer. `scripts/fabriquer_base.py` la reconstruit à l'identique ; on le modifie pour sa propre base.

Les communes, organismes, personnes et montants sont inventés.

**À savoir avant d'en partir** : les onze suivent la règle « des écrans, pas des tableaux » (`ecrans.md`), et **aucune n'est la copie d'une autre**. En partant de l'une d'elles, refaire le chemin : qui ouvre, quand, avec quelle question. Un écran qui ne répond plus à une question du service se retire ; ne pas garder une page parce qu'elle était là.

## Laquelle
| Base | Pour | Mots de la personne |
|---|---|---|
| `sante-etudiants-professionnels` | bourses, aides à l'installation, forfaits, projets santé ; versements, engagement de service, enveloppes | étudiant, médecin, bourse, démographie médicale |
| `subventions` | **les subventions sportives, du dépôt au vote** : import de la plateforme, montant calculé d'après le barème, points à vérifier, rapport, annexe, délibération et conventions en Word, séance, cartes, statistiques, évaluation. Son territoire se choisit au guichet, « Importer », « Données publiques » : communes, carte, licences, clubs, équipements, sans script (sinon `scripts/preparer_subventions.py`) | association, sport, barème, délibération, commission permanente |
| `budget-collectivite` | **le budget d'une collectivité** : suivi ligne à ligne, tendances, décisions modificatives, budget suivant, synthèses pour les élus, rapports en Word ; se remplit depuis une extraction financière (`base-budget.md`) | BP, DM, crédits, engagé, finances, direction |
| `pret-salles` | **les salles de la commune** : qui est libre quand, tarifs votés, options, pièces à recevoir, clés et état des lieux, créneaux des associations | salle des fêtes, location, réservation, clé |
| `batiments-maintenance` | la plus complète : sites, équipements, contrôles, anomalies ; douze pages, dont carte, visite de sécurité, relevé sur place et lecture d'un rapport PDF | contrôle, sécurité, patrimoine, mainteneur |
| `ateliers-permanences` | séances, inscriptions, présences, salles ; statistiques, cartes et PDF pour les élus | atelier, médiation, permanence |
| `planning-equipe` | qui est là quand, effectif minimum, soldes | congés, télétravail, planning |
| `planning-annualise` | **équipes au temps annualisé** : semaines types, 1 607 heures, repos obligatoires, qui peut remplacer ; la page de l'agent, ses demandes, et chacun ne voit que lui ; un planning Excel en grille repris sans un nom ; douze pages, calculs longs dans les formules, un habit à elle | piscine, office de tourisme, ATSEM, annualisation, compteur d'heures |
| `conventions-contrats` | préavis à décider, échéances, rendez-vous de suivi | convention, bail, tacite reconduction |
| `pret-materiel` | réservations, sorties, retours en retard, disponibilité | barnum, prêt, association |
| `parc-vehicules` | contrôles techniques, entretiens, coûts, problèmes signalés | flotte, garage |

Un besoin qui n'y est pas se rapproche presque toujours de l'une d'elles : *des dossiers qu'on instruit, jusqu'à la délibération* → `subventions` ; *des personnes qu'on accompagne dans la durée* → `sante-etudiants-professionnels` ; *des choses qu'on contrôle* → `batiments-maintenance` ; *des lieux ou des créneaux qu'on se partage* → `pret-salles` ; *des crédits votés, engagés, à ajuster* → `budget-collectivite` ; *des dates à ne pas manquer* → `conventions-contrats` ; *des heures à répartir sur l'année* → `planning-annualise`.

## Montrer
1. Remettre le `.grist`. Dans Grist : page d'accueil, **Ajouter** (ou « Nouveau ») > **Importer un document**, choisir le fichier.
2. La base s'ouvre sur sa première page : le guichet, ou l'écran du geste principal quand un guichet ajouterait un clic (conventions, planning, budget). Quoi essayer : la clé `a_essayer` du `.json`, reprise dans `bases/<base>/README.md`.
3. Les dates ont été calculées le jour où le fichier a été fabriqué : plus il est ancien, plus il montre de retards. Pour des dates du jour, refabriquer.
4. Si Grist refuse le fichier parce qu'il vient d'une version plus récente (fichiers faits avec Grist 1.7.23), fabriquer la base sur l'instance avec le script.

## Reproduire
```bash
export GRIST_API_KEY=…        # Windows : set GRIST_API_KEY=…   (dans Grist : Profil > Clé d'API ; ne jamais la coller dans une conversation)
python3 scripts/fabriquer_base.py assets/bases-types/subventions.json --serveur https://docs.getgrist.com --espace 12345
```
L'espace est le numéro qui suit `/ws/` dans l'adresse de l'espace de travail. `--sans-donnees` ne garde que la structure et les listes ; `--sortie base.grist` télécharge le résultat sans historique ; `--nom` le renomme. Le script finit par vérifier qu'aucune formule n'est en erreur et que chaque lien affiche un nom.

## Adapter à un autre besoin
1. **Copier** le `.json` le plus proche (les chemins des pièces jointes sont relatifs au fichier).
2. **Tables** : même format que `valider_schema.py`. En plus : `couleurs` sur une liste de choix (`rouge`, `orange`, `jaune`, `vert`, `bleu`, `gris`) et `unite` sur un nombre (`"€"`).
3. **Guichet**, s'il y en a un : la clé `config` de la page `guichet.html`. Réécrire d'abord les situations du nouvel arrivant et les libellés, puis les actions (`guichet.md`).
4. **Colonnes à valeur proposée** : `"defaut": "$Ligne.Direction if $Ligne else value"`, recalculée avec `"defaut_suit": ["Ligne"]`. À la différence d'une `formule`, l'agent peut la changer.
5. **Écran propre à la base** : si aucun modèle ne convient, `"modele": "ma-base/ecran.html"` (rangé à côté du `.json`) et `"icone"`. Il se règle par les tables et passe les mêmes tests d'injection que les modèles. Exemple : `subventions`, dont cinq pages partagent les mêmes règles de calcul ; leurs sources et leur assembleur sont dans le dépôt (`bases/subventions/`), pas dans cette skill.
6. **Données fictives** : dates relatives (`"J-12"`, `"S+1.3"` pour le mercredi de la semaine prochaine), sauf la date de lecture d'un texte de loi, toujours écrite en entier (`"2026-12-27"`), références par numéro de ligne ou par libellé. Prévoir au moins un cas en retard, un manquant, un dépassé, un à jour.
7. **Contrôler**, sans réseau ni clé : `python3 scripts/fabriquer_base.py ma-base.json --controle`. Il dit quelle action vise une colonne absente, quel choix n'existe pas, quelle date est illisible.
8. **Fabriquer, essayer**, puis poursuivre à l'étape 6 du déroulé (`SKILL.md`). Les trois fiches (utilisateurs, gestionnaire, DSI) sortent du même fichier : `python3 scripts/fiches.py ma-base.json --dossier fiches`.
9. **Poser les droits** avant d'inviter qui que ce soit : `python3 scripts/poser_droits.py --base ma-base.json --simulation` dit ce que chacun pourra faire et ce qu'une formule répéterait, puis la page « Gérer la base » les pose en deux clics (`droits.md`). Cas particuliers dans la clé `"droits"` du fichier.

## Un habit, du code partagé, une mise à jour complète
Trois choses facultatives, que montre `planning-annualise` :
- **`<base>/habit.css`** change les couleurs, les caractères et la mise en page des écrans de cette base, par-dessus la charte commune. Après `/* ==== guichet ==== */`, ce qui vaut pour le guichet ; après `/* ==== police ==== */`, la police (sa licence dans `NOTICE-tiers.md`). Mesurer les contrastes, en clair et en sombre.
- **`<base>/commun.js`** : ce que plusieurs écrans de la base se partagent.
- **La clé `"mise_a_jour"`** : « Entretenir la base » ne remplace plus seulement les écrans ; elle pose aussi les tables, les colonnes et les calculs nouveaux dans une base **déjà remplie** (`assets/ecrans/maj.js`, seconde partie). À mettre dès qu'une base publiée a pu être installée ailleurs. Détail : [`maintenance-base-en-service.md`](maintenance-base-en-service.md).

## Des écrans à la place des tableaux
Exemples complets : les onze bases. Partir de celle dont **la question** ressemble, pas de celle dont les tables ressemblent : une échéance (`conventions-contrats/decider.js`, `batiments-maintenance/echeances.js`), un chemin (`batiments-maintenance/a-reparer.js`), une enveloppe (`sante-etudiants-professionnels/aides.js`), des jours (`pret-materiel/comptoir.js`, `planning-equipe/valider.js`), ce qui est libre (`pret-salles/reserver.js`), un calendrier (`ateliers-permanences/seances.js`), une semaine à couvrir (`planning-annualise/semaine.js`), un total à expliquer (`planning-annualise/releve.js`).

1. **Lister les gestes** : qui ouvre, quand, pour faire quoi (`ecrans.md`, A). Un écran par réponse. Pas de réponse, pas d'écran.
2. **Un réglage par écran**, dans un dossier au nom de la base, à côté du `.json` : `conventions-contrats/decider.js`. Mode d'emploi : `assets/ecrans/LISEZMOI.md`.
3. **Le menu** : une ligne par page dans `widgets`, dans l'ordre du menu.
   ```json
   {"page": "📁 STRUCTURES", "ecran": "subventions/structures.js", "table": "Structures", "dit": "Une fiche par association"},
   {"page": "💶 Crédits et barèmes", "ecran": "subventions/credits.js", "table": "Credits", "dans": 1},
   {"page": "🔧 ENTRETENIR LA BASE", "ecran": "entretenir.js", "table": "Controles_base"}
   ```
   `dans: 1` range la page sous la précédente. Puis `"menu": {"sans_tableaux": true}` : les tableaux restent dans « Données source », le guichet et le tableau de bord prennent la charte des écrans.
4. **« Entretenir la base »**, en trois clés : `equipe` (des fonctions, jamais des noms), `controles` (`cle`, `controle`, `que_faire`, `gravite`, `formule` : une formule Python qui rend la liste de ce qui cloche) et `entretien` (`geste`, `pourquoi`, `comment`, `tous_les`, `fonction`, `suppleant`, `fait_le`). Le script fabrique les tables, et une colonne « Exemple » qui permet d'effacer toutes les lignes inventées d'un clic.
5. **« Gérer la base »** : `{"page": "🔐 GÉRER LA BASE", "ecran": "gerer.js", "table": "Acces"}`. Le script fabrique les tables `Acces` et `Evolutions`, et écrit dans la page les règles tirées de la clé `droits` (`droits.md`). **« Listes et réglages »**, dessous : `{"page": "🔹 Listes et réglages", "ecran": "listes.js", "table": "Equipe", "dans": 1}`. La page se fabrique toute seule : chaque table `referentiel` qui n'a pas son écran, puis les fonctions. Clé `ajouter` d'une table : le texte de son bouton (`false` : pas de bouton, pour une table d'une seule ligne).
6. **Contrôler** (`--controle`) : icône et longueur des noms, colonnes lues qui n'existent pas, table sans écran, page d'entretien oubliée.
7. **Fabriquer, puis essayer** : `assets/ecrans/tester.py` avec les données du prototype, et le parcours complet dans un vrai Grist.

Avec les vraies données : fabriquer avec `--sans-donnees`, dans l'instance de l'organisation, puis reprise des données (`reprise-donnees.md`). Les listes de réglage gardent leurs valeurs de démonstration : les relire.

## CRM, ERP : ce qui est vrai, ce qui ne l'est pas
À dire **avant** de se lancer.

**Oui** : une base Grist bien construite tient le suivi complet d'une activité, avec les mécanismes de ces logiciels. Fiche à 360° dont chaque nom s'ouvre ; historique des échanges, relances, délais de réponse ; circuit demande → instruction → décision → versement ; prix et disponibilité calculés ; enveloppes et alertes ; tableaux de bord et cartes ; droits par profil ; pièces jointes ; historique des modifications ; API pour échanger avec d'autres outils.

**Non** :
- pas de **comptabilité** publique ni générale, de paie, de facturation à valeur légale, de signature électronique, de télétransmission : ces fonctions restent dans les logiciels agréés. La base prépare et suit ; elle ne remplace pas le logiciel financier, et ses montants engagés n'ont pas valeur d'engagement comptable ;
- pas de **circuit de validation infalsifiable** : un statut est une cellule. Qui peut le changer se règle par les droits d'accès de Grist, à poser (`scripts/poser_droits.py`) et à tester (`droits.md`) ;
- pas de **courriels automatiques** sans un outil à côté (automatisations de Grist selon la version, ou service informatique) ;
- **volume** : à l'aise jusqu'à quelques dizaines de milliers de lignes par document (5 000 avec la formule gratuite de Grist en ligne, en décembre 2026). Au-delà, archiver par année ou choisir un autre outil ;
- **données sensibles** (santé, social) : avis du délégué à la protection des données avant toute vraie donnée, quelle que soit la qualité de la base.

**Quand prendre un logiciel du marché** : obligation réglementaire, plusieurs centaines d'utilisateurs simultanés, interfaces temps réel avec les finances ou les ressources humaines. La base reste alors un excellent cahier des charges : un prototype que le métier a essayé.

## Pour qui maintient ce dépôt
Après toute modification d'un `.json` ou d'un modèle de widget, refabriquer les `.grist` sur un Grist de test (`--sortie assets/bases-types/NOM.grist --supprimer`) : `tests/test_bases_types.py` refuse un fichier en retard sur ses sources. Avant une version, dans un vrai Grist : `tests/test_bases_types_grist_reel.py` et `tests/test_ecrans_bases_grist_reel.py` (chaque page, un geste de tous les jours par base, les exemples effacés).
