---
name: construire-base-grist
description: "Aide des agents non informaticiens à concevoir, construire puis alimenter une base Grist à partir de leurs besoins. Points de départ : réunion ou transcription, captures d'écran, tableurs ou leurs en-têtes, fiches et formulaires vides, mails, dossiers de documents, exports JSON, XML ou SQL, base existante, simple idée. Construit le modèle avec des données fictives (connecteur, API ou à la main), l'installe dans l'instance cible (en ligne, auto-hébergée ou mutualisée) puis guide la reprise des données réelles sur le poste, sans que l'assistant les voie. Valable avec un assistant en ligne ou un modèle local. Utiliser dès que quelqu'un veut créer, structurer, faire évoluer ou alimenter une base, un suivi, un planning, un tableau de bord, une carte, un formulaire, un widget ou un guichet (page d'entrée unique) dans Grist, simplifier l'usage d'une base, remplacer des tableurs partagés, importer des fichiers existants dans Grist ou rapatrier un document Grist, même sans parler de modèle de données."
---

# Construire une base Grist : partir du besoin, livrer un outil utilisé

> **Règle d'or.** Ce que l'agent doit faire ou décider est écrit pour lui, en mots simples. Ce qui relève de l'informatique (droits, clés, certificats, serveurs) est décidé par l'assistant ou écrit pour le service informatique dans `references/fiche-service-informatique.md`, que l'agent transmet sans avoir à le comprendre.

Méthode indépendante de l'assistant IA utilisé (en ligne ou local). Quand une étape demande d'agir (lire un fichier, lancer un script, créer la base), l'assistant le fait avec ses outils ; à défaut, il donne la commande ou le lanceur à double-cliquer (`lanceurs/`), et l'utilisateur lui rapporte ce qui s'affiche. Pour les assistants qui ne lisent pas les skills : `PROMPT-SYSTEME.md`.

## Principes
1. **Le besoin d'abord.** On demande ce qu'il faut suivre, ce qui doit alerter et ce qu'on veut voir ; on décide soi-même des tables, des types, des formules et des pages, et on les explique en une phrase (`references/questionnaire.md`).
2. **Une question à la fois**, avec une proposition par défaut, sans jamais redemander ce que les documents fournis disent déjà.
3. **Rien n'est construit avant l'accord** sur une fiche de cadrage d'une page (`references/fiche-cadrage.md`).
4. **Les données réelles ne passent jamais par l'assistant en ligne ni par un espace public.** Le modèle se construit avec des données fictives ; les vraies données sont converties et importées sur le poste, directement dans l'instance cible (`references/reprise-donnees.md`).
5. **L'humain valide** ce qu'un widget ou un script propose avant toute écriture ; ne jamais présenter comme fait ce qui ne l'est pas, et dire ce qui a été vérifié et ce qui ne l'a pas été.
6. **Un seul affichage par page** ; une sélection se fait par une liste déroulante intégrée au widget.
7. **Une base adoptée a une porte d'entrée** : dès qu'elle dépasse six ou sept pages ou que plusieurs personnes saisissent, un guichet propose les actions du métier et écrit dans les vraies tables, jamais dans une table « surcouche » (`references/guichet.md`).
8. **Tous les navigateurs**, y compris anciens (`references/compatibilite-navigateurs.md`).

## Déroulé

### 0. Repérer le parcours (une seule question)
« Où vivra la base, et avez-vous un assistant IA installé chez vous ? » Défaut : Grist de l'organisation, assistant en ligne. La réponse fixe le parcours (`references/parcours.md`) : où construire le prototype, comment l'installer, comment importer les données. Ne pas montrer le tableau des parcours à l'utilisateur ; lui dire seulement, en une phrase, comment on va procéder.

