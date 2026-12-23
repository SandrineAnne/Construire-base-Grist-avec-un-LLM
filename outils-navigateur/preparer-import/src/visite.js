// SPDX-License-Identifier: EUPL-1.2
/* Visite guidée « ? Prise en main ». Les étapes visent des éléments toujours présents, sauf celles marquées facultatives. */
(function (racine) {
  'use strict';
  const I = racine.APP_IDENTITE || {};
  racine.PriseEnMain.init({
    appli: 'preparer-import-grist', nom: 'Préparer un import Grist', version: racine.APP_VERSION,
    bouton: '#barre', referent: I.referent, suppleant: I.suppleant, lienDoc: I.lienDoc, signalement: I.signalement,
    dateVersion: racine.APP_DATE_VERSION, peremptionMois: 12,
    confidentialite: 'La base et les données sont lues dans votre navigateur et restent sur votre ordinateur : elles ne sont envoyées à aucun service.',
    accueil: {
      intro: 'Remplir une base Grist neuve avec des tableurs existants : l’outil contrôle toutes les tables ensemble, propose les corrections et prépare un fichier par table.',
      duree: '2 minutes',
      idees: [
        { titre: 'Vos fichiers ne sont pas modifiés', texte: 'L’outil prépare de nouveaux fichiers, à importer vous-même dans Grist.' },
        { titre: 'Vous décidez', texte: 'Une ressemblance n’est qu’une proposition : rien n’est remplacé sans votre choix, sauf la casse, les accents et les espaces.' },
        { titre: 'Toutes les tables ensemble', texte: 'Une commune citée par un dossier est cherchée dans le fichier des communes, même si la base est encore vide.' },
      ],
    },
    etapes: [
      { titre: 'Bienvenue', texte: '<p>Quatre étapes : la base, les données, la table de chaque feuille, le contrôle. Flèches du clavier pour avancer, Échap pour quitter.</p>' },
      { cible: 'modele', titre: 'La base Grist', texte: '<p>Dans Grist, menu de partage du document, « Télécharger » : vous obtenez un fichier <b>.grist</b>. Elle peut être vide ou déjà remplie.</p>' },
      { cible: 'donnees', titre: 'Les données', texte: '<p>Déposez tous les fichiers en une fois. Un classeur Excel peut contenir plusieurs feuilles : une par table.</p>' },
      { cible: 'tables', titre: 'La table de chaque feuille', facultatif: true, texte: '<p>Vérifiez la table proposée et la ligne des titres. Une feuille sans rapport se met sur « ne pas utiliser ».</p>' },
      { cible: 'lancer', titre: 'Contrôler', texte: '<p>Le résultat dit ce qui a été corrigé, ce qui reste à décider et dans quel ordre importer. Choisissez les valeurs à retenir, puis téléchargez les fichiers prêts.</p>' },
      { cible: 'aide', titre: 'Besoin d’aide ?', texte: '<p>Ce bouton relance la visite et ouvre le guide complet, imprimable.</p>' },
    ],
    guide: [
      { titre: 'L’essentiel', intro: 'Une page pour tout comprendre.', html: '<ol><li>Télécharger la base depuis Grist (.grist).</li><li>Mettre chaque liste dans une feuille ou un CSV qui porte le nom de sa table ; première ligne : les noms des colonnes de la base.</li><li>Déposer la base et les données, vérifier les tables, contrôler.</li><li>Choisir les valeurs à retenir ; corriger le reste dans vos fichiers d’origine, puis les redéposer.</li><li>Télécharger les fichiers prêts et les importer dans Grist, dans l’ordre indiqué.</li><li>Supprimer ensuite ces fichiers : ils contiennent les données.</li></ol>' },
      { titre: 'Ce qui est contrôlé', intro: 'Corrigé seul, ou à décider.', html: '<ul><li><b>Corrigé seul</b> : espaces en trop, accents abîmés, dates et nombres remis au format de Grist, casse et accents des choix et des liens, lignes identiques retirées.</li><li><b>À décider</b> : date ou nombre illisible, valeur hors liste, lien vers une ligne qui n’existe pas, même nom porté par deux lignes, doublon de clé.</li><li><b>Signalé</b> : colonne inconnue de la base (elle ne sera pas importée), colonne calculée par une formule.</li></ul>' },
      { titre: 'Questions fréquentes', intro: 'Les cas qui reviennent.', html: '<details><summary>Une colonne est « inconnue »</summary><p>Son titre ne correspond à aucune colonne de la base. Renommez l’en-tête comme dans Grist, puis redéposez le fichier. La casse et les accents ne comptent pas.</p></details><details><summary>Ma base contient déjà des lignes</summary><p>Cet outil prépare un premier remplissage. Pour compléter une table qui contient déjà des données, utilisez le Comparateur Grist et Excel : il repère les lignes déjà présentes.</p></details><details><summary>Puis-je montrer le rapport à un assistant en ligne ?</summary><p>Oui pour « preparation.md », qui ne contient aucune valeur. Non pour « a_corriger.csv », « correspondances.csv » et les fichiers de tables, qui contiennent les données.</p></details>' },
    ],
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);
