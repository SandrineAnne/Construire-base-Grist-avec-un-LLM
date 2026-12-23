// SPDX-License-Identifier: EUPL-1.2
/* Configuration de l'outil : seuils et libellés. Rien n'est en dur dans les règles : chaque organisation peut ajuster ici.
 * RG-04, RG-05 : seuils de décision. Les textes sont écrits pour des personnes non informaticiennes. */
(function (racine) {
  'use strict';
  const DX = racine.DX || (racine.DX = {});

  // Seuils de l'outil : valables jusqu'au : 2030-12-31 (revoir les années plausibles et les limites de volume à cette date).
  const SEUILS = {
    majoriteType: 0.5,            // RG-04 : part de cellules d'un même type qui fait « le type de la colonne »
    remplissageMinimum: 0.85,     // RG-05 : une cellule vide n'est signalée que si la colonne est remplie à ce niveau
    ignorerManquants: false,      // RG-14 : true = les cellules vides ne sont pas signalées (lignes volontairement incomplètes)
    majoriteFormat: 0.6,          // part de cellules ayant le même format pour parler de « format différent »
    anneeMin: 1950,               // dates improbables en dessous (réglable à l'écran)
    anneeMax: 2100,               // dates improbables au-dessus
    maxCellulesParProbleme: 5000, // au-delà, la liste est tronquée à l'écran (jamais dans l'export)
    maxFormulesCirculaires: 40000,// au-delà, la recherche de références circulaires est sautée et signalée
    maxStylesAlerte: 10000,
    maxStylesCritique: 50000,
    maxLignesVidesFormatees: 5000,
  };

  const GRAVITES = {
    critique: { libelle: 'Critique', symbole: '▲', ordre: 0, aide: 'Excel risque de refuser d’ouvrir le fichier ou de le « réparer » en supprimant des éléments.' },
    important: { libelle: 'Important', symbole: '●', ordre: 1, aide: 'Les données ou les calculs peuvent être faux ou incohérents.' },
    mineur: { libelle: 'À surveiller', symbole: '○', ordre: 2, aide: 'Pas de risque immédiat, mais un fichier plus propre sans cela.' },
  };

  const CATEGORIES = [
    'Fichier et structure', 'Liens et noms', 'En-têtes de colonnes', 'Types de données', 'Formats de cellule',
    'Formules', 'Données manquantes et doublons',
  ];

  DX.config = { SEUILS, GRAVITES, CATEGORIES };
})(typeof globalThis !== 'undefined' ? globalThis : this);
