// SPDX-License-Identifier: EUPL-1.2
/* Corrections automatiques et export.
 * RG-06 : seules les corrections cochées sont appliquées.
 * RG-07 : aucune correction ne fabrique une formule à partir d'un texte. Seules deux corrections « à valider » déplacent des
 * cellules : la répartition d'une colonne unique et la suppression des lignes en double cochées une à une (RG-N07, RG-N08).
 * RG-11 : seules les parties modifiées du fichier sont réécrites ; le reste (mises en forme, graphiques, macros) est recopié à l'identique. */
(function (racine) {
  'use strict';
  const DX = racine.DX || (racine.DX = {});
  const X = () => DX.xml;
  const B = () => DX.base;

  function feuilleNommee(classeur, nom) { return classeur.feuilles.find((f) => f.nom === nom) || null; }
  function marquer(classeur, chemin) { const d = classeur.docs.get(chemin); if (d) d.modifie = true; }

  function viderEnfants(el, noms) {
    for (const e of X().enfants(el)) if (noms.indexOf(e.localName || e.nodeName) >= 0) el.removeChild(e);
  }
  function vider(cel) { cel.el.removeAttribute('t'); viderEnfants(cel.el, ['v', 'is']); }

  function poserNombre(cel, valeur) {
    cel.el.removeAttribute('t'); viderEnfants(cel.el, ['v', 'is']);
    const v = X().creerElement(cel.el, 'v'); v.appendChild(cel.el.ownerDocument.createTextNode(String(valeur)));
    cel.el.appendChild(v);
  }
  function poserTexte(cel, texte) {
    if (texte === '') { vider(cel); return; }
    cel.el.setAttribute('t', 'inlineStr'); viderEnfants(cel.el, ['v', 'is']);
    const is = X().creerElement(cel.el, 'is'); const t = X().creerElement(cel.el, 't');
    t.setAttribute('xml:space', 'preserve'); t.appendChild(cel.el.ownerDocument.createTextNode(texte));
    is.appendChild(t); cel.el.appendChild(is);
  }

  /** Style identique au style de base, mais avec un autre format de nombre (créé une seule fois). */
  function styleAvecFormat(classeur, sBase, numFmtId) {
    const st = classeur.styles;
    if (!st.cache) st.cache = new Map();
    const cle = sBase + '|' + numFmtId;
    if (st.cache.has(cle)) return st.cache.get(cle);
    const modele = st.xfs[sBase] || st.xfs[0];
    if (!modele) return sBase;
    if (modele.numFmtId === numFmtId) { st.cache.set(cle, sBase); return sBase; }
    const clone = modele.el.cloneNode(true);
    clone.setAttribute('numFmtId', String(numFmtId)); clone.setAttribute('applyNumberFormat', '1');
    st.cellXfsEl.appendChild(clone);
    st.xfs.push({ numFmtId, el: clone }); st.nbXfs = st.xfs.length;
    st.cellXfsEl.setAttribute('count', String(st.nbXfs));
    marquer(classeur, classeur.cheminStyles);
    st.cache.set(cle, st.nbXfs - 1);
    return st.nbXfs - 1;
  }

  /** Part d'une cellule dans la somme des nombres (rapprochement chiffré, RG-09). */
  function contribution(classeur, cel) {
    if (cel.formule || cel.genre !== 'nombre') return 0;
    return classeur.infosStyle(cel.s).date ? 0 : cel.valeur;
  }

  /** Relit l'état d'une cellule après modification. */
  function actualiser(classeur, cel) {
    const t = cel.el.getAttribute('t') || 'n';
    const vEl = X().premier(cel.el, 'v'); const brut = vEl ? vEl.textContent : null;
    cel.s = parseInt(cel.el.getAttribute('s') || '0', 10);
    if (t === 'inlineStr') { cel.genre = 'texte'; cel.valeur = DX.lecture.texteChaine(X().premier(cel.el, 'is')); } else if (brut === null) { cel.genre = 'vide'; cel.valeur = null; } else if (t === 'n') { cel.genre = 'nombre'; cel.valeur = Number(brut); }
    cel.estDate = cel.genre === 'nombre' && classeur.infosStyle(cel.s).date;
  }

  function journaliser(ctx, constat, feuille, cel, avant, apres, effet) {
    ctx.journal.push({ feuille: feuille.nom, ref: cel.ref, avant, apres, code: constat.code, type: constat.correction.type, effetSomme: effet || 0, constat: constat.id });
  }

  // ---------- Corrections cellule par cellule ----------
  function appliquerMaj(ctx, constat) {
    const classeur = ctx.classeur;
    const f = feuilleNommee(classeur, constat.feuille);
    if (!f) return;
    for (const item of constat.cellules) {
      const cel = f.cellules.get(item.ref);
      if (!cel || !item.maj || cel.formule) continue;
      const maj = DX.nettoyage.resoudre(item.maj, cel);
      if (!maj) continue;
      if (maj.type !== 'format' && item.brutAvant !== undefined && cel.valeur !== item.brutAvant) continue; // la cellule a déjà changé : on n'y touche pas
      const avant = B().afficherCellule(classeur, cel); const contAvant = contribution(classeur, cel);
      if (maj.type === 'texte') { poserTexte(cel, maj.valeur); } else if (maj.type === 'nombre') {
        poserNombre(cel, maj.valeur);
        if (maj.s !== undefined) cel.el.setAttribute('s', String(maj.s));
        else if (maj.numFmtId !== undefined) cel.el.setAttribute('s', String(styleAvecFormat(classeur, cel.s, maj.numFmtId)));
      } else if (maj.type === 'format') {
        cel.el.setAttribute('s', String(styleAvecFormat(classeur, cel.s, maj.numFmtId)));
      }
      actualiser(classeur, cel);
      journaliser(ctx, constat, f, cel, avant, B().afficherCellule(classeur, cel), contribution(classeur, cel) - contAvant);
      marquer(classeur, f.chemin);
    }
  }

  /** RG-15 : remplace une valeur tapée à la main par la formule de la colonne (correction « à valider »).
   * Un nombre garde sa valeur comme résultat en attente ; Excel recalcule tout à l'ouverture (fullCalcOnLoad). */
  function remplacerParFormule(ctx, constat) {
    const classeur = ctx.classeur; const f = feuilleNommee(classeur, constat.feuille);
    if (!f) return;
    let fait = false;
    for (const item of constat.cellules) {
      const cel = f.cellules.get(item.ref);
      if (!cel || !item.maj || item.maj.type !== 'formule' || cel.formule) continue;
      if (item.brutAvant !== undefined && cel.valeur !== item.brutAvant) continue; // la cellule a déjà changé : on n'y touche pas
      const avant = B().afficherCellule(classeur, cel); const contAvant = contribution(classeur, cel);
      const doc = cel.el.ownerDocument;
      const fEl = X().creerElement(cel.el, 'f');
      fEl.appendChild(doc.createTextNode(item.maj.texte));
      const t = cel.el.getAttribute('t');
      if (t && t !== 'n') { // texte ou autre : plus de valeur à garder, le résultat viendra du calcul
        for (const nom of ['v', 'is']) { const e = X().premier(cel.el, nom); if (e) cel.el.removeChild(e); }
        cel.el.removeAttribute('t');
      }
      cel.el.insertBefore(fEl, cel.el.firstChild); // <f> doit précéder <v>
      cel.formule = { texte: item.maj.texte, type: null, el: fEl, si: null, partagee: false };
      actualiser(classeur, cel);
      journaliser(ctx, constat, f, cel, avant, '=' + item.maj.texte, contribution(classeur, cel) - contAvant);
      marquer(classeur, f.chemin); fait = true;
    }
    if (fait) supprimerCalcChain(ctx);
  }

  // ---------- Structure ----------
  function reconstruireDonnees(ctx, constat) {
    const classeur = ctx.classeur; const f = feuilleNommee(classeur, constat.feuille);
    if (!f || f.dejaReordonnee) return;
    const lignes = new Map();
    let courante = 0;
    for (const lig of X().enfants(f.sheetData, 'row')) {
      courante = parseInt(lig.getAttribute('r') || String(courante + 1), 10);
      if (!lignes.has(courante)) { lignes.set(courante, { el: lig, cellules: new Map() }); }
      let colPrec = 0;
      for (const c of X().enfants(lig, 'c')) {
        const pos = c.getAttribute('r') ? X().analyserRef(c.getAttribute('r')) : { row: courante, col: colPrec + 1 };
        if (!pos) continue;
        colPrec = pos.col;
        if (!lignes.has(pos.row)) { const nouvelle = lig.cloneNode(false); nouvelle.setAttribute('r', String(pos.row)); lignes.set(pos.row, { el: nouvelle, cellules: new Map() }); }
        c.setAttribute('r', X().refDe(pos.row, pos.col));
        lignes.get(pos.row).cellules.set(pos.col, c); // en cas de doublon, la dernière valeur est gardée
      }
    }
    while (f.sheetData.firstChild) f.sheetData.removeChild(f.sheetData.firstChild);
    for (const row of [...lignes.keys()].sort((a, b) => a - b)) {
      const { el, cellules } = lignes.get(row);
      while (el.firstChild) el.removeChild(el.firstChild);
      el.removeAttribute('spans'); el.setAttribute('r', String(row));
      for (const col of [...cellules.keys()].sort((a, b) => a - b)) el.appendChild(cellules.get(col));
      f.sheetData.appendChild(el);
    }
    f.dejaReordonnee = true;
    DX.lecture.relireFeuille(classeur, f);
    marquer(classeur, f.chemin);
    for (const it of constat.cellules) ctx.journal.push({ feuille: f.nom, ref: it.ref, avant: it.avant, apres: 'rangée dans l’ordre', code: constat.code, type: 'ordre-cellules', effetSomme: 0, constat: constat.id });
  }

  function corrigerStyles(ctx, constat) {
    const f = feuilleNommee(ctx.classeur, constat.feuille);
    for (const it of constat.cellules) {
      const cel = f.cellules.get(it.ref);
      if (!cel || cel.s < ctx.classeur.styles.nbXfs) continue;
      cel.el.setAttribute('s', '0'); cel.s = 0;
      journaliser(ctx, constat, f, cel, it.avant, 'mise en forme standard', 0);
    }
    marquer(ctx.classeur, f.chemin);
  }

  function corrigerChaines(ctx, constat) {
    const f = feuilleNommee(ctx.classeur, constat.feuille);
    for (const it of constat.cellules) {
      const cel = f.cellules.get(it.ref);
      if (!cel || cel.genre !== 'ss-invalide') continue;
      vider(cel); cel.genre = 'vide'; cel.valeur = null;
      journaliser(ctx, constat, f, cel, it.avant, '(vide)', 0);
    }
    marquer(ctx.classeur, f.chemin);
  }

  function corrigerIllisibles(ctx, constat) {
    const f = feuilleNommee(ctx.classeur, constat.feuille);
    for (const it of constat.cellules) {
      const cel = f.cellules.get(it.ref);
      if (!cel || cel.genre !== 'invalide') continue;
      const texte = String(cel.valeur);
      poserTexte(cel, texte); actualiser(ctx.classeur, cel);
      journaliser(ctx, constat, f, cel, it.avant, 'texte « ' + texte + ' »', 0);
    }
    marquer(ctx.classeur, f.chemin);
  }

  function corrigerDimension(ctx, constat) {
    const f = feuilleNommee(ctx.classeur, constat.feuille);
    const el = X().premier(f.racine, 'dimension');
    if (!el) return;
    const cels = [...f.cellules.values()];
    let ref = 'A1';
    if (cels.length) {
      const a = X().refDe(X().minDe(cels.map((c) => c.row)), X().minDe(cels.map((c) => c.col)));
      const b = X().refDe(X().maxDe(cels.map((c) => c.row)), X().maxDe(cels.map((c) => c.col)));
      ref = a === b ? a : a + ':' + b;
    }
    const avant = el.getAttribute('ref'); el.setAttribute('ref', ref); f.dimension = ref;
    ctx.journal.push({ feuille: f.nom, ref: avant, avant: 'étendue ' + avant, apres: 'étendue ' + ref, code: constat.code, type: 'dimension', effetSomme: 0, constat: constat.id });
    marquer(ctx.classeur, f.chemin);
  }

  function retirerFusions(ctx, constat) {
    const f = feuilleNommee(ctx.classeur, constat.feuille);
    const parent = X().premier(f.racine, 'mergeCells');
    for (const it of constat.cellules) {
      const m = X().enfants(parent, 'mergeCell').find((e) => e.getAttribute('ref') === it.ref);
      if (m) { parent.removeChild(m); ctx.journal.push({ feuille: f.nom, ref: it.ref, avant: 'fusion ' + it.ref, apres: 'fusion retirée', code: constat.code, type: 'fusion-chevauchante', effetSomme: 0, constat: constat.id }); }
    }
    parent.setAttribute('count', String(X().enfants(parent, 'mergeCell').length));
    marquer(ctx.classeur, f.chemin);
  }

  function texteEntete(cel) {
    return cel && (cel.genre === 'texte' || cel.genre === 'nombre') ? String(cel.valeur) : '';
  }

  /** Aligne les noms de colonnes d'un tableau Excel sur les cellules d'en-tête (RG-08 : sinon Excel supprime le tableau). */
  function synchroniserTable(ctx, constat, f, table, seulementSiTouche) {
    const [a] = table.ref.split(':'); const p = X().analyserRef(a);
    if (!p) return;
    const touche = ctx.journal.some((j) => j.feuille === f.nom && X().analyserRef(j.ref) && X().analyserRef(j.ref).row === p.row);
    if (seulementSiTouche && !touche) return;
    table.colonnes.forEach((col, i) => {
      const ref = X().refDe(p.row, p.col + i);
      const cel = f.cellules.get(ref);
      const nomCol = String(col.nom).replace(/_x([0-9A-Fa-f]{4})_/g, (m, h) => String.fromCharCode(parseInt(h, 16)));
      const texte = texteEntete(cel);
      if (texte === nomCol) return;
      if (texte) { col.el.setAttribute('name', texte); col.nom = texte; ctx.journal.push({ feuille: f.nom, ref, avant: 'nom de colonne « ' + nomCol + ' »', apres: '« ' + texte + ' »', code: constat.code, type: 'tableau-entetes', effetSomme: 0, constat: constat.id }); } else if (cel) { poserTexte(cel, nomCol); actualiser(ctx.classeur, cel); ctx.journal.push({ feuille: f.nom, ref, avant: '(vide)', apres: '« ' + nomCol + ' »', code: constat.code, type: 'tableau-entetes', effetSomme: 0, constat: constat.id }); marquer(ctx.classeur, f.chemin); }
    });
    marquer(ctx.classeur, table.chemin);
  }

  function corrigerTableaux(ctx, constat) {
    const f = feuilleNommee(ctx.classeur, constat.feuille);
    const t = f.tables.find((x) => x.chemin === constat.correction.donnees.tableau);
    if (t) synchroniserTable(ctx, constat, f, t, false);
  }

  // ---------- Liens et noms ----------
  function supprimerNomsCasses(ctx, constat) {
    const cl = ctx.classeur; const parent = cl.elNomsDefinis;
    for (const it of constat.cellules) {
      if (it.utilise) continue;
      for (const n of cl.nomsDefinis.filter((x) => x.nom === it.nom && /#REF!/.test(x.ref))) {
        if (n.el.parentNode === parent) parent.removeChild(n.el);
        ctx.journal.push({ feuille: '(classeur)', ref: 'Nom « ' + n.nom + ' »', avant: n.ref, apres: 'nom supprimé', code: constat.code, type: 'noms-casses', effetSomme: 0, constat: constat.id });
      }
    }
    if (parent && !X().enfants(parent, 'definedName').length) parent.parentNode.removeChild(parent);
    marquer(cl, cl.cheminClasseur);
  }

  function retirerPartie(classeur, chemin) {
    classeur.supprimees = classeur.supprimees || new Set();
    classeur.supprimees.add(chemin);
    const ct = classeur.docs.get('[Content_Types].xml').doc;
    for (const o of X().enfants(ct.documentElement, 'Override')) if (o.getAttribute('PartName') === '/' + chemin) ct.documentElement.removeChild(o);
    marquer(classeur, '[Content_Types].xml');
  }

  function retirerRelation(classeur, relsMap, rId) {
    const rel = relsMap.get(rId);
    if (rel && rel.el.parentNode) rel.el.parentNode.removeChild(rel.el);
    if (relsMap.doc) classeur.docs.set(relsMap.nomFichier, { doc: relsMap.doc, modifie: true });
  }

  function supprimerCalcChain(ctx) {
    const cl = ctx.classeur;
    const rel = [...cl.relsClasseur.entries()].find(([, r]) => /\/calcChain$/.test(r.type));
    if (rel) {
      retirerPartie(cl, DX.lecture.resoudreChemin(cl.cheminClasseur, rel[1].cible));
      retirerRelation(cl, cl.relsClasseur, rel[0]);
    }
    let calc = X().premier(cl.racineClasseur, 'calcPr');
    if (!calc) { calc = X().creerElement(cl.racineClasseur, 'calcPr'); cl.racineClasseur.appendChild(calc); }
    calc.setAttribute('fullCalcOnLoad', '1'); marquer(cl, cl.cheminClasseur);
  }

  /** Remplace les formules liées à un autre classeur par leur dernière valeur connue, puis supprime la liaison. */
  function rompreLiens(ctx, constat) {
    const cl = ctx.classeur;
    for (const f of cl.feuilles) {
      for (const cel of f.cellules.values()) {
        if (!cel.formule || !/\[\d+\]/.test(cel.formule.texte)) continue;
        const avant = B().afficherCellule(cl, cel);
        cel.el.removeChild(cel.formule.el); cel.formule = null;
        journaliser(ctx, constat, f, cel, avant, B().afficherCellule(cl, cel), contribution(cl, cel));
        marquer(cl, f.chemin);
      }
    }
    const parent = X().premier(cl.racineClasseur, 'externalReferences');
    for (const l of cl.liensExternes) {
      if (l.chemin) {
        const rels = (l.chemin.split('/').slice(0, -1).join('/')) + '/_rels/' + l.chemin.split('/').pop() + '.rels';
        retirerPartie(cl, l.chemin);
        if (cl.zip.file(rels)) { cl.supprimees.add(rels); }
      }
      retirerRelation(cl, cl.relsClasseur, l.rId);
    }
    if (parent && parent.parentNode) parent.parentNode.removeChild(parent);
    supprimerCalcChain(ctx);
    marquer(cl, cl.cheminClasseur);
  }

  function calculAuto(ctx, constat) {
    const calc = X().premier(ctx.classeur.racineClasseur, 'calcPr');
    if (calc) calc.setAttribute('calcMode', 'auto');
    ctx.journal.push({ feuille: '(classeur)', ref: 'Calcul', avant: 'manuel', apres: 'automatique', code: constat.code, type: 'calcul-auto', effetSomme: 0, constat: constat.id });
    marquer(ctx.classeur, ctx.classeur.cheminClasseur);
  }

  function retirerProtection(ctx, constat) {
    const f = feuilleNommee(ctx.classeur, constat.feuille);
    const el = X().premier(f.racine, 'sheetProtection');
    if (!el) return;
    el.parentNode.removeChild(el);
    ctx.journal.push({ feuille: f.nom, ref: 'Feuille', avant: 'protégée', apres: 'protection retirée', code: constat.code, type: 'deprotection', effetSomme: 0, constat: constat.id });
    marquer(ctx.classeur, f.chemin);
  }
  function retirerProtectionClasseur(ctx, constat) {
    const el = X().premier(ctx.classeur.racineClasseur, 'workbookProtection');
    if (!el) return;
    el.parentNode.removeChild(el);
    ctx.journal.push({ feuille: '(classeur)', ref: 'Structure', avant: 'protégée', apres: 'protection retirée', code: constat.code, type: 'deprotection-classeur', effetSomme: 0, constat: constat.id });
    marquer(ctx.classeur, ctx.classeur.cheminClasseur);
  }

  const ORDRE = ['deprotection', 'deprotection-classeur', 'ordre-cellules', 'style-invalide', 'chaine-invalide', 'valeur-illisible', 'convertir', 'texte', 'remplacer-formule', 'tableau-entetes', 'fusion-chevauchante', 'liens-valeurs', 'noms-casses', 'calcul-auto', 'dimension'];
  const ACTIONS = {
    'ordre-cellules': reconstruireDonnees, 'style-invalide': corrigerStyles, 'chaine-invalide': corrigerChaines, 'valeur-illisible': corrigerIllisibles,
    convertir: appliquerMaj, texte: appliquerMaj, 'remplacer-formule': remplacerParFormule, 'tableau-entetes': corrigerTableaux, 'fusion-chevauchante': retirerFusions,
    'liens-valeurs': rompreLiens, 'noms-casses': supprimerNomsCasses, 'calcul-auto': calculAuto, dimension: corrigerDimension,
    deprotection: retirerProtection, 'deprotection-classeur': retirerProtectionClasseur,
  };

  /** Applique les constats choisis. Retourne le journal des cellules modifiées. */
  function appliquer(classeur, constatsChoisis) {
    const ctx = { classeur, journal: [], lignesSupprimees: {} };
    const tries = constatsChoisis.filter((c) => c.correction && ACTIONS[c.correction.type])
      .sort((a, b) => ORDRE.indexOf(a.correction.type) - ORDRE.indexOf(b.correction.type));
    for (const c of tries) ACTIONS[c.correction.type](ctx, c);
    // Un en-tête de tableau corrigé (espaces retirés, par exemple) doit rester identique au nom de colonne du tableau.
    const fantome = { id: '-', code: 'TABLEAU-ENTETES' };
    for (const f of classeur.feuilles) for (const t of f.tables) synchroniserTable(ctx, fantome, f, t, true);
    return { journal: ctx.journal, lignesSupprimees: ctx.lignesSupprimees };
  }

  /** Fabrique les octets du nouveau classeur : parties modifiées réécrites, autres recopiées telles quelles. */
  async function exporter(classeur) {
    for (const [chemin, d] of classeur.docs) if (d.modifie) classeur.zip.file(chemin, X().ecrireXml(d.doc));
    for (const chemin of classeur.supprimees || []) classeur.zip.remove(chemin);
    return classeur.zip.generateAsync({ type: 'uint8array', compression: 'DEFLATE', compressionOptions: { level: 6 }, mimeType: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' });
  }

  DX.correction = { appliquer, exporter, styleAvecFormat, ORDRE, ACTIONS, interne: { journaliser, poserTexte, actualiser, contribution, marquer, feuilleNommee } };
})(typeof globalThis !== 'undefined' ? globalThis : this);
