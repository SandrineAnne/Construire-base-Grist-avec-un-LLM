# Étape 7 — Reprendre les données réelles

> Objectif : remplir la base installée avec les données existantes complètes, sans qu'elles passent par l'assistant en ligne ni par un espace public, et sans retouche à la main ligne par ligne.

## Règles constantes
- **Sur le poste ou dans l'instance cible uniquement.** L'assistant en ligne ne demande jamais les fichiers de données ; il lit seulement les messages des scripts, conçus pour ne contenir aucun nom.
- **Toujours dans cet ordre** : diagnostic (rien n'est écrit) → essai sur quelques lignes → conversion complète → **contrôle et remise en forme (`preparer_import.py`)** → import en simulation → import → contrôles.
- **Partir du principe que les données sont de mauvaise qualité.** Ce n'est pas à l'agent de tout nettoyer avant de commencer : le contrôle corrige ce qui est sûr et ne lui pose qu'une question par valeur douteuse.
- **Données sensibles** (santé, social, mineurs, sanctions…) : signaler à l'utilisateur d'en parler au délégué à la protection des données (DPO) avant l'ouverture de la base à tous ; par exemple, des codes d'absence pour raison de santé visibles de tous les collègues.
- **Après l'import** : supprimer les fichiers intermédiaires (CSV, rapports détaillés, anomalies).
- **Corriger à la source** (fichier d'origine, table de référence) puis relancer, plutôt que de retoucher dans Grist ligne par ligne.

> **Les données sont dans une ancienne base (Grist) dont la structure est différente du nouveau modèle**, par exemple après une refonte : suivre `reprise-ancienne-base.md` (outil local de conversion qui lit l'ancien .grist et produit les CSV dans l'ordre d'import, rapport d'anomalies, guide pas à pas pour la personne qui importe). Les règles ci-dessus restent valables.

## 1. Préparer les modèles d'import (le trait d'union)
Sur le modèle installé, téléchargé en .grist :
`python3 scripts/modeles_import.py modele.grist` (ou lanceur, option 4)
→ un CSV vide par table, avec les en-têtes exacts, et `LISEZMOI-import.md` : ordre d'import (tables référencées d'abord), format de chaque colonne, choix possibles, et pour une référence la colonne dont la valeur doit être reprise à l'identique.

## 2. Remettre les fichiers existants en forme
Repérer la forme de chaque source (souvent déjà vue à l'étape 1 avec `analyser_tableurs.py`) :

| Forme | Exemple | Traitement |
|---|---|---|
| Liste en lignes | inventaire, liste de personnes, de sites | Copier-coller les colonnes dans le modèle d'import (Excel), en gardant les en-têtes du modèle |
| Grille calendrier | planning de présence, d'astreintes, de permanences (personnes × jours, parfois matin / après-midi) | `convertir_grille.py` : `--diagnostic`, puis `--essai 5`, puis complet ; `--codes` avec l'export de la table des codes, `--groupes` avec celui de la table de regroupement ; en-têtes réglables (`--col-personne`…) |
| Plusieurs fichiers de même structure | un fichier par année, par site | Les mettre bout à bout dans le modèle, en ajoutant la colonne qui les distinguait (année, site) |
| Colonnes répétées | « Contrôle 2024 », « Contrôle 2025 » | Une ligne par occurrence dans la table d'événements (copier-coller colonne par colonne, ou petit script ad hoc) |
| Formulaires remplis (Word, PDF) | fiches d'intervention | Une ligne par fiche ; si elles sont nombreuses, extraction par script sur le poste (s'inspirer d'`analyser_documents.py`), sinon saisie dans le formulaire de la base |
| Dossiers de documents | rapports rangés par site et par année | Pièces jointes à ajouter dans Grist ; le site et l'année se déduisent du chemin |

Les codes et valeurs non reconnus ne sont jamais perdus : ils sont gardés en « précision » et comptés dans le rapport ; les textes longs (notes libres) ne sont pas affichés dans le rapport.

## 2 bis. Contrôler et remettre en forme (indispensable)
`python3 scripts/preparer_import.py modele.grist dossier_des_csv [--cle Table=Col1+Col2]` (lanceur, option 7). Sur le poste, sans clé d'API, sans rien modifier des fichiers d'origine.

| Ce qu'il trouve | Ce qu'il fait |
|---|---|
| Dates en tous formats (12/03/24, 12-03-2024, 12 mars 2024, numéro de série Excel) | Remises en AAAA-MM-JJ ; date impossible (31/02), illisible (« printemps », « ? ») ou improbable (année 1024) : signalée, gardée telle quelle |
| Nombres avec unité ou séparateurs (« 1 234,50 € », 1.234,50) | Remis au format ; « environ 300 » : signalé |
| Cases à cocher (Oui, x, O, 1, vrai…) | vrai / faux ; « peut-être » : signalé |
| Valeur de liste ou nom de référence écrit autrement (casse, accents, espaces) | Réécrit exactement comme dans la base |
| Valeur inconnue ou proche (« extincteur » pour « Extincteurs ») | Proposition dans `correspondances.csv` ; l'agent décide une fois par valeur, la décision est gardée aux passages suivants |
| Accents abîmés (CollÃ¨ge), espaces insécables ou invisibles | Réparés |
| Lignes identiques | Une seule gardée |
| Même chose deux fois avec des détails différents (`--cle`), deux lignes de même nom dans une table de référence | Signalé : à trancher dans la source (sinon les références seraient ambiguës) |
| En-tête inconnu, colonne calculée | Signalé, colonne laissée de côté |
| Référence vers une table qui n'est pas dans le lot | Comparée aux lignes déjà présentes dans le modèle |

Sorties, dans `import_pret/` : un CSV propre par table (dans l'ordre d'import), `rapport.md` **sans aucune valeur des données** (comptes, colonnes, numéros de ligne, quoi faire), `a_corriger.csv` et `correspondances.csv` (avec les valeurs, à garder sur le poste). Code de sortie 0 = prêt à importer.

Accompagner l'agent (guide `assets/reprise/guide-import-tableurs-modele.md`) :
- lui faire lire le rapport, pas le détail ; l'assistant ne commente que le rapport ;
- trancher **par valeur** dans `correspondances.csv` (copier la proposition si elle est juste ; laisser vide si on ne sait pas), corriger **à la source** ce qui touche une ligne, relancer jusqu'à « Prêt à importer » ;
- ne pas viser zéro à tout prix : une valeur laissée sans réponse sera rouge dans Grist, facile à retrouver ; l'important est qu'aucune ne passe par inattention ;
- faire trancher les vrais cas nouveaux (une catégorie qui manque) par le référent, qui l'ajoute à la base avant de relancer.

## 3. Importer
**Par l'interface (défaut, sans clé d'API)**
1. Travailler dans une copie du document (Dupliquer), pour pouvoir recommencer.
2. Vider les données de démonstration, tables qui font référence d'abord (ex. événements, puis personnes).
3. Pour chaque fichier **du dossier `import_pret/`**, dans l'ordre du rapport (ou du `LISEZMOI-import.md`) : Ajouter nouveau > Importer depuis un fichier ; destination = **table existante** ; « mettre à jour les enregistrements existants » décoché ; vérifier la correspondance des colonnes ; Importer.
4. Contrôler : nombre de lignes = celui du rapport de conversion ; **aucune valeur en rouge** dans les colonnes de référence (une valeur rouge = texte qui ne correspond à aucune ligne de la table visée).
5. En cas de rouge ou d'écart : vider la table, corriger la source, réimporter.

**Par vagues, une fois la base en service** (les fichiers arrivent au fil de l'eau, le même fichier est parfois réimporté) : ne plus vider la table, qui contient des saisies. Cocher « mettre à jour les enregistrements existants » et choisir comme colonnes de rapprochement une **clé stable** (code du site, code de la prestation, numéro), jamais un libellé retapé à la main ; un import maison (widget, script) rapproche avec une clé tolérante (sans accents, majuscules ni espaces en trop), garde la clé de la ligne existante et ne recrée pas un événement déjà saisi à la main (même objet, même date). Tester en réimportant deux fois le même fichier, dont une fois avec une valeur retapée autrement : les nombres de lignes ne doivent pas bouger. Le tableau de bord peut aussi compter les lignes en double par table (même clé tolérante) et les signaler avec leurs numéros, sans rien modifier.

**Par l'API (option)**
`importer_grist.py --serveur … --doc … --import Personnes.csv=Personnes --import Evenements.csv=Evenements --vider --simulation`, puis sans `--simulation`. Le script refuse d'écrire tant qu'un en-tête, une date ou une référence pose problème, rapproche les écarts de majuscules et d'accents sans ambiguïté, et compare les comptes après écriture. `--details` montre les valeurs en cause, sur le poste seulement.

**Quand les fichiers décrivent déjà les objets en texte libre** (une colonne « inventaire » : « 1 ASCENSEUR … N° SERIE … », « 44 EPA 6L / 24 CO2 2KG », « 3 DEFIBRILLATEURS (self / infirmerie / …) »), la table de ces objets ne reste pas vide en attendant le relevé sur place. Une table vide fait croire que rien n'est commencé, alors que l'information existe déjà. Leçon d'un cas réel :
- **Lire le texte prudemment.** Une règle par sorte de ligne (code de prestation, colonne d'origine). On ne garde que ce qui est sûr : un nombre et un objet reconnaissable. Une fiche quand l'objet est seul et identifiable (marque, n° de série, année), un comptage sinon. Les capacités (« 6L », « 2KG ») ne sont pas des quantités. Un texte sans nombre (« OUI », « VOIR FICHE ») ne donne rien. Un type incertain va dans « Autre (à préciser) ». Les familles et les types sont ceux de l'outil de relevé, pour que les deux se comparent.
- **Marquer l'origine par une formule**, pas par une saisie : « relevé sur place » quand la ligne porte un identifiant ou une date de relevé, « repris des fichiers » quand sa clé commence par un préfixe réservé (ex. `ONGLET·`), « saisi au bureau » sinon. La clé reprise se recalcule à l'identique : relancer la reprise ne crée aucun doublon. Une ligne déjà là n'est complétée que dans ses cases vides, ce qui garde les corrections du bureau.
- **Le relevé remplace la reprise sans rien effacer** : une colonne calculée « remplacé par le relevé » est vraie dès qu'une ligne relevée du même type (et du même lieu si possible) existe ; « en service » devient faux. Si le relevé est retiré, la ligne reprise revient. Attention à la référence circulaire : dans cette formule, lire le statut saisi des autres lignes, pas leur colonne « en service ».
- **Les comparaisons ne regardent que la donnée vérifiée** : écart entre le déclaré et le relevé, « pas encore relevé », taux d'avancement. Sinon la reprise fausse le contrôle qu'elle était censée nourrir.
- Tester : textes fictifs écrits comme les vrais (fautes de frappe comprises), clés stables à la relecture, une ligne relevée qui remplace la ligne reprise puis la rend en disparaissant.

## 4. Contrôler avec l'utilisateur
- 3 enregistrements pris au hasard comparés avec la source ;
- les pages de synthèse et de tableau de bord donnent des ordres de grandeur plausibles ;
- les pages d'alerte (retards, à traiter) contiennent ce qu'on attend ;
- un essai de saisie dans le formulaire, puis annulation.

## Ce que dit l'assistant pendant cette étape
- Il donne la commande ou l'option du lanceur, et explique ce que l'utilisateur doit regarder dans le résultat.
- Il interprète les messages rapportés (comptes, codes courts, numéros de ligne) ; il ne demande ni les CSV, ni l'Excel, ni `anomalies.csv`.
- Si un message contient malgré tout des noms, il ne les reprend pas et rappelle de les masquer.
