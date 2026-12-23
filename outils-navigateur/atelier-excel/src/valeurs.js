// SPDX-License-Identifier: EUPL-1.2
/* Lecture des nombres et dates écrits en texte, formats de date, séries Excel.
 * RG-04 (types dans une colonne) et RG-07 (une seule lecture possible, sinon « à valider »). */
(function (racine) {
  'use strict';
  const DX = racine.DX || (racine.DX = {});

  const MOIS = {
    janvier: 1, janv: 1, fevrier: 2, fevr: 2, mars: 3, avril: 4, avr: 4, mai: 5, juin: 6,
    juillet: 7, juil: 7, aout: 8, septembre: 9, sept: 9, octobre: 10, oct: 10, novembre: 11, nov: 11, decembre: 12, dec: 12,
  };

  /** Remplace espaces insécables et caractères de contrôle par des espaces, puis rogne. */
  function nettoyer(texte) {
    return String(texte).replace(/[    ​﻿]/g, ' ').replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, ' ').trim();
  }

  /**
   * Lit un nombre écrit en texte.
   * Retourne null (pas un nombre) ou { valeur, ambigu, zeroInitial, unite }.
   * RG-07 : « 1.234 » ou « 1,234 » (trois chiffres après le séparateur) est ambigu → jamais converti sans validation.
   */
  function lireNombreTexte(source) {
    const s = nettoyer(source);
    if (!s) return null;
    let m;
    if ((m = /^[+-]?\d+$/.exec(s))) {
      return { valeur: Number(s), ambigu: false, zeroInitial: /^[+-]?0\d/.test(s), unite: null };
    }
    if ((m = /^([+-]?)(\d{1,3})([.,])(\d+)$/.exec(s))) {
      const ambigu = m[4].length === 3 && !/^0/.test(m[2]);
      return { valeur: Number(m[1] + m[2] + '.' + m[4]), ambigu, zeroInitial: false, unite: null };
    }
    if ((m = /^([+-]?\d+)[.,](\d+)$/.exec(s))) {
      return { valeur: Number(m[1] + '.' + m[2]), ambigu: false, zeroInitial: /^[+-]?0\d/.test(m[1]), unite: null };
    }
    if ((m = /^([+-]?\d{1,3}(?: \d{3})+)(?:[.,](\d+))?$/.exec(s))) {
      return { valeur: Number(m[1].replace(/ /g, '') + (m[2] ? '.' + m[2] : '')), ambigu: false, zeroInitial: false, unite: null };
    }
    if ((m = /^([+-]?\d{1,3}(?:\.\d{3})+)(?:,(\d+))?$/.exec(s))) {
      return { valeur: Number(m[1].replace(/\./g, '') + (m[2] ? '.' + m[2] : '')), ambigu: false, zeroInitial: false, unite: null };
    }
    if ((m = /^([+-]?\d{1,3}(?:,\d{3})+)(?:\.(\d+))?$/.exec(s))) {
      return { valeur: Number(m[1].replace(/,/g, '') + (m[2] ? '.' + m[2] : '')), ambigu: false, zeroInitial: false, unite: null };
    }
    if (/^[+-]?\d+(?:\.\d+)?[eE][+-]?\d+$/.test(s)) {
      return { valeur: Number(s), ambigu: false, zeroInitial: false, unite: null };
    }
    // Nombre suivi ou précédé d'une unité (« 12,5 € », « 8 % », « 3 kg ») : reconnu, mais jamais converti seul.
    if ((m = /^([+-]?\d[\d  .,]*)\s*(€|eur|euros?|%|\$|£|kg|g|km|m|cm|mm|h|j|jours?)$/i.exec(s)) || (m = /^(€|\$|£)\s*([+-]?\d[\d  .,]*)$/.exec(s))) {
      return { valeur: null, ambigu: true, zeroInitial: false, unite: m[2] && /\d/.test(m[1]) ? m[2] : m[1] };
    }
    return null;
  }

  function nbJours(annee, mois) { return new Date(Date.UTC(annee, mois, 0)).getUTCDate(); }

  /** RG-13 : bornes de dates (31/12 → 01/01, 29 février, fins de mois) testées dans tests/diagnostic.test.js.
   * Série Excel (système 1900) pour une date valide à partir du 1er mars 1900 ; null sinon. */
  function serieDepuisDate(annee, mois, jour, date1904) {
    if (mois < 1 || mois > 12 || jour < 1 || jour > nbJours(annee, mois)) return null;
    const ms = Date.UTC(annee, mois - 1, jour) - Date.UTC(1899, 11, 30);
    const serie = Math.round(ms / 86400000);
    if (serie < 61) return null; // avant le 1er mars 1900 : le « 29 février 1900 » fantôme d'Excel rend la lecture incertaine
    return date1904 ? serie - 1462 : serie;
  }

  /** Date lisible (JJ/MM/AAAA) pour une série Excel. */
  function dateDepuisSerie(serie, date1904) {
    const s = date1904 ? serie + 1462 : serie;
    if (!isFinite(s)) return '';
    const jours = Math.floor(s);
    const base = s >= 61 ? Date.UTC(1899, 11, 30) : Date.UTC(1899, 11, 31);
    const d = new Date(base + (s >= 61 ? jours : jours - 1) * 86400000);
    if (isNaN(d.getTime())) return '';
    const pad = (n) => String(n).padStart(2, '0');
    return pad(d.getUTCDate()) + '/' + pad(d.getUTCMonth() + 1) + '/' + d.getUTCFullYear();
  }
  function anneeDepuisSerie(serie, date1904) {
    const t = dateDepuisSerie(serie, date1904);
    return t ? parseInt(t.slice(6), 10) : NaN;
  }

  function anneeSur4(a) { return a < 100 ? (a < 30 ? 2000 + a : 1900 + a) : a; }

  /**
   * Lit une date écrite en texte (sans heure).
   * Retourne null ou { jj, mm, aa, ordre: 'jma' | 'mja' | 'ajm' | 'lettres', ambigu }.
   * « ambigu » : jour et mois tous deux ≤ 12, donc inversables.
   */
  function lireDateTexte(source) {
    const s = nettoyer(source);
    let m;
    if ((m = /^(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})$/.exec(s))) {
      return { p1: +m[3], p2: +m[2], aa: +m[1], ordre: 'ajm', ambigu: false };
    }
    if ((m = /^(\d{1,2})[/.\-](\d{1,2})[/.\-](\d{2}|\d{4})$/.exec(s))) {
      return { p1: +m[1], p2: +m[2], aa: anneeSur4(+m[3]), ordre: 'jma', ambigu: +m[1] <= 12 && +m[2] <= 12 && +m[1] !== +m[2] };
    }
    if ((m = /^(\d{1,2})\s+([a-zéèêûîôàç]+)\.?\s+(\d{4})$/i.exec(s))) {
      const cle = m[2].toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
      if (MOIS[cle]) return { p1: +m[1], p2: MOIS[cle], aa: +m[3], ordre: 'lettres', ambigu: false };
    }
    return null;
  }

  /** Série Excel pour une date lue, selon l'ordre retenu pour la colonne (« jma » ou « mja »). */
  function serieDepuisLecture(lecture, ordreColonne, date1904) {
    if (lecture.ordre === 'ajm') return serieDepuisDate(lecture.aa, lecture.p2, lecture.p1, date1904);
    if (lecture.ordre === 'lettres') return serieDepuisDate(lecture.aa, lecture.p2, lecture.p1, date1904);
    if (ordreColonne === 'mja') return serieDepuisDate(lecture.aa, lecture.p1, lecture.p2, date1904);
    return serieDepuisDate(lecture.aa, lecture.p2, lecture.p1, date1904);
  }

  // ---------- Formats de nombre ----------
  const FORMATS_PREDEFINIS = {
    0: 'General', 1: '0', 2: '0.00', 3: '#,##0', 4: '#,##0.00', 9: '0%', 10: '0.00%', 11: '0.00E+00', 12: '# ?/?', 13: '# ??/??',
    14: 'jj/mm/aaaa', 15: 'd-mmm-yy', 16: 'd-mmm', 17: 'mmm-yy', 18: 'h:mm AM/PM', 19: 'h:mm:ss AM/PM', 20: 'h:mm', 21: 'h:mm:ss', 22: 'jj/mm/aaaa hh:mm',
    37: '#,##0 ;(#,##0)', 38: '#,##0 ;[Red](#,##0)', 39: '#,##0.00;(#,##0.00)', 40: '#,##0.00;[Red](#,##0.00)',
    45: 'mm:ss', 46: '[h]:mm:ss', 47: 'mmss.0', 48: '##0.0E+0', 49: '@',
  };

  function estIdDatePredefini(id) {
    return (id >= 14 && id <= 22) || (id >= 27 && id <= 36) || (id >= 45 && id <= 47) || (id >= 50 && id <= 58);
  }

  /** Vrai si le code de format personnalisé affiche une date ou une heure (les codes sont toujours écrits en anglais dans le fichier). */
  function codeFormatEstDate(code) {
    if (!code) return false;
    let c = String(code).replace(/"[^"]*"/g, '').replace(/\\./g, '').replace(/_./g, '').replace(/\*./g, '');
    c = c.replace(/\[(?:h+|m+|s+)\]/gi, 'h').replace(/\[[^\]]*\]/g, '').replace(/general|standard/gi, '');
    return /[dmyhs]/i.test(c);
  }

  DX.valeurs = {
    nettoyer, lireNombreTexte, lireDateTexte, serieDepuisLecture, serieDepuisDate, dateDepuisSerie, anneeDepuisSerie,
    FORMATS_PREDEFINIS, estIdDatePredefini, codeFormatEstDate,
  };
})(typeof globalThis !== 'undefined' ? globalThis : this);
