# Technique

[Accueil](../README.md) · [Découvrir](decouvrir.md) · [Construire sa base](construire.md) · [Qui tient la base](gerer.md) · [Exemples](exemples.md) · [Onze bases à ouvrir](demonstrations.md) · **Technique**

Pour qui veut lire, vérifier, déployer, étendre ou auditer. Sommaire : [Démarrer](#démarrer) · [Architecture](#architecture) · [Une base dans un fichier](#une-base-dans-un-fichier) · [Choix de conception](#choix-de-conception) · [Pièges de Grist](#pièges-de-grist-mesurés) · [Outils](#outils) · [Tests](#tests) · [Sécurité](#sécurité) · [Limites](#limites-et-ce-qui-nest-pas-éprouvé) · [Contribuer](#contribuer)

## Démarrer
```bash
git clone https://github.com/SandrineAnne/construire-base-grist-avec-un-llm && cd construire-base-grist-avec-un-llm

# 1. Lire et contrôler une base complète : bibliothèque standard seule, aucun réseau
python3 construire-base-grist/scripts/fabriquer_base.py construire-base-grist/assets/bases-types/subventions.json --controle

# 2. Un Grist jetable
docker run -p 8484:8484 -it gristlabs/grist

# 3. La fabriquer pour de vrai (clé : profil > clé d'API ; espace : le nombre après /ws/ dans l'adresse)
export GRIST_API_KEY=…
python3 construire-base-grist/scripts/fabriquer_base.py construire-base-grist/assets/bases-types/subventions.json --serveur http://localhost:8484 --espace 2
```
Voir un widget sans Grist : ouvrir `construire-base-grist/assets/widgets-modeles/indicateurs.html?demo=1` dans un navigateur.

Python 3.9 ou plus. Dépendances facultatives (`pip install -r requirements.txt`) : `openpyxl` pour les tableurs, `python-docx` et `pypdf` pour les documents, `playwright` pour les tests.

## Architecture
![Architecture. L'assistant IA envoie à Grist la structure, les réglages et des données fictives. Les vrais fichiers restent sur le poste de l'agent, où les outils les contrôlent avant leur import dans Grist. Seul un rapport sans donnée, avec des comptes et des numéros de ligne, revient vers l'assistant](images/architecture.svg)

**La frontière de confiance** passe entre le poste et l'assistant : ce qui la franchit est de la structure, des données inventées et des comptes. Jamais une valeur.

| Dossier | Contenu |
|---|---|
| [`construire-base-grist/`](../construire-base-grist/) | la skill, autonome : c'est ce dossier qui est livré en `.skill` |
| … [`SKILL.md`](../construire-base-grist/SKILL.md), [`references/`](../construire-base-grist/references/) | la méthode ; chaque référence n'est chargée qu'à son étape |
| … [`assets/bases-types/`](../construire-base-grist/assets/bases-types/) | onze bases : `.json` (source) et `.grist` (fabriqué) ; un dossier du même nom quand la base a ses propres écrans |
| … [`assets/widgets-modeles/`](../construire-base-grist/assets/widgets-modeles/) | douze widgets, un fichier HTML chacun, réglés par un bloc `CONFIG` |
| … [`assets/ecrans/`](../construire-base-grist/assets/ecrans/LISEZMOI.md) | les écrans qui remplacent les tableaux : un moteur, un réglage par page, assembleur, essais, mise à jour en un clic ([présentation](ecrans.md), [douze images](trouvailles.md)). Une base peut y ajouter son habit et du code partagé ([comment](../construire-base-grist/references/bases-types.md#un-habit-du-code-partagé-une-mise-à-jour-complète)) |
| … [`assets/automatique/`](../construire-base-grist/assets/automatique/LISEZMOI.md) | le robot de nuit : lire la base, vérifier, publier une page ou alerter ; GitHub et GitLab ([présentation](automatiser.md)) |
| … [`scripts/`](../construire-base-grist/scripts/), [`lanceurs/`](../construire-base-grist/lanceurs/) | Python sans dépendance obligatoire ; menus Windows, Mac, Linux |
| [`bases/`](../bases/README.md) | un dossier par base : page, écrans extraits, skill, et ce que lit une base déjà installée pour se mettre à jour (`versions.json`, l'empreinte de chaque écran publié ; `structure.json`, ses calculs) ; fabriqué par `assembler.py` d'après `catalogue.json` et les bases. Une base aux écrans propres y range aussi leurs sources : [`subventions/sources/`](../bases/subventions/sources/). Deux cas d'usage détaillés : [le budget](cas-budget.md), [les subventions](cas-subventions.md) |
| [`essayer/`](../essayer/LISEZMOI.md), `index.html` | le site d'essai : Grist dans le navigateur, sans serveur |
| [`outils-navigateur/`](../outils-navigateur/README.md) | sources des trois outils HTML et leur assembleur |
| [`tests/`](../tests/) | tests hors ligne, dans trois navigateurs, et contre un vrai Grist |
| [`AGENTS.md`](../AGENTS.md) | les règles à respecter, pour un agent de code comme pour un humain |

## Une base dans un fichier
Tables, formules, couleurs, widgets, menu et données fictives, dates relatives comprises :
```json
{
  "base": "Suivi des contrôles (démo)",
  "resume": "Un exemple minimal.",
  "tables": [
    { "id": "Sites", "libelle": "Sites", "role": "referentiel",
      "colonnes": [ { "id": "Nom", "libelle": "Nom", "type": "Text", "cle": true } ] },
    { "id": "Controles", "libelle": "Contrôles", "role": "evenement",
      "colonnes": [
        { "id": "Libelle", "libelle": "Contrôle", "type": "Text", "cle": true, "formule": "\"%s · %s\" % ($Site.Nom, $Echeance)" },
        { "id": "Site", "libelle": "Site", "type": "Ref:Sites" },
        { "id": "Echeance", "libelle": "Échéance", "type": "Date" },
        { "id": "Situation", "libelle": "Situation", "type": "Choice", "choix": ["En retard", "À jour"],
          "couleurs": { "En retard": "rouge", "À jour": "vert" },
          "formule": "\"En retard\" if $Echeance and $Echeance < TODAY() else \"À jour\"" } ] }
  ],
  "donnees_fictives": {
    "Sites": [ { "Nom": "École des Prés (démo)" } ],
    "Controles": [ { "Site": 1, "Echeance": "J-12" }, { "Site": 1, "Echeance": "J+40" } ]
  }
}
```
`--controle` vérifie que tout se répond, puis `fabriquer_base.py` crée le document par l'API et relit chaque table : aucune formule en erreur, aucun lien affiché par un numéro. Format complet et adaptation : [`bases-types.md`](../construire-base-grist/references/bases-types.md).

## Choix de conception
| Choix | Pourquoi |
|---|---|
| **Pas de table « surcouche »** derrière le guichet : il écrit dans les vraies tables | une copie finit toujours par diverger |
| **Unicité garantie à l'écriture**, Grist n'ayant pas de contrainte d'unicité : relecture avant, relecture après, fusion en gardant la ligne la plus ancienne | deux agents enregistrent la même chose à la même seconde |
| **Clé tolérante** : « P 12 » = « p-12 » | c'est ainsi que les gens écrivent |
| **Un widget, un fichier**, sans étape de construction | lisible dans Grist, repris par quelqu'un qui n'a pas ce dépôt |
| **Régler un modèle, ne pas générer de code** à chaque demande | un modèle testé vaut mieux qu'un code neuf plausible |
| **L'assistant n'est jamais branché sur la production**, même en lecture | un droit « structure seule » fuit par une formule de recherche |
| **Le report ne supprime ni ne renomme rien** | une évolution ratée se rattrape, une colonne perdue non |
| **Une base installée se met à jour par empreintes** : ce qui ressemble à une version publiée est remplacé, ce qui n'y ressemble pas est montré | on ne peut pas savoir autrement si un service a changé une formule ou un écran ; l'historique entier est relu à chaque essai, car une version oubliée passerait pour un changement local |
| **Une grille de tableur est lue sans modèle** : sens, dates, légende, couleurs ; une question par code ; les noms remplacés avant la première écriture | on ne demande ni de mettre en forme le fichier, ni de le montrer |
| **Les semaines types se retrouvent par le coût** : réunir deux groupes de semaines tant que cela fait moins de lignes à tenir | aucun seuil à régler ; un écart isolé reste un écart, une habitude devient un modèle |
| **Écrire d'un seul bloc, puis relire** ce que les formules en ont fait, jour par jour | un import réussi n'est pas un import juste |

Le détail : [`guichet.md`](../construire-base-grist/references/guichet.md), [`modelisation.md`](../construire-base-grist/references/modelisation.md), [`evolution-sans-perte.md`](../construire-base-grist/references/evolution-sans-perte.md).

## Pièges de Grist, mesurés
Relevés sur Grist 1.7.23, utiles même sans ce projet :
- **`onRecords` n'envoie pas toujours un identifiant** pour une référence. Selon `expandRefs` et `keepEncoded` : le nom affiché, un objet, ou `["R", "Table", 12]`. [Tableau complet](../construire-base-grist/references/widgets.md#données-renvoyées-par-lapi).
- **`visibleCol` ne suffit pas** à afficher un nom à la place d'un numéro : par l'API, il faut aussi l'action `SetDisplayFormula`.
- **Déposer une pièce jointe** depuis un widget exige l'en-tête `X-Requested-With`, sinon « Failed to fetch ».
- **Une colonne numérique accepte du texte** : un nombre s'échappe comme le reste avant d'être affiché.
- **`window.print()` peut ne rien faire**, sans erreur, dans le cadre isolé du widget : le détecter par `beforeprint` et proposer un téléchargement.
- **Un widget ne sait pas qui est connecté**, et masquer une page ou une colonne ne ferme pas la table. Restreindre relève des règles d'accès : [`droits.md`](../construire-base-grist/references/droits.md).
- **L'accès d'un widget** est rangé dans `options.customView`, un texte JSON (`{"access":"full"}`), pas à côté de son code.
- **Le menu affiche une lettre** devant une page dont le nom n'a pas d'emoji, et coupe un nom de plus de 22 signes.
- **Une formule lit toute la base**, quels que soient les droits : cacher une colonne ne sert à rien si une autre la recopie.
- **Une colonne cachée disparaît** des données envoyées à un widget ; une cellule cachée y vaut `["C"]`. Un écran qui l'ignore annonce un zéro faux, ou une panne.
- **Une colonne n'accepte qu'un seul jeu de règles** : rassembler « cachée » et « réservée ». Les règles générales visent la ressource `*:*`, à créer.
- **Une page dont le code change se recharge aussitôt** : un écran qui se met à jour lui-même le fait en dernier. `sessionStorage` n'y survit pas ; `grist.setOption`, si.
- **Un numéro négatif relie les lignes d'un même envoi** : `BulkAddRecord` avec `-1`, puis une référence à `-1` dans une autre table, listes de références comprises. Tout passe, ou rien.
- **Une page suit la table de son widget** : qui ne peut pas lire cette table ne voit pas la page dans son menu. Une petite table, lue par le seul service, range ainsi le menu de chacun.
- **`onRecords` ne part que si la table du widget change** : pour rafraîchir un écran qui en lit dix, une formule y garde une empreinte des autres.
- **`AddRawTable` crée trois colonnes A, B et C** : les retirer après avoir ajouté les siennes.
- **Un PDF se joint et se télécharge depuis un écran** : `getAccessToken` donne une adresse et un jeton au nom de la personne, et ses droits s'appliquent à la cellule. L'envoi demande l'en-tête `X-Requested-With`. Dans une page de Grist, aucun onglet ne s'ouvre : on télécharge, ou on copie l'adresse.
- **Un `.grist` téléchargé garde son historique** : anciennes valeurs, adresses des auteurs. Utiliser `?nohistory=true`, vérifier avec `inspecter_grist.py`.

## Outils
| Script | Usage |
|---|---|
| `analyser_tableurs.py` | types, clés, listes de choix, fichiers à fusionner, colonnes répétées, **grilles calendrier** (`--sans-exemples` : aucune valeur affichée) |
| `analyser_structure.py` | à partir des seules lignes d'en-têtes collées et des noms de fichiers |
| `analyser_documents.py` | fiches, formulaires, mails, arborescences de dossiers |
| `analyser_formats.py` | JSON, XML, structure SQL, ODS |
| `valider_schema.py` | contrôles du modèle et plan de création |
| `fabriquer_base.py` | base complète à partir d'un seul fichier : tables, formules, couleurs, guichet, tableaux de bord, menu, données fictives ; `--controle` sans réseau |
| `poser_droits.py` | règles d'accès d'après la description de la base, jusqu'à la cellule : gestionnaire, responsable, contributeur, lecteur ; personne absente : rien. **Signale les formules qui répètent ce qu'on cache.** Périmètre, étape figée, colonnes réservées ; `--simulation`, `--retirer`. La page « Gérer la base » pose les mêmes règles, sans clé |
| `fiches.py`, `fiche_utilisateur.py` | fiches tirées de la base, modifiables et imprimables : utilisateurs, gestionnaire, DSI, selon la taille du projet |
| `creer_base_grist.py` | construction des tables par l'API (simulation, certificat interne, fuseau) |
| `tester_widget.py` | test d'un widget dans un Grist simulé qui garde les écritures ; plusieurs navigateurs |
| `verifier_liens.py` | carte des liens d'une base : liens cassés, erreurs, valeurs hors liste, doublons, textes à transformer en liens |
| `nettoyer_modele.py` | retirer l'historique et les adresses d'un .grist avant de le partager |
| `inspecter_grist.py` | contenu d'un .grist et, avant partage : historique, adresses de courriel, langue et fuseau |
| `modeles_import.py` | fichiers d'import vides et valeurs acceptées, à partir du modèle |
| `convertir_grille.py` | grille « personnes × jours » (avec ou sans matin / après-midi), comme un planning → une ligne par personne et par jour |
| `preparer_import.py` | contrôle et remise en forme des CSV avant l'import, sur le poste et sans clé : corrige ce qui est sûr, propose une valeur pour chaque valeur douteuse, rapport sans données |
| `importer_grist.py` | import de CSV par l'API, contrôles avant écriture, références résolues, comptes vérifiés |
| `cartographier_grist.py` | structure d'une base existante et défauts repérés avant une refonte, sans lire les valeurs ; `--vide` : ce fichier contient-il des données ? |
| `exporter_donnees_test.py`, `banc_widget.py` | banc d'essai d'un widget réécrit sur les données fictives (fiche, `fetchTable`, écritures ; `--bloquer` pour simuler un réseau filtré) |
| `compacter_widget.js`, `verifier_widgets.py` | réduire un gros widget avant de l'envoyer par le connecteur, puis vérifier le code enregistré |
| `assembler_outil_reprise.py`, `tester_outil_reprise.py` | fabriquer et tester l'outil local de reprise (HTML hors ligne, aucune requête réseau) |
| `preparer_territoire.py` | fond de carte d'un département pour les widgets indicateurs, statistiques et carte des séances (communes, population, intercommunalités, découpages de l'organisation ; données publiques) |
| `preparer_subventions.py` | la base des subventions sportives, avec les communes, les licences, les clubs et les équipements d'un département ou d'une intercommunalité (données publiques), quand le guichet de la base ne peut pas joindre les sites |
| `reporter_evolutions.py` | reporter dans la base en service les évolutions faites sur une copie sans données (structure contre structure, sauvegarde, simulation, inventaire avant et après, rien n'est supprimé ni renommé) |

**Outils du navigateur** (`construire-base-grist/assets/outils-navigateur/`, sources dans `outils-navigateur/`) : `atelier-excel.html` (nettoyer, alléger, découper, vérifier, comparer des tableurs), `preparer-import-grist.html` (contrôler toutes les tables d'une base neuve, mêmes règles que `preparer_import.py`) et `comparateur-grist-excel.html` (comparer un classeur à un document .grist et préparer l'import) ; un seul fichier HTML chacun, sans installation, sans connexion. Assemblage à l'identité d'une organisation : `outils-navigateur/assembler_outil.py`.

**Lanceurs à double-cliquer** : `construire-base-grist/lanceurs/assistant-donnees.command` (Mac, Linux ; sinon `bash assistant-donnees.command`) et `assistant-donnees.bat` (Windows).

## Tests
| Commande | Ce qu'elle prouve | Durée |
|---|---|---|
| `python3 -m pytest tests/ -q` | plus de cinq cents tests hors ligne (Chromium et Firefox) : doublons, saisies simultanées, relances, valeurs piégées, reprise de données mal tenues, plannings Excel relus jour par jour, bases cohérentes, versions publiées toutes reconnues, documentation à jour | de 40 minutes à une heure ; un fichier à la fois pendant le travail |
| `python3 tests/verifier.py` | le parcours complet et les widgets, WebKit compris | environ 1 min |
| `test_droits_grist_reel.py` et `test_gerer_grist_reel.py`, avec `GRIST_DROITS_URL` | cinq comptes : chaque profil ouvre chaque page ; aucun nom caché ne se lit, ni à l'écran ni par l'API | environ 4 min |
| les autres tests `*_grist_reel.py`, avec `GRIST_URL`, `GRIST_CLE`, `GRIST_ESPACE` et `GRIST_ETAT` | contre un vrai Grist : onze bases fabriquées et essayées comme par un visiteur, import d'un classeur, report d'une évolution sans perte, mise à jour de quatre versions publiées et remplies, six formes de plannings Excel reprises | de 2 à 10 min selon le fichier |
| tâche `windows` de l'intégration continue | le lanceur dans une vraie console, chemins avec espaces et accents | |

Un Grist simulé ne prouve que ce qu'il imite : deux défauts sont passés au travers jusqu'à ce que les simulateurs reprennent les formes de données relevées sur un vrai Grist. D'où les tests `*_grist_reel.py`, à lancer avant chaque version. Dernier passage des onze bases : 28/12/2026 ; « Planning en temps annualisé » : 01/01/2027.

## Sécurité
- Les widgets échappent toutes les valeurs affichées, y compris les nombres (Grist accepte du texte dans une colonne numérique) ; une couleur venant des données n'est acceptée qu'en code hexadécimal.
- Les bibliothèques chargées depuis un CDN sont vérifiées par empreinte SHA-384 et refusées si elles ont été modifiées.
- Ce qui sort du navigateur : le téléchargement des bibliothèques (sans données) et, pour la carte à points, les tuiles du fond de plan (elles révèlent la zone affichée). Aucune donnée de la base ni aucun document n'est envoyé ailleurs qu'au serveur Grist. Pour supprimer ces sorties : héberger les bibliothèques et un serveur de tuiles en interne.
- Le guichet dépose les fichiers joints sur le serveur Grist lui-même (jeton d'écriture), jamais ailleurs. Un tableur importé est lu dans le navigateur, par du code inclus dans le widget ; seules les lignes validées dans l'aperçu sont écrites, dans Grist.
- Les widgets ne créent aucun service à l'écoute ; ils tournent dans le navigateur de l'utilisateur. Ceux qui ont un accès complet doivent être relus avant usage avec des données réelles.
- Les scripts de reprise ne communiquent qu'avec l'instance Grist indiquée (`importer_grist.py`) ; les autres n'ouvrent aucune connexion.
- Les outils du navigateur interdisent toute connexion (`connect-src 'none'`), embarquent leurs bibliothèques (vérifiées par empreinte SHA-256 à l'assemblage), insèrent les valeurs des fichiers comme du texte, et produisent des classeurs sans aucune formule.

## Limites et ce qui n'est pas éprouvé
- Vérifié sur Grist **1.7.23 auto-hébergé, avec Chromium**. Sur docs.getgrist.com, même version : une base ouverte et mise à jour pour de vrai (« Planning en temps annualisé », 1er janvier 2027), pas d'essai systématique. Rien sur les instances mutualisées. Un document fait sur une version récente peut être refusé par une instance plus ancienne : le refabriquer sur place.
- Les instances qui **interdisent les widgets personnalisés** gardent les tables et les formules, pas le guichet.
- **Un planning Excel réel n'a pas encore été repris** : les six formes d'essai sont inventées. Ne se lisent pas : une couleur de mise en forme conditionnelle, un ancien `.xls`, un horaire qui passe minuit.
- **Volume** : la formule gratuite en ligne s'arrête à 5 000 lignes par document (décembre 2026). Les widgets chargent les tables en entier dans le navigateur : au-delà de quelques dizaines de milliers de lignes, archiver par année.
- **Accessibilité** : construit pour le clavier et les lecteurs d'écran, mais aucun audit RGAA n'a été fait.
- Lanceur Windows : options 1, 4, 5 et 7 essayées en intégration continue ; 6 et 8 (écriture dans Grist) et 9 (fond de carte) ne le sont pas.
- Pas de grands volumes ni de nombreux utilisateurs simultanés mesurés.

## Contribuer
[`CONTRIBUTING.md`](../CONTRIBUTING.md) pour la marche à suivre, [`AGENTS.md`](../AGENTS.md) pour les invariants. Un défaut corrigé, c'est un test ajouté. Jamais de donnée réelle. Publier une version ou héberger les démonstrations : [`PUBLIER.md`](../PUBLIER.md).

Composants tiers et licences : [`NOTICE-tiers.md`](../NOTICE-tiers.md) (pdf.js, Leaflet, fonds de carte IGN et OpenStreetMap, SheetJS, sql.js, JSZip, openpyxl, Playwright). Licence EUPL 1.2 depuis la version 2.1.0, MIT jusqu'à la 2.0.0.
