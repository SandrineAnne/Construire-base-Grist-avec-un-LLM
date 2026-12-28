# Refondre une base Grist existante (en gardant ses widgets)

> Pour l'assistant. Cas : l'utilisateur fournit une base Grist existante (fichier .grist, de préférence sa **structure seule**) et demande une base « structurée logiquement », plus simple à utiliser, avec des menus et sous-menus, en **gardant les widgets**. Cas réel de référence : « Suivi des participants et ateliers » (décembre 2026), 7 tables dont une de 135 colonnes, 4 widgets de 85 à 160 Ko → 10 tables, 15 pages en 4 rubriques, 4 widgets réécrits + une carte, reprise des données par l'outil local (`reprise-ancienne-base.md`).

## 0. Ce qu'il faut recevoir
- **Le fichier .grist de la structure** : menu de partage > Télécharger, en choisissant si possible la structure sans les données (par l'API : `template=true`). **Le vérifier avant toute lecture**, quel que soit son nom :
  ```bash
  python3 scripts/cartographier_grist.py recu.grist --vide        # VIDE, ou PAS VIDE et ce qui est rempli, sans aucune valeur
  ```
  **PAS VIDE ?** S'arrêter là : ne rien lire d'autre, ne rien copier. Le dire tout de suite à la personne, avec les nombres : « Ce fichier contient les coordonnées de 300 personnes. » Lui demander de prévenir son délégué à la protection des données, de ne pas partager la conversation, et de renvoyer une copie vide : « Dupliquer le document », case « Comme modèle ». Vécu : un fichier nommé « structure » portait des centaines de noms, de courriels et de téléphones.
- La confirmation demandée par l'organisation (« aucune donnée personnelle ») si elle l'impose.
- Une seule question de cadrage si la demande ne le dit pas : comment la base doit-elle être construite (connecteur, API, à la main) ? et faut-il **réécrire les widgets** pour la nouvelle structure (recommandé) ou seulement les garder en l'état ?

## 1. Cartographier l'existant
```bash
python3 scripts/cartographier_grist.py ancienne.grist --sortie carte.md     # structure et défauts repérés
python3 scripts/inspecter_grist.py ancienne.grist widgets_origine/          # code de chaque widget (Widget Creator et « Custom widget builder »)
```
`cartographier_grist.py` repère sans lire les valeurs : colonnes répétées, table fourre-tout, références, listes de choix, courriels écrits dans des formules, colonnes saisies au nom de calcul, widgets et colonnes qu'ils citent, pages à plusieurs affichages.

Puis **lire chaque widget** et dresser l'inventaire de ses fonctions (boutons, outils de recherche, listes SMS, planification, diagnostics, exports, couleurs, textes) : c'est la liste de ce qui doit continuer de marcher. Les widgets « Custom widget builder » rangent leur code dans les options (`_html`, `_js`) : on les transpose en Widget Creator.

## 2. Remodéliser : défauts fréquents et cible
| Ce qu'on trouve | Ce qu'on en fait |
|---|---|
| Colonnes répétées N fois (Participant_1 … Participant_10, avec présence, ville, âge par participant) | Une **table d'événements** (Inscriptions : séance, personne, présence) ; plus de limite ; âge, ville, rang de participation en formules |
| Une colonne par élément d'un catalogue sur la fiche d'une personne (Atelier_4_2 + Date_4_2…) | Une **table de liaison** (Souhaits : personne, atelier, avis) ; les statuts qui disent « a participé » deviennent des inscriptions |
| Table « fourre-tout » (une liste par colonne : choix, oui/non, volontaires, médiateurs) | **Une table de référence par liste** utile ; les listes oui/non deviennent des choix |
| Liste de choix qui désigne des personnes ou des lieux | **Référence** vers une table (Médiateurs, Salles), avec colonne « Actif » |
| Courriels ou numéros écrits dans une formule | Colonne de donnée dans la table de référence |
| Colonnes saisies qui portent un calcul (Est_inscrit, Dernière participation, Ateliers en 2023, Verif_…) | **Formules** ; les vérifications deviennent une colonne d'alerte (« À faire ») |
| Une information portée deux fois (commune de la séance ET commune de la salle) | Une seule source : formule `$Salle.Commune` ; l'outil de reprise signale les écarts |
| Oui/Non en texte libre | Choix « Oui / Non » ; les valeurs non reconnues sont signalées à la reprise |
| Une page par personne (« Prénom_Ateliers ») | Une page filtrée par une liste déroulante, ou un tableau lié |

Règles : `modelisation.md`. Garder les **identifiants de colonnes** de l'ancienne base quand le sens ne change pas (les widgets et l'outil de reprise s'en servent) ; libellés en français clair.

## 3. Prévoir la reprise dès la modélisation
- Ajouter une colonne **`Code_reprise`** (texte, **donnée** et non formule) dans chaque table dont les lignes sont citées par d'autres et dont le libellé n'est pas unique (personnes, séances). Elle reçoit l'ancien numéro (`L-0042`, `S-0105`) et sert à relier les tables pendant l'import CSV. La masquer des pages, la garder en « Données brutes ».
- Le libellé affiché d'une référence doit être **unique** dans sa table (communes, catalogue, salles, médiateurs) ; sinon prévoir `Code_reprise` et le réglage d'affichage provisoire (`reprise-ancienne-base.md`).
- Noter la correspondance ancienne → nouvelle (table, colonnes, transformation) : elle devient l'annexe du guide de reprise.

## 4. Menus et sous-menus
- 3 à 5 **rubriques** de premier niveau, dans l'ordre d'usage : l'activité principale (ex. 📅 Ateliers), les personnes suivies (👥), le pilotage (📊 Tableau de bord), puis ⚙ Paramètres en dernier.
- Sous chaque rubrique, les pages de travail puis les analyses ; les **référentiels** (salles, médiateurs, communes, catalogue) sous Paramètres.
- Niveau d'un sous-menu : `_grist_Pages.indentation = 1` ; ordre : `_grist_Pages.pagePos` (mise à jour de ces métadonnées par le connecteur ou l'API, `connecteur-grist.md`).
- Une icône par page en tête du nom, symboles Unicode 6.0 (`compatibilite-navigateurs.md`). Un seul affichage par page, sauf liste + fiche liées.

