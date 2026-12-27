/* Exemple : « Message du moment ». Qui l'ouvre, et quand ? La personne qui prévient les usagers d'une fermeture ou d'une nouveauté.
   Image choisie : ce que verra le destinataire. L'aperçu se met à jour pendant la frappe. */
(function () {
  const vue = (t, o) => `<div class="mot-c"><b>Information</b>${o.esc(t)}</div>`, ici = (x, o) => x.Montrer_jusqu_au >= o.auj();
  ECRAN({
    nom: 'Message du moment', pour: '👀 Visible par les usagers', role: 'Afficher un message en haut de la page des usagers, jusqu’à une date.', exemple: () => true,
    tables: { Annonces: 'Message Montrer_jusqu_au' },
    phrase: o => { const L = o.B.Annonces.filter(x => ici(x, o)).sort((a, b) => a.Montrer_jusqu_au - b.Montrer_jusqu_au); return L.length > 1 ? L.length + ' messages affichés' : L.length ? 'Un message affiché jusqu’au ' + o.dit(L[0].Montrer_jusqu_au, 1) : 'Aucun message en ce moment'; }, sous: () => 'Il disparaît tout seul à sa date.',
    haut: o => { const L = o.B.Annonces.filter(x => ici(x, o)); return `<div class="fen"><p class="fen-t" aria-hidden="true"><i></i><i></i><i></i><span>La page des usagers</span></p><div class="fen-c"><h2>Ce que voient les usagers</h2>${L.length ? L.map(x => vue(x.Message, o)).join('') : '<p class="sec">Aucun message en ce moment.</p>'}<p class="fen-r" aria-hidden="true">Une question ? Deux mots suffisent.</p></div></div>`; },
    sections: [{
      table: 'Annonces', titre: 'Les messages', ajouter: 'Écrire un message', dit: 'Message ajouté.', toutes: 'Tous', vide: 'Aucun message. Une fermeture, une nouveauté ? L’écrire ici.', supprimer: true, filtres: [{ nom: 'Affichés', si: ici }, { nom: 'Terminés', si: (x, o) => !ici(x, o) }],
      trier: (a, b) => b.Montrer_jusqu_au - a.Montrer_jusqu_au, nouveau: o => ({ Montrer_jusqu_au: o.auj() + 14 * o.J }), carte: (x, o) => ({ titre: x.Message, ton: ici(x, o) ? '' : 'pale', sous: (ici(x, o) ? 'Affiché jusqu’au ' : 'Terminé le ') + o.dit(x.Montrer_jusqu_au, 1), puces: [ici(x, o) && ['Affiché', 'v']] }),
      gestes: [{ nom: 'Arrêter de l’afficher', si: ici, faire: (x, o) => [['UpdateRecord', 'Annonces', x.id, { Montrer_jusqu_au: o.auj() - o.J }]], dit: 'Le message n’est plus affiché.' }],
      champs: [{ c: 'Message', nom: 'Le message', type: 'long', oblig: true, max: 240, exemple: 'L’accueil ferme à 16 h les 24 et 31 décembre.' }, { c: 'Montrer_jusqu_au', nom: 'L’afficher jusqu’au', type: 'date', oblig: true }], apercu: (v, o) => (v.Message ? vue(v.Message, o) : '<p class="sec">Le message s’affiche ici pendant la frappe.</p>'),
      verifier: (v, x, o) => (v.Montrer_jusqu_au < o.auj() ? 'Cette date est passée : le message ne s’afficherait pas.' : ''),
    }],
  });
})();
