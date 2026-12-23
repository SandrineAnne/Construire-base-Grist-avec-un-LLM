// SPDX-License-Identifier: EUPL-1.2
/* Contrôles des formules : erreurs, références cassées, formules écrasées ou différentes de leurs voisines,
 * plages incomplètes, références circulaires. RG-03 (gravité), RG-06 (jamais de correction automatique des formules). */
(function (racine) {
  'use strict';
  const DX = racine.DX || (racine.DX = {});
  const X = () => DX.xml;
  const B = () => DX.base;
  const F = () => DX.formules;
  const CAT = 'Formules';

  const EXPLICATIONS_ERREUR = {
    '#DIV/0!': 'Division par zéro ou par une cellule vide.',
    '#N/A': 'Valeur introuvable (RECHERCHEV, EQUIV…) : la valeur cherchée n’existe pas dans la plage.',
    '#NAME?': 'Nom de fonction ou de plage inconnu (faute de frappe, fonction absente de cette version d’Excel).',
    '#REF!': 'Référence supprimée : une cellule, ligne ou feuille utilisée par la formule n’existe plus.',
    '#VALUE!': 'Type de donnée inadapté (texte à la place d’un nombre, par exemple).',
    '#NULL!': 'Intersection de plages vide.',
    '#NUM!': 'Nombre invalide pour la fonction (racine d’un négatif, résultat trop grand…).',
  };

  function controlerErreurs(ctx) {
    for (const f of ctx.classeur.feuilles) {
      const parType = new Map();
      for (const c of f.cellules.values()) if (c.genre === 'erreur') {
        if (!parType.has(c.valeur)) parType.set(c.valeur, []);
        parType.get(c.valeur).push(c);
      }
      for (const [type, liste] of parType) {
        ctx.ajouter({ code: type === '#REF!' ? 'ERREUR-REF' : 'ERREUR-FORMULE', gravite: 'important', categorie: CAT, feuille: f.nom, titre: 'Cellules en erreur ' + type, detail: (EXPLICATIONS_ERREUR[type] || 'Le calcul a échoué.') + ' Les totaux et tableaux qui s’appuient sur ces cellules sont faux.', cellules: liste.slice(0, 2000).map((c) => ctx.item(c, { action: (EXPLICATIONS_ERREUR[type] || 'Corriger le calcul.') + ' Ouvrir la cellule (F2) et corriger la formule.' })) });
      }
      const refsCassees = [...f.cellules.values()].filter((c) => c.formule && c.genre !== 'erreur' && /#REF!/.test(c.formule.texte));
      if (refsCassees.length) ctx.ajouter({ code: 'FORMULE-REF-CASSEE', gravite: 'important', categorie: CAT, feuille: f.nom, titre: 'Formules contenant une référence supprimée (#REF!)', detail: 'La formule contient #REF! : elle ne calcule plus ce qu’elle devait calculer, même si une valeur s’affiche encore.', cellules: refsCassees.slice(0, 2000).map((c) => ctx.item(c, { action: 'Ouvrir la cellule (F2) et rétablir la référence qui a été supprimée.' })) });
    }
  }

  function controlerFeuillesCitees(ctx) {
    const noms = new Set(ctx.classeur.feuilles.map((f) => f.nom.toLowerCase()));
    for (const f of ctx.classeur.feuilles) {
      const items = [];
      for (const c of f.cellules.values()) {
        if (!c.formule || !c.formule.texte) continue;
        for (const r of F().extraireReferences(c.formule.texte)) {
          if (r.feuille && !r.externe && !noms.has(r.feuille.toLowerCase()) && !/:/.test(r.feuille)) {
            items.push(ctx.item(c, { action: 'La feuille « ' + r.feuille + ' » n’existe plus : corriger le nom dans la formule.' }));
            break;
          }
        }
      }
      if (items.length) ctx.ajouter({ code: 'FEUILLE-INEXISTANTE', gravite: 'important', categorie: CAT, feuille: f.nom, titre: 'Formules qui citent une feuille inexistante', detail: 'La feuille citée par ces formules a été supprimée ou renommée.', cellules: items.slice(0, 2000) });
    }
  }

  function controlerFormulesEnTexte(ctx) {
    for (const f of ctx.classeur.feuilles) {
      const items = [];
      for (const c of f.cellules.values()) {
        if (c.genre === 'texte' && !c.formule && /^\s*=.{1,}/.test(String(c.valeur))) items.push(ctx.item(c, { action: 'Sélectionner la cellule, appuyer sur F2 puis Entrée pour que la formule calcule (si la cellule est au format Texte, la repasser d’abord au format Standard).' }));
      }
      if (items.length) ctx.ajouter({ code: 'FORMULE-EN-TEXTE', gravite: 'important', categorie: CAT, feuille: f.nom, titre: 'Formules écrites comme du texte', detail: 'Ces cellules affichent la formule au lieu de son résultat : elles ne calculent rien. (L’outil ne les transforme pas lui-même : une formule venue d’un texte importé peut être dangereuse.)', cellules: items.slice(0, 1000) });
    }
  }

  // ---------- Cohérence des formules dans une colonne ----------
  function controlerColonneFormules(ctx, f, zone, col) {
    const cases = zone.lignesTable.map((row) => B().celluleEn(f, row, col)).filter((c) => c && B().estRemplie(c));
    const formules = cases.filter((c) => c.formule && c.formule.texte);
    if (formules.length < 3 || formules.length / cases.length < 0.6) return;
    const motifs = formules.map((c) => F().formeRelative(c.formule.texte, c.row, c.col));
    const dom = DX.analyseDonnees.plusFrequent(motifs);
    if (dom.nb / formules.length < 0.6 || dom.nb < 3) return;
    const modele = formules[motifs.indexOf(dom.valeur)];
    const attendu = (c) => '=' + F().decalerFormule(modele.formule.texte, c.row - modele.row, c.col - modele.col);
    const ecrasees = cases.filter((c) => !c.formule);
    const differentes = formules.filter((c, i) => motifs[i] !== dom.valeur);
    const nomCol = B().nomColonne(ctx, f, zone, col);
    const lib = 'colonne ' + X().indexVersCol(col) + (nomCol ? ' « ' + B().tronquer(nomCol, 40) + ' »' : '');
    if (ecrasees.length) ctx.ajouter({ code: 'FORMULE-ECRASEE', gravite: 'important', categorie: CAT, feuille: f.nom, colonne: col, titre: 'Valeur saisie à la main dans une colonne de formules (' + lib + ')', detail: 'Les autres cellules de la colonne contiennent une formule : celle-ci a probablement été écrasée par un chiffre tapé, qui ne se mettra plus à jour.', cellules: ecrasees.map((c) => ctx.item(c, { action: 'Remplacer la valeur par la formule de la colonne : ' + attendu(c) + ' (copier la cellule du dessus, puis Ctrl + D).', apres: attendu(c), ...(attendu(c).indexOf('#REF!') < 0 ? { maj: { type: 'formule', texte: attendu(c).slice(1) } } : {}) })), correction: { type: 'remplacer-formule', risque: 'a-valider', libelle: 'Remplacer ces valeurs tapées à la main par la formule de la colonne (Excel la recalcule à l’ouverture : contrôler les totaux)' } });
    if (differentes.length) ctx.ajouter({ code: 'FORMULE-DIFFERENTE', gravite: 'important', categorie: CAT, feuille: f.nom, colonne: col, titre: 'Formule différente de ses voisines (' + lib + ')', detail: 'Ces formules ne suivent pas le même schéma que le reste de la colonne : référence décalée, constante en dur ou formule modifiée à la main.', cellules: differentes.map((c) => ctx.item(c, { action: 'Comparer avec la formule attendue ' + attendu(c) + ' ; la remplacer si c’est une erreur (copier la cellule du dessus, puis Ctrl + D).', apres: attendu(c) })) });
  }

  function controlerCoherence(ctx) {
    for (const f of ctx.classeur.feuilles) {
      const zone = ctx.zones.get(f.nom);
      if (!zone || (ctx.options.feuillesIgnorees && ctx.options.feuillesIgnorees.has(f.nom))) continue;
      for (let col = zone.colMin; col <= zone.colMax; col++) controlerColonneFormules(ctx, f, zone, col);
    }
  }

  // ---------- Plages incomplètes ----------
  const FONCTIONS_TOTAL = /^\s*(SOMME|SUM|MOYENNE|AVERAGE|MIN|MAX|NB|COUNT|NBVAL|COUNTA|SOUS\.TOTAL|SUBTOTAL)\s*\(/i;

  function controlerPlages(ctx) {
    for (const f of ctx.classeur.feuilles) {
      const items = [];
      for (const c of f.cellules.values()) {
        if (!c.formule || !c.formule.texte || !FONCTIONS_TOTAL.test(c.formule.texte)) continue;
        const refs = F().extraireReferences(c.formule.texte).filter((r) => !r.externe);
        if (refs.length !== 1) continue;
        const r = refs[0];
        if (r.feuille || r.c1 !== c.col || r.c2 !== c.col || r.r2 >= c.row - 1 || r.r2 < r.r1) continue;
        let suivantes = 0; let toutesNombres = true;
        for (let row = r.r2 + 1; row < c.row; row++) {
          const v = B().celluleEn(f, row, c.col);
          if (!v || !B().estRemplie(v)) { toutesNombres = false; break; }
          if (v.genre !== 'nombre' && !(v.formule && v.genre === 'vide')) { toutesNombres = false; break; }
          suivantes += 1;
        }
        if (toutesNombres && suivantes > 0) {
          const fin = X().refDe(c.row - 1, c.col);
          items.push(ctx.item(c, { action: 'La formule s’arrête à la ligne ' + r.r2 + ' alors que des valeurs existent jusqu’à la ligne ' + (c.row - 1) + ' : étendre la plage jusqu’à ' + fin + '.' }));
        }
      }
      if (items.length) ctx.ajouter({ code: 'PLAGE-INCOMPLETE', gravite: 'important', categorie: CAT, feuille: f.nom, titre: 'Totaux qui oublient des lignes', detail: 'Ces formules de total n’incluent pas les dernières valeurs juste au-dessus d’elles (lignes ajoutées après coup).', cellules: items.slice(0, 500) });
    }
  }

  // ---------- Références circulaires ----------
  function construireGraphe(ctx) {
    const noeuds = new Map(); const parFeuille = new Map();
    for (const f of ctx.classeur.feuilles) {
      const liste = [];
      for (const c of f.cellules.values()) {
        if (!c.formule || !c.formule.texte) continue;
        const cle = f.nom + '!' + c.ref;
        const n = { cle, f, c, voisins: [] };
        noeuds.set(cle, n); liste.push(n);
      }
      parFeuille.set(f.nom, liste);
    }
    const trop = noeuds.size > ctx.seuils.maxFormulesCirculaires;
    if (trop) return { noeuds, trop };
    for (const n of noeuds.values()) {
      for (const r of F().extraireReferences(n.c.formule.texte)) {
        if (r.externe) continue;
        const nomF = r.feuille || n.f.nom;
        const aire = (r.c2 - r.c1 + 1) * (r.r2 - r.r1 + 1);
        if (aire <= 400) {
          for (let row = r.r1; row <= r.r2; row++) for (let col = r.c1; col <= r.c2; col++) {
            const v = noeuds.get(nomF + '!' + X().refDe(row, col));
            if (v) n.voisins.push(v);
          }
        } else {
          for (const v of parFeuille.get(nomF) || []) if (v.c.col >= r.c1 && v.c.col <= r.c2 && v.c.row >= r.r1 && v.c.row <= r.r2) n.voisins.push(v);
        }
      }
    }
    return { noeuds, trop };
  }

  /** Composantes fortement connexes (algorithme de Tarjan, sans récursion) : celles de plus d'un noeud, ou qui se citent elles-mêmes, sont des cycles. */
  function trouverCycles(noeuds) {
    let index = 0; const pile = []; const cycles = [];
    const etat = new Map();
    for (const depart of noeuds.values()) {
      if (etat.has(depart)) continue;
      const travail = [{ n: depart, i: 0 }];
      etat.set(depart, { idx: index, bas: index, surPile: true }); index += 1; pile.push(depart);
      while (travail.length) {
        const cadre = travail[travail.length - 1]; const e = etat.get(cadre.n);
        if (cadre.i < cadre.n.voisins.length) {
          const v = cadre.n.voisins[cadre.i]; cadre.i += 1;
          if (!etat.has(v)) { etat.set(v, { idx: index, bas: index, surPile: true }); index += 1; pile.push(v); travail.push({ n: v, i: 0 }); }
          else if (etat.get(v).surPile) e.bas = Math.min(e.bas, etat.get(v).idx);
        } else {
          if (e.bas === e.idx) {
            const compo = []; let x;
            do { x = pile.pop(); etat.get(x).surPile = false; compo.push(x); } while (x !== cadre.n);
            if (compo.length > 1 || compo[0].voisins.indexOf(compo[0]) >= 0) cycles.push(compo);
          }
          travail.pop();
          if (travail.length) { const parent = etat.get(travail[travail.length - 1].n); parent.bas = Math.min(parent.bas, e.bas); }
        }
      }
    }
    return cycles;
  }

  function controlerCirculaires(ctx) {
    const { noeuds, trop } = construireGraphe(ctx);
    if (trop) {
      ctx.ajouter({ code: 'CONTROLE-SAUTE', gravite: 'mineur', categorie: CAT, titre: 'Références circulaires non recherchées', detail: 'Le classeur contient plus de ' + ctx.seuils.maxFormulesCirculaires + ' formules : la recherche de références circulaires a été sautée.', consigne: 'Dans Excel : Formules > Vérification des erreurs > Références circulaires.' });
      return;
    }
    for (const compo of trouverCycles(noeuds)) {
      const f = compo[0].f;
      const parFeuille = new Map();
      for (const n of compo) { if (!parFeuille.has(n.f.nom)) parFeuille.set(n.f.nom, []); parFeuille.get(n.f.nom).push(n); }
      for (const [nom, liste] of parFeuille) {
        ctx.ajouter({ code: 'CIRCULAIRE', gravite: 'important', categorie: CAT, feuille: nom, titre: 'Référence circulaire', detail: 'Ces formules dépendent les unes des autres (ou d’elles-mêmes) : Excel affiche un avertissement et les résultats sont faux ou nuls.', cellules: liste.slice(0, 50).map((n) => ctx.item(n.c, { action: 'Casser la boucle : cette formule dépend, directement ou non, de sa propre cellule' + (compo.length > 1 ? ' (' + compo.length + ' cellules concernées).' : '.') })) });
        void f;
      }
    }
  }

  function controlerNonCalcule(ctx) {
    let n = 0; let total = 0;
    for (const f of ctx.classeur.feuilles) for (const c of f.cellules.values()) if (c.formule) { total += 1; if (c.genre === 'vide' && !c.el.getAttribute('t')) n += 1; }
    if (n > 0 && n === total) ctx.ajouter({ code: 'RESULTATS-NON-CALCULES', gravite: 'mineur', categorie: CAT, titre: 'Aucun résultat de formule enregistré', detail: 'Le fichier contient ' + total + ' formule(s) sans résultat mémorisé (fichier produit par un programme) : Excel les calculera à l’ouverture ; les contrôles basés sur les résultats sont limités.' });
  }

  function* genererFormules(ctx) {
    for (const controle of [controlerErreurs, controlerFeuillesCitees, controlerFormulesEnTexte, controlerCoherence, controlerPlages, controlerCirculaires, controlerNonCalcule]) {
      controle(ctx); yield;
    }
  }
  function analyserFormules(ctx) { for (const _ of genererFormules(ctx)); }

  DX.analyseFormules = { analyserFormules, genererFormules, trouverCycles };
})(typeof globalThis !== 'undefined' ? globalThis : this);
