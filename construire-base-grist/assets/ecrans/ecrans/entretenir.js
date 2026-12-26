/* « Entretenir la base » : présente dans TOUTES les bases. Ce qui cloche, ce qui est à refaire, la mise à jour des écrans.
   Tables : Controles_base (remplie de formules, voir LISEZMOI.md) et Entretien. */
(function () {
  const A = { 'En retard': 0, 'Première fois': 1, 'Bientôt': 2, 'À jour': 3, 'À la demande': 4 };
  ECRAN({
    nom: 'Entretenir la base', pour: '🔒 Réservé au service', role: 'Voir ce qui cloche, faire les gestes du mois, mettre à jour les écrans.',
    tables: { Controles_base: 'Cle Controle Que_faire Nombre Detail Etat', Entretien: 'Geste Pourquoi Comment Tous_les Fonction Suppleant Fait_le Prochaine_fois Etat', Equipe: 'Fonction Ne_sert_plus' }, calculees: ['Nombre', 'Detail', 'Etat', 'Prochaine_fois'],
    phrase: o => { const m = o.B.Controles_base.filter(x => x.Etat === 'À corriger').length, s = o.B.Controles_base.filter(x => x.Etat === 'À suivre').length; return m ? o.pl(m, 'point', 'points') + ' à corriger' : 'La base est saine' + (s ? ', ' + o.pl(s, 'point', 'points') + ' à suivre' : ''); },
    sous: o => `${o.pl(o.B.Controles_base.length, 'contrôle se refait tout seul', 'contrôles se refont tout seuls')}, à chaque changement.`,
    sections: [{
      table: 'Controles_base', titre: 'À regarder', toutes: 'Tous', defaut: 'À traiter', grille: true, vide: 'Aucun contrôle dans cette base.', calme: 'Rien à corriger, rien à suivre.', filtres: [{ nom: 'À traiter', si: x => x.Etat !== 'Tout va bien' }, { nom: 'Tout va bien', si: x => x.Etat === 'Tout va bien' }], trier: (a, b) => (a.Etat === 'À corriger' ? 0 : 1) - (b.Etat === 'À corriger' ? 0 : 1) || a.id - b.id,
      carte: x => ({ titre: x.Controle, texte: x.Detail, sous: x.Etat === 'Tout va bien' ? '' : x.Que_faire, puces: [[x.Etat, x.Etat === 'À corriger' ? 'r' : x.Etat === 'À suivre' ? 'j' : 'v']] }),
    }, {
      table: 'Entretien', titre: 'Les gestes d’entretien', ajouter: 'Ajouter un geste', dit: 'Geste ajouté.', toutes: 'Tous', grille: true, trier: (a, b) => (A[a.Etat] ?? 9) - (A[b.Etat] ?? 9) || a.id - b.id, filtres: [{ nom: 'À faire', si: x => ['En retard', 'Première fois', 'Bientôt'].includes(x.Etat) }],
      carte: (x, o) => ({ titre: x.Geste, texte: x.Comment, sous: [x.Fonction ? o.nom('Equipe', x.Fonction, 'Fonction') : 'à confier', x.Fait_le && 'fait le ' + o.dit(x.Fait_le)].filter(Boolean).join(', '), puces: [x.Etat === 'En retard' ? [x.Etat, 'r'] : x.Etat === 'À jour' ? [x.Etat, 'v'] : x.Etat && [x.Etat, 'j']], jauge: x.Fait_le && x.Tous_les && (p => ({ part: Math.max(0, p), ton: p <= 0 ? 'r' : p < .2 ? 'j' : 'v', dit: p > 0 ? 'À refaire ' + o.dans(x.Fait_le + x.Tous_les * o.J) : 'À refaire maintenant' }))(1 - (o.auj() - x.Fait_le) / (x.Tous_les * o.J)) }),
      gestes: [{ nom: 'Fait aujourd’hui', si: x => !!x.Tous_les, faire: (x, o) => [['UpdateRecord', 'Entretien', x.id, { Fait_le: o.auj() }]], dit: 'Geste noté.' }],
      champs: [{ c: 'Geste', nom: 'Le geste', oblig: true, max: 90 }, { c: 'Comment', nom: 'Comment le faire', type: 'long', max: 400 }, { c: 'Pourquoi', nom: 'Pourquoi le faire', type: 'long', max: 300 }, { c: 'Tous_les', nom: 'Le refaire tous les … jours', type: 'nombre', maxi: 730, aide: 'Vide ou zéro : seulement quand le besoin se présente.' }, { c: 'Fonction', nom: 'Qui s’en charge', type: 'choix', ref: true, aucun: 'Personne', choix: (o, x) => o.enService('Equipe', x.Fonction).map(e => [e.id, e.Fonction]) }, { c: 'Suppleant', nom: 'Qui le remplace', type: 'choix', ref: true, aucun: 'Personne', choix: (o, x) => o.enService('Equipe', x.Suppleant).map(e => [e.id, e.Fonction]) }],
      verifier: v => (v.Fonction && v.Fonction === v.Suppleant ? 'Le suppléant est une autre fonction : sinon, personne ne remplace.' : ''),
    }],
  });
  /* La mise à jour des écrans en un clic : l'adresse vient de reglages.json, l'assembleur l'écrit ici. Sans adresse, le bloc n'apparaît pas. */
  if ('__ADRESSE__') { const b = document.createElement('section'); b.className = 'bloc-maj'; b.id = 'ecrans'; document.querySelector('main').after(b); MAJ({ boite: b, adresse: '__ADRESSE__', version: '__VERSION__', esc: t => String(t == null ? '' : t).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])), mot: t => { const m = document.querySelector('#mot'); m.textContent = t; setTimeout(() => { m.textContent = ''; }, 9000); } }); }
})();
