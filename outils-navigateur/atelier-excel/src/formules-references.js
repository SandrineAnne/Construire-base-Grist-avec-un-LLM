// SPDX-License-Identifier: EUPL-1.2
/* Lecture des références dans les formules : extraction, décalage (formules partagées), forme relative.
 * Sert à RG-12 (formules écrasées, incohérentes, plages incomplètes, références circulaires, feuilles inexistantes). */
(function (racine) {
  'use strict';
  const DX = racine.DX || (racine.DX = {});
  const X = () => DX.xml;

  // Références : [feuille!]$A$1[:$B$2]  ou  [feuille!]A:B (colonnes entières). Les noms de fonction (LOG10() sont exclus.
  const MOTIF_REF = new RegExp(
    "(?<![\\w.$'])" +
    "(?:('(?:[^']|'')+'|(?:\\[\\d+\\])?[A-Za-z_\\u00C0-\\u024F][\\w.\\u00C0-\\u024F]*)!)?" +
    "(?:(\\$?)([A-Z]{1,3})(\\$?)(\\d{1,7})(?::(\\$?)([A-Z]{1,3})(\\$?)(\\d{1,7}))?|(\\$?)([A-Z]{1,3}):(\\$?)([A-Z]{1,3}))" +
    "(?![\\w(!.])", 'g');

  /** Remplace le contenu des chaînes entre guillemets par des espaces, pour ne pas y chercher de références. */
  function masquerChaines(formule) {
    return formule.replace(/"(?:[^"]|"")*"/g, (m) => '"' + ' '.repeat(m.length - 2) + '"');
  }

  function colValide(lettres) { const n = X().colVersIndex(lettres); return n >= 1 && n <= 16384; }
  function nomFeuille(brut) {
    if (!brut) return null;
    return brut.startsWith("'") ? brut.slice(1, -1).replace(/''/g, "'") : brut;
  }

  /** Liste des références d'une formule : { feuille|null, c1, r1, c2, r2, externe }. */
  function extraireReferences(formule) {
    const masque = masquerChaines(formule);
    const res = [];
    MOTIF_REF.lastIndex = 0;
    let m;
    while ((m = MOTIF_REF.exec(masque))) {
      const feuille = nomFeuille(m[1]);
      const externe = !!feuille && /^\[\d+\]/.test(feuille);
      if (m[3]) {
        if (!colValide(m[3]) || (m[7] && !colValide(m[7]))) continue;
        const r1 = parseInt(m[5], 10); const r2 = m[9] ? parseInt(m[9], 10) : r1;
        if (r1 < 1 || r1 > 1048576 || r2 > 1048576) continue;
        const c1 = X().colVersIndex(m[3]); const c2 = m[7] ? X().colVersIndex(m[7]) : c1;
        res.push({ feuille, externe, c1: Math.min(c1, c2), r1: Math.min(r1, r2), c2: Math.max(c1, c2), r2: Math.max(r1, r2), texte: m[0] });
      } else if (m[11] && colValide(m[11]) && colValide(m[13])) {
        const a = X().colVersIndex(m[11]); const b = X().colVersIndex(m[13]);
        res.push({ feuille, externe, c1: Math.min(a, b), r1: 1, c2: Math.max(a, b), r2: 1048576, texte: m[0] });
      }
    }
    return res;
  }

  /** Décale les références relatives (pour lire une formule partagée dans une cellule fille). */
  function decalerFormule(formule, dRow, dCol) {
    const masque = masquerChaines(formule);
    let sortie = ''; let dernier = 0; let m;
    MOTIF_REF.lastIndex = 0;
    while ((m = MOTIF_REF.exec(masque))) {
      let rempl;
      if (m[3]) {
        const a = decaler(m[2], m[3], m[4], m[5], dRow, dCol);
        const b = m[7] ? decaler(m[6], m[7], m[8], m[9], dRow, dCol) : null;
        rempl = (a && (b !== null || !m[7])) ? (m[1] ? m[1] + '!' : '') + a + (m[7] ? ':' + b : '') : '#REF!';
      } else if (m[11]) {
        const a = decalerCol(m[10], m[11], dCol); const b = decalerCol(m[12], m[13], dCol);
        rempl = a && b ? (m[1] ? m[1] + '!' : '') + a + ':' + b : '#REF!';
      } else { continue; }
      sortie += formule.slice(dernier, m.index) + rempl;
      dernier = m.index + m[0].length;
    }
    return sortie + formule.slice(dernier);
  }
  function decalerCol(dollar, lettres, dCol) {
    if (dollar) return dollar + lettres;
    const n = X().colVersIndex(lettres) + dCol;
    return n >= 1 && n <= 16384 ? X().indexVersCol(n) : null;
  }
  function decaler(dc, col, dr, row, dRow, dCol) {
    const c = decalerCol(dc, col, dCol);
    const r = dr ? parseInt(row, 10) : parseInt(row, 10) + dRow;
    if (!c || r < 1 || r > 1048576) return null;
    return c + (dr || '') + r;
  }

  /** Forme relative (R[-1]C[0]…) : deux formules « de même forme » donnent le même texte, quelle que soit leur cellule. */
  function formeRelative(formule, row, col) {
    const masque = masquerChaines(formule);
    let sortie = ''; let dernier = 0; let m;
    MOTIF_REF.lastIndex = 0;
    const pos = (dollar, lettres, dr, num) => {
      const c = X().colVersIndex(lettres); const r = parseInt(num, 10);
      return 'R' + (dr ? r : '[' + (r - row) + ']') + 'C' + (dollar ? c : '[' + (c - col) + ']');
    };
    while ((m = MOTIF_REF.exec(masque))) {
      let rempl;
      if (m[3]) {
        rempl = (m[1] || '') + '#' + pos(m[2], m[3], m[4], m[5]) + (m[7] ? ':' + pos(m[6], m[7], m[8], m[9]) : '');
      } else if (m[11]) {
        rempl = (m[1] || '') + '#' + (m[10] ? m[11] : '[' + (X().colVersIndex(m[11]) - col) + ']') + ':' + (m[12] ? m[13] : '[' + (X().colVersIndex(m[13]) - col) + ']');
      } else { continue; }
      sortie += formule.slice(dernier, m.index) + rempl;
      dernier = m.index + m[0].length;
    }
    return (sortie + formule.slice(dernier)).replace(/\s+/g, '');
  }

  DX.formules = { extraireReferences, decalerFormule, formeRelative, masquerChaines };
})(typeof globalThis !== 'undefined' ? globalThis : this);
