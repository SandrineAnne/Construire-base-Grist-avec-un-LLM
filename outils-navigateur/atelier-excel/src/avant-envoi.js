// SPDX-License-Identifier: EUPL-1.2
/* Vérifier avant envoi (v0.8.0) : champs obligatoires, courriels, SIRET, erreurs de formule.
 * RG-V01 à RG-V07. Rien n’est corrigé : chaque anomalie est listée avec son motif. */
(function (racine) {
  'use strict';
  const DX = racine.DX || (racine.DX = {});
  const X = () => DX.xml;
  const MOT_TOTAL = /^\s*(sous[- ]?)?(total|totaux|somme|moyenne)\b/i;
  const LIBELLE_TOTAL = /^\s*(sous[- ]?)?(total|totaux|somme|moyenne)(\s+g[ée]n[ée]ra(l|ux))?\s*:?\s*$/i;
  const FORMULE_TOTAL = /\b(SUM|SUBTOTAL|AVERAGE|AGGREGATE|SUMIFS?|COUNTA?)\s*\(/i;
  const TITRE_MOTIF = 'À corriger';

  const blanc = (t) => !String(t).replace(/[\s\u200b\ufeff]+/g, '');
  const estVide = (cel) => !cel || (cel.genre === 'vide' && !cel.formule) || (cel.genre === 'texte' && blanc(cel.valeur) && !cel.formule);
  const aDuContenu = (cel) => !!cel && (cel.genre !== 'vide' || !!cel.formule) && !(cel.genre === 'texte' && blanc(cel.valeur) && !cel.formule);

  /** Une saisie ou un résultat qui compte : des formules préparées qui rendent « », 0 ou FAUX ne font pas une ligne. */
  const compte = (cel) => aDuContenu(cel) && !(cel.formule && ((cel.genre === 'vide' && cel.el.getAttribute('t') === 'str') || (cel.genre === 'nombre' && cel.valeur === 0) || (cel.genre === 'booleen' && !cel.valeur)));

  /** « Total » seul, ou un libellé commençant par Total sur une ligne qui additionne : « Total Energies » reste une donnée. */
  function estLigneTotal(ligne) {
    const premier = ligne.cellules.find((c) => c.genre === 'texte' && !blanc(c.valeur));
    if (!premier || !MOT_TOTAL.test(premier.valeur)) return false;
    return LIBELLE_TOTAL.test(premier.valeur) || ligne.cellules.some((c) => c.formule && FORMULE_TOTAL.test(c.formule.texte || ''));
  }

  /** RG-V02 : la forme de l’adresse seulement ; qu’elle existe n’est pas vérifiable hors ligne. */
  function controlerCourriel(texte) {
    const s = String(texte).trim();
    if (!s) return null;
    if ((s.match(/@/g) || []).length > 1) return 'plusieurs « @ » ou plusieurs adresses dans la case';
    if (/\s/.test(s)) return 'espace dans l’adresse';
    if (s.indexOf('@') < 0) return 'il manque le « @ »';
    const [avant, domaine] = s.split('@');
    if (!avant) return 'rien avant le « @ »';
    if (!domaine) return 'rien après le « @ »';
    if (s.indexOf(',') >= 0) return 'virgule dans l’adresse (à la place d’un point ?)';
    if (/[^\x00-\x7f]/.test(s)) return 'caractère accentué dans l’adresse : à vérifier';
    if (domaine.indexOf('.') < 0) return 'il manque le point après le « @ » (par exemple .fr)';
    if (/^\.|\.$|\.\./.test(avant) || /^[.-]|[.-]$|\.\./.test(domaine)) return 'point ou tiret mal placé';
    if (!/^[A-Za-z0-9!#$%&'*+/=?^_`{|}~.-]+$/.test(avant) || !/^([A-Za-z0-9]([A-Za-z0-9-]*[A-Za-z0-9])?\.)+[A-Za-z]{2,}$/.test(domaine)) return 'caractère interdit dans l’adresse';
    return null;
  }

  function cleLuhn(d) {
    let somme = 0;
    for (let i = 0; i < d.length; i++) { let n = Number(d[d.length - 1 - i]); if (i % 2 === 1) { n *= 2; if (n > 9) n -= 9; } somme += n; }
    return somme % 10 === 0;
  }

  /** RG-V03 : 14 chiffres et clé de contrôle (La Poste a sa propre règle). L’existence n’est pas vérifiée. */
  function controlerSiret(texte, estNombre, codeFormat) {
    let s = String(texte).replace(/[\s.\u00a0\u202f-]/g, '');
    if (estNombre) {
      const v = Number(texte);
      if (!Number.isInteger(v) || v < 0) return 'nombre à virgule ou négatif : ce n’est pas un SIRET';
      s = v.toFixed(0);
      // Un format « 00000000000000 » affiche les zéros de tête que la valeur a perdus.
      const zeros = String(codeFormat || '').replace(/[\s"\\]/g, '');
      if (/^0{14}$/.test(zeros)) s = s.padStart(14, '0');
    }
    if (!s) return null;
    if (/\D/.test(s)) return 'contient autre chose que des chiffres';
    if (s.length === 9) return '9 chiffres : c’est un SIREN (l’entreprise), il faut le SIRET à 14 chiffres (l’établissement)';
    if (s.length !== 14) return s.length + ' chiffres au lieu de 14' + (estNombre && s.length < 14 ? ' (un zéro de tête a pu être perdu)' : '');
    if (s.slice(0, 9) === '356000000' && s !== '35600000000048') return [...s].reduce((a, c) => a + Number(c), 0) % 5 === 0 ? null : 'clé de contrôle fausse (règle propre à La Poste)';
    return cleLuhn(s) ? null : 'clé de contrôle fausse : un chiffre est sans doute mal saisi';
  }

  function detecterEntete(feuille) {
    const apercu = [];
    for (const ligne of [...feuille.lignes.values()].sort((a, b) => a.row - b.row)) {
      const remplies = ligne.cellules.filter(aDuContenu);
      if (!remplies.length) continue;
      // Copie déjà annotée : la ligne qui porte « À corriger » est celle des titres.
      if (remplies.some((c) => c.genre === 'texte' && c.valeur === TITRE_MOTIF)) return ligne.row;
      apercu.push({ numero: ligne.row, remplies: remplies.length, textes: remplies.filter((c) => c.genre === 'texte').length });
      if (apercu.length >= 40) break;
    }
    return DX.decoupe.detecterEntete({ apercu });
  }

  function valeurAffichee(classeur, cel) {
    if (!cel || cel.genre === 'vide') return cel && cel.formule ? '(formule sans résultat)' : '(vide)';
    if (cel.genre === 'nombre') return cel.estDate ? DX.valeurs.dateDepuisSerie(cel.valeur, classeur.date1904) : String(cel.valeur);
    if (cel.genre === 'booleen') return cel.valeur ? 'VRAI' : 'FAUX';
    return String(cel.valeur);
  }

  function colonnes(classeur, feuille, entete) {
    let max = 0; const exemples = new Map(); const titres = new Map();
    for (const ligne of feuille.lignes.values()) {
      if (ligne.row < entete) continue;
      for (const c of ligne.cellules) {
        if (!aDuContenu(c)) continue;
        if (c.col > max) max = c.col;
        if (ligne.row === entete) titres.set(c.col, valeurAffichee(classeur, c).replace(/\s+/g, ' ').trim().slice(0, 60));
        else if (!exemples.has(c.col) && compte(c)) exemples.set(c.col, valeurAffichee(classeur, c).slice(0, 40));
      }
    }
    const liste = [];
    for (let col = 1; col <= max; col++) {
      const nom = titres.get(col) || '';
      liste.push({ col, lettre: X().indexVersCol(col), nom, exemple: exemples.get(col) || '', propose: /siret/i.test(nom) ? 'siret' : /courriel|e-?mail|\bm[ée]l\b/i.test(nom) ? 'courriel' : '' });
    }
    return liste;
  }

  /** Cellules absorbées par une fusion (hors celle en haut à gauche) : on ne les réclame pas. */
  function absorbees(feuille) {
    const vues = new Set();
    for (const m of feuille.fusions) {
      for (let r = m.r1; r <= Math.min(m.r2, m.r1 + 20000); r++) for (let c = m.c1; c <= Math.min(m.c2, m.c1 + 200); c++) if (r !== m.r1 || c !== m.c1) vues.add(X().refDe(r, c));
    }
    return vues;
  }

  /** Motif d’une case pour une règle donnée, ou null. */
  function motifDe(classeur, cel, regle) {
    if (cel && cel.genre === 'erreur') return 'erreur Excel ' + cel.valeur;
    if (cel && cel.genre === 'ss-invalide') return 'texte introuvable dans le fichier';
    if (cel && cel.formule && cel.genre === 'vide' && cel.el.getAttribute('t') !== 'str') return 'formule sans résultat enregistré : à ouvrir et enregistrer dans Excel';
    if (!cel || cel.genre === 'vide' || (cel.genre === 'texte' && blanc(cel.valeur))) return regle.obligatoire ? 'champ obligatoire vide' : null;
    if (regle.format === 'courriel') return cel.genre === 'texte' ? controlerCourriel(cel.valeur) : 'ce n’est pas une adresse';
    if (regle.format === 'siret') return controlerSiret(cel.genre === 'nombre' ? cel.valeur : valeurAffichee(classeur, cel), cel.genre === 'nombre', classeur.infosStyle(cel.s).code);
    return null;
  }

  /** RG-V01 et V04 : « regles » = { entete, colonnes: [{ col, obligatoire, format }], erreurs }. */
  function controler(classeur, feuille, regles) {
    const noms = new Map(colonnes(classeur, feuille, regles.entete).map((k) => [k.col, k.lettre + (k.nom ? ' « ' + k.nom + ' »' : '')]));
    const choisies = new Map(regles.colonnes.filter((r) => r.obligatoire || r.format).map((r) => [r.col, r]));
    const res = { anomalies: [], lignes: 0, lignesEnAnomalie: 0, totaux: [], titresInter: [], preparees: 0, masquees: 0 };
    const cachees = absorbees(feuille);
    const fautives = new Set();
    const noter = (numero, col, cel, motif) => {
      const ref = X().refDe(numero, col);
      res.anomalies.push({ ligne: numero, col, ref, colonne: noms.get(col) || X().indexVersCol(col), valeur: valeurAffichee(classeur, cel), motif });
      fautives.add(numero);
    };
    for (const ligne of [...feuille.lignes.values()].sort((a, b) => a.row - b.row)) {
      const parCol = new Map(ligne.cellules.map((c) => [c.col, c]));
      let donnees = ligne.row > regles.entete && ligne.cellules.some(compte);
      if (!donnees && ligne.row > regles.entete && ligne.cellules.some((c) => c.formule)) res.preparees += 1;
      if (donnees && estLigneTotal(ligne)) { res.totaux.push(ligne.row); donnees = false; }
      if (donnees) {
        // Une seule case remplie, fusionnée sur plusieurs colonnes : un intertitre, pas une ligne à contrôler.
        const remplies = ligne.cellules.filter(aDuContenu);
        if (remplies.length === 1 && feuille.fusions.some((m) => m.r1 === ligne.row && m.r2 === ligne.row && m.c1 === remplies[0].col && m.c2 > m.c1)) { res.titresInter.push(ligne.row); donnees = false; }
      }
      const cols = new Set();
      if (donnees) { res.lignes += 1; if (ligne.masquee) res.masquees += 1; for (const col of choisies.keys()) if (!cachees.has(X().refDe(ligne.row, col))) cols.add(col); }
      // Les erreurs de formule sont cherchées partout : totaux et lignes au-dessus des titres compris.
      if (regles.erreurs) for (const c of ligne.cellules) if (c.genre === 'erreur') cols.add(c.col);
      for (const col of [...cols].sort((a, b) => a - b)) {
        const cel = parCol.get(col);
        const motif = motifDe(classeur, cel, donnees ? choisies.get(col) || {} : {});
        if (motif) noter(ligne.row, col, cel, motif);
      }
    }
    // Une ligne entièrement absente du fichier à l’intérieur des données n’est pas réclamée : c’est une ligne vide.
    res.lignesEnAnomalie = fautives.size;
    res.dejaAnnote = [...noms.values()].some((n) => n.endsWith('« ' + TITRE_MOTIF + ' »'));
    return res;
  }

  // ---------- Copie annotée ----------
  /** Ajoute le fond et le cadre de repérage, puis rend un style « comme avant, mais repéré ». */
  function marqueur(classeur) {
    const st = classeur.styles;
    if (!st.doc || !st.cellXfsEl || !st.xfs.length) return null;
    const racineS = st.doc.documentElement;
    const ajouter = (nomListe, construire) => {
      const liste = X().premier(racineS, nomListe);
      if (!liste) return -1;
      const el = X().creerElement(liste, nomListe.slice(0, -1));
      construire(el);
      liste.appendChild(el);
      const n = X().enfants(liste, nomListe.slice(0, -1)).length;
      liste.setAttribute('count', String(n));
      return n - 1;
    };
    const fond = ajouter('fills', (fill) => {
      const motif = X().creerElement(fill, 'patternFill'); motif.setAttribute('patternType', 'solid');
      const c = X().creerElement(fill, 'fgColor'); c.setAttribute('rgb', 'FFFFC7CE'); motif.appendChild(c);
      fill.appendChild(motif);
    });
    const cadre = ajouter('borders', (border) => {
      for (const cote of ['left', 'right', 'top', 'bottom']) {
        const e = X().creerElement(border, cote); e.setAttribute('style', 'medium');
        const c = X().creerElement(border, 'color'); c.setAttribute('rgb', 'FFC00000'); e.appendChild(c);
        border.appendChild(e);
      }
      border.appendChild(X().creerElement(border, 'diagonal'));
    });
    const cache = new Map();
    const style = (sBase, retour) => {
      const cle = sBase + '|' + (retour ? 'r' : 'm');
      if (cache.has(cle)) return cache.get(cle);
      const clone = (st.xfs[sBase] || st.xfs[0]).el.cloneNode(true);
      if (retour) {
        const ancien = X().premier(clone, 'alignment'); if (ancien) clone.removeChild(ancien);
        const a = X().creerElement(clone, 'alignment'); a.setAttribute('wrapText', '1');
        clone.insertBefore(a, clone.firstChild); clone.setAttribute('applyAlignment', '1');
      } else {
        if (fond >= 0) { clone.setAttribute('fillId', String(fond)); clone.setAttribute('applyFill', '1'); }
        if (cadre >= 0) { clone.setAttribute('borderId', String(cadre)); clone.setAttribute('applyBorder', '1'); }
      }
      st.cellXfsEl.appendChild(clone);
      st.xfs.push({ numFmtId: Number(clone.getAttribute('numFmtId') || 0), el: clone }); st.nbXfs = st.xfs.length;
      st.cellXfsEl.setAttribute('count', String(st.nbXfs));
      cache.set(cle, st.nbXfs - 1);
      return st.nbXfs - 1;
    };
    DX.correction.interne.marquer(classeur, classeur.cheminStyles);
    return style;
  }

  /** Largeur d’une colonne, en découpant au besoin la plage <col> qui la couvre. */
  function fixerLargeur(feuille, col, largeur) {
    let cols = X().premier(feuille.racine, 'cols');
    if (!cols) { cols = X().creerElement(feuille.racine, 'cols'); feuille.racine.insertBefore(cols, feuille.sheetData); }
    const poser = (el, min, max) => { el.setAttribute('min', String(min)); el.setAttribute('max', String(max)); };
    const nouveau = X().creerElement(cols, 'col'); poser(nouveau, col, col); nouveau.setAttribute('width', String(largeur)); nouveau.setAttribute('customWidth', '1');
    let suivant = null;
    for (const el of X().enfants(cols, 'col')) {
      const min = Number(el.getAttribute('min')); const max = Number(el.getAttribute('max'));
      if (max < col) continue;
      if (min > col) { suivant = el; break; }
      if (max > col) { const apres = el.cloneNode(true); poser(apres, col + 1, max); cols.insertBefore(apres, el.nextSibling); suivant = apres; } else suivant = el.nextSibling;
      if (min < col) poser(el, min, col - 1); else { if (suivant === el) suivant = el.nextSibling; cols.removeChild(el); }
      break;
    }
    cols.insertBefore(nouveau, suivant);
  }

  const signature = (c) => c.genre + '|' + String(c.valeur) + '|' + (c.formule ? c.formule.texte : '');

  /** RG-V05 et V06 : cellules repérées et motif écrit sur la ligne ; la source est relue, puis la copie contrôlée. */
  async function annoter(octets, nomFichier, nomFeuille, regles, progres) {
    const { poserTexte, actualiser, marquer } = DX.correction.interne;
    const classeur = await DX.lecture.lireClasseur(octets.slice(), nomFichier, progres);
    const feuille = classeur.feuilles.find((f) => f.nom === nomFeuille);
    const res = controler(classeur, feuille, regles);
    if (!res.anomalies.length) throw new (X().ErreurDiag)('E-VALID-01', 'Aucune anomalie : il n’y a rien à annoter.');
    const avant = new Map();
    for (const c of feuille.cellules.values()) if (aDuContenu(c)) avant.set(c.ref, signature(c));
    let derniere = 0;
    for (const c of feuille.cellules.values()) if (aDuContenu(c) && c.col > derniere) derniere = c.col;
    for (const m of feuille.fusions) if (m.c2 > derniere) derniere = m.c2;
    const colMotif = derniere + 1;
    if (colMotif > 16384) throw new (X().ErreurDiag)('E-VALID-02', 'La feuille n’a plus de colonne libre pour écrire les motifs.');
    const style = marqueur(classeur);
    const parLigne = new Map();
    for (const a of res.anomalies) {
      const lig = feuille.lignes.get(a.ligne); lig.el.removeAttribute('spans');
      const col = X().enfants(X().premier(feuille.racine, 'cols'), 'col').find((e) => Number(e.getAttribute('min')) <= a.col && Number(e.getAttribute('max')) >= a.col);
      const cel = DX.nettoyage.creerCellule(feuille, lig, a.ligne, a.col, Number((col && col.getAttribute('style')) || 0));
      if (style) { cel.s = style(cel.s, false); cel.el.setAttribute('s', String(cel.s)); }
      if (!parLigne.has(a.ligne)) parLigne.set(a.ligne, []);
      parLigne.get(a.ligne).push(a.colonne + ' : ' + a.motif);
    }
    const ecrire = (numero, texte, s) => {
      const lig = feuille.lignes.get(numero); if (!lig) return;
      lig.el.removeAttribute('spans');
      const cel = DX.nettoyage.creerCellule(feuille, lig, numero, colMotif, 0);
      poserTexte(cel, texte); actualiser(classeur, cel);
      if (s !== null) { cel.s = s; cel.el.setAttribute('s', String(s)); }
    };
    if (regles.entete > 0) {
      const titre = feuille.cellules.get(X().refDe(regles.entete, derniere));
      ecrire(regles.entete, TITRE_MOTIF, titre ? titre.s : null);
    }
    const retour = style ? style(0, true) : null;
    for (const [numero, motifs] of parLigne) ecrire(numero, motifs.join(' ; '), retour);
    fixerLargeur(feuille, colMotif, 60);
    const dim = X().premier(feuille.racine, 'dimension');
    if (dim) {
      const cels = [...feuille.cellules.values()];
      dim.setAttribute('ref', X().refDe(X().minDe(cels.map((c) => c.row)), X().minDe(cels.map((c) => c.col))) + ':' + X().refDe(X().maxDe(cels.map((c) => c.row)), X().maxDe(cels.map((c) => c.col))));
    }
    marquer(classeur, feuille.chemin);
    const produit = await DX.correction.exporter(classeur);
    if (progres) progres('Contrôle de la copie');
    const relu = await DX.lecture.lireClasseur(produit.slice(), nomFichier);
    const copie = relu.feuilles.find((f) => f.nom === nomFeuille);
    for (const [ref, s] of avant) {
      const c = copie.cellules.get(ref);
      if (!c || signature(c) !== s) throw new (X().ErreurDiag)('E-VALID-03', 'Contrôle en échec : la cellule ' + ref + ' de la copie diffère de la source. Aucun fichier n’est proposé.');
    }
    for (const numero of parLigne.keys()) if (!copie.cellules.has(X().refDe(numero, colMotif))) throw new (X().ErreurDiag)('E-VALID-03', 'Contrôle en échec : un motif manque dans la copie. Aucun fichier n’est proposé.');
    return { octets: produit, colonne: X().indexVersCol(colMotif), lignes: parLigne.size, colore: !!style };
  }

  /** RG-V07 : la liste des anomalies dans un classeur neuf, tout en texte (aucune formule possible). */
  async function rapport(res) {
    const lignes = [['Ligne', 'Cellule', 'Colonne', 'Valeur', 'Motif']].concat(res.anomalies.map((a) => [String(a.ligne), a.ref, a.colonne, a.valeur, a.motif]));
    return (await DX.csv.fabriquer({ lignes, largeur: 5, titres: true }, ['nombre', 'texte', 'texte', 'texte', 'texte'], 'Anomalies')).octets;
  }

  DX.validation = { controlerCourriel, controlerSiret, detecterEntete, colonnes, controler, annoter, rapport };
})(typeof globalThis !== 'undefined' ? globalThis : this);
