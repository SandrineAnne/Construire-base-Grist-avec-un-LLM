/* Fond de carte : des contours publics et les rattachements de la table « Communes ». Les contours viennent de la table « Fond » (guichet, « Données de l'année »),
   sinon du bloc TERRITOIRE posé par scripts/preparer_territoire.py.
   Projection de Mercator, pour se superposer aux tuiles de l'IGN. Un canton ou une intercommunalité est l'ensemble de ses communes : aucun autre fichier à préparer. */
/* TERRITOIRE:DEBUT */
const TERRITOIRE = {};
/* TERRITOIRE:FIN */
var CARTE = { l: 1000, h: 800, x0: 0, y0: 0, s: 1, km10: 100, commune: [], canton: [], epci: [], prete: 0 };
/** Calcule les formes à dessiner. communes : lignes de la table « Communes ». Forme : [code, nom, clé, x, y, tracé]. */
function fondDeCarte(communes, ligne) {
  var cle = (ligne && ligne.Contours ? ligne.id + '|' + ligne.Code : 'démonstration') + '|' + communes.length; if (CARTE.prete === cle) return CARTE; CARTE.commune = []; CARTE.canton = []; CARTE.epci = []; CARTE.prete = 0; var K = R.cle, T = TERRITOIRE; if (ligne && ligne.Contours) { try { T = { contours: JSON.parse(ligne.Contours), source: ligne.Source, communes: {} }; } catch (e) { T = TERRITOIRE; } } CARTE.source = T.source; var codes = Object.keys(T.contours || {}); if (!codes.length) return CARTE;
  var mx = function (o) { return (o + 180) / 360; }, my = function (a) { a = a * Math.PI / 180; return (1 - Math.log(Math.tan(a) + 1 / Math.cos(a)) / Math.PI) / 2; };
  var x0 = 9, y0 = 9, x1 = -9, y1 = -9, la = 0, n = 0; codes.forEach(function (c) { T.contours[c].forEach(function (r) { r.forEach(function (p) { var x = mx(p[1]), y = my(p[0]); x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); la += p[0]; n++; }); }); });
  var W = 2000, s = W / (x1 - x0), X = function (o) { return Math.round((mx(o) - x0) * s); }, Y = function (a) { return Math.round((my(a) - y0) * s); };
  CARTE.l = W; CARTE.h = Math.round((y1 - y0) * s); CARTE.x0 = x0; CARTE.y0 = y0; CARTE.s = s; CARTE.km10 = 10000 / (2 * Math.PI * 6378137 * Math.cos(la / n * Math.PI / 180)) * s;
  var parCode = {}, parNom = {}; communes.forEach(function (c) { if (c.Code_insee) parCode[c.Code_insee] = c; parNom[K(c.Commune)] = c; });
  var F = codes.map(function (c) {
    var t = (T.communes || {})[c] || [c], l = parCode[c] || parNom[K(t[0])] || { Commune: t[0] }, d = '', aire = 0, cx = 0, cy = 0;
    T.contours[c].forEach(function (r) { var P = r.map(function (p) { return [X(p[1]), Y(p[0])]; }), a = 0, gx = 0, gy = 0; P.forEach(function (p, i) { var q = P[(i + 1) % P.length], z = p[0] * q[1] - q[0] * p[1]; a += z; gx += (p[0] + q[0]) * z; gy += (p[1] + q[1]) * z; }); if (Math.abs(a) > aire) { aire = Math.abs(a); cx = gx / (3 * a); cy = gy / (3 * a); } d += 'M' + P.map(function (p) { return p.join(','); }).join('L') + 'z'; });
    return { c: c, l: l, d: d, a: aire || 1, x: Math.round(cx), y: Math.round(cy) };
  });
  CARTE.commune = F.map(function (f) { return [f.c, f.l.Commune, K(f.l.Commune), f.x, f.y, f.d]; });
  [['canton', 'Canton'], ['epci', 'Intercommunalite']].forEach(function (g) {
    var G = {}; F.forEach(function (f) { var nom = f.l[g[1]]; if (!nom) return; var k = K(nom), o = G[k] = G[k] || { nom: nom, L: [] }; o.L.push(f); });
    CARTE[g[0]] = Object.keys(G).sort().map(function (k) {
      var L = G[k].L, a = L.reduce(function (z, f) { return z + f.a; }, 0), x = L.reduce(function (z, f) { return z + f.x * f.a; }, 0) / a, y = L.reduce(function (z, f) { return z + f.y * f.a; }, 0) / a;
      var m = L.slice().sort(function (p, q) { return Math.hypot(p.x - x, p.y - y) - Math.hypot(q.x - x, q.y - y); })[0]; if (Math.hypot(m.x - x, m.y - y) < 60) m = { x: Math.round(x), y: Math.round(y) };   // le nom reste à l'intérieur, même pour une forme en croissant
      return [k, G[k].nom, k, m.x, m.y, L.map(function (f) { return f.d; }).join('')];
    });
  });
  CARTE.prete = cle; return CARTE;
}
