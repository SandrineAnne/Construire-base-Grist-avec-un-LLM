/* « Clients ». Qui l'ouvre, et quand ? La personne qui rappelle un client, ou qui en inscrit un nouveau. Pas d'image : la liste suffit. */
(function () {
  const de = (x, o) => o.B.Commandes.filter(c => c.Client === x.id);
  ECRAN({
    nom: 'Clients', pour: '👀 Tout l’atelier', role: 'Retrouver un client et ses commandes.', chercher: 'Un client', exemple: o => o.B.Clients.some(x => x.Exemple),
    tables: { Clients: 'Nom Telephone Remarque Exemple', Commandes: 'Client Piece Etape' }, phrase: o => o.pl(o.B.Clients.length, 'client', 'clients'),
    sections: [{
      table: 'Clients', ajouter: 'Ajouter un client', dit: 'Client ajouté.', grille: true, vide: 'Aucun client.', supprimer: (x, o) => !de(x, o).length, texte: x => x.Nom, trier: (a, b) => ECRAN.abc(a.Nom, b.Nom),
      carte: (x, o) => ({ titre: x.Nom, texte: o.pl(de(x, o).length, 'commande', 'commandes'), sous: x.Telephone || '' }),
      champs: [{ c: 'Nom', nom: 'Son nom', oblig: true, max: 80 }, { c: 'Telephone', nom: 'Téléphone', max: 20 }, { c: 'Remarque', nom: 'À savoir', type: 'long', max: 300 }],
    }],
  });
})();
