// SPDX-License-Identifier: EUPL-1.2
/* Orchestrateur de l'analyse : lance les contrôles, trie les constats, calcule le résumé et les statistiques.
 * RG-02 : l'analyse ne modifie rien. RG-03 : chaque constat porte une gravité et une catégorie. */
(function (racine) {
  'use strict';
  const DX = racine.DX || (racine.DX = {});

  /** Clés « atomiques » d'un constat : servent à comparer deux analyses (avant / après). */
  function cles(constat) {
    const f = constat.feuille || '';
    if (!constat.cellules.length) return [constat.code + '|' + f + '|'];
    return constat.cellules.map((i) => constat.code + '|' + (i.feuille || f) + '|' + i.ref);
  }

  function analyser(classeur, options) {
    const ctx = DX.base.creerContexte(classeur, options);
    DX.analyseStructure.analyserStructure(ctx);
    DX.analyseDonnees.analyserDonnees(ctx);
    DX.analyseFormules.analyserFormules(ctx);
    return finaliser(ctx, classeur, options);
  }

  /** Même résultat que analyser(), mais rend la main au navigateur entre les trois familles de contrôles. */
  async function analyserAsync(classeur, options, progres) {
    const ctx = DX.base.creerContexte(classeur, options);
    const dire = (t) => { if (progres) progres(t); };
    const vider = async (gen, texte) => {
      dire(texte); await DX.xml.cede();
      let t = Date.now();
      for (const _ of gen) { if (Date.now() - t > 40) { await DX.xml.cede(); t = Date.now(); } }
    };
    await vider(DX.analyseStructure.genererStructure(ctx), 'Analyse : structure et liens');
    await vider(DX.analyseDonnees.genererDonnees(ctx), 'Analyse : types de données et formats');
    await vider(DX.analyseFormules.genererFormules(ctx), 'Analyse : formules');
    await DX.xml.cede();
    return finaliser(ctx, classeur, options);
  }

  function finaliser(ctx, classeur, options) {
    const ignorees = (options && options.feuillesIgnorees) || new Set();
    const ordreCat = DX.config.CATEGORIES;
    const constats = ctx.constats.filter((c) => !c.feuille || !ignorees.has(c.feuille));
    constats.sort((a, b) => (DX.config.GRAVITES[a.gravite].ordre - DX.config.GRAVITES[b.gravite].ordre)
      || (ordreCat.indexOf(a.categorie) - ordreCat.indexOf(b.categorie)) || String(a.feuille).localeCompare(String(b.feuille)));
    const resume = { critique: 0, important: 0, mineur: 0, nbConstats: constats.length, nbElements: 0, corrigeables: 0 };
    for (const c of constats) {
      resume[c.gravite] += 1; resume.nbElements += Math.max(1, c.cellules.length);
      if (c.correction) resume.corrigeables += 1;
    }
    const stats = {};
    for (const f of classeur.feuilles) stats[f.nom] = DX.base.statistiquesFeuille(f);
    return { constats, resume, stats, zones: ctx.zones, nomFichier: classeur.nomFichier, taille: classeur.taille, nbFeuilles: classeur.feuilles.length };
  }

  DX.analyse = { analyser, analyserAsync, cles };
})(typeof globalThis !== 'undefined' ? globalThis : this);
