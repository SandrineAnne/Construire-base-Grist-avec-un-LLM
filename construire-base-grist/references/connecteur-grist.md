# Construire dans Grist : connecteur, API ou à la main — mode d'emploi et pièges (constatés sur un cas réel)

## Trois façons de construire
- **Connecteur Grist (MCP)** de l'assistant : les noms d'outils cités ci-dessous (`grist_create_table`, `grist_add_page_widget`…) sont ceux du connecteur Grist officiel ; selon l'assistant, il peut falloir les charger ou les activer avant usage.
- **API REST de Grist** : `scripts/creer_base_grist.py` (création du document, des tables dans l'ordre, du second passage, colonne affichée des références, suppression de `Table1`, données fictives). Clé d'API dans le profil Grist ; tester d'abord avec `--simulation`.
- **À la main** : créer les tables dans l'ordre du plan ; pour chaque colonne, type, libellé, formule ; pour une référence, choisir la table visée puis la colonne à afficher.

## Exemple de modèle : « suivi de maintenance » (voir aussi `modelisation.md` et `assets/exemples/schema-exemple.json`)
| Table | Rôle | Colonnes clés |
|---|---|---|
| Sites | objets suivis | Nom, Code, Typologie, Commune, Adresse, Latitude, Longitude, ERP, commissions (dates, avis) + compteurs calculés |
| Familles | référentiel | Libelle, Domaine, Periodicite_mois (indicative, case « validée »), Lot, Penalite_par_jour (vide tant que non confirmé) |
| Mainteneurs | référentiel | Nom, Lot, Contact, Telephone |
| Equipements | inventaire | Site (Ref), Famille (Ref), Repere, N° mainteneur, Localisation, Etat (Choice), Rapprochement avec l'inventaire du mainteneur (Choice), Photos (Attachments) |
| Controles | événements | Site, Famille, Date_visite, Type, Mainteneur, Resultat, Rapport (Attachments), formules : Prochaine_echeance, Statut_rapport |
| Suivi | une ligne par site × famille | formules : Dernier_controle, Echeance_retenue (imposée sinon calculée), Statut, Jours_retard, Tranche_retard, Penalite_estimee, Rapports_manquants, Anomalies_ouvertes |
| Anomalies | alertes | Site, Famille, Equipement, Controle, Description, Gravite, Statut, dates, Suite (source) |

Formules utiles (Python Grist) : `DATEADD($Date, months=$Famille.Periodicite_mois)`, `TODAY()`, `Table.lookupRecords(Site=$Site, Famille=$Famille)`, `max([...], default=None)`, `len($PiecesJointes) > 0`.

## Pièges et limites de l'outil
- **Ordre de création** : une colonne `Ref` exige que la table cible existe déjà.
- **Outil d'ajout de colonne absent** (certains connecteurs ne l'exposent pas) : on ne peut plus ajouter de colonne à une table existante. Parade : prévoir toutes les colonnes dans `grist_create_table` ; pour une formule qui lit une table créée plus tard, soit créer la table qui la porte après celle qu'elle lit, soit renoncer à la colonne et passer par un tableau de synthèse (`group_by_column_ids`, colonnes de somme automatiques) ou par un calcul dans un widget. Le dire à l'utilisateur. L'ajout de colonnes de formule à un tableau de synthèse demande lui aussi cet outil.
- **Colonne vide créée par `grist_add_table_column`** : elle apparaît comme formule vide et la description peut être perdue → la renseigner ensuite avec `grist_update_table_column`.
- **Statuts colorés** : passer la colonne (même calculée) en `Choice` avec `choices` et `choice_styles` ; la formule est conservée.
- **Filtres** : seulement sur les widgets « table » ; un widget personnalisé ne se filtre pas → filtrer dans son code.
- **Graphiques et formulaires natifs** : non créables par l'outil → widgets Widget Creator (modèles dans `assets/widgets-modeles/`).
- **Disposition des pages** (`grist_set_page_layout`) : peut exiger une validation de l'agent ; sans réponse, ne pas insister, expliquer.
- **Supprimer le dernier widget d'une page supprime la page** : ajouter le nouveau widget d'abord, retirer les anciens ensuite.
- **Tableaux de synthèse** (`group_by_column_ids`) : renommer la colonne `count` en clair.
- **Widget lié à un tableau** : pour respecter « un seul affichage par page », intégrer la sélection au widget (liste déroulante) puis retirer le tableau.
- **Réglages du document** : un document créé par le connecteur est en anglais (en-US) et en UTC. Fuseau : action `UpdateRecord` sur `_grist_DocInfo` (`timezone: Europe/Paris`) par l'API ; langue : Paramètres du document, à la main.
- **Import de données par l'interface vers une colonne de référence** : la valeur doit être identique à la colonne affichée de la table visée ; sinon la cellule apparaît en rouge. Voir `reprise-donnees.md`.
- **Téléchargement du .grist** : le document téléchargé garde l'historique (voir `rapatriement-local.md`) ; le lien de `grist_get_doc_download_url` expire vite ; un premier essai peut répondre « Document access denied » → redemander un lien et retélécharger aussitôt.
- **Carte de Grist Labs** : n'affiche les noms qu'au clic ; pour des noms permanents, utiliser `carte-etiquettes.html`.

