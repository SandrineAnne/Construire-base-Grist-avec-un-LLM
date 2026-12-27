/* Exemple : « Ce qui change ». Qui l'ouvre, et quand ? La personne qui suit les règles, quand un texte paraît ; une autre, pour relire.
   Image choisie : une ligne avec « aujourd'hui ». À gauche ce qui s'applique, à droite ce qui vient. Rien ne vaut sans la signature d'une seconde personne. */
ECRAN({
  nom: 'Ce qui change', pour: '👀 Visible par toute l’équipe', chercher: 'Un mot, une règle', signe: { table: 'Equipe', colonne: 'Fonction' }, exemple: () => true,
  role: 'Annoncer une règle nouvelle. Une autre personne la relit avant qu’elle compte.',
  tables: { Changements: 'Date_d_effet Ce_qui_change En_bref Ecrit_par Relu_par Relu_le', Equipe: 'Fonction Ne_sert_plus' },
  phrase: o => { const L = o.B.Changements, n = L.filter(x => x.Date_d_effet > o.auj()).length, r = L.filter(x => !(x.Relu_par && x.Relu_le)).length; return o.pl(L.length, 'règle', 'règles') + ' : ' + [n && n + ' à venir', r ? r + ' à relire' : 'toutes relues'].filter(Boolean).join(', '); },
  haut: o => { const L = o.B.Changements.filter(x => x.Date_d_effet).sort((a, b) => a.Date_d_effet - b.Date_d_effet), s = x => ({ nom: o.dit(x.Date_d_effet), ton: x.Date_d_effet > o.auj() ? 'avenir' : '', liens: [['0:' + x.id, x.Ce_qui_change]] }); return L.length ? o.ligne([...L.filter(x => x.Date_d_effet <= o.auj()).slice(-2).map(s), { ici: 'Aujourd’hui' }, ...L.filter(x => x.Date_d_effet > o.auj()).slice(0, 3).map(s)]) : ''; },
  sections: [{
    table: 'Changements', ajouter: 'Annoncer une règle', dit: 'Règle ajoutée. Elle attend sa relecture.', toutes: 'Toutes', vide: 'Aucune règle. Annoncer la première.', filtres: [{ nom: 'À venir', si: (x, o) => x.Date_d_effet > o.auj() }, { nom: 'À relire', si: x => !(x.Relu_par && x.Relu_le) }], trier: (a, b) => b.Date_d_effet - a.Date_d_effet, supprimer: true,
    carte: (x, o) => { const [j, m, a] = o.dit(x.Date_d_effet, 1).split(' '); return { titre: x.Ce_qui_change, texte: x.En_bref, marge: `<b>${j}</b>${m || ''}<br>${a || ''}`, ton: x.Date_d_effet > o.auj() ? 'chaud' : '', sous: x.Relu_par && x.Relu_le ? `Relue le ${o.dit(x.Relu_le)}, ${o.nom('Equipe', x.Relu_par, 'Fonction')}` : '', puces: [!(x.Relu_par && x.Relu_le) && ['À relire', 'j']] }; },
    relecture: { auteur: 'Ecrit_par', par: 'Relu_par', le: 'Relu_le', champs: ['Date_d_effet', 'Ce_qui_change', 'En_bref'], dit: 'Relecture enregistrée.' },
    champs: [{ c: 'Date_d_effet', nom: 'Elle s’applique à partir du', type: 'date', oblig: true }, { c: 'Ce_qui_change', nom: 'Le titre, en dix mots', oblig: true, max: 140 }, { c: 'En_bref', nom: 'En bref : avant, après', type: 'long', oblig: true, max: 500 }],
    verifier: (v, x, o) => (o.B.Changements.some(y => (!x || y.id !== x.id) && o.simple(y.Ce_qui_change) === o.simple(v.Ce_qui_change)) ? 'Une règle porte déjà ce titre : ouvrir celle-là et la corriger.' : ''),
  }],
});
