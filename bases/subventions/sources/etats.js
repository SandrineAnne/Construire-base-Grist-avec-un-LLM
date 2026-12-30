/* États des fédérations (aide aux licenciés) : le tableau tenu par un comité, club par club, rapproché des dossiers. Rien n'est écrit ici. */
var ETATS = (function () {
  var C = R.cle;
  var CH = [['nom', 'Nom du club'], ['lic', 'Licenciés'], ['han', 'Licenciés en situation de handicap'], ['arb', 'Arbitres officiels'], ['com', 'Commune'], ['num', 'Numéro d’affiliation']];
  function devine(t) {
    var k = C(t); if (!k) return null;
    if (/arbitre|jugesarbitres|officiels?$/.test(k)) return 'arb'; if (/handicap|handi|parasport/.test(k)) return 'han'; if (/numero.*(club|affiliation|association)|^n(o|um)?(club|affiliation|association)|codeclub|affiliation/.test(k)) return 'num';
    if (/^(commune|ville|localite|siege)/.test(k)) return 'com'; if (/licenci|licence|effectif|adherent|^total/.test(k)) return 'lic'; if (/club|association|structure|raisonsociale|^nom$|^libelle$|intitule|denomination/.test(k)) return 'nom'; return null;
  }
  /** Choisit la feuille et la ligne de titres. Refuse une liste de personnes : seul un état par club est utile. */
  function preparer(F) {
    var best = null; F.forEach(function (f) { f.lignes.slice(0, 25).forEach(function (l, i) { var T = (l || []).map(devine), n = {}; T.forEach(function (t) { if (t) n[t] = 1; }); var s = Object.keys(n).length + (n.nom && n.lic ? 5 : 0); if (s && (!best || s > best.s)) best = { s: s, f: f, i: i }; }); });
    if (!best) throw new Error('aucune colonne « club » ou « licenciés » reconnue dans ce fichier');
    var T = best.f.lignes[best.i].map(function (x) { return x == null ? '' : String(x).trim(); }), K = T.map(C);
    if (K.some(function (k) { return /^prenom|datedenaissance|^neele|nele$|^naissance/.test(k); })) throw new Error('ce fichier donne une ligne par personne. Demander à la fédération un état par club, sans nom de licencié');
    var L0 = best.f.lignes.slice(best.i + 1).filter(function (l) { return l && l.some(function (x) { return x != null && x !== ''; }); }), col = {}; CH.forEach(function (c) { var J = []; T.forEach(function (t, j) { if (devine(t) === c[0]) J.push(j); }); if (!J.length) return; /* plusieurs colonnes de licenciés (hommes, femmes, total) : le total d'abord, sinon la plus grande */
      col[c[0]] = J.length === 1 ? J[0] : c[0] === 'lic' ? (J.filter(function (j) { return /total|ensemble/.test(K[j]); })[0] != null ? J.filter(function (j) { return /total|ensemble/.test(K[j]); })[0] : J.map(function (j) { return [L0.reduce(function (s, l) { return s + (nb(l[j]) || 0); }, 0), j]; }).sort(function (x, y) { return y[0] - x[0]; })[0][1]) : J[0]; });
    return { titres: T, lignes: L0, col: col };
  }
  function nb(v) { if (typeof v === 'number') return v; var x = String(v == null ? '' : v).replace(/[\s\u00a0\u202f]/g, '').replace(',', '.'); return /^\d+(\.\d+)?$/.test(x) ? +x : null; }
  /** Une ligne par club. Un club présent sur plusieurs lignes (catégories, sections) est additionné. */
  function clubs(p) {
    var M = {}, O = [], c = p.col, plus = {}; if (c.nom == null || c.lic == null) return { L: [], plus: 0 };
    p.lignes.forEach(function (l) { var n = l[c.nom] == null ? '' : String(l[c.nom]).trim(), v = nb(l[c.lic]); if (!n || v == null || /^(sous[- ]?)?total|^ensemble$/i.test(n)) return; var num = c.num == null || l[c.num] == null ? null : String(l[c.num]).trim(), k = num ? C(num) : C(n), x = M[k]; if (!x) { x = M[k] = { n: n, num: num, com: c.com == null || l[c.com] == null ? null : String(l[c.com]).trim(), lic: 0, han: c.han == null ? null : 0, arb: c.arb == null ? null : 0, i: O.length }; O.push(x); } else plus[k] = 1; x.lic += v; if (c.han != null) x.han += nb(l[c.han]) || 0; if (c.arb != null) x.arb += nb(l[c.arb]) || 0; });
    return { L: O, plus: Object.keys(plus).length };
  }
  var VIDE = { club: 1, clubs: 1, association: 1, assoc: 1, asso: 1, de: 1, du: 1, des: 1, la: 1, le: 1, les: 1, et: 1, d: 1, l: 1, en: 1, sur: 1, aux: 1, au: 1, a: 1, section: 1 }, AB = { saint: 'st', sainte: 'ste', union: 'u', sportive: 's', sportif: 's' };
  function mots(t) { return R.sa(t).replace(/['’]/g, ' ').split(/[^a-z0-9]+/).filter(function (x) { return x && !VIDE[x]; }).map(function (x) { return AB[x] || x; }).join(' ').replace(/\bu s\b/g, 'us').replace(/\b([a-z]) ([a-z])(?: ([a-z]))?\b/g, function (m, x, y, z) { return x + y + (z || ''); }).split(' ').filter(Boolean); }
  /** Rapproche l'état et les dossiers : r.sur (sûrs), r.voir (à confirmer), r.abs (dossiers absents de l'état), r.sans (clubs sans dossier). */
  function rapprocher(E, D, b) {
    var Q = {}, N = 0, poids = function (T) { N++; T.filter(function (x, i) { return T.indexOf(x) === i; }).forEach(function (x) { Q[x] = (Q[x] || 0) + 1; }); };
    var de = D.map(function (d) { var st = b.structures[d.Structure] || {}, T = [d.Nom_annexe, st.Nom, st.Nom_sirene].concat(String(st.Autres_noms || '').split(/\s*[;\n]\s*/)).filter(Boolean).map(mots); poids(T[0] || []); var m = /affiliation[^:\n]*:\s*([^\n]+)/i.exec(d.Complements || ''); return { d: d, T: T, K: T.map(function (x) { return x.join(''); }), com: C(st.Commune), num: m ? C(m[1]) : null }; });
    var ee = E.map(function (e) { var T = mots(e.n); poids(T); return { e: e, T: T, k: T.join(''), com: C(e.com), num: e.num ? C(e.num) : null }; }), w = function (x) { return Math.log(1 + N / (Q[x] || 1)); }, som = function (T) { return T.reduce(function (s, x) { return s + w(x); }, 0); };
    var note = function (x, y) { if (x.num && x.num === y.num) return 2; var m = 0; x.T.forEach(function (T, i) { if (x.K[i] === y.k) { m = Math.max(m, 1); return; } var co = T.filter(function (z, j) { return y.T.indexOf(z) >= 0 && T.indexOf(z) === j; }), s = co.length ? 2 * som(co) / (som(T) + som(y.T)) : 0; m = Math.max(m, s); }); if (m && m < 1) { var c = x.com && (y.com ? x.com === y.com : y.k.indexOf(x.com) >= 0); m = y.com && x.com && !c ? m * .75 : Math.min(.99, m + (c ? .12 : 0)); } return m; };
    var P = []; de.forEach(function (x, i) { ee.forEach(function (y, j) { var s = note(x, y); if (s >= .3) P.push([s, i, j]); }); }); P.sort(function (x, y) { return y[0] - x[0]; });
    var pd = {}, pe = {}, r = { sur: [], voir: [], abs: [], sans: [] };
    P.forEach(function (p) { if (pd[p[1]] || pe[p[2]]) return; var riv = P.reduce(function (m, q) { return q !== p && (q[1] === p[1] && !pe[q[2]] || q[2] === p[2] && !pd[q[1]]) ? Math.max(m, q[0]) : m; }, 0), ok = p[0] >= 1 && riv < p[0] || p[0] >= .72 && p[0] - riv >= .12; pd[p[1]] = pe[p[2]] = 1; r[ok ? 'sur' : 'voir'].push({ d: de[p[1]].d, e: ee[p[2]].e, s: p[0] }); });
    de.forEach(function (x, i) { if (!pd[i]) r.abs.push(x.d); }); ee.forEach(function (y, j) { if (!pe[j]) r.sans.push(y.e); }); return r;
  }
  /** Écart entre le déclaré et l'état, avec son effet sur le montant calculé. */
  function ecart(d, e, b) {
    var g = { Licencies: e.lic }; if (e.han != null) g.Licencies_handicap = e.han; if (e.arb != null) g.Arbitres = e.arb; var D = Object.keys(g).filter(function (k) { return (d[k] || 0) !== (g[k] || 0); }); if (!D.length) return null;
    var x = R.calcul(d, b).montant, y = R.calcul(Object.assign({}, d, g), b).montant; return { c: D, g: g, eur: x == null || y == null ? null : R.rond(y - x) };
  }
  return { CH: CH, preparer: preparer, clubs: clubs, mots: mots, rapprocher: rapprocher, ecart: ecart };
})();
if (typeof module !== 'undefined') module.exports = ETATS;
