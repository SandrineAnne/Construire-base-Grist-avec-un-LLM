// SPDX-License-Identifier: EUPL-1.2
/* Lecture d'un classeur .xlsx / .xlsm : l'archive ZIP, puis les parties XML utiles (feuilles, styles, chaînes, tableaux, liens).
 * RG-01 : tout fichier reçu est suspect (taille, type vérifié par le contenu, taille décompressée limitée).
 * Les parties lues sont conservées telles quelles : seules les parties modifiées sont réécrites à l'export (RG-11). */
(function (racine) {
  'use strict';
  const DX = racine.DX || (racine.DX = {});
  const X = () => DX.xml;
  const V = () => DX.valeurs;
  const F = () => DX.formules;

  const LIMITES = {
    tailleOctets: 40 * 1024 * 1024,        // fichier reçu
    tailleDecompresseeOctets: 400 * 1024 * 1024, // contre les archives piégées
    nbParties: 5000,
  };

  function attrLocal(el, nomLocal) {
    for (let i = 0; i < el.attributes.length; i++) {
      const a = el.attributes[i];
      if ((a.localName || a.name) === nomLocal) return a.value;
    }
    return null;
  }

  function resoudreChemin(base, cible) {
    if (cible.startsWith('/')) return cible.slice(1);
    const pile = base.split('/').slice(0, -1);
    for (const seg of cible.split('/')) {
      if (seg === '..') pile.pop(); else if (seg && seg !== '.') pile.push(seg);
    }
    return pile.join('/');
  }

  function verifierOctets(octets, nomFichier) {
    if (!octets || octets.length === 0) throw new (X().ErreurDiag)('E-FICHIER-01', 'Le fichier est vide.');
    if (octets.length > LIMITES.tailleOctets) {
      throw new (X().ErreurDiag)('E-FICHIER-02', 'Le fichier dépasse ' + Math.round(LIMITES.tailleOctets / 1048576) + ' Mo : il est trop gros pour être analysé ici.');
    }
    const ole = octets[0] === 0xD0 && octets[1] === 0xCF && octets[2] === 0x11 && octets[3] === 0xE0;
    if (ole) {
      throw new (X().ErreurDiag)('E-FICHIER-03', 'Ce fichier est au très ancien format .xls, ou protégé par un mot de passe. Ouvrez-le dans Excel, enregistrez-le au format .xlsx (sans mot de passe), puis recommencez.');
    }
    if (!(octets[0] === 0x50 && octets[1] === 0x4B)) {
      throw new (X().ErreurDiag)('E-FICHIER-04', 'Ce fichier n’est pas un classeur Excel (.xlsx ou .xlsm) : « ' + nomFichier + ' ».');
    }
  }

  async function ouvrirArchive(octets) {
    let zip;
    try { zip = await racine.JSZip.loadAsync(octets); } catch (e) {
      throw new (X().ErreurDiag)('E-FICHIER-05', 'L’archive du classeur est illisible ou abîmée : Excel lui-même ne pourrait sans doute pas l’ouvrir.');
    }
    const noms = Object.keys(zip.files);
    if (noms.length > LIMITES.nbParties) throw new (X().ErreurDiag)('E-FICHIER-06', 'Le classeur contient un nombre anormal de parties : il n’a pas été ouvert.');
    let total = 0;
    for (const n of noms) { const d = zip.files[n]._data; if (d && d.uncompressedSize) total += d.uncompressedSize; }
    if (total > LIMITES.tailleDecompresseeOctets) throw new (X().ErreurDiag)('E-FICHIER-07', 'Le classeur est anormalement volumineux une fois décompressé : il n’a pas été ouvert.');
    return zip;
  }

  // ---------- Styles ----------
  function lireStyles(doc) {
    const styles = { xfs: [], codes: new Map(), doc, nbXfs: 0 };
    if (!doc) return styles;
    const racineS = doc.documentElement;
    const numFmts = X().premier(racineS, 'numFmts');
    for (const nf of X().enfants(numFmts, 'numFmt')) styles.codes.set(parseInt(nf.getAttribute('numFmtId'), 10), nf.getAttribute('formatCode'));
    const cellXfs = X().premier(racineS, 'cellXfs');
    styles.cellXfsEl = cellXfs;
    for (const xf of X().enfants(cellXfs, 'xf')) styles.xfs.push({ numFmtId: parseInt(xf.getAttribute('numFmtId') || '0', 10), el: xf });
    styles.nbXfs = styles.xfs.length;
    return styles;
  }
  function codeFormat(styles, numFmtId) {
    return styles.codes.has(numFmtId) ? styles.codes.get(numFmtId) : (V().FORMATS_PREDEFINIS[numFmtId] || 'Format ' + numFmtId);
  }
  function estFormatDate(styles, numFmtId) {
    if (styles.codes.has(numFmtId)) return V().codeFormatEstDate(styles.codes.get(numFmtId));
    return V().estIdDatePredefini(numFmtId);
  }
  function infosStyle(classeur, indexStyle) {
    const xf = classeur.styles.xfs[indexStyle];
    if (!xf) return { numFmtId: 0, code: 'General', date: false, texte: false };
    return { numFmtId: xf.numFmtId, code: codeFormat(classeur.styles, xf.numFmtId), date: estFormatDate(classeur.styles, xf.numFmtId), texte: xf.numFmtId === 49 };
  }

  // ---------- Chaînes partagées ----------
  function texteChaine(si) {
    let t = '';
    for (const enf of X().enfants(si)) {
      const nom = enf.localName || enf.nodeName;
      if (nom === 't') t += enf.textContent;
      else if (nom === 'r') for (const tt of X().enfants(enf, 't')) t += tt.textContent;
    }
    return t;
  }

  // ---------- Cellules ----------
  function lireValeurCellule(el, chaines) {
    const t = el.getAttribute('t') || 'n';
    const vEl = X().premier(el, 'v');
    const brut = vEl ? vEl.textContent : null;
    const res = { genre: 'vide', valeur: null, brut };
    switch (t) {
      case 's': {
        if (brut === null) break;
        const idx = parseInt(brut, 10);
        if (!(idx >= 0 && idx < chaines.length)) { res.genre = 'ss-invalide'; break; }
        res.genre = chaines[idx] === '' ? 'vide' : 'texte'; res.valeur = chaines[idx]; break;
      }
      case 'inlineStr': {
        const is = X().premier(el, 'is');
        const txt = is ? texteChaine(is) : '';
        res.genre = txt === '' ? 'vide' : 'texte'; res.valeur = txt; break;
      }
      case 'str': res.genre = brut === null || brut === '' ? 'vide' : 'texte'; res.valeur = brut; break;
      case 'b': res.genre = brut === null ? 'vide' : 'booleen'; res.valeur = brut === '1'; break;
      case 'e': res.genre = 'erreur'; res.valeur = brut || '#VALEUR!'; break;
      case 'd': res.genre = brut ? 'date-iso' : 'vide'; res.valeur = brut; break;
      default:
        if (brut !== null && brut.trim() !== '') {
          const n = Number(brut);
          if (isNaN(n)) { res.genre = 'invalide'; res.valeur = brut; } else { res.genre = 'nombre'; res.valeur = n; }
        }
    }
    return res;
  }

  /** Générateur : une pause possible toutes les 500 lignes ; lireCellules (synchrone) et lireCellulesAsync l'utilisent. */
  function* genererCellules(feuille, classeur) {
    const sheetData = X().premier(feuille.racine, 'sheetData');
    feuille.sheetData = sheetData;
    feuille.lignes = new Map(); feuille.cellules = new Map();
    feuille.ordreLignes = []; feuille.doublonsLignes = []; feuille.cellulesDesordre = []; feuille.doublonsCellules = [];
    feuille.refsIncoherentes = [];
    const maitres = new Map();
    const aResoudre = [];
    let derniereLigne = 0;
    for (const lig of X().enfants(sheetData, 'row')) {
      const numero = parseInt(lig.getAttribute('r') || String(derniereLigne + 1), 10);
      if (numero <= derniereLigne) feuille.doublonsLignes.push(numero);
      derniereLigne = numero;
      if (numero % 500 === 0) yield;
      feuille.ordreLignes.push(numero);
      const ligne = { el: lig, row: numero, cellules: [], masquee: lig.getAttribute('hidden') === '1' || lig.getAttribute('hidden') === 'true' };
      if (!feuille.lignes.has(numero)) feuille.lignes.set(numero, ligne);
      let colPrec = 0;
      for (const c of X().enfants(lig, 'c')) {
        const refAttr = c.getAttribute('r');
        const pos = refAttr ? X().analyserRef(refAttr) : { row: numero, col: colPrec + 1 };
        const col = pos ? pos.col : colPrec + 1;
        const ref = refAttr || X().refDe(numero, col);
        if (pos && pos.row !== numero) feuille.refsIncoherentes.push(ref);
        if (col <= colPrec) feuille.cellulesDesordre.push(ref);
        colPrec = Math.max(colPrec, col);
        const lu = lireValeurCellule(c, classeur.chaines);
        const s = parseInt(c.getAttribute('s') || '0', 10);
        const fEl = X().premier(c, 'f');
        const cel = { ref, row: numero, col, el: c, s, genre: lu.genre, valeur: lu.valeur, brut: lu.brut, formule: null, ligne };
        if (fEl) {
          const type = fEl.getAttribute('t');
          cel.formule = { texte: fEl.textContent, type, el: fEl, si: fEl.getAttribute('si'), partagee: type === 'shared' };
          if (type === 'shared') {
            const cle = cel.formule.si;
            if (cel.formule.texte) maitres.set(cle, { texte: cel.formule.texte, row: numero, col });
            else aResoudre.push(cel);
          }
        }
        if (feuille.cellules.has(ref)) feuille.doublonsCellules.push(ref);
        feuille.cellules.set(ref, cel);
        ligne.cellules.push(cel);
        const info = classeur.infosStyle(s);
        cel.estDate = lu.genre === 'nombre' && info.date;
      }
    }
    for (const cel of aResoudre) {
      const m = maitres.get(cel.formule.si);
      cel.formule.texte = m ? F().decalerFormule(m.texte, cel.row - m.row, cel.col - m.col) : '';
      cel.formule.orpheline = !m;
    }
  }

  function lireCellules(feuille, classeur) { for (const _ of genererCellules(feuille, classeur)); }
  async function lireCellulesAsync(feuille, classeur) {
    let t = Date.now();
    for (const _ of genererCellules(feuille, classeur)) { if (Date.now() - t > 40) { await X().cede(); t = Date.now(); } }
  }

  function lireFusions(feuille) {
    feuille.fusions = [];
    const mc = X().premier(feuille.racine, 'mergeCells');
    for (const m of X().enfants(mc, 'mergeCell')) {
      const ref = m.getAttribute('ref') || '';
      const [a, b] = ref.split(':'); const p1 = X().analyserRef(a); const p2 = X().analyserRef(b || a);
      if (p1 && p2) feuille.fusions.push({ ref, c1: p1.col, r1: p1.row, c2: p2.col, r2: p2.row, el: m });
    }
  }

  function lireColonnesMasquees(feuille) {
    feuille.colonnesMasquees = [];
    const cols = X().premier(feuille.racine, 'cols');
    for (const c of X().enfants(cols, 'col')) {
      const h = c.getAttribute('hidden');
      if (h === '1' || h === 'true') feuille.colonnesMasquees.push({ min: parseInt(c.getAttribute('min'), 10), max: parseInt(c.getAttribute('max'), 10) });
    }
  }

  async function lireRels(classeur, cheminPartie) {
    const dossier = cheminPartie.split('/').slice(0, -1).join('/');
    const nomRels = (dossier ? dossier + '/' : '') + '_rels/' + cheminPartie.split('/').pop() + '.rels';
    const rels = new Map();
    if (!classeur.zip.file(nomRels)) return rels;
    const doc = X().lireXml(await classeur.zip.file(nomRels).async('string'), nomRels);
    for (const r of X().enfants(doc.documentElement, 'Relationship')) {
      rels.set(r.getAttribute('Id'), { type: r.getAttribute('Type') || '', cible: r.getAttribute('Target') || '', externe: r.getAttribute('TargetMode') === 'External', el: r });
    }
    rels.nomFichier = nomRels; rels.doc = doc;
    return rels;
  }

  async function lireFeuille(classeur, def) {
    const texte = await classeur.zip.file(def.chemin).async('string');
    await X().cede();
    const doc = await X().lireXmlGros(texte, def.chemin);
    await X().cede();
    const feuille = Object.assign({ doc, racine: doc.documentElement }, def);
    classeur.docs.set(def.chemin, { doc, modifie: false });
    feuille.rels = await lireRels(classeur, def.chemin);
    await lireCellulesAsync(feuille, classeur);
    lireFusions(feuille);
    lireColonnesMasquees(feuille);
    feuille.dimension = (X().premier(feuille.racine, 'dimension') || { getAttribute: () => null }).getAttribute('ref');
    return feuille;
  }

  /** Feuille que l'utilisateur a choisi de ne pas analyser : jamais lue (gain de temps), représentée par une feuille vide.
   * Elle garde son nom (les formules qui la citent restent valides) ; son contenu n'est ni analysé ni modifié. */
  function feuilleIgnoree(classeur, def) {
    const doc = X().lireXml('<worksheet xmlns="' + X().NS_MAIN + '"><sheetData/></worksheet>', def.chemin);
    const feuille = Object.assign({ doc, racine: doc.documentElement, ignoree: true, rels: new Map(), tables: [], dimension: null }, def);
    lireCellules(feuille, classeur); lireFusions(feuille); lireColonnesMasquees(feuille);
    return feuille;
  }

  /** Liste les onglets sans lire leur contenu : sert à choisir ceux à analyser avant de lancer l'analyse. */
  async function listerOnglets(octets, nomFichier) {
    verifierOctets(octets, nomFichier);
    const zip = await ouvrirArchive(octets);
    const racineRels = zip.file('_rels/.rels') ? X().lireXml(await zip.file('_rels/.rels').async('string'), '_rels/.rels') : null;
    let chemin = 'xl/workbook.xml';
    if (racineRels) {
      const r = X().enfants(racineRels.documentElement, 'Relationship').find((e) => /officeDocument$/.test(e.getAttribute('Type') || ''));
      if (r) chemin = r.getAttribute('Target').replace(/^\//, '');
    }
    if (!zip.file(chemin)) throw new (X().ErreurDiag)('E-FICHIER-09', 'Le classeur ne contient pas de partie « workbook » : fichier incomplet ou abîmé.');
    const doc = X().lireXml(await zip.file(chemin).async('string'), chemin);
    const rels = await lireRels({ zip }, chemin);
    const liste = [];
    for (const s of X().enfants(X().premier(doc.documentElement, 'sheets'), 'sheet')) {
      const rel = rels.get(attrLocal(s, 'id'));
      if (!rel || !/\/worksheet$/.test(rel.type)) continue; // feuilles de graphique : sans cellules
      const cible = resoudreChemin(chemin, rel.cible);
      const fichier = zip.file(cible);
      liste.push({ nom: s.getAttribute('name'), masquee: (s.getAttribute('state') || 'visible') !== 'visible', tailleOctets: fichier && fichier._data ? fichier._data.uncompressedSize || 0 : 0 });
    }
    return liste;
  }

  async function lireTables(classeur, feuille) {
    feuille.tables = [];
    for (const rel of feuille.rels.values()) {
      if (!/\/table$/.test(rel.type)) continue;
      const chemin = resoudreChemin(feuille.chemin, rel.cible);
      if (!classeur.zip.file(chemin)) continue;
      const doc = X().lireXml(await classeur.zip.file(chemin).async('string'), chemin);
      classeur.docs.set(chemin, { doc, modifie: false });
      const r = doc.documentElement;
      const colsEl = X().premier(r, 'tableColumns');
      feuille.tables.push({
        chemin, doc, nom: r.getAttribute('displayName') || r.getAttribute('name') || chemin, ref: r.getAttribute('ref'),
        lignesEntete: r.getAttribute('headerRowCount') === '0' ? 0 : 1,
        colonnes: X().enfants(colsEl, 'tableColumn').map((c) => ({ el: c, nom: c.getAttribute('name') })),
      });
    }
  }

  async function lireLiensExternes(classeur, relsClasseur) {
    classeur.liensExternes = [];
    const ext = X().premier(classeur.racineClasseur, 'externalReferences');
    let index = 0;
    for (const er of X().enfants(ext, 'externalReference')) {
      index += 1;
      const rId = attrLocal(er, 'id'); const rel = relsClasseur.get(rId);
      const chemin = rel ? resoudreChemin(classeur.cheminClasseur, rel.cible) : null;
      let cible = '';
      if (chemin && classeur.zip.file(chemin)) {
        const relsLien = await lireRels(classeur, chemin);
        const premierRel = [...relsLien.values()][0];
        cible = premierRel ? premierRel.cible : '';
      }
      classeur.liensExternes.push({ index, rId, chemin, cible, el: er });
    }
  }

  function lireNomsDefinis(classeur) {
    classeur.nomsDefinis = [];
    const dn = X().premier(classeur.racineClasseur, 'definedNames');
    for (const n of X().enfants(dn, 'definedName')) {
      classeur.nomsDefinis.push({ nom: n.getAttribute('name'), ref: n.textContent, local: n.getAttribute('localSheetId'), masque: n.getAttribute('hidden') === '1', el: n });
    }
    classeur.elNomsDefinis = dn;
  }

  /** Point d'entrée : lit tout le classeur et retourne le modèle utilisé par l'analyse et la correction. */
  async function lireClasseur(octets, nomFichier, progres, options) {
    verifierOctets(octets, nomFichier);
    const zip = await ouvrirArchive(octets);
    const classeur = {
      nomFichier, taille: octets.length, zip, docs: new Map(), feuilles: [], chaines: [], parties: Object.keys(zip.files),
      infosStyle: null, problemes: [],
    };
    const ctFichier = zip.file('[Content_Types].xml');
    if (!ctFichier) throw new (X().ErreurDiag)('E-FICHIER-08', 'Ce fichier n’est pas un classeur Excel : il manque la description des contenus ([Content_Types].xml).');
    classeur.docs.set('[Content_Types].xml', { doc: X().lireXml(await ctFichier.async('string'), '[Content_Types].xml'), modifie: false });

    const racineRels = zip.file('_rels/.rels') ? X().lireXml(await zip.file('_rels/.rels').async('string'), '_rels/.rels') : null;
    let cheminClasseur = 'xl/workbook.xml';
    if (racineRels) {
      const r = X().enfants(racineRels.documentElement, 'Relationship').find((e) => /officeDocument$/.test(e.getAttribute('Type') || ''));
      if (r) cheminClasseur = r.getAttribute('Target').replace(/^\//, '');
    }
    if (!zip.file(cheminClasseur)) throw new (X().ErreurDiag)('E-FICHIER-09', 'Le classeur ne contient pas de partie « workbook » : fichier incomplet ou abîmé.');
    classeur.cheminClasseur = cheminClasseur;
    const docClasseur = X().lireXml(await zip.file(cheminClasseur).async('string'), cheminClasseur);
    classeur.docs.set(cheminClasseur, { doc: docClasseur, modifie: false });
    classeur.racineClasseur = docClasseur.documentElement;
    const relsClasseur = await lireRels(classeur, cheminClasseur);
    classeur.relsClasseur = relsClasseur;

    // Styles
    const relStyles = [...relsClasseur.values()].find((r) => /\/styles$/.test(r.type));
    classeur.cheminStyles = relStyles ? resoudreChemin(cheminClasseur, relStyles.cible) : null;
    let docStyles = null;
    if (classeur.cheminStyles && zip.file(classeur.cheminStyles)) {
      docStyles = X().lireXml(await zip.file(classeur.cheminStyles).async('string'), classeur.cheminStyles);
      classeur.docs.set(classeur.cheminStyles, { doc: docStyles, modifie: false });
    }
    classeur.styles = lireStyles(docStyles);
    classeur.infosStyle = (i) => infosStyle(classeur, i);

    // Chaînes partagées
    const relSs = [...relsClasseur.values()].find((r) => /\/sharedStrings$/.test(r.type));
    classeur.cheminChaines = relSs ? resoudreChemin(cheminClasseur, relSs.cible) : null;
    if (classeur.cheminChaines && zip.file(classeur.cheminChaines)) {
      const docSs = X().lireXml(await zip.file(classeur.cheminChaines).async('string'), classeur.cheminChaines);
      classeur.docs.set(classeur.cheminChaines, { doc: docSs, modifie: false });
      classeur.chaines = X().enfants(docSs.documentElement, 'si').map(texteChaine);
    }

    // Options de calcul et de dates
    const wbPr = X().premier(classeur.racineClasseur, 'workbookPr');
    classeur.date1904 = !!wbPr && (wbPr.getAttribute('date1904') === '1' || wbPr.getAttribute('date1904') === 'true');
    const calcPr = X().premier(classeur.racineClasseur, 'calcPr');
    classeur.calcPr = calcPr; classeur.calculManuel = !!calcPr && calcPr.getAttribute('calcMode') === 'manual';

    // Feuilles
    const defs = [];
    const feuillesEl = X().premier(classeur.racineClasseur, 'sheets');
    for (const s of X().enfants(feuillesEl, 'sheet')) {
      const rel = relsClasseur.get(attrLocal(s, 'id'));
      const chemin = rel ? resoudreChemin(cheminClasseur, rel.cible) : null;
      const nom = s.getAttribute('name');
      if (!chemin || !zip.file(chemin)) { classeur.problemes.push({ code: 'FEUILLE-MANQUANTE', feuille: nom }); continue; }
      if (!/\/worksheet$/.test(rel.type)) continue; // feuilles de graphique ou de dialogue : sans cellules
      defs.push({ nom, etat: s.getAttribute('state') || 'visible', chemin, indexClasseur: defs.length });
    }
    const ignorees = (options && options.feuillesIgnorees) || new Set();
    for (const def of defs) {
      if (ignorees.has(def.nom)) { classeur.feuilles.push(feuilleIgnoree(classeur, def)); continue; }
      if (progres) progres('Lecture de la feuille « ' + def.nom + ' »');
      const feuille = await lireFeuille(classeur, def);
      await lireTables(classeur, feuille);
      classeur.feuilles.push(feuille);
    }
    await lireLiensExternes(classeur, relsClasseur);
    lireNomsDefinis(classeur);
    classeur.aMacros = classeur.parties.some((p) => /vbaProject\.bin$/i.test(p));
    return classeur;
  }

  /** Relit les cellules d'une feuille après une correction qui a changé sa structure. */
  function relireFeuille(classeur, feuille) {
    lireCellules(feuille, classeur);
    lireFusions(feuille);
    lireColonnesMasquees(feuille);
  }

  DX.lecture = { lireClasseur, listerOnglets, relireFeuille, LIMITES, attrLocal, resoudreChemin, infosStyle, texteChaine };
})(typeof globalThis !== 'undefined' ? globalThis : this);
