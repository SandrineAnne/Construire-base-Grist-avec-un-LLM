/* Exemple : « Calendrier ». Qui l'ouvre, et quand ? Le secrétariat, pour ajouter une réunion ou vérifier une date limite ; l'équipe, chaque lundi.
   Image choisie : le calendrier de l'année. Un clic sur un jour libre ajoute, un clic sur un jour pris ouvre la fiche. */
(function () {
  const passee = (x, o) => x.Reunion < o.auj(), M = s => new Date(s * 1000).toLocaleDateString('fr-FR', { month: 'long', year: 'numeric', timeZone: 'UTC' }), limite = o => o.B.Reunions.filter(x => x.Dossiers_jusqu_au >= o.auj()).sort((a, b) => a.Dossiers_jusqu_au - b.Dossiers_jusqu_au)[0];
  ECRAN({
    nom: 'Calendrier', pour: '👀 Visible par toute l’équipe', role: 'Voir les réunions et leurs dates limites. Cliquer sur un jour pour en ajouter une.', exemple: () => true,
    tables: { Reunions: 'Instance Reunion Dossiers_jusqu_au' },
    phrase: o => { const l = limite(o); return l ? `Prochaine date limite : ${o.dit(l.Dossiers_jusqu_au)}, ${o.dans(l.Dossiers_jusqu_au)}` : 'Aucune date limite à venir'; },
    sous: o => { const l = limite(o), n = o.B.Reunions.filter(x => !passee(x, o)).length; return (l ? `Dossiers pour : ${o.esc(l.Instance)}. ` : '') + (n ? `${o.pl(n, 'réunion', 'réunions')} à venir.` : 'Le calendrier est à remplir.'); },
    haut: o => {
      const E = {}; o.B.Reunions.forEach(x => [[x.Reunion, 's', 'réunion'], [x.Dossiers_jusqu_au, 'd', 'date limite des dossiers']].forEach(([s, t, n]) => { if (s) (E[s] = E[s] || []).push([t, x.id, n + ', ' + x.Instance]); }));
      const a = new Date(o.auj() * 1000), z = new Date(Math.max(o.auj(), ...Object.keys(E).map(Number)) * 1000), n = Math.max(3, Math.min(12, (z.getUTCFullYear() - a.getUTCFullYear()) * 12 + z.getUTCMonth() - a.getUTCMonth() + 1));
      return `<div class="cle"><span><i class="j-s"></i>réunion</span><span><i class="j-d"></i>date limite des dossiers</span></div><div class="mois">${Array.from({ length: n }, (_, i) => { const y = a.getUTCFullYear(), m = a.getUTCMonth() + i, un = Date.UTC(y, m, 1) / 1000, nb = new Date(Date.UTC(y, m + 1, 0)).getUTCDate(), vide = (new Date(un * 1000).getUTCDay() + 6) % 7;
        return `<div><h3>${M(un)}</h3><ol>${['L', 'M', 'M', 'J', 'V', 'S', 'D'].map(q => `<li class="s" aria-hidden="true">${q}</li>`).join('')}${'<li aria-hidden="true"></li>'.repeat(vide)}${Array.from({ length: nb }, (_, j) => { const s = un + j * o.J, e = E[s], w = (vide + j) % 7 > 4, c = (w ? 'w' : '') + (s === o.auj() ? ' a' : ''); if (!e) return `<li class="${c}"${s >= o.auj() && !w ? ` data-jour="${s}"` : ''}>${j + 1}</li>`;
          const t = o.esc(o.dit(s) + ' : ' + e.map(q => q[2]).join(' ; ')); return `<li class="${s === o.auj() ? 'a' : ''}"><button class="j-${e.some(q => q[0] === 's') ? 's' : 'd'}" data-o="0:${e[0][1]}" data-k="j${s}" title="${t}" aria-label="${t}">${j + 1}</button></li>`; }).join('')}</ol></div>`; }).join('')}</div>`;
    },
    sections: [{
      table: 'Reunions', titre: 'Les réunions', ajouter: 'Ajouter une réunion', dit: 'Réunion ajoutée.', toutes: 'Toutes', defaut: 'À venir', calme: 'Aucune réunion à venir.', vide: 'Aucune réunion. Ajouter la première.', filtres: [{ nom: 'À venir', si: (x, o) => !passee(x, o) }, { nom: 'Passées', si: passee }],
      trier: (a, b, o) => (passee(a, o) && passee(b, o) ? b.Reunion - a.Reunion : a.Reunion - b.Reunion), groupe: x => (x.Reunion ? M(x.Reunion) : 'Date à compléter'), supprimer: true,
      carte: (x, o) => { const [j, m] = x.Reunion ? o.dit(x.Reunion, 1).split(' ') : ['?', '']; return { titre: x.Instance, marge: `<b>${j}</b>${m}`, ton: passee(x, o) ? 'pale' : '', sous: x.Dossiers_jusqu_au ? `Dossiers reçus jusqu’au ${o.dit(x.Dossiers_jusqu_au)}` + (x.Dossiers_jusqu_au >= o.auj() ? ', ' + o.dans(x.Dossiers_jusqu_au) : '') : 'Sans date limite', puces: [x.Dossiers_jusqu_au >= o.auj() && x.Dossiers_jusqu_au - o.auj() <= 14 * o.J && ['Bientôt', 'j']] }; },
      champs: [{ c: 'Instance', nom: 'Quelle réunion ?', oblig: true, max: 90, exemple: 'Conseil d’administration' }, { c: 'Reunion', nom: 'Elle a lieu le', type: 'date', oblig: true }, { c: 'Dossiers_jusqu_au', nom: 'Les dossiers sont reçus jusqu’au', type: 'date', aide: 'Laisser vide s’il n’y a pas de date limite.' }],
      verifier: (v, x, o) => (v.Dossiers_jusqu_au && v.Dossiers_jusqu_au >= v.Reunion ? 'La date limite doit tomber avant la réunion.' : o.B.Reunions.some(y => (!x || y.id !== x.id) && o.simple(y.Instance) === o.simple(v.Instance) && y.Reunion === v.Reunion) ? 'Cette réunion est déjà dans le calendrier.' : ''),
    }],
  });
  document.addEventListener('click', e => { const j = e.target.closest('[data-jour]'), b = j && document.querySelector('[data-n="0"]'); if (!b) return; b.dataset.v = JSON.stringify({ Reunion: +j.dataset.jour }); b.click(); delete b.dataset.v; });
})();
