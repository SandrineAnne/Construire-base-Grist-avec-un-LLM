/* Exemple : « Équipe et réglages ». Qui l'ouvre, et quand ? La personne qui tient la base, quand l'équipe ou une règle interne change.
   Images choisies : un point par tâche en cours, sous chaque fonction ; et, pour chaque réglage, une phrase qui dit ce qu'il change, avec les dates du jour. */
(function () {
  const effet = (x, o) => ({ reponse: () => `Une anomalie signalée aujourd’hui : première réponse avant le ${o.dit(o.ouvres(x.Valeur))}.`, rappel: () => `Un contrôle prévu avant le ${o.dit(o.auj() + x.Valeur * o.J)} est annoncé dès aujourd’hui.` }[x.Cle] || (() => ''))(), enCours = (e, o) => o.B.Anomalies.filter(a => a.Confiee_a === e.id && a.Statut === 'Confiée').length;
  ECRAN({
    nom: 'Équipe et réglages', pour: '🔒 Réservé à l’équipe', role: 'Tenir la liste des fonctions, et les délais que toute la base suit.', exemple: () => true,
    tables: { Equipe: 'Fonction Ne_sert_plus', Reglages: 'Reglage Valeur Unite Cle', Anomalies: 'Confiee_a Statut' },
    phrase: o => `${o.pl(o.B.Equipe.filter(e => !e.Ne_sert_plus).length, 'fonction', 'fonctions')} en service, ${o.pl(o.B.Reglages.length, 'réglage', 'réglages')}`, sous: () => 'Une fonction, jamais un nom de personne : l’équipe change, la base reste.',
    sections: [{
      table: 'Equipe', titre: 'L’équipe', ajouter: 'Ajouter une fonction', dit: 'Fonction ajoutée.', toutes: 'Toutes', grille: true, filtres: [{ nom: 'En service', si: x => !x.Ne_sert_plus }, { nom: 'Ne servent plus', si: x => !!x.Ne_sert_plus }], trier: (a, b) => !!a.Ne_sert_plus - !!b.Ne_sert_plus || a.id - b.id,
      carte: (x, o) => { const n = enCours(x, o); return { titre: x.Fonction, ton: x.Ne_sert_plus ? 'pale' : '', puces: [x.Ne_sert_plus && ['Ne sert plus']], ...(n ? { nb: n, sous: o.pl(n, 'anomalie à réparer', 'anomalies à réparer') } : {}) }; },
      champs: [{ c: 'Fonction', nom: 'La fonction', oblig: true, max: 80, exemple: 'Maintenance, secteur nord', aide: 'Jamais un nom de personne.' }, { c: 'Ne_sert_plus', nom: 'Cette fonction ne sert plus', type: 'case', aide: 'Elle disparaît des listes, ses anciennes signatures restent.' }],
      verifier: (v, x, o) => (o.B.Equipe.some(y => (!x || y.id !== x.id) && o.simple(y.Fonction) === o.simple(v.Fonction)) ? 'Une fonction porte déjà ce nom.' : x && v.Ne_sert_plus && !x.Ne_sert_plus && enCours(x, o) ? `D’abord confier à une autre fonction : ${o.pl(enCours(x, o), 'anomalie', 'anomalies')}.` : ''),
    }, { table: 'Reglages', titre: 'Les délais', aide: 'Changer un nombre l’enregistre. La phrase dit tout de suite ce que ça change.', grille: true, trier: (a, b) => a.id - b.id, rapide: { c: 'Valeur', min: 1, max: 365, unite: x => x.Unite }, carte: (x, o) => ({ titre: x.Reglage, texte: effet(x, o) }) }],
  });
})();
