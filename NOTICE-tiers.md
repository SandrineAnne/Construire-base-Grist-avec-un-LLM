# Composants et services tiers

La skill elle-même est sous EUPL 1.2 (voir `LICENSE`). Elle n'embarque aucune bibliothèque tierce ; certains widgets et outils en chargent ou en utilisent, sous leurs propres licences :

| Composant | Utilisé par | Licence | Remarques |
|---|---|---|---|
| pdf.js (`pdfjs-dist` 6.5.438, version legacy) | widget `analyseur-pdf.html` | Apache 2.0 | Chargé depuis cdn.jsdelivr.net ; peut être hébergé en interne |
| Leaflet 1.9.4 | widget `carte-etiquettes.html` | BSD 2 clauses | Chargé depuis cdnjs.cloudflare.com ; peut être hébergé en interne |
| `grist-plugin-api.js` | tous les widgets | Apache 2.0 (grist-core) | Fourni par l'instance Grist, non inclus |
| Plan IGN (Géoplateforme, `data.geopf.fr`) | widget `carte-etiquettes.html` | Conditions de réutilisation de l'IGN | Vérifier les conditions et la mention de source sur le site de l'IGN avant publication d'une carte |
| Tuiles OpenStreetMap (`tile.openstreetmap.org`) | widget `carte-etiquettes.html` | Données ODbL ; politique d'usage des tuiles de l'OSMF | Mention obligatoire « © les contributeurs d'OpenStreetMap » ; usage modéré, non adapté à un trafic important |
| openpyxl | scripts de lecture Excel | MIT | Installé sur le poste (`requirements.txt`) |
| Playwright | `tester_widget.py` (tests uniquement) | Apache 2.0 | Facultatif |

Les données d'exemple (`assets/exemples/`) sont entièrement fictives.
