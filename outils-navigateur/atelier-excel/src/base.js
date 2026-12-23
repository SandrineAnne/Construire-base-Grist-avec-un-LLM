// SPDX-License-Identifier: EUPL-1.2
/* Socle commun de l'analyse : fabrique de constats, affichage des cellules, détection de la zone « tableau » d'une feuille.
 * RG-02 : chaque problème est rattaché à une feuille et à des cellules précises. */
(function (racine) {
  'use strict';
  const DX = racine.DX || (racine.DX = {});
  const X = () => DX.xml;
  const V = () => DX.valeurs;

  const MOT_TOTAL = /^\s*(sous[- ]?)?(total|totaux|somme|moyenne)\b/i;

  function estRemplie(cel) { return cel.genre !== 'vide' || !!cel.formule; }

  function tronquer(t, n) { return t.length > n ? t.slice(0, n - 1) + '…' : t; }

  /** Texte affiché pour une cellule (jamais interprété comme du HTML). */
  function afficherCellule(classeur, cel) {
    if (!cel) return '(vide)';
    let t;
    switch (cel.genre) {
      case 'texte': t = '« ' + cel.valeur + ' »'; break;
      case 'nombre': t = cel.estDate ? V().dateDepuisSerie(cel.valeur, classeur.date1904) + ' (date)' : String(cel.valeur); break;
      case 'booleen': t = cel.valeur ? 'VRAI' : 'FAUX'; break;
      case 'erreur': t = cel.valeur; break;
      case 'ss-invalide': t = '(texte introuvable dans le fichier)'; break;
      case 'invalide': t = String(cel.valeur); break;
      default: t = cel.formule ? '(formule sans résultat enregistré)' : '(vide)';
    }
    if (cel.formule && cel.formule.texte) t = '=' + cel.formule.texte + (cel.genre !== 'vide' ? '  →  ' + t : '');
    return tronquer(t, 90);
  }

  /** Fabrique de constats : un « constat » regroupe les cellules touchées par un même problème dans une même colonne ou feuille. */
  function creerContexte(classeur, options) {
    const ctx = { classeur, options: options || {}, constats: [], zones: new Map(), compteur: 0 };
    ctx.seuils = Object.assign({}, DX.config.SEUILS, (options && options.seuils) || {});
    ctx.ajouter = function (champs) {
      const c = Object.assign({ id: 'c' + (++ctx.compteur), gravite: 'mineur', categorie: '', code: '', feuille: null, colonne: null, titre: '', detail: '', cellules: [], correction: null, consigne: '' }, champs);
      ctx.constats.push(c);
      return c;
    };
    ctx.item = function (cel, extra) {
      return Object.assign({ ref: cel.ref, avant: afficherCellule(classeur, cel), brutAvant: cel.valeur }, extra || {});
    };
    return ctx;
  }

  /** Premier texte de la ligne, pour dire « la ligne de … » sans citer toute la ligne. */
  function contexteLigne(feuille, row, colAIgnorer) {
    const lig = feuille.lignes.get(row);
    if (!lig) return '';
    for (const c of lig.cellules) {
      if (c.col !== colAIgnorer && c.genre === 'texte' && String(c.valeur).trim()) return tronquer(String(c.valeur).trim(), 30);
    }
    for (const c of lig.cellules) if (c.col !== colAIgnorer && c.genre === 'nombre' && !c.estDate) return String(c.valeur);
    return '';
  }

  /**
   * Repère l'en-tête et le tableau d'une feuille (RG-03).
   * L'en-tête est la première ligne assez large et surtout textuelle ; les lignes sous l'en-tête qui n'ont presque rien
   * (notes, sources) et les lignes de total sont écartées de l'analyse des types et des manques.
   */
  function detecterZone(feuille) {
    const lignes = [...feuille.lignes.values()].filter((l) => l.cellules.some(estRemplie)).sort((a, b) => a.row - b.row);
    if (!lignes.length) return null;
    const rempli = (l) => l.cellules.filter(estRemplie).length;
    const largMax = Math.max(...lignes.slice(0, 40).map(rempli));
    let entete = null;
    for (const l of lignes.slice(0, 40)) {
      const n = rempli(l); const textes = l.cellules.filter((c) => c.genre === 'texte').length;
      if (n >= Math.max(largMax >= 2 ? 2 : 1, Math.ceil(0.6 * largMax)) && textes / n >= 0.6) { entete = l; break; }
    }
    const apres = entete ? lignes.filter((l) => l.row > entete.row) : lignes;
    const toutes = (entete ? [entete] : []).concat(apres);
    const cols = toutes.flatMap((l) => l.cellules.filter(estRemplie).map((c) => c.col));
    const colMin = DX.xml.minDe(cols); const colMax = DX.xml.maxDe(cols);
    const nbCols = colMax - colMin + 1;
    const lignesTotal = new Set(); const lignesTable = []; const lignesNotes = [];
    for (const l of apres) {
      const premierTexte = l.cellules.find((c) => c.genre === 'texte' && String(c.valeur).trim());
      if (premierTexte && MOT_TOTAL.test(String(premierTexte.valeur))) { lignesTotal.add(l.row); continue; }
      if (rempli(l) >= (nbCols <= 2 ? 1 : Math.max(2, Math.ceil(0.4 * nbCols)))) lignesTable.push(l.row); else lignesNotes.push(l.row);
    }
    return { entete, enteteRow: entete ? entete.row : null, colMin, colMax, lignes: apres.map((l) => l.row), lignesTable, lignesTotal, lignesNotes, derniereLigne: lignes[lignes.length - 1].row };
  }

  function celluleEn(feuille, row, col) { return feuille.cellules.get(X().refDe(row, col)) || null; }

  function nomColonne(ctx, feuille, zone, col) {
    const e = zone && zone.entete ? celluleEn(feuille, zone.enteteRow, col) : null;
    return e && e.genre === 'texte' ? String(e.valeur).trim() : '';
  }

  /** Statistiques d'une feuille, pour le rapprochement chiffré avant/après (RG-09). */
  function statistiquesFeuille(feuille) {
    const s = { remplies: 0, formules: 0, nombres: 0, textes: 0, dates: 0, erreurs: 0, sommeNombres: 0 };
    for (const c of feuille.cellules.values()) {
      if (!estRemplie(c)) continue;
      s.remplies += 1;
      if (c.formule) { s.formules += 1; if (c.genre === 'erreur') s.erreurs += 1; continue; }
      if (c.genre === 'nombre') { if (c.estDate) s.dates += 1; else { s.nombres += 1; s.sommeNombres += c.valeur; } } else if (c.genre === 'texte') s.textes += 1; else if (c.genre === 'erreur') s.erreurs += 1;
    }
    return s;
  }

  DX.base = { estRemplie, afficherCellule, creerContexte, contexteLigne, detecterZone, celluleEn, nomColonne, statistiquesFeuille, tronquer };
})(typeof globalThis !== 'undefined' ? globalThis : this);
