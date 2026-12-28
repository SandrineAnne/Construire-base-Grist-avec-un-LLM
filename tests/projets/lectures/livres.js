/* « Lectures ». Qui l'ouvre, et quand ? Une seule personne, le soir : que lire ensuite, et à qui ai-je prêté ce livre ? */
(function () {
  const TON = { 'À lire': 'j', 'En cours': 'b', 'Lu': 'v' };
  ECRAN({
    nom: 'Lectures', pour: '👀 Une seule personne', role: 'Choisir la prochaine lecture, retrouver un livre prêté.', chercher: 'Un titre', exemple: o => o.B.Livres.some(x => x.Exemple),
    tables: { Livres: 'Titre Etat Prete_a Exemple' }, phrase: o => o.pl(o.B.Livres.filter(x => x.Etat === 'À lire').length, 'livre à lire', 'livres à lire'),
    sections: [{
      table: 'Livres', ajouter: 'Ajouter un livre', dit: 'Livre ajouté.', grille: true, vide: 'Aucun livre.', supprimer: () => true, texte: x => x.Titre, trier: (a, b) => ECRAN.abc(a.Titre, b.Titre), nouveau: () => ({ Etat: 'À lire' }),
      filtres: [...Object.keys(TON).map(n => ({ nom: n, si: x => x.Etat === n })), { nom: 'Prêtés', si: x => !!x.Prete_a }],
      carte: x => ({ titre: x.Titre, puces: [[x.Etat, TON[x.Etat]]], sous: x.Prete_a ? 'Prêté : ' + x.Prete_a : '' }),
      champs: [{ c: 'Titre', nom: 'Le titre', oblig: true, max: 120 }, { c: 'Etat', nom: 'Où en est la lecture ?', type: 'choix', oblig: true, choix: () => Object.keys(TON) }, { c: 'Prete_a', nom: 'Prêté à', max: 60 }],
    }],
  });
})();
