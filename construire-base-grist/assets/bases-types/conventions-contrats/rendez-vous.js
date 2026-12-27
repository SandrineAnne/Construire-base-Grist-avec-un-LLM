/* « Rendez-vous de suivi ». Qui l'ouvre, et quand ? La personne qui fait vivre les conventions, chaque semaine : quel comité, quel bilan, quel paiement arrive ?
   Image choisie : les mois, passés et à venir. Un rendez-vous oublié reste rouge. */
(function () {
  const M = ECRAN.mois.suite(-2, 10), fait = x => x.Statut === 'Fait', oublie = (x, o) => !fait(x) && x.Le < o.auj(), ton = (x, o) => (fait(x) ? 'v' : oublie(x, o) ? 'r' : x.Le - o.auj() <= 30 * o.J ? 'j' : 'b'), quoi = (x, o) => o.nom('Conventions', x.Convention, 'Objet') || 'Convention à préciser';
  ECRAN({
    nom: 'Rendez-vous de suivi', pour: '🔒 Réservé au service', role: 'Ne pas laisser dormir une convention : comités, bilans, paiements.', chercher: 'Une convention, un partenaire', exemple: o => o.B.RendezVous.some(x => x.Exemple),
    tables: { RendezVous: 'Convention Nature Le Statut Suite Exemple', Conventions: 'Objet Partenaire', Partenaires: 'Nom' },
    phrase: o => { const r = o.B.RendezVous.filter(x => oublie(x, o)).length, b = o.B.RendezVous.filter(x => !fait(x) && x.Le >= o.auj() && x.Le - o.auj() <= 30 * o.J).length; return r || b ? [r && o.pl(r, 'rendez-vous oublié', 'rendez-vous oubliés'), b && b + ' dans les 30 jours'].filter(Boolean).join(', ') : 'Aucun rendez-vous proche'; },
    haut: o => o.colonnes(0, ECRAN.mois.colonnes(M, o.B.RendezVous, x => x.Le, x => o.rond(0, x, ton(x, o), x.Nature + ', ' + quoi(x, o) + ', ' + o.dit(x.Le)))) + o.legende([['r', 'oublié'], ['j', 'dans les 30 jours'], ['b', 'plus tard'], ['v', 'fait']], 'Un point, un rendez-vous.'),
    sections: [{
      table: 'RendezVous', ajouter: 'Prévoir un rendez-vous', dit: 'Rendez-vous prévu.', toutes: 'Tous', defaut: 'À faire', grille: true, vide: 'Aucun rendez-vous. Prévoir le premier.', calme: 'Aucun rendez-vous à venir.', supprimer: true, texte: (x, o) => [x.Nature, quoi(x, o), o.nom('Partenaires', (o.par('Conventions', x.Convention) || {}).Partenaire, 'Nom')].join(' '),
      filtres: [{ nom: 'À faire', si: x => !fait(x) }, { nom: 'Fait', dit: 'Faits', si: fait }, ...ECRAN.mois.filtres(M, x => x.Le)], trier: (a, b) => fait(a) - fait(b) || (fait(a) ? b.Le - a.Le : a.Le - b.Le), nouveau: o => ({ Le: o.auj() + 30 * o.J, Statut: 'À faire' }), fixes: { Statut: 'À faire' },
      carte: (x, o) => ({ titre: (x.Nature || 'Rendez-vous') + ' : ' + ECRAN.bas(quoi(x, o)), puces: [[fait(x) ? 'Fait' : oublie(x, o) ? 'Oublié' : 'À faire', ton(x, o)]], texte: x.Suite, sous: (o.nom('Partenaires', (o.par('Conventions', x.Convention) || {}).Partenaire, 'Nom') || '') + (x.Le ? ', le ' + o.dit(x.Le) + (fait(x) ? '' : ', ' + o.dans(x.Le)) : ''), ton: fait(x) ? 'pale' : '' }),
      gestes: [{ nom: 'C’est fait', plein: true, si: x => !fait(x), faire: x => [['UpdateRecord', 'RendezVous', x.id, { Statut: 'Fait' }]], dit: 'Noté. Ouvrir la fiche pour écrire ce qui a été décidé.' }, { nom: 'Prévoir le suivant', si: fait, ouvre: (x, o) => [0, { Convention: x.Convention, Nature: x.Nature, Le: o.auj() + 365 * o.J }] }],
      champs: [{ c: 'Convention', nom: 'Pour quelle convention ?', type: 'liste', oblig: true, choix: o => o.B.Conventions.map(c => [c.id, c.Objet]) }, { c: 'Nature', nom: 'Pour quoi faire ?', type: 'choix', oblig: true, choix: () => ['Comité de suivi', 'Bilan', 'Paiement'] }, { c: 'Le', nom: 'Quand ?', type: 'date', oblig: true }, { c: 'Suite', nom: 'À préparer, ou ce qui a été décidé', type: 'long', max: 400 }],
      verifier: (v, x, o) => (o.B.RendezVous.some(y => (!x || y.id !== x.id) && y.Convention === v.Convention && y.Nature === v.Nature && y.Le === v.Le) ? 'Ce rendez-vous est déjà prévu ce jour-là.' : ''),
    }],
  });
})();
