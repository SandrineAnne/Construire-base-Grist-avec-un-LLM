// SPDX-License-Identifier: EUPL-1.2
/* Visite guidée « ? Prise en main ». Les étapes visent des éléments toujours présents, sauf celles marquées facultatives. */
(function (racine) {
  'use strict';
  const I = racine.APP_IDENTITE || {};
  racine.PriseEnMain.init({
    appli: 'comparateur-grist-excel', nom: 'Comparateur Grist et Excel', version: racine.APP_VERSION,
    bouton: '#barre', referent: I.referent, suppleant: I.suppleant, lienDoc: I.lienDoc, signalement: I.signalement,
    dateVersion: racine.APP_DATE_VERSION, peremptionMois: 12,
    confidentialite: 'Les deux fichiers sont lus dans votre navigateur et restent sur votre ordinateur : ils ne sont envoyés à aucun service.',
    accueil: {
      intro: 'Avant d’importer un classeur Excel dans une table Grist : l’outil compare les colonnes et les valeurs, repère les lignes déjà présentes et prépare un fichier propre à importer.',
      duree: '2 minutes',
      idees: [
        { titre: 'Vos fichiers ne sont pas modifiés', texte: 'L’outil prépare un nouveau classeur, avec la trace de chaque correction.' },
        { titre: 'Vous décidez', texte: 'Les rapprochements approximatifs ne sont jamais appliqués sans votre accord.' },
        { titre: 'Un réglage par métier', texte: 'Enregistrez la correspondance des colonnes et la clé : la prochaine fois, tout est prêt. Le réglage ne contient aucune donnée.' },
      ],
    },
    etapes: [
      { titre: 'Bienvenue', texte: '<p>Quatre étapes avant la comparaison : le document Grist, le classeur Excel, le réglage, la correspondance des colonnes. Flèches du clavier pour avancer, Échap pour quitter.</p>' },
      { cible: 'depot-grist', titre: 'Le document Grist', texte: '<p>Dans Grist, menu de partage du document, « Télécharger le document » : vous obtenez un fichier <b>.grist</b>. Déposez-le ici, puis choisissez la table où les lignes iront.</p>' },
      { cible: 'depot-excel', titre: 'Le classeur Excel', texte: '<p>Déposez le classeur, cochez les onglets à comparer et indiquez la ligne des titres si ce n’est pas la première.</p>' },
      { cible: 'reglage', titre: 'Le réglage', texte: '<p>« Générique » rapproche les colonnes par leur titre. Un réglage métier ajoute ses contrôles. Vous pouvez enregistrer le vôtre et le recharger la fois suivante.</p>' },
      { cible: 'colonnes', titre: 'La correspondance des colonnes', facultatif: true, texte: '<p>Vérifiez chaque ligne : la colonne Grist proposée, ou « ne pas importer ». Cochez ensuite les colonnes qui identifient une ligne (la clé) : l’outil saura dire ce qui est déjà dans Grist.</p>' },
      { cible: 'lancer', titre: 'Lancer', texte: '<p>Les résultats s’affichent en onglets : synthèse, colonnes, valeurs, lignes, contrôles, puis « Corriger et exporter ».</p>' },
      { cible: 'aide', titre: 'Besoin d’aide ?', texte: '<p>Ce bouton relance la visite et ouvre le guide complet, imprimable.</p>' },
    ],
    guide: [
      { titre: 'L’essentiel', intro: 'Une page pour tout comprendre.', html: '<ol><li>Télécharger le document depuis Grist (.grist) et déposer le classeur Excel.</li><li>Choisir la table, les onglets, le réglage.</li><li>Vérifier la correspondance des colonnes et choisir la clé.</li><li>Lancer, lire la synthèse puis les onglets.</li><li>Dans « Corriger et exporter » : retenir les valeurs, appliquer, vérifier, télécharger le fichier à importer.</li><li>Dans Grist : créer d’abord les valeurs listées dans A_traiter_dans_Grist, puis importer la feuille Import_… dans la table existante.</li></ol>' },
      { titre: 'Ce qui est contrôlé', intro: 'Les familles de constats.', html: '<ul><li><b>Colonnes</b> : reliées, non reliées (données perdues), calculées dans Grist, séries numérotées.</li><li><b>Valeurs</b> : listes de choix et tables liées (exact, à la casse près, approximatif) ; dates, nombres, cases à cocher.</li><li><b>Lignes</b> : doublons, déjà présentes dans Grist, écarts colonne par colonne.</li><li><b>Contrôles du réglage</b> : champs obligatoires, valeurs périmées, séries, couples.</li></ul>' },
      { titre: 'Questions fréquentes', intro: 'Les cas qui reviennent.', html: '<details><summary>Où trouver le fichier .grist ?</summary><p>Dans Grist, ouvrez le document, menu de partage, « Télécharger le document ». Un export Excel ou CSV ne convient pas : il ne contient ni les types de colonnes ni les tables liées.</p></details><details><summary>Une colonne renommée n’est pas reconnue</summary><p>Choisissez sa colonne Grist dans la liste de l’étape 4, puis enregistrez le réglage pour la prochaine fois.</p></details><details><summary>Que veut dire « non vérifiable » ?</summary><p>La table liée est vide dans le fichier .grist : téléchargez le document en service, avec ses données.</p></details><details><summary>Mon classeur est protégé</summary><p>Retirez la protection dans Excel, enregistrez, puis redéposez-le.</p></details>' },
    ],
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);
