/* « Partenaires ». Qui l'ouvre, et quand ? Toute personne du service, quand un partenaire appelle : quelles conventions a-t-il signées ?
   Image choisie : une barre par partenaire, sa part dans ce que l'on paie chaque année. */
(function () {
  const de = (x, o) => o.B.Conventions.filter(c => c.Partenaire === x.id), vit = c => !['Terminée', 'S’arrête à sa date'].includes(c.Situation), somme = (x, o) => de(x, o).filter(vit).reduce((s, c) => s + (c.Montant_annuel || 0), 0), presse = (x, o) => de(x, o).filter(c => ['Échue', 'Préavis à décider'].includes(c.Situation));
  ECRAN({
    nom: 'Partenaires', pour: '🔒 Réservé au service', role: 'Retrouver un partenaire, et toutes ses conventions.', chercher: 'Un partenaire, une commune', exemple: o => o.B.Partenaires.some(x => x.Exemple),
    tables: { Partenaires: 'Nom Commune Exemple', Conventions: 'Objet Partenaire Fin Decider_avant Montant_annuel Situation' }, calculees: ['Decider_avant', 'Situation'],
    phrase: o => o.pl(o.B.Partenaires.length, 'partenaire', 'partenaires') + ', ' + o.eur(o.B.Partenaires.reduce((s, x) => s + somme(x, o), 0)) + ' par an',
    haut: o => { const L = o.B.Partenaires.filter(x => somme(x, o)).sort((a, b) => somme(b, o) - somme(a, o)).slice(0, 8), t = Math.max(1, ...L.map(x => somme(x, o))); return L.length ? '<h2 class="titre-h">Ce que l’on paie chaque année</h2>' + o.barres(0, L.map(x => ({ id: x.id, nom: x.Nom, parts: [{ part: somme(x, o) / t, ton: 'b' }], dit: o.eur(somme(x, o)) }))) : ''; },
    sections: [{
      table: 'Partenaires', ajouter: 'Ajouter un partenaire', dit: 'Partenaire ajouté.', toutes: 'Tous', grille: true, vide: 'Aucun partenaire. Ajouter le premier.', supprimer: (x, o) => !de(x, o).length, texte: (x, o) => [x.Nom, x.Commune, ...de(x, o).map(c => c.Objet)].join(' '), trier: (a, b) => ECRAN.abc(a.Nom, b.Nom),
      filtres: [{ nom: 'À décider', dit: 'Avec une décision à prendre', si: (x, o) => presse(x, o).length > 0 }],
      carte: (x, o) => ({ titre: x.Nom, puces: [presse(x, o).length && [o.pl(presse(x, o).length, 'décision à prendre', 'décisions à prendre'), 'j']], texte: de(x, o).filter(vit).map(c => c.Objet).join(', ') || 'Rien en cours', sous: x.Commune }),
      dessus: (x, o) => { const L = de(x, o).sort((a, b) => b.Fin - a.Fin); return L.length ? `<ul class="lignes">${L.map(c => `<li><b>${o.esc(c.Objet)}</b> ${o.pastille(c.Situation, { 'Échue': 'r', 'Préavis à décider': 'j', 'En vigueur': 'v' }[c.Situation])}<br><span class="sec">Finit le ${o.dit(c.Fin, 1) || '…'}${vit(c) && c.Decider_avant ? ', décider avant le ' + o.dit(c.Decider_avant, 1) : ''}${c.Montant_annuel ? ', ' + o.eur(c.Montant_annuel) + ' par an' : ''}</span></li>`).join('')}</ul>` : '<p class="sec">Aucune convention avec ce partenaire.</p>'; },
      champs: [{ c: 'Nom', nom: 'Le nom du partenaire', oblig: true, max: 120 }, { c: 'Commune', nom: 'Sa commune', max: 80 }],
      verifier: (v, x, o) => (o.B.Partenaires.some(y => (!x || y.id !== x.id) && o.simple(y.Nom) === o.simple(v.Nom)) ? 'Ce partenaire existe déjà.' : ''),
    }],
  });
})();
