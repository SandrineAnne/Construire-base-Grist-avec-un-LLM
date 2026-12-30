/* Analyses communes aux pages Cartes, Statistiques et Évaluation. Aucun affichage ici : ce bloc se teste seul (tests/stats.js). */
var A = (function () {
  var C = R.cle;
  var TABLES = ['Aides', 'Baremes', 'Structures', 'Rapports', 'Dossiers', 'Reductions', 'Credits', 'Elus_associations', 'Aides_publiques', 'Federations', 'Communes', 'Elus', 'Absences', 'Pratique', 'Moyens', 'Objectifs', 'Indicateurs', 'Questions', 'Mesures', 'Bilans', 'Organisation', 'Regles', 'Textes', 'Fond'];
  function rangs(t) { return t.id.map(function (id, i) { var o = { id: id }; Object.keys(t).forEach(function (c) { if (c === 'id' || c === 'manualSort') return; var v = t[c][i]; o[c] = Array.isArray(v) ? v.slice(1) : v === '' ? null : v; }); return o; }); }
  function plan(L) { var m = {}; L.forEach(function (x) { m[x.id] = x; }); return m; }
  function cant(c) { return C(c); }
  function base(T) {
    T.Dossiers.forEach(R.propre);
    var b = R.indexer({ aides: plan(T.Aides), baremes: T.Baremes, structures: plan(T.Structures), rapports: plan(T.Rapports), dossiers: T.Dossiers, dossiersId: plan(T.Dossiers), reductions: T.Reductions, imports: [], credits: T.Credits, elus: T.Elus_associations, aidesPub: T.Aides_publiques, federations: T.Federations, communes: T.Communes, membres: T.Elus, absences: T.Absences, pratique: T.Pratique || [], moyens: T.Moyens || [], objectifs: T.Objectifs || [], indicateurs: T.Indicateurs || [], questions: T.Questions || [], mesures: T.Mesures || [], bilans: T.Bilans || [], organisation: T.Organisation || [], regles: T.Regles || [], textes: T.Textes || [] }); b.fond = (T.Fond || [])[0] || null;
    /* Années des licences : par fédération et par commune, elles ne paraissent pas toujours ensemble. */
    b.anF = b.federations.reduce(function (m, f) { return Math.max(m, f.Annee || 0); }, 0) || b.org.Annee_licences || ''; b.anC = b.communes.reduce(function (m, c) { return Math.max(m, c.Annee || 0); }, 0) || b.org.Annee_licences || '';
    b.ccom = {}; b.communes.forEach(function (c) { c.k = C(c.Commune); c.kc = cant(c.Canton); c.ke = C(c.Intercommunalite); b.ccom[c.k] = c; });
    b.feds = plan(b.federations); b.dossiers.forEach(function (d) { lieu(d, b); });
    b.exs = b.dossiers.reduce(function (m, d) { m[d.Exercice] = (m[d.Exercice] || 0) + 1; return m; }, {}); b.exs = Object.keys(b.exs).map(Number).filter(function (x) { return b.exs[x] > 5; }).sort();
    /* Une année est finie quand tous ses dossiers sont votés ou écartés. Une année en cours n'entre ni dans les comparaisons, ni dans « Toutes les années ». */
    b.cours = {}; b.dossiers.forEach(function (d) { if (d.Etape !== 'Voté' && d.Etape !== 'Écarté') b.cours[d.Exercice] = 1; }); b.finis = b.exs.filter(function (x) { return !b.cours[x]; }); b.ref = b.finis[0];
    IND.forEach(function (i) { ['n', 'aide'].forEach(function (k) { i['_' + k] = i['_' + k] || i[k]; i[k] = i['_' + k].replace('{Z}', b.anC || b.org.Annee_licences || '').replace('{A}', b.org.Annee_avant || '').replace('{R}', b.ref || ''); }); });
    /* Exercice proposé : le dernier où des aides ont été votées ; à défaut le plus récent ; à défaut l'année en cours. */
    var votes = {}; b.dossiers.forEach(function (d) { if (d.Etape === 'Voté') votes[d.Exercice] = (votes[d.Exercice] || 0) + 1; });
    if (!b.exs.length) b.exs = [new Date().getFullYear()]; b.ex = b.exs.filter(function (x) { return votes[x] > 5; }).pop() || b.exs[b.exs.length - 1];
    return b;
  }
  async function charger(facultatives) { var T = await Promise.all(TABLES.map(function (n) { return grist.docApi.fetchTable(n).catch(function (e) { if (['Aides', 'Structures', 'Rapports', 'Dossiers', 'Communes'].indexOf(n) >= 0) throw e; return { id: [] }; }); })), o = {}; TABLES.forEach(function (n, i) { o[n] = rangs(T[i]); }); return base(o); }
  /* Lieu d'un dossier : commune, canton, intercommunalité ; tout le territoire pour les comités et les ligues. */
  function lieu(d, b) {
    var s = b.structures[d.Structure] || {}, c = b.ccom[C(s.Commune)]; d.dep = /^Tout/.test(s.Portee || ''); d.kcom = c ? c.k : null; d.kcan = s.Canton ? cant(s.Canton) : c ? c.kc : null; d.kepci = c ? c.ke : null;
    var f = R.famille(d, b); d.fam = f; d.fed = f.fed ? f.fed.Code : null;
  }
  /** Dossiers retenus : F = { ex, aide, fed, can }. ex = 'T' : toutes les années finies. */
  function dans(b, d, F) { return F.ex === 'T' ? b.finis.indexOf(d.Exercice) >= 0 : d.Exercice === F.ex; }
  function derniere(b) { return b.finis[b.finis.length - 1]; }
  /* Les licenciés d'un club reviennent chaque année : ils se lisent sur la dernière année, ils ne s'additionnent pas. */
  function compte(b, d, F) { return F.ex !== 'T' || d.Exercice === derniere(b); }
  function sel(b, F) { return b.dossiers.filter(function (d) { return dans(b, d, F) && d.Etape !== 'Écarté' && R.retenu(d) > 0 && (!F.aide || d.Aide === +F.aide) && (!F.fed || d.fed === F.fed) && (!F.can || d.kcan === F.can); }); }
  function som(L, f) { return L.reduce(function (s, x) { return s + (f(x) || 0); }, 0); }
  function uniq(L) { var v = {}; return L.filter(function (x) { return x != null && !v[x] && (v[x] = 1); }); }
  function detail(t, code) { var m = (';' + (t || '')).match(new RegExp(';' + code + ':(\\d+)')); return m ? +m[1] : 0; }
  var NIV = { commune: ['k', 'kcom', 'commune'], canton: ['kc', 'kcan', 'canton'], epci: ['ke', 'kepci', 'intercommunalité'] };
  /** Agrégat par territoire : population, licences, équipements (données ouvertes) et subventions (dossiers). */
  function agrege(b, niv, F) {
    var K = NIV[niv], T = {}, H = { n: 0, m: 0, dn: 0, dm: 0 };
    b.communes.forEach(function (c) { var k = c[K[0]]; if (!k) return; var t = T[k] = T[k] || { k: k, nom: niv === 'commune' ? c.Commune : niv === 'canton' ? c.Canton : c.Intercommunalite, pop: 0, lic: 0, lic19: 0, eq: 0, m: 0, nb: 0, licd: 0, hand: 0, arb: 0, S: {}, D: [], C: [] }; t.pop += c.Population || 0; t.lic += F.fed ? detail(c.Detail_licences, F.fed) : c.Licences || 0; t.lic19 += c.Licences_avant || 0; t.eq += F.fed ? detail(c.Detail_equipements, F.fed) : c.Equipements || 0; t.C.push(c); });
    sel(b, F).forEach(function (d) { var m = R.retenu(d); if (d.dep) { H.dn++; H.dm += m; return; } var t = T[d[K[1]]]; if (!t) { H.n++; H.m += m; return; } t.m += m; t.nb++; if (compte(b, d, F)) { t.licd += d.Licencies || 0; t.hand += d.Licencies_handicap || 0; t.arb += d.Arbitres || 0; } t.S[d.Structure] = 1; t.D.push(d); });
    if (b.ref && F.ex !== 'T' && F.ex > b.ref) sel(b, { ex: b.ref, aide: F.aide, fed: F.fed, can: F.can }).forEach(function (d) { var t = !d.dep && T[d[K[1]]]; if (t) t.m0 = (t.m0 || 0) + R.retenu(d); });
    var L = Object.keys(T).map(function (k) { var t = T[k]; t.ns = Object.keys(t.S).length; return t; });
    return { L: L, T: T, hors: H, tot: total(L, b) };
  }
  function total(L, b) { var t = { nom: b && b.org ? b.org.Territoire : 'Total' }; ['pop', 'lic', 'lic19', 'eq', 'm', 'm0', 'nb', 'ns', 'licd', 'hand', 'arb'].forEach(function (c) { t[c] = som(L, function (x) { return x[c]; }); }); return t; }
  var div = function (a, c, k) { return c > 0 ? a / c * (k || 1) : null; };
  /* Indicateurs de carte. genre : ratio (aplat), abs (cercles), evo (aplat à deux teintes). */
  var IND = [
    { c: 'mhab', g: 'Subventions', n: 'Subventions par habitant', genre: 'ratio', u: '€', dec: 2, f: function (t) { return div(t.m, t.pop); }, aide: 'Montant des aides aux structures locales, divisé par la population.' },
    { c: 'mlic', g: 'Subventions', n: 'Subventions par licence', genre: 'ratio', u: '€', dec: 2, f: function (t) { return div(t.m, t.lic); }, aide: 'Montant des aides, divisé par le nombre de licences des habitants.' },
    { c: 'm', g: 'Subventions', n: 'Montant des subventions', genre: 'abs', u: '€', dec: 0, f: function (t) { return t.m || null; }, aide: 'Total des aides aux structures locales.' },
    { c: 'ns', g: 'Subventions', n: 'Structures aidées', genre: 'abs', u: '', dec: 0, f: function (t) { return t.ns || null; }, aide: 'Nombre d’associations et sociétés aidées.' },
    { c: 'licd', g: 'Subventions', n: 'Licenciés des clubs aidés', genre: 'abs', u: '', dec: 0, f: function (t) { return t.licd || null; }, aide: 'Effectifs déclarés pour l’aide aux associations.' },
    { c: 'hand', g: 'Subventions', n: 'Licenciés en situation de handicap', genre: 'abs', u: '', dec: 0, f: function (t) { return t.hand || null; }, aide: 'Déclarés par les clubs aidés.' },
    { c: 'evm', g: 'Subventions', n: 'Évolution des aides depuis {R}', genre: 'evo', u: '%', dec: 0, hist: 1, f: function (t) { return t.m0 >= 500 ? (t.m / t.m0 - 1) * 100 : null; }, aide: 'Aides aux structures locales, comparées à {R}, première année de la base. Au moins 500 € cette année-là.' },
    { c: 'thab', g: 'Pratique', n: 'Licences pour 100 habitants', genre: 'ratio', u: '', dec: 1, f: function (t) { return div(t.lic, t.pop, 100); }, aide: 'Licences {Z} des habitants, quel que soit le lieu du club.' },
    { c: 'lic', g: 'Pratique', n: 'Licences', genre: 'abs', u: '', dec: 0, f: function (t) { return t.lic || null; }, aide: 'Licences {Z} des habitants.' },
    { c: 'evo', g: 'Pratique', n: 'Évolution des licences, {A} à {Z}', genre: 'evo', u: '%', dec: 0, sansFed: 1, f: function (t) { return t.lic19 >= 20 ? (t.lic / t.lic19 - 1) * 100 : null; }, aide: 'De {A} à {Z}. Au moins 20 licences au départ.' },
    { c: 'ehab', g: 'Équipements', n: 'Équipements sportifs pour 1 000 habitants', genre: 'ratio', u: '', dec: 1, f: function (t) { return div(t.eq, t.pop, 1000); }, aide: 'Équipements sportifs recensés.' },
    { c: 'eq', g: 'Équipements', n: 'Équipements sportifs', genre: 'abs', u: '', dec: 0, f: function (t) { return t.eq || null; }, aide: 'Équipements sportifs recensés.' },
    { c: 'lpe', g: 'Équipements', n: 'Licences par équipement', genre: 'ratio', u: '', dec: 0, f: function (t) { return div(t.lic, t.eq); }, aide: 'Une valeur haute signale des équipements très sollicités, ou un recensement incomplet.' }
  ];
  function fmt(i, v) { if (v == null || isNaN(v)) return '—'; if (i.genre === 'evo') return (v > 0 ? '+' : '') + R.nombre(Math.round(v)) + '\u00a0%'; var t = i.dec ? R.nombre(v, 1) : R.nombre(Math.round(v)); if (i.dec === 1) t = R.nombre(Math.round(v * 10) / 10, 1).replace(/0$/, ''); return t + (i.u ? '\u00a0' + i.u : ''); }
  /** Bornes de classes par quantiles : au plus cinq classes, valeurs distinctes. */
  function bornes(V) { V = V.filter(function (v) { return v != null; }).sort(function (x, y) { return x - y; }); if (!V.length) return []; return uniq([0.2, 0.4, 0.6, 0.8].map(function (q) { return V[Math.min(V.length - 1, Math.floor(V.length * q))]; })); }
  function classe(v, B) { var i = 0; while (i < B.length && v >= B[i]) i++; return i; }
  function mediane(V) { V = V.slice().sort(function (x, y) { return x - y; }); return V.length ? (V[(V.length - 1) >> 1] + V[V.length >> 1]) / 2 : null; }

  /* Disciplines : regroupées par fédération quand elle est reconnue. */
  function disciplines(b, F) {
    var P = {}; sel(b, F).forEach(function (d) { var f = d.fam.fed, soc = d.fam.k === 'soc', k = d.fam.k, o = P[k] = P[k] || { k: k, fed: f || null, N: {}, m: 0, nb: 0, S: {}, licd: 0, hand: 0, autre: soc || !f }; o.m += R.retenu(d); o.nb++; o.S[d.Structure] = 1; if ((b.aides[d.Aide] || {}).Regle === 'Effectifs' && compte(b, d, F)) o.licd += d.Licencies || 0; /* un comité redéclare les licenciés de ses clubs : ne pas les compter deux fois */ o.hand += compte(b, d, F) ? d.Licencies_handicap || 0 : 0; var n = d.fam.nom; o.N[n] = (o.N[n] || 0) + 1; });
    return Object.keys(P).map(function (k) { var o = P[k]; o.nom = Object.keys(o.N).sort(function (x, y) { return (x.indexOf('/') > 0) - (y.indexOf('/') > 0) || o.N[y] - o.N[x] || x.length - y.length; })[0]; if (/\//.test(o.nom) && o.fed) o.nom = o.fed.Federation.replace(/^F(édération|F)( française)?( d['’]| d(e la|e|u|es)\b)? ?/i, '').replace(/^./, function (z) { return z.toUpperCase(); }); o.ns = Object.keys(o.S).length; return o; }).sort(function (x, y) { return y.m - x.m; });
  }
  function multi(o) { return /^(soci|multi|autre|nonprecise|sportadapte|sportuniv|sporttrav|union|clubs?sport|federation|sportive)/.test(C(o.nom)); }
  function parStructure(D) { var P = {}; D.forEach(function (d) { var k = d.Structure; (P[k] = P[k] || { s: k, m: 0, D: [] }).m += R.retenu(d); P[k].D.push(d); }); return Object.keys(P).map(function (k) { return P[k]; }).sort(function (x, y) { return y.m - x.m; }); }
  var TR = [[0, 200, 'moins de 200 €'], [200, 500, '200 à 499 €'], [500, 1000, '500 à 999 €'], [1000, 5000, '1 000 à 4 999 €'], [5000, 23000, '5 000 à 22 999 €'], [23000, 1e12, '23 000 € et plus']];
  function tranches(D) { var L = parStructure(D); return TR.map(function (t) { var X = L.filter(function (x) { return x.m >= t[0] && x.m < t[1]; }); return { n: t[2], nb: X.length, m: som(X, function (x) { return x.m; }) }; }); }
  function concentration(D, part) { var L = parStructure(D), n = Math.max(1, Math.round(L.length * part)), t = som(L, function (x) { return x.m; }); return t ? som(L.slice(0, n), function (x) { return x.m; }) / t : null; }

  /** Découpages utiles : une commune n'a pas de canton, un territoire peut n'avoir qu'une intercommunalité. */
  function niveaux(b) { return ['canton', 'epci', 'commune'].filter(function (n) { return n === 'commune' || agrege(b, n, {}).L.length > 1; }); }
  /** Valeur de chaque indicateur d'évaluation pour un exercice. null = pas mesurable avec les données présentes. */
  function mesures(b, ex) {
    var D = sel(b, { ex: ex }), M = {}, eff = D.filter(function (d) { return (b.aides[d.Aide] || {}).Regle === 'Effectifs'; }), S = parStructure(D), co = agrege(b, 'commune', { ex: ex }), ca = agrege(b, 'canton', { ex: ex, aide: (eff[0] || {}).Aide }), P = b.pratique.filter(function (x) { return x.Territoire === b.org.Territoire && x.Annee === ex; })[0], AI = function (re) { return D.filter(function (d) { return re.test(C((b.aides[d.Aide] || {}).Nom_court)); }); }, tot = som(D, R.retenu);
    if (P) { M.LIC = P.Licences; M.TAUX = P.Licences / P.Population * 100; M.FEM = P.Femmes; M.JEU = P.Moins_de_20_ans; }
    if (!D.length) return M;
    M.NSTR = S.length; M.LAID = som(eff, function (d) { return d.Licencies; }); var av = co.L.filter(function (t) { return t.nb; }); M.CCOM = av.length / co.L.length; M.CPOP = som(av, function (t) { return t.pop; }) / co.tot.pop;
    if (eff.length) { var V = ca.L.map(function (t) { return t.m / t.pop; }).filter(function (v) { return v > 0; }); if (V.length > 1 && V.length === ca.L.length) M.ECAR = Math.max.apply(null, V) / Math.min.apply(null, V); M.LHAN = som(eff, function (d) { return d.Licencies_handicap; }); M.CHAN = parStructure(eff.filter(function (d) { return d.Licencies_handicap > 0; })).length; }
    var DI = disciplines(b, { ex: ex }).filter(function (o) { return !multi(o); }), td = som(DI, function (o) { return o.m; }); M.NDIS = DI.length; if (DI.length > 3) M.TOP3 = som(DI.slice(0, 3), function (o) { return o.m; }) / td;
    M.MHAN = som(D.filter(function (d) { var a = C((b.aides[d.Aide] || {}).Nom_court); return /handisport|innov/.test(a) || /handi|para|adapt|fauteuil|sourd|deficient/.test(C(d.Discipline) + C(R.nomDe(d, b))); }), R.retenu); M.CNAT = parStructure(AI(/hautniveau/)).length; M.JDEV = AI(/jeune/).length;
    var cal = D.filter(function (d) { var a = b.aides[d.Aide] || {}; return ['Effectifs', 'Barème', 'Pourcentage', 'Forfait', 'Comité'].indexOf(a.Regle) >= 0; }).map(function (d) { return [d, R.calcul(d, b)]; }).filter(function (x) { return x[1].montant != null && x[1].sens === 'montant'; }); if (cal.length > 9) M.CONF = cal.filter(function (x) { return Math.abs(x[1].montant - R.retenu(x[0])) < 1; }).length / cal.length;
    M.CONC = concentration(D, 0.1); var Bu = D.filter(function (d) { return d.Budget > 0 && (b.aides[d.Aide] || {}).Regle !== 'Effectifs' && (b.aides[d.Aide] || {}).Famille === 'Fonctionnement'; }).map(function (d) { return R.retenu(d) / d.Budget; }); if (Bu.length > 9) M.DEPE = mediane(Bu);
    var BI = R.bilans(b, ex); if (BI.length) M.BILA = BI.filter(function (x) { return x.b && x.b.Recu_le; }).length / BI.length;
    M._tot = tot; M._nb = D.length; return M;
  }
  function unite(u, v) { if (v == null) return '—'; if (u === 'p') return R.pct(v); if (u === 'e') return R.eur(Math.round(v)); if (u === 'd') return R.nombre(Math.round(v * 10) / 10, 1).replace(/0$/, ''); if (u === 'x') return '×\u00a0' + R.nombre(Math.round(v * 10) / 10, 1).replace(/0$/, ''); return R.nombre(Math.round(v)); }
  /** Évolution d'une année sur l'autre : totaux par année et par aide, structures gardées, nouvelles, parties. */
  function evolution(b, F) {
    var Y = b.finis.map(function (ex) { var D = sel(b, { ex: ex, aide: F.aide, fed: F.fed, can: F.can }), A1 = {}; D.forEach(function (d) { A1[d.Aide] = (A1[d.Aide] || 0) + R.retenu(d); }); return { ex: ex, D: D, m: som(D, R.retenu), n: D.length, A: A1, S: plan(parStructure(D).map(function (x) { return { id: x.s, m: x.m }; })) }; });
    Y.forEach(function (y, i) { var a = Y[i - 1]; if (a) flux(a, y); });
    return Y;
  }
  /** Structures gardées, nouvelles et parties entre deux années. */
  function flux(a, y) { y.garde = Object.keys(y.S).filter(function (k) { return a.S[k]; }).length; y.neuf = Object.keys(y.S).length - y.garde; y.parti = Object.keys(a.S).length - y.garde; return y; }
  /** « 2026 », ou « 2022 à 2026 » pour toutes les années. */
  function periode(b, ex) { return ex === 'T' ? b.finis[0] + ' à ' + b.finis[b.finis.length - 1] : String(ex); }
  /** Choix d'années communs aux pages Statistiques et Cartes. */
  function annees(b) { return (b.finis.length > 1 ? [['T', 'Toutes (' + periode(b, 'T') + ')']] : []).concat(b.exs.slice().reverse().map(function (x) { return [x, x + (b.cours[x] ? ' (en cours)' : '')]; })); }
  /** Écarts par structure entre deux années : [{ s, a, z, e }], du plus fort recul à la plus forte hausse. */
  function ecarts(y0, y1) { return uniq(Object.keys(y0.S).concat(Object.keys(y1.S))).map(function (k) { var a = (y0.S[k] || {}).m || 0, z = (y1.S[k] || {}).m || 0; return { s: +k, a: a, z: z, e: z - a }; }).sort(function (x, y) { return x.e - y.e; }); }
  function unite(u, v) { if (v == null) return '—'; if (u === 'p') return R.pct(v); if (u === 'e') return R.eur(Math.round(v)); if (u === 'd') return R.nombre(Math.round(v * 10) / 10, 1).replace(/0$/, ''); if (u === 'x') return '×\u00a0' + R.nombre(Math.round(v * 10) / 10, 1).replace(/0$/, ''); return R.nombre(Math.round(v)); }
  /** Série d'un indicateur : valeurs figées, sinon valeurs recalculées. */
  function serie(b, i) { var S = {}; uniq(b.pratique.map(function (x) { return x.Annee; }).concat(b.finis)).forEach(function (ex) { b._mes = b._mes || {}; var m = b._mes[ex] = b._mes[ex] || mesures(b, ex); if (m[i.Code] != null) S[ex] = { v: m[i.Code] }; }); b.mesures.forEach(function (x) { if (x.Indicateur === i.id && x.Valeur != null) S[x.Exercice] = { v: x.Valeur, fige: 1 }; }); return Object.keys(S).map(Number).sort().map(function (ex) { return { ex: ex, v: S[ex].v, fige: S[ex].fige }; }); }
  return { flux: flux, periode: periode, annees: annees, evolution: evolution, ecarts: ecarts, derniere: derniere, niveaux: niveaux, TABLES: TABLES, base: base, charger: charger, sel: sel, som: som, uniq: uniq, detail: detail, agrege: agrege, total: total, IND: IND, fmt: fmt, bornes: bornes, classe: classe, mediane: mediane, disciplines: disciplines, multi: multi, parStructure: parStructure, tranches: tranches, concentration: concentration, bilans: R.bilans, mesures: mesures, unite: unite, serie: serie, cant: cant };
})();
if (typeof module !== 'undefined') module.exports = A;
