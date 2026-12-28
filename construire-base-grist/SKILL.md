---
name: construire-base-grist
description: "Aide des agents non informaticiens à concevoir, construire puis alimenter une base Grist. Points de départ : réunion, captures, tableurs, formulaires, exports, base Grist à refondre, simple idée, ou l'une des onze bases prêtes à ouvrir (budget d'une collectivité, subventions, aides aux étudiants et professionnels de santé, prêt de salles, bâtiments, ateliers, planning, temps annualisé, conventions, prêt de matériel, véhicules). Construit avec des données fictives, installe dans l'instance cible, puis reprend les données réelles sur le poste sans que l'assistant les voie. Utiliser dès que quelqu'un veut créer, structurer, refondre, faire évoluer ou alimenter une base, un suivi, un CRM, un petit ERP, un tableau de bord, une carte, un écran, un widget ou un guichet dans Grist, remplacer des tableurs, importer des données existantes, migrer une base vers une nouvelle structure, rapatrier un document Grist, ou voir une démonstration."
---

# Construire une base Grist : partir du besoin, livrer un outil utilisé

> **Règle n° 1.** Personne ne doit avoir à comprendre la base pour faire son travail. **Aucune page du menu ne montre un tableau brut** : chaque geste a un écran soigné, pensé pour la personne qui s'en sert, et réussi dès la première ouverture. Garde-fou : si on ne sait pas dire qui ouvre un écran, et quand, on ne le construit pas, on le regroupe (`references/ecrans.md`).

> **Règle d'or.** Ce que l'agent doit faire ou décider est écrit pour lui, en mots simples. Ce qui relève de l'informatique (droits, clés, certificats, serveurs) est décidé par l'assistant ou écrit pour le service informatique dans `references/fiche-service-informatique.md`, que l'agent transmet sans avoir à le comprendre.

Méthode indépendante de l'assistant IA utilisé (en ligne ou local). Quand une étape demande d'agir (lire un fichier, lancer un script, créer la base), l'assistant le fait avec ses outils ; à défaut, il donne la commande ou le lanceur à double-cliquer (`lanceurs/`), et l'utilisateur lui rapporte ce qui s'affiche. Pour les assistants qui ne lisent pas les skills : `PROMPT-SYSTEME.md`.

## En cinq minutes
| Ce que la personne demande | Par où commencer |
|---|---|
| « Montre-moi ce que ça donne », « on peut faire un CRM ? » | Lui remettre un fichier de `assets/bases-types/` (.grist) : l'importer dans Grist, cliquer. `references/bases-types.md` |
| Un besoin proche d'une base prête (subventions, prêt de salles, santé, communes, bâtiments, ateliers, planning, temps annualisé, conventions, prêts, véhicules) | **Partir de cette base** et l'adapter : étape 2, voie A |
| « Remplacer notre fichier Excel », une réunion, une idée | Étape 0, puis le déroulé |
| « Notre base Grist est devenue inutilisable » | `references/refonte-base-existante.md` |
| « Une page publique à jour toute seule », « préviens-moi si la base cloche », « automatise » | `assets/automatique/LISEZMOI.md` : le robot de nuit. L'assistant prépare les fichiers ; la clé, une personne la range elle-même |
| « C'est moche », « personne ne s'en sert », « il faut m'expliquer » | `references/ecrans.md` : remplacer les tableaux par des écrans, un geste à la fois |
| « Remplir la base avec nos fichiers », « mon Excel est abîmé » | Étape 7 |
| « Ajouter une colonne, corriger une formule » dans une base en service | Étape 8 |

## Principes
1. **Le besoin d'abord.** Demander ce qu'il faut suivre, ce qui doit alerter, ce qu'on veut voir ; décider soi-même des tables, types, formules et pages, et l'expliquer en une phrase.
2. **Une question à la fois**, avec une proposition par défaut, sans redemander ce que les documents disent déjà.
3. **Rien n'est construit avant l'accord** sur une fiche de cadrage d'une page. Seule exception : ouvrir une base prête telle quelle, pour montrer.
4. **Les données réelles ne passent jamais par l'assistant en ligne ni par un espace public.** Prototype en données fictives ; vraies données converties et importées sur le poste, dans l'instance cible.
5. **L'humain valide** avant toute écriture. Dire ce qui a été vérifié et ce qui ne l'a pas été ; ne jamais présenter comme fait ce qui ne l'est pas.
6. **Une page, un écran, pleine page.** L'unité est le geste, pas la table. Un geste fréquent ou risqué a un écran réglé ; un geste rare, un formulaire soigné ; le travail en masse se fait dans « Données source ».
7. **Le guichet unique, quand il est justifié** (trois gestes ou plus par personne, usage rare, autres services qui signalent) : il est alors la première page et la plus soignée. Pour un seul geste, il ajoute un clic : ne pas le faire.
8. **Un menu qui se lit seul** : une famille par verbe, titres en capitales avec une icône bien visible, pages avec un repère discret, jamais une lettre, tout ouvert à l'arrivée. **« Entretenir la base » est dans le menu de toutes les bases.**
9. **Les mots du métier partout** ; un même nombre partout où il apparaît ; aucun terme technique sous les yeux des utilisateurs ; un message d'erreur dit quoi faire ; ce qui se calcule ne se saisit pas.
10. **Aucun doublon**, même en recommençant ; ce qu'un humain a saisi n'est jamais écrasé.
11. **La base vit après la livraison** : ses gestionnaires l'entretiennent ; l'assistant prépare les évolutions sur une copie sans données ; les écrans se mettent à jour en un clic depuis un dépôt, GitHub ou GitLab.
12. **L'IA fabrique, l'outil tourne sans elle** : aucun appel à une IA à l'usage, aucun fournisseur imposé.
13. **Tous les navigateurs**, y compris anciens (`references/compatibilite-navigateurs.md`).

