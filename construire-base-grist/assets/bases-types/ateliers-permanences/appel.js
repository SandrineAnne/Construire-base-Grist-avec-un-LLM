/* « Faire l'appel ». Qui l'ouvre, et quand ? L'intervenant, à la fin de la séance, souvent sur une tablette : qui est venu ?
   Image choisie : les séances à pointer, un point par personne attendue. D'abord « Tous présents », puis on corrige les absents. */
(function () {
  const appeler = x => x.A_pointer === 'Oui', quoi = (x, o) => (o.nom('Themes', x.Theme, 'Nom') || 'Séance') + ', ' + (x.Commune || ''), de = (x, o) => o.B.Inscriptions.filter(i => i.Seance === x.id && appeler(i)), VENU = { 'Présent': 'v', Absent: 'r', 'Excusé': 'j' }, noter = p => (x => [['UpdateRecord', 'Inscriptions', x.id, { Pointage: p }]]);
  ECRAN({
    nom: 'Faire l’appel', pour: '🔒 Réservé aux intervenants', role: 'Dire qui est venu, une fois la séance finie.', chercher: 'Un nom, une commune', exemple: o => o.B.Inscriptions.some(x => x.Exemple),
    tables: { Inscriptions: 'Seance Inscrit Pointage Suite Participant Date A_pointer Exemple', Seances: 'Date Horaires Theme Commune Intervenant Statut Nb_inscrits Nb_presents', Themes: 'Nom' }, calculees: ['Participant', 'Date', 'A_pointer', 'Commune', 'Nb_inscrits', 'Nb_presents'],
    phrase: o => { const S = o.B.Seances.filter(x => de(x, o).length); return S.length ? o.pl(S.length, 'appel à faire', 'appels à faire') + ', ' + o.pl(o.B.Inscriptions.filter(appeler).length, 'personne', 'personnes') : 'Tous les appels sont faits'; },
    haut: o => { const S = o.B.Seances.filter(x => de(x, o).length).sort((a, b) => a.Date - b.Date).slice(0, 8); return S.length ? o.colonnes(1, S.map(x => ({ nom: o.dit(x.Date), filtre: '', n: de(x, o).length, points: de(x, o).map(i => o.rond(1, i, 'j', i.Participant + ', ' + quoi(x, o))) }))) : ''; },
    sections: [{
      table: 'Seances', titre: 'Par séance', garder: (x, o) => de(x, o).length > 0, grille: true, vide: 'Aucune séance à pointer. Elles arrivent ici le lendemain.', texte: (x, o) => quoi(x, o) + ' ' + x.Intervenant, trier: (a, b) => a.Date - b.Date,
      carte: (x, o) => ({ titre: quoi(x, o), texte: o.dit(x.Date) + (x.Horaires ? ', ' + x.Horaires : ''), sous: o.pl(de(x, o).length, 'personne à pointer', 'personnes à pointer') + (x.Intervenant ? ', ' + x.Intervenant : ''), nb: de(x, o).length }),
      gestes: [{ nom: 'Tous présents', plein: true, sur: (x, o) => o.pl(de(x, o).length, 'personne sera notée présente', 'personnes seront notées présentes') + '. Les absents se corrigent ensuite.', faire: (x, o) => [...de(x, o).map(i => ['UpdateRecord', 'Inscriptions', i.id, { Pointage: 'Présent' }]), ...(x.Statut === 'Planifié' ? [['UpdateRecord', 'Seances', x.id, { Statut: 'Réalisé' }]] : [])], dit: 'Tous présents. Corriger les absents, plus bas, dans « Pointés récemment ».' }],
    }, {
      table: 'Inscriptions', titre: 'Personne par personne', toutes: 'Toutes', defaut: 'À pointer', grille: true, vide: 'Aucune inscription.', calme: 'Tout le monde est pointé.', texte: (x, o) => x.Participant + ' ' + quoi(o.par('Seances', x.Seance) || {}, o), groupe: (x, o) => { const s = o.par('Seances', x.Seance); return s ? quoi(s, o) + ', le ' + o.dit(s.Date) : 'Séance à préciser'; }, trier: (a, b) => b.Date - a.Date || a.Seance - b.Seance || ECRAN.abc(a.Participant, b.Participant),
      filtres: [{ nom: 'À pointer', si: appeler }, { nom: 'Récent', dit: 'Pointés récemment', si: (x, o) => !!VENU[x.Pointage] && o.auj() - x.Date <= 21 * o.J }, { nom: 'Absent', dit: 'Absents', si: x => x.Pointage === 'Absent' }],
      carte: x => ({ titre: x.Participant || 'Personne à préciser', puces: [[appeler(x) ? 'À pointer' : x.Pointage || 'Inscrit', appeler(x) ? 'j' : VENU[x.Pointage] || 'b']] }),
      gestes: [{ nom: 'Présent', plein: true, si: x => x.Pointage !== 'Présent' && x.Pointage !== 'Inscrit' || appeler(x), faire: noter('Présent'), dit: 'Présent.' }, { nom: 'Absent', si: x => appeler(x) || x.Pointage === 'Présent', faire: noter('Absent'), dit: 'Absent.' }, { nom: 'Excusé', si: x => appeler(x) || x.Pointage === 'Absent', faire: noter('Excusé'), dit: 'Excusé.' }],
      champs: [{ c: 'Pointage', nom: 'Est-elle venue ?', type: 'choix', oblig: true, choix: () => [['Inscrit', 'Pas encore pointée'], ['Présent', 'Présente'], ['Absent', 'Absente'], ['Excusé', 'Excusée']] }, { c: 'Suite', nom: 'À savoir pour la prochaine fois', type: 'long', max: 300, aide: 'Jamais d’information de santé.' }],
    }],
  });
})();
