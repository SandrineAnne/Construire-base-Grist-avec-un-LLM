// SPDX-License-Identifier: EUPL-1.2
/* Contrôle et remise en forme de fichiers à importer dans une base Grist : les MÊMES règles que scripts/preparer_import.py.
 * tests/test_outils_navigateur.py compare les deux sur les mêmes fichiers : toute règle changée ici l'est aussi là-bas.
 * Aucun écran, aucun réseau. Rien n'est importé : l'outil prépare, la personne importe dans Grist. */
(function (racine) {
  'use strict';
  const INVISIBLES = /[\u200b\u200c\u200d\u2060\ufeff\u00ad]/g, ESPACES = /[\u00a0\u202f\u2007\t\r\n]+/g;
  const MOIS = { janvier: 1, janv: 1, jan: 1, fevrier: 2, fevr: 2, fev: 2, mars: 3, mar: 3, avril: 4, avr: 4, mai: 5, juin: 6, juillet: 7, juil: 7, aout: 8, septembre: 9, sept: 9, sep: 9, octobre: 10, oct: 10, novembre: 11, nov: 11, decembre: 12, dec: 12 };
  const VRAI = new Set(['vrai', 'true', 'oui', 'o', 'yes', 'y', '1', 'x', 'ok', 'fait']), FAUX = new Set(['faux', 'false', 'non', 'n', 'no', '0', '-']);
  const QUOI_FAIRE = {
    'date illisible': 'écrire la date en JJ/MM/AAAA dans le fichier d’origine, ou laisser vide si elle est inconnue',
    'date impossible': 'la date n’existe pas (31/02, 00/05…) : vérifier dans le dossier papier',
    'date improbable': 'date avant 1900 ou très loin dans le futur : souvent une faute de frappe sur l’année',
    'nombre illisible': 'garder seulement le nombre (sans unité ni texte) ; une précision va dans une colonne de commentaire',
    'case à cocher illisible': 'écrire oui ou non',
    'valeur hors liste': 'choisir la valeur à retenir ci-dessus, ou ajouter ce choix à la colonne dans Grist si c’est un vrai cas',
    'référence introuvable': 'la ligne visée n’existe pas dans la table de référence : choisir la bonne ci-dessus, ou ajouter cette ligne au fichier de la table de référence',
    'référence ambiguë': 'plusieurs lignes de la table visée s’écrivent pareil : les rendre distinctes dans la table de référence',
    'doublon exact': 'ligne identique à une autre : retirée du fichier prêt à importer (rien à faire)',
    'doublon de clé': 'même chose enregistrée deux fois avec des détails différents : garder la bonne ligne dans le fichier d’origine',
    'libellé en double': 'deux lignes portent le même nom alors que d’autres tables y font référence : les distinguer (ajouter la commune, un numéro…)',
    'texte réparé': 'accents abîmés par un mauvais encodage, réparés automatiquement (vérifier quelques lignes)',
    'colonne inconnue': 'en-tête sans colonne correspondante dans la base : renommer l’en-tête comme dans le modèle, ou la colonne sera ignorée',
    'colonne calculée': 'colonne calculée par une formule dans la base : elle ne s’importe pas, rien à faire',
  };
  const GRAVES = new Set(['date illisible', 'date impossible', 'nombre illisible', 'case à cocher illisible', 'valeur hors liste', 'référence introuvable', 'référence ambiguë', 'doublon de clé', 'libellé en double']);

  const norm = (v) => String(v == null ? '' : v).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
  const cle = (v) => norm(v).replace(/ /g, '');

  /* Accents abîmés : du texte UTF-8 lu comme du Windows-1252, que l'on relit correctement. */
  const CP = { 0x20ac: 0x80, 0x201a: 0x82, 0x0192: 0x83, 0x201e: 0x84, 0x2026: 0x85, 0x2020: 0x86, 0x2021: 0x87, 0x02c6: 0x88, 0x2030: 0x89, 0x0160: 0x8a, 0x2039: 0x8b, 0x0152: 0x8c, 0x017d: 0x8e, 0x2018: 0x91, 0x2019: 0x92, 0x201c: 0x93, 0x201d: 0x94, 0x2022: 0x95, 0x2013: 0x96, 0x2014: 0x97, 0x02dc: 0x98, 0x2122: 0x99, 0x0161: 0x9a, 0x203a: 0x9b, 0x0153: 0x9c, 0x017e: 0x9e, 0x0178: 0x9f };
  function reparer(s) {
    const o = [];
    for (const c of s) { const n = c.codePointAt(0); if (n < 0x80 || (n >= 0xa0 && n <= 0xff)) o.push(n); else if (CP[n]) o.push(CP[n]); else return null; }
    try { return new TextDecoder('utf-8', { fatal: true }).decode(new Uint8Array(o)); } catch (e) { return null; }
  }
  function nettoyer(v) {
    let s = String(v == null ? '' : v).replace(ESPACES, ' ').replace(INVISIBLES, '').trim().replace(/ {2,}/g, ' ');
    if (/Ã[\u0080-\u00bf]|Ã[ ©¨ª«´®¯§¢£¤¹»¼]|â€/.test(s)) { const t = reparer(s); if (t != null && t !== s) return [t, true]; }
    return [s, false];
  }

  /* ---------- lecture des fichiers ---------- */
  function decoder(octets) {
    try { return new TextDecoder('utf-8', { fatal: true }).decode(octets).replace(/^\ufeff/, ''); } catch (e) { return new TextDecoder('windows-1252').decode(octets); }
  }
  function lireCSV(texte) {
    const premiere = texte.split(/\r\n|\r|\n/, 1)[0] || '';
    const compter = (c) => premiere.split(c).length - 1;
    let sep = ';'; for (const c of [',', '\t']) if (compter(c) > compter(sep)) sep = c;
    const rows = []; let r = [], c = '', q = false, debut = true;
    for (let i = 0; i < texte.length; i++) {
      const x = texte[i];
      if (q) { if (x === '"') { if (texte[i + 1] === '"') { c += '"'; i++; } else q = false; } else c += x; continue; }
      if (x === '"' && debut) { q = true; debut = false; continue; }
      if (x === sep) { r.push(c); c = ''; debut = true; continue; }
      if (x === '\r' || x === '\n') { if (x === '\r' && texte[i + 1] === '\n') i++; if (r.length || c !== '' || !debut) r.push(c); rows.push(r); r = []; c = ''; debut = true; continue; }
      c += x; debut = false;
    }
    if (r.length || c !== '' || !debut) { r.push(c); rows.push(r); }
    return rows;
  }
  /** Classeur : une feuille = une table. Dates en AAAA-MM-JJ, nombres sans mise en forme, résultats des formules. */
  function lireClasseur(octets) {
    const wb = racine.XLSX.read(octets, { type: 'array', cellDates: false, cellNF: true });
    const d1904 = !!(wb.Workbook && wb.Workbook.WBProps && wb.Workbook.WBProps.date1904);
    return wb.SheetNames.map((nom) => {
      const ws = wb.Sheets[nom], rows = [];
      if (ws && ws['!ref']) {
        const P = racine.XLSX.utils.decode_range(ws['!ref']);
        for (let i = 0; i <= P.e.r; i++) {
          const L = [];
          for (let j = P.s.c; j <= P.e.c; j++) {
            const c = ws[racine.XLSX.utils.encode_cell({ r: i, c: j })]; let v = '';
            if (c && c.v != null && c.t !== 'e') {
              if (c.t === 'n' && c.z && racine.XLSX.SSF.is_date(c.z)) { const d = racine.XLSX.SSF.parse_date_code(c.v, { date1904: d1904 }); v = d ? d.y + '-' + String(d.m).padStart(2, '0') + '-' + String(d.d).padStart(2, '0') : String(c.v); }
              else v = c.t === 'b' ? (c.v ? 'true' : 'false') : String(c.v);
            }
            L.push(v);
          }
          rows.push(L);
        }
      }
      return { nom, rows };
    });
  }

  /* ---------- valeurs ---------- */
  function dateValide(a, m, j) {
    const d = new Date(Date.UTC(2000, 0, 1)); d.setUTCFullYear(a, m - 1, j);
    if (a < 1 || a > 9999 || d.getUTCFullYear() !== a || d.getUTCMonth() !== m - 1 || d.getUTCDate() !== j) return [null, 'date impossible'];
    return [{ a, iso: String(a).padStart(4, '0') + '-' + String(m).padStart(2, '0') + '-' + String(j).padStart(2, '0') }, null];
  }
  function lireDate(v) {
    const s = v.trim(); let m;
    if (/^\d{4,5}(\.0+)?$/.test(s) && Number(s) >= 20000 && Number(s) <= 80000) { const d = new Date(Date.UTC(1899, 11, 30) + Math.trunc(Number(s)) * 864e5); return dateValide(d.getUTCFullYear(), d.getUTCMonth() + 1, d.getUTCDate()); }
    if ((m = /^(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})(?:[ T].*)?$/.exec(s))) return dateValide(+m[1], +m[2], +m[3]);
    if ((m = /^(\d{1,2})[-/. ](\d{1,2})[-/. ](\d{2}|\d{4})(?: .*)?$/.exec(s))) { let a = +m[3]; if (a < 100) a += a < 50 ? 2000 : 1900; return dateValide(a, +m[2], +m[1]); }
    if ((m = /^(?:(\d{1,2})(?:er)?\s+)?([a-z]+)\s+(\d{4}|\d{2})$/.exec(norm(s))) && MOIS[m[2]]) { let a = +m[3]; if (a < 100) a += 2000; return dateValide(a, MOIS[m[2]], +(m[1] || 1)); }
    return [null, 'date illisible'];
  }
  function lireNombre(v, entier) {
    let s = v.trim().replace(/[ \u00a0\u202f]/g, '').replace(/(€|eur|euros?|%|ht|ttc|h|kg|m2|m²|m)$/i, '');
    if (/^-?\d{1,3}(\.\d{3})+(,\d+)?$/.test(s)) s = s.replace(/\./g, '').replace(',', '.');
    else if (/^-?\d{1,3}(,\d{3})+(\.\d+)?$/.test(s)) s = s.replace(/,/g, '');
    else s = s.replace(/,/g, '.');
    if (!/^[-+]?(\d+\.?\d*|\.\d+)$/.test(s)) return [null, 'nombre illisible'];
    const x = Number(s); if (entier && x !== Math.trunc(x)) return [null, 'nombre illisible'];
    return [String(x === 0 ? 0 : x), null];
  }
  /* Ressemblance de deux textes, entre 0 et 1 (même calcul que difflib de Python : plus longs blocs communs). */
  function ressemblance(a, b) {
    const pos = new Map(); for (let j = 0; j < b.length; j++) { if (!pos.has(b[j])) pos.set(b[j], []); pos.get(b[j]).push(j); }
    let M = 0; const pile = [[0, a.length, 0, b.length]];
    while (pile.length) {
      const [al, ah, bl, bh] = pile.pop(); let bi = al, bj = bl, bk = 0, L = new Map();
      for (let i = al; i < ah; i++) { const N = new Map(); for (const j of pos.get(a[i]) || []) { if (j < bl) continue; if (j >= bh) break; const k = (L.get(j - 1) || 0) + 1; N.set(j, k); if (k > bk) { bi = i - k + 1; bj = j - k + 1; bk = k; } } L = N; }
      if (bk) { M += bk; pile.push([al, bi, bl, bj], [bi + bk, ah, bj + bk, bh]); }
    }
    return a.length + b.length ? 2 * M / (a.length + b.length) : 1;
  }
  /** Valeur exacte de la base pour une valeur écrite autrement : sûre (casse, accents, espaces) ou proche. */
  function proposer(valeur, possibles) {
    const k = cle(valeur), sures = possibles.filter((p) => cle(p) === k);
    if (sures.length === 1) return [sures[0], true];
    if (sures.length > 1) return [null, false];
    const n = norm(valeur); let best = null, bs = 0.8;
    for (const p of possibles) { const q = norm(p), s = ressemblance(q, n); if (s >= 0.8 && (best === null || s > bs || (s === bs && q > norm(best)))) { best = p; bs = s; } }
    return best === null ? [null, false] : [possibles.find((p) => norm(p) === norm(best)), false];
  }

  /* ---------- le modèle .grist ---------- */
  let SQLP = null;
  function sql() {
    if (!SQLP) { const bin = atob(racine.__WASM_B64__), o = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) o[i] = bin.charCodeAt(i); SQLP = racine.initSqlJs({ wasmBinary: o.buffer }); }
    return SQLP;
  }
  async function lireModele(octets) {
    if (new TextDecoder('latin1').decode(octets.slice(0, 15)) !== 'SQLite format 3') throw new Error('Ce fichier n’est pas un document Grist (.grist). Dans Grist : menu de partage > Télécharger.');
    const S = await sql(), db = new S.Database(octets);
    const q = (s) => { const r = db.exec(s); return r.length ? r[0].values : []; };
    const nomT = new Map(q("select id, tableId from _grist_Tables where summarySourceTable = 0 and tableId not like 'GristHidden%'")), cols = {}, parRef = {};
    for (const [ref, parent, id, label, type, isF, formule, wo, vis] of q('select id, parentId, colId, label, type, isFormula, formula, widgetOptions, visibleCol from _grist_Tables_column order by parentPos')) {
      let o = {}; try { o = JSON.parse(wo || '{}') || {}; } catch (e) { /* options illisibles : sans choix */ }
      const x = { ref, id, label: label || id, type: type || 'Any', formule: !!(isF && formule), choix: o.choices || [], vis };
      parRef[ref] = x; (cols[parent] = cols[parent] || []).push(x);
    }
    const struct = {}, existants = {};
    for (const [ref, t] of nomT) {
      struct[t] = (cols[ref] || []).filter((x) => x.id !== 'manualSort' && x.id.indexOf('gristHelper') !== 0 && x.type !== 'ManualSortPos');
      struct[t].forEach((x) => { const m = /^(?:Ref|RefList):(.+)$/.exec(x.type); if (m) { x.cible = m[1]; x.cibleCol = parRef[x.vis] ? parRef[x.vis].id : null; } });
    }
    for (const t in struct) { existants[t] = {}; for (const x of struct[t]) if (!x.formule) { try { existants[t][x.id] = q('select "' + x.id + '" from "' + t + '"').map((r) => r[0]); } catch (e) { /* colonne absente du fichier */ } } }
    db.close();
    return { struct, existants };
  }
  /** Ligne des titres : parmi les dix premières, celle qui nomme le plus de colonnes de la table (la première en cas d'égalité). */
  function devinerTitres(rows, colonnes) {
    const noms = new Set(); colonnes.forEach((x) => { noms.add(cle(x.label)); noms.add(cle(x.id)); });
    let best = 0, n = 0; rows.slice(0, 10).forEach((r, i) => { const k = r.filter((c) => noms.has(cle(c)) && cle(c)).length; if (k > n) { n = k; best = i; } });
    return best;
  }
  const tableDuNom = (struct, nom) => Object.keys(struct).find((t) => cle(t) === cle(String(nom).replace(/^(modele_|\d+[_ -]*)/i, ''))) || '';
  function ordreImport(struct, tables) {
    const ordre = [], fait = new Set(), tri = (l) => [...l].sort((a, b) => (a < b ? -1 : a > b ? 1 : 0));
    const voir = (t, pile) => { if (fait.has(t) || pile.includes(t)) return; tri(new Set(struct[t].filter((x) => x.cible && !x.formule && x.cible !== t).map((x) => x.cible))).forEach((d) => { if (tables.includes(d)) voir(d, pile.concat(t)); }); fait.add(t); ordre.push(t); };
    tri(tables).forEach((t) => voir(t, [])); return ordre;
  }

  /* ---------- le contrôle ----------
     fichiers : { Table: [[en-têtes], [ligne], …] } ; debuts : { Table: numéro de la ligne des titres dans le fichier (1 par défaut) } ; retenues : { 'Table|colonne|cléValeur': valeur choisie } ; cles : { Table: [colonnes] } */
  const cleRet = (t, col, v) => t + '|' + col + '|' + cle(v);
  function preparer(modele, fichiers, retenues, cles, debuts) {
    const { struct, existants } = modele; retenues = retenues || {}; cles = cles || {}; debuts = debuts || {};
    const cibles = {}; for (const t in struct) struct[t].forEach((x) => { if (x.cible && x.cibleCol) (cibles[x.cible] = cibles[x.cible] || new Set()).add(x.cibleCol); });
    const valeursRef = {}, R = { ordre: ordreImport(struct, Object.keys(fichiers)), tables: {}, comptes: {}, auto: {}, problemes: [], details: [], inconnues: new Map() };
    const auto = (k) => { R.auto[k] = (R.auto[k] || 0) + 1; }, limite = new Date().getFullYear() + 30;
    const inconnue = (t, col, v, p, possibles, ret) => { const k = t + '|' + col + '|' + v; if (!R.inconnues.has(k)) R.inconnues.set(k, { table: t, colonne: col, valeur: v, n: 0, proposition: p || '', possibles, retenue: ret || '' }); R.inconnues.get(k).n++; };
    for (const t of R.ordre) {
      const rows = fichiers[t], cs = struct[t], parJ = new Map(), entetes = rows[0] || [];
      entetes.forEach((h, j) => {
        const h2 = nettoyer(h)[0], x = cs.find((c) => cle(c.label) === cle(h2) || cle(c.id) === cle(h2));
        if (!x) { R.problemes.push([t, h2 || 'colonne ' + (j + 1), 'colonne inconnue', null]); return; }
        if (x.formule) { R.problemes.push([t, x.label, 'colonne calculée', null]); return; }
        parJ.set(j, x);
      });
      const colsOut = [...new Set([...parJ.values()].map((x) => x.id))], sortie = [], vus = new Map(); let vides = 0;
      rows.slice(1).forEach((r, n) => {
        const i = n + 1 + (debuts[t] || 1); if (!r.some((c) => String(c == null ? '' : c).trim())) { vides++; return; }
        const rec = {};
        parJ.forEach((x, j) => {
          const brut = j < r.length ? r[j] : ''; let [v, repare] = nettoyer(brut), pb = null, prop = null;
          if (repare) { auto('texte réparé'); R.details.push([t, i, x.label, brut, 'texte réparé', v]); }
          const base = x.type.split(':')[0]; if (v === '') { rec[x.id] = ''; return; }
          if (base === 'Date' || base === 'DateTime') {
            let d; [d, pb] = lireDate(v); if (d && !(d.a >= 1900 && d.a <= limite)) pb = 'date improbable';
            if (d && pb === null) { if (d.iso !== v) auto('date remise au format'); v = d.iso; }
          } else if (base === 'Int' || base === 'Numeric') {
            let x2; [x2, pb] = lireNombre(v, base === 'Int'); if (x2 !== null) { if (x2 !== v) auto('nombre remis au format'); v = x2; }
          } else if (base === 'Bool') {
            const k = norm(v); if (VRAI.has(k) || FAUX.has(k)) v = VRAI.has(k) ? 'true' : 'false'; else pb = 'case à cocher illisible';
          } else if (((base === 'Choice' || base === 'ChoiceList') && x.choix.length) || ((base === 'Ref' || base === 'RefList') && x.cibleCol)) {
            const ref = base.indexOf('Ref') === 0, seul = base === 'Choice' || base === 'Ref';
            const possibles = ref ? valeursRef[x.cible + '|' + x.cibleCol] || ((existants[x.cible] || {})[x.cibleCol] || []).filter((p) => p !== null && p !== '').map(String) : x.choix;
            const res = (seul ? [v] : v.split(ref ? /[;,|]/ : /[;,/|]/).map((m) => m.trim()).filter(Boolean)).map((m) => {
              if (possibles.includes(m) && (!ref || possibles.filter((q) => cle(q) === cle(m)).length === 1)) return m;
              const ret = retenues[cleRet(t, x.label, m)], [p, sur] = proposer(m, possibles);
              if (ret) { auto('valeur choisie à la main'); inconnue(t, x.label, m, p, possibles, ret); return ret; }
              if (sur) { auto(ref ? 'référence réécrite exactement' : 'valeur de liste réécrite exactement'); return p; }
              pb = !ref ? 'valeur hors liste' : possibles.some((q) => cle(q) === cle(m)) ? 'référence ambiguë' : 'référence introuvable'; prop = p; inconnue(t, x.label, m, p, possibles); return m;
            });
            v = seul ? res[0] : res.join(',');
          }
          if (pb) { R.problemes.push([t, x.label, pb, i]); R.details.push([t, i, x.label, brut, pb, prop || '']); }
          rec[x.id] = v;
        });
        const e = colsOut.map((c) => cle(rec[c] || '')).join('\u0001');
        if (vus.has(e)) { R.problemes.push([t, '(ligne entière)', 'doublon exact', i]); R.details.push([t, i, '', '', 'doublon exact', 'identique à la ligne ' + vus.get(e)]); return; }
        vus.set(e, i); rec._ligne = i; sortie.push(rec);
      });
      if (cles[t] && cles[t].length) {
        const G = new Map(); sortie.forEach((rec) => { const k = cles[t].map((c) => cle(rec[c] || '')); if (k.some(Boolean)) { const s = k.join('\u0001'); if (!G.has(s)) G.set(s, []); G.get(s).push(rec._ligne); } });
        const nom = cles[t].map((c) => cs.find((x) => x.id === c).label).join('+');
        G.forEach((ls) => ls.slice(1).forEach((l) => { R.problemes.push([t, nom, 'doublon de clé', l]); R.details.push([t, l, nom, '', 'doublon de clé', 'même chose qu’à la ligne ' + ls[0]]); }));
      }
      (cibles[t] || new Set()).forEach((col) => {
        const vals = sortie.map((r) => r[col] || '').filter(Boolean), n = {}; valeursRef[t + '|' + col] = vals; vals.forEach((v) => { n[cle(v)] = (n[cle(v)] || 0) + 1; });
        const lab = (cs.find((x) => x.id === col) || {}).label || col;
        sortie.forEach((r) => { if (r[col] && n[cle(r[col])] > 1) { R.problemes.push([t, lab, 'libellé en double', r._ligne]); R.details.push([t, r._ligne, lab, r[col], 'libellé en double', '']); } });
      });
      R.tables[t] = [colsOut.map((c) => cs.find((x) => x.id === c).label)].concat(sortie.map((r) => colsOut.map((c) => r[c] || '')));
      R.comptes[t] = { lues: rows.length - 1 - vides, pretes: sortie.length, vides };
    }
    R.graves = R.problemes.filter((p) => GRAVES.has(p[2])).length;
    return R;
  }

  const caseCSV = (v, sep) => { const s = String(v == null ? '' : v); return s.indexOf(sep) >= 0 || /["\r\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; };
  const versCSV = (rows, sep) => '\ufeff' + rows.map((r) => r.map((v) => caseCSV(v, sep || ',')).join(sep || ',')).join('\r\n') + '\r\n';
  /** Rapport sans aucune valeur des données : il peut être montré à un assistant en ligne. */
  function rapport(R) {
    const r = ['# Préparation de l’import', '', 'Ordre d’import : ' + R.ordre.join(' → ') + '.', '', (R.graves ? '**' + R.graves + ' point(s) à décider avant l’import.** ' : '**Prêt à importer.** ') + 'Ce rapport ne contient aucune valeur des données : il peut être montré à un assistant en ligne.', '', '| Table | Lignes lues | Lignes prêtes | Lignes vides ignorées |', '|---|---|---|---|'];
    R.ordre.forEach((t) => { const c = R.comptes[t]; r.push('| ' + t + ' | ' + c.lues + ' | ' + c.pretes + ' | ' + c.vides + ' |'); });
    if (Object.keys(R.auto).length) { r.push('', '## Corrigé automatiquement (rien à faire)', ''); Object.keys(R.auto).forEach((k) => r.push('- ' + k + ' : ' + R.auto[k])); }
    if (R.problemes.length) {
      r.push('', '## À regarder', ''); regrouper(R).forEach((g) => { r.push('**' + g.table + ' — ' + g.probleme + '**' + (g.grave ? ' (bloquant)' : '') + ' : ' + g.quoi + '.'); g.colonnes.forEach((c) => r.push('- ' + c.colonne + (c.lignes.length ? ' : ' + c.lignes.length + ' ligne(s) — ' + c.lignes.slice(0, 15).join(', ') + (c.lignes.length > 15 ? ' …' : '') : ''))); r.push(''); });
    }
    r.push('', '## Importer', '', 'Dans Grist, table par table, dans l’ordre ci-dessus : Ajouter > Importer depuis un fichier > le CSV > destination : la table existante. Contrôler le nombre de lignes, et qu’aucune cellule n’est rouge dans les colonnes de référence. Ensuite, supprimer ces fichiers : ils contiennent les données.');
    return r.join('\n') + '\n';
  }
  function regrouper(R) {
    const m = new Map();
    R.ordre.forEach((t) => Object.keys(QUOI_FAIRE).forEach((pb) => R.problemes.filter((p) => p[0] === t && p[2] === pb).forEach((p) => {
      const k = t + '|' + pb; if (!m.has(k)) m.set(k, { table: t, probleme: pb, grave: GRAVES.has(pb), quoi: QUOI_FAIRE[pb], colonnes: [] });
      const g = m.get(k); let c = g.colonnes.find((x) => x.colonne === p[1]); if (!c) g.colonnes.push(c = { colonne: p[1], lignes: [] }); if (p[3]) c.lignes.push(p[3]);
    })));
    return [...m.values()];
  }
  racine.PI = { norm, cle, nettoyer, decoder, lireCSV, lireClasseur, lireDate, lireNombre, proposer, ressemblance, lireModele, tableDuNom, devinerTitres, ordreImport, preparer, cleRet, versCSV, rapport, regrouper };
})(typeof globalThis !== 'undefined' ? globalThis : this);