## Déroulé
Lire la référence citée au moment de l'étape, pas avant.

### 0. Repérer le parcours
Une seule question : « Où vivra la base, et avez-vous un assistant IA installé chez vous ? » Défaut : Grist de l'organisation, assistant en ligne. `references/parcours.md` en déduit où construire, comment installer, comment importer ; l'annoncer en une phrase, sans montrer le tableau.

### 1. Comprendre le besoin
Lire ce qui est fourni, puis poser les questions restantes de `references/questionnaire.md`. L'analyse se fait sans lire les données :

| Fourni | Outil |
|---|---|
| captures d'écran | lire la structure ; faire masquer les noms avant envoi |
| en-têtes ou noms de fichiers collés | `scripts/analyser_structure.py` |
| tableurs, grilles calendrier | `scripts/analyser_tableurs.py --sans-exemples`, lancé sur le poste |
| formulaires, fiches, dossiers de documents | `scripts/analyser_documents.py` |
| exports JSON, XML, SQL, ODS | `scripts/analyser_formats.py` |
| base Grist à refondre, widgets à garder | `scripts/cartographier_grist.py`, puis `references/refonte-base-existante.md` |

### 2. Modéliser et valider
- **Voie A, partir d'une base prête** (la plus sûre) : copier le `.json` le plus proche de `assets/bases-types/`, changer tables, mots du guichet et données fictives, contrôler : `scripts/fabriquer_base.py ma-base.json --controle`. Méthode : `references/bases-types.md`.
- **Voie B, partir de zéro** : `references/modelisation.md` (référentiels, objets, événements, suivi calculé, alertes), schéma au format de `assets/exemples/schema-exemple.json`, contrôle par `scripts/valider_schema.py`.
- Restituer `references/fiche-cadrage.md` remplie et **attendre l'accord**.

### 3. Construire le prototype, en données fictives
- **Base complète d'un coup** (tables, formules, guichet, tableaux de bord, menu) : `scripts/fabriquer_base.py ma-base.json --serveur … --espace …`.
- **Tables seules** : `scripts/creer_base_grist.py`, d'abord `--simulation`.
- **Connecteur Grist** de l'assistant : `references/connecteur-grist.md`. **Sans clé ni connecteur** : importer le .grist le plus proche, puis guider à l'écran.
Langue fr-FR, fuseau Europe/Paris. Les données fictives couvrent tous les cas : à jour, en retard, manquant, dépassé.

### 4. Faire les écrans
**D'abord un écran, un seul** : celui du geste le plus courant. Le faire essayer par trois à cinq personnes qui n'ont pas vu la base, trois tâches, quinze minutes, sans les aider. Corriger. Puis seulement les autres (`references/ecrans.md`, E).
- **Un écran par geste** : partir de `assets/ecrans/` (`LISEZMOI.md`). Un moteur commun, un court réglage par page, l'image qui répond à la question de cette page, ajouter, corriger, retirer, annuler. `ecrans/entretenir.js` va dans toutes les bases.
- **Rôle de chaque page, nombres, liens solides** : `references/clarte-et-liens.md`, avec `scripts/verifier_liens.py`.

Pour ce que ce moteur ne fait pas :
**Régler un modèle, ne jamais réécrire ce qu'il sait faire** : on ne change que son bloc `CONFIG`. Le tableau « Quel modèle pour quel besoin » de `references/widgets.md` relie les mots de l'agent au modèle : guichet, suivi des demandes, indicateurs et cartes de toute table, statistiques d'activité, planning d'équipe, cartes de lieux, fiche, formulaire, lecture de PDF.
- Dire les limites **avant** de promettre : un widget ne sait pas qui est connecté et ne mémorise rien (même référence).
- Fond de carte du territoire : `scripts/preparer_territoire.py`.
- Tester : `assets/ecrans/tester.py` pour les écrans, `scripts/tester_widget.py` pour un modèle, `scripts/banc_widget.py` pour un widget réécrit.
- Personnes sur une carte ou dans un PDF : secret statistique, jamais de nom.