## Métadonnées utiles (refonte, menus, reprise)
Le connecteur peut modifier les tables de métadonnées comme des tables ordinaires (lire, ajouter, modifier, supprimer des lignes) :
- **menus et sous-menus** : `_grist_Pages` (`indentation` 0 ou 1, `pagePos` pour l'ordre) ;
- **masquer une colonne d'un affichage** : supprimer sa ligne dans `_grist_Views_section_field` (identifiants lus dans un téléchargement du document ; la colonne reste en « Données brutes ») ; ou `set_widget_fields` avec la liste complète des colonnes à garder ;
- **colonne ajoutée sans formule** : elle est créée « vide » (formule vide) ; la passer en donnée avec `isFormula = false` dans `_grist_Tables_column` avant tout import (cas de `Code_reprise`) ;
- **langue et fuseau** : `_grist_DocInfo` ;
- **code d'un Widget Creator** : `set_creator_html` avec la page entière ; vérifier en téléchargeant le document (`scripts/verifier_widgets.py`). Le lien de téléchargement est signé pour une requête précise : on ne peut pas y ajouter `nohistory=true`.
- **références en texte** : en ajoutant des lignes par l'API, une référence donnée en texte est reliée à la ligne qui affiche ce texte (moyen de vérifier qu'un import CSV se reliera bien ; supprimer la ligne de test ensuite).

## Données fictives réalistes
- Noms marqués « (démo) » / « (fictif) », téléphones « 00 00 00 00 0x », coordonnées plausibles dans le territoire concerné.
- Couvrir tous les cas : statuts, écarts d'inventaire (absent, inexistant, motorisé noté manuel), rapport manquant, anomalie critique.
- Rapports PDF fictifs « bavards » pour tester un analyseur : pages de présentation, rappels réglementaires, historique avec constats levés, photos, synthèse qui répète, carnet d'entretien, conditions générales, page scannée ; avec un fichier des réponses attendues. Citer seulement des textes réglementaires vérifiés à la source.
- **Avant de dire qu'un analyseur est fiable, l'essayer sur de vrais rapports de chaque organisme**, sur le poste, et compter : observations attendues (lues à la main), trouvées, manquées, fausses. Leçon d'un cas réel : sur des fichiers fictifs écrits avec des mots d'alerte, tout passait ; les rapports réels d'un bureau de contrôle listent leurs observations en tableau « point vérifié / action à entreprendre » sans aucun mot d'alerte (« nettoyer, repeindre… », « le contrat n'a pu nous être présenté »), et deux rapports sur trois sortaient vides. Le modèle `analyseur-pdf.html` lit maintenant ce format (une observation par point, rattachée à l'appareil de sa fiche, répétitions et grille S / NS / NV / SO regroupées) ; ajouter un fichier fictif qui imite la mise en page de chaque nouvel organisme rencontré.
- **Mesurer un analyseur sur trois lots de rapports fictifs**, chacun avec ses réponses attendues : un lot de mises en page variées (tableau à codes, grille C / NC / SO avec une croix, réponse « Non » sous « Satisfaisant », légende de couleurs, prose, liste numérotée avec priorités, deux colonnes, tableau sur deux pages, plusieurs bâtiments, historique levé, page scannée, rapport sans anomalie piégé, format inconnu) ; un lot de contrôle écrit après les corrections ; un lot aveugle écrit en dernier, sans retouche pour lui. Compter anomalies manquées, fausses, gravité et appareil faux. Leçon d'un cas réel : les mots d'alerte ne suffisent pas ; une partie intitulée « Anomalies relevées », « Réserves », « Écarts », « Points à corriger » rend chacun de ses éléments constat ; une légende du rapport (« rouge = danger immédiat ») dit le sens de ses codes. Et ajouter un **garde-fou** : 0 anomalie reconnue mais des mots d'alerte dans le texte → « relisez ce rapport ».
