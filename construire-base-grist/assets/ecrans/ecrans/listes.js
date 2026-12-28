/* « Listes et réglages ». Qui l'ouvre, et quand ? Un gestionnaire ou un responsable, quand une liste change : un nouveau type, une nouvelle salle, une nouvelle fonction.
   fabriquer_base.py écrit ici les listes de la base, d'après sa description. Une valeur qui sert encore ne se supprime pas. */
(function () {
  const L = __LISTES__, sert = (l, x, o) => l.cites.reduce((n, [t, c]) => n + (o.B[t] || []).filter(y => [].concat(y[c]).includes(x.id)).length, 0), T = {}, plus = (t, c) => { T[t] = [...new Set([...(T[t] || []), ...c])]; };
  L.forEach(l => { plus(l.table, l.champs.map(c => c.c)); l.cites.forEach(([t, c]) => plus(t, [c])); l.champs.forEach(c => { if (c.de) plus(c.de, [c.vu]); }); });
  const montre = (c, x, o) => { const v = x[c.c]; return v == null || v === '' || v === false || (c.ref && !v) || c.type === 'couleur' || c.c === 'Ordre' ? '' : c.type === 'case' ? c.nom.replace(/ \(.*/, '').toLowerCase() : c.nom.replace(/ \(.*/, '') + ' : ' + (c.ref ? o.nom(c.de, v, c.vu) : c.type === 'date' ? o.dit(v, 1) : Array.isArray(v) ? v.slice(1).join(', ') : typeof v === 'number' ? v.toLocaleString('fr-FR') : v); };
  ECRAN({
    nom: 'Listes et réglages', pour: '🔒 Réservé aux gestionnaires et aux responsables', role: 'Tenir les listes que toutes les autres pages proposent.', chercher: 'Un mot',
    tables: Object.fromEntries(Object.entries(T).map(([t, c]) => [t, c.join(' ')])),
    phrase: o => o.pl(L.length, 'liste', 'listes') + ', ' + o.pl(L.reduce((n, l) => n + o.B[l.table].length, 0), 'valeur', 'valeurs'), sous: () => 'Un changement ici se voit aussitôt dans toutes les pages.',
    sections: L.map(l => ({
      table: l.table, titre: l.titre, aide: l.aide, ajouter: l.ajouter, dit: 'Ajouté. La valeur est proposée partout.', grille: true, vide: 'La liste est vide.', texte: x => l.champs.map(c => x[c.c]).join(' '), trier: (a, b) => !!a.Ne_sert_plus - !!b.Ne_sert_plus || (a.Ordre || 0) - (b.Ordre || 0) || String(a[l.cle]).localeCompare(String(b[l.cle]), 'fr', { numeric: true }),
      carte: (x, o) => ({ titre: x[l.cle] || 'Sans nom', texte: l.champs.filter(c => c.c !== l.cle).map(c => montre(c, x, o)).filter(Boolean).join(', '), sous: l.cites.length ? (n => (n ? 'Sert ' + n + ' fois' : 'Ne sert pas encore'))(sert(l, x, o)) : '', ton: x.Ne_sert_plus ? 'pale' : '' }),
      supprimer: (x, o) => !sert(l, x, o), champs: l.champs.map(c => ({ ...c, ...(c.ref ? { choix: o => o.B[c.de].map(y => [y.id, y[c.vu]]) } : c.valeurs ? { choix: () => c.valeurs } : {}) })),
      verifier: (v, x, o) => (o.B[l.table].some(y => (!x || y.id !== x.id) && o.simple(y[l.cle]) === o.simple(v[l.cle])) ? 'Cette valeur est déjà dans la liste.' : ''),
    })),
  });
})();
