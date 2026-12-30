/* Règles de calcul et de contrôle. Ni lecture ni écriture ici : ce bloc se teste seul (tests/regles.js). */
var R = (function () {
  var NB = '\u00a0';
  function sa(t) { return String(t == null ? '' : t).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase(); }
  function cle(t) { return sa(t).replace(/œ/g, 'oe').replace(/[^a-z0-9]+/g, ''); }
  function rond(n) { return Math.round((n + 1e-9) * 100) / 100; }
  function nombre(n, centimes) {
    n = Number(n) || 0; var ent = !centimes && Math.abs(n - Math.round(n)) < 0.005;
    var p = Math.abs(n).toFixed(ent ? 0 : 2).split('.');
    return (n < 0 ? '−' : '') + p[0].replace(/\B(?=(\d{3})+(?!\d))/g, NB) + (p[1] ? ',' + p[1] : '');
  }
  function eur(n, centimes) { return n == null || n === '' ? '—' : nombre(n, centimes) + NB + '€'; }
  function pct(x) { return nombre(Math.round(x * 1000) / 10).replace(',00', '').replace(/(,\d)0$/, '$1') + NB + '%'; }
  var MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'];
  function dateLongue(s) { if (!s) return ''; var d = new Date(s * 1000); return (d.getUTCDate() === 1 ? '1er' : d.getUTCDate()) + ' ' + MOIS[d.getUTCMonth()] + ' ' + d.getUTCFullYear(); }
  function dateCourte(s) { if (!s) return ''; var d = new Date(s * 1000); return ('0' + d.getUTCDate()).slice(-2) + '/' + ('0' + (d.getUTCMonth() + 1)).slice(-2) + '/' + d.getUTCFullYear(); }

  /* La collectivité : une seule ligne dans la table « Organisation ». Rien de tout cela n'est écrit ailleurs dans le code. */
  var ORG = { Nom: 'La collectivité', Territoire: 'Le territoire', Type: 'Département', Assemblee: 'l’assemblée délibérante', Instance: 'commission permanente', Executif: 'le Président', Signataire: '', Entete: '', Service: 'le service des sports', Courriel: '', Telephone: '', Siret: '', Annee_licences: null, Annee_avant: null, Source_licences: 'INJEP', Logo: '' };
  /* Ce que le code général des collectivités territoriales prévoit, selon la collectivité. À relire chaque année. */
  var DROIT = {
    'Département': { quorum: 'L. 3121-14-1', repr: 1, pouvoir: 'L. 3121-16', interet: 'L. 3132-5', envoi: 12, delai: 'Dernier jour pour adresser le rapport aux élus : 12 jours avant, règle du conseil départemental (CGCT, L. 3121-19). Pour la commission permanente, vérifier le règlement intérieur.' },
    'Commune ou intercommunalité': { quorum: 'L. 2121-17', repr: 0, pouvoir: 'L. 2121-20', interet: 'L. 2131-11', envoi: 6, delai: 'Dernier jour pour convoquer : cinq jours francs avant la séance (CGCT, L. 2121-12) ; trois jours francs dans une commune de moins de 3 500 habitants (L. 2121-11).' }
  };
  function organisation(L) { var o = Object.assign({}, ORG), x = (L || [])[0] || {}; Object.keys(x).forEach(function (k) { if (rempli(x[k])) o[k] = x[k]; }); o.droit = DROIT[o.Type] || DROIT['Département']; return o; }
  /* « de » et « le » devant un nom : du Département, de la Ville, de l'Agglomération, du conseil municipal. */
  function genre(t) { t = String(t || ''); return /^[aeiouyhéèêâî]/i.test(t) ? 'l' : /^(d[ée]partement|conseil|bureau|syndicat|pays|p[ôo]le|service|pr[ée]sident|maire|vice)/i.test(t) ? 'm' : 'f'; }
  function le(t, M) { var g = genre(t), a = g === 'l' ? 'l’' : g === 'm' ? 'le ' : 'la '; return (M ? a.charAt(0).toUpperCase() + a.slice(1) : a) + t; }
  function de(t) { var g = genre(t); return (g === 'l' ? 'de l’' : g === 'm' ? 'du ' : 'de la ') + t; }
  function maj(t) { return String(t || '').replace(/^./, function (z) { return z.toUpperCase(); }); }
  /* Les nombres du règlement des aides : table « Regles ». Ces valeurs ne servent que si une ligne manque. */
  var PAR = { effectif_licencie: 3, effectif_handicap: 12, effectif_arbitre: 6, effectif_cumul: 0.5, comite_min_clubs: 3, comite_min_licencies: 100, comite_forfait: 300, comite_plancher: 600, comite_plafond_individuel: 8000, comite_plafond_collectif: 12000, comite_club_olympique: 30, comite_club_autre: 20, comite_licencie_olympique: 3, comite_licencie_autre: 2, comite_lissage: 0.2, descente_national: 0.2, descente_prenational: 0.6, section_handisport: 800, acompte: 0.7 };
  function par(b, c) { var v = (b.par || {})[c]; return v == null ? PAR[c] : v; }

  /** Textes des documents : table « Textes », rangés par document et par ordre. */
  function textes(b, doc, genre) { return (b.textes || []).filter(function (t) { return t.Document === doc && (!genre || t.Genre === genre) && (t.Texte || t.Genre); }).sort(function (x, y) { return (x.Ordre || 0) - (y.Ordre || 0) || x.id - y.id; }); }
  function texte(b, doc, genre) { return textes(b, doc, genre).map(function (t) { return t.Texte; }).filter(Boolean).join('\n'); }

  function retenu(d) { return d.Vote != null ? d.Vote : d.Propose; }
  function nomDe(d, b) { return d.Nom_annexe || (b.structures[d.Structure] || {}).Nom || ''; }
  function numeroDe(d) { return d.Num_logiciel || d.Num_depot || ''; }
  function rempli(v) { return v != null && v !== ''; }

  /* Index construits une fois par lecture de la base : les contrôles restent rapides sur un millier de dossiers. */
  /* Dans Grist, une case numérique jamais remplie vaut 0 : on la relit comme vide, sauf pour une subvention votée. */
  function propre(d) {
    ['Aide', 'Structure', 'Rapport'].forEach(function (c) { d[c] = d[c] || null; });
    ['Budget', 'Demande', 'Montant_logiciel', 'Clubs'].concat(d.Etape === 'Voté' ? [] : ['Vote', 'Propose']).forEach(function (c) { if (d[c] === 0) d[c] = null; });
    return d;
  }
  var VIDES = { Budget: null, Demande: null, Propose: null, Vote: null, Licencies: null, Licencies_handicap: null, Arbitres: null, Clubs: null, Montant_logiciel: null };
  function indexer(b) {
    b.org = organisation(b.organisation); b.par = {}; (b.regles || []).forEach(function (x) { if (x.Cle && x.Valeur != null) b.par[x.Cle] = x.Valeur; });
    b.parBudget = {}; b.parStructure = {}; b.parCredit = {};
    (b.credits || []).forEach(function (c) { if (c.Aide && c.Montant != null) (b.parCredit[c.Aide + '|' + c.Exercice] = b.parCredit[c.Aide + '|' + c.Exercice] || []).push(c); });
    b.dossiers.forEach(function (d) {
      if (d.Etape === 'Écarté') return;
      if (d.Budget >= 1000) (b.parBudget[d.Exercice + '|' + d.Budget] = b.parBudget[d.Exercice + '|' + d.Budget] || []).push(d);
      if (d.Structure) (b.parStructure[d.Structure] = b.parStructure[d.Structure] || []).push(d);
    });
    b.pub = {}; (b.aidesPub || []).forEach(function (a) { if (a.Structure) (b.pub[a.Structure] = b.pub[a.Structure] || []).push(a); });
    b.com = {}; (b.communes || []).forEach(function (c) { b.com[cle(c.Commune)] = c; });
    return b;
  }
  /* Fédération d'une discipline : le mot-clé le plus long l'emporte (« tennis de table » avant « tennis »). */
  function federation(d, b) {
    var k = cle(d.Discipline || d.Federation), m = null, n = 0; if (!k) return null;
    (b.federations || []).forEach(function (f) { String(f.Mots || '').split(' ').forEach(function (w) { if (w.length > n && w && k.indexOf(w) >= 0) { m = f; n = w.length; } }); }); return m;
  }
  /* Discipline d'un dossier pour les totaux : la fédération. « Football / américain / futsal » : le nom du club tranche, sinon le premier mot. */
  function famille(d, b) {
    var t = d.Discipline || '', f; if (/^soci/i.test(t)) return { k: 'soc', fed: null, nom: 'Sociétés sportives' };
    if (t.indexOf('/') > 0) { f = federation({ Discipline: nomDe(d, b) }, b); if (!f || !String(f.Mots || '').split(' ').some(function (w) { return w && cle(t).indexOf(w) >= 0; })) f = federation({ Discipline: t.split('/')[0] }, b); } else f = federation(d, b);
    return { k: f ? f.Code : cle(t) || 'nc', fed: f || null, nom: t || 'Non précisée' };
  }
  function detail(t, code) { var m = (';' + (t || '')).match(new RegExp(';' + code + ':(\\d+)')); return m ? +m[1] : 0; }
  /** Repères tirés des données ouvertes : ce qu'il est utile de savoir pour lire le dossier. */
  function reperes(d, b) {
    var L = [], s = b.structures[d.Structure] || {}, f = federation(d, b), c = b.com[cle(s.Commune)], P = (b.pub[d.Structure] || []).filter(function (x) { return x.Annee >= d.Exercice - 2; }), a = b.aides[d.Aide] || {}, pl = function (n, m, p) { return nombre(n) + '\u00a0' + (n > 1 ? p || m + 's' : m); };
    if (P.length) { var tot = P.reduce(function (x, y) { return x + (y.Montant || 0); }, 0); L.push({ k: 'fin', t: 'Autres aides publiques connues : ' + eur(rond(tot)), v: P.slice(0, 5).map(function (x) { return x.Financeur + ' ' + x.Annee + ' : ' + eur(x.Montant) + (x.Objet ? ', ' + x.Objet.slice(0, 90) : ''); }), s: 'Autres financeurs publics, données ouvertes' }); }
    if (f) {
      var v = [pl(f.Clubs, 'club') + ' et ' + pl(f.Licences, 'licence') + ' sur le territoire' + (f.Licences ? ', dont ' + pct(f.Femmes || 0) + ' de femmes et ' + pct(f.Moins_de_20_ans || 0) + ' de moins de 20 ans' : '') + '.'];
      if (a.Regle === 'Comité') { if (d.Clubs != null) v.push('Déclaré dans le dossier : ' + pl(d.Clubs, 'club') + ' et ' + pl(d.Licencies || 0, 'licencié') + '.'); } else if (d.Licencies > 0 && f.Licences) v.push('Le club déclare ' + pl(d.Licencies, 'licencié') + ', soit ' + pct(d.Licencies / f.Licences) + ' du total du territoire.');
      L.push({ k: 'fed', t: f.Federation, v: v, s: 'Licences et clubs ' + (f.Annee || b.org.Annee_licences || '') + ', ' + b.org.Source_licences });
    }
    if (c) { var e = f ? detail(c.Detail_equipements, f.Code) : 0, l = f ? detail(c.Detail_licences, f.Code) : 0; L.push({ k: 'com', t: c.Commune + ', ' + pl(c.Population, 'habitant'), v: [(f && e ? pl(e, 'équipement') + ' pour cette pratique, sur ' + nombre(c.Equipements) + ' équipements sportifs.' : pl(c.Equipements, 'équipement sportif', 'équipements sportifs') + '.')].concat(f && l ? [pl(l, 'habitant') + ' de la commune ' + (l > 1 ? 'ont' : 'a') + ' une licence dans cette fédération.'] : []), s: 'Équipements, licences et population : données ouvertes' }); }
    if (s.Rapprochement) L.push({ k: 'str', t: s.Nom_sirene || nomDe(d, b), v: [s.Siret ? 'SIRET ' + s.Siret + (s.Etat_sirene ? ', structure ' + s.Etat_sirene.toLowerCase() : '') : '', s.Creation ? 'Inscrite à SIRENE depuis ' + new Date(s.Creation * 1000).getUTCFullYear() + '.' : ''].filter(Boolean), propose: s.Siret ? null : s.Siret_propose, s: 'Répertoire SIRENE' });
    return L;
  }
  function memeSection(a, d) { return cle(a.Nom_annexe) === cle(d.Nom_annexe) && (!a.Discipline || !d.Discipline || cle(a.Discipline) === cle(d.Discipline)); }
  function disciplinesProches(x, d) { var a = cle(x.Discipline), c = cle(d.Discipline); return !a || !c || a.indexOf(c) >= 0 || c.indexOf(a) >= 0; }
  /** Aides votées à la structure les années précédentes, de la plus récente à la plus ancienne : [{ ex, m, lic, L: [{ a, m, n }] }]. */
  function passe(d, b) {
    var P = {}; (b.parStructure[d.Structure] || []).forEach(function (x) { if (x.id === d.id || x.Exercice >= d.Exercice || !(retenu(x) > 0)) return; var y = P[x.Exercice] = P[x.Exercice] || { ex: x.Exercice, m: 0, lic: 0, A: {} }, a = y.A[x.Aide] = y.A[x.Aide] || { a: b.aides[x.Aide] || {}, m: 0, n: 0 }; y.m += retenu(x); a.m += retenu(x); a.n++; if ((b.aides[x.Aide] || {}).Regle === 'Effectifs') y.lic += x.Licencies || 0; });
    return Object.keys(P).map(function (k) { var y = P[k]; y.L = Object.keys(y.A).map(function (i) { return y.A[i]; }).sort(function (u, v) { return v.m - u.m; }); return y; }).sort(function (u, v) { return v.ex - u.ex; });
  }
  /* Ce qui a été voté l'année précédente pour la même aide. */
  function precedent(d, b) {
    var L = (b.parStructure[d.Structure] || []).filter(function (x) { return x.Aide === d.Aide && x.Exercice === d.Exercice - 1 && x.Vote != null; });
    if (L.length > 1) L = L.filter(function (x) { return memeSection(x, d); });
    return L.length === 1 ? L[0].Vote : null;
  }
  /* Barème de l'exercice : celui de l'année, sinon le dernier voté avant. Une ligne sans exercice vaut pour toutes les années, sauf si une ligne de l'année porte sur la même chose. */
  function baremesDe(aide, ex, b) {
    var L = b.baremes.filter(function (x) { return x.Aide === aide; }), an = L.reduce(function (m, x) { return x.Exercice && x.Exercice <= ex ? Math.max(m, x.Exercice) : m; }, 0);
    var J = L.filter(function (x) { return x.Exercice === an; }), k = function (x) { return cle(x.Discipline) + '|' + cle(x.Niveau); }, D = {}; if (an) J.forEach(function (x) { D[k(x)] = 1; });
    return (an ? J : []).concat(L.filter(function (x) { return !x.Exercice && !D[k(x)]; }));
  }
  function ligneBareme(d, b, niveau) {
    var L = baremesDe(d.Aide, d.Exercice, b), n = cle(niveau || d.Niveau), s = cle(d.Discipline);
    var J = L.filter(function (x) { return cle(x.Niveau) === n && cle(x.Discipline) === s; });
    if (!J.length) J = L.filter(function (x) { return cle(x.Niveau) === n && !cle(x.Discipline); });
    return J[0] || null;
  }
  /* Aide aux effectifs : le montant est divisé par deux si la structure a une subvention de fonctionnement la même année. */
  function fonctionnementDe(d, b) {
    var T = b.parStructure[d.Structure] || [], sections = T.filter(function (x) { return x.Aide === d.Aide && x.Exercice === d.Exercice; }).length > 1;
    return T.filter(function (x) {
      var a = b.aides[x.Aide] || {};
      return x.id !== d.id && x.Exercice === d.Exercice && a.Famille === 'Fonctionnement' && a.Regle !== 'Effectifs' && a.Regle !== 'Forfait' && retenu(x) > 0 && (!sections || disciplinesProches(x, d));
    })[0] || null;
  }

  /** Montant prévu par la règle de l'aide : { montant, sens: 'montant' | 'maximum', texte, manque } */
  function calcul(d, b) {
    var a = b.aides[d.Aide]; if (!a) return { montant: null, manque: 'Choisir l’aide pour obtenir le calcul.' };
    var co = a.Coefficient_exercice && a.Coefficient_exercice !== d.Exercice ? 1 : a.Coefficient || 1, suite = co !== 1 ? ' × coefficient ' + nombre(co) : '', m, t;
    if (a.Regle === 'Forfait') return { montant: a.Forfait, sens: 'montant', texte: 'Forfait de ' + eur(a.Forfait) };
    if (a.Regle === 'Pourcentage') {
      if (!rempli(d.Demande)) return { montant: null, manque: 'Il manque la dépense (devis).' };
      m = d.Demande * a.Taux; t = pct(a.Taux) + ' de ' + eur(d.Demande);
      if (a.Plafond && m > a.Plafond) { m = a.Plafond; t += ', ramené au plafond de ' + eur(a.Plafond); }
      return { montant: Math.round(m * co), sens: 'montant', texte: t + suite };
    }
    if (a.Regle === 'Barème') {
      if (!d.Niveau) return { montant: null, manque: 'Il manque le niveau ou le type pour lire le barème.' };
      /* Descente : le calcul part du niveau quitté (baisses : table « Regles »). */
      var de = /descente/i.test(d.Situation || ''), prn = /pré-national/i.test(d.Situation || ''); if (de && !d.Niveau_avant) return { montant: null, manque: 'Il manque le niveau avant la descente : le calcul part de ce niveau.' };
      var l = ligneBareme(d, b, de ? d.Niveau_avant : null); if (!l) return { montant: null, manque: 'Aucune ligne de barème ' + d.Exercice + ' pour « ' + (d.Discipline ? d.Discipline + ' · ' : '') + (de ? d.Niveau_avant : d.Niveau) + ' ».' };
      if (l.Taux) {
        if (!d.Budget) return { montant: null, manque: 'Il manque le budget pour appliquer ' + pct(l.Taux) + '.' };
        m = d.Budget * l.Taux; t = pct(l.Taux) + ' du budget de ' + eur(d.Budget);
        if (l.Plafond && m > l.Plafond) { m = l.Plafond; t += ', limité à ' + eur(l.Plafond); }
        else if (l.Plancher && m < l.Plancher) { m = l.Plancher; t += ', relevé au plancher de ' + eur(l.Plancher); }
      } else { m = l.Montant; t = 'Barème ' + (l.Discipline ? l.Discipline + ', ' : '') + l.Niveau + (l.Precision ? ' (' + l.Precision + ')' : '') + ' : ' + eur(l.Montant); }
      if (de) { var ba = par(b, prn ? 'descente_prenational' : 'descente_national'); m *= 1 - ba; t += ' − ' + pct(ba) + (prn ? ' (descente en pré-national, première année)' : ' (première année de descente)'); }
      if (/handisport/i.test(d.Situation || '')) { m = m * co + par(b, 'section_handisport'); co = 1; t += suite + ' + ' + eur(par(b, 'section_handisport')) + ' (section handisport ou sport adapté)'; suite = ''; }
      return { montant: Math.round(m * co), sens: l.Sens === 'Un maximum' ? 'maximum' : 'montant', texte: t + suite, valide: l.Valide };
    }
    if (a.Regle === 'Effectifs') {
      if (!rempli(d.Licencies) && !rempli(d.Licencies_handicap)) return { montant: null, manque: 'Il manque le nombre de licenciés.' };
      var T = baremesDe(d.Aide, d.Exercice, b), f = [cle(d.Discipline), cle(d.Federation)];
      /* Tarifs de base : ceux du barème de l'année s'il les donne, sinon la table « Regles ». */
      var base = function (m1, v) { return T.reduce(function (r, x) { return !cle(x.Discipline) && cle(x.Niveau) === m1 && x.Montant ? x.Montant : r; }, v); }, taux = base('licencie', par(b, 'effectif_licencie'));
      T.forEach(function (x) { var k = cle(x.Discipline); if (k && f.some(function (y) { return y && (y === k || (k.length > 5 && y.indexOf(k) >= 0)); })) taux = x.Montant; });
      var L = d.Licencies || 0, H = d.Licencies_handicap || 0, A = d.Arbitres || 0, F = fonctionnementDe(d, b);
      var ph = base('licencieensituationdehandicap', par(b, 'effectif_handicap')), pa = base('arbitreofficiel', par(b, 'effectif_arbitre')), cu = par(b, 'effectif_cumul'); m = L * taux + H * ph + A * pa;
      t = L + ' × ' + eur(taux) + (H ? ' + ' + H + ' × ' + eur(ph) : '') + (A ? ' + ' + A + ' × ' + eur(pa) : '');
      if (F) { m *= cu; t = '(' + t + ')' + (cu === 0.5 ? ' ÷ 2' : ' × ' + nombre(cu)) + ', car une subvention de fonctionnement est déjà accordée en ' + d.Exercice; }
      return { montant: rond(m * co), sens: 'montant', texte: t + suite, moitie: !!F };
    }
    if (a.Regle === 'Comité') {
      if (cle(d.Niveau).indexOf('transversale') >= 0) return { montant: null, manque: 'Structure transversale : hors calcul forfaitaire, montant à proposer au cas par cas.' };
      if (!rempli(d.Clubs) || !rempli(d.Licencies)) return { montant: null, manque: 'Il manque le nombre de clubs ou de licenciés.' };
      var mc = par(b, 'comite_min_clubs'), ml = par(b, 'comite_min_licencies'), fo = par(b, 'comite_forfait'); if (d.Clubs < mc || d.Licencies < ml) return { montant: fo, sens: 'montant', texte: 'Moins de ' + mc + ' clubs ou de ' + ml + ' licenciés : forfait de ' + eur(fo) };
      if (!d.Niveau) return { montant: null, manque: 'Il manque le type de fédération.' };
      var ol = cle(d.Niveau).indexOf('olympique') === 0, co2 = cle(d.Niveau).indexOf('collectif') >= 0, max = par(b, co2 ? 'comite_plafond_collectif' : 'comite_plafond_individuel'), mi = par(b, 'comite_plancher'), xc = par(b, ol ? 'comite_club_olympique' : 'comite_club_autre'), xl = par(b, ol ? 'comite_licencie_olympique' : 'comite_licencie_autre'), li = par(b, 'comite_lissage');
      var p = Math.min(max, Math.max(mi, d.Clubs * xc + d.Licencies * xl)), av = precedent(d, b);
      t = d.Clubs + ' clubs × ' + eur(xc) + ' + ' + d.Licencies + ' licenciés × ' + eur(xl) + ', entre ' + eur(mi) + ' et ' + eur(max) + ' = ' + eur(p);
      if (av == null) return { montant: Math.round(p), sens: 'maximum', texte: t + '. Pas de montant ' + (d.Exercice - 1) + ' dans la base : vérifier ce que le règlement prévoit pour une première demande.' };
      m = li > 0 ? Math.min(Math.max(p, av * (1 - li)), av * (1 + li)) : p; if (m !== p) t += '. Lissage : ' + eur(av) + (p < av ? ' − ' : ' + ') + pct(li);
      return { montant: Math.round(m), sens: 'montant', texte: t };
    }
    return { montant: null, manque: 'Aide au cas par cas : montant à proposer par l’instructeur.' };
  }

  function objetModele(d, b) {
    var a = b.aides[d.Aide] || {}; if (!a.Modele_objet) return '';
    return a.Modele_objet.replace(/\{annee\}/g, d.Exercice || '').replace(/ - \{niveau\}/g, d.Niveau ? ' - ' + d.Niveau : '').replace(/\{niveau\}/g, d.Niveau || '').trim() + (/descente/i.test(d.Situation || '') && /\{niveau\}/.test(a.Modele_objet) ? ' - 1ère année de descente' : '');
  }
  /** Pièces attendues qu'un fichier joint sur la plateforme semble couvrir, d'après le titre du champ. Le fichier reste à ouvrir. */
  var VIDEMOT = /^(de|du|des|la|le|les|un|une|et|ou|au|aux|en|pour|par|sur|dernier|derniere|votre|association|demande|fiche|document|copie)$/;
  function racines(t) { return sa(t).split(/[^a-z0-9]+/).filter(function (m) { return m.length > 1 && !VIDEMOT.test(m); }).map(function (m) { return m.slice(0, 5); }); }
  function piecesDeposees(d, b) {
    var T = String(d.Pieces_deposees || '').split('\n').filter(function (l) { return / : \d+ fichier/.test(l); }).map(function (l) { return racines(l.replace(/ : \d+ fichiers?$/, '')); });
    return T.length ? ((b.aides[d.Aide] || {}).Pieces || []).filter(function (p) { var m = racines(p).filter(function (x) { return x !== 'pv'; }); return m.length && T.some(function (t) { var n = m.filter(function (x) { return t.indexOf(x) >= 0; }).length; return n / m.length >= 0.6; }); }) : [];
  }
  function piecesManquantes(d, b) { var a = b.aides[d.Aide] || {}; return (a.Pieces || []).filter(function (p) { return (d.Pieces || []).indexOf(p) < 0; }); }

  /* Fédérations dont le comité départemental dépose une seule demande pour tous ses clubs . */
  function parComite(d) { var t = sa((d.Discipline || '') + ' ' + (d.Federation || '')), m = [['UFOLEP', /ufolep|oeuvres laiques|œuvres laiques/], ['FSCF', /fscf|culturelle de france/], ['FSGT', /fsgt|gymnique du travail/], ['USEP', /\busep\b|1er degre|premier degre/], ['UGSEL', /ugsel|enseignement libre/], ['UNSS', /unss|sport scolaire/], ['FFSU', /ffsu|universitaire/]].filter(function (x) { return x[1].test(t); })[0]; return m ? m[0] : null; }
  /* Licenciés de la même structure, même discipline, l'année précédente. */
  function precedentLic(d, b) { var L = (b.parStructure[d.Structure] || []).filter(function (x) { return x.Aide === d.Aide && x.Exercice === d.Exercice - 1 && x.Licencies != null && x.id !== d.id; }), M = L.filter(function (x) { return disciplinesProches(x, d); }); if (L.length > 1) L = M.filter(function (x) { return memeSection(x, d); }); else L = M; return L.length === 1 ? (L[0].Licencies || 0) + (L[0].Licencies_handicap || 0) : null; }
  /** Points à regarder sur un dossier. niv : 'bloquant' (empêche le rapport), 'verifier' (à confirmer par l'instructeur), 'info'. */
  function controles(d, b) {
    var C = [], a = b.aides[d.Aide], prot = a && a.Donnees_protegees, eff = a && a.Regle === 'Effectifs';
    var P = function (code, niv, titre, detail, lien) { C.push({ code: code, niv: niv, titre: titre, detail: detail || '', lien: lien }); };
    if (d.Etape === 'Écarté') return C;
    if (!a) P('AIDE', 'bloquant', 'Aide non précisée');
    if (!d.Structure) P('STRUCTURE', 'bloquant', 'Structure non précisée');
    if (!a) return C;
    var c = calcul(d, b), m = d.Propose, av = precedent(d, b);
    if (!eff && a.Regle !== 'Comité' && !rempli(d.Demande)) P('DEMANDE', 'bloquant', 'Montant sollicité absent');
    if (!eff && !prot && !d.Budget) P('BUDGET', 'verifier', 'Budget absent', 'Il figure dans l’annexe et sert aux plafonds.');
    if (d.Etape === 'Proposé' && !(m > 0)) P('PROPOSE', 'bloquant', 'Aucun montant proposé');
    if (!eff && !d.Objet) P('OBJET', 'bloquant', 'Description pour l’annexe absente');
    if (d.Budget >= 1000 && !prot) {
      var J = (b.parBudget[d.Exercice + '|' + d.Budget] || []).filter(function (x) { return x.id !== d.id && x.Structure !== d.Structure; })[0];
      if (J) P('BUDGET_IDENTIQUE', 'verifier', 'Même budget qu’une autre structure', eur(d.Budget) + ' figure aussi pour ' + nomDe(J, b) + (numeroDe(J) ? ' (' + numeroDe(J) + ')' : '') + '. Erreur de copie ?', J.id);
    }
    if (/^traite/.test(sa(d.Etat_depot || '')) && d.Etape !== 'Voté') P('DEJA_TRAITE', 'verifier', 'Déjà traité sur la plateforme', 'L’export ne dit pas si le dossier a été accepté, refusé ou classé sans suite : le vérifier sur la plateforme.');
    if (d.Budget && d.Demande > d.Budget) P('DEMANDE_BUDGET', 'verifier', 'Demande supérieure au budget', eur(d.Demande) + ' demandés pour un budget de ' + eur(d.Budget) + '.');
    if (m > 0) {
      if (!eff && rempli(d.Demande) && m > d.Demande && a.Regle !== 'Pourcentage') P('PROPOSE_DEMANDE', 'verifier', 'Proposition supérieure à la demande', eur(m) + ' proposés pour ' + eur(d.Demande) + ' demandés.');
      if (a.Part_max_budget && d.Budget && m > d.Budget * a.Part_max_budget + 0.5) P('PART_BUDGET', 'verifier', 'Au-delà de ' + pct(a.Part_max_budget) + ' du budget', eur(m) + ' représentent ' + pct(m / d.Budget) + ' de ' + eur(d.Budget) + ' : le maximum serait ' + eur(Math.floor(d.Budget * a.Part_max_budget)) + '.');
      if (c.montant != null && c.sens === 'maximum' && m > c.montant) P('MAXIMUM', 'verifier', 'Au-delà du maximum de l’aide', eur(m) + ' pour un maximum de ' + eur(c.montant) + '.');
      if (c.montant != null && c.sens === 'montant' && Math.abs(m - c.montant) >= (eff ? 0.01 : 1)) P('ECART', 'verifier', 'Montant différent du calcul', eur(m) + ' au lieu de ' + eur(c.montant) + ' (' + c.texte + ').');
      if (av > 0 && !eff && Math.abs(m - av) / av > 0.3) P('VARIATION', 'info', (m > av ? 'Hausse' : 'Baisse') + ' de ' + pct(Math.abs(m - av) / av) + ' en un an', eur(av) + ' en ' + (d.Exercice - 1) + ', ' + eur(m) + ' proposés.');
    }
    if (m > 0 && m <= 23000 && !eff) { var cu = (b.parStructure[d.Structure] || []).reduce(function (s, x) { return s + (x.id !== d.id && x.Exercice === d.Exercice ? retenu(x) || 0 : 0); }, m); if (cu > 23000) P('CUMUL', 'info', 'Cumul de l’année : ' + eur(rond(cu)), 'Au-delà de 23 000 € par an pour une même structure, une convention est obligatoire.'); }
    if (a.Regle === 'Barème' && /(1|premiere)[a-z]* annee de descente/.test(sa(String(d.Objet || '') + ' ' + String(d.Niveau || ''))) && !/descente/i.test(d.Situation || '')) P('DESCENTE', 'verifier', 'Descente citée, situation non précisée', 'Première année de descente : −' + pct(par(b, 'descente_national')) + ' au niveau national, −' + pct(par(b, 'descente_prenational')) + ' en pré-national.');
    if (c.montant == null && ['Barème', 'Effectifs', 'Comité', 'Pourcentage'].indexOf(a.Regle) >= 0) P('CALCUL', 'verifier', 'Calcul impossible', c.manque);
    if (eff && d.Etape !== 'Voté') {
      var nm = sa(nomDe(d, b)), li = (d.Licencies || 0) + (d.Licencies_handicap || 0), pl2 = function (n, w) { return nombre(n) + ' ' + w + (n > 1 ? 's' : ''); };
      /* Les déclarations des clubs sont rapprochées des états tenus par les fédérations. */
      if (d.Etat_source) {
        var K = [['Licencies', 'Etat_licencies', 'licencié'], ['Licencies_handicap', 'Etat_handicap', 'licencié en situation de handicap'], ['Arbitres', 'Etat_arbitres', 'arbitre']].filter(function (k) { return d[k[1]] != null && d[k[1]] !== (d[k[0]] || 0); });
        if (d.Etat_licencies == null) P('ETAT_ABSENT', 'verifier', 'Club absent de l’état de la fédération', 'Fichier lu : ' + d.Etat_source + '. Club affilié ? autre nom ?');
        else if (K.length) P('ETAT_ECART', 'verifier', 'Déclaration différente de l’état de la fédération', K.map(function (k) { return pl2(d[k[0]] || 0, k[2]) + ' déclaré' + ((d[k[0]] || 0) > 1 ? 's' : '') + ', ' + nombre(d[k[1]]) + ' dans l’état'; }).join(' ; ') + '. Vérifier auprès du club ou du comité, et garder le bon nombre.');
      }
      var pr = precedentLic(d, b); if (pr != null && d.Etat_licencies == null && Math.abs(li - pr) >= 20 && Math.abs(li - pr) / Math.max(pr, 1) > 0.3) P('LICENCES', 'verifier', 'Licenciés : ' + (li > pr ? '+' : '−') + pct(Math.abs(li - pr) / Math.max(pr, 1)) + ' en un an', nombre(pr) + ' en ' + (d.Exercice - 1) + ', ' + nombre(li) + ' déclarés.');
      if (/\bcorpo|entreprise|\bcse\b|personnel (de|du|des)\b/.test(nm)) P('CORPORATIF', 'verifier', 'Club d’entreprise ?', 'Beaucoup de règlements excluent les clubs corporatifs : relire celui de la collectivité.');
      var fc = parComite(d); if (fc && !/comite|depart|district|ligue|national/.test(nm)) P('COMITE', 'verifier', 'Club affilié à ' + fc, 'Le comité départemental dépose souvent une seule demande pour tous ses clubs : vérifier que ces licenciés ne sont pas comptés deux fois.');
    }
    if (eff && !(b.structures[d.Structure] || {}).Canton) P('CANTON', 'bloquant', 'Canton absent', 'L’annexe est rangée par canton : à compléter dans la fiche.');
    if ((a.Par_discipline || eff) && !d.Discipline) P('DISCIPLINE', 'bloquant', 'Discipline absente', 'L’annexe est rangée par discipline.');
    if (eff && d.Discipline) {
      var nk = cle(nomDe(d, b)), dk = cle(d.Discipline), S = ['basket', 'volley', 'handball', 'badminton', 'petanque', 'rugby', 'natation', 'karate', 'football', 'tennisdetable'];
      var trouve = S.filter(function (s) { return nk.indexOf(s) >= 0; })[0];
      if (trouve && dk.indexOf(trouve) < 0) P('DISCIPLINE_NOM', 'verifier', 'Discipline différente du nom', '« ' + nomDe(d, b) + ' » est classé en « ' + d.Discipline + ' ».');
    }
    var an = String(d.Objet || '').match(/20\d\d/g);
    if (an && an.indexOf(String(d.Exercice)) < 0) P('ANNEE', 'verifier', 'Année à vérifier dans la description', 'Le texte cite ' + an.filter(function (x, i) { return an.indexOf(x) === i; }).join(', ') + ' et jamais ' + d.Exercice + '.');
    var mots = sa(d.Objet).split(/[^a-z0-9]+/), rep = mots.filter(function (x, i) { return x && x.length > 1 && x === mots[i + 1] && !/^\d+$/.test(x); })[0];
    if (rep) P('REPETITION', 'info', 'Mot répété dans la description', '« ' + rep + ' ' + rep + ' »');
    if (!a.Plusieurs) {
      var D = (b.parStructure[d.Structure] || []).filter(function (x) { return x.id !== d.id && x.Aide === d.Aide && x.Exercice === d.Exercice && memeSection(x, d); })[0];
      if (D) P('DOUBLON', 'verifier', 'Autre dossier de la même structure', 'Dossier ' + (numeroDe(D) || 'sans numéro') + ' : ' + (D.Objet || 'sans description') + '.', D.id);
    }
    if (d.Origine !== 'Reprise') {
      var pm = piecesManquantes(d, b); if (pm.length && d.Etape !== 'Voté') P('PIECES', 'verifier', pm.length + ' pièce' + (pm.length > 1 ? 's' : '') + ' non pointée' + (pm.length > 1 ? 's' : ''), pm.join(', ') + '.');
      if (a.Date_limite && d.Date_depot && d.Date_depot > a.Date_limite) P('DELAI', 'verifier', 'Déposé après la date limite', 'Déposé le ' + dateCourte(d.Date_depot) + ', limite le ' + dateCourte(a.Date_limite) + '.');
    }
    var fd = a.Regle === 'Comité' && d.Clubs > 0 ? federation(d, b) : null; if (fd && fd.Clubs && Math.abs(d.Clubs - fd.Clubs) / fd.Clubs > 0.25) P('CLUBS_FEDE', 'info', 'Nombre de clubs éloigné des chiffres nationaux', nombre(d.Clubs) + ' déclarés, ' + nombre(fd.Clubs) + ' recensés dans les chiffres nationaux.');
    if ((b.structures[d.Structure] || {}).Siret && /^Cess/.test(b.structures[d.Structure].Etat_sirene || '')) P('CESSEE', 'verifier', 'Structure cessée dans SIRENE', b.structures[d.Structure].Etat_sirene + '. Demander le SIRET à jour.');
    if (/refus|sans suite/i.test(d.Etat_depot || '')) P('ETAT', 'verifier', 'Dossier « ' + d.Etat_depot + ' » sur la plateforme', 'Il est pourtant encore instruit ici.');
    if (d.Montant_logiciel != null && retenu(d) != null && Math.abs(d.Montant_logiciel - retenu(d)) >= 0.01) P('LOGICIEL', 'verifier', 'Montant différent dans le logiciel', eur(d.Montant_logiciel) + ' dans le logiciel, ' + eur(retenu(d)) + ' ici.');
    var V = String(d.Verifies || '').split(';');
    C.forEach(function (x) { x.fait = x.niv === 'verifier' && V.indexOf(x.code) >= 0; });
    return C;
  }
  /* Une subvention votée ne se rediscute plus ici : aucun point n'est affiché. */
  function ouverts(d, b) { return d.Etape === 'Voté' ? [] : controles(d, b).filter(function (x) { return x.niv === 'bloquant' || (x.niv === 'verifier' && !x.fait); }); }
  function modalite(d, b) { var s = (b.aides[d.Aide] || {}).Seuil_deux_fois, m = retenu(d); return m > 0 ? (s && m >= s ? 'En deux fois' : 'En une fois') : ''; }

  /** Crédits d'une action avant ce rapport : crédits ouverts ± virements datés d'avant la séance − ce qui a été voté plus tôt dans l'année. */
  function disponible(code, r, b) {
    var ids = {}, ouvert = null; Object.keys(b.aides).forEach(function (i) { var a = b.aides[i]; if (a.Code_action === code) { ids[a.id] = 1; (b.parCredit[a.id + '|' + r.Exercice] || []).forEach(function (c) { if (!c.Date || !r.Date_CP || c.Date <= r.Date_CP) ouvert = rond((ouvert || 0) + c.Montant); }); } });
    if (ouvert == null) return null;
    b.dossiers.forEach(function (d) {
      if (!ids[d.Aide] || d.Exercice !== r.Exercice || !d.Rapport || d.Rapport === r.id || d.Vote == null) return;
      var x = b.rapports[d.Rapport]; if (x && (x.Date_CP || 0) <= (r.Date_CP || Infinity)) ouvert -= d.Vote;
    });
    return rond(ouvert);
  }
  var triNom = function (b) { return function (x, y) { return nomDe(x, b).localeCompare(nomDe(y, b), 'fr'); }; };

  /** Contenu d'un rapport, tel qu'il sera écrit : actions, rubriques, totaux, réductions, points qui restent. */
  function contenu(r, b) {
    var D = b.dossiers.filter(function (d) { return d.Rapport === r.id && d.Etape !== 'Écarté'; }), par = {};
    D.forEach(function (d) { (par[d.Aide] = par[d.Aide] || []).push(d); });
    var aides = Object.keys(par).map(function (i) { return b.aides[i]; }).filter(Boolean).sort(function (x, y) { return (x.Ordre || 99) - (y.Ordre || 99); });
    var somme = function (L) { return rond(L.reduce(function (s, d) { return s + (retenu(d) || 0); }, 0)); }, actions = [];
    aides.forEach(function (a) {
      var act = actions.filter(function (x) { return a.Code_action && x.code === a.Code_action; })[0];
      if (!act) { act = { code: a.Code_action, aide: a, rubriques: [], total: 0, nb: 0, disponible: disponible(a.Code_action, r, b) }; actions.push(act); }
      var L = par[a.id].slice().sort(triNom(b)); act.rubriques.push({ aide: a, dossiers: L, total: somme(L) }); act.total = rond(act.total + somme(L)); act.nb += L.length;
    });
    var red = b.reductions.filter(function (x) { return x.Rapport === r.id; }).map(function (x) { var d = b.dossiersId[x.Dossier] || {}; return { r: x, d: d, aide: b.aides[d.Aide] || {}, vote: b.rapports[d.Rapport] || {} }; });
    return { actions: actions, dossiers: D, total: somme(D), reductions: red, totalReductions: rond(red.reduce(function (s, x) { return s + (x.r.Montant || 0); }, 0)), effectifs: D.length > 0 && D.every(function (d) { return (b.aides[d.Aide] || {}).Regle === 'Effectifs'; }) };
  }
  /** Ce qui empêche ou fragilise le rapport. */
  function pointsRapport(r, b) {
    var k = contenu(r, b), P = [];
    if (r.Etat === 'Voté') return P;
    k.actions.forEach(function (x) {
      if (x.disponible == null) P.push({ niv: 'verifier', t: 'Crédits non renseignés', d: x.aide.Intitule });
      else if (x.total > x.disponible) P.push({ niv: 'bloquant', t: 'Crédits dépassés de ' + eur(rond(x.total - x.disponible)), d: x.aide.Intitule + ' : ' + eur(x.total) + ' proposés, ' + eur(x.disponible) + ' disponibles.' });
      if (!x.code) P.push({ niv: 'bloquant', t: 'Action budgétaire absente', d: x.aide.Intitule || x.aide.Nom_court });
    });
    k.dossiers.forEach(function (d) { ouverts(d, b).forEach(function (o) { P.push({ niv: o.niv, t: o.titre, d: nomDe(d, b) + (o.detail ? ' : ' + o.detail : ''), id: d.id }); }); if (!d.Num_logiciel && !k.effectifs) P.push({ niv: 'verifier', t: 'N° du logiciel absent', d: nomDe(d, b) + ' : l’annexe affichera le numéro de dépôt.', id: d.id }); });
    [['Date_CP', 'Date de la séance'], ['Numero', 'N° du rapport'], ['Commission', 'Commission préalable'], ['Dates_commission', 'Date de la commission préalable'], ['Session_conventions', 'Date d’approbation du modèle de convention']].forEach(function (c) { if (!r[c[0]] && !(c[0] === 'Session_conventions' && k.effectifs)) P.push({ niv: 'verifier', t: c[1] + ' : à compléter', d: 'Le Word affichera un passage surligné.' }); });
    return P;
  }
  /** Empreinte d'un rapport : change dès qu'un montant, une description ou un dossier change. */
  function empreinte(r, b) {
    var k = contenu(r, b), t = [r.Date_CP, r.Numero].concat(k.dossiers.map(function (d) { return [d.id, retenu(d), nomDe(d, b), d.Objet, d.Budget, d.Demande, d.Num_logiciel, d.Discipline].join('|'); }).sort(), k.reductions.map(function (x) { return [x.r.Dossier, x.r.Montant].join('|'); }).sort()).join('\n'), h = 5381, i;
    for (i = 0; i < t.length; i++) h = ((h * 33) ^ t.charCodeAt(i)) >>> 0;
    return ('0000000' + h.toString(36)).slice(-6).toUpperCase();
  }
  /** Élus liés à une structure du rapport (article L. 3132-5 du CGCT ; désignation par le Département : article L. 1111-6). */
  function deports(k, b) {
    var P = {}; k.dossiers.forEach(function (d) { (b.elus || []).forEach(function (e) { if (e.Structure && e.Structure === d.Structure && e.Elu) { var c = e.Elu + '|' + (e.Qualite || ''); (P[c] = P[c] || { elu: e.Elu, qualite: e.Qualite || 'Qualité à préciser', designe: /désign/i.test(e.Qualite || ''), dossiers: [] }).dossiers.push(d); } }); });
    return Object.keys(P).map(function (c) { return P[c]; }).sort(function (x, y) { return x.designe - y.designe || x.elu.localeCompare(y.elu, 'fr'); });
  }
  /** Structures dont le cumul de l'année dépasse 23 000 € : convention obligatoire (loi du 12 avril 2000, article 10 ; seuil annuel). */
  function conventions(k, r, b) {
    var V = {}; return k.dossiers.filter(function (d) { return d.Structure && !V[d.Structure] && (V[d.Structure] = 1); }).map(function (d) {
      var D = (b.parStructure[d.Structure] || []).filter(function (x) { var q = b.rapports[x.Rapport]; return x.Exercice === r.Exercice && retenu(x) > 0 && (x.Rapport === r.id || (q && (q.Date_CP || 0) <= (r.Date_CP || Infinity))); }), ici = D.filter(function (x) { return x.Rapport === r.id; }), som = function (T) { return rond(T.reduce(function (s, x) { return s + retenu(x); }, 0)); };
      return { d: d, nom: nomDe(d, b), cumul: som(D), ici: som(ici), nb: D.length, seul: ici.some(function (x) { return retenu(x) > 23000; }) };
    }).filter(function (x) { return x.cumul > 23000; }).sort(function (x, y) { return x.seul === y.seul ? y.cumul - x.cumul : x.seul - y.seul; });
  }
  /** Caler le barème sur les crédits : total du rapport avec un coefficient, sans toucher aux montants ajustés à la main. */
  function caler(aide, r, co, b) {
    var a = b.aides[aide], A = {}; A[aide] = Object.assign({}, a, { Coefficient: co, Coefficient_exercice: r.Exercice }); var b2 = Object.assign({}, b, { aides: Object.assign({}, b.aides, A) }), L = [], tot = 0, fixe = 0;
    b.dossiers.forEach(function (d) {
      if (d.Aide !== aide || d.Rapport !== r.id || d.Etape === 'Écarté' || d.Etape === 'Voté') return;
      var c = calcul(d, b), m = d.Propose || 0; if (c.montant != null && c.sens === 'montant' && Math.abs(c.montant - m) < 1) { m = calcul(d, b2).montant; L.push({ id: d.id, m: m }); } else fixe++; tot += m;
    });
    return { total: rond(tot), L: L, fixe: fixe };
  }
  /** Coefficient le plus haut, au centième, qui tient dans les crédits. */
  function coefficient(aide, r, dispo, b) { for (var c = 100; c > 0; c--) if (caler(aide, r, c / 100, b).total <= dispo) return c / 100; return null; }

  /** Présents, absents, pouvoirs et voix d'une séance. Le quorum compte les pouvoirs dans un département, pas dans une commune (DROIT). null si la composition n'est pas dans la base. */
  function assemblee(r, b) {
    var j = r && r.Date_CP, T = (b.membres || []).filter(function (e) { return e.Nom; }); if (!j || !T.length) return null;
    var M = T.filter(function (e) { return (!e.Debut || e.Debut <= j) && (!e.Fin || e.Fin >= j); }).sort(function (x, y) { return (x.Ordre || 999) - (y.Ordre || 999) || x.id - y.id; }), I = plan(M), A = {}, P = [], pr = {};
    if (!M.length) return null; (b.absences || []).forEach(function (a) { if (a.Date_CP === j && I[a.Elu]) A[a.Elu] = a; });
    var pres = M.filter(function (e) { return !A[e.id]; }), abs = M.filter(function (e) { return A[e.id]; }).map(function (e) {
      var v = A[e.id].Pouvoir_a, p = v && I[v]; if (v && !p) P.push(e.Nom + ' : pouvoir donné à une personne qui n’est pas membre à cette date.'); else if (p && A[v]) { P.push(e.Nom + ' : pouvoir donné à ' + p.Nom + ', noté absent.'); p = null; } else if (p && pr[v]) { P.push(p.Nom + ' a reçu deux pouvoirs : un seul est permis (CGCT, ' + b.org.droit.pouvoir + ').'); p = null; } if (p) pr[v] = 1; return { elu: e, pouvoir: p || null, ligne: A[e.id] };
    }), n = abs.filter(function (x) { return x.pouvoir; }).length;
    return { membres: M, presents: pres, absents: abs, pouvoirs: n, voix: pres.length + n, quorum: pres.length + (b.org.droit.repr ? n : 0) > M.length / 2, points: P };
  }
  function plan(L) { var m = {}; L.forEach(function (x) { m[x.id] = x; }); return m; }
  /** Voix qui peuvent s'exprimer sur un rapport : présents et pouvoirs, moins les élus intéressés à une structure du rapport. */
  function voix(r, k, b) {
    var s = assemblee(r, b); if (!s) return null; var X = {}; deports(k, b).forEach(function (x) { if (!x.designe) X[cle(x.elu)] = 1; });
    var h = s.presents.filter(function (e) { return X[cle(e.Nom)]; }).length + s.absents.filter(function (x) { return x.pouvoir && X[cle(x.elu.Nom)]; }).length;
    return { salle: s, retrait: h, voix: s.voix - h };
  }
  /* Bilan attendu après versement : solde d'une aide en deux fois, manifestation, matériel, projet innovant. */
  function bilanAttendu(d, b) { if (d.Etape !== 'Voté' || !(d.Vote > 0) || b.reductions.some(function (r) { return r.Dossier === d.id && r.Montant >= d.Vote; })) return null; var a = b.aides[d.Aide] || {}; if (modalite(d, b) === 'En deux fois') return 'solde à verser'; if (a.Famille === 'Manifestation') return 'manifestation'; if (a.Regle === 'Pourcentage') return 'matériel'; if (/innov/i.test(a.Intitule || '')) return 'projet innovant'; return null; }
  function bilans(b, ex) { var B = {}; b.bilans.forEach(function (x) { B[x.Dossier] = x; }); return b.dossiers.filter(function (d) { return d.Exercice === ex && (d.Origine !== 'Reprise' || B[d.id]); /* une année reprise n'a pas de suivi des bilans */ }).map(function (d) { return { d: d, motif: bilanAttendu(d, b), b: B[d.id] || null }; }).filter(function (x) { return x.motif; }); }

  /** Montant à restituer : voté − taux × factures pour l'équipement ; tout le montant pour une manifestation annulée. */
  function restitution(d, motif, factures, b) {
    var a = b.aides[d.Aide] || {}, v = retenu(d) || 0;
    if (motif === 'Manifestation annulée') return v;
    if (motif === 'Dépenses inférieures au prévu' && a.Taux && rempli(factures)) return Math.max(0, Math.floor(v - Math.min(a.Plafond || Infinity, factures * a.Taux)));
    return null;
  }
  return { passe: passe, parComite: parComite, precedentLic: precedentLic, bilanAttendu: bilanAttendu, bilans: bilans, famille: famille, baremesDe: baremesDe, caler: caler, coefficient: coefficient, assemblee: assemblee, voix: voix, propre: propre, VIDES: VIDES, reperes: reperes, federation: federation, empreinte: empreinte, deports: deports, conventions: conventions, sa: sa, cle: cle, rond: rond, nombre: nombre, eur: eur, pct: pct, dateLongue: dateLongue, dateCourte: dateCourte, retenu: retenu, nomDe: nomDe, numeroDe: numeroDe, rempli: rempli, indexer: indexer, precedent: precedent, calcul: calcul, objetModele: objetModele, textes: textes, texte: texte, par: par, genre: genre, le: le, de: de, maj: maj, DROIT: DROIT, organisation: organisation, PAR: PAR, piecesDeposees: piecesDeposees, piecesManquantes: piecesManquantes, controles: controles, ouverts: ouverts, modalite: modalite, disponible: disponible, contenu: contenu, pointsRapport: pointsRapport, restitution: restitution, fonctionnementDe: fonctionnementDe };
})();
if (typeof module !== 'undefined') module.exports = R;
