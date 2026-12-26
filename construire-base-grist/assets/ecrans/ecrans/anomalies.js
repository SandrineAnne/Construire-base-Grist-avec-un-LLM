/* Exemple : « Anomalies ». Qui l'ouvre, et quand ? L'agent qui signale, le jour même ; celle ou celui qui répare, ensuite.
   Image choisie : le chemin d'une anomalie, trois stations. Une personne lève l'anomalie, une autre le confirme. */
(function () {
  const PAS = ['Signalée', 'Confiée', 'Réparée'], TON = { Critique: 'r', Majeure: 'j', Mineure: 'n' };
  ECRAN({
    nom: 'Anomalies', pour: '🔒 Réservé au service', role: 'Signaler un problème, le confier, puis confirmer qu’il est réparé.', chercher: 'Un mot, un équipement', signe: { table: 'Equipe', colonne: 'Fonction' }, exemple: () => true,
    tables: { Anomalies: 'Description Equipement Gravite Statut Confiee_a Constatee_le Relu_par Relu_le', Equipements: 'Repere Site', Sites: 'Nom', Equipe: 'Fonction Ne_sert_plus' },
    phrase: o => { const n = o.B.Anomalies.filter(x => x.Statut !== 'Réparée'), c = n.filter(x => x.Gravite === 'Critique').length; return n.length ? o.pl(n.length, 'anomalie ouverte', 'anomalies ouvertes') + (c ? ', dont ' + o.pl(c, 'critique', 'critiques') : '') : 'Aucune anomalie ouverte'; },
    haut: o => o.parcours(0, PAS.map(p => { const L = o.B.Anomalies.filter(x => x.Statut === p); return { nom: p, filtre: p, n: L.length, points: L.map(x => o.rond(0, x, p === 'Réparée' ? 'v' : TON[x.Gravite], x.Description, x.Gravite === 'Critique' ? 22 : 14)) }; })) + o.legende([['r', 'critique'], ['j', 'majeure'], ['n', 'mineure'], ['v', 'réparée']]),
    sections: [{
      table: 'Anomalies', ajouter: 'Signaler une anomalie', dit: 'Anomalie signalée.', texte: (x, o) => [x.Description, o.nom('Equipements', x.Equipement, 'Repere')].join(' '), vide: 'Aucune anomalie. Tant mieux.',
      filtres: [...PAS.map(p => ({ nom: p, dit: p + 's', si: x => x.Statut === p })), { nom: 'À confirmer', si: x => x.Statut === 'Réparée' && !x.Relu_par }], trier: (a, b) => PAS.indexOf(a.Statut) - PAS.indexOf(b.Statut) || b.Constatee_le - a.Constatee_le, nouveau: o => ({ Constatee_le: o.auj(), Gravite: 'Majeure', Statut: 'Signalée' }), fixes: { Statut: 'Signalée' },
      carte: (x, o) => ({ titre: x.Description || 'Sans description', sous: [o.nom('Equipements', x.Equipement, 'Repere'), 'constatée le ' + (o.dit(x.Constatee_le) || '…'), x.Confiee_a && 'confiée à : ' + o.nom('Equipe', x.Confiee_a, 'Fonction')].filter(Boolean).join(', '), puces: [x.Gravite === 'Critique' ? ['Critique', 'r'] : x.Gravite === 'Majeure' && ['Majeure', 'j'], x.Statut === 'Réparée' && (x.Relu_par ? ['Confirmée', 'v'] : ['À confirmer', 'j'])], ton: x.Statut === 'Réparée' ? 'pale' : '' }),
      relecture: { par: 'Relu_par', le: 'Relu_le', champs: ['Statut'], si: x => x.Statut === 'Réparée', nom: () => 'Confirmer la réparation', dit: 'Réparation confirmée.' },
      gestes: [{ nom: 'C’est réparé', si: x => x.Statut !== 'Réparée', faire: x => [['UpdateRecord', 'Anomalies', x.id, { Statut: 'Réparée', Relu_par: 0, Relu_le: null }]], dit: 'Noté. Une autre personne confirme.' }],
      champs: [{ c: 'Description', nom: 'Que se passe-t-il ?', type: 'long', oblig: true, max: 300, sansNom: true, aide: 'Sans nom de personne.' }, { c: 'Equipement', nom: 'Sur quel équipement ?', type: 'choix', ref: true, oblig: true, choix: o => o.B.Equipements.map(e => [e.id, e.Repere + ', ' + o.nom('Sites', e.Site, 'Nom')]) }, { c: 'Gravite', nom: 'Est-ce grave ?', type: 'choix', oblig: true, choix: () => [['Critique', 'Critique : danger, ou service arrêté'], ['Majeure', 'Majeure : à réparer vite'], ['Mineure', 'Mineure : peut attendre']] }, { c: 'Constatee_le', nom: 'Constatée le', type: 'date', oblig: true }, { c: 'Confiee_a', nom: 'Confiée à', type: 'choix', ref: true, aucun: 'À décider', choix: (o, x) => o.enService('Equipe', x.Confiee_a).map(e => [e.id, e.Fonction]) }],
      verifier: (v, x, o, n) => { if (v.Constatee_le > o.auj()) return 'Cette date est à venir.'; if (v.Confiee_a && (!x || x.Statut === 'Signalée')) n.Statut = 'Confiée'; return ''; },
    }],
  });
})();
