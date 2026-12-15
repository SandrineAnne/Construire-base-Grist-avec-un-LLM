// SPDX-License-Identifier: EUPL-1.2
/* Comparateur Grist et Excel — cœur : lecture des fichiers, correspondance des colonnes et des valeurs, contrôles.
 * Aucun écran, aucun réseau : tout se passe en mémoire, dans le navigateur. L'écran est dans ecran.js.
 * RG-01 : rien de ce qui vient d'un fichier n'est interprété comme du code ni inséré comme du HTML.
 * RG-02 : chaque constat renvoie à un onglet et à une ligne Excel (ou à une ligne Grist).
 * RG-03 : une correspondance approximative n'est jamais appliquée sans accord, sauf sur une liste de choix si l'agent l'accepte.
 * RG-04 : le fichier produit ne contient que des valeurs (aucune formule) ; les exports CSV neutralisent = + - @.
 * RG-05 : un réglage (.json) ne contient que des noms de tables, de colonnes et des règles, jamais de données. */
(function (racine) {
  'use strict';
  const CG = racine.CG || (racine.CG = {});
  const SEP = String.fromCharCode(1);

  /* ---------- textes ---------- */
  function norm(s) {
    if (s === null || s === undefined) return '';
    return String(s).normalize('NFKD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
  }
  const INVISIBLES = new RegExp('[' + String.fromCharCode(160, 8203, 8239, 65279) + ']', 'g');
  function clean(s) { return s === null || s === undefined ? '' : String(s).replace(INVISIBLES, ' ').replace(/^\s*#Invalid Ref:\s*/i, '').replace(/\s+/g, ' ').trim(); }
  function famKey(n) { return n.replace(/\b\d+\b/, '#'); }
  function fmtInt(n) { return Number(n).toLocaleString('fr-FR'); }
  function colLetter(i) { let s = ''; i++; while (i > 0) { const m = (i - 1) % 26; s = String.fromCharCode(65 + m) + s; i = Math.floor((i - 1) / 26); } return s; }
  /* équivalent de rapidfuzz.fuzz.ratio : 100 × 2 × LCS / (|a| + |b|) */
  function ratio(a, b) {
    if (!a.length && !b.length) return 100;
    if (!a.length || !b.length) return 0;
    let prev = new Uint16Array(b.length + 1), cur = new Uint16Array(b.length + 1);
    for (let i = 1; i <= a.length; i++) {
      cur[0] = 0;
      for (let j = 1; j <= b.length; j++) cur[j] = a.charCodeAt(i - 1) === b.charCodeAt(j - 1) ? prev[j - 1] + 1 : Math.max(prev[j], cur[j - 1]);
      const t = prev; prev = cur; cur = t;
    }
    return 200 * prev[b.length] / (a.length + b.length);
  }
  function numeroEnTete(s) {
    const m = /^\s*(?:[a-zé]+\s*)?(\d+(?:[.,]\d+)?)(?!\d)/i.exec(String(s || ''));
    return m ? String(parseFloat(m[1].replace(',', '.'))) : '';
  }
  function regex(src) { try { return new RegExp(src, 'i'); } catch (e) { return null; } }

  /* ---------- dates ---------- */
  function serialISO(n, d1904, avecHeure) {
    const d = new Date(Math.round((n + (d1904 ? 1462 : 0) - 25569) * 86400000));
    if (isNaN(d)) return '';
    return avecHeure ? d.toISOString().slice(0, 19).replace('T', ' ') : d.toISOString().slice(0, 10);
  }
  function isoSerial(iso) {
    const m = /^(\d{4})-(\d{2})-(\d{2})(?:[ T](\d{2}):(\d{2})(?::(\d{2}))?)?/.exec(iso);
    if (!m) return null;
    const ms = Date.UTC(+m[1], +m[2] - 1, +m[3], +(m[4] || 0), +(m[5] || 0), +(m[6] || 0));
    return ms / 86400000 + 25569;
  }
  function dateValide(a, mo, j) { const d = new Date(Date.UTC(a, mo - 1, j)); return d.getUTCFullYear() === a && d.getUTCMonth() === mo - 1 && d.getUTCDate() === j; }
  /* texte → AAAA-MM-JJ [HH:MM:SS], ou '' si illisible (jour/mois/année : usage français) */
  function lireDateTexte(s) {
    s = clean(s); if (!s) return '';
    let m = /^(\d{4})-(\d{1,2})-(\d{1,2})(?:[ T](\d{1,2}):(\d{2})(?::(\d{2}))?)?$/.exec(s);
    if (m) { if (!dateValide(+m[1], +m[2], +m[3])) return ''; return m[1] + '-' + m[2].padStart(2, '0') + '-' + m[3].padStart(2, '0') + (m[4] ? ' ' + m[4].padStart(2, '0') + ':' + m[5] + ':' + (m[6] || '00') : ''); }
    m = /^(\d{1,2})[\/.\-](\d{1,2})[\/.\-](\d{4})(?:\s+(\d{1,2})[:h](\d{2})(?::(\d{2}))?)?$/.exec(s);
    if (m) { if (!dateValide(+m[3], +m[2], +m[1])) return ''; return m[3] + '-' + m[2].padStart(2, '0') + '-' + m[1].padStart(2, '0') + (m[4] ? ' ' + m[4].padStart(2, '0') + ':' + m[5] + ':' + (m[6] || '00') : ''); }
    return '';
  }

  /* ---------- Grist (.grist = base SQLite) ---------- */
  let SQLP = null;
  function moteurSQL() {
    if (!SQLP) {
      const bin = Uint8Array.from(atob(racine.__WASM_B64__), c => c.charCodeAt(0));
      SQLP = racine.initSqlJs({ wasmBinary: bin });
    }
    return SQLP;
  }
  function qall(db, sql) {
    const st = db.prepare(sql);
    try { const out = []; while (st.step()) out.push(st.getAsObject()); return out; } finally { st.free(); }
  }
  const ident = s => '"' + String(s).replace(/"/g, '""') + '"';
  async function ouvrirGrist(octets, nom) {
    const SQL = await moteurSQL();
    const db = new SQL.Database(octets);
    let tables, colonnes;
    try {
      tables = qall(db, 'SELECT id, tableId FROM _grist_Tables');
      colonnes = qall(db, 'SELECT id, parentId, colId, type, isFormula, formula, label, visibleCol, widgetOptions, parentPos FROM _grist_Tables_column ORDER BY parentId, parentPos');
    } catch (e) { throw new Error('Ce fichier ne ressemble pas à un document Grist (.grist). Téléchargez le document depuis Grist (menu de partage, « Télécharger le document »), pas un export Excel ou CSV.'); }
    const g = { db, file: nom, T: {}, colById: {}, tById: {}, cacheRef: {}, cacheLignes: {}, cacheDom: {} };
    colonnes.forEach(c => { g.colById[c.id] = c; });
    tables.forEach(t => { if (/^GristSummary_/.test(t.tableId)) return; g.T[t.tableId] = { id: t.id, tableId: t.tableId, cols: [] }; g.tById[t.id] = g.T[t.tableId]; });
    colonnes.forEach(c => {
      const t = g.tById[c.parentId]; if (!t) return;
      if (c.colId === 'manualSort' || /^gristHelper_/.test(c.colId)) return;
      let wo = {}; try { wo = JSON.parse(c.widgetOptions || '{}') || {}; } catch (e) { /* options illisibles : ignorées */ }
      t.cols.push({
        id: c.id, colId: c.colId, label: c.label || c.colId, type: c.type || 'Any', table: t.tableId,
        isFormula: !!c.isFormula && !!(c.formula || '').trim(), trigger: !c.isFormula && !!(c.formula || '').trim(),
        visibleCol: c.visibleCol || 0, choices: Array.isArray(wo.choices) ? wo.choices.map(String) : null,
      });
    });
    Object.keys(g.T).forEach(k => { const t = g.T[k]; try { t.count = qall(db, 'SELECT COUNT(*) AS n FROM ' + ident(t.tableId))[0].n; } catch (e) { t.count = 0; } });
    return g;
  }
  function lignesGrist(g, tableId) {
    if (!g.cacheLignes[tableId]) g.cacheLignes[tableId] = qall(g.db, 'SELECT * FROM ' + ident(tableId));
    return g.cacheLignes[tableId];
  }
  function liste(raw, garderTexte) {
    try { const a = JSON.parse(raw); if (Array.isArray(a)) return a.slice(a[0] === 'L' ? 1 : 0).filter(x => garderTexte || typeof x === 'number'); } catch (e) { /* pas une liste */ }
    return [];
  }
  function cibleRef(type) { const m = /^Ref(?:List)?:(.+)$/.exec(type || ''); return m ? m[1] : null; }
  function carteRef(g, col) {
    const cible = cibleRef(col.type); if (!cible || !g.T[cible]) return new Map();
    const cle = cible + '|' + col.visibleCol;
    if (g.cacheRef[cle]) return g.cacheRef[cle];
    const vis = col.visibleCol ? g.colById[col.visibleCol] : null;
    const m = new Map();
    lignesGrist(g, cible).forEach(r => { m.set(r.id, vis ? valeurGrist(g, { type: vis.type, visibleCol: vis.visibleCol, id: vis.id }, r[vis.colId], 1) : String(r.id)); });
    g.cacheRef[cle] = m; return m;
  }
  /* valeur Grist → texte comparable à une cellule Excel */
  function valeurGrist(g, col, raw, prof) {
    if (raw === null || raw === undefined) return '';
    if (raw instanceof Uint8Array) return '';
    const t = col.type || 'Any';
    if (t === 'Date') return typeof raw === 'number' ? new Date(raw * 1000).toISOString().slice(0, 10) : String(raw);
    if (t.indexOf('DateTime') === 0) return typeof raw === 'number' ? new Date(raw * 1000).toISOString().slice(0, 19).replace('T', ' ') : String(raw);
    if (t.indexOf('Ref:') === 0) { if ((prof || 0) > 1) return String(raw); return raw ? (carteRef(g, col).get(Number(raw)) || '') : ''; }
    if (t.indexOf('RefList:') === 0) { const m = carteRef(g, col); return liste(raw).map(i => m.get(i) || '').filter(Boolean).join(', '); }
    if (t === 'ChoiceList') return liste(raw, true).join(', ');
    if (t === 'Bool') return raw ? 'Oui' : 'Non';
    return String(raw);
  }
  /* liste des valeurs admises par une colonne (choix ou référentiel) */
  function domaine(g, col) {
    if (col.id in g.cacheDom) return g.cacheDom[col.id];
    let d = null;
    if (col.type === 'Choice' || col.type === 'ChoiceList') d = col.choices && col.choices.length ? { kind: 'Choice', label: 'choix de « ' + col.label + ' »', values: col.choices, liste: col.type === 'ChoiceList' } : null;
    const cible = cibleRef(col.type);
    if (cible && g.T[cible]) {
      const vis = col.visibleCol ? g.colById[col.visibleCol] : null;
      d = { kind: 'Ref', label: cible + (vis ? '.' + vis.colId : ''), table: cible, values: Array.from(carteRef(g, col).values()).map(String).filter(x => x.trim()), empty: g.T[cible].count === 0, liste: col.type.indexOf('RefList:') === 0 };
    }
    g.cacheDom[col.id] = d; return d;
  }

  /* ---------- Excel ---------- */
  function listerOnglets(octets) {
    const wb = racine.XLSX.read(octets, { type: 'array', bookSheets: true });
    return wb.SheetNames.slice();
  }
  /* lit les onglets choisis : titres sur la ligne « entete » (1 = première ligne) */
  function lireOnglets(octets, noms, entete, maxLignes, alias) {
    const wb = racine.XLSX.read(octets, { type: 'array', sheets: noms, sheetRows: maxLignes + entete, dense: true, cellFormula: true, cellNF: true, cellDates: false, cellStyles: false, cellHTML: false });
    const d1904 = !!(wb.Workbook && wb.Workbook.WBProps && wb.Workbook.WBProps.date1904);
    return noms.map(n => ongletEnTable(wb.Sheets[n], n, entete, maxLignes, d1904, alias || {}));
  }
  function titreNorm(s, alias) { const n = norm(s); return alias[n] || n; }
  function ongletEnTable(ws, nom, entete, maxLignes, d1904, alias) {
    const d = Array.isArray(ws) ? ws : ((ws && ws['!data']) || []);
    const ligneTitres = d[entete - 1] || [];
    const titres = []; const vus = {};
    for (let c = 0; c < ligneTitres.length; c++) {
      const cel = ligneTitres[c];
      const brut = cel && cel.v !== undefined && cel.v !== null ? String(cel.w !== undefined ? cel.w : cel.v).trim() : '';
      if (!brut) continue;
      let k = titreNorm(brut, alias); if (!k) continue;
      if (vus[k]) { vus[k]++; k += ' #' + vus[k]; } else vus[k] = 1;
      titres.push({ idx: c, brut, k, lettre: colLetter(c), remplies: 0, formules: 0, nonVides: 0, nb: 0, texte: 0, dates: 0, bool: 0, exemples: [] });
    }
    const lignes = []; let erreurs = 0;
    for (let r = entete; r < d.length; r++) {
      const row = d[r]; if (!row) continue;
      const rec = { _ref: r + 1, _onglet: nom, v: {}, date: {}, f: {} }; let plein = false;
      titres.forEach(t => {
        const cel = row[t.idx]; let v = '';
        if (cel) {
          if (cel.f) { rec.f[t.k] = 1; t.formules++; }
          if (cel.t === 'e') { erreurs++; }
          else if (cel.v !== undefined && cel.v !== null && cel.v !== '') {
            v = cel.v;
            if (cel.t === 'n' && cel.z && racine.XLSX.SSF.is_date(cel.z)) {
              if (v < 1 && v >= 0) v = (cel.w || serialISO(v, false, true).slice(11, 16));
              else { v = serialISO(v, d1904, v % 1 !== 0); rec.date[t.k] = 1; t.dates++; }
            } else if (cel.t === 'n') t.nb++;
            else if (cel.t === 'b') t.bool++;
            else if (cel.t === 'd') { v = cel.v instanceof Date ? cel.v.toISOString().slice(0, 10) : String(cel.v); rec.date[t.k] = 1; t.dates++; }
            else t.texte++;
          }
          if (cel.v !== undefined && cel.v !== null || cel.t === 'e') t.nonVides++;
        }
        if (typeof v === 'string') v = v.replace(INVISIBLES, ' ').trim() ? v : '';
        rec.v[t.k] = v;
        if (v !== '') { plein = true; t.remplies++; if (t.exemples.length < 3 && t.exemples.indexOf(String(v)) < 0) t.exemples.push(String(v).slice(0, 60)); }
      });
      if (plein) lignes.push(rec);
    }
    titres.forEach(t => { t.formule = t.nonVides > 0 && t.formules / t.nonVides > 0.5; });
    return { nom, titres, lignes, erreurs, derniere: d.length, limite: d.length >= maxLignes + entete };
  }
  /* titres de toutes les feuilles, réunis par titre normalisé */
  function titresReunis(tables) {
    const m = new Map();
    tables.forEach(t => t.titres.forEach(h => {
      let o = m.get(h.k);
      if (!o) { o = { k: h.k, brut: h.brut, ordre: h.idx, parOnglet: {}, remplies: 0, formule: true, nb: 0, texte: 0, dates: 0, bool: 0, exemples: [] }; m.set(h.k, o); }
      o.parOnglet[t.nom] = h; o.remplies += h.remplies; o.formule = o.formule && h.formule;
      o.nb += h.nb; o.texte += h.texte; o.dates += h.dates; o.bool += h.bool;
      h.exemples.forEach(x => { if (o.exemples.length < 3 && o.exemples.indexOf(x) < 0) o.exemples.push(x); });
    }));
    return Array.from(m.values()).sort((a, b) => a.ordre - b.ordre);
  }

  /* ---------- réglage ---------- */
  function reglageVide() { return { nom: 'Générique', alias: {}, colonnes: {}, cle: [], separateurs: {}, comparerParNumero: [], regles: [] }; }
  function validerReglage(o) {
    if (!o || typeof o !== 'object' || Array.isArray(o)) throw new Error('Ce fichier n’est pas un réglage du comparateur.');
    const r = reglageVide();
    const txt = v => typeof v === 'string' ? v.slice(0, 300) : '';
    const dico = v => { const out = {}; if (v && typeof v === 'object' && !Array.isArray(v)) Object.keys(v).slice(0, 500).forEach(k => { if (typeof v[k] === 'string') out[norm(k)] = v[k].slice(0, 300); }); return out; };
    const tab = v => Array.isArray(v) ? v.filter(x => typeof x === 'string').slice(0, 200).map(x => x.slice(0, 300)) : [];
    r.id = txt(o.id); r.nom = txt(o.nom) || 'Réglage chargé'; r.description = txt(o.description);
    r.table = txt(o.table); r.onglets = txt(o.onglets);
    r.entete = Math.max(1, Math.min(50, parseInt(o.entete, 10) || 1));
    const al = dico(o.alias); Object.keys(al).forEach(k => { r.alias[k] = norm(al[k]); });
    r.colonnes = dico(o.colonnes); r.separateurs = dico(o.separateurs);
    r.cle = tab(o.cle); r.comparerParNumero = tab(o.comparerParNumero).map(norm);
    r.regles = (Array.isArray(o.regles) ? o.regles : []).slice(0, 50).filter(x => x && typeof x === 'object' && ['obligatoire', 'perime', 'serie', 'couple'].indexOf(x.type) >= 0).map(x => ({
      type: x.type, libelle: txt(x.libelle), conseil: txt(x.conseil), colonne: norm(txt(x.colonne)), date: norm(txt(x.date)), valeur: txt(x.valeur),
      colonnes: tab(x.colonnes).map(norm), principal: norm(txt(x.principal).replace('#', ' 0000 ')).replace('0000', '#'),
      compagnon: norm(txt(x.compagnon).replace('#', ' 0000 ')).replace('0000', '#'), max: parseInt(x.max, 10) || 0, sansChiffre: !!x.sansChiffre, exclure: !!x.exclure,
      condition: x.condition && typeof x.condition === 'object' ? { colonne: norm(txt(x.condition.colonne)), valeur: txt(x.condition.valeur) } : null,
      table: txt(x.table), colonnesTable: tab(x.colonnesTable),
    }));
    return r;
  }

  /* ---------- correspondance des colonnes ---------- */
  function colonneParNom(gt, nom) {
    const n = norm(nom);
    return gt.cols.find(c => c.colId === nom) || gt.cols.find(c => norm(c.label) === n) || gt.cols.find(c => norm(c.colId) === n) || null;
  }
  const typeListe = c => c && (c.type === 'ChoiceList' || /^RefList:/.test(c.type));
  function proposerColonnes(titres, gt, reglage) {
    const pris = new Map(); const out = new Map();
    const al = reglage.alias || {};
    const index = gt.cols.map(c => ({ c, n: al[norm(c.label)] || norm(c.label), i: al[norm(c.colId)] || norm(c.colId) }));
    titres.forEach(h => {
      let cible = null, etat = 'aucun';
      const cleR = Object.prototype.hasOwnProperty.call(reglage.colonnes, h.k) ? h.k : (Object.prototype.hasOwnProperty.call(reglage.colonnes, norm(h.brut)) ? norm(h.brut) : null);
      if (cleR !== null) {
        const v = reglage.colonnes[cleR];
        if (v === '') { out.set(h.k, { cible: '', etat: 'reglage' }); return; }
        cible = colonneParNom(gt, v); etat = cible ? 'reglage' : 'aucun';
      }
      if (!cible) { const x = index.find(o => o.n === h.k || o.i === h.k); if (x) { cible = x.c; etat = 'auto'; } }
      if (!cible) {
        let best = 0, cand = [];
        index.forEach(o => { const s = Math.max(ratio(h.k, o.n), ratio(h.k, o.i)); if (s > best + 1e-9) { best = s; cand = [o.c]; } else if (Math.abs(s - best) < 1e-9) cand.push(o.c); });
        if (best >= 85 && cand.length === 1) { cible = cand[0]; etat = 'propose'; }
      }
      if (cible && pris.has(cible.colId) && !typeListe(cible) && !/#\d+$/.test(h.k)) {
        if (etat !== 'reglage') { cible = null; etat = 'aucun'; }
      }
      if (cible) pris.set(cible.colId, h.k);
      out.set(h.k, { cible: cible ? cible.colId : '', etat });
    });
    return out;
  }
  function cleParDefaut(gt, reglage, carte) {
    const cibles = new Set(Array.from(carte.values()).map(x => x.cible).filter(Boolean));
    return (reglage.cle || []).map(n => colonneParNom(gt, n)).filter(c => c && cibles.has(c.colId)).map(c => c.colId);
  }

  /* ---------- conversion d'une valeur vers le type de la colonne Grist ---------- */
  const VRAI = new Set(['oui', 'o', 'vrai', 'true', 'x', '1', 'yes', 'y']), FAUX = new Set(['non', 'n', 'faux', 'false', '0', 'no']);
  /* renvoie { val, ok, note } ; val est la valeur à écrire ; ok=false : laissée telle quelle et signalée */
  function convertir(v, estDate, col) {
    if (v === '' || v === null || v === undefined) return { val: '', ok: true };
    const t = col.type || 'Any';
    if (t === 'Date' || t.indexOf('DateTime') === 0) {
      const heure = t !== 'Date';
      if (estDate && typeof v === 'string') return { val: heure ? v : v.slice(0, 10), ok: true, date: true };
      if (typeof v === 'number') {
        if (v > 3000 && v < 80000) return { val: serialISO(v, false, heure), ok: true, date: true, note: 'nombre lu comme une date Excel' };
        return { val: v, ok: false, note: 'nombre qui n’est pas une date' };
      }
      const d = lireDateTexte(v);
      if (d) return { val: heure ? d : d.slice(0, 10), ok: true, date: true, note: 'date écrite en texte, convertie' };
      return { val: v, ok: false, note: 'date illisible' };
    }
    if (t === 'Numeric' || t === 'Int') {
      let n = v;
      if (typeof v === 'string') {
        const s = clean(v).replace(/\s/g, '').replace(/€$/, '');
        if (!/^[-+]?\d+(?:[.,]\d+)?$/.test(s)) return { val: v, ok: false, note: 'n’est pas un nombre' };
        n = parseFloat(s.replace(',', '.'));
      } else if (typeof v === 'boolean') return { val: v, ok: false, note: 'case à cocher dans une colonne de nombres' };
      if (t === 'Int' && Math.round(n) !== n) return { val: n, ok: false, note: 'nombre décimal dans une colonne d’entiers' };
      return { val: n, ok: true, note: typeof v === 'string' ? 'nombre écrit en texte, converti' : '' };
    }
    if (t === 'Bool') {
      if (typeof v === 'boolean') return { val: v, ok: true };
      const s = norm(v);
      if (VRAI.has(s)) return { val: true, ok: true };
      if (FAUX.has(s)) return { val: false, ok: true };
      return { val: v, ok: false, note: 'ni oui ni non' };
    }
    if (typeof v === 'string') return { val: clean(v), ok: true };
    return { val: v, ok: true };
  }

  /* ---------- analyse ---------- */
  function decouper(v, sep, liste) {
    const s = clean(v); if (!s) return [];
    const re = sep ? regex(sep) : (liste ? /\s*[;\n]\s*|\s*,\s+|\s*,(?=\S)|\s*\/\s*/ : null);
    if (!re) return [s];
    return s.split(new RegExp(re.source, 'gi')).map(clean).filter(Boolean);
  }

  /* index d'un référentiel pour la correspondance : exact → normalisé → mots permutés → numéro → approximatif */
  const cacheIndex = new WeakMap();
  function indexDomaine(dom) {
    if (cacheIndex.has(dom)) return cacheIndex.get(dom);
    const exact = new Map(), parNorm = new Map(), mots = new Map(), num = new Map();
    let avecNum = 0;
    dom.values.forEach(d => {
      exact.set(d, (exact.get(d) || 0) + 1);
      const n = norm(d); if (!parNorm.has(n)) parNorm.set(n, []); if (parNorm.get(n).indexOf(d) < 0) parNorm.get(n).push(d);
      const k = n.split(' ').sort().join(' '); if (!mots.has(k)) mots.set(k, []); if (mots.get(k).indexOf(d) < 0) mots.get(k).push(d);
      const nm = numeroEnTete(d); if (nm) { avecNum++; if (!num.has(nm)) num.set(nm, []); if (num.get(nm).indexOf(d) < 0) num.get(nm).push(d); }
    });
    const idx = { exact, parNorm, mots, num, parNumero: dom.values.length >= 3 && avecNum / dom.values.length >= 0.6, normes: Array.from(parNorm.keys()) };
    cacheIndex.set(dom, idx); return idx;
  }
  function classer(valeur, dom, seuil) {
    if (dom.kind === 'Ref' && dom.empty) return { methode: 'NON_VERIFIABLE', score: 0, candidat: '', candidats: [] };
    const idx = indexDomaine(dom);
    if (idx.exact.has(valeur)) return { methode: 'EXACT', score: 100, candidat: valeur, candidats: [valeur] };
    const nv = norm(valeur);
    if (idx.parNorm.has(nv)) { const c = idx.parNorm.get(nv); return { methode: 'NORMALISE', score: 100, candidat: c[0], candidats: c }; }
    const sv = nv.split(' ').sort().join(' ');
    if (idx.mots.has(sv)) { const c = idx.mots.get(sv); return { methode: 'ORDRE', score: 100, candidat: c[0], candidats: c }; }
    if (idx.parNumero) {
      const nm = numeroEnTete(valeur);
      if (nm) {
        let c = idx.num.get(nm);
        if (!c) { const fl = Math.floor(parseFloat(nm)); c = []; idx.num.forEach((arr, k) => { if (Math.floor(parseFloat(k)) === fl) arr.forEach(x => { if (c.indexOf(x) < 0) c.push(x); }); }); }
        if (c.length === 1) return { methode: 'NUMERO', score: 100, candidat: c[0], candidats: c };
        if (c.length > 1) {
          const sc = c.map(x => [x, ratio(nv, norm(x))]).sort((a, b) => b[1] - a[1]); const ok = sc[0][1] >= seuil;
          return { methode: 'NUMERO_MULTIPLE', score: ok ? Math.round(sc[0][1] * 100) / 100 : 0, candidat: ok ? sc[0][0] : '', candidats: sc.map(x => x[0]) };
        }
      }
    }
    let best = 0, bl = [];
    for (const n of idx.normes) {
      if (200 * Math.min(nv.length, n.length) / (nv.length + n.length) < seuil) continue;
      const r = ratio(nv, n);
      if (r >= seuil) { if (r > best + 1e-9) { best = r; bl = [n]; } else if (Math.abs(r - best) < 1e-9) bl.push(n); }
    }
    if (bl.length) { const c = []; bl.forEach(n => idx.parNorm.get(n).forEach(x => { if (c.indexOf(x) < 0) c.push(x); })); return { methode: 'FUZZY', score: Math.round(best * 100) / 100, candidat: c[0], candidats: c }; }
    return { methode: 'AUCUNE', score: 0, candidat: '', candidats: [] };
  }
  const METHODES = { EXACT: 'Exact', NORMALISE: 'Normalisé', ORDRE: 'Mots permutés', NUMERO: 'Même numéro', NUMERO_MULTIPLE: 'Numéro ambigu', FUZZY: 'Approximatif', AUCUNE: 'Aucune', NON_VERIFIABLE: 'Non vérifiable' };
  const ORDRE_METHODES = ['AUCUNE', 'NUMERO_MULTIPLE', 'NUMERO', 'FUZZY', 'ORDRE', 'NORMALISE', 'NON_VERIFIABLE'];
  const A_VALIDER = ['FUZZY', 'ORDRE', 'NUMERO', 'NUMERO_MULTIPLE'];

  /* contexte commun : table, colonnes reliées, réglage */
  function contexte(g, tableId, tables, carte, cle, reglage) {
    const gt = g.T[tableId];
    const reliees = []; const parCol = new Map();
    titresReunis(tables).forEach(h => {
      const m = carte.get(h.k); const c = m && m.cible ? gt.cols.find(x => x.colId === m.cible) : null;
      if (!c) return;
      const o = { k: h.k, titre: h, col: c, dom: c.isFormula ? null : domaine(g, c), sep: reglage.separateurs[norm(c.label)] || reglage.separateurs[norm(c.colId)] || reglage.separateurs[h.k] || '' };
      reliees.push(o);
      if (!parCol.has(c.colId)) parCol.set(c.colId, []); parCol.get(c.colId).push(o);
    });
    return { g, gt, tableId, tables, carte, cle: cle || [], reglage, reliees, parCol };
  }

  function analyser(ctx, seuil) {
    const { g, gt, tables, carte, reglage, reliees, parCol } = ctx;
    const R = { tableId: ctx.tableId, onglets: tables.map(t => t.nom), ctx };
    const titres = titresReunis(tables);

    /* --- colonnes --- */
    const lignesCol = [];
    titres.forEach(h => {
      const m = carte.get(h.k) || {}; const c = m.cible ? gt.cols.find(x => x.colId === m.cible) : null;
      const manque = tables.filter(t => !h.parOnglet[t.nom]).map(t => t.nom);
      const excel = Object.keys(h.parOnglet).map(sn => { const x = h.parOnglet[sn]; return '[' + sn + '] ' + x.lettre + ' · ' + (x.formule ? 'formule' : 'valeur') + ' · ' + fmtInt(x.remplies) + ' remplies'; }).join('\n');
      const notes = []; let statut, prio;
      if (c) {
        statut = 'Reliée'; prio = 3;
        if (m.etat === 'propose') { notes.push('Rapprochement proposé par ressemblance des titres : à vérifier.'); prio = 1; }
        if (manque.length) { notes.push('Absente de l’onglet ' + manque.join(', ') + '.'); prio = Math.min(prio, 2); }
        if (c.isFormula) { notes.push('Colonne calculée dans Grist : la valeur Excel ne sera pas importée.'); prio = Math.min(prio, 1); }
        else {
          if (h.formule) notes.push('Formule dans Excel : c’est la valeur calculée qui sera importée.');
          const dom = domaine(g, c);
          if (dom) notes.push((dom.kind === 'Ref' ? 'Référence vers ' + dom.label + (dom.empty ? ' (table vide dans ce fichier : contrôle impossible)' : '') : 'Liste de ' + dom.values.length + ' choix') + (dom.liste ? ', plusieurs valeurs possibles.' : '.'));
          if ((c.type === 'Numeric' || c.type === 'Int') && h.texte > h.nb) { notes.push('Colonne de nombres dans Grist, surtout du texte dans Excel.'); prio = Math.min(prio, 2); }
          if ((c.type === 'Date' || c.type.indexOf('DateTime') === 0) && h.texte > h.dates) { notes.push('Colonne de dates dans Grist, surtout du texte dans Excel : voir l’onglet Valeurs.'); prio = Math.min(prio, 2); }
          const freres = parCol.get(c.colId) || [];
          if (freres.length > 1) {
            if (typeListe(c)) notes.push('Plusieurs colonnes Excel vers cette colonne liste : leurs valeurs sont réunies.');
            else { notes.push('Plusieurs colonnes Excel vers une seule colonne Grist : seule la première valeur non vide est gardée.'); prio = 0; }
          }
        }
      } else if (m.etat === 'reglage' && m.cible === '') { statut = 'Non importée (choix)'; prio = 4; notes.push('Écartée volontairement.'); }
      else {
        statut = 'Excel seulement'; prio = h.formule || !h.remplies ? 2 : 0;
        notes.push(h.formule ? 'Formule Excel sans équivalent dans Grist.' : (h.remplies ? fmtInt(h.remplies) + ' cellule(s) remplie(s) : perdues si la colonne n’est pas reliée.' : 'Colonne vide.'));
      }
      lignesCol.push({ colonne: h.brut, statut, excel, grist: c ? c.label + ' (' + c.colId + ') · ' + c.type + (c.isFormula ? ' · calculée' : '') : '', remarque: notes.join(' '), _p: prio, _o: h.ordre });
    });
    const ciblees = new Set(reliees.map(o => o.col.colId));
    gt.cols.forEach((c, i) => {
      if (ciblees.has(c.colId)) return;
      lignesCol.push({ colonne: c.label, statut: 'Grist seulement', excel: '', grist: c.label + ' (' + c.colId + ') · ' + c.type + (c.isFormula ? ' · calculée' : ''), remarque: c.isFormula ? 'Calculée par Grist : rien à importer.' : 'Aucune colonne Excel reliée : restera vide pour les lignes importées.', _p: c.isFormula ? 4 : 2, _o: 1e6 + i });
    });
    lignesCol.sort((a, b) => a._p - b._p || a._o - b._o);
    R.colonnes = lignesCol;
    R.nb = { reliees: reliees.filter(o => !o.col.isFormula).length, excelSeul: lignesCol.filter(r => r.statut === 'Excel seulement' && r._p === 0).length, gristSeul: lignesCol.filter(r => r.statut === 'Grist seulement' && r._p === 2).length, aVerifier: lignesCol.filter(r => r._p <= 1 && r.statut === 'Reliée').length };

    /* --- séries répétées (« Participant 1 … 10 ») --- */
    const fam = new Map();
    titres.forEach(h => { if (!/\b\d+\b/.test(h.k)) return; const f = famKey(h.k); if (!fam.has(f)) fam.set(f, []); fam.get(f).push(h); });
    R.series = Array.from(fam.entries()).filter(([f, hs]) => hs.length >= 3).map(([f, hs]) => {
      const cibles = hs.map(h => (carte.get(h.k) || {}).cible).filter(Boolean);
      return { serie: hs[0].brut.replace(/\d+/, '…'), colonnes: hs.length, premiere: hs[0].brut, derniere: hs[hs.length - 1].brut, remplies: hs.reduce((a, h) => a + h.remplies, 0), grist: cibles.length ? fmtInt(cibles.length) + ' colonne(s) Grist reliée(s)' : 'non reliée', conseil: 'Dans une base, une série de colonnes numérotées devient en général une colonne « liste » (plusieurs valeurs) ou une table liée, avec une ligne par élément.' };
    });

    /* --- lignes Excel, valeurs converties --- */
    const lignes = [];
    tables.forEach(t => t.lignes.forEach(rec => { if (reliees.some(o => rec.v[o.k] !== '' && rec.v[o.k] !== undefined)) lignes.push(rec); }));
    R.nbLignes = lignes.length;
    R.parOnglet = tables.map(t => ({ onglet: t.nom, lignes: t.lignes.length, derniere: t.derniere, limite: t.limite ? 'oui : augmenter le maximum' : '', erreurs: t.erreurs }));

    /* --- alertes (contrôles, cellules à plusieurs valeurs, clés) --- */
    R.alertes = []; R.exclues = new Map();
    const alerte = (rec, probleme, detail, exclure, code) => {
      R.alertes.push({ onglet: rec._onglet, ligne: rec._ref, probleme, detail: detail || '' });
      if (exclure) R.exclues.set(rec._onglet + '|' + rec._ref, code || probleme);
    };

    /* --- valeurs à rapprocher d'un référentiel ou d'une liste de choix --- */
    const valeurs = new Map(); const types = new Map();
    lignes.forEach(rec => {
      reliees.forEach(o => {
        if (o.col.isFormula) return;
        const v0 = rec.v[o.k]; if (v0 === '' || v0 === undefined) return;
        if (o.dom) {
          const parts = (o.dom.liste || o.sep) ? decouper(v0, o.sep, o.dom.liste) : [clean(v0)];
          if (parts.length > 1 && !o.dom.liste) alerte(rec, 'Cellule à plusieurs valeurs (« ' + o.col.label + ' »)', 'la colonne Grist n’accepte qu’une valeur : séparer ou en choisir une');
          parts.forEach(v => {
            if (!v) return;
            const cle = o.dom.label + SEP + v;
            let x = valeurs.get(cle);
            if (!x) { x = { cle, referentiel: o.dom.label, dom: o.dom, valeur: v, n: 0, multi: false, colonnes: new Set(), onglets: new Set(), ex: [] }; valeurs.set(cle, x); }
            x.n++; x.colonnes.add(o.col.label); x.onglets.add(rec._onglet); if (x.ex.length < 4) x.ex.push(rec._onglet + ':' + rec._ref);
          });
        } else {
          const cv = convertir(v0, !!rec.date[o.k], o.col);
          if (!cv.ok || cv.note) {
            const cle = o.col.colId + SEP + (cv.ok ? 'ok' : 'ko') + SEP + (cv.note || '') + SEP + String(v0);
            let x = types.get(cle);
            if (!x) { x = { colonne: o.col.label, type: o.col.type, valeur: String(v0), probleme: cv.note || '', ok: cv.ok, n: 0, ex: [] }; types.set(cle, x); }
            x.n++; if (x.ex.length < 4) x.ex.push(rec._onglet + ':' + rec._ref);
          }
        }
      });
    });
    R.valeurs = Array.from(valeurs.values());
    const lignesVal = []; const syn = new Map();
    R.valeurs.forEach(x => {
      const cl = classer(x.valeur, x.dom, seuil);
      let diag, prio, prop = '';
      switch (cl.methode) {
        case 'NON_VERIFIABLE': diag = 'Table liée vide dans ce fichier : non vérifiable'; prio = 2; break;
        case 'EXACT': diag = 'Conforme'; prio = 9; break;
        case 'NORMALISE': diag = 'À normaliser (casse, accents, espaces)'; prio = 1; prop = cl.candidat; break;
        case 'ORDRE': diag = 'À normaliser (mots dans un autre ordre)'; prio = 1; prop = cl.candidat; break;
        case 'NUMERO': diag = 'Introuvable · même numéro'; prio = 0; prop = cl.candidat + ' (même numéro, à valider)'; break;
        case 'NUMERO_MULTIPLE': diag = 'Introuvable · plusieurs valeurs portent ce numéro'; prio = 0; prop = cl.candidats.join(' | '); break;
        case 'FUZZY': diag = 'Introuvable'; prio = 0; prop = 'Proche de : ' + cl.candidat + ' (score ' + cl.score + ', à confirmer)'; break;
        default: diag = 'Introuvable'; prio = 0;
      }
      lignesVal.push({ referentiel: x.referentiel, colonnes: Array.from(x.colonnes).join(', '), valeur: x.valeur, occ: x.n, diagnostic: diag, proposition: prop, onglets: Array.from(x.onglets).join(', '), exemples: x.ex.join(' ; '), _p: prio, methode: cl.methode });
      let s = syn.get(x.referentiel);
      if (!s) { s = { referentiel: x.referentiel, colonnes: new Set(), distinctes: 0, occ: 0, conformes: 0, normaliser: 0, introuvables: 0, nonVerifiables: 0 }; syn.set(x.referentiel, s); }
      x.colonnes.forEach(c => s.colonnes.add(c));
      s.distinctes++; s.occ += x.n;
      if (prio === 9) s.conformes += x.n; else if (prio === 1) s.normaliser += x.n; else if (prio === 0) s.introuvables += x.n; else s.nonVerifiables += x.n;
    });
    R.synValeurs = Array.from(syn.values()).map(s => Object.assign({}, s, { colonnes: Array.from(s.colonnes).join(', ') })).sort((a, b) => (b.introuvables + b.normaliser) - (a.introuvables + a.normaliser));
    R.pbValeurs = lignesVal.filter(r => r._p !== 9).sort((a, b) => a._p - b._p || b.occ - a.occ);
    R.types = Array.from(types.values()).sort((a, b) => (a.ok - b.ok) || b.n - a.n);
    R.nbTypesKo = R.types.filter(x => !x.ok).reduce((a, x) => a + x.n, 0);

    /* --- contrôles du réglage --- */
    const titreDe = k => { const h = titres.find(x => x.k === k); return h ? h.brut : k; };
    const aujourdhui = new Date().toISOString().slice(0, 10);
    R.couples = null;
    (reglage.regles || []).forEach(rg => {
      if (rg.type === 'obligatoire') {
        const cols = rg.colonnes.filter(k => titres.some(h => h.k === k));
        lignes.forEach(rec => cols.forEach(k => { if (rec.f[k] && (rec.v[k] === '' || rec.v[k] === undefined)) return; if (!clean(rec.v[k])) alerte(rec, (rg.libelle || 'Ligne sans {colonne}').replace('{colonne}', titreDe(k).toLowerCase())); }));
      } else if (rg.type === 'perime') {
        const re = regex(rg.valeur || '.'); if (!re) return;
        lignes.forEach(rec => {
          const d = rec.date[rg.date] ? String(rec.v[rg.date]).slice(0, 10) : lireDateTexte(rec.v[rg.date]).slice(0, 10);
          if (d && d < aujourdhui && re.test(norm(rec.v[rg.colonne]))) alerte(rec, rg.libelle || 'Valeur périmée', rg.conseil, rg.exclure, 'perime');
        });
      } else if (rg.type === 'serie') {
        const ks = titres.filter(h => famKey(h.k) === rg.principal).map(h => ({ k: h.k, n: parseInt((/\b(\d+)\b/.exec(h.k) || [])[1], 10) })).sort((a, b) => a.n - b.n);
        if (!ks.length) return;
        const comp = n => rg.compagnon ? rg.compagnon.replace('#', String(n)) : null;
        const cond = rg.condition ? { k: rg.condition.colonne, re: regex(rg.condition.valeur || '.') } : null;
        const lib = rg.libelle || 'élément';
        lignes.forEach(rec => {
          const items = ks.map(x => ({ n: x.n, nom: clean(rec.v[x.k]), pres: comp(x.n) ? clean(rec.v[comp(x.n)]) : '' }));
          const pos = items.filter(i => i.nom).map(i => i.n);
          if (pos.length && pos.some((p, i) => p !== ks[i].n)) alerte(rec, 'Trou dans la liste des ' + lib + 's', 'positions remplies : ' + pos.join(', '));
          const noms = items.filter(i => i.nom).map(i => norm(i.nom)); const dbl = noms.filter((n, i) => noms.indexOf(n) !== i);
          if (dbl.length) alerte(rec, 'Même ' + lib + ' saisi deux fois', Array.from(new Set(dbl)).length + ' nom(s)');
          if (rg.max && pos.length >= rg.max) alerte(rec, 'Ligne au plafond de ' + rg.max + ' ' + lib + 's', 'vérifier qu’aucun inscrit n’a été oublié');
          if (rg.compagnon) {
            items.filter(i => !i.nom && i.pres).forEach(i => alerte(rec, 'Information sans ' + lib, 'position ' + i.n));
            if (cond && cond.re && cond.re.test(norm(rec.v[cond.k]))) {
              const sans = items.filter(i => i.nom && !i.pres), avec = items.filter(i => i.pres);
              if (sans.length && avec.length) alerte(rec, lib.charAt(0).toUpperCase() + lib.slice(1) + ' sans information associée', 'positions : ' + sans.map(i => i.n).join(', '));
            }
          }
          if (rg.sansChiffre) items.filter(i => /\d/.test(i.nom)).forEach(i => alerte(rec, 'Nom de ' + lib + ' suspect (contient un chiffre)', 'position ' + i.n));
        });
      } else if (rg.type === 'couple') {
        const T2 = g.T[rg.table]; if (!T2 || rg.colonnes.length !== 2 || rg.colonnesTable.length !== 2) return;
        const ca = colonneParNom(T2, rg.colonnesTable[0]), cb = colonneParNom(T2, rg.colonnesTable[1]); if (!ca || !cb) return;
        const exacts = new Set(), normes = new Set(), premiers = new Set();
        lignesGrist(g, rg.table).forEach(r => { const a = clean(valeurGrist(g, ca, r[ca.colId], 0)), b = clean(valeurGrist(g, cb, r[cb.colId], 0)); exacts.add(a + SEP + b); normes.add(norm(a) + SEP + norm(b)); premiers.add(norm(a)); });
        const agg = new Map();
        lignes.forEach(rec => { const a = clean(rec.v[rg.colonnes[0]]), b = clean(rec.v[rg.colonnes[1]]); if (!a) return; const k = a + SEP + b; let o = agg.get(k); if (!o) { o = { a, b, n: 0, ex: [] }; agg.set(k, o); } o.n++; if (o.ex.length < 3) o.ex.push(rec._onglet + ':' + rec._ref); });
        const out = []; let ok = 0;
        agg.forEach(o => {
          let diag, p;
          if (T2.count === 0) { diag = 'Table ' + rg.table + ' vide : non vérifiable'; p = 2; }
          else if (exacts.has(o.a + SEP + o.b)) { diag = 'Conforme'; p = 9; ok += o.n; }
          else if (normes.has(norm(o.a) + SEP + norm(o.b))) { diag = 'À normaliser (casse, accents, espaces)'; p = 1; }
          else if (premiers.has(norm(o.a))) { diag = 'Connu, mais associé à une autre valeur de « ' + titreDe(rg.colonnes[1]) + ' »'; p = 0; }
          else { diag = 'Inconnu : à créer dans ' + rg.table; p = 0; }
          out.push({ a: o.a, b: o.b, occ: o.n, diagnostic: diag, exemples: o.ex.join(' ; '), _p: p });
        });
        out.sort((x, y) => x._p - y._p || y.occ - x.occ);
        R.couples = { libelle: rg.libelle || (titreDe(rg.colonnes[0]) + ' × ' + titreDe(rg.colonnes[1])), ta: titreDe(rg.colonnes[0]), tb: titreDe(rg.colonnes[1]), table: rg.table, lignes: out.filter(r => r._p !== 9), total: out.length, ok: out.filter(r => r._p === 9).length, vide: T2.count === 0 };
      }
    });

    /* --- lignes : clé, doublons, déjà présentes dans Grist, écarts --- */
    R.cle = null;
    if (ctx.cle.length) R.cle = comparerLignes(ctx, lignes, R, alerte);
    return R;
  }

  /* valeur finale d'une colonne Grist pour une ligne Excel (première non vide ; listes réunies) */
  function valeurLigne(ctx, rec, colId) {
    const os = ctx.parCol.get(colId) || [];
    const col = os.length ? os[0].col : null; if (!col) return { val: '', ok: true };
    if (typeListe(col)) {
      const parts = [];
      os.forEach(o => { decouper(rec.v[o.k], o.sep, true).forEach(p => { if (parts.indexOf(p) < 0) parts.push(p); }); });
      return { val: parts.join(', '), ok: true, liste: parts };
    }
    for (const o of os) { const v = rec.v[o.k]; if (v !== '' && v !== undefined) return convertir(v, !!rec.date[o.k], col); }
    return { val: '', ok: true };
  }
  function cleTexte(v) {
    if (typeof v === 'boolean') return v ? 'oui' : 'non';
    if (typeof v === 'string' && /^\s*-?\d+(?:[.,]\d+)?\s*$/.test(v)) v = parseFloat(v.replace(',', '.'));
    if (typeof v === 'number') return String(Math.round(v * 1e6) / 1e6);
    return norm(v);
  }

  function comparerLignes(ctx, lignes, R, alerte) {
    const { g, gt, cle, reglage } = ctx;
    const colsCle = cle.map(id => gt.cols.find(c => c.colId === id)).filter(Boolean);
    const out = { colonnes: colsCle.map(c => c.label), incompletes: 0, doublons: 0, paires: [], seulesExcel: [], seulesGrist: [], ecarts: [], identiques: 0, avecEcarts: 0, dejaPresentes: new Set() };
    const parCle = new Map();
    lignes.forEach(rec => {
      const parts = colsCle.map(c => cleTexte(valeurLigne(ctx, rec, c.colId).val));
      if (parts.some(p => !p)) { out.incompletes++; alerte(rec, 'Clé incomplète (' + out.colonnes.join(' + ') + ')', 'ligne non rapprochable de Grist', true, 'cle'); return; }
      const k = parts.join(SEP);
      if (parCle.has(k)) { out.doublons++; const pr = parCle.get(k)[0]; alerte(rec, 'Ligne en double (même clé)', 'identique à ' + pr._onglet + ':' + pr._ref); parCle.get(k).push(rec); }
      else parCle.set(k, [rec]);
    });
    const lignesG = lignesGrist(g, ctx.tableId);
    const gParCle = new Map();
    lignesG.forEach(r => {
      const parts = colsCle.map(c => cleTexte(valeurGrist(g, c, r[c.colId], 0)));
      if (parts.some(p => !p)) return;
      const k = parts.join(SEP); if (!gParCle.has(k)) gParCle.set(k, []); gParCle.get(k).push(r);
    });
    const series = (reglage.regles || []).filter(r => r.type === 'serie');
    const numero = new Set(reglage.comparerParNumero || []);
    const colsComp = Array.from(ctx.parCol.keys()).map(id => gt.cols.find(c => c.colId === id)).filter(c => c && !c.isFormula && cle.indexOf(c.colId) < 0);
    const dansSerie = c => { const k = norm(c.label); return series.find(s => famKey(k) === s.principal || (s.compagnon && famKey(k) === s.compagnon)); };
    parCle.forEach((recs, k) => {
      const gs = gParCle.get(k);
      if (!gs) { recs.forEach(rec => out.seulesExcel.push(rec)); return; }
      const rec = recs[0], gr = gs[0];
      recs.forEach(x => out.dejaPresentes.add(x._onglet + '|' + x._ref));
      out.paires.push([rec, gr]);
      const d = [];
      colsComp.forEach(c => {
        if (dansSerie(c)) return;
        const ve = valeurLigne(ctx, rec, c.colId).val, vg = valeurGrist(g, c, gr[c.colId], 0);
        if (numero.has(norm(c.label)) && numeroEnTete(ve) && numeroEnTete(vg)) { if (numeroEnTete(ve) !== numeroEnTete(vg)) d.push([c.label + ' (numéro)', ve, vg]); return; }
        const a = typeListe(c) ? String(ve).split(',').map(norm).filter(Boolean).sort().join('|') : cleTexte(ve);
        const b = typeListe(c) ? String(vg).split(',').map(norm).filter(Boolean).sort().join('|') : cleTexte(vg);
        if (a !== b) d.push([c.label, ve, vg]);
      });
      series.forEach(s => {
        const cP = gt.cols.filter(c => famKey(norm(c.label)) === s.principal);
        if (!cP.length) return;
        const ex = new Map(), gm = new Map();
        cP.forEach(c => {
          const n = (/\b(\d+)\b/.exec(norm(c.label)) || [])[1]; const cC = s.compagnon ? gt.cols.find(x => norm(x.label) === s.compagnon.replace('#', n)) : null;
          const ve = clean(valeurLigne(ctx, rec, c.colId).val), vg = clean(valeurGrist(g, c, gr[c.colId], 0));
          if (ve) ex.set(norm(ve), { nom: ve, info: cC ? clean(valeurLigne(ctx, rec, cC.colId).val) : '' });
          if (vg) gm.set(norm(vg), { nom: vg, info: cC ? clean(valeurGrist(g, cC, gr[cC.colId], 0)) : '' });
        });
        const lib = s.libelle || 'élément';
        ex.forEach((x, kk) => { if (!gm.has(kk)) d.push([lib + ' absent de Grist', x.nom, '']); else if (s.compagnon && norm(x.info) !== norm(gm.get(kk).info)) d.push([lib + ' · information de ' + x.nom, x.info, gm.get(kk).info]); });
        gm.forEach((x, kk) => { if (!ex.has(kk)) d.push([lib + ' absent d’Excel', '', x.nom]); });
      });
      if (d.length) { out.avecEcarts++; d.forEach(x => out.ecarts.push({ cle: colsCle.map(c => String(valeurLigne(ctx, rec, c.colId).val)).join(' · '), onglet: rec._onglet, ligne: rec._ref, idGrist: gr.id, colonne: x[0], excel: String(x[1]), grist: String(x[2]) })); }
      else out.identiques++;
    });
    const vus = new Set(parCle.keys());
    gParCle.forEach((rs, k) => { if (!vus.has(k)) rs.forEach(r => out.seulesGrist.push(r)); });
    out.nbGrist = lignesG.length;
    return out;
  }

  /* ---------- table de correspondance des valeurs ---------- */
  function construireCorrespondance(R, params) {
    const rows = [];
    R.valeurs.forEach(x => {
      const cl = classer(x.valeur, x.dom, params.seuil);
      if (cl.methode === 'EXACT') return;
      let retenue = '';
      if (cl.methode === 'NORMALISE' && params.autoNorm) retenue = cl.candidat;
      else if (cl.methode === 'FUZZY' && params.autoChoix && x.dom.kind === 'Choice') retenue = cl.candidat;
      rows.push({ cle: x.cle, referentiel: x.referentiel, kind: x.dom.kind, colonnes: Array.from(x.colonnes).join(', '), valeur: x.valeur, occ: x.n, methode: cl.methode, score: cl.score, candidat: cl.candidat, candidats: cl.candidats, retenue, auto: retenue, multi: false, exemples: x.ex.join(' ; ') });
    });
    rows.sort((a, b) => ORDRE_METHODES.indexOf(a.methode) - ORDRE_METHODES.indexOf(b.methode) || b.occ - a.occ);
    return rows;
  }
  /* remplace dans les lignes Excel les valeurs retenues ; renvoie de nouvelles tables (les originales ne changent pas) */
  function appliquerCorrespondance(ctx, corr) {
    const mp = new Map();
    corr.forEach(m => { const r = clean(m.retenue); if (r && m.retenue !== m.valeur) mp.set(m.cle, m); });
    const journal = [];
    const tables = ctx.tables.map(t => {
      const lignes = t.lignes.map(rec => {
        let copie = null;
        ctx.reliees.forEach(o => {
          if (!o.dom || o.col.isFormula) return;
          const v = rec.v[o.k]; if (v === '' || v === undefined) return;
          const decoupe = o.dom.liste || o.sep;
          const parts = decoupe ? decouper(v, o.sep, o.dom.liste) : [clean(v)];
          if (!o.dom.liste && parts.length > 1) return;   // cellule à plusieurs valeurs dans une colonne simple : laissée telle quelle
          let change = false;
          const neuves = parts.map(p => { const m = mp.get(o.dom.label + SEP + p); if (m) { change = true; journal.push({ onglet: t.nom, ligne: rec._ref, colonne: o.titre.brut, avant: p, apres: m.retenue, methode: METHODES[m.methode] || m.methode, score: m.score }); return m.retenue; } return p; });
          if (!change) return;
          if (!copie) { copie = Object.assign({}, rec, { v: Object.assign({}, rec.v) }); }
          copie.v[o.k] = decoupe && o.dom.liste ? neuves.join(', ') : neuves[0];
        });
        return copie || rec;
      });
      return Object.assign({}, t, { lignes });
    });
    return { tables, journal };
  }

  /* ---------- fichier d'import ---------- */
  function construireImport(ctx, R, options) {
    const cols = Array.from(ctx.parCol.keys()).map(id => ctx.gt.cols.find(c => c.colId === id)).filter(c => c && !c.isFormula);
    const lignes = [], trace = [], exclues = [], conversions = [];
    ctx.tables.forEach(t => t.lignes.forEach(rec => {
      if (!ctx.reliees.some(o => rec.v[o.k] !== '' && rec.v[o.k] !== undefined)) return;
      const k = rec._onglet + '|' + rec._ref;
      const motif = R.exclues.get(k);
      if (motif === 'cle' && options.exclureCle) { exclues.push({ onglet: rec._onglet, ligne: rec._ref, raison: 'Clé incomplète' }); return; }
      if (motif === 'perime' && options.exclurePerime) { exclues.push({ onglet: rec._onglet, ligne: rec._ref, raison: 'Signalée par un contrôle du réglage (périmée)' }); return; }
      if (options.nouvellesSeules && R.cle && R.cle.dejaPresentes.has(k)) { exclues.push({ onglet: rec._onglet, ligne: rec._ref, raison: 'Déjà présente dans Grist (même clé)' }); return; }
      const ligne = cols.map(c => {
        const cv = valeurLigne(ctx, rec, c.colId);
        if (cv.note || !cv.ok) conversions.push({ onglet: rec._onglet, ligne: rec._ref, colonne: c.label, valeur: String(cv.val), resultat: cv.ok ? 'converti : ' + cv.note : 'laissé tel quel : ' + cv.note });
        if (cv.date && typeof cv.val === 'string') return { t: 'd', v: isoSerial(cv.val), heure: c.type !== 'Date' };
        return { t: 'v', v: cv.val };
      });
      lignes.push(ligne);
      trace.push({ ligne_import: lignes.length + 1, onglet_source: rec._onglet, ligne_source: rec._ref });
    }));
    return { cols, lignes, trace, exclues, conversions };
  }
  function nomFeuille(s, pris) { let n = String(s).replace(/[\[\]\*\?\/\\:]/g, '_').slice(0, 31) || 'Feuille'; let i = 2; while (pris.has(n)) { n = String(s).slice(0, 28) + '_' + i++; } pris.add(n); return n; }
  function classeurImport(ctx, R, E, corr, journal, R0, options) {
    const X = racine.XLSX, wb = X.utils.book_new(), pris = new Set();
    const aoa = [E.cols.map(c => c.label)].concat(E.lignes.map(l => l.map(x => x.t === 'd' ? x.v : x.v)));
    const ws = X.utils.aoa_to_sheet(aoa);
    E.lignes.forEach((l, r) => l.forEach((x, c) => { if (x.t === 'd' && typeof x.v === 'number') { const a = ws[X.utils.encode_cell({ r: r + 1, c })]; if (a) { a.t = 'n'; a.z = x.heure ? 'dd/mm/yyyy hh:mm' : 'dd/mm/yyyy'; } } }));
    ws['!cols'] = E.cols.map(c => ({ wch: Math.min(40, Math.max(10, c.label.length + 2)) }));
    const feuilleImport = nomFeuille('Import_' + ctx.tableId, pris);
    X.utils.book_append_sheet(wb, ws, feuilleImport);
    const ajouter = (nom, arr, vide) => X.utils.book_append_sheet(wb, arr.length ? X.utils.json_to_sheet(arr) : X.utils.aoa_to_sheet([[vide || '(aucune ligne)']]), nomFeuille(nom, pris));
    ajouter('Tracabilite', E.trace);
    ajouter('Valeurs_corrigees', journal.map(c => ({ ONGLET: c.onglet, LIGNE: c.ligne, COLONNE: c.colonne, AVANT: c.avant, APRES: c.apres, METHODE: c.methode, SCORE: c.score })), '(aucune correction)');
    ajouter('Conversions_de_type', E.conversions.map(c => ({ ONGLET: c.onglet, LIGNE: c.ligne, COLONNE: c.colonne, VALEUR: c.valeur, RESULTAT: c.resultat })), '(aucune conversion)');
    const nonResolues = corr.filter(m => !clean(m.retenue));
    ajouter('A_traiter_dans_Grist', nonResolues.map(m => ({ REFERENTIEL: m.referentiel, COLONNES: m.colonnes, VALEUR_EXCEL: m.valeur, OCCURRENCES: m.occ, METHODE: METHODES[m.methode], PROPOSITION: m.candidat, AUTRES_CANDIDATS: m.candidats.join(' | '), EXEMPLES: m.exemples, ACTION: m.methode === 'NON_VERIFIABLE' ? 'Table liée vide : non vérifié' : (m.kind === 'Ref' ? 'Créer la valeur dans la table liée ou choisir une valeur existante' : 'Ajouter aux choix de la colonne ou corriger') })), '(aucune valeur à traiter)');
    ajouter('Correspondance_valeurs', corr.map(m => ({ REFERENTIEL: m.referentiel, VALEUR_EXCEL: m.valeur, OCCURRENCES: m.occ, METHODE: METHODES[m.methode], SCORE: m.score, PROPOSITION: m.candidat, VALEUR_RETENUE: m.retenue })), '(vide)');
    ajouter('Correspondance_colonnes', R.colonnes.map(r => ({ COLONNE: r.colonne, STATUT: r.statut, GRIST: r.grist, REMARQUE: r.remarque })));
    ajouter('Alertes', R.alertes.map(a => ({ ONGLET: a.onglet, LIGNE: a.ligne, ALERTE: a.probleme, DETAIL: a.detail })), '(aucune alerte)');
    ajouter('Lignes_exclues', E.exclues.map(x => ({ ONGLET: x.onglet, LIGNE: x.ligne, RAISON: x.raison })), '(aucune ligne exclue)');
    if (options.copies) {
      ctx.tables.forEach(t => {
        const maxC = t.titres.reduce((a, h) => Math.max(a, h.idx), 0);
        const lignesC = [t.titres.reduce((arr, h) => { arr[h.idx] = h.brut; return arr; }, new Array(maxC + 1).fill(''))];
        t.lignes.forEach(rec => lignesC.push(t.titres.reduce((arr, h) => { const v = rec.v[h.k]; arr[h.idx] = rec.date[h.k] ? (isoSerial(v) || v) : (v === undefined ? '' : v); return arr; }, new Array(maxC + 1).fill(''))));
        const w = X.utils.aoa_to_sheet(lignesC);
        t.lignes.forEach((rec, i) => t.titres.forEach(h => { if (rec.date[h.k]) { const a = w[X.utils.encode_cell({ r: i + 1, c: h.idx })]; if (a && typeof a.v === 'number') a.z = 'dd/mm/yyyy'; } }));
        X.utils.book_append_sheet(wb, w, nomFeuille(t.nom + '_corrige', pris));
      });
    }
    const info = [
      ['Fichier préparé localement par le Comparateur Grist et Excel'], ['Date', new Date().toLocaleString('fr-FR')],
      ['Document Grist', ctx.g.file], ['Table de destination', ctx.tableId], ['Lignes à importer', E.lignes.length],
      ['Feuille à importer', feuilleImport + ' : titres de colonnes identiques à ceux de Grist, sans les colonnes calculées. Valeurs seulement, aucune formule.'],
      ['Import dans Grist', 'Ajouter des données > Importer depuis un fichier, choisir la feuille ' + feuilleImport + ', destination : la table existante ' + ctx.tableId + ', puis vérifier la correspondance des colonnes dans l’aperçu.'],
      ['Avant l’import', 'Créer dans Grist les valeurs de la feuille A_traiter_dans_Grist (sinon les références resteront vides ou en rouge).'],
      ['Colonnes à plusieurs valeurs', 'Les valeurs sont séparées par une virgule : vérifier l’aperçu de Grist.'],
      ['Confidentialité', 'Ce classeur reprend les données des fichiers sources : le ranger et le supprimer comme eux.'],
    ];
    X.utils.book_append_sheet(wb, X.utils.aoa_to_sheet(info), nomFeuille('Lisez_moi', pris));
    return X.write(wb, { bookType: 'xlsx', type: 'array' });
  }

  /* ---------- CSV (rapports) ---------- */
  function cellCSV(v) {
    let s = v == null ? '' : String(v);
    if (typeof v === 'string' && /^[=+\-@\t\r]/.test(s)) s = "'" + s;   // RG-04 : jamais exécuté comme une formule par Excel
    return /[;"\n\r]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
  }
  function versCSV(cols, rows) {
    return '﻿' + [cols.map(c => cellCSV(c.t)).join(';')].concat(rows.map(r => cols.map(c => cellCSV(r[c.k])).join(';'))).join('\r\n');
  }
  function lireCSV(text) {
    text = text.replace(/^﻿/, '');
    const first = text.split(/\r?\n/, 1)[0]; const d = (first.match(/;/g) || []).length >= (first.match(/,/g) || []).length ? ';' : ',';
    const rows = []; let row = [], cur = '', q = false;
    for (let i = 0; i < text.length; i++) {
      const ch = text[i];
      if (q) { if (ch === '"') { if (text[i + 1] === '"') { cur += '"'; i++; } else q = false; } else cur += ch; }
      else if (ch === '"') q = true;
      else if (ch === d) { row.push(cur); cur = ''; }
      else if (ch === '\n') { row.push(cur); rows.push(row); row = []; cur = ''; }
      else if (ch !== '\r') cur += ch;
    }
    if (cur !== '' || row.length) { row.push(cur); rows.push(row); }
    return rows.map(r => r.map(c => /^'[=+\-@\t\r]/.test(c) ? c.slice(1) : c));
  }

  Object.assign(CG, {
    SEP, norm, clean, fmtInt, ratio, famKey, serialISO, isoSerial, lireDateTexte, numeroEnTete,
    ouvrirGrist, lignesGrist, valeurGrist, domaine, listerOnglets, lireOnglets, titresReunis,
    reglageVide, validerReglage, proposerColonnes, cleParDefaut, colonneParNom, typeListe, convertir,
    contexte, analyser, construireCorrespondance, appliquerCorrespondance, construireImport, classeurImport,
    versCSV, lireCSV, METHODES, A_VALIDER,
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);
