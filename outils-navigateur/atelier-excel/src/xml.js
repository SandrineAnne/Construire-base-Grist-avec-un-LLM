// SPDX-License-Identifier: EUPL-1.2
/* Outils XML et références de cellules — cœur pur : aucun fichier, aucun réseau, aucun écran.
 * RG-01 : tout XML reçu est lu sans entités externes (DOCTYPE et ENTITY refusés avant lecture). */
(function (racine) {
  'use strict';
  const DX = racine.DX || (racine.DX = {});

  const NS_MAIN = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main';
  const NS_PKG_REL = 'http://schemas.openxmlformats.org/package/2006/relationships';
  const NS_CT = 'http://schemas.openxmlformats.org/package/2006/content-types';

  /** Erreur dont le message est destiné à l'utilisateur (jamais de trace technique à l'écran). */
  class ErreurDiag extends Error {
    constructor(code, message) { super(message); this.code = code; }
  }

  let outils = null;
  /** L'interface (navigateur) ou les tests (xmldom) fournissent la lecture et l'écriture XML. */
  function configurer(o) { outils = o; }

  function lireXml(texte, nomPartie) {
    if (/<!DOCTYPE|<!ENTITY/i.test(texte)) {
      throw new ErreurDiag('E-XML-01', 'Le fichier contient une déclaration XML non autorisée (' + nomPartie + ') : il n’a pas été ouvert par sécurité.');
    }
    const doc = outils.analyser(texte);
    if (!doc || !doc.documentElement || doc.getElementsByTagName('parsererror').length) {
      throw new ErreurDiag('E-XML-02', 'Une partie du classeur est illisible (' + nomPartie + ').');
    }
    return doc;
  }

  /** Lecture d'une grande feuille par morceaux de lignes : l'analyseur du navigateur fige la page plusieurs secondes sur
   * un XML de 30 Mo ; ici chaque morceau (environ 1,5 Mo) est lu à part, puis rattaché au document, avec une pause entre deux.
   * Le document obtenu est identique à celui d'une lecture en une fois ; en cas de doute (forme inhabituelle), on lit en une fois. */
  async function lireXmlGros(texte, nomPartie, seuil, taille) {
    const SEUIL = seuil || 2000000; const TAILLE = taille || 1500000;
    if (texte.length < SEUIL) return lireXml(texte, nomPartie);
    const racine = /<worksheet\b[^>]*>/.exec(texte);
    const debut = texte.search(/<sheetData[\s>]/);
    const fin = texte.lastIndexOf('</sheetData>');
    if (!racine || debut < 0 || fin < debut) return lireXml(texte, nomPartie);
    const ouverture = texte.indexOf('>', debut) + 1;
    if (texte[ouverture - 2] === '/' || ouverture > fin) return lireXml(texte, nomPartie);
    if (/<!DOCTYPE|<!ENTITY/i.test(texte)) return lireXml(texte, nomPartie); // lève l'erreur habituelle
    const doc = lireXml(texte.slice(0, ouverture) + texte.slice(fin), nomPartie);
    const sd = doc.getElementsByTagName('sheetData')[0];
    if (!sd) return lireXml(texte, nomPartie);
    const entete = texte.slice(0, racine.index + racine[0].length);
    const corps = texte.slice(ouverture, fin);
    let pos = 0;
    while (pos < corps.length) {
      let jusque = pos + TAILLE;
      if (jusque >= corps.length) jusque = corps.length;
      else { const k = corps.indexOf('</row>', jusque); jusque = k < 0 ? corps.length : k + 6; }
      const d = outils.analyser(entete + '<sheetData>' + corps.slice(pos, jusque) + '</sheetData></worksheet>');
      if (!d || !d.documentElement || d.getElementsByTagName('parsererror').length) {
        throw new ErreurDiag('E-XML-02', 'Une partie du classeur est illisible (' + nomPartie + ').');
      }
      const lignes = [];
      for (let n = d.getElementsByTagName('sheetData')[0].firstChild; n; n = n.nextSibling) if (n.nodeType === 1) lignes.push(n);
      for (const n of lignes) sd.appendChild(doc.importNode(n, true));
      pos = jusque;
      await cede();
    }
    return doc;
  }

  function ecrireXml(doc) {
    const brut = outils.serialiser(doc).replace(/^<\?xml[^>]*\?>\s*/, '');
    return '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n' + brut;
  }

  /** Enfants directs portant ce nom local (indépendant du préfixe d'espace de noms). */
  function enfants(noeud, nomLocal) {
    const res = [];
    if (!noeud) return res;
    for (let n = noeud.firstChild; n; n = n.nextSibling) {
      if (n.nodeType === 1 && (!nomLocal || (n.localName || n.nodeName) === nomLocal)) res.push(n);
    }
    return res;
  }
  function premier(noeud, nomLocal) { return enfants(noeud, nomLocal)[0] || null; }

  /** Crée un élément frère-compatible (même espace de noms et même préfixe que le parent). */
  function creerElement(parent, nomLocal) {
    const doc = parent.ownerDocument;
    const ns = parent.namespaceURI || NS_MAIN;
    const nom = parent.prefix ? parent.prefix + ':' + nomLocal : nomLocal;
    return doc.createElementNS(ns, nom);
  }

  // ---------- Références de cellules ----------
  /** Rend la main au navigateur (affichage, clics) entre deux phases lourdes. */
  function cede() { return new Promise((r) => setTimeout(r, 0)); }

  /** Min / max sans expansion d'arguments : sûrs sur des centaines de milliers de valeurs. */
  function minDe(t) { let m = Infinity; for (const v of t) if (v < m) m = v; return m; }
  function maxDe(t) { let m = -Infinity; for (const v of t) if (v > m) m = v; return m; }

  function colVersIndex(lettres) {
    let n = 0;
    for (let i = 0; i < lettres.length; i++) n = n * 26 + (lettres.charCodeAt(i) - 64);
    return n;
  }
  function indexVersCol(n) {
    let s = '';
    while (n > 0) { const r = (n - 1) % 26; s = String.fromCharCode(65 + r) + s; n = Math.floor((n - 1) / 26); }
    return s;
  }
  function analyserRef(ref) {
    const m = /^([A-Z]{1,3})(\d{1,7})$/.exec(ref || '');
    if (!m) return null;
    return { col: colVersIndex(m[1]), row: parseInt(m[2], 10) };
  }
  function refDe(row, col) { return indexVersCol(col) + row; }

  DX.xml = {
    NS_MAIN, NS_PKG_REL, NS_CT, ErreurDiag, configurer, lireXml, lireXmlGros, ecrireXml,
    enfants, premier, creerElement, colVersIndex, indexVersCol, analyserRef, refDe, minDe, maxDe, cede,
  };
})(typeof globalThis !== 'undefined' ? globalThis : this);
