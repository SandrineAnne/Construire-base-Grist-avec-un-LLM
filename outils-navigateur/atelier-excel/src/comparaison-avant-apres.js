// SPDX-License-Identifier: EUPL-1.2
/* Comparaison avant / après et liste des corrections à faire à la main.
 * RG-09 : rapprochement chiffré : somme après = somme avant + effet des conversions ; l'écart inexpliqué doit être nul.
 * RG-10 : la liste « à faire dans Excel » donne feuille, cellule, problème, valeur actuelle et geste à faire ; l'export CSV neutralise les formules. */
(function (racine) {
  'use strict';
  const DX = racine.DX || (racine.DX = {});

  function ensemble(analyse) {
    const m = new Map();
    for (const c of analyse.constats) for (const k of DX.analyse.cles(c)) m.set(k, c);
    return m;
  }

  /** Compare deux analyses (avant, après) et le journal des modifications. */
  function comparer(avant, apres, journal) {
    const ka = ensemble(avant); const kb = ensemble(apres);
    const resolus = []; const restants = []; const nouveaux = [];
    for (const [k, c] of ka) (kb.has(k) ? restants : resolus).push({ cle: k, constat: c });
    for (const [k, c] of kb) if (!ka.has(k)) nouveaux.push({ cle: k, constat: c });
    const feuilles = Object.keys(avant.stats).map((nom) => {
      const a = avant.stats[nom]; const b = apres.stats[nom] || { remplies: 0, formules: 0, erreurs: 0, sommeNombres: 0 };
      const effet = journal.filter((j) => j.feuille === nom).reduce((s, j) => s + (j.effetSomme || 0), 0);
      const attendue = a.sommeNombres + effet;
      const ecart = Math.round((b.sommeNombres - attendue) * 1e6) / 1e6;
      return { nom, avant: a, apres: b, effetConversions: effet, sommeAttendue: attendue, ecartInexplique: ecart, cellulesPerdues: Math.max(0, a.remplies - b.remplies - journal.filter((j) => j.feuille === nom && j.apres === '(vide)').length) };
    });
    return { resolus, restants, nouveaux, feuilles, resumeAvant: avant.resume, resumeApres: apres.resume, journal };
  }

  /** Liste précise des gestes à faire dans Excel, à partir de l'analyse la plus récente. */
  function listeAFaire(analyse) {
    const lignes = [];
    for (const c of analyse.constats) {
      const items = c.cellules.length ? c.cellules : [{ ref: '(feuille entière)', avant: '' }];
      for (const it of items) {
        let action = it.action || '';
        if (!action && c.correction && it.apres) action = 'Remplacer par ' + it.apres + ' (ou relancer l’outil en cochant la correction « ' + c.correction.libelle + ' »).';
        if (!action) action = c.consigne || c.detail;
        lignes.push({
          feuille: it.feuille || c.feuille || '(classeur)', cellule: it.ref, gravite: DX.config.GRAVITES[c.gravite].libelle,
          probleme: c.titre.replace(/\s*\([^)]*\)\s*$/, ''), valeur: it.avant || '', action: it.note ? action + ' ' + it.note : action,
        });
      }
    }
    return lignes;
  }

  /** Une cellule qui commence par = + - @ serait exécutée comme une formule par Excel : on la précède d'une apostrophe. */
  function neutraliser(valeur) {
    const t = String(valeur === undefined || valeur === null ? '' : valeur);
    return /^[=+\-@\t\r]/.test(t) ? "'" + t : t;
  }

  function versCsv(lignes) {
    const colonnes = [['Feuille', 'feuille'], ['Cellule', 'cellule'], ['Gravité', 'gravite'], ['Problème', 'probleme'], ['Valeur actuelle', 'valeur'], ['À faire dans Excel', 'action']];
    const guillemets = (t) => '"' + neutraliser(t).replace(/"/g, '""').replace(/\r?\n/g, ' ') + '"';
    const corps = lignes.map((l) => colonnes.map(([, k]) => guillemets(l[k])).join(';'));
    return '﻿' + [colonnes.map(([t]) => guillemets(t)).join(';')].concat(corps).join('\r\n') + '\r\n';
  }

  DX.comparaison = { comparer, listeAFaire, versCsv, neutraliser };
})(typeof globalThis !== 'undefined' ? globalThis : this);