### 5. Ouvrir la base par un guichet, s'il est justifié
Recueillir les actions dans les mots du métier et qui s'en servira, puis régler `guichet.html` : consulter, saisir, suivre, importer un fichier ou un dossier entier. Trois exigences, détaillées dans `references/guichet.md` :
- **aucun doublon** (« P 12 » = « p-12 », double clic, deux collègues en même temps) ;
- **tout s'y termine** : aucune action ne renvoie vers une autre page ;
- **relu avec les yeux d'un nouvel arrivant** : situations du métier, lexique, aide intégrée.
Menu : guichet en tête, puis les familles (`references/ecrans.md`, F). **Droits** : jamais oubliés, jamais remplacés par un formulaire ou une page masquée, qui simplifient mais ne protègent pas. `scripts/poser_droits.py` les pose d'après la description de la base (propriétaire, responsable, contributeur, lecteur ; personne absente : rien) ; les tester avec un compte de chaque profil avant d'inviter (`references/droits.md`).

### 6. Faire essayer, puis installer
- **La liste « Avant de dire c'est prêt »** (`references/ecrans.md`, K). Dire franchement si l'essai avec de vraies personnes reste à faire.
- **Essai** par une personne qui saisira vraiment, sans aide : là où elle hésite, renommer ou simplifier.
- **Installation** (`references/rapatriement-local.md`) : .grist téléchargé **sans historique** (le lien d'un connecteur le garde : `scripts/nettoyer_modele.py`), contrôlé par `scripts/inspecter_grist.py`, avec sa notice.
- **À remettre** : la fiche d'une page aux agents qui utiliseront la base (`scripts/fiche_utilisateur.py`), `references/fiche-service-informatique.md` au service informatique, la fiche « Faire vivre la base » aux gestionnaires (`references/maintenance-base-en-service.md`).

### 7. Reprendre les données réelles
Sur le poste, jamais dans la conversation : `references/reprise-donnees.md`. L'assistant ne demande jamais les fichiers ; il lit les messages et le rapport des outils, qui ne contiennent aucune donnée.

| Situation | Sans rien installer (navigateur, `assets/outils-navigateur/`) | Avec Python (`scripts/`, menus de `lanceurs/`) |
|---|---|---|
| Tableur abîmé, trop lourd, export CSV illisible | `atelier-excel.html` | |
| Grille calendrier, planning | | `convertir_grille.py` |
| Remplir une base neuve, **plusieurs tables liées** | `preparer-import-grist.html` | `modeles_import.py`, puis `preparer_import.py` |
| Compléter une table **déjà remplie** | `comparateur-grist-excel.html` | |
| Importer | interface de Grist, dans l'ordre indiqué | `importer_grist.py` (clé et accord du service informatique) |
| **Extraction d'un logiciel financier** vers la base budget | | `preparer_budget.py` : `references/base-budget.md` |
| **Un territoire** (communes, licences, équipements) vers la base subventions | | `preparer_subventions.py --dep 58` : `references/bases-types.md` |
| Vérifier que rien ne manque | `atelier-excel.html`, « Comparer » avec l'export de la table | |
| Ancienne base de structure différente | outil sur mesure : `references/reprise-ancienne-base.md` | |

Toujours : corriger seul ce qui est sûr, une décision par valeur douteuse, contrôler les comptes, supprimer les fichiers intermédiaires.

### 8. Maintenir et faire évoluer
**L'assistant n'est jamais branché sur une base en service.** Il travaille sur une copie sans données (« Dupliquer le document », case « Comme modèle ») remplie de données fictives ; la personne habilitée reporte les changements avec `scripts/reporter_evolutions.py` : plan, simulation, essai sur une copie, application. `references/maintenance-base-en-service.md` et `references/evolution-sans-perte.md`.

## Adapter à votre organisation
Règle interne sur les données (confirmation à demander au démarrage), couleurs (variables CSS en tête de chaque widget), fond de carte, méthode interne pour les outils partagés : les appliquer en plus.

## Contenu
| Dossier | Contenu |
|---|---|
| `assets/bases-types/` | onze bases complètes : `.grist` à importer, `.json` pour les reproduire et les adapter |
| `assets/ecrans/` | **les écrans d'une base** : moteur, sept exemples, charte, assembleur, essais, mise à jour en un clic |
| `assets/automatique/` | **le robot de nuit** : lire la base en lecture seule, vérifier, publier une page ou alerter (GitHub, GitLab) |
| `assets/widgets-modeles/` | douze widgets à régler |
| `assets/outils-navigateur/` | trois pages autonomes : préparer un tableur, préparer un import, comparer à une base |
| `assets/reprise/`, `assets/exemples/`, `assets/pages-integrees/` | outil de reprise d'une ancienne base et guides ; schémas et fichiers fictifs ; page existante affichée dans le guichet |
| `references/` | la méthode, une étape par fichier |
| `scripts/`, `lanceurs/` | les outils en Python et leurs menus à double-cliquer (Windows, Mac, Linux) |
