/* « Commandes ». Qui l'ouvre, et quand ? Chaque matin, à l'atelier : que faut-il finir cette semaine ?
   Image choisie : une colonne par étape, un point par commande. */
(function () {
  const PAS = [['À tourner', 'j'], ['Au four', 'b'], ['Prête', 'v'], ['Remise', 'n']], TON = Object.fromEntries(PAS), suite = x => PAS[PAS.findIndex(p => p[0] === x.Etape) + 1];
  ECRAN({
    nom: 'Commandes', pour: '👀 Tout l’atelier', role: 'Voir ce qui est promis, et le faire avancer.', chercher: 'Une pièce, un client', exemple: o => o.B.Commandes.some(x => x.Exemple),
    tables: { Commandes: 'Piece Client Promise_le Prix Etape Situation Exemple', Clients: 'Nom' }, calculees: ['Situation'],
    phrase: o => { const n = o.B.Commandes.filter(x => x.Situation === 'En retard').length; return n ? o.pl(n, 'commande en retard', 'commandes en retard') : 'Toutes les promesses sont tenues'; },
    haut: o => o.colonnes(0, PAS.map(([p, t]) => { const L = o.B.Commandes.filter(x => x.Etape === p); return { nom: p, filtre: L.length ? p : '', n: L.length, points: L.map(x => o.rond(0, x, x.Situation === 'En retard' ? 'r' : t, x.Piece)) }; })) + o.legende([['r', 'en retard'], ['v', 'à remettre']]),
    sections: [{
      table: 'Commandes', ajouter: 'Prendre une commande', dit: 'Commande prise.', toutes: 'Toutes', defaut: 'En cours', grille: true, vide: 'Aucune commande.', supprimer: x => x.Etape === 'À tourner', texte: (x, o) => x.Piece + ' ' + o.nom('Clients', x.Client, 'Nom'),
      filtres: [{ nom: 'En cours', si: x => x.Etape !== 'Remise' }, ...PAS.map(([p]) => ({ nom: p, si: x => x.Etape === p, cache: true }))], trier: (a, b) => a.Promise_le - b.Promise_le, nouveau: o => ({ Etape: 'À tourner', Promise_le: o.auj() + 21 * o.J }), fixes: { Etape: 'À tourner' },
      carte: (x, o) => ({ titre: x.Piece, puces: [[x.Situation, x.Situation === 'En retard' ? 'r' : TON[x.Etape]]], texte: o.nom('Clients', x.Client, 'Nom') || 'Client à préciser', sous: 'Promise le ' + o.dit(x.Promise_le), ton: x.Etape === 'Remise' ? 'pale' : '' }),
      gestes: [{ nom: 'Étape suivante', plein: true, si: x => !!suite(x), faire: x => [['UpdateRecord', 'Commandes', x.id, { Etape: suite(x)[0] }]], dit: 'La commande a avancé.' }],
      champs: [{ c: 'Piece', nom: 'Quelle pièce ?', oblig: true, max: 80, exemple: 'Six bols bleus' }, { c: 'Client', nom: 'Pour qui ?', type: 'liste', oblig: true, choix: o => o.B.Clients.map(c => [c.id, c.Nom]) }, { c: 'Promise_le', nom: 'Promise pour le', type: 'date', oblig: true }, { c: 'Prix', nom: 'Prix, en euros', type: 'nombre', maxi: 99999 }],
    }],
  });
})();