### 1. Reconnaître le point de départ et questionner
Lire ce qui est fourni, puis suivre `references/questionnaire.md`. Selon le cas :
- **captures d'écran** : lire la structure (en-têtes, légendes, couleurs, codes) ; rappeler de masquer ou couper les noms avant envoi ;
- **transcription ou compte rendu** : objets, événements, irritants, alertes, documents ;
- **structure des tableurs seulement** : `scripts/analyser_structure.py` (en-têtes collés, noms de fichiers) ;
- **tableurs** : `scripts/analyser_tableurs.py --sans-exemples`, lancé sur le poste ; il signale aussi les grilles calendrier ;
- **documents vides** (formulaire Word, fiche, PDF) ou **dossiers de documents** : `scripts/analyser_documents.py` ;
- **exports** (JSON, XML, SQL, ODS) : `scripts/analyser_formats.py` ;
- **base Grist existante** : `scripts/inspecter_grist.py` ;
- **une idée** : le tronc commun de questions.

### 2. Modéliser et valider
- Appliquer `references/modelisation.md` (référentiels, objets, événements, suivi calculé, alertes).
- Écrire le schéma JSON (`assets/exemples/schema-exemple.json`) et le contrôler : `scripts/valider_schema.py schema.json --plan plan.json`.
- Restituer la fiche de cadrage et attendre l'accord.

### 3. Construire le prototype (données fictives)
Selon le parcours : dans Grist en ligne, ou directement dans l'instance cible si les données fictives y sont acceptées.
- **Connecteur Grist** de l'assistant : tables dans l'ordre du plan, données fictives, statuts colorés, pages ; plan de repli si un outil manque (`references/connecteur-grist.md`).
- **API** : `scripts/creer_base_grist.py plan.json … --simulation`, puis pour de bon.
- **À la main** : plan table par table.
Régler la langue (fr-FR) et le fuseau (Europe/Paris) du document. Données fictives réalistes couvrant tous les cas.

