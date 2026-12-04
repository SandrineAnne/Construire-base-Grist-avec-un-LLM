---
name: construire-base-grist
description: "Aide des agents non informaticiens à concevoir, construire puis alimenter une base Grist à partir de leurs besoins. Points de départ : réunion ou transcription, captures d'écran, tableurs ou leurs en-têtes, fiches et formulaires vides, mails, dossiers de documents, exports JSON, XML ou SQL, base existante, simple idée. Construit le modèle avec des données fictives (connecteur, API ou à la main), l'installe dans l'instance cible (Grist en ligne, auto-hébergé ou instance mutualisée) puis guide la reprise des données réelles sur le poste, sans que l'assistant les voie. Valable avec un assistant en ligne ou un modèle local. Utiliser dès que quelqu'un veut créer, structurer, faire évoluer ou alimenter une base, un suivi, un planning, un tableau de bord, une carte, un formulaire ou un widget dans Grist, remplacer des tableurs partagés, importer des fichiers existants dans Grist ou rapatrier un document Grist, même sans parler de modèle de données."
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
7. **Tous les navigateurs**, y compris anciens (`references/compatibilite-navigateurs.md`).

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

## Adapter à votre organisation
- **Règles sur les données** : si l'organisation impose une confirmation (« aucune donnée personnelle »), la demander au démarrage.
- **Couleurs** : variables CSS en tête de chaque widget.
- **Fond de carte** : Plan IGN (France) ou OpenStreetMap dans `carte-etiquettes.html`.
- **Méthode interne** : si l'organisation a sa propre démarche pour les outils partagés, l'appliquer en plus.

## Contenu
| Dossier | Contenu |
|---|---|
| `references/` | parcours, questionnaire, modélisation, fiche de cadrage, connecteur Grist, widgets, compatibilité navigateurs, installation dans l'instance, reprise des données, fiche pour le service informatique |
| `scripts/` | analyse (`analyser_*`), schéma (`valider_schema`), construction (`creer_base_grist`), widgets (`tester_widget`), inspection (`inspecter_grist`), données réelles (`modeles_import`, `convertir_grille`, `importer_grist`) |
| `lanceurs/` | menus à double-cliquer (Mac et Linux, Windows) pour lancer les scripts sans taper de commande |
| `assets/` | 5 widgets modèles, exemples (schéma, données fictives, rapport PDF fictif), compléments pour navigateurs anciens |
