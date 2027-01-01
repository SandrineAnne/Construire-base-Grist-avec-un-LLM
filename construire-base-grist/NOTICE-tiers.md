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
| JSZip 3.10.2 | `atelier-excel.html` | MIT ou GPLv3 au choix (utilisé sous MIT) | Embarqué (lecture et réécriture du classeur) ; empreinte vérifiée à l'assemblage |
| openpyxl | scripts de lecture Excel | MIT | Installé sur le poste (`requirements.txt`) |
| Playwright | `tester_widget.py`, `banc_widget.py`, `tester_outil_reprise.py` (tests uniquement) | Apache 2.0 | Facultatif |
| sql.js 1.12.0 (SQLite compilé en WebAssembly) | outil local de reprise assemblé par `assembler_outil_reprise.py`, `outils-navigateur/comparateur-grist-excel.html` | MIT (SQLite : domaine public) | Téléchargé par l'assistant (`npm install sql.js@1.12.0`) et embarqué dans le fichier HTML remis à l'agent ; joindre la licence MIT si l'outil est diffusé hors de l'organisation |
| terser 5, clean-css 5 | `compacter_widget.js` | BSD 2 clauses, MIT | Côté assistant seulement, non embarqués |
| Coordonnées des mairies du département 45 (exemple) (`assets/reprise/communes-45-coordonnees-mairie.csv`) | outil de reprise (carte) | Licence Ouverte (data.gouv.fr, « Liste des communes de France 2026 ») | Citer la source dans les documents qui les reprennent |

Les données d'exemple (`assets/exemples/`) sont entièrement fictives.

## Police Atkinson Hyperlegible Next
Embarquée, réduite aux caractères du français, dans `assets/bases-types/planning-annualise/habit.css`. Dessinée par le Braille Institute pour les personnes malvoyantes. Licence SIL OFL 1.1 :

```
Copyright 2020-2024 The Atkinson Hyperlegible Next Project Authors (https://github.com/googlefonts/atkinson-hyperlegible-next)

This Font Software is licensed under the SIL Open Font License, Version 1.1.
This license is copied below, and is also available with a FAQ at:
https://openfontlicense.org


-----------------------------------------------------------
SIL OPEN FONT LICENSE Version 1.1 - 26 February 2007
-----------------------------------------------------------

PREAMBLE
The goals of the Open Font License (OFL) are to stimulate worldwide
development of collaborative font projects, to support the font creation
efforts of academic and linguistic communities, and to provide a free and
open framework in which fonts may be shared and improved in partnership
with others.

The OFL allows the licensed fonts to be used, studied, modified and
redistributed freely as long as they are not sold by themselves. The
fonts, including any derivative works, can be bundled, embedded, 
redistributed and/or sold with any software provided that any reserved
names are not used by derivative works. The fonts and derivatives,
however, cannot be released under any other type of license. The
requirement for fonts to remain under this license does not apply
to any document created using the fonts or their derivatives.

DEFINITIONS
"Font Software" refers to the set of files released by the Copyright
Holder(s) under this license and clearly marked as such. This may
include source files, build scripts and documentation.

"Reserved Font Name" refers to any names specified as such after the
copyright statement(s).

"Original Version" refers to the collection of Font Software components as
distributed by the Copyright Holder(s).

"Modified Version" refers to any derivative made by adding to, deleting,
or substituting -- in part or in whole -- any of the components of the
Original Version, by changing formats or by porting the Font Software to a
new environment.

"Author" refers to any designer, engineer, programmer, technical
writer or other person who contributed to the Font Software.

PERMISSION & CONDITIONS
Permission is hereby granted, free of charge, to any person obtaining
a copy of the Font Software, to use, study, copy, merge, embed, modify,
redistribute, and sell modified and unmodified copies of the Font
Software, subject to the following conditions:

1) Neither the Font Software nor any of its individual components,
in Original or Modified Versions, may be sold by itself.

2) Original or Modified Versions of the Font Software may be bundled,
redistributed and/or sold with any software, provided that each copy
contains the above copyright notice and this license. These can be
included either as stand-alone text files, human-readable headers or
in the appropriate machine-readable metadata fields within text or
binary files as long as those fields can be easily viewed by the user.

3) No Modified Version of the Font Software may use the Reserved Font
Name(s) unless explicit written permission is granted by the corresponding
Copyright Holder. This restriction only applies to the primary font name as
presented to the users.

4) The name(s) of the Copyright Holder(s) or the Author(s) of the Font
Software shall not be used to promote, endorse or advertise any
Modified Version, except to acknowledge the contribution(s) of the
Copyright Holder(s) and the Author(s) or with their explicit written
permission.

5) The Font Software, modified or unmodified, in part or in whole,
must be distributed entirely under this license, and must not be
distributed under any other license. The requirement for fonts to
remain under this license does not apply to any document created
using the Font Software.

TERMINATION
This license becomes null and void if any of the above conditions are
not met.

DISCLAIMER
THE FONT SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO ANY WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT
OF COPYRIGHT, PATENT, TRADEMARK, OR OTHER RIGHT. IN NO EVENT SHALL THE
COPYRIGHT HOLDER BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY,
INCLUDING ANY GENERAL, SPECIAL, INDIRECT, INCIDENTAL, OR CONSEQUENTIAL
DAMAGES, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
FROM, OUT OF THE USE OR INABILITY TO USE THE FONT SOFTWARE OR FROM
OTHER DEALINGS IN THE FONT SOFTWARE.
```