## 5. Réécrire les widgets en gardant leur apparence et leurs fonctions
1. Garder le HTML et le CSS, et toutes les fonctions inventoriées ; ne réécrire que **l'accès aux données** (correspondance des colonnes en tête de script, lecture, écriture).
2. Ce que Grist envoie : `onRecords` donne le **nom affiché** des références, et leur numéro de ligne seulement avec `expandRefs: false` (formes exactes : tableau de `widgets.md`) ; ajouter dans les tables des colonnes de formule texte (`Commune_libelle`, `Mediateur_prenom`…) pour l'affichage, et pour une fiche qui liste des lignes liées, une colonne formule **JSON** (`Participants_json`, `Parcours_json`) : la fiche reste à jour sans appel supplémentaire.
3. Un widget ne reçoit que les colonnes **visibles** dans son panneau : afficher toutes celles qu'il utilise ; accès « complet » s'il écrit ou lit d'autres tables.
4. Écritures : un seul `applyUserActions` groupé par enregistrement ; **relire la table juste avant d'écrire** (un collègue a pu inscrire la même personne) ; aucun doublon ; refaire remplace (`widgets.md`).
5. Tester chaque widget sur les données fictives du prototype, toutes fonctions comprises (lecture, modification, enregistrement, doublon, outils) :
```bash
python3 scripts/exporter_donnees_test.py prototype.grist --dossier test          # données FICTIVES seulement
python3 scripts/banc_widget.py widget.html Seances --donnees test/donnees.json --types test/types.json \
        --etapes "#btn-edit" "js:document.getElementById('e-Horaires').value='14h-16h'" "#btn-save" --capture fiche.png
```
Le banc envoie l'enregistrement complet (comme Grist pour une fiche), simule `fetchTable`, `setCursorPos` et `applyUserActions`, et affiche ce qui aurait été écrit.
Tester aussi les cas de la base **après reprise** et du poste de la personne : données toutes passées, sans coordonnées, colonnes masquées, et `--bloquer cdnjs.cloudflare.com` (réseau filtré). Une carte ou une page vide doit dire pourquoi.

## 6. Envoyer de gros widgets par le connecteur
L'outil qui enregistre le code d'un widget reçoit la page entière en un seul appel ; l'assistant doit la recopier sans faute.
1. Compacter : `npm install terser@5 clean-css@5` puis `node scripts/compacter_widget.js widget.html widget.compact.html` (20 % de moins environ ; noms globaux conservés pour les `onclick`). Relancer le banc sur la version compacte.
2. Afficher le fichier par morceaux de **moins de 30 000 caractères** (la sortie d'une commande est coupée au-delà, et les caractères accentués comptent double) en repérant le dernier mot de chaque morceau ; recopier l'ensemble dans un seul envoi.
3. Vérifier **toujours** après l'envoi : télécharger le document, puis `python3 scripts/verifier_widgets.py doc.grist 35=widget.compact.html …` → IDENTIQUE. Le connecteur peut décoder les `\uXXXX` en caractères : sans effet, le script en tient compte.
4. Si le connecteur n'est pas disponible : donner le fichier à coller (menu ⋯ du widget, modifier le code), `rapatriement-local.md`.

## 7. Livrer
- Le document refondu (données fictives), le code source lisible des widgets dans un dossier à part, la cartographie et la correspondance ancienne → nouvelle.
- La suite : installer le modèle dans l'instance (`rapatriement-local.md`) et reprendre les données avec l'outil local et le guide pas à pas (`reprise-ancienne-base.md`).
- Dire ce qui a été vérifié (banc, envoi identique) et ce qui ne l'a pas été (import réel dans l'instance, navigateurs non testés).
