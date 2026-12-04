# Étape 7 — Reprendre les données réelles

> Objectif : remplir la base installée avec les données existantes complètes, sans qu'elles passent par l'assistant en ligne ni par un espace public, et sans retouche à la main ligne par ligne.

## Règles constantes
- **Sur le poste ou dans l'instance cible uniquement.** L'assistant en ligne ne demande jamais les fichiers de données ; il lit seulement les messages des scripts, conçus pour ne contenir aucun nom.
- **Toujours dans cet ordre** : diagnostic (rien n'est écrit) → essai sur quelques lignes → conversion complète → import en simulation → import → contrôles.
- **Données sensibles** (santé, social, mineurs, sanctions…) : signaler à l'utilisateur d'en parler au délégué à la protection des données (DPO) avant l'ouverture de la base à tous ; par exemple, des codes d'absence pour raison de santé visibles de tous les collègues.
- **Après l'import** : supprimer les fichiers intermédiaires (CSV, rapports détaillés, anomalies).
- **Corriger à la source** (fichier d'origine, table de référence) puis relancer, plutôt que de retoucher dans Grist ligne par ligne.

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

## 3. Importer
**Par l'interface (défaut, sans clé d'API)**
1. Travailler dans une copie du document (Dupliquer), pour pouvoir recommencer.
2. Vider les données de démonstration, tables qui font référence d'abord (ex. événements, puis personnes).
3. Pour chaque fichier, dans l'ordre du `LISEZMOI-import.md` : Ajouter nouveau > Importer depuis un fichier ; destination = **table existante** ; « mettre à jour les enregistrements existants » décoché ; vérifier la correspondance des colonnes ; Importer.
4. Contrôler : nombre de lignes = celui du rapport de conversion ; **aucune valeur en rouge** dans les colonnes de référence (une valeur rouge = texte qui ne correspond à aucune ligne de la table visée).
5. En cas de rouge ou d'écart : vider la table, corriger la source, réimporter.

**Par vagues, une fois la base en service** (les fichiers arrivent au fil de l'eau, le même fichier est parfois réimporté) : ne plus vider la table, qui contient des saisies. Cocher « mettre à jour les enregistrements existants » et choisir comme colonnes de rapprochement une **clé stable** (code du site, code de la prestation, numéro), jamais un libellé retapé à la main ; un import maison (widget, script) rapproche avec une clé tolérante (sans accents, majuscules ni espaces en trop), garde la clé de la ligne existante et ne recrée pas un événement déjà saisi à la main (même objet, même date). Tester en réimportant deux fois le même fichier, dont une fois avec une valeur retapée autrement : les nombres de lignes ne doivent pas bouger. Le tableau de bord peut aussi compter les lignes en double par table (même clé tolérante) et les signaler avec leurs numéros, sans rien modifier.

**Par l'API (option)**
`importer_grist.py --serveur … --doc … --import Personnes.csv=Personnes --import Evenements.csv=Evenements --vider --simulation`, puis sans `--simulation`. Le script refuse d'écrire tant qu'un en-tête, une date ou une référence pose problème, rapproche les écarts de majuscules et d'accents sans ambiguïté, et compare les comptes après écriture. `--details` montre les valeurs en cause, sur le poste seulement.

## 4. Contrôler avec l'utilisateur
- 3 enregistrements pris au hasard comparés avec la source ;
- les pages de synthèse et de tableau de bord donnent des ordres de grandeur plausibles ;
- les pages d'alerte (retards, à traiter) contiennent ce qu'on attend ;
- un essai de saisie dans le formulaire, puis annulation.

## Ce que dit l'assistant pendant cette étape
- Il donne la commande ou l'option du lanceur, et explique ce que l'utilisateur doit regarder dans le résultat.
- Il interprète les messages rapportés (comptes, codes courts, numéros de ligne) ; il ne demande ni les CSV, ni l'Excel, ni `anomalies.csv`.
- Si un message contient malgré tout des noms, il ne les reprend pas et rappelle de les masquer.
