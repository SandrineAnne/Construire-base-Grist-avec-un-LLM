// SPDX-License-Identifier: EUPL-1.2
/* Réglages fournis avec l'outil. Un réglage ne contient que des noms de tables et de colonnes et des règles :
 * jamais de données. Il se choisit à l'écran, ou se charge depuis un fichier .json enregistré par l'outil.
 *
 * Champs reconnus (tous facultatifs) :
 *   nom, description          textes affichés
 *   table                     table Grist proposée par défaut
 *   onglets                   expression régulière : onglets Excel cochés d'office
 *   entete                    numéro de la ligne des titres dans Excel (1 par défaut)
 *   alias                     { "titre excel": "titre grist" } : titres différents qui désignent la même colonne
 *   colonnes                  { "titre excel": "identifiant de colonne Grist" ou "" pour ne pas importer }
 *   cle                       [titres ou identifiants Grist] : colonnes qui, ensemble, identifient une ligne
 *   separateurs               { "titre grist": "expression régulière" } : cellules à plusieurs valeurs
 *   comparerParNumero         [titres Grist] : pour comparer deux lignes, seul le numéro en tête compte (« 12 - … »)
 *   regles                    contrôles propres au métier, sur les colonnes Excel (titres) :
 *     { type: "obligatoire", colonnes: [...], libelle: "Ligne sans {colonne}" }
 *     { type: "perime", colonne, valeur (expression), date, libelle, conseil, exclure: true }
 *     { type: "serie", principal: "participant #", compagnon: "# presenteisme", max, libelle, sansChiffre,
 *       condition: { colonne, valeur } }   (# = le numéro de la série)
 *     { type: "couple", colonnes: [a, b], table, colonnesTable: [colA, colB], libelle }
 * Les titres sont comparés sans accents, sans casse ni ponctuation.
 */
(function (racine) {
  'use strict';
  racine.COMPARATEUR_PROFILS = [
    {
      id: 'ateliers',
      nom: 'Ateliers numériques (séances et participants)',
      description: 'Une ligne par séance : date, horaires, salle, commune, atelier, médiateur, volontaire, participants 1 à 10 et leur présence.',
      table: 'Ateliers_2',
      onglets: '^ateliers?[ _]|ateliers? (avt|avant)',
      alias: { 'volontaires': 'volontaire', 'mediateurs': 'mediateur' },
      cle: ['date', 'horaires', 'commune atelier'],
      separateurs: { 'volontaire': '\\s*[/;,+&]\\s*|\\s+et\\s+' },
      comparerParNumero: ['nom atelier'],
      regles: [
        { type: 'obligatoire', colonnes: ['salle', 'nom atelier', 'horaires', 'commune atelier', 'statut de l atelier'], libelle: 'Séance sans {colonne}' },
        { type: 'perime', colonne: 'statut de l atelier', valeur: '^planifie', date: 'date', libelle: 'Séance « Planifié » dans le passé', conseil: 'à clôturer (Réalisé ou Annulé) avant l’import', exclure: true },
        { type: 'serie', principal: 'participant #', compagnon: '# presenteisme', max: 10, libelle: 'participant', sansChiffre: true, condition: { colonne: 'statut de l atelier', valeur: '^realise' } },
        { type: 'couple', colonnes: ['salle', 'commune atelier'], table: 'Salles_Ateliers', colonnesTable: ['Nom_Salle', 'Commune_salle'], libelle: 'Salle × Commune' },
      ],
    },
  ];
})(typeof globalThis !== 'undefined' ? globalThis : this);
