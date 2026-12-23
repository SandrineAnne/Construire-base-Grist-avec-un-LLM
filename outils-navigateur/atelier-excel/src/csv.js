// SPDX-License-Identifier: EUPL-1.2
/* Import d'un fichier CSV vers un classeur .xlsx — cœur sans écran.
 * RG-C01 à RG-C08. Principe : en cas de doute, la valeur reste du TEXTE ; rien n'est abîmé en silence. */
(function (racine) {
  'use strict';
  const DX = racine.DX || (racine.DX = {});
  const X = () => DX.xml;

  const LIMITES = {
    tailleOctets: 30 * 1024 * 1024,
    maxLignes: 1048576,
    maxColonnes: 16384,
    maxCaracteres: 32767,
    chiffresSurs: 11,       // au-delà, Excel affiche 1,23457E+13 : on garde le texte
    chiffresPrecis: 15,     // au-delà, Excel perd des chiffres
  };
  const SEPARATEURS = [';', ',', '\t', '|'];
  const erreur = (code, message) => new (X().ErreurDiag)(code, message);
  const echapper = (t) => String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/\r/g, '&#13;');

  // ---------- Encodage ----------
  function decoder(o) {
    if (!o || !o.length) throw erreur('E-CSV-01', 'Le fichier est vide.');
    if (o[0] === 0x50 && o[1] === 0x4B) throw erreur('E-CSV-02', 'Ce fichier est un classeur Excel ou une archive, pas un CSV : utilisez la tuile « Diagnostiquer » ou « Découper ».');
    if (o[0] === 0xD0 && o[1] === 0xCF) throw erreur('E-CSV-02', 'Ce fichier est un ancien classeur .xls, pas un CSV : ouvrez-le dans Excel et enregistrez-le au format .xlsx.');
    const lire = (enc, debut) => new TextDecoder(enc).decode(debut ? o.subarray(debut) : o);
    if (o[0] === 0xEF && o[1] === 0xBB && o[2] === 0xBF) return { texte: lire('utf-8', 3), encodage: 'UTF-8 (avec marque)' };
    if (o[0] === 0xFF && o[1] === 0xFE) return { texte: lire('utf-16le', 2), encodage: 'UTF-16' };
    if (o[0] === 0xFE && o[1] === 0xFF) return { texte: lire('utf-16be', 2), encodage: 'UTF-16' };
    const n = Math.min(o.length, 4000); let pairs = 0; let impairs = 0;
    for (let i = 0; i < n; i++) if (o[i] === 0) { if (i % 2) impairs += 1; else pairs += 1; }
    if (impairs > n * 0.2) return { texte: lire('utf-16le'), encodage: 'UTF-16' };
    if (pairs > n * 0.2) return { texte: lire('utf-16be'), encodage: 'UTF-16' };
    if (pairs + impairs > 0) throw erreur('E-CSV-03', 'Ce fichier n’est pas un fichier texte : il n’a pas été ouvert.');
    try { return { texte: new TextDecoder('utf-8', { fatal: true }).decode(o), encodage: 'UTF-8' }; } catch (e) {
      return { texte: lire('windows-1252'), encodage: 'Windows (Europe de l’Ouest)' };
    }
  }

  // ---------- Accents cassés (« Ã© » au lieu de « é ») ----------
  const CP1252 = { 0x20AC: 0x80, 0x201A: 0x82, 0x0192: 0x83, 0x201E: 0x84, 0x2026: 0x85, 0x2020: 0x86, 0x2021: 0x87, 0x02C6: 0x88, 0x2030: 0x89, 0x0160: 0x8A, 0x2039: 0x8B, 0x0152: 0x8C, 0x017D: 0x8E,
    0x2018: 0x91, 0x2019: 0x92, 0x201C: 0x93, 0x201D: 0x94, 0x2022: 0x95, 0x2013: 0x96, 0x2014: 0x97, 0x02DC: 0x98, 0x2122: 0x99, 0x0161: 0x9A, 0x203A: 0x9B, 0x0153: 0x9C, 0x017E: 0x9E, 0x0178: 0x9F };
  const SUITE = '[\\u0080-\\u00BF' + Object.keys(CP1252).map((c) => '\\u' + Number(c).toString(16).padStart(4, '0')).join('') + ']';
  /* Seules les séquences sans ambiguïté en français sont réparées : Â Ã Å Ë + suite, et « â€x » / « â‚¬ ».
   * « é » suivi d'une espace insécable et d'un guillemet est du français correct : on n'y touche pas. */
  const CASSE = new RegExp('[\\u00C2\\u00C3\\u00C5\\u00CB]' + SUITE + '|\\u00E2(?:\\u20AC|\\u201A)' + SUITE, 'g');
  const octetDe = (c) => { const p = c.charCodeAt(0); return p <= 0xFF ? p : CP1252[p]; };

  function reparer(texte) {
    let nb = 0; const exemples = new Map();
    const passe = (t) => t.replace(CASSE, (m) => {
      const octets = Uint8Array.from(Array.from(m, octetDe));
      let bon;
      try { bon = new TextDecoder('utf-8', { fatal: true }).decode(octets); } catch (e) { return m; }
      nb += 1; if (exemples.size < 6) exemples.set(m, bon);
      return bon;
    });
    let sortie = passe(texte);
    if (nb) sortie = passe(sortie); // encodage cassé deux fois de suite
    return { texte: sortie, nb, exemples: [...exemples] };
  }

  // ---------- Lecture des lignes ----------
  function lireLignes(texte, sep, maxLignes) {
    const lignes = []; const n = texte.length; let i = 0; let ligne = []; let guillemetsOuverts = 0; let multiLignes = 0;
    const finChamp = (depuis) => {
      let k = depuis;
      while (k < n) { const c = texte[k]; if (c === sep || c === '\n' || c === '\r') break; k += 1; }
      return k;
    };
    while (i < n) {
      let champ = null;
      if (texte[i] === '"') {
        let k = i + 1; let morceaux = '';
        for (;;) {
          const g = texte.indexOf('"', k);
          if (g < 0) { guillemetsOuverts += 1; break; } // guillemet jamais refermé : pris comme un caractère ordinaire
          if (texte[g + 1] === '"') { morceaux += texte.slice(k, g + 1); k = g + 2; continue; }
          morceaux += texte.slice(k, g);
          const f = finChamp(g + 1);
          champ = morceaux + texte.slice(g + 1, f); i = f;
          if (/[\r\n]/.test(champ)) { multiLignes += 1; champ = champ.replace(/\r\n?/g, '\n'); }
          break;
        }
      }
      if (champ === null) { const f = finChamp(i); champ = texte.slice(i, f); i = f; }
      ligne.push(champ);
      if (i >= n) break;
      if (texte[i] === sep) { i += 1; if (i >= n) ligne.push(''); continue; }
      if (texte[i] === '\r' && texte[i + 1] === '\n') i += 2; else i += 1;
      lignes.push(ligne); ligne = [];
      if (maxLignes && lignes.length >= maxLignes) return { lignes, guillemetsOuverts, multiLignes };
    }
    if (ligne.length) lignes.push(ligne);
    while (lignes.length && lignes[lignes.length - 1].every((c) => c === '')) lignes.pop();
    return { lignes, guillemetsOuverts, multiLignes };
  }

  function detecterSeparateur(texte) {
    const directive = /^sep=(.)\r?\n/i.exec(texte);
    if (directive) return { sep: directive[1], texte: texte.slice(directive[0].length) };
    let meilleur = { sep: ';', part: 0, colonnes: 1 };
    const echantillon = texte.slice(0, 200000);
    for (const sep of SEPARATEURS) {
      const { lignes } = lireLignes(echantillon, sep, 60);
      const comptes = new Map();
      for (const l of lignes) comptes.set(l.length, (comptes.get(l.length) || 0) + 1);
      let mode = 1; let nb = 0;
      for (const [k, v] of comptes) if (v > nb || (v === nb && k > mode)) { mode = k; nb = v; }
      const part = lignes.length ? nb / lignes.length : 0;
      if (mode > 1 && (part > meilleur.part || (part === meilleur.part && mode > meilleur.colonnes))) meilleur = { sep, part, colonnes: mode };
    }
    return { sep: meilleur.sep, texte };
  }

  // ---------- Types de colonnes ----------
  const RE = {
    zeroEnTete: /^-?0\d/,
    entier: /^-?\d+$/,
    virgule: /^-?(\d+|\d{1,3}([ \u00A0\u202F]\d{3})+),\d+$/,
    milliers: /^-?\d{1,3}([ \u00A0\u202F]\d{3})+$/,
    point: /^-?\d+\.\d+$/,
    dateFr: /^(\d{1,2})([\/.\-])(\d{1,2})\2(\d{4})(?:[ T](\d{1,2}):(\d{2})(?::(\d{2}))?)?$/,
    dateIso: /^(\d{4})-(\d{2})-(\d{2})(?:[ T](\d{2}):(\d{2})(?::(\d{2}))?)?$/,
    dateCourte: /^\d{1,2}[\/.\-]\d{1,2}[\/.\-]\d{2}$/,
  };

  /** Numéro de série Excel, ou null si la date n'existe pas ou précède mars 1900. */
  function serieDate(a, m, j, h, mi, s) {
    const t = Date.UTC(a, m - 1, j);
    const d = new Date(t);
    if (d.getUTCFullYear() !== a || d.getUTCMonth() !== m - 1 || d.getUTCDate() !== j) return null;
    if (t < Date.UTC(1900, 2, 1) || h > 23 || mi > 59 || s > 59) return null;
    return Math.round((t - Date.UTC(1899, 11, 30)) / 86400000) + (h * 3600 + mi * 60 + s) / 86400;
  }
  function lireDate(v) {
    let m = RE.dateFr.exec(v);
    if (m) {
      const serie = serieDate(+m[4], +m[3], +m[1], +(m[5] || 0), +(m[6] || 0), +(m[7] || 0));
      return { serie, premier: +m[1], second: +m[3], heure: m[5] !== undefined, secondes: m[7] !== undefined, fr: true };
    }
    m = RE.dateIso.exec(v);
    if (m) return { serie: serieDate(+m[1], +m[2], +m[3], +(m[4] || 0), +(m[5] || 0), +(m[6] || 0)), heure: m[4] !== undefined, secondes: m[6] !== undefined, fr: false };
    return null;
  }

  /** Nombre que l'on peut écrire sans rien perdre, sinon null. */
  function lireNombre(v) {
    if (RE.zeroEnTete.test(v)) return null;
    let net = v; let decimales = 0; let milliers = false;
    if (RE.milliers.test(v) || RE.virgule.test(v)) {
      milliers = /[ \u00A0\u202F]/.test(v);
      net = v.replace(/[ \u00A0\u202F]/g, '').replace(',', '.');
    } else if (!RE.entier.test(v) && !RE.point.test(v)) return null;
    const point = net.indexOf('.');
    if (point >= 0) decimales = net.length - point - 1;
    const chiffres = net.replace(/[-.]/g, '').replace(/^0+/, '').length;
    if (point < 0 && chiffres > LIMITES.chiffresSurs) return null;
    if (chiffres > LIMITES.chiffresPrecis) return null;
    return { valeur: Number(net), decimales, milliers };
  }

  const citer = (v) => '« ' + (v.length > 30 ? v.slice(0, 30) + '…' : v) + ' »';

  function typerColonne(valeurs, sep) {
    const v = valeurs.map((x) => x.trim()).filter((x) => x !== '');
    const texte = (raison) => ({ type: 'texte', raison });
    if (!v.length) return texte('colonne vide');
    const zero = v.find((x) => RE.zeroEnTete.test(x) && !lireDate(x) && !RE.dateCourte.test(x));
    if (zero) return texte('commence par 0, comme ' + citer(zero) + ' (code, téléphone…) : gardé tel quel');
    const dates = v.map(lireDate);
    if (dates.some(Boolean)) {
      const k = dates.findIndex((d) => !d);
      if (k >= 0) return texte('dates mêlées à autre chose, comme ' + citer(v[k]) + ' : laissé en texte');
      const faux = dates.findIndex((d) => d.fr && d.second > 12 && d.premier <= 12);
      if (faux >= 0) return texte(citer(v[faux]) + ' ressemble à une date mois/jour (format américain) : laissé en texte');
      const k2 = dates.findIndex((d) => d.serie === null);
      if (k2 >= 0) return texte(citer(v[k2]) + ' : date inexistante ou antérieure à mars 1900, laissé en texte');
      const tranche = dates.some((d) => !d.fr || d.premier > 12);
      return { type: 'date', raison: tranche ? 'date lue dans l’ordre jour puis mois' : 'rien ne permet de distinguer jour et mois : LU EN JOUR/MOIS, à vérifier', aVerifier: !tranche };
    }
    if (v.some((x) => RE.dateCourte.test(x))) return texte('année sur deux chiffres : laissé en texte');
    const nombres = v.map(lireNombre);
    const k = nombres.findIndex((n) => !n);
    if (k < 0) {
      if (sep === ';' && v.some((x) => RE.point.test(x))) return texte('décimales écrites avec un point, comme ' + citer(v.find((x) => RE.point.test(x))) + ' : laissé en texte (choisissez « Nombre » si ce sont bien des décimales)');
      return { type: 'nombre', raison: 'que des nombres' };
    }
    if (RE.entier.test(v[k])) return texte('long numéro, comme ' + citer(v[k]) + ' : Excel l’abîmerait en nombre');
    if (nombres.some(Boolean)) return texte('nombres mêlés à autre chose, comme ' + citer(v[k]) + ' : laissé en texte');
    return texte('texte');
  }

  /** Lit le fichier : encodage, séparateur, lignes, colonnes et leur type proposé. */
  function examiner(octets, options) {
    const o = options || {};
    const lu = decoder(octets);
    const r = reparer(lu.texte);
    let texte = o.reparer === false ? lu.texte : r.texte;
    const perdus = (texte.match(/\uFFFD/g) || []).length;
    let controle = 0;
    texte = texte.replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F\uFFFE\uFFFF]/g, () => { controle += 1; return ''; });
    const det = detecterSeparateur(texte);
    const sep = o.sep || det.sep;
    const l = lireLignes(det.texte, sep);
    const lignes = l.lignes;
    if (!lignes.length) throw erreur('E-CSV-01', 'Le fichier ne contient aucune ligne.');
    if (lignes.length > LIMITES.maxLignes) throw erreur('E-CSV-04', 'Le fichier compte plus de ' + LIMITES.maxLignes + ' lignes : une feuille Excel ne peut pas les contenir.');
    let largeur = 0; let vides = 0;
    for (let i = 0; i < lignes.length; i++) {
      const li = lignes[i];
      if (li.length > largeur) largeur = li.length;
      if (li.every((c) => c === '')) vides += 1;
      for (const c of li) if (c.length > LIMITES.maxCaracteres) throw erreur('E-CSV-06', 'Ligne ' + (i + 1) + ' : un champ dépasse ' + LIMITES.maxCaracteres + ' caractères, le maximum d’une cellule Excel. Vérifiez qu’il ne manque pas un guillemet.');
    }
    if (largeur > LIMITES.maxColonnes) throw erreur('E-CSV-05', 'Le fichier compte plus de ' + LIMITES.maxColonnes + ' colonnes : vérifiez le séparateur.');
    const titres = o.titres !== false;
    const irreg = [];
    for (let i = 0; i < lignes.length; i++) if (lignes[i].length !== lignes[0].length && !lignes[i].every((c) => c === '')) irreg.push(i + 1);
    const colonnes = [];
    for (let c = 0; c < largeur; c++) {
      const valeurs = [];
      for (let i = titres ? 1 : 0; i < lignes.length; i++) valeurs.push(lignes[i][c] || '');
      const exemples = [];
      for (const x of valeurs) { if (x.trim() !== '' && exemples.indexOf(x) < 0) exemples.push(x); if (exemples.length === 3) break; }
      colonnes.push(Object.assign({ titre: titres ? (lignes[0][c] || '') : '', exemples }, typerColonne(valeurs, sep)));
    }
    return {
      encodage: lu.encodage, sep, titres, lignes, colonnes, largeur,
      reparations: r.nb, exemplesReparation: r.exemples, reparer: o.reparer !== false,
      perdus, controle, vides, irregulieres: irreg, guillemetsOuverts: l.guillemetsOuverts, multiLignes: l.multiLignes,
    };
  }

  // ---------- Écriture ----------
  function hacher(h, t) { for (let i = 0; i < t.length; i++) { h ^= t.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0; } return h; }
  const lettres = (n) => { let s = ''; for (let k = n; k > 0; k = Math.floor((k - 1) / 26)) s = String.fromCharCode(65 + ((k - 1) % 26)) + s; return s; };
  const protegerEchappements = (t) => t.replace(/_x([0-9A-Fa-f]{4})_/g, '_x005F_x$1_');

  /** Convertit selon les types choisis. Retourne les octets et le bilan. */
  async function fabriquer(examen, types, nomFeuille) {
    const { lignes, largeur, titres } = examen;
    const formats = []; // formats de nombre personnalisés
    const styles = [{ num: 0, gras: false }, { num: 0, gras: true }];
    const styleDe = (num) => {
      let k = styles.findIndex((s) => !s.gras && s.num === num);
      if (k < 0) { k = styles.length; styles.push({ num, gras: false }); }
      return k;
    };
    const formatPerso = (code) => { let k = formats.indexOf(code); if (k < 0) { k = formats.length; formats.push(code); } return 164 + k; };
    const nonConverties = new Array(largeur).fill(0);

    const styleColonne = [];
    for (let c = 0; c < largeur; c++) {
      if (types[c] === 'nombre') {
        let dec = 0; let mil = false;
        for (let i = titres ? 1 : 0; i < lignes.length; i++) {
          const n = lireNombre((lignes[i][c] || '').trim());
          if (n) { if (n.decimales > dec) dec = n.decimales; if (n.milliers) mil = true; }
        }
        styleColonne[c] = dec > 10 || (!dec && !mil) ? 0 : styleDe(formatPerso((mil ? '#,##0' : '0') + (dec ? '.' + '0'.repeat(dec) : '')));
      }
    }
    const styleDateCourte = () => styleDe(14);
    const styleDateHeure = () => styleDe(22);
    const styleDateSecondes = () => styleDe(formatPerso('dd/mm/yyyy hh:mm:ss'));

    const xml = []; const largeurs = new Array(largeur).fill(8); let h = 2166136261; let cellules = 0;
    for (let i = 0; i < lignes.length; i++) {
      const li = lignes[i]; const enTete = titres && i === 0;
      let ligne = '<row r="' + (i + 1) + '">';
      for (let c = 0; c < li.length; c++) {
        const brut = li[c];
        if (brut === '') continue;
        const ref = lettres(c + 1) + (i + 1);
        if (i < 200 && brut.length + 2 > largeurs[c]) largeurs[c] = Math.min(60, brut.length + 2);
        let ecrit = null;
        if (!enTete && types[c] === 'nombre') {
          const n = lireNombre(brut.trim());
          if (n) { ecrit = '<c r="' + ref + '"' + (styleColonne[c] ? ' s="' + styleColonne[c] + '"' : '') + '><v>' + n.valeur + '</v></c>'; h = hacher(h, ref + 'n' + n.valeur); }
          else if (brut.trim() !== '') nonConverties[c] += 1;
        } else if (!enTete && types[c] === 'date') {
          const d = lireDate(brut.trim());
          if (d && d.serie !== null) {
            const s = d.secondes ? styleDateSecondes() : d.heure ? styleDateHeure() : styleDateCourte();
            ecrit = '<c r="' + ref + '" s="' + s + '"><v>' + d.serie + '</v></c>'; h = hacher(h, ref + 'n' + d.serie);
          } else if (brut.trim() !== '') nonConverties[c] += 1;
        }
        if (ecrit === null) {
          ecrit = '<c r="' + ref + '"' + (enTete ? ' s="1"' : '') + ' t="inlineStr"><is><t xml:space="preserve">' + echapper(protegerEchappements(brut)) + '</t></is></c>';
          h = hacher(h, ref + 't' + brut);
        }
        ligne += ecrit; cellules += 1;
      }
      xml.push(ligne + '</row>');
      if (i % 5000 === 4999) await X().cede();
    }

    const NS = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main';
    const NSR = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships';
    const tete = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n';
    const dern = lettres(Math.max(1, largeur)) + Math.max(1, lignes.length);
    const feuille = tete + '<worksheet xmlns="' + NS + '"><dimension ref="A1:' + dern + '"/><sheetViews><sheetView workbookViewId="0">'
      + (titres && lignes.length > 1 ? '<pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/>' : '')
      + '</sheetView></sheetViews><sheetFormatPr defaultRowHeight="15"/><cols>'
      + largeurs.map((w, c) => '<col min="' + (c + 1) + '" max="' + (c + 1) + '" width="' + w + '" customWidth="1"/>').join('')
      + '</cols><sheetData>' + xml.join('') + '</sheetData>' + (titres && lignes.length > 1 ? '<autoFilter ref="A1:' + dern + '"/>' : '') + '</worksheet>';

    const feuilleNom = (nomFeuille || 'Données').replace(/[\\\/?*\[\]:]/g, ' ').replace(/^'+|'+$/g, '').slice(0, 31).trim() || 'Données';
    const nomFiltre = titres && lignes.length > 1
      ? '<definedNames><definedName name="_xlnm._FilterDatabase" localSheetId="0" hidden="1">\'' + echapper(feuilleNom.replace(/'/g, "''")) + '\'!$A$1:$' + lettres(Math.max(1, largeur)) + '$' + lignes.length + '</definedName></definedNames>' : '';
    const zip = new racine.JSZip();
    zip.file('[Content_Types].xml', tete + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/></Types>');
    zip.file('_rels/.rels', tete + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="' + NSR + '/officeDocument" Target="xl/workbook.xml"/></Relationships>');
    zip.file('xl/workbook.xml', tete + '<workbook xmlns="' + NS + '" xmlns:r="' + NSR + '"><bookViews><workbookView/></bookViews><sheets><sheet name="' + echapper(feuilleNom) + '" sheetId="1" r:id="rId1"/></sheets>' + nomFiltre + '</workbook>');
    zip.file('xl/_rels/workbook.xml.rels', tete + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="' + NSR + '/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="' + NSR + '/styles" Target="styles.xml"/></Relationships>');
    zip.file('xl/styles.xml', tete + '<styleSheet xmlns="' + NS + '">'
      + (formats.length ? '<numFmts count="' + formats.length + '">' + formats.map((f, k) => '<numFmt numFmtId="' + (164 + k) + '" formatCode="' + echapper(f) + '"/>').join('') + '</numFmts>' : '')
      + '<fonts count="2"><font><sz val="11"/><name val="Calibri"/><family val="2"/></font><font><b/><sz val="11"/><name val="Calibri"/><family val="2"/></font></fonts>'
      + '<fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills>'
      + '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
      + '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
      + '<cellXfs count="' + styles.length + '">' + styles.map((s) => '<xf numFmtId="' + s.num + '" fontId="' + (s.gras ? 1 : 0) + '" fillId="0" borderId="0" xfId="0"' + (s.num ? ' applyNumberFormat="1"' : '') + (s.gras ? ' applyFont="1"' : '') + '/>').join('') + '</cellXfs>'
      + '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>');
    zip.file('xl/worksheets/sheet1.xml', feuille);
    const octets = await zip.generateAsync({ type: 'uint8array', compression: 'DEFLATE', compressionOptions: { level: 6 } });
    return { octets, cellules, empreinte: h, nonConverties };
  }

  const dechapper = (t) => t.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#13;/g, '\r').replace(/&amp;/g, '&').replace(/_x005F_(x[0-9A-Fa-f]{4}_)/g, '_$1');

  /** Relit le fichier produit (et non ce qui est en mémoire) et recalcule l'empreinte. */
  async function verifier(octets) {
    const zip = await racine.JSZip.loadAsync(octets);
    const xml = await zip.file('xl/worksheets/sheet1.xml').async('string');
    const re = /<c r="([A-Z]+\d+)"(?: s="\d+")?(?: t="inlineStr")?>(?:<v>([^<]*)<\/v>|<is><t xml:space="preserve">([^<]*)<\/t><\/is>)<\/c>/g;
    let h = 2166136261; let cellules = 0; let m;
    while ((m = re.exec(xml))) {
      h = hacher(h, m[2] !== undefined ? m[1] + 'n' + Number(m[2]) : m[1] + 't' + dechapper(m[3]));
      cellules += 1;
    }
    return { cellules, empreinte: h };
  }

  DX.csv = { LIMITES, SEPARATEURS, decoder, reparer, lireLignes, detecterSeparateur, lireNombre, lireDate, typerColonne, examiner, fabriquer, verifier };
})(typeof globalThis !== 'undefined' ? globalThis : this);
