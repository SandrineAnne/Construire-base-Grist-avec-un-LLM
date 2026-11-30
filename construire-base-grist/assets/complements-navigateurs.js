// SPDX-License-Identifier: EUPL-1.2
/* Compléments pour navigateurs anciens (ex. Edge ou Chrome 109) : ajoute les fonctions récentes dont pdf.js a besoin, sans rien changer si elles existent déjà. */
(function () {
  function def(o, n, f) { if (o && typeof o[n] !== 'function') Object.defineProperty(o, n, { value: f, writable: true, configurable: true }); }
  def(Promise, 'withResolvers', function () { var r, j; var p = new Promise(function (a, b) { r = a; j = b; }); return { promise: p, resolve: r, reject: j }; });
  var TA = Object.getPrototypeOf(Int8Array.prototype);
  [Array.prototype, TA].forEach(function (P) {
    def(P, 'at', function (n) { n = Math.trunc(n) || 0; if (n < 0) n += this.length; return this[n]; });
    def(P, 'toSorted', function (c) { return this.slice().sort(c); });
    def(P, 'toReversed', function () { return this.slice().reverse(); });
    def(P, 'with', function (i, v) { var a = this.slice(); a[i < 0 ? a.length + i : i] = v; return a; });
    def(P, 'findLast', function (f, t) { for (var i = this.length - 1; i >= 0; i--) if (f.call(t, this[i], i, this)) return this[i]; return undefined; });
    def(P, 'findLastIndex', function (f, t) { for (var i = this.length - 1; i >= 0; i--) if (f.call(t, this[i], i, this)) return i; return -1; });
  });
  def(Array.prototype, 'toSpliced', function () { var a = this.slice(); a.splice.apply(a, arguments); return a; });
  def(String.prototype, 'at', function (n) { n = Math.trunc(n) || 0; if (n < 0) n += this.length; return this.charAt(n) || undefined; });
  def(Object, 'hasOwn', function (o, k) { return Object.prototype.hasOwnProperty.call(o, k); });
  if (typeof globalThis.structuredClone !== 'function') {
    var clone = function (v, vus) {
      if (v === null || typeof v !== 'object') return v;
      if (vus.has(v)) return vus.get(v);
      var c;
      if (v instanceof Date) c = new Date(v.getTime());
      else if (v instanceof RegExp) c = new RegExp(v.source, v.flags);
      else if (v instanceof ArrayBuffer) c = v.slice(0);
      else if (ArrayBuffer.isView(v)) c = new v.constructor(v);
      else if (v instanceof Map) { c = new Map(); vus.set(v, c); v.forEach(function (x, k) { c.set(clone(k, vus), clone(x, vus)); }); return c; }
      else if (v instanceof Set) { c = new Set(); vus.set(v, c); v.forEach(function (x) { c.add(clone(x, vus)); }); return c; }
      else if (Array.isArray(v)) { c = []; vus.set(v, c); for (var i = 0; i < v.length; i++) c[i] = clone(v[i], vus); return c; }
      else { c = {}; vus.set(v, c); Object.keys(v).forEach(function (k) { c[k] = clone(v[k], vus); }); return c; }
      vus.set(v, c); return c;
    };
    globalThis.structuredClone = function (v) { return clone(v, new Map()); };   // le 2e argument (options de transfert) est ignoré
  }
})();