### 4. Ajouter les widgets
Adapter `assets/widgets-modeles/` en gardant leurs protections : toute valeur venant des données est échappée, y compris les nombres, et une couleur n'est acceptée qu'en code hexadécimal ; bibliothèques extérieures vérifiées par empreinte (`references/widgets.md`). Un widget qui écrit doit pouvoir être relancé sans créer de doublon : il relit la table avant d'écrire, refaire un traitement remplace le précédent, et rien de ce qu'un humain a saisi ou suivi n'est touché. Tester avec `scripts/tester_widget.py` (Grist simulé qui garde les écritures ; `--navigateur`, `--ancien`). Limites à connaître et à dire à l'utilisateur : `references/widgets.md` (un widget ne connaît pas l'identité de la personne connectée et ne mémorise rien).

### 4 bis. Ouvrir la base par un guichet
Quand la base dépasse six ou sept pages, ou que d'autres utilisateurs viendront (terrain, contributeurs occasionnels) : recueillir les actions dans les mots du métier, qui s'en servira maintenant et plus tard, ce qui doit se créer tout seul, ce que devient un signalement ; adapter `assets/widgets-modeles/guichet.html` (bloc `CONFIG` seulement : tables, champs, clé qui désigne « la même chose », cas proches à confirmer, textes de l'accueil). Le modèle sait **consulter** (« Voir… »), **saisir**, **suivre** (lever une anomalie) **importer un tableur** (Excel `.xlsx`, CSV ou cellules collées, lus sur le poste sans bibliothèque) et **importer un dossier entier** (tous les tableurs d'un dossier et de ses sous-dossiers : ce qui est sûr est écrit, le reste est proposé fichier par fichier ; demander des captures de l'arborescence) : porter dans `syn` les vrais titres de colonnes des fichiers du service (`scripts/analyser_tableurs.py`). **Aucun doublon** : relecture et clé simplifiée avant d'écrire (« P 12 » = « p-12 »), puis relecture après avoir écrit (si un collègue a enregistré la même chose au même instant, les deux lignes sont réunies, la plus ancienne reste). **Tout se termine au guichet** : aucune action ne renvoie vers une autre page (une page existante s'affiche dans le guichet : `assets/pages-integrees/`), et « Importer un fichier » accepte tout tableur (formats connus, sinon assistant de correspondance des colonnes, modèle retenu). On doit pouvoir y **consulter** autant que saisir (action « Voir… » : la fiche d'un objet et tout ce qui s'y rattache). Avant de livrer, **relire le guichet avec les yeux d'un nouvel arrivant** : encadré « Nouveau dans l'équipe ? » (situations du métier → action), lexique court, une phrase sous le titre de chaque action. Ranger le menu : guichet en tête, pages rares sous « Pour aller plus loin », icônes Unicode 6.0. Proposer les droits par profil (mainteneur, chargé, lecteur, contributeur) et les tester avec un compte de chaque profil. Détail : `references/guichet.md` ; test : `tests/test_guichet.py`.

### 5. Faire tester
Parcours de test court (quoi cliquer, résultat attendu) ; corrections à partir des captures (masquées) et des messages d'erreur exacts.

### 6. Installer le modèle dans l'instance cible
Télécharger le .grist **sans historique**, l'inspecter (`scripts/inspecter_grist.py` : historique, adresses, version), composer le paquet et la notice, vérifier ce que l'instance accepte (version, widgets, clé d'API) : `references/rapatriement-local.md`. Remettre à l'utilisateur la fiche pour le service informatique.

### 7. Reprendre les données réelles
Sur le poste de l'utilisateur, jamais dans la conversation : `references/reprise-donnees.md`.
1. `scripts/modeles_import.py modele.grist` : un fichier d'import vide par table et la liste des valeurs acceptées.
2. Remettre les fichiers existants en forme : copier-coller dans les modèles (petits volumes), `scripts/convertir_grille.py` (grilles calendrier : diagnostic, essai, conversion), ou fusion de fichiers de même structure.
3. Importer : par l'interface de Grist (défaut, sans clé), ou `scripts/importer_grist.py` (clé d'API et accord du service informatique), toujours avec simulation, contrôle des comptes et des valeurs non reconnues.
4. Contrôles avec l'utilisateur, puis suppression des fichiers intermédiaires.
L'assistant en ligne ne lit que les messages des scripts (sans noms) ; il ne demande jamais les fichiers de données.

### 8. Faire évoluer la base en service
Jamais de réinstallation : un script de mise à jour qui ajoute sans rien effacer, télécharge une sauvegarde avant de commencer, fait l'inventaire de chaque table avant et après et s'arrête en le disant si une ligne ou une valeur saisie manque ; recette sur un Grist de test avec la dernière sauvegarde réelle ; fiche d'une page pour le propriétaire, retour arrière compris : `references/evolution-sans-perte.md`.

## Adapter à votre organisation
- **Règles sur les données** : si l'organisation impose une confirmation (« aucune donnée personnelle »), la demander au démarrage.
- **Couleurs** : variables CSS en tête de chaque widget.
- **Fond de carte** : Plan IGN (France) ou OpenStreetMap dans `carte-etiquettes.html`.
- **Méthode interne** : si l'organisation a sa propre démarche pour les outils partagés, l'appliquer en plus.

## Contenu
| Dossier | Contenu |
|---|---|
| `references/` | parcours, questionnaire, modélisation, fiche de cadrage, connecteur Grist, widgets, guichet (page d'entrée, doublons, menu, droits), compatibilité navigateurs, installation dans l'instance, reprise des données, évolution sans perte de données, fiche pour le service informatique |
| `scripts/` | analyse (`analyser_*`), schéma (`valider_schema`), construction (`creer_base_grist`), widgets (`tester_widget`), inspection (`inspecter_grist`), données réelles (`modeles_import`, `convertir_grille`, `importer_grist`) |
| `lanceurs/` | menus à double-cliquer (Mac et Linux, Windows) pour lancer les scripts sans taper de commande |
| `assets/` | 6 widgets modèles (dont le guichet), pont et hôte des pages intégrées au guichet, exemples (schéma, données fictives, rapport PDF fictif), compléments pour navigateurs anciens |
