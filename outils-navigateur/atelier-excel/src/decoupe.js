// SPDX-License-Identifier: EUPL-1.2
/* Découpe d'un classeur en plusieurs fichiers — cœur sans écran.
 * La feuille est lue EN FLUX (par morceaux) : elle n'est jamais chargée entière en mémoire, contrairement au diagnostic.
 * Deux lectures : « examiner » (ce que contient la feuille), puis « decouper » (écriture des parties).
 * RG-D01 à RG-D14. Découpe par tranches de lignes, par valeur d’une colonne ou par mois. */
(function (racine) {
  'use strict';
  const DX = racine.DX || (racine.DX = {});
  const X = () => DX.xml;

  const LIMITES = {
    tailleOctets: 70 * 1024 * 1024,
    tailleDecompresseeOctets: 1024 * 1024 * 1024,
    nbEntreesArchive: 5000,
    maxParties: 200,
    maxLignesParPartie: 500000,
    maxLignesEntete: 30,
    bloc: 1500000,
    lignesParLot: 100000,
  };
  const MOT_TOTAL = /^\s*(sous[- ]?)?(total|totaux|somme|moyenne)\b/i;
  const NS_REL = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships';

  const erreur = (code, message) => new (X().ErreurDiag)(code, message);
  const echapper = (t) => String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/\r/g, '&#13;');
  const local = (n) => n.localName || n.nodeName;

  /** Réécrit un élément sans préfixe d'espace de noms (les attributs préfixés, propres à Excel, sont abandonnés). */
  function serialiser(el) {
    let s = '<' + local(el);
    for (let i = 0; i < el.attributes.length; i++) {
      const a = el.attributes[i];
      if (a.name.indexOf(':') >= 0 && a.name !== 'xml:space') continue;
      if (a.name === 'xmlns') continue;
      s += ' ' + a.name + '="' + echapper(a.value) + '"';
    }
    let dedans = '';
    for (let n = el.firstChild; n; n = n.nextSibling) {
      if (n.nodeType === 1) dedans += serialiser(n);
      else if (n.nodeType === 3 || n.nodeType === 4) dedans += echapper(n.nodeValue);
    }
    return dedans ? s + '>' + dedans + '</' + local(el) + '>' : s + '/>';
  }

  // ---------- Lecture en flux ----------
  /** Appelle surTexte(morceau, fini) au fil de la décompression ; la décompression attend que le morceau soit traité. */
  function lireEnFlux(entree, surTexte) {
    return new Promise((resoudre, rejeter) => {
      const flux = entree.internalStream('uint8array');
      const decodeur = new TextDecoder('utf-8');
      let tampon = ''; let total = 0; let abandon = false;
      const stop = (e) => { abandon = true; flux.pause(); rejeter(e); };
      const traiter = (fini) => {
        const t = tampon; tampon = '';
        return Promise.resolve().then(() => surTexte(t, fini));
      };
      flux.on('data', (octets) => {
        if (abandon) return;
        total += octets.length;
        if (total > LIMITES.tailleDecompresseeOctets) { stop(erreur('E-FICHIER-07', 'Le classeur est anormalement volumineux une fois décompressé : il n’a pas été ouvert.')); return; }
        tampon += decodeur.decode(octets, { stream: true });
        if (tampon.length >= LIMITES.bloc) { flux.pause(); traiter(false).then(() => X().cede()).then(() => flux.resume(), stop); }
      });
      flux.on('error', stop);
      flux.on('end', () => { if (abandon) return; tampon += decodeur.decode(); traiter(true).then(resoudre, rejeter); });
      flux.resume();
    });
  }

  /** Découpe le flux XML en : tête, paquets d'éléments complets (DOM), queue.
   * conteneur = « sheetData » (éléments « row ») ou « sst » (éléments « si »). */
  async function parcourir(entree, chemin, conteneur, element, surElement, surFin, apresBloc) {
    const ouvre = new RegExp('<([\\w-]+:)?' + conteneur + '(?=[\\s/>])[^>]*?(/?)>');
    let etat = 'tete'; let reste = ''; let prefixe = ''; let racineOuverte = ''; let tete = ''; let queue = '';
    const analyser = (corps) => {
      if (!corps.trim()) return;
      const ferme = conteneur === 'sst' ? '</' + prefixe + 'sst>' : '</' + prefixe + conteneur + '></' + prefixe + 'worksheet>';
      const milieu = conteneur === 'sst' ? '' : '<' + prefixe + conteneur + '>';
      const doc = X().lireXml(racineOuverte + milieu + corps + ferme, chemin);
      const parent = conteneur === 'sst' ? doc.documentElement : doc.documentElement.firstChild;
      for (let n = parent.firstChild; n; n = n.nextSibling) if (n.nodeType === 1 && local(n) === element) surElement(n);
    };
    await lireEnFlux(entree, (morceau, fini) => {
      if (/<!DOCTYPE|<!ENTITY/i.test(reste.slice(-10) + morceau)) throw erreur('E-XML-01', 'Le fichier contient une déclaration XML non autorisée : il n’a pas été ouvert par sécurité.');
      reste += morceau;
      if (etat === 'tete') {
        const m = ouvre.exec(reste);
        if (!m) { if (fini) throw erreur('E-XML-02', 'Une partie du classeur est illisible (' + chemin + ').'); return; }
        prefixe = m[1] || '';
        tete = reste.slice(0, m.index);
        if (conteneur === 'sst') racineOuverte = m[0];
        else {
          const r = new RegExp('<' + prefixe + 'worksheet(?=[\\s>])[^>]*>').exec(tete);
          if (!r) throw erreur('E-XML-02', 'Une partie du classeur est illisible (' + chemin + ').');
          racineOuverte = r[0];
        }
        reste = reste.slice(m.index + m[0].length);
        etat = m[2] === '/' ? 'queue' : 'corps';
      }
      if (etat === 'corps') {
        const fin = reste.indexOf('</' + prefixe + conteneur + '>');
        if (fin >= 0) {
          analyser(reste.slice(0, fin));
          reste = reste.slice(fin + prefixe.length + conteneur.length + 3);
          etat = 'queue';
        } else {
          const marque = '</' + prefixe + element + '>';
          const k = reste.lastIndexOf(marque);
          if (k >= 0) { analyser(reste.slice(0, k + marque.length)); reste = reste.slice(k + marque.length); }
        }
      }
      if (etat === 'queue') { queue += reste; reste = ''; }
      if (fini && etat !== 'queue') throw erreur('E-XML-02', 'Une partie du classeur est incomplète (' + chemin + ').');
      return apresBloc ? apresBloc() : undefined;
    });
    if (surFin) surFin({ tete, queue, racineOuverte, prefixe });
  }

  // ---------- Ouverture ----------
  async function lireDoc(zip, chemin) {
    const f = zip.file(chemin);
    return f ? X().lireXml(await f.async('string'), chemin) : null;
  }
  async function relations(zip, chemin) {
    const dossier = chemin.split('/').slice(0, -1).join('/');
    const doc = await lireDoc(zip, (dossier ? dossier + '/' : '') + '_rels/' + chemin.split('/').pop() + '.rels');
    if (!doc) return [];
    return X().enfants(doc.documentElement, 'Relationship').map((r) => ({ id: r.getAttribute('Id'), type: r.getAttribute('Type') || '', cible: r.getAttribute('Target') || '' }));
  }

  async function ouvrir(octets, nomFichier) {
    if (!octets || !octets.length) throw erreur('E-FICHIER-01', 'Le fichier est vide.');
    if (octets.length > LIMITES.tailleOctets) throw erreur('E-FICHIER-02', 'Le fichier dépasse ' + Math.round(LIMITES.tailleOctets / 1048576) + ' Mo : utilisez le script PowerShell ou Excel pour celui-ci.');
    if (octets[0] === 0xD0 && octets[1] === 0xCF) throw erreur('E-FICHIER-03', 'Ce fichier est au très ancien format .xls, ou protégé par un mot de passe. Ouvrez-le dans Excel, enregistrez-le au format .xlsx (sans mot de passe), puis recommencez.');
    if (!(octets[0] === 0x50 && octets[1] === 0x4B)) throw erreur('E-FICHIER-04', 'Ce fichier n’est pas un classeur Excel (.xlsx ou .xlsm) : « ' + nomFichier + ' ».');
    let zip;
    try { zip = await racine.JSZip.loadAsync(octets); } catch (e) { throw erreur('E-FICHIER-05', 'L’archive du classeur est illisible ou abîmée.'); }
    const noms = Object.keys(zip.files);
    if (noms.length > LIMITES.nbEntreesArchive) throw erreur('E-FICHIER-06', 'Le classeur contient un nombre anormal de parties : il n’a pas été ouvert.');
    let total = 0;
    for (const n of noms) { const d = zip.files[n]._data; if (d && d.uncompressedSize) total += d.uncompressedSize; }
    if (total > LIMITES.tailleDecompresseeOctets) throw erreur('E-FICHIER-07', 'Le classeur est anormalement volumineux une fois décompressé : il n’a pas été ouvert.');

    let chemin = 'xl/workbook.xml';
    const rr = await lireDoc(zip, '_rels/.rels');
    if (rr) {
      const r = X().enfants(rr.documentElement, 'Relationship').find((e) => /officeDocument$/.test(e.getAttribute('Type') || ''));
      if (r) chemin = r.getAttribute('Target').replace(/^\//, '');
    }
    const doc = await lireDoc(zip, chemin);
    if (!doc) throw erreur('E-FICHIER-09', 'Le classeur ne contient pas de partie « workbook » : fichier incomplet ou abîmé.');
    const rels = await relations(zip, chemin);
    const resoudre = (cible) => DX.lecture.resoudreChemin(chemin, cible);
    const trouver = (motif) => { const r = rels.find((x) => motif.test(x.type)); return r && zip.file(resoudre(r.cible)) ? resoudre(r.cible) : null; };
    const feuilles = [];
    for (const s of X().enfants(X().premier(doc.documentElement, 'sheets'), 'sheet')) {
      const rel = rels.find((x) => x.id === DX.lecture.attrLocal(s, 'id'));
      if (!rel || !/\/worksheet$/.test(rel.type) || !zip.file(resoudre(rel.cible))) continue;
      feuilles.push({ nom: s.getAttribute('name'), chemin: resoudre(rel.cible), masquee: (s.getAttribute('state') || 'visible') !== 'visible' });
    }
    if (!feuilles.length) throw erreur('E-FICHIER-10', 'Aucune feuille de données dans ce classeur.');
    const wbPr = X().premier(doc.documentElement, 'workbookPr');
    return {
      nomFichier, zip, feuilles,
      date1904: !!wbPr && /^(1|true)$/.test(wbPr.getAttribute('date1904') || ''),
      cheminStyles: trouver(/\/styles$/), cheminTheme: trouver(/\/theme$/), cheminChaines: trouver(/\/sharedStrings$/),
      aMacros: noms.some((n) => /vbaProject\.bin$/i.test(n)),
      chaines: null,
    };
  }

  /** Texte et contenu XML d'un « si » ou d'un « is » (le texte enrichi est gardé, les annotations phonétiques non). */
  function lireChaine(si) {
    let texte = ''; let xml = '';
    for (let n = si.firstChild; n; n = n.nextSibling) {
      if (n.nodeType !== 1) continue;
      if (local(n) === 't') { texte += n.textContent; xml += '<t xml:space="preserve">' + echapper(n.textContent) + '</t>'; }
      else if (local(n) === 'r') {
        xml += '<r>';
        for (let m = n.firstChild; m; m = m.nextSibling) {
          if (m.nodeType !== 1) continue;
          if (local(m) === 't') { texte += m.textContent; xml += '<t xml:space="preserve">' + echapper(m.textContent) + '</t>'; }
          else xml += serialiser(m);
        }
        xml += '</r>';
      }
    }
    return { texte, xml };
  }

  async function chargerChaines(classeur) {
    if (classeur.chaines) return;
    const liste = [];
    if (classeur.cheminChaines) await parcourir(classeur.zip.file(classeur.cheminChaines), classeur.cheminChaines, 'sst', 'si', (si) => liste.push(lireChaine(si)));
    classeur.chaines = liste;
  }

  // ---------- Cellules ----------
  /** { type: 'n'|'t'|'b'|'e'|'d'|null, valeur, xml } ; type null = cellule sans contenu. */
  function lireCellule(c, chaines, compte) {
    const t = c.getAttribute('t') || 'n';
    let v = null; let is = null; let formule = false;
    for (let n = c.firstChild; n; n = n.nextSibling) {
      if (n.nodeType !== 1) continue;
      const nom = local(n);
      if (nom === 'v') v = n.textContent; else if (nom === 'is') is = n; else if (nom === 'f') formule = true;
    }
    // Sans résultat : ni valeur, ni valeur vide de type texte (une formule qui rend "" est, elle, normale).
    const sans = formule && !is && (v === null || (v === '' && t !== 'str'));
    if (compte && formule) { compte.formules += 1; if (sans) compte.formulesSansResultat += 1; }
    let res = { type: null, valeur: '', xml: '', formule, sansResultat: sans };
    if (t === 's') {
      if (v !== null) {
        const ch = chaines[parseInt(v, 10)];
        if (!ch) { if (compte) compte.textesPerdus += 1; } else if (ch.texte !== '') res = { type: 't', valeur: ch.texte, xml: ch.xml, formule, sansResultat: false };
      }
    } else if (t === 'inlineStr') {
      if (is) { const ch = lireChaine(is); if (ch.texte !== '') res = { type: 't', valeur: ch.texte, xml: ch.xml, formule, sansResultat: false }; }
    } else if (t === 'str') {
      if (v !== null && v !== '') res = { type: 't', valeur: v, xml: '<t xml:space="preserve">' + echapper(v) + '</t>', formule, sansResultat: false };
    } else if (v !== null && v !== '') {
      res = { type: t === 'b' ? 'b' : t === 'e' ? 'e' : t === 'd' ? 'd' : 'n', valeur: v, xml: '', formule, sansResultat: false };
    }
    return res;
  }

  function ecrireCellule(ref, style, lu) {
    const debut = '<c r="' + ref + '"' + (style ? ' s="' + style + '"' : '');
    if (lu.type === null) return style ? debut + '/>' : '';
    if (lu.type === 't') return debut + ' t="inlineStr"><is>' + lu.xml + '</is></c>';
    return debut + (lu.type === 'n' ? '' : ' t="' + lu.type + '"') + '><v>' + echapper(lu.valeur) + '</v></c>';
  }

  /** Lit une ligne : numéro, cellules, « a-t-elle un contenu ? ». */
  function lireLigne(el, precedent, chaines, compte) {
    const numero = parseInt(el.getAttribute('r') || String(precedent + 1), 10);
    const cellules = []; let colPrec = 0; let contenu = false;
    for (let c = el.firstChild; c; c = c.nextSibling) {
      if (c.nodeType !== 1 || local(c) !== 'c') continue;
      const pos = X().analyserRef(c.getAttribute('r'));
      const col = pos ? pos.col : colPrec + 1;
      colPrec = col;
      const lu = lireCellule(c, chaines, compte);
      const style = parseInt(c.getAttribute('s') || '0', 10) || 0;
      if (lu.type !== null || lu.sansResultat) contenu = true;
      cellules.push({ col, style, lu });
    }
    return { numero, cellules, contenu };
  }

  // ---------- Empreinte : prouve que les valeurs des parties sont celles de la source, dans le même ordre ----------
  function nouvelleEmpreinte() { return { lignes: 0, cellules: 0, h: 0x811c9dc5 }; }
  function ajouterEmpreinte(e, ligne) {
    let h = e.h;
    const manger = (t) => { for (let i = 0; i < t.length; i++) h = Math.imul(h ^ t.charCodeAt(i), 0x01000193) >>> 0; };
    for (const c of ligne.cellules) {
      if (c.lu.type === null) continue;
      e.cellules += 1;
      manger(c.col + ':' + c.lu.type + ':' + c.lu.valeur.length + ':' + c.lu.valeur);
    }
    manger('\n');
    e.h = h; e.lignes += 1;
  }

  // ---------- 1re lecture ----------
  async function examiner(classeur, index, progres) {
    const feuille = classeur.feuilles[index];
    if (progres) progres('lecture des textes');
    await chargerChaines(classeur);
    const examen = {
      index, nom: feuille.nom, lignes: [], apercu: [], colonneMax: 0, formules: 0, formulesSansResultat: 0, textesPerdus: 0,
      lignesMasquees: 0, colonnesMasquees: 0, totaux: [], entetes: '', fusions: [], ignores: [], titres: {},
    };
    let precedent = 0; let derniereAnnonce = 0;
    await parcourir(classeur.zip.file(feuille.chemin), feuille.chemin, 'sheetData', 'row', (el) => {
      const l = lireLigne(el, precedent, classeur.chaines, examen);
      if (l.numero <= precedent) throw erreur('E-DECOUPE-01', 'Les lignes de la feuille sont dans le désordre : passez d’abord ce fichier par l’onglet Diagnostic.');
      precedent = l.numero;
      if (/^(1|true)$/.test(el.getAttribute('hidden') || '') && l.contenu) examen.lignesMasquees += 1;
      if (!l.contenu) return;
      examen.lignes.push(l.numero);
      if (l.numero <= LIMITES.maxLignesEntete) examen.titres[l.numero] = l.cellules.filter((c) => c.lu.type === 't' || c.lu.type === 'n').map((c) => ({ col: c.col, texte: String(c.lu.valeur).replace(/\s+/g, ' ').trim().slice(0, 60) }));
      const textes = l.cellules.filter((c) => c.lu.type === 't');
      for (const c of l.cellules) if (c.lu.type !== null && c.col > examen.colonneMax) examen.colonneMax = c.col;
      if (textes.length && MOT_TOTAL.test(textes[0].lu.valeur)) examen.totaux.push(l.numero);
      if (examen.apercu.length < 40) {
        const remplies = l.cellules.filter((c) => c.lu.type !== null || c.lu.formule);
        examen.apercu.push({ numero: l.numero, remplies: remplies.length, textes: textes.length, valeurs: textes.slice(0, 8).map((c) => c.lu.valeur) });
      }
      if (progres && examen.lignes.length - derniereAnnonce >= 5000) { derniereAnnonce = examen.lignes.length; progres(examen.lignes.length.toLocaleString('fr-FR') + ' lignes lues'); }
    }, ({ tete, queue, racineOuverte, prefixe }) => {
      const t = X().lireXml(tete + '</' + prefixe + 'worksheet>', feuille.chemin).documentElement;
      for (const nom of ['sheetFormatPr', 'cols']) { const e = X().premier(t, nom); if (e) examen.entetes += serialiser(e); }
      for (const col of X().enfants(X().premier(t, 'cols'), 'col')) if (/^(1|true)$/.test(col.getAttribute('hidden') || '')) examen.colonnesMasquees += 1;
      const q = X().lireXml(racineOuverte + queue, feuille.chemin).documentElement;
      for (const m of X().enfants(X().premier(q, 'mergeCells'), 'mergeCell')) {
        const [a, b] = (m.getAttribute('ref') || '').split(':'); const p1 = X().analyserRef(a); const p2 = X().analyserRef(b || a);
        if (p1 && p2) examen.fusions.push({ ref: m.getAttribute('ref'), r1: p1.row, r2: p2.row });
      }
      const noms = { conditionalFormatting: 'la mise en forme conditionnelle', dataValidations: 'les listes déroulantes (validation des données)', hyperlinks: 'les liens', drawing: 'les images et graphiques', legacyDrawing: 'les commentaires', tableParts: 'les tableaux Excel (les données restent, sans le style de tableau)', autoFilter: 'le filtre' };
      for (const [nom, libelle] of Object.entries(noms)) if (X().premier(q, nom)) examen.ignores.push(libelle);
    });
    return examen;
  }

  /** Même idée que le diagnostic : la première ligne assez large et surtout textuelle. 0 = pas de ligne de titres. */
  function detecterEntete(examen) {
    const a = examen.apercu;
    if (!a.length) return 0;
    const large = Math.max(...a.map((l) => l.remplies));
    const l = a.find((x) => x.remplies >= Math.max(large >= 2 ? 2 : 1, Math.ceil(0.6 * large)) && x.textes / x.remplies >= 0.6);
    return l && l.numero <= LIMITES.maxLignesEntete ? l.numero : 0;
  }

  function verifierReglages(entete, taille) {
    if (!Number.isInteger(entete) || entete < 0 || entete > LIMITES.maxLignesEntete) throw erreur('E-DECOUPE-02', 'La ligne des titres doit être un nombre entier entre 0 et ' + LIMITES.maxLignesEntete + '.');
    if (!Number.isInteger(taille) || taille < 1 || taille > LIMITES.maxLignesParPartie) throw erreur('E-DECOUPE-03', 'Le nombre de lignes par fichier doit être un nombre entier entre 1 et ' + LIMITES.maxLignesParPartie.toLocaleString('fr-FR') + '.');
  }

  function planifier(examen, entete, taille) {
    verifierReglages(entete, taille);
    const nbLignes = examen.lignes.reduce((n, r) => n + (r > entete ? 1 : 0), 0);
    const derniere = examen.lignes.length ? examen.lignes[examen.lignes.length - 1] : 0;
    return { nbLignes, nbParties: Math.ceil(nbLignes / taille), lignesVides: Math.max(0, derniere - entete - nbLignes), fusionsPerdues: examen.fusions.filter((m) => m.r2 > entete).length, totaux: examen.totaux.filter((r) => r > entete).length };
  }

  // ---------- Écriture d'une partie : un classeur neuf, sans rien des autres lignes ----------
  const XML = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n';
  async function fabriquerPartie(classeur, examen, entete, blocs) {
    const zip = new racine.JSZip();
    const type = (p, t) => '<Override PartName="/' + p + '" ContentType="application/vnd.openxmlformats-officedocument.' + t + '+xml"/>';
    const rel = (id, t, cible) => '<Relationship Id="' + id + '" Type="' + NS_REL + '/' + t + '" Target="' + cible + '"/>';
    const relations_ = (contenu) => XML + '<Relationships xmlns="' + X().NS_PKG_REL + '">' + contenu + '</Relationships>';
    let types = type('xl/workbook.xml', 'spreadsheetml.sheet.main') + type('xl/worksheets/sheet1.xml', 'spreadsheetml.worksheet');
    let rels = rel('rId1', 'worksheet', 'worksheets/sheet1.xml');
    if (classeur.cheminStyles) { zip.file('xl/styles.xml', await classeur.zip.file(classeur.cheminStyles).async('uint8array')); types += type('xl/styles.xml', 'spreadsheetml.styles'); rels += rel('rId2', 'styles', 'styles.xml'); }
    if (classeur.cheminTheme) { zip.file('xl/theme/theme1.xml', await classeur.zip.file(classeur.cheminTheme).async('uint8array')); types += type('xl/theme/theme1.xml', 'theme'); rels += rel('rId3', 'theme', 'theme/theme1.xml'); }
    zip.file('[Content_Types].xml', XML + '<Types xmlns="' + X().NS_CT + '"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>' + types + '</Types>');
    zip.file('_rels/.rels', relations_(rel('rId1', 'officeDocument', 'xl/workbook.xml')));
    zip.file('xl/_rels/workbook.xml.rels', relations_(rels));
    zip.file('xl/workbook.xml', XML + '<workbook xmlns="' + X().NS_MAIN + '" xmlns:r="' + NS_REL + '">' + (classeur.date1904 ? '<workbookPr date1904="1"/>' : '') + '<sheets><sheet name="' + echapper(examen.nom) + '" sheetId="1" r:id="rId1"/></sheets></workbook>');
    const fusions = examen.fusions.filter((m) => m.r2 <= entete);
    const encodeur = new TextEncoder();
    const morceaux = [encodeur.encode(XML + '<worksheet xmlns="' + X().NS_MAIN + '">' + examen.entetes + '<sheetData>')].concat(blocs);
    morceaux.push(encodeur.encode('</sheetData>' + (fusions.length ? '<mergeCells count="' + fusions.length + '">' + fusions.map((m) => '<mergeCell ref="' + m.ref + '"/>').join('') + '</mergeCells>' : '') + '</worksheet>'));
    const feuille = new Uint8Array(morceaux.reduce((n, m) => n + m.length, 0));
    let p = 0; for (const m of morceaux) { feuille.set(m, p); p += m.length; }
    zip.file('xl/worksheets/sheet1.xml', feuille);
    return zip.generateAsync({ type: 'uint8array', compression: 'DEFLATE', compressionOptions: { level: 6 } });
  }

  function ecrireLigne(el, numero, cellules) {
    let attrs = '';
    for (const a of ['s', 'customFormat', 'ht', 'customHeight']) if (el.getAttribute(a) !== null) attrs += ' ' + a + '="' + echapper(el.getAttribute(a)) + '"';
    let s = '<row r="' + numero + '"' + attrs + '>';
    for (const c of cellules) s += ecrireCellule(X().refDe(numero, c.col), c.style, c.lu);
    return s + '</row>';
  }

  function nomDeBase(nom) {
    return String(nom).replace(/\.[^.]+$/, '').replace(/[^\p{L}\p{N} ._-]/gu, '_').replace(/\s+/g, ' ').slice(0, 100);
  }

  // ---------- 2e lecture : la découpe ----------
  async function decouper(classeur, examen, reglages, progres) {
    const { entete, taille } = reglages;
    const plan = planifier(examen, entete, taille);
    if (!plan.nbLignes) throw erreur('E-DECOUPE-04', 'Aucune ligne de données sous la ligne des titres : rien à découper.');
    if (plan.nbParties > LIMITES.maxParties) throw erreur('E-DECOUPE-05', 'Ce réglage produirait ' + plan.nbParties + ' fichiers (maximum : ' + LIMITES.maxParties + '). Augmentez le nombre de lignes par fichier.');
    await chargerChaines(classeur);
    const feuille = classeur.feuilles[examen.index];
    const encodeur = new TextEncoder();
    const largeur = Math.max(2, String(plan.nbParties).length);
    const base = nomDeBase(classeur.nomFichier);
    const titres = []; const parties = []; const source = nouvelleEmpreinte();
    let courante = null; const pretes = [];
    const ouvrirPartie = () => ({ texte: titres.join(''), blocs: [], n: 0, de: 0, a: 0, enAttente: 0 });
    const vider = (p) => { if (p.texte) { p.blocs.push(encodeur.encode(p.texte)); p.texte = ''; p.enAttente = 0; } };
    let precedent = 0; let traitees = 0;

    // Les parties pleines sont mises en file, puis compressées entre deux morceaux lus : la mémoire reste bornée.
    const compresser = async () => {
      while (pretes.length) {
        const p = pretes.shift();
        const numero = String(parties.length + 1).padStart(largeur, '0');
        if (progres) progres('écriture du fichier ' + (parties.length + 1) + ' sur ' + plan.nbParties);
        parties.push({ nom: base + '_partie' + numero + '.xlsx', octets: await fabriquerPartie(classeur, examen, entete, p.blocs), lignes: p.n, de: p.de, a: p.a });
      }
    };

    await parcourir(classeur.zip.file(feuille.chemin), feuille.chemin, 'sheetData', 'row', (el) => {
      const l = lireLigne(el, precedent, classeur.chaines, null);
      precedent = l.numero;
      if (l.numero <= entete) { titres.push(ecrireLigne(el, l.numero, l.cellules)); return; }
      if (!l.contenu) return;
      if (!courante) courante = ouvrirPartie();
      courante.n += 1; traitees += 1;
      if (!courante.de) courante.de = l.numero;
      courante.a = l.numero;
      ajouterEmpreinte(source, l);
      courante.texte += ecrireLigne(el, entete + courante.n, l.cellules);
      courante.enAttente += 1;
      if (courante.enAttente >= 2000) vider(courante);
      if (courante.n === taille) { vider(courante); pretes.push(courante); courante = null; }
      if (progres && traitees % 5000 === 0) progres(Math.round(100 * traitees / plan.nbLignes) + ' % des lignes');
    }, null, compresser);
    if (courante) { vider(courante); pretes.push(courante); }
    await compresser();
    return { parties, source, plan };
  }

  /** Relit les fichiers produits (et non ce qui est en mémoire) et recalcule l'empreinte. */
  async function verifier(parties, entete, progres) {
    const lu = nouvelleEmpreinte();
    for (let i = 0; i < parties.length; i++) {
      if (progres) progres('contrôle du fichier ' + (i + 1) + ' sur ' + parties.length);
      const zip = await racine.JSZip.loadAsync(parties[i].octets);
      let precedent = 0; let n = 0;
      await parcourir(zip.file('xl/worksheets/sheet1.xml'), parties[i].nom, 'sheetData', 'row', (el) => {
        const l = lireLigne(el, precedent, [], null);
        precedent = l.numero;
        if (l.numero > entete) { ajouterEmpreinte(lu, l); n += 1; }
      });
      if (n !== parties[i].lignes) throw erreur('E-DECOUPE-06', 'Contrôle en échec sur « ' + parties[i].nom + ' » : ' + n + ' lignes relues au lieu de ' + parties[i].lignes + '. Ne diffusez pas ces fichiers.');
      await X().cede();
    }
    return lu;
  }

  function memeEmpreinte(a, b) { return a.lignes === b.lignes && a.cellules === b.cellules && a.h === b.h; }

  async function assembler(parties) {
    const zip = new racine.JSZip();
    for (const p of parties) zip.file(p.nom, p.octets);
    return zip.generateAsync({ type: 'uint8array', compression: 'STORE' });
  }

  // ---------- Découpe par valeur d'une colonne ou par mois ----------
  const MOIS_NOMS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'];
  const SANS_VALEUR = '';
  const DATE_ILLISIBLE = '?';

  /** Colonnes proposées au choix, nommées d'après la ligne des titres. */
  function colonnes(examen, entete) {
    const titres = new Map((examen.titres[entete] || []).map((c) => [c.col, c.texte]));
    const liste = [];
    for (let col = 1; col <= examen.colonneMax; col++) liste.push({ col, nom: titres.get(col) || '', lettre: X().indexVersCol(col) });
    return liste;
  }

  /** Quels styles affichent une date : seul moyen de distinguer un numéro d'un jour. */
  async function chargerDates(classeur) {
    if (classeur.dates) return;
    const doc = classeur.cheminStyles ? await lireDoc(classeur.zip, classeur.cheminStyles) : null;
    const dates = [];
    if (doc) {
      const codes = new Map();
      for (const nf of X().enfants(X().premier(doc.documentElement, 'numFmts'), 'numFmt')) codes.set(Number(nf.getAttribute('numFmtId')), nf.getAttribute('formatCode'));
      for (const xf of X().enfants(X().premier(doc.documentElement, 'cellXfs'), 'xf')) {
        const id = Number(xf.getAttribute('numFmtId') || 0);
        dates.push(codes.has(id) ? DX.valeurs.codeFormatEstDate(codes.get(id)) : DX.valeurs.estIdDatePredefini(id));
      }
    }
    classeur.dates = dates;
  }

  /** RG-D12 : mois d'une cellule. Une date en texte est lue jour/mois/année. Retourne { cle: 'AAAA-MM', texte, ambigu }. */
  function moisDe(classeur, cellule) {
    const lu = cellule.lu;
    if (lu.type === 'n' && classeur.dates[cellule.style]) {
      const serie = Number(lu.valeur);
      const jour = serie >= 61 ? DX.valeurs.dateDepuisSerie(serie, classeur.date1904) : '';
      return jour ? { cle: jour.slice(6) + '-' + jour.slice(3, 5) } : { cle: DATE_ILLISIBLE };
    }
    if (lu.type === 'd') { const m = /^(\d{4})-(\d{2})/.exec(lu.valeur); return { cle: m ? m[1] + '-' + m[2] : DATE_ILLISIBLE }; }
    if (lu.type === 't') {
      const d = DX.valeurs.lireDateTexte(lu.valeur);
      if (d && DX.valeurs.serieDepuisDate(d.aa, d.p2, d.p1, false) !== null) return { cle: d.aa + '-' + String(d.p2).padStart(2, '0'), texte: true, ambigu: d.ambigu };
    }
    return { cle: DATE_ILLISIBLE };
  }

  /** La valeur qui décide du fichier d'arrivée d'une ligne. */
  function valeurDe(classeur, ligne, col, mode) {
    const cellule = ligne.cellules.find((c) => c.col === col);
    if (!cellule || cellule.lu.type === null || !String(cellule.lu.valeur).trim()) return { brut: SANS_VALEUR, sansResultat: !!cellule && cellule.lu.sansResultat };
    if (mode === 'mois') { const m = moisDe(classeur, cellule); return { brut: m.cle, texte: m.texte, ambigu: m.ambigu }; }
    const lu = cellule.lu;
    if (lu.type === 'n' && classeur.dates[cellule.style] && Number(lu.valeur) >= 61) return { brut: DX.valeurs.dateDepuisSerie(Number(lu.valeur), classeur.date1904) };
    if (lu.type === 'b') return { brut: lu.valeur === '1' ? 'VRAI' : 'FAUX' };
    return { brut: String(lu.valeur) };
  }

  /** RG-D11 : même valeur aux majuscules, accents, espaces, apostrophes et traits d'union près. */
  function cleProche(texte) {
    const s = String(texte).replace(/[\s\u200b\ufeff]+/g, ' ').trim();
    if (!/\p{L}/u.test(s)) return s;
    return s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLocaleLowerCase('fr').replace(/œ/g, 'oe').replace(/æ/g, 'ae')
      .replace(/[\u2019\u2018´`]/g, "'").replace(/\s*[-\u2010-\u2015]\s*/g, ' ').replace(/ +/g, ' ').trim();
  }

  /** Lit la colonne choisie : chaque écriture rencontrée et son nombre de lignes. */
  async function lireColonne(classeur, examen, reglages, progres) {
    const { entete, col, mode } = reglages;
    verifierReglages(entete, 1);
    await chargerChaines(classeur);
    await chargerDates(classeur);
    const feuille = classeur.feuilles[examen.index];
    const lecture = { entete, col, mode, valeurs: new Map(), lignes: 0, sansResultat: 0, datesTexte: 0, datesAmbigues: 0 };
    let precedent = 0;
    await parcourir(classeur.zip.file(feuille.chemin), feuille.chemin, 'sheetData', 'row', (el) => {
      const l = lireLigne(el, precedent, classeur.chaines, null);
      precedent = l.numero;
      if (l.numero <= entete || !l.contenu) return;
      const v = valeurDe(classeur, l, col, mode);
      lecture.lignes += 1;
      if (v.sansResultat) lecture.sansResultat += 1;
      if (v.texte) lecture.datesTexte += 1;
      if (v.ambigu) lecture.datesAmbigues += 1;
      lecture.valeurs.set(v.brut, (lecture.valeurs.get(v.brut) || 0) + 1);
      if (progres && lecture.lignes % 5000 === 0) progres(lecture.lignes.toLocaleString('fr-FR') + ' lignes lues');
    });
    return lecture;
  }

  /** RG-D11 : un groupe = un fichier. « separes » : les rapprochements refusés par la personne. */
  function grouper(lecture, separes) {
    const groupes = new Map();
    for (const [brut, n] of lecture.valeurs) {
      let cle = brut;
      if (lecture.mode !== 'mois' && brut !== SANS_VALEUR) {
        const proche = cleProche(brut);
        if (!proche) cle = SANS_VALEUR;
        else cle = separes && separes.has(proche) ? '=' + brut.replace(/\s+/g, ' ').trim() : '~' + proche;
      }
      let g = groupes.get(cle);
      if (!g) { g = { cle, lignes: 0, ecritures: [] }; groupes.set(cle, g); }
      g.lignes += n;
      g.ecritures.push({ brut, n });
    }
    const liste = [...groupes.values()];
    for (const g of liste) {
      g.ecritures.sort((a, b) => b.n - a.n);
      const brut = g.ecritures[0].brut;
      g.vide = g.cle === SANS_VALEUR;
      g.illisible = lecture.mode === 'mois' && g.cle === DATE_ILLISIBLE;
      if (g.vide) g.etiquette = 'sans valeur';
      else if (g.illisible) g.etiquette = 'date illisible';
      else if (lecture.mode === 'mois') g.etiquette = MOIS_NOMS[Number(brut.slice(5)) - 1] + ' ' + brut.slice(0, 4);
      else g.etiquette = brut.replace(/\s+/g, ' ').trim();
      // Un rapprochement n'est à vérifier que si les écritures diffèrent autrement que par des espaces.
      g.reunit = lecture.mode !== 'mois' && new Set(g.ecritures.map((e) => e.brut.replace(/\s+/g, ' ').trim())).size > 1;
      g.rang = (g.vide ? 2 : g.illisible ? 1 : 0);
    }
    liste.sort((a, b) => a.rang - b.rang || (lecture.mode === 'mois' ? a.cle.localeCompare(b.cle) : a.etiquette.localeCompare(b.etiquette, 'fr', { numeric: true })));
    return liste;
  }

  /** Noms de fichiers sûrs et distincts, même pour un système qui ne distingue pas les majuscules. */
  function nommerGroupes(base, groupes, mode) {
    const pris = new Set();
    return groupes.map((g) => {
      const coeur = mode === 'mois' && !g.vide && !g.illisible ? g.cle
        : g.etiquette.replace(/[/\\]/g, '-').replace(/[^\p{L}\p{N} ._-]/gu, '_').replace(/\s+/g, ' ').trim().slice(0, 60).replace(/[. ]+$/, '') || 'valeur';
      let nom = base + '_' + coeur + '.xlsx';
      for (let i = 2; pris.has(nom.normalize('NFC').toLocaleLowerCase('fr')); i++) nom = base + '_' + coeur + '_' + i + '.xlsx';
      pris.add(nom.normalize('NFC').toLocaleLowerCase('fr'));
      return nom;
    });
  }

  function rangDesValeurs(groupes) {
    const rang = new Map();
    groupes.forEach((g, i) => g.ecritures.forEach((e) => rang.set(e.brut, i)));
    return rang;
  }

  /** RG-D13 : les fichiers sont fabriqués par lots, en relisant la source, pour borner la mémoire. */
  async function decouperParGroupe(classeur, examen, lecture, groupes, progres) {
    const { entete, col, mode } = lecture;
    if (!lecture.lignes) throw erreur('E-DECOUPE-04', 'Aucune ligne de données sous la ligne des titres : rien à découper.');
    if (groupes.length > LIMITES.maxParties) throw erreur('E-DECOUPE-05', 'Ce réglage produirait ' + groupes.length + ' fichiers (maximum : ' + LIMITES.maxParties + '). Choisissez une autre colonne ou un autre mode de découpe.');
    await chargerChaines(classeur);
    await chargerDates(classeur);
    const feuille = classeur.feuilles[examen.index];
    const encodeur = new TextEncoder();
    const noms = nommerGroupes(nomDeBase(classeur.nomFichier), groupes, mode);
    const rang = rangDesValeurs(groupes);
    const lots = []; let poids = LIMITES.lignesParLot;
    groupes.forEach((g, i) => { if (poids + g.lignes > LIMITES.lignesParLot) { lots.push([]); poids = 0; } lots[lots.length - 1].push(i); poids += g.lignes; });
    const parties = new Array(groupes.length); const source = nouvelleEmpreinte();
    for (let n = 0; n < lots.length; n++) {
      const titres = []; let precedent = 0;
      const tampons = new Map(lots[n].map((i) => [i, { texte: [], blocs: [], n: 0, empreinte: nouvelleEmpreinte() }]));
      await parcourir(classeur.zip.file(feuille.chemin), feuille.chemin, 'sheetData', 'row', (el) => {
        const l = lireLigne(el, precedent, classeur.chaines, null);
        precedent = l.numero;
        if (l.numero <= entete) { titres.push(ecrireLigne(el, l.numero, l.cellules)); return; }
        if (!l.contenu) return;
        const i = rang.get(valeurDe(classeur, l, col, mode).brut);
        if (i === undefined) throw erreur('E-DECOUPE-07', 'Une valeur de la colonne n’a pas été prévue : relancez la lecture de la colonne.');
        const t = tampons.get(i);
        if (!t) return;
        t.n += 1;
        ajouterEmpreinte(t.empreinte, l);
        ajouterEmpreinte(source, l);
        t.texte.push(ecrireLigne(el, entete + t.n, l.cellules));
        if (t.texte.length >= 500) { t.blocs.push(encodeur.encode(t.texte.join(''))); t.texte = []; }
        if (progres && source.lignes % 5000 === 0) progres(Math.round(100 * source.lignes / lecture.lignes) + ' % des lignes');
      });
      const tete = encodeur.encode(titres.join(''));
      for (const i of lots[n]) {
        const t = tampons.get(i);
        if (t.n !== groupes[i].lignes) throw erreur('E-DECOUPE-06', 'Contrôle en échec : ' + t.n + ' lignes réparties au lieu de ' + groupes[i].lignes + ' pour « ' + groupes[i].etiquette + ' ». Aucun fichier n’est proposé.');
        if (t.texte.length) t.blocs.push(encodeur.encode(t.texte.join('')));
        if (progres) progres('écriture du fichier ' + (i + 1) + ' sur ' + groupes.length);
        parties[i] = { nom: noms[i], octets: await fabriquerPartie(classeur, examen, entete, [tete].concat(t.blocs)), lignes: t.n, etiquette: groupes[i].etiquette, empreinte: t.empreinte };
        tampons.delete(i);
        await X().cede();
      }
    }
    return { parties, source };
  }

  /** RG-D14 : relit chaque fichier produit : mêmes valeurs que la source, et aucune ligne d'un autre groupe. */
  async function verifierGroupes(classeur, lecture, groupes, parties, progres) {
    const { entete, col, mode } = lecture;
    const rang = rangDesValeurs(groupes);
    const total = { lignes: 0, cellules: 0 };
    for (let i = 0; i < parties.length; i++) {
      if (progres) progres('contrôle du fichier ' + (i + 1) + ' sur ' + parties.length);
      const zip = await racine.JSZip.loadAsync(parties[i].octets);
      const relu = nouvelleEmpreinte(); let precedent = 0; let intrus = 0;
      await parcourir(zip.file('xl/worksheets/sheet1.xml'), parties[i].nom, 'sheetData', 'row', (el) => {
        const l = lireLigne(el, precedent, [], null);
        precedent = l.numero;
        if (l.numero <= entete) return;
        ajouterEmpreinte(relu, l);
        if (rang.get(valeurDe(classeur, l, col, mode).brut) !== i) intrus += 1;
      });
      if (intrus || !memeEmpreinte(relu, parties[i].empreinte)) throw erreur('E-DECOUPE-06', 'Contrôle en échec sur « ' + parties[i].nom + ' » : son contenu ne correspond pas aux lignes attendues. Ne diffusez pas ces fichiers.');
      total.lignes += relu.lignes; total.cellules += relu.cellules;
      await X().cede();
    }
    if (total.lignes !== lecture.lignes) throw erreur('E-DECOUPE-06', 'Contrôle en échec : ' + total.lignes + ' lignes dans les fichiers produits au lieu de ' + lecture.lignes + '.');
    return total;
  }

  DX.decoupe = { LIMITES, ouvrir, examiner, detecterEntete, planifier, decouper, verifier, memeEmpreinte, assembler, nomDeBase, colonnes, lireColonne, grouper, cleProche, nommerGroupes, decouperParGroupe, verifierGroupes };
})(typeof globalThis !== 'undefined' ? globalThis : this);
