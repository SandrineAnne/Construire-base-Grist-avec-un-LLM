/* « Versements ». Qui l'ouvre, et quand ? La personne qui tient les comptes, une fois par semaine : qu'est-ce qui est à payer ?
   Image choisie : douze mois, un point par versement, sa taille est la somme. Un clic sur un mois montre ses versements. */
(function () {
  const acompte = x => x.Situation === 'En cours' && !(x.Verse > 0), solde = x => x.Situation === 'Solde à verser', payer = x => acompte(x) || solde(x), combien = x => (solde(x) ? x.Reste_a_verser : Math.round((x.Montant_accorde || 0) / 2)) || 0;
  const qui = (x, o) => (x ? (o.nom('Organismes', x.Organisme, 'Nom') || 'Organisme à préciser') + ' : ' + String(x.Objet || 'projet à préciser').replace(/^./, c => c.toLowerCase()) : 'Dossier effacé'), mois = s => (s ? new Date(s * 1000).toISOString().slice(0, 7) : '');
  const M = Array.from({ length: 12 }, (_, i) => { const d = new Date(); return new Date(Date.UTC(d.getFullYear(), d.getMonth() - 11 + i, 1)).toISOString().slice(0, 7); }), dire = (m, f) => new Date(m + '-01T00:00:00Z').toLocaleDateString('fr-FR', { month: f, ...(f === 'long' ? { year: 'numeric' } : {}), timeZone: 'UTC' });
  ECRAN({
    nom: 'Versements', pour: '🔒 Réservé au service', role: 'Savoir quoi payer, et noter ce qui est payé.', chercher: 'Un organisme, un projet', exemple: o => o.B.Dossiers.some(x => x.Exemple),
    tables: { Dossiers: 'Numero Organisme Objet Montant_accorde Verse Reste_a_verser Situation Commission_le Exemple', Versements: 'Dossier Le Nature Montant', Organismes: 'Nom' }, calculees: ['Numero', 'Montant_accorde', 'Verse', 'Reste_a_verser', 'Situation', 'Commission_le'],
    phrase: o => { const L = o.B.Dossiers.filter(payer); return L.length ? o.pl(L.length, 'versement à faire', 'versements à faire') + ', ' + o.eur(L.reduce((s, x) => s + combien(x), 0)) : 'Tout est payé'; },
    sous: () => 'Le paiement se fait dans le logiciel financier. Ici, on en garde la trace.',
    haut: o => '<h2 class="titre-h">Payé ces douze derniers mois</h2>' + o.colonnes(1, M.map(m => { const L = o.B.Versements.filter(x => mois(x.Le) === m); return { nom: dire(m, 'short'), filtre: L.length ? m : '', n: L.length, points: L.map(x => o.rond(1, x, x.Nature === 'Solde' ? 'v' : 'b', qui(o.par('Dossiers', x.Dossier), o) + ', ' + o.eur(x.Montant), Math.round(12 + Math.min(14, Math.sqrt(x.Montant || 0) / 14)))) }; })) + o.legende([['b', 'acompte'], ['v', 'solde']], 'Plus le point est gros, plus la somme est forte.'),
    sections: [{
      table: 'Dossiers', titre: 'À payer', garder: payer, grille: true, vide: 'Rien à payer. Un accord ou un bilan reçu arrive ici tout seul.', texte: (x, o) => qui(x, o) + ' ' + x.Numero, trier: (a, b) => a.Commission_le - b.Commission_le,
      carte: (x, o) => ({ titre: qui(x, o), puces: [solde(x) ? ['Solde', 'j'] : ['Acompte', 'b']], texte: o.eur(combien(x)) + (solde(x) ? ', le bilan est arrivé' : ', la moitié de l’aide'), sous: x.Numero + ', ' + o.eur(x.Montant_accorde) + ' accordés le ' + (o.dit(x.Commission_le) || '…') }),
      gestes: [{ nom: 'Noter le versement', plein: true, ouvre: (x, o) => [1, { Dossier: x.id, Le: o.auj(), Nature: solde(x) ? 'Solde' : 'Acompte', Montant: combien(x) }] }],
    }, {
      table: 'Versements', titre: 'Déjà payé', ajouter: 'Noter un versement', dit: 'Versement noté.', supprimer: true, grille: true, vide: 'Aucun versement noté.', texte: (x, o) => qui(o.par('Dossiers', x.Dossier), o) + ' ' + x.Nature, trier: (a, b) => b.Le - a.Le || b.id - a.id, groupe: x => (x.Le ? dire(mois(x.Le), 'long') : 'Sans date'), nouveau: o => ({ Le: o.auj() }),
      filtres: [{ nom: 'Acompte', dit: 'Acomptes', si: x => x.Nature === 'Acompte' }, { nom: 'Solde', dit: 'Soldes', si: x => x.Nature === 'Solde' }, ...M.map(m => ({ nom: m, dit: dire(m, 'long'), si: x => mois(x.Le) === m, cache: true }))],
      carte: (x, o) => ({ titre: qui(o.par('Dossiers', x.Dossier), o), puces: [[x.Nature || 'À préciser', x.Nature === 'Solde' ? 'v' : 'b']], sous: o.eur(x.Montant) + (x.Le ? ' le ' + o.dit(x.Le) : '') }),
      champs: [{ c: 'Dossier', nom: 'Pour quel dossier ?', type: 'liste', oblig: true, choix: (o, x) => o.B.Dossiers.filter(d => d.Reste_a_verser > 0 || d.id === x.Dossier).map(d => [d.id, d.Numero + ', ' + qui(d, o)]) }, { c: 'Nature', nom: 'Acompte ou solde ?', type: 'choix', oblig: true, choix: () => ['Acompte', 'Solde'] }, { c: 'Montant', nom: 'Montant payé, en euros', type: 'nombre', oblig: true, maxi: 1e8, demi: true }, { c: 'Le', nom: 'Payé le', type: 'date', oblig: true }],
      verifier: (v, x, o) => { const d = o.par('Dossiers', v.Dossier), reste = d ? (d.Reste_a_verser || 0) + (x && x.Dossier === v.Dossier ? x.Montant || 0 : 0) : 0; if (v.Montant > reste) return reste > 0 ? 'Il ne reste que ' + o.eur(reste) + ' à verser sur ce dossier.' : 'Il ne reste rien à verser sur ce dossier.'; return v.Nature === 'Solde' && v.Montant < reste ? 'Un solde paie tout ce qui reste, soit ' + o.eur(reste) + '. Sinon, choisir « Acompte ».' : ''; },
    }],
  });
})();
