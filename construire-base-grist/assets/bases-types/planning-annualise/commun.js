/* Ce que partagent les écrans du planning annualisé : lire l'année d'un agent, écrire une durée, et dessiner la ligne d'eau.
   La ligne d'eau : un flotteur par semaine, à la couleur de sa semaine type, d'autant plus haut que la semaine pèse. On voit les saisons avant de lire un chiffre. */
window.PL = (() => {
  const J = 86400, JOURS = ['lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi', 'dimanche'], deux = n => String(n).padStart(2, '0'), lundi = s => s - (new Date(s * 1000).getUTCDay() + 6) % 7 * J;
  const P = { J, JOURS, lundi,
    maj: t => String(t || '').replace(/^./, c => c.toUpperCase()),
    h: x => { const m = Math.round(x * 60); return Math.floor(m / 60) + 'h' + (m % 60 ? deux(m % 60) : ''); },
    duree: x => { const m = Math.round(Math.abs(x || 0) * 60); return (x < 0 && m ? '−' : '') + Math.floor(m / 60).toLocaleString('fr-FR') + '\u00a0h' + (m % 60 ? '\u00a0' + deux(m % 60) : ''); },
    /* arrondi à la demi-heure : pour un tableau qui se parcourt */
    rond: x => P.duree(Math.round((x || 0) * 2) / 2),
    jours: n => String(Math.round((n || 0) * 10) / 10).replace('.', ',') + '\u00a0' + (n >= 2 ? 'jours' : 'jour'),
    naturel: (a, b) => String(a.Nom).localeCompare(b.Nom, 'fr', { numeric: true }),
    lignes: t => String(t || '').split('\n').filter(l => / \| /.test(l)).map(l => l.split(' | ')),
    refaire: () => document.querySelector('#mots').dispatchEvent(new Event('input')),
    jour: (o, j) => JOURS[(new Date(j * 1000).getUTCDay() + 6) % 7] + ' ' + o.dit(j),
    court: j => new Date(j * 1000).toLocaleDateString('fr-FR', { day: 'numeric', month: 'short', timeZone: 'UTC' }),
    /* « 8h30-12h / 13h-17h30 », lu comme le lit la formule de la base */
    lire: t => { const L = String(t || '').split(/[/;,]|\bet\b/).map(b => /^\s*(\d{1,2})\s*(?:[h:]\s*(\d{2})?)?\s*(?:-|–|à)\s*(\d{1,2})\s*(?:[h:]\s*(\d{2})?)?\s*$/i.exec(b)); if (L.some(m => !m)) return null; const Q = L.map(m => [+m[1] + (+m[2] || 0) / 60, +m[3] + (+m[4] || 0) / 60]).sort((a, b) => a[0] - b[0]); return Q.some((p, i) => p[1] <= p[0] || p[1] > 24 || (i && p[0] < Q[i - 1][1])) ? null : Q; },
    propre: Q => Q.map(p => P.h(p[0]) + '-' + P.h(p[1])).join(' / '),
    somme: Q => (Q || []).reduce((t, p) => t + p[1] - p[0], 0),
    /* La journée d'un agent : son code (T, R, C, A, F, H), son horaire, et si elle s'écarte de la semaine type. */
    journee: (o, a, j) => { const s = o.par('Services', a.Service) || {}, c = String(a.Annee || '').split(' ')[Math.round((j - lundi(s.Debut || 0)) / J)] || ''; return { code: /^[TRCAFH]\d*\*?$/.test(c) ? c[0] : '', h: parseInt(c.slice(1), 10) || 0, change: c.endsWith('*') }; },
    /* Un poste garde sa couleur partout : le premier du service est l'eau, puis le sable, le lilas, l'ardoise. */
    poste: (o, id) => { const p = o.par('Postes', id); return p ? Math.min(3, o.B.Postes.filter(x => x.Service === p.Service).findIndex(x => x.id === id)) : 3; },
    teinte: (o, id) => { const t = o.par('Semaines_types', id); return t ? 1 + o.B.Semaines_types.filter(x => x.Service === t.Service).findIndex(x => x.id === id) % 6 : 0; },
    /* Le nom entier d'un mois s'il a la place, sinon « sept. » ; rien au-dessus d'une semaine seule. */
    mois: (o, M) => M.map(m => `<span style="flex:${m.n}">${m.n > 1 ? o.esc(m.d.toLocaleDateString('fr-FR', { month: m.n > 3 ? 'long' : 'short', timeZone: 'UTC' })) : ''}</span>`).join(''),
    /* Sur un téléphone, la ligne d'eau dépasse : elle s'ouvre sur la semaine en cours, puis reste où on l'a laissée. */
    place: () => setTimeout(() => { const e = document.querySelector('.eau'), i = e && e.querySelector('[aria-current], .ici'); if (!e || e.scrollWidth <= e.clientWidth) return; e.scrollLeft = P.ou == null ? i && i.offsetLeft - e.clientWidth / 2 : P.ou; e.onscroll = () => { P.ou = e.scrollLeft; }; }),
    /* Au clavier : une seule étape pour toute l'année, une seule pour toute la grille ; les flèches font le reste. */
    clavier: () => setTimeout(() => { document.querySelectorAll('.eau-f, .sem tbody').forEach(z => { const B = [...z.querySelectorAll('button')], un = B.find(b => b === document.activeElement) || z.querySelector('[aria-current], .ici') || B[0]; B.forEach(b => { b.tabIndex = b === un ? 0 : -1; }); }); }),
    /* Une base vide dit par où commencer, et où l'on en est. */
    demarrer: o => { const B = o.B; const plein = B.Agents.some(a => /(^| )T\d/.test(a.Annee || '')); document.body.classList.toggle('a-demarrer', !plein); if (plein) return ''; const E = [['Créer le service, et dire quand son année commence', 'Organiser l’année', B.Services.some(s => s.Debut)], ['Préparer les semaines de l’année', 'Organiser l’année', B.Calendrier.length], ['Écrire les horaires possibles', 'Semaines types', B.Horaires.length], ['Créer une semaine type par période : scolaire, vacances, été', 'Semaines types', B.Semaines_types.length], ['Ajouter les agents, par un numéro ou un prénom', 'Suivre les heures', B.Agents.length], ['Donner à chacun ses horaires dans chaque semaine type', 'Semaines types', 0], ['Poser les semaines types sur l’année', 'Organiser l’année', B.Calendrier.length && B.Calendrier.every(c => c.Semaine_type)]], ici = E.findIndex(e => !e[2]);
      return `<section class="debut"><h2 class="titre-h">Par où commencer</h2><ol class="pas">${E.map((e, i) => `<li class="${e[2] ? 'fait' : i === ici ? 'ici' : ''}"><b>${e[0]}</b><small>${e[2] ? 'C’est fait.' : 'Page « ' + e[1] + ' »' + (i === ici ? ', dans le menu de gauche.' : '')}</small></li>`).join('')}</ol><p class="sec">Un planning existe déjà dans un tableur ? La page « Reprendre un Excel » le lit, pose les questions utiles, et remplit tout cela d’un coup.</p></section>`; },
    semaines: (o, s) => { const L = []; if (s && s.Debut) for (let l = lundi(s.Debut); l <= (s.Fin || s.Debut); l += 7 * J) L.push(l); return L; },
    /* Deux congés, ou deux absences, ne se chevauchent pas. Une absence peut tomber pendant un congé : elle l'emporte, le congé reste à prendre. */
    periode: (v, x, o) => { const a = o.par('Agents', v.Agent), f = v.Au || v.Du, fin = y => y.Au || y.Du; if (f < v.Du) return 'La fin tombe avant le début.'; if (f - v.Du > 366 * J) return 'Plus d’un an : vérifier les dates.'; if (a && ((a.Depart && v.Du > a.Depart) || (a.Arrivee && f < a.Arrivee))) return 'Cette personne n’est pas sous contrat à ces dates.'; const d = o.B.Absences.find(y => (!x || y.id !== x.id) && y.Agent === v.Agent && y.Nature === v.Nature && y.Du <= f && fin(y) >= v.Du); return d ? (v.Nature === 'Congé' ? 'Un congé est déjà noté' : 'Une absence est déjà notée') + ', du ' + o.dit(d.Du) + ' au ' + o.dit(fin(d)) + ' : corriger plutôt les dates.' : ''; },
    /* Un agent lit les pages du service sans rien y changer : elle le lui dit, et retire les boutons qui ne lui serviraient pas. Il n'a qu'une ligne dans « Accès » : la sienne. */
    lis: o => { const A = o.B.Acces || [], v = A.length === 1 && /^(Contributeur|Lecteur)$/.test(A[0].Profil); document.body.classList.toggle('lis', v); return v; },
    lu: o => (P.lis(o) ? '<div class="bande fait"><p><b>Ici, on regarde.</b> Le service tient cette page.' + (o.B.Acces[0].Profil === 'Contributeur' ? ' Demander un congé, signaler des heures : « Planning d’un agent ».' : '') + '</p></div>' : ''),
    /* La délibération, ou l'accord, qui fixe le temps de travail d'un service : le plus récent d'abord. */
    textes: (o, s) => { P.o = o; return (o.B.Deliberations || []).filter(t => (t.Services || []).includes(s)).sort((a, b) => (b.Vote_le || 0) - (a.Vote_le || 0)); },
    nomTexte: (o, t) => (t.Nature || 'Délibération') + (t.Vote_le ? ' du ' + o.dit(t.Vote_le, 1) : ''),
    lireTexte: (o, t) => `${(t.Fichier || [])[1] ? `<button class="b l" data-pdf="${t.id}" data-k="pdf${t.id}">Télécharger le PDF</button>` : ''}${o.sur(t.Adresse) ? `<button class="b l" data-adr="${t.id}" data-k="adr${t.id}">Copier l’adresse</button>` : ''}`,
    dire: t => { const m = document.querySelector('#mot'); m.textContent = t; clearTimeout(P.dire.m); P.dire.m = setTimeout(() => { if (m.textContent === t) m.textContent = ''; }, 8000); },
    services: (o, id) => (o.B.Services.length > 1 ? `<div class="svc" role="group" aria-label="Quel service">${o.B.Services.map(s => `<button data-svc="${s.id}" data-k="v${s.id}" aria-pressed="${s.id === id}">${o.esc(s.Nom || 'Sans nom')}</button>`).join('')}</div>` : ''),
    /* q : { service, actif (un lundi), attr(l, ligne du calendrier), note(ligne) : ce qu'il reste à voir, haut : hauteur en rem } */
    eau: (o, q) => {
      const s = q.service, L = P.semaines(o, s); if (!L.length) return ''; const C = new Map(o.B.Calendrier.filter(c => c.Service === s.id).map(c => [c.Lundi, c])), T = o.B.Semaines_types.filter(t => t.Service === s.id), max = Math.max(1, ...T.map(t => t.Heures_temps_plein || 0)), ici = lundi(o.auj()), M = []; P.place(); P.clavier();
      L.forEach(l => { const d = new Date((l + 3 * J) * 1000), k = d.getUTCFullYear() + '-' + d.getUTCMonth(); if (!M.length || M[M.length - 1].k !== k) M.push({ k, n: 0, d }); M[M.length - 1].n++; });
      return `<div class="eau" role="group" aria-label="Les semaines de l’année"${q.haut ? ` style="--eau:${q.haut}rem"` : ''}><div class="eau-m" aria-hidden="true">${P.mois(o, M)}</div><div class="eau-f">${L.map(l => { const c = C.get(l), t = c && o.par('Semaines_types', c.Semaine_type), n = c && q.note ? q.note(c) : 0, dit = `Semaine du ${o.dit(l)} : ${t ? t.Nom : 'pas encore de semaine type'}${t && t.Heures_temps_plein ? ', ' + P.duree(t.Heures_temps_plein) + ' à temps complet' : ''}${n ? ', ' + o.pl(n, 'point à voir', 'points à voir') : ''}`;
        return `<button class="e${t ? P.teinte(o, t.id) : 0}${l === ici ? ' ici' : ''}${n ? ' note' : ''}${c && c.Verifie_le ? ' vu' : ''}" ${q.attr(l, c)} data-k="w${l}"${l === q.actif ? ' aria-current="true"' : ''} title="${o.esc(dit)}" aria-label="${o.esc(dit)}" style="--h:${t ? Math.round(100 * (t.Heures_temps_plein || 0) / max) : 40}%"><i></i></button>`; }).join('')}</div></div><p class="eau-l">Une barre par semaine : plus elle monte, plus il y a d’heures. Une couleur par semaine type${q.note ? ' ; un point rouge, il reste à voir' : ''}.</p>`;
    } };
  /* Le PDF vient de la base, avec les droits de la personne. L'adresse se copie : Grist n'ouvre pas d'onglet depuis une page. */
  document.addEventListener('click', async e => {
    const b = e.target.closest('[data-pdf], [data-adr]'); if (!b || !P.o) return; const t = P.o.par('Deliberations', +(b.dataset.pdf || b.dataset.adr)); if (!t) return;
    if (b.dataset.adr) { try { await navigator.clipboard.writeText(t.Adresse); } catch (x) { const z = document.createElement('textarea'); z.value = t.Adresse; z.style.cssText = 'position:fixed;opacity:0'; document.body.append(z); z.select(); const bon = document.execCommand('copy'); z.remove(); if (!bon) return P.dire('La copie est refusée ici : ' + t.Adresse); } return P.dire('Adresse copiée : la coller dans le navigateur.'); }
    P.dire('Le PDF arrive…'); try { const j = await grist.docApi.getAccessToken({ readOnly: true }), r = await fetch(`${j.baseUrl}/attachments/${t.Fichier[1]}/download?auth=${encodeURIComponent(j.token)}&tableId=Deliberations&colId=Fichier&rowId=${t.id}`); if (!r.ok) throw new Error(r.status); const a = document.createElement('a'); a.href = URL.createObjectURL(await r.blob()); a.download = P.nomTexte(P.o, t).normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^A-Za-z0-9]+/g, '-').toLowerCase() + '.pdf'; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 6e4); P.dire('PDF téléchargé.'); } catch (x) { P.dire('Le PDF ne s’ouvre pas d’ici. Le demander à la personne qui tient le planning.'); }
  });
  document.addEventListener('keydown', e => { const b = e.target.closest && e.target.closest('.eau-f button, .sem tbody button'); if (!b || !/^Arrow/.test(e.key)) return; const z = b.closest('.eau-f, .sem tbody'), d = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; let n; if (d) { const B = [...z.querySelectorAll('button')]; n = B[B.indexOf(b) + d]; } else { const td = b.closest('td'), tr = td && td.parentElement[e.key === 'ArrowUp' ? 'previousElementSibling' : 'nextElementSibling']; n = tr && tr.children[[...td.parentElement.children].indexOf(td)].querySelector('button'); } if (n) { e.preventDefault(); b.tabIndex = -1; n.tabIndex = 0; n.focus(); } });
  return P;
})();
