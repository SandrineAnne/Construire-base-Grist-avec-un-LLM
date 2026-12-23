// SPDX-License-Identifier: EUPL-1.2
/* Allègement d'un classeur — cœur sans écran.
 * RG-A01 à RG-A09. Principe : on montre, l'utilisateur coche, on retire sur une COPIE ; aucune valeur n'est touchée. */
(function (racine) {
  'use strict';
  const DX = racine.DX || (racine.DX = {});
  const X = () => DX.xml;

  const LIMITES = {
    feuilleDecompressee: 300 * 1024 * 1024,
    margeLignes: 100,
    margeColonnes: 10,
    coteImage: 1600,
    poidsImage: 300 * 1024,
  };
  const erreur = (code, message) => new (X().ErreurDiag)(code, message);

  // ---------- Archive ----------
  const poidsDe = (zip, n) => { const d = zip.files[n] && zip.files[n]._data; return { c: d ? d.compressedSize || 0 : 0, d: d ? d.uncompressedSize || 0 : 0 }; };
  async function texteDe(zip, chemin) {
    const f = zip.file(chemin);
    if (!f) return '';
    const t = await f.async('string');
    if (/<!DOCTYPE|<!ENTITY/i.test(t.slice(0, 4000))) throw erreur('E-XML-01', 'Le fichier contient une déclaration XML non autorisée : il n’a pas été ouvert par sécurité.');
    return t;
  }
  const dossierDe = (p) => p.split('/').slice(0, -1).join('/');
  const cheminRels = (p) => (dossierDe(p) ? dossierDe(p) + '/' : '') + '_rels/' + p.split('/').pop() + '.rels';
  async function relations(zip, chemin) {
    const nom = chemin === '' ? '_rels/.rels' : cheminRels(chemin);
    if (!zip.file(nom)) return [];
    const doc = X().lireXml(await texteDe(zip, nom), nom);
    return X().enfants(doc.documentElement, 'Relationship').map((r) => ({
      id: r.getAttribute('Id'), type: r.getAttribute('Type') || '', externe: r.getAttribute('TargetMode') === 'External',
      cible: r.getAttribute('TargetMode') === 'External' ? r.getAttribute('Target') : DX.lecture.resoudreChemin(chemin || 'x', r.getAttribute('Target') || ''),
    }));
  }
  /** Parties atteignables depuis la racine du paquet, sans suivre les parties exclues. */
  async function atteignables(zip, exclues) {
    const vues = new Set(); const pile = [''];
    while (pile.length) {
      const p = pile.pop();
      for (const r of await relations(zip, p)) {
        if (r.externe || vues.has(r.cible) || (exclues && exclues.has(r.cible)) || !zip.file(r.cible)) continue;
        vues.add(r.cible); pile.push(r.cible);
      }
    }
    return vues;
  }

  // ---------- Feuille lue comme du texte ----------
  function colonneDe(ref) { let n = 0; for (let i = 0; i < ref.length; i++) { const c = ref.charCodeAt(i); if (c < 65 || c > 90) break; n = n * 26 + c - 64; } return n; }
  const lettres = (n) => { let s = ''; for (let k = n; k > 0; k = Math.floor((k - 1) / 26)) s = String.fromCharCode(65 + ((k - 1) % 26)) + s; return s; };
  function plage(ref) {
    const m = /^\$?([A-Z]+)\$?(\d+)(?::\$?([A-Z]+)\$?(\d+))?$/.exec(ref || '');
    if (!m) return null;
    return { c1: colonneDe(m[1]), r1: +m[2], c2: colonneDe(m[3] || m[1]), r2: +(m[4] || m[2]) };
  }

  function decouperFeuille(xml) {
    const racineX = /<([A-Za-z0-9_]+:)?worksheet[\s>]/.exec(xml);
    if (!racineX) return null;
    const p = racineX[1] || '';
    const ouvre = new RegExp('<' + p + 'sheetData(?=[\\s/>])[^>]*?(/?)>').exec(xml);
    if (!ouvre) return null;
    const debut = ouvre.index + ouvre[0].length;
    const fin = ouvre[1] === '/' ? debut : xml.indexOf('</' + p + 'sheetData>', debut);
    if (fin < 0) return null;
    return {
      p, tete: xml.slice(0, debut), corps: xml.slice(debut, fin), queue: xml.slice(fin),
      reLigne: () => new RegExp('<' + p + 'row(?=[\\s/>])[^>]*?(?:/>|>[\\s\\S]*?</' + p + 'row>)', 'g'),
      reCellule: () => new RegExp('<' + p + 'c(?=[\\s/>])[^>]*?(?:/>|>[\\s\\S]*?</' + p + 'c>)', 'g'),
      reContenu: new RegExp('<' + p + '(?:v|f|is)(?=[\\s/>])'),
    };
  }
  const attribut = (balise, nom) => { const m = new RegExp('\\s' + nom + '="([^"]*)"').exec(balise); return m ? m[1] : null; };
  const teteDe = (element) => element.slice(0, element.indexOf('>') + 1);

  /** Plages qui protègent des cellules vides : tableaux, et fusions dont la première cellule est remplie. */
  async function plagesProtegees(zip, chemin, f, rempli) {
    const zones = [];
    for (const r of await relations(zip, chemin)) {
      if (!/\/table$/.test(r.type) || !zip.file(r.cible)) continue;
      const m = /<(?:\w+:)?table\b[^>]*?\sref="([^"]+)"/.exec(await texteDe(zip, r.cible));
      const z = m && plage(m[1]); if (z) zones.push(z);
    }
    const re = /<(?:\w+:)?mergeCell\b[^>]*?\sref="([^"]+)"/g; let m;
    while ((m = re.exec(f.queue))) { const z = plage(m[1]); if (z && rempli.has(lettres(z.c1) + z.r1)) zones.push(z); }
    return zones;
  }

  /** Mesure une feuille : dernière ligne et colonne remplies, cellules vides retirables. */
  async function examinerFeuille(zip, chemin) {
    const xml = await texteDe(zip, chemin);
    const f = decouperFeuille(xml);
    if (!f) return { illisible: true, remplies: 0, retirables: 0, lignesRetirables: 0, gain: 0 };
    const reL = f.reLigne(); const rempli = new Set(); let maxL = 0; let maxC = 0; let sansRef = false; let ligne; let numero = 0; let nb = 0;
    while ((ligne = reL.exec(f.corps))) {
      const r = attribut(teteDe(ligne[0]), 'r'); if (!r) sansRef = true; numero = r ? +r : numero + 1;
      const reC = f.reCellule(); let c;
      while ((c = reC.exec(ligne[0]))) {
        const ref = attribut(teteDe(c[0]), 'r'); if (!ref) { sansRef = true; continue; }
        if (f.reContenu.test(c[0])) { rempli.add(ref); nb += 1; if (numero > maxL) maxL = numero; const col = colonneDe(ref); if (col > maxC) maxC = col; }
      }
    }
    const res = { illisible: false, sansRef, remplies: nb, maxL, maxC, retirables: 0, lignesRetirables: 0, gain: 0, taille: xml.length };
    if (sansRef) return res;
    const r = reecrireFeuille(f, maxL, maxC, await plagesProtegees(zip, chemin, f, rempli), false);
    res.retirables = r.cellules; res.lignesRetirables = r.lignes; res.gain = r.caracteres;
    return res;
  }

  /** Retire les cellules et lignes vides au-delà des données (plus la marge). Aucune cellule remplie n'est touchée. */
  function reecrireFeuille(f, maxL, maxC, zones, ecrire) {
    const limL = maxL ? maxL + LIMITES.margeLignes : LIMITES.margeLignes;
    const limC = maxC ? maxC + LIMITES.margeColonnes : LIMITES.margeColonnes;
    const protegee = (col, lig) => zones.some((z) => lig >= z.r1 && lig <= z.r2 && col >= z.c1 && col <= z.c2);
    const ligneProtegee = (lig) => zones.some((z) => lig >= z.r1 && lig <= z.r2);
    const reL = f.reLigne(); let numero = 0; let ligne; let cellules = 0; let lignes = 0; let caracteres = 0;
    const morceaux = []; let fait = 0; let finL = 1; let finC = 1;
    while ((ligne = reL.exec(f.corps))) {
      const brut = ligne[0]; numero = +(attribut(teteDe(brut), 'r') || numero + 1);
      let retirees = 0; let reste = 0; let colMax = 0;
      const nouveau = brut.replace(f.reCellule(), (c) => {
        const col = colonneDe(attribut(teteDe(c), 'r'));
        if (!f.reContenu.test(c) && (numero > limL || col > limC) && !protegee(col, numero)) { retirees += 1; return ''; }
        reste += 1; if (col > colMax) colMax = col;
        return c;
      });
      cellules += retirees;
      let sortie = retirees ? nouveau.replace(/^(<[^>]*?)\sspans="[^"]*"/, '$1') : brut;
      if (!reste && numero > limL && !ligneProtegee(numero)) { sortie = ''; lignes += 1; }
      else { finL = Math.max(finL, numero); finC = Math.max(finC, colMax); }
      caracteres += brut.length - sortie.length;
      if (ecrire) { morceaux.push(f.corps.slice(fait, ligne.index), sortie); fait = ligne.index + brut.length; }
    }
    let xml = null;
    if (ecrire) {
      morceaux.push(f.corps.slice(fait));
      const tete = f.tete.replace(/(<(?:\w+:)?dimension\b[^>]*?\sref=")([^"]*)(")/, (m, a, ref, b) => a + 'A1:' + lettres(finC) + finL + b);
      xml = tete + morceaux.join('') + f.queue;
    }
    return { cellules, lignes, caracteres, xml };
  }

  // ---------- Images ----------
  function dimensionsImage(o) {
    if (o[0] === 0x89 && o[1] === 0x50) {
      const v = new DataView(o.buffer, o.byteOffset);
      return { type: 'png', largeur: v.getUint32(16), hauteur: v.getUint32(20), orientation: 1 };
    }
    if (o[0] === 0xFF && o[1] === 0xD8) {
      let i = 2; let orientation = 1; const u16 = (k) => (o[k] << 8) + o[k + 1];
      while (i + 9 < o.length && o[i] === 0xFF) {
        const m = o[i + 1]; const n = u16(i + 2);
        if (m === 0xE1 && o[i + 4] === 0x45 && o[i + 5] === 0x78) { // « Ex »if
          const t = i + 10; const petit = o[t] === 0x49;
          const l16 = (k) => (petit ? o[k] + (o[k + 1] << 8) : u16(k));
          const l32 = (k) => (petit ? l16(k) + l16(k + 2) * 65536 : u16(k) * 65536 + u16(k + 2));
          const ifd = t + l32(t + 4);
          for (let k = 0; k < l16(ifd); k++) { const e = ifd + 2 + 12 * k; if (l16(e) === 0x0112) orientation = l16(e + 8); }
        }
        if (m >= 0xC0 && m <= 0xCF && m !== 0xC4 && m !== 0xC8 && m !== 0xCC) return { type: 'jpeg', hauteur: u16(i + 5), largeur: u16(i + 7), orientation };
        i += 2 + n;
      }
    }
    return null;
  }

  async function examinerImages(zip) {
    const images = [];
    for (const n of Object.keys(zip.files)) {
      if (!/^xl\/media\//.test(n) || zip.files[n].dir) continue;
      const octets = await zip.file(n).async('uint8array');
      const d = dimensionsImage(octets);
      const image = { chemin: n, nom: n.split('/').pop(), octets: octets.length, largeur: d && d.largeur, hauteur: d && d.hauteur, type: d && d.type, reductible: false, motif: '' };
      const extension = (/\.(\w+)$/.exec(n) || [])[1] || '';
      if (!d) image.motif = 'format non pris en charge (' + extension + ')';
      else if ((d.type === 'png') !== /png$/i.test(extension)) image.motif = 'extension trompeuse : laissée telle quelle';
      else if (d.orientation !== 1) image.motif = 'orientation enregistrée dans la photo : la réduire risquerait de la faire pivoter';
      else if (Math.max(d.largeur, d.hauteur) > LIMITES.coteImage || (d.type === 'jpeg' && octets.length > LIMITES.poidsImage)) image.reductible = true;
      else image.motif = 'déjà assez petite';
      images.push(image);
    }
    return images.sort((a, b) => b.octets - a.octets);
  }

  // ---------- Références entre onglets ----------
  const dexml = (t) => t.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&apos;/g, '\'').replace(/&#(\d+);/g, (m, n) => String.fromCodePoint(+n)).replace(/&amp;/g, '&');
  const echappeRe = (t) => t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

  /** Toutes les formules (et renvois) d'une partie XML. */
  function formulesDe(xml) {
    const sorties = []; let m;
    const balises = /<(?:\w+:)?(f|formula|formula1|formula2|calculatedColumnFormula|totalsRowFormula|definedName|FmlaLink|FmlaRange|FmlaGroup|FmlaTxbx)(?=[\s>])[^>]*?(?<!\/)>([\s\S]*?)<\/(?:\w+:)?\1>/g;
    while ((m = balises.exec(xml))) sorties.push(dexml(m[2]));
    const attributs = /\s(?:location|textlink|fmlaLink|fmlaRange|linkedCell|listFillRange)="([^"]*)"/g;
    while ((m = attributs.exec(xml))) sorties.push(dexml(m[1]));
    const source = /<(?:\w+:)?worksheetSource\b([^>]*)>/g;
    while ((m = source.exec(xml))) {
      const feuille = attribut(m[1], 'sheet'); const nom = attribut(m[1], 'name');
      if (feuille) sorties.push('\'' + dexml(feuille).replace(/'/g, '\'\'') + '\'!A1');
      if (nom) sorties.push(dexml(nom));
    }
    return sorties;
  }
  function citeFeuille(formule, nom) {
    const protege = echappeRe(nom.replace(/'/g, '\'\''));
    return new RegExp('\'' + protege + '\'!', 'i').test(formule) || new RegExp('(^|[^\\p{L}\\p{N}_.\'\\]])' + echappeRe(nom) + '!', 'iu').test(formule);
  }
  const citeNom = (formule, nom) => new RegExp('(^|[^\\p{L}\\p{N}_.])' + echappeRe(nom) + '(?![\\p{L}\\p{N}_.(!])', 'iu').test(formule.replace(/"[^"]*"/g, '""'));

  async function lireClasseurXml(zip) {
    const racineRels = await relations(zip, '');
    const officiel = racineRels.find((r) => /officeDocument$/.test(r.type));
    const chemin = officiel ? officiel.cible : 'xl/workbook.xml';
    if (!zip.file(chemin)) throw erreur('E-FICHIER-09', 'Le classeur ne contient pas de partie « workbook » : fichier incomplet ou abîmé.');
    const doc = X().lireXml(await texteDe(zip, chemin), chemin);
    const rels = await relations(zip, chemin);
    const onglets = X().enfants(X().premier(doc.documentElement, 'sheets'), 'sheet').map((el, index) => {
      const id = DX.lecture.attrLocal(el, 'id'); const rel = rels.find((r) => r.id === id);
      return { el, index, rId: id, nom: el.getAttribute('name'), etat: el.getAttribute('state') || 'visible', chemin: rel && rel.cible, feuille: !!rel && /\/worksheet$/.test(rel.type) };
    });
    const noms = X().enfants(X().premier(doc.documentElement, 'definedNames'), 'definedName').map((el) => ({ el, nom: el.getAttribute('name'), local: el.getAttribute('localSheetId') === null ? null : +el.getAttribute('localSheetId'), ref: el.textContent }));
    return { chemin, doc, rels, onglets, noms };
  }

  /** Pour chaque onglet masqué ou vide : peut-on le retirer sans casser un renvoi ? */
  async function examinerRetraits(zip, wb, candidats) {
    const resultat = new Map();
    if (!candidats.length) return resultat;
    const possedees = new Map(); // parties propres à chaque candidat
    const toutes = await atteignables(zip);
    for (const o of candidats) {
      const sans = await atteignables(zip, new Set([o.chemin]));
      possedees.set(o.nom, new Set([...toutes].filter((p) => !sans.has(p))));
    }
    const formules = new Map(); // partie -> formules
    for (const n of Object.keys(zip.files)) {
      if (!/^xl\/.*\.(xml|vml)$/i.test(n) || n === wb.chemin || /^xl\/(sharedStrings|styles|calcChain)\.xml$|^xl\/(theme|externalLinks)\//.test(n)) continue;
      const liste = formulesDe(await texteDe(zip, n));
      if (liste.length) formules.set(n, liste);
    }
    const toutesFormules = [...formules.values()].flat().concat(wb.noms.map((n) => n.ref));
    const indirect = toutesFormules.some((f) => /\bINDIRECT\s*\(/i.test(f));
    const connus = new Set(wb.onglets.map((o) => o.nom.toLowerCase()));
    const troisD = toutesFormules.some((f) => {
      const re = /(?:'((?:[^']|'')+)'|([^\s'!(),;=+\-*\/&<>^]+))!/g; let m;
      while ((m = re.exec(f))) {
        const bouts = (m[1] || m[2]).replace(/''/g, '\'').split(':');
        if (bouts.length === 2 && connus.has(bouts[0].toLowerCase()) && connus.has(bouts[1].toLowerCase())) return true;
      }
      return false;
    });

    for (const o of candidats) {
      const propres = possedees.get(o.nom);
      const ailleurs = []; // [partie, formule]
      for (const [partie, liste] of formules) if (!propres.has(partie) && partie !== o.chemin) for (const f of liste) ailleurs.push([partie, f]);
      const tables = [];
      for (const p of propres) if (/^xl\/tables\//.test(p)) { const t = await texteDe(zip, p); const m = /<(?:\w+:)?table\b[^>]*?\sdisplayName="([^"]+)"/.exec(t); if (m) tables.push(dexml(m[1])); }
      let motif = '';
      const feuilleDe = (partie) => { const s = wb.onglets.find((x) => x.chemin === partie); return s ? 'l’onglet « ' + s.nom + ' »' : /chart/.test(partie) ? 'un graphique' : /pivot/.test(partie) ? 'un tableau croisé' : 'une autre partie du classeur'; };
      const direct = ailleurs.find(([, f]) => citeFeuille(f, o.nom) || tables.some((t) => citeNom(f, t)));
      if (direct) motif = 'utilisé par ' + feuilleDe(direct[0]);
      if (!motif) {
        for (const n of wb.noms) {
          if (n.local === o.index) continue;
          if (!citeFeuille(n.ref, o.nom) && !tables.some((t) => citeNom(n.ref, t))) continue;
          if (n.local !== null || ailleurs.some(([, f]) => citeNom(f, n.nom)) || wb.noms.some((x) => x !== n && citeNom(x.ref, n.nom))) { motif = 'utilisé par le nom défini « ' + n.nom + ' »'; break; }
        }
      }
      if (!motif && [...propres].some((p) => /pivot|queryTable/i.test(p))) motif = 'porte un tableau croisé ou une requête de données';
      if (!motif && troisD) motif = 'le classeur a des formules qui portent sur plusieurs onglets à la fois';
      if (!motif && indirect) motif = 'des formules utilisent INDIRECT : impossible de savoir si elles visent cet onglet';
      if (!motif && !wb.onglets.some((x) => x !== o && x.etat === 'visible')) motif = 'c’est le seul onglet visible';
      resultat.set(o.nom, { retirable: !motif, motif, propres });
    }
    return resultat;
  }

  // ---------- Analyse complète ----------
  const CATEGORIES = [
    [/^xl\/worksheets\/[^/]+\.xml$/, 'Contenu des feuilles (valeurs, formules, mise en forme)'],
    [/^xl\/media\//, 'Images'],
    [/^xl\/sharedStrings\.xml$/, 'Textes des cellules'],
    [/^xl\/styles\.xml$/, 'Styles'],
    [/^xl\/pivot/, 'Tableaux croisés et leur copie des données'],
    [/^xl\/(charts|drawings)\//, 'Graphiques et dessins'],
    [/vbaProject\.bin$/, 'Macros'],
    [/^xl\/(embeddings|activeX|ctrlProps)\//, 'Objets incorporés'],
    [/^xl\/externalLinks\//, 'Copies de classeurs liés'],
  ];

  async function analyser(octets, nomFichier, progres) {
    const c = await DX.decoupe.ouvrir(octets, nomFichier);
    const zip = c.zip;
    const categories = new Map();
    for (const n of Object.keys(zip.files)) {
      if (zip.files[n].dir) continue;
      const cat = (CATEGORIES.find(([re]) => re.test(n)) || [null, 'Autres éléments'])[1];
      const p = poidsDe(zip, n); const t = categories.get(cat) || { categorie: cat, compresse: 0, decompresse: 0, nb: 0 };
      t.compresse += p.c; t.decompresse += p.d; t.nb += 1; categories.set(cat, t);
    }
    const wb = await lireClasseurXml(zip);
    const feuilles = [];
    for (const o of wb.onglets) {
      if (!o.feuille || !zip.file(o.chemin)) continue;
      if (progres) progres('lecture de la feuille « ' + o.nom + ' »');
      await X().cede();
      const p = poidsDe(zip, o.chemin);
      const x = p.d > LIMITES.feuilleDecompressee ? { tropGrosse: true, remplies: null, retirables: 0, lignesRetirables: 0, gain: 0 } : await examinerFeuille(zip, o.chemin);
      feuilles.push(Object.assign({ nom: o.nom, etat: o.etat, chemin: o.chemin, compresse: p.c, decompresse: p.d, gainEstime: x.gain && x.taille ? Math.round(p.c * x.gain / x.taille) : 0 }, x));
    }
    if (progres) progres('recherche des renvois entre onglets');
    const candidats = wb.onglets.filter((o) => { const f = feuilles.find((x) => x.nom === o.nom); return f && (o.etat !== 'visible' || f.remplies === 0); });
    const retraits = await examinerRetraits(zip, wb, candidats);
    for (const f of feuilles) f.retrait = retraits.get(f.nom) || null;
    if (progres) progres('examen des images');
    const images = await examinerImages(zip);
    return {
      nomFichier, taille: octets.length, octets, feuilles, images, aMacros: Object.keys(zip.files).some((p) => /vbaProject\.bin$/i.test(p)),
      categories: [...categories.values()].sort((a, b) => b.compresse - a.compresse),
    };
  }

  // ---------- Allègement ----------
  function hacher(h, t) { for (let i = 0; i < t.length; i++) { h ^= t.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0; } return h; }
  async function textesPartages(zip, chemin) {
    if (!chemin || !zip.file(chemin)) return null;
    const xml = await texteDe(zip, chemin);
    const re = /<((?:\w+:)?)si(?=[\s/>])[^>]*?(?:\/>|>[\s\S]*?<\/\1si>)/g; const liste = []; let m;
    while ((m = re.exec(xml))) liste.push(m[0]);
    return { xml, liste };
  }

  /** Empreinte des cellules remplies d'une feuille : référence, type, style et contenu (textes partagés résolus). */
  async function empreinte(zip, chemin, textes) {
    const f = decouperFeuille(await texteDe(zip, chemin));
    let h = 2166136261; let n = 0;
    if (!f) return { n, h };
    const re = f.reCellule(); let c;
    while ((c = re.exec(f.corps))) {
      if (!f.reContenu.test(c[0])) continue;
      const tete = teteDe(c[0]); let dedans = c[0].slice(tete.length);
      if (attribut(tete, 't') === 's' && textes) dedans = dedans.replace(/(<(?:\w+:)?v>)(\d+)(<)/, (m, a, i, b) => a + textes.liste[+i] + b);
      h = hacher(h, attribut(tete, 'r') + '|' + attribut(tete, 't') + '|' + attribut(tete, 's') + '|' + dedans);
      n += 1;
    }
    return { n, h };
  }

  /**
   * choix = { nettoyer: Set(noms), retirer: Set(noms), images: Set(chemins) }
   * reduire(octets, type, coteMax) -> Promise<Uint8Array> : fourni par l'écran (il faut le navigateur pour redessiner une image).
   */
  async function alleger(examen, choix, reduire, progres) {
    const zip = await racine.JSZip.loadAsync(examen.octets);
    const source = await racine.JSZip.loadAsync(examen.octets);
    const wb = await lireClasseurXml(zip);
    const journal = [];
    const relChaines = wb.rels.find((r) => /\/sharedStrings$/.test(r.type));
    const cheminChaines = relChaines && relChaines.cible;

    const retires = wb.onglets.filter((o) => choix.retirer.has(o.nom));
    for (const o of retires) {
      const f = examen.feuilles.find((x) => x.nom === o.nom);
      if (!f || !f.retrait || !f.retrait.retirable) throw erreur('E-ALLEGE-01', 'L’onglet « ' + o.nom + ' » ne peut pas être retiré.');
    }
    const restants = wb.onglets.filter((o) => !retires.includes(o));
    if (!restants.some((o) => o.etat === 'visible')) throw erreur('E-ALLEGE-02', 'Il doit rester au moins un onglet visible.');

    // 1. Cellules vides au-delà des données
    for (const o of restants) {
      if (!o.feuille || !choix.nettoyer.has(o.nom)) continue;
      if (progres) progres('nettoyage de la feuille « ' + o.nom + ' »');
      await X().cede();
      const f = decouperFeuille(await texteDe(zip, o.chemin));
      const x = examen.feuilles.find((y) => y.nom === o.nom);
      const rempli = new Set(); const re = f.reCellule(); let c;
      while ((c = re.exec(f.corps))) if (f.reContenu.test(c[0])) rempli.add(attribut(teteDe(c[0]), 'r'));
      const r = reecrireFeuille(f, x.maxL, x.maxC, await plagesProtegees(zip, o.chemin, f, rempli), true);
      zip.file(o.chemin, r.xml);
      journal.push('Feuille « ' + o.nom + ' » : ' + r.cellules.toLocaleString('fr-FR') + ' cellule(s) vide(s) et ' + r.lignes.toLocaleString('fr-FR') + ' ligne(s) vide(s) retirées.');
    }

    // 2. Onglets retirés, avec les parties qui n'appartiennent qu'à eux
    if (retires.length) {
      if (progres) progres('retrait des onglets');
      const avant = await atteignables(zip);
      const exclues = new Set(retires.map((o) => o.chemin));
      const calc = wb.rels.find((r) => /\/calcChain$/.test(r.type));
      if (calc) exclues.add(calc.cible);
      const apres = await atteignables(zip, exclues);
      const mortes = new Set([...avant].filter((p) => !apres.has(p)));

      const racineWb = wb.doc.documentElement;
      const index = new Set(retires.map((o) => o.index));
      const dn = X().premier(racineWb, 'definedNames');
      for (const n of wb.noms) {
        const vise = retires.some((o) => citeFeuille(n.ref, o.nom));
        if ((n.local !== null && index.has(n.local)) || (n.local === null && vise)) dn.removeChild(n.el);
        else if (n.local !== null) n.el.setAttribute('localSheetId', String(n.local - [...index].filter((i) => i < n.local).length));
      }
      if (dn && !X().enfants(dn, 'definedName').length) dn.parentNode.removeChild(dn);
      for (const o of retires) { o.el.parentNode.removeChild(o.el); journal.push('Onglet « ' + o.nom + ' » retiré.'); }
      // L'onglet actif doit rester le même : sinon Excel ouvre deux onglets groupés, et une saisie écrirait dans les deux.
      let actifPerdu = false;
      for (const vue of X().enfants(X().premier(racineWb, 'bookViews'), 'workbookView')) {
        const ancien = wb.onglets[+(vue.getAttribute('activeTab') || 0)];
        const garde = ancien && restants.indexOf(ancien) >= 0;
        if (!garde) actifPerdu = true;
        vue.setAttribute('activeTab', String(garde ? restants.indexOf(ancien) : restants.findIndex((o) => o.etat === 'visible'))); vue.removeAttribute('firstSheet');
      }
      if (actifPerdu) for (const o of restants) {
        if (!o.feuille || !zip.file(o.chemin)) continue;
        zip.file(o.chemin, (await texteDe(zip, o.chemin)).replace(/(<(?:\w+:)?sheetView\b[^>]*?)\stabSelected="(?:1|true)"/g, '$1'));
      }
      zip.file(wb.chemin, X().ecrireXml(wb.doc));

      const nomRels = cheminRels(wb.chemin);
      const rels = X().lireXml(await texteDe(zip, nomRels), nomRels);
      const idsMorts = new Set(retires.map((o) => o.rId).concat(calc ? [calc.id] : []));
      for (const r of X().enfants(rels.documentElement, 'Relationship')) if (idsMorts.has(r.getAttribute('Id'))) rels.documentElement.removeChild(r);
      zip.file(nomRels, X().ecrireXml(rels));

      for (const p of mortes) { zip.remove(p); if (zip.file(cheminRels(p))) zip.remove(cheminRels(p)); }
      const ct = X().lireXml(await texteDe(zip, '[Content_Types].xml'), '[Content_Types].xml');
      for (const o of X().enfants(ct.documentElement, 'Override')) if (mortes.has((o.getAttribute('PartName') || '').slice(1))) ct.documentElement.removeChild(o);
      zip.file('[Content_Types].xml', X().ecrireXml(ct));

      // La liste des titres d'onglets des propriétés du fichier garderait le nom des onglets retirés.
      const app = 'docProps/app.xml';
      if (zip.file(app)) zip.file(app, (await texteDe(zip, app)).replace(/<((?:\w+:)?)(HeadingPairs|TitlesOfParts)\b[\s\S]*?<\/\1\2>/g, ''));

      // Les textes qui ne servaient qu'aux onglets retirés ne doivent pas rester dans le fichier.
      const textes = await textesPartages(zip, cheminChaines);
      if (textes) {
        const nouveaux = new Map(); const liste = [];
        const renumeroter = (i) => { if (!nouveaux.has(i)) { nouveaux.set(i, liste.length); liste.push(textes.liste[i]); } return nouveaux.get(i); };
        for (const o of restants) {
          if (!o.feuille) continue;
          const f = decouperFeuille(await texteDe(zip, o.chemin));
          if (!f) continue;
          const corps = f.corps.replace(f.reCellule(), (c) => attribut(teteDe(c), 't') !== 's' ? c : c.replace(/(<(?:\w+:)?v>)(\d+)(<)/, (m, a, i, b) => a + renumeroter(+i) + b));
          zip.file(o.chemin, f.tete + corps + f.queue);
          await X().cede();
        }
        const ouverture = /<((?:\w+:)?)sst\b[^>]*>/.exec(textes.xml);
        const debut = textes.xml.slice(0, ouverture.index) + ouverture[0].replace(/\s(count|uniqueCount)="\d+"/g, '').replace(/\/>$/, '>');
        zip.file(cheminChaines, debut + liste.join('') + '</' + ouverture[1] + 'sst>');
        const retirees = textes.liste.length - liste.length;
        if (retirees) journal.push(retirees.toLocaleString('fr-FR') + ' texte(s) devenus inutiles purgés du fichier.');
      }
    }

    // 3. Images
    for (const image of examen.images) {
      if (!choix.images.has(image.chemin) || !image.reductible || !zip.file(image.chemin)) continue;
      if (progres) progres('réduction de l’image ' + image.nom);
      const octets = await zip.file(image.chemin).async('uint8array');
      const petit = await reduire(octets, image.type, LIMITES.coteImage);
      if (petit && petit.length < octets.length) {
        zip.file(image.chemin, petit);
        journal.push('Image ' + image.nom + ' réduite (' + Math.round(octets.length / 1024) + ' Ko → ' + Math.round(petit.length / 1024) + ' Ko).');
      } else journal.push('Image ' + image.nom + ' laissée telle quelle : la réduction ne gagnait rien.');
    }

    if (progres) progres('écriture du fichier allégé');
    const octets = await zip.generateAsync({ type: 'uint8array', compression: 'DEFLATE', compressionOptions: { level: 6 } });

    // 4. Contrôle sur le fichier relu : toutes les cellules remplies des onglets gardés sont identiques.
    if (progres) progres('contrôle des valeurs');
    const relu = await racine.JSZip.loadAsync(octets);
    const textesAvant = await textesPartages(source, cheminChaines);
    const textesApres = await textesPartages(relu, cheminChaines);
    let cellules = 0;
    for (const o of restants) {
      if (!o.feuille || !source.file(o.chemin)) continue;
      const a = await empreinte(source, o.chemin, textesAvant);
      const b = await empreinte(relu, o.chemin, textesApres);
      if (a.n !== b.n || a.h !== b.h) throw erreur('E-ALLEGE-03', 'Contrôle en échec sur l’onglet « ' + o.nom + ' » : des cellules remplies diffèrent. Aucun fichier n’est proposé.');
      cellules += b.n;
    }
    return { octets, journal, cellules, avant: examen.octets.length, apres: octets.length };
  }

  DX.allegement = { LIMITES, analyser, alleger, dimensionsImage, formulesDe, citeFeuille };
})(typeof globalThis !== 'undefined' ? globalThis : this);
