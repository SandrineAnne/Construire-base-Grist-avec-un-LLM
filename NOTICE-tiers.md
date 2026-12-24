# Composants et services tiers

La skill elle-même est sous EUPL 1.2 (voir `LICENSE`). Les widgets n'embarquent aucune bibliothèque tierce ; certains en chargent, et les deux outils du navigateur (`assets/outils-navigateur/`) en embarquent, sous leurs propres licences :

| Composant | Utilisé par | Licence | Remarques |
|---|---|---|---|
| pdf.js (`pdfjs-dist` 6.5.438, version legacy) | widget `analyseur-pdf.html` | Apache 2.0 | Chargé depuis cdn.jsdelivr.net ; peut être hébergé en interne |
| Leaflet 1.9.4 | widget `carte-etiquettes.html` | BSD 2 clauses | Chargé depuis cdnjs.cloudflare.com ; peut être hébergé en interne |
| `grist-plugin-api.js` | tous les widgets | Apache 2.0 (grist-core) | Fourni par l'instance Grist, non inclus |
| Plan IGN (Géoplateforme, `data.geopf.fr`) | widget `carte-etiquettes.html` | Conditions de réutilisation de l'IGN | Vérifier les conditions et la mention de source sur le site de l'IGN avant publication d'une carte |
| Tuiles OpenStreetMap (`tile.openstreetmap.org`) | widget `carte-etiquettes.html` | Données ODbL ; politique d'usage des tuiles de l'OSMF | Mention obligatoire « © les contributeurs d'OpenStreetMap » ; usage modéré, non adapté à un trafic important |
| SheetJS Community Edition 0.20.3 | `comparateur-grist-excel.html` | Apache 2.0 | Embarqué (lecture et écriture des classeurs) ; empreinte vérifiée à l'assemblage |
| sql.js 1.12.0 (SQLite compilé en WebAssembly) | `comparateur-grist-excel.html` | MIT (SQLite : domaine public) | Embarqué (lecture du document .grist) ; empreinte vérifiée à l'assemblage |
| JSZip 3.10.2 | `atelier-excel.html` | MIT ou GPLv3 au choix (utilisé sous MIT) | Embarqué (lecture et réécriture du classeur) ; empreinte vérifiée à l'assemblage |
| grist-static 0.1.6 (Grist Labs), avec Pyodide 0.28 (Python en WebAssembly), sql.js, jQuery, jQuery UI, Plotly, Ace et des modules Python | page d'essai (`essayer/moteur/`), hors de la skill | Apache 2.0 ; Pyodide : MPL 2.0 ; Python : PSF ; sql.js, jQuery, jQuery UI, Plotly : MIT ; Ace : BSD 3 clauses ; modules Python : licence dans chaque fichier `.whl` | Repris sans modification du paquet publié sur npm ; empreinte vérifiée par `essayer/installer_moteur.py` ; texte de la licence dans `essayer/moteur/LICENSE.txt` |
| openpyxl | scripts de lecture Excel | MIT | Installé sur le poste (`requirements.txt`) |
| Playwright | `tester_widget.py` (tests uniquement) | Apache 2.0 | Facultatif |

Les données d'exemple (`assets/exemples/`) sont entièrement fictives.
