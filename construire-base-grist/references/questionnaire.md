# Questionnaire : poser les bonnes questions, selon le point de départ

## Règles de conduite
- **Une question à la fois**, en mots simples, avec une **proposition par défaut** (« Par défaut, je prévois… »). L'utilisateur peut répondre « oui », corriger, ou dire « je ne sais pas » (on note alors une hypothèse et on avance).
- **Ne jamais demander ce que le point de départ dit déjà.** Lire d'abord le document, les tableurs ou la base fournis, puis ne poser que les questions qui restent.
- **Le métier se demande, la technique se décide** : on demande ce qu'il faut suivre et ce qui doit alerter ; on décide soi-même des types de colonnes, des formules et des pages, et on les explique en une phrase.
- **S'arrêter dès que l'essentiel est connu** (objets, événements, règles d'alerte, sorties attendues) : 5 à 10 questions suffisent le plus souvent. Le reste s'affinera avec le prototype.
- Sur téléphone, proposer des choix à toucher plutôt qu'une question ouverte quand les réponses possibles sont peu nombreuses.

## Étape 0 — Reconnaître le point de départ
Si ce n'est pas évident, une seule question : « Vous partez plutôt de quoi ? » (choix : compte rendu ou transcription de réunion · fichiers Excel existants · la structure de ces fichiers seulement · une idée à préciser · une base Grist à améliorer · des documents (fiches, formulaires Word ou papier, rapports PDF, mails) · des dossiers de documents rangés par site, année…).

| Point de départ | Lire ou faire d'abord | Ce qu'on y cherche | Questions qui restent en général |
|---|---|---|---|
| **Transcription ou compte rendu** (ex. réunion d'expression de besoin) | lire tout le texte | objets cités, événements, irritants (« 30 fichiers à ouvrir »), ce qui doit alerter, documents échangés, qui fait quoi | volumes, sorties attendues, cible finale |
| **Tableurs existants** | `scripts/analyser_tableurs.py` (sur le poste, `--sans-exemples` si données réelles) | fichiers de même structure à fusionner, colonnes répétées par année, listes de choix, clés, liens entre fichiers | ce que représente une ligne, ce qui est à jour ou obsolète, ce qui doit alerter |
| **Structure des fichiers seulement** (sans les données) | demander de **coller la ligne des en-têtes** de chaque fichier (copier la ligne dans Excel, coller dans le chat), éventuellement une ou deux lignes fictives, et la **liste des noms de fichiers** ; à défaut, une capture d'écran (recopier les en-têtes lus) ou un modèle vide ; puis `scripts/analyser_structure.py` (avec `--schema` pour un brouillon) | fichiers de même structure, colonnes répétées, références probables (site, prestataire…), ce qui varie dans les noms de fichiers (année, site) | ce que représente une ligne, les valeurs des listes de choix, ce qui doit alerter |
| **Captures d'écran** (tableur, logiciel, formulaire) | lire en-têtes, légendes, codes, couleurs, regroupements ; **rappeler de masquer ou couper les noms** avant envoi | structure, listes de codes, ce que les couleurs signifient | ce que représente une ligne, ce qui doit alerter, la source réelle des données |
| **Une idée** | — | — | toutes les questions du tronc commun, dans l'ordre |
| **Base Grist existante** (structure .grist, à refondre) | **d'abord `scripts/cartographier_grist.py … --vide`** : un fichier « structure » est parfois plein ; s'il l'est, s'arrêter et demander une copie vide. Puis `scripts/cartographier_grist.py` et `scripts/inspecter_grist.py` sur le .grist (structure seule si possible) ; méthode : `refonte-base-existante.md` | colonnes répétées, table fourre-tout, choix qui désignent des personnes, calculs saisis, widgets et leurs fonctions, pages | ce qui gêne aujourd'hui, ce qui doit changer ; faut-il réécrire les widgets (recommandé) ; comment construire (connecteur, API, à la main) ; reprise des données par CSV ou par l'API |
| **Documents non tabulaires** (fiche d'intervention, formulaire Word ou papier, rapport PDF, mail) | demander de préférence le **modèle vierge** (aucune donnée ne circule), sinon un exemplaire fictif ou anonymisé, ou la **liste des rubriques** collée (une par ligne) ; pour un formulaire papier, une photo du modèle vierge ; puis `scripts/analyser_documents.py` (ou `analyser_structure.py` pour une liste de rubriques collée) | rubriques « Libellé : valeur » → colonnes ; cases à cocher → listes de choix ou oui / non ; tableaux à lignes répétées (liste d'équipements, de constats) → table liée ; types de documents → une table par type, avec le document en pièce jointe | qui remplit, quand, ce qui doit alerter, faut-il garder le document lui-même |
| **Dossiers de documents** (un dossier par site, par année…) | l'**arborescence** seulement : `tree /F` ou capture du dossier, puis `scripts/analyser_documents.py --arborescence` (seuls les noms sont lus) | ce qui varie à chaque niveau de dossier → colonnes (site, année, type) ; types de fichiers | quoi extraire des documents, ou seulement les ranger et les retrouver |
| **Rapports longs en prose** | un exemplaire fictif ; repérer ce qu'il faut en extraire (anomalies, dates, montants) | les informations utiles, pas toutes les phrases | faut-il un analyseur intégré (modèle `analyseur-pdf.html`) |

## Tronc commun (poser seulement ce qui manque)
0. **La taille** — « Qui s'en servira : vous seul, une petite équipe, ou plusieurs services d'une organisation ? » *Défaut : une petite équipe.* La réponse règle le reste (`gerer-la-base.md`, « D'abord, la taille »). **Vous seul** : sauter 9 bis, 9 ter, 10 bis et 10 ter.
1. **La finalité** — « Quelle décision ou quelle action cette base doit-elle rendre plus facile ? » *Défaut : savoir en un coup d'œil ce qui est en retard ou à traiter.*
2. **Les choses suivies (objets)** — « Qu'est-ce que vous suivez dans la durée : des sites, des équipements, des dossiers, des personnes, des contrats ? »
3. **Ce qui leur arrive (événements)** — « Qu'est-ce qui se produit sur ces choses, avec une date : visites, contrôles, demandes, paiements ? »
4. **Les règles et alertes** — « Qu'est-ce qui doit vous alerter, et à partir de quand ? » (échéance dépassée, délai, seuil, document manquant). *Défaut : un statut coloré calculé automatiquement (en retard, bientôt, à jour).*
5. **Les listes fermées (référentiels)** — « Y a-t-il des listes de valeurs fixes : types, catégories, prestataires, statuts ? » *Défaut : une table pour chaque liste qui a ses propres informations, une liste de choix sinon.*
6. **Les documents** — « Faut-il ranger des fichiers (photos, rapports PDF) ou en extraire des informations ? »
7. **Qui et où** — « Qui saisit, qui consulte, au bureau ou sur le terrain (téléphone) ? »
7 bis. **Ce qui existe déjà** — « Un logiciel fait-il déjà une partie de ce travail ? Que lui manque-t-il, et combien coûte-t-il ? » *Défaut : garder le logiciel, et ne construire que ce qui manque.* Écrire dans la fiche de cadrage, en une phrase, à quel manque la base répond.
8. **Les volumes et l'historique** — « Combien de lignes environ, et faut-il reprendre l'existant (depuis quand) ? »
9. **Qui l'ouvre, quand, pour faire quoi** — « Racontez-moi une journée où quelqu'un ouvre cette base : qui est-ce, à quel moment, et que vient-il faire ? » Une ligne par geste (`ecrans.md`, A). *Défaut : une personne, chaque lundi, pour voir ce qui est en retard.*
9 bis. **Qui pourra l'essayer** — « Quelles sont les trois à cinq personnes qui essaieront le premier écran, quinze minutes chacune, sans avoir vu la base ? » *Défaut : deux personnes de l'équipe, une nouvelle arrivée.* Pour une carte : les adresses ou coordonnées existent-elles ?
9 ter. **La porte d'entrée** (si plusieurs personnes saisissent ou si la base aura plus de six pages) — « Quelles actions faites-vous le plus souvent, avec vos mots ? Qui viendra saisir plus tard ? » *Défaut : une page « Guichet » qui propose ces actions et écrit dans les vraies tables, les pages rares rangées sous « Pour aller plus loin » (`guichet.md`).*
10. **Les données sensibles** — « Y aura-t-il des données de personnes ou des informations confidentielles ? » Si oui : prototype en Grist public **uniquement** avec des données fictives ; les vraies données seulement dans l'instance cible.
10 bis. **Qui voit quoi, qui change quoi** — quatre questions, une à la fois, jamais sautées dès qu'on est plusieurs ; détail et traduction en règles : `droits.md`.
   - *Faut-il des règles ?* « Dans cette équipe, tout le monde peut-il tout lire et tout corriger ? » *Défaut : tout le monde lit, on ne supprime que ce qu'on a créé, une personne hors de la liste ne voit rien.*
   - *Quoi ?* « Y a-t-il une information que quelqu'un, ici, ne devrait pas voir ? » Proposer deux exemples pris dans sa base (un téléphone, une remarque, un impayé, un montant pas encore décidé). *Défaut : non.*
   - *Pour qui, et dans quel cas ?* « Qui ne doit pas la voir : la direction, le bureau, un partenaire, l'autre équipe ? Toujours, ou seulement parfois ? » *Défaut : les lecteurs, toujours.*
   - *Qui change ?* « Qui peut modifier les listes, les montants, un dossier déjà décidé ? » *Défaut : les responsables.*
   *Une hésitation ?* « Si cette information circulait, qui serait gêné ? » Trois niveaux, et la réponse à « mais c'est public » : `droits.md`.
   Des noms avec un téléphone, une zone de texte sur des personnes, des lecteurs extérieurs à l'équipe : poser la question même si personne n'en parle. **Ne pas promettre qu'une page cachée protège.**
10 ter. **Qui tiendra la base** — « Qui s'en occupera dans un an, et qui la remplacera pendant ses congés ? » *Défaut : la personne qui la demande, et un collègue.* Sans deux noms, le prototype se fait, mais la base ne s'ouvre pas à l'équipe (`gerer-la-base.md`). Puis : « Qui prévenir le jour où elle ne s'ouvre plus : une DSI, l'hébergeur, personne ? » (`maintenance-dsi.md`).
11. **La cible finale** (posée tôt, en mots simples : étape 0 du déroulé) — « Où vivra la base, et avez-vous un assistant IA installé chez vous ? » *Défaut : Grist de l'organisation s'il existe, sinon Grist en ligne ; assistant en ligne ; prototype en ligne avec des données fictives, puis installation.* Voir `parcours.md`. Les détails techniques (version, widgets, clé d'API) se demandent au service informatique, s'il y en a un, avec `fiche-service-informatique.md` ; jamais à la personne qui a le besoin.
12. **Les données existantes** — « Où sont les données d'aujourd'hui (fichiers, logiciel), et faudra-t-il toutes les reprendre ? » *Défaut : reprise complète à la fin, sur le poste.* Ne jamais demander d'envoyer ces fichiers ; seulement leur forme (captures masquées, en-têtes).

## Faire coller la structure : la consigne à donner
« Ouvrez chaque fichier, sélectionnez la ligne des titres de colonnes, copiez-la et collez-la ici, précédée du nom du fichier. Si vous avez beaucoup de fichiers, collez aussi la liste de leurs noms (une capture du dossier suffit). Aucune donnée n'est nécessaire. » C'est la façon la plus sûre de partir de l'existant : rien de confidentiel ne circule.

Pour un formulaire : « Envoyez-moi le modèle vierge de la fiche (Word, PDF ou photo), ou copiez-collez la liste de ses rubriques, une par ligne. » Pour des dossiers : « Faites une capture de l'arborescence, ou collez le résultat de la commande `tree /F` : seuls les noms comptent. »

## Signaux à repérer dans les réponses
- « Un fichier par an / par site / par prestataire » → une seule table avec une colonne Année / Site / Prestataire.
- « Une colonne par année ou par passage » → une table d'événements, une ligne par passage.
- « On recopie l'adresse / le nom partout » → une table de référence et des liens.
- « On colore les cellules en rouge » → un statut calculé et coloré automatiquement.
- « Une fiche par intervention » → une table d'événements, la fiche en pièce jointe, ses tableaux internes en table liée.
- « Un dossier par site et par année » → des colonnes Site et Année, les documents en pièces jointes.
- « On reçoit des rapports de 40 pages » → stockage en pièce jointe + éventuel analyseur (modèle `analyseur-pdf.html`).
- « On ne sait pas où saisir », « une seule table pour tout saisir », « c'est compliqué » → un guichet (pas une table surcouche : `guichet.md`).
- « Plus tard, les techniciens signaleront eux-mêmes » → une action « signaler » au guichet, des droits par profil, et la suite donnée visible par l'auteur.
- « Pénalités, délais réglementaires » → échéance calculée, possibilité de saisir une échéance imposée, jours de retard, page des échéances dépassées.

## Fin du questionnaire : la fiche de cadrage
Restituer le modèle avec `references/fiche-cadrage.md` (une page) et demander : « Je construis le prototype sur cette base ? ». Ne rien construire avant l'accord.
