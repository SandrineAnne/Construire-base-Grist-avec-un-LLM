// SPDX-License-Identifier: EUPL-1.2
/* Contrôles des données : en-têtes, types dans une colonne, formats de cellule, valeurs manquantes, doublons.
 * RG-04 : le type d'une colonne est celui de la majorité de ses cellules (seuil dans config.js) ; les autres sont signalées.
 * RG-05 : une cellule vide n'est signalée que si sa colonne est presque entièrement remplie.
 * RG-06 : « sûr » = une seule lecture possible ; sinon « à valider » (décoché par défaut). */
(function (racine) {
  'use strict';
  const DX = racine.DX || (racine.DX = {});
  const X = () => DX.xml;
  const B = () => DX.base;
  const V = () => DX.valeurs;
  const CAT = { ent: 'En-têtes de colonnes', typ: 'Types de données', fmt: 'Formats de cellule', don: 'Données manquantes et doublons' };

  const SANS_ACCENT = (t) => String(t).normalize('NFD').replace(/[̀-ͯ]/g, '');
  const CLE_VARIANTE = (t) => SANS_ACCENT(t).toLowerCase().replace(/[^a-z0-9]/g, '');
  const MOT_IDENTIFIANT = /\b(code|cp|postal|insee|siret|siren|tel|t[ée]l[ée]phone|n°|num[ée]ro|id|ref|r[ée]f[ée]rence|iban|rib)\b/i;

  /** Texte nettoyé : espaces insécables remplacés, bords rognés, espaces multiples réduits. */
  function nettoyerTexte(t) { return V().nettoyer(t).replace(/ {2,}/g, ' '); }

  /** Classe d'une cellule pour l'analyse des types. */
  function classer(ctx, cel) {
    if (!cel || !B().estRemplie(cel)) return { classe: 'vide' };
    if (cel.formule) {
      if (cel.genre === 'nombre') return { classe: cel.estDate ? 'date' : 'nombre', calcule: true };
      if (cel.genre === 'texte') return { classe: 'texte', calcule: true };
      if (cel.genre === 'erreur') return { classe: 'erreur', calcule: true };
      return { classe: cel.genre === 'booleen' ? 'booleen' : 'formule-sans-valeur', calcule: true };
    }
    switch (cel.genre) {
      case 'nombre': return { classe: cel.estDate ? 'date' : 'nombre' };
      case 'booleen': return { classe: 'booleen' };
      case 'erreur': return { classe: 'erreur' };
      case 'texte': return classerTexte(ctx, cel);
      default: return { classe: cel.genre === 'vide' ? 'vide' : 'invalide' };
    }
  }

  function classerTexte(ctx, cel) {
    const t = String(cel.valeur);
    if (t.trim() === '' || V().nettoyer(t) === '') return { classe: 'espaces' };
    if (/^\s*=./.test(t)) return { classe: 'texte-formule' };
    const n = V().lireNombreTexte(t);
    if (n) {
      if (n.unite) return { classe: 'texte-unite', unite: n.unite };
      if (n.zeroInitial) return { classe: 'texte-zero', lecture: n };
      return { classe: n.ambigu ? 'texte-nombre-ambigu' : 'texte-nombre', lecture: n };
    }
    const d = V().lireDateTexte(t);
    if (d) return { classe: 'texte-date', lecture: d };
    return { classe: 'texte' };
  }

  function plusFrequent(liste) {
    const m = new Map();
    for (const x of liste) m.set(x, (m.get(x) || 0) + 1);
    let best = null; let nb = 0;
    for (const [k, v] of m) if (v > nb) { best = k; nb = v; }
    return { valeur: best, nb, total: liste.length, table: m };
  }

  /** Cellules d'une colonne sur les lignes du tableau, avec leur classe. */
  function lireColonne(ctx, f, zone, col) {
    const cases = zone.lignesTable.map((row) => {
      const cel = B().celluleEn(f, row, col);
      return { row, col, cel, ref: X().refDe(row, col), info: classer(ctx, cel) };
    });
    const compte = {};
    for (const c of cases) compte[c.info.classe] = (compte[c.info.classe] || 0) + 1;
    return { col, cases, compte, nom: B().nomColonne(ctx, f, zone, col) };
  }

  function decrireColonne(colonne) {
    const lettre = X().indexVersCol(colonne.col);
    return colonne.nom ? 'colonne ' + lettre + ' « ' + B().tronquer(colonne.nom, 40) + ' »' : 'colonne ' + lettre;
  }

  // ---------- En-têtes ----------
  function controlerEntetes(ctx, f, zone, colonnes) {
    if (!zone.entete) {
      if ([...f.cellules.values()].filter(B().estRemplie).length >= 5) {
        ctx.ajouter({ code: 'ENTETE-NON-RECONNU', gravite: 'mineur', categorie: CAT.ent, feuille: f.nom, titre: 'Ligne de titres non reconnue', detail: 'Aucune ligne de titres de colonnes n’a été repérée : les colonnes sont analysées sans leur titre.', consigne: 'Si la feuille est un tableau, ajouter une ligne de titres en haut.' });
      }
      return;
    }
    const vides = []; const nombres = []; const espaces = []; const vus = new Map(); const doublons = [];
    for (const colonne of colonnes) {
      const cel = B().celluleEn(f, zone.enteteRow, colonne.col);
      const aDesDonnees = colonne.cases.some((c) => B().estRemplie(c.cel || { genre: 'vide' }));
      const ref = X().refDe(zone.enteteRow, colonne.col);
      if ((!cel || !B().estRemplie(cel) || cel.genre === 'espaces' || (cel.genre === 'texte' && !String(cel.valeur).trim())) && aDesDonnees) {
        vides.push({ ref, avant: '(vide)', action: 'Donner un titre à la colonne ' + X().indexVersCol(colonne.col) + ' (ou la supprimer si elle est inutile).' });
        continue;
      }
      if (!cel) continue;
      if (cel.genre === 'nombre') { nombres.push(ctx.item(cel, { action: 'Remplacer ce nombre ou cette date par un vrai titre en texte.' })); continue; }
      if (cel.genre !== 'texte') continue;
      const brut = String(cel.valeur); const propre = DX.nettoyage.espaces(brut);
      if (propre !== brut) espaces.push(ctx.item(cel, { apres: '« ' + propre + ' »', maj: { type: 'espaces' }, brutAvant: undefined }));
      const cle = CLE_VARIANTE(propre);
      if (cle && vus.has(cle)) doublons.push({ ref, avant: '« ' + propre + ' » (déjà utilisé en ' + vus.get(cle) + ')', action: 'Renommer l’un des deux titres identiques « ' + propre + ' ».' });
      else if (cle) vus.set(cle, ref);
    }
    if (vides.length) ctx.ajouter({ code: 'ENTETE-VIDE', gravite: 'important', categorie: CAT.ent, feuille: f.nom, titre: 'Colonne(s) sans titre', detail: 'Ces colonnes contiennent des données mais pas de titre : impossible de les trier, filtrer ou relier à un tableau croisé dynamique.', cellules: vides });
    if (doublons.length) ctx.ajouter({ code: 'ENTETE-DOUBLON', gravite: 'important', categorie: CAT.ent, feuille: f.nom, titre: 'Titres de colonnes en double', detail: 'Deux colonnes portent le même titre : les recherches et les tableaux croisés dynamiques se trompent de colonne.', cellules: doublons });
    if (nombres.length) ctx.ajouter({ code: 'ENTETE-NOMBRE', gravite: 'mineur', categorie: CAT.ent, feuille: f.nom, titre: 'Titre de colonne qui est un nombre ou une date', detail: 'Un titre numérique est traité comme une valeur par certains outils (tableaux croisés, importations).', cellules: nombres });
    if (espaces.length) ctx.ajouter({ code: 'ENTETE-ESPACES', gravite: 'mineur', categorie: CAT.ent, feuille: f.nom, titre: 'Titres de colonnes avec espaces parasites', detail: 'Des espaces en début, en fin ou en double dans un titre font échouer les recherches (RECHERCHEV, tableaux croisés).', cellules: espaces, correction: { type: 'texte', risque: 'sur', libelle: 'Supprimer les espaces en trop dans ces titres' } });
  }

  // ---------- Types ----------
  function itemConversion(ctx, c, apresTexte, maj) {
    return ctx.item(c.cel, { apres: apresTexte, maj });
  }

  function controlerNombres(ctx, f, colonne) {
    const nbCompte = colonne.compte;
    const n = (nbCompte.nombre || 0);
    const tn = (nbCompte['texte-nombre'] || 0);
    const identifiant = MOT_IDENTIFIANT.test(colonne.nom || '') || (nbCompte['texte-zero'] || 0) > 0;
    if (n === 0 && identifiant) return;
    const sDom = plusFrequent(colonne.cases.filter((c) => c.info.classe === 'nombre' && !c.info.calcule).map((c) => c.cel.s)).valeur;
    const sur = n > 0 && n >= tn;
    const conv = []; const ambigus = []; const inconv = []; const unites = [];
    for (const c of colonne.cases) {
      const cl = c.info.classe;
      if (cl === 'texte-nombre') {
        const infoStyle = ctx.classeur.infosStyle(c.cel.s);
        const maj = { type: 'nombre', valeur: c.info.lecture.valeur };
        if (infoStyle.texte && sDom !== null) maj.s = sDom; else if (infoStyle.texte) maj.numFmtId = 0;
        conv.push(itemConversion(ctx, c, String(c.info.lecture.valeur), maj));
      } else if (cl === 'texte-nombre-ambigu') {
        ambigus.push(itemConversion(ctx, c, String(c.info.lecture.valeur), { type: 'nombre', valeur: c.info.lecture.valeur }));
        ambigus[ambigus.length - 1].note = 'Séparateur ambigu : « ' + c.cel.valeur + ' » est lu ' + c.info.lecture.valeur + ' (pourrait être ' + String(c.cel.valeur).replace(/[.,\s]/g, '') + ').';
      } else if (cl === 'texte-unite') {
        unites.push(ctx.item(c.cel, { action: 'Retirer l’unité (« ' + c.info.unite + ' ») de la cellule et la mettre dans le titre ou dans le format de cellule.' }));
      } else if (cl === 'texte' || cl === 'texte-date' || cl === 'texte-zero') {
        inconv.push(ctx.item(c.cel, { action: 'Remplacer par un nombre, ou vider la cellule si la valeur n’existe pas.' }));
      }
    }
    const lib = decrireColonne(colonne);
    if (conv.length) ctx.ajouter({ code: 'NOMBRE-EN-TEXTE', gravite: 'important', categorie: CAT.typ, feuille: f.nom, colonne: colonne.col, titre: 'Nombres enregistrés comme du texte (' + lib + ')', detail: 'Ces valeurs ressemblent à des nombres mais sont du texte : elles sont ignorées par les SOMME, MOYENNE, tris et filtres numériques.', cellules: conv, correction: { type: 'convertir', risque: sur ? 'sur' : 'a-valider', libelle: sur ? 'Convertir en nombres' : 'Convertir en nombres (toute la colonne est en texte : à valider)' } });
    if (ambigus.length) ctx.ajouter({ code: 'NOMBRE-EN-TEXTE-AMBIGU', gravite: 'important', categorie: CAT.typ, feuille: f.nom, colonne: colonne.col, titre: 'Nombres en texte à séparateur ambigu (' + lib + ')', detail: 'Écrits avec trois chiffres après la virgule ou le point : 1,234 peut valoir 1,234 ou 1 234. À vérifier avant conversion.', cellules: ambigus, correction: { type: 'convertir', risque: 'a-valider', libelle: 'Convertir en nombres (lecture : séparateur décimal)' } });
    if (inconv.length) ctx.ajouter({ code: 'TEXTE-DANS-NOMBRES', gravite: 'important', categorie: CAT.typ, feuille: f.nom, colonne: colonne.col, titre: 'Texte dans une colonne de nombres (' + lib + ')', detail: 'Ces cellules ne sont pas des nombres alors que le reste de la colonne l’est : les totaux les ignorent.', cellules: inconv });
    if (unites.length) ctx.ajouter({ code: 'NOMBRE-AVEC-UNITE', gravite: 'mineur', categorie: CAT.typ, feuille: f.nom, colonne: colonne.col, titre: 'Nombres écrits avec une unité (' + lib + ')', detail: 'Une unité collée au nombre (€, %, kg) en fait un texte : les calculs l’ignorent.', cellules: unites });
    controlerFormatNombre(ctx, f, colonne);
  }

  /** Formats d'affichage différents dans une même colonne de nombres. */
  function controlerFormatNombre(ctx, f, colonne) {
    const nombres = colonne.cases.filter((c) => c.info.classe === 'nombre' && !c.info.calcule);
    if (nombres.length < 3) return;
    const dom = plusFrequent(nombres.map((c) => ctx.classeur.infosStyle(c.cel.s).code));
    if (dom.nb / nombres.length < ctx.seuils.majoriteFormat || dom.nb === nombres.length) return;
    const modele = nombres.find((c) => ctx.classeur.infosStyle(c.cel.s).code === dom.valeur);
    const idDom = ctx.classeur.infosStyle(modele.cel.s).numFmtId;
    const items = nombres.filter((c) => ctx.classeur.infosStyle(c.cel.s).code !== dom.valeur).map((c) => ctx.item(c.cel, { apres: 'affiché avec le format « ' + dom.valeur + ' »', maj: { type: 'format', numFmtId: idDom }, note: 'format actuel : ' + ctx.classeur.infosStyle(c.cel.s).code }));
    if (items.length) ctx.ajouter({ code: 'FORMAT-NOMBRE', gravite: 'mineur', categorie: CAT.fmt, feuille: f.nom, colonne: colonne.col, titre: 'Formats d’affichage différents (' + decrireColonne(colonne) + ')', detail: 'La plupart des nombres de la colonne sont affichés avec le format « ' + dom.valeur + ' », pas ceux-ci : décimales, séparateurs ou symboles incohérents.', cellules: items, correction: { type: 'convertir', risque: 'a-valider', libelle: 'Appliquer le format « ' + dom.valeur + ' » (seul l’affichage change, pas la valeur)' } });
  }

  /** En lisant les dates écrites en texte, tout le monde ne met pas jour et mois dans le même ordre : on décide par colonne. */
  function ordreDates(cases) {
    let jf = 0; let mf = 0; let tout = 0;
    for (const c of cases) {
      if (c.info.classe !== 'texte-date' || c.info.lecture.ordre !== 'jma') continue;
      tout += 1;
      if (c.info.lecture.p1 > 12) jf += 1;
      if (c.info.lecture.p2 > 12) mf += 1;
    }
    if (mf > 0 && jf === 0) return { ordre: 'mja', certain: true };
    if (jf > 0 && mf === 0) return { ordre: 'jma', certain: true };
    if (jf > 0 && mf > 0) return { ordre: 'jma', certain: false, conflit: true };
    return { ordre: 'jma', certain: tout === 0 };
  }

  function controlerDates(ctx, f, colonne) {
    const { ordre, certain, conflit } = ordreDates(colonne.cases);
    const lib = decrireColonne(colonne);
    const dates = colonne.cases.filter((c) => c.info.classe === 'date');
    const sDom = plusFrequent(dates.map((c) => c.cel.s)).valeur;
    const idDom = sDom !== null ? ctx.classeur.infosStyle(sDom).numFmtId : 14;
    const conv = []; const incert = []; const inconv = []; const nombres = []; const hors = [];
    const an = (s) => V().anneeDepuisSerie(s, ctx.classeur.date1904);
    for (const c of colonne.cases) {
      const cl = c.info.classe;
      if (cl === 'texte-date') {
        const serie = V().serieDepuisLecture(c.info.lecture, ordre, ctx.classeur.date1904);
        const ambigu = c.info.lecture.ambigu && !certain;
        if (serie === null || conflit && ((ordre === 'jma' && c.info.lecture.p1 <= 12 && c.info.lecture.p2 > 12))) { inconv.push(ctx.item(c.cel, { action: 'Corriger la date (jour, mois ou année impossible) ou la vider.' })); continue; }
        const it = itemConversion(ctx, c, V().dateDepuisSerie(serie, ctx.classeur.date1904) + ' (date)', { type: 'nombre', valeur: serie, ...(sDom !== null ? { s: sDom } : { numFmtId: 14 }) });
        if (ambigu) it.note = 'Jour et mois inversables : lue ' + (ordre === 'jma' ? 'jour/mois' : 'mois/jour') + '.';
        (ambigu ? incert : conv).push(it);
      } else if (cl === 'texte' || cl === 'texte-nombre-ambigu' || cl === 'texte-unite' || cl === 'texte-zero') {
        inconv.push(ctx.item(c.cel, { action: 'Remplacer par une vraie date (JJ/MM/AAAA) ou vider la cellule.' }));
      } else if ((cl === 'nombre' && !c.info.calcule) || cl === 'texte-nombre') {
        const v = cl === 'nombre' ? c.cel.valeur : c.info.lecture.valeur;
        const a = an(v);
        if (a >= ctx.seuils.anneeMin && a <= ctx.seuils.anneeMax) {
          nombres.push(ctx.item(c.cel, { apres: V().dateDepuisSerie(v, ctx.classeur.date1904) + ' (date)', maj: { type: 'nombre', valeur: v, ...(sDom !== null ? { s: sDom } : { numFmtId: 14 }) }, note: 'Nombre lu comme un numéro de série de date.' }));
        } else inconv.push(ctx.item(c.cel, { action: 'Ce nombre n’est pas une date plausible : le remplacer par une date.' }));
      } else if (cl === 'date') {
        const a = an(c.cel.valeur);
        if (!(a >= ctx.seuils.anneeMin && a <= ctx.seuils.anneeMax)) hors.push(ctx.item(c.cel, { action: 'Vérifier l’année : ' + (isNaN(a) ? '?' : a) + ' n’est pas plausible (faute de frappe ?).' }));
      }
    }
    if (conv.length) ctx.ajouter({ code: 'DATE-EN-TEXTE', gravite: 'important', categorie: CAT.typ, feuille: f.nom, colonne: colonne.col, titre: 'Dates enregistrées comme du texte (' + lib + ')', detail: 'Ces dates sont du texte : impossible de les trier chronologiquement, de calculer des écarts ou de filtrer par mois.', cellules: conv, correction: { type: 'convertir', risque: 'sur', libelle: 'Convertir en vraies dates' } });
    if (incert.length) ctx.ajouter({ code: 'DATE-EN-TEXTE-AMBIGUE', gravite: 'important', categorie: CAT.typ, feuille: f.nom, colonne: colonne.col, titre: 'Dates en texte dont jour et mois sont inversables (' + lib + ')', detail: 'Par exemple 03/04/2024 (exemple pédagogique, nodate : texte affiché) peut être le 3 avril ou le 4 mars : l’ordre jour/mois est supposé.', cellules: incert, correction: { type: 'convertir', risque: 'a-valider', libelle: 'Convertir en dates (ordre ' + (ordre === 'jma' ? 'jour/mois' : 'mois/jour') + ')' } });
    if (inconv.length) ctx.ajouter({ code: 'TEXTE-DANS-DATES', gravite: 'important', categorie: CAT.typ, feuille: f.nom, colonne: colonne.col, titre: 'Valeurs qui ne sont pas des dates dans une colonne de dates (' + lib + ')', detail: 'Ces cellules n’ont pas de date exploitable.', cellules: inconv });
    if (nombres.length) ctx.ajouter({ code: 'NOMBRE-DANS-DATES', gravite: 'important', categorie: CAT.typ, feuille: f.nom, colonne: colonne.col, titre: 'Nombres sans format de date dans une colonne de dates (' + lib + ')', detail: 'Ces cellules affichent un nombre (ex. 45364) au lieu d’une date : il manque seulement le format de date.', cellules: nombres, correction: { type: 'convertir', risque: 'a-valider', libelle: 'Afficher ces nombres comme des dates' } });
    if (hors.length) ctx.ajouter({ code: 'DATE-IMPROBABLE', gravite: 'important', categorie: CAT.typ, feuille: f.nom, colonne: colonne.col, titre: 'Dates improbables (' + lib + ')', detail: 'Dates avant ' + ctx.seuils.anneeMin + ' ou après ' + ctx.seuils.anneeMax + ' : souvent une faute de frappe sur l’année.', cellules: hors });
    controlerFormatDate(ctx, f, colonne, dates);
  }

  function controlerFormatDate(ctx, f, colonne, dates) {
    if (dates.length < 3) return;
    const dom = plusFrequent(dates.map((c) => ctx.classeur.infosStyle(c.cel.s).code));
    if (dom.nb / dates.length < ctx.seuils.majoriteFormat || dom.nb === dates.length) return;
    const modele = dates.find((c) => ctx.classeur.infosStyle(c.cel.s).code === dom.valeur);
    const idDom = ctx.classeur.infosStyle(modele.cel.s).numFmtId;
    const items = dates.filter((c) => ctx.classeur.infosStyle(c.cel.s).code !== dom.valeur).map((c) => ctx.item(c.cel, { apres: 'même date, affichée au format « ' + dom.valeur + ' »', maj: { type: 'format', numFmtId: idDom }, note: 'format actuel : ' + ctx.classeur.infosStyle(c.cel.s).code }));
    if (items.length) ctx.ajouter({ code: 'FORMAT-DATE', gravite: 'mineur', categorie: CAT.fmt, feuille: f.nom, colonne: colonne.col, titre: 'Formats de date différents (' + decrireColonne(colonne) + ')', detail: 'Les dates de la colonne ne sont pas toutes affichées de la même façon (jour/mois/année, année-mois-jour, mois en lettres…).', cellules: items, correction: { type: 'convertir', risque: 'a-valider', libelle: 'Afficher toutes les dates au format « ' + dom.valeur + ' »' } });
  }

  function controlerTexte(ctx, f, colonne) {
    const total = colonne.cases.filter((c) => c.info.classe !== 'vide' && c.info.classe !== 'espaces').length;
    const autres = colonne.cases.filter((c) => c.info.classe === 'nombre' || c.info.classe === 'date');
    if (total >= 5 && autres.length > 0 && autres.length / total <= 0.1) {
      ctx.ajouter({ code: 'NOMBRE-DANS-TEXTE', gravite: 'mineur', categorie: CAT.typ, feuille: f.nom, colonne: colonne.col, titre: 'Nombres ou dates dans une colonne de texte (' + decrireColonne(colonne) + ')', detail: 'Ces valeurs détonnent dans une colonne qui contient du texte (code, nom, libellé).', cellules: autres.map((c) => ctx.item(c.cel, { action: 'Vérifier : valeur saisie dans la mauvaise colonne, ou à écrire comme un texte.' })) });
    }
  }

  /** Variantes d'une même valeur (casse, accents) dans une colonne de catégories. */
  function controlerVariantes(ctx, f, colonne) {
    const textes = colonne.cases.filter((c) => c.info.classe === 'texte' && !c.info.calcule);
    if (textes.length < 6) return;
    const groupes = new Map();
    for (const c of textes) {
      const cle = CLE_VARIANTE(nettoyerTexte(DX.nettoyage.accents(c.cel.valeur)));
      if (!cle) continue;
      if (!groupes.has(cle)) groupes.set(cle, []);
      groupes.get(cle).push(c);
    }
    if (groupes.size > 60 || groupes.size > textes.length * 0.6) return;
    const items = [];
    for (const liste of groupes.values()) {
      const dom = plusFrequent(liste.map((c) => nettoyerTexte(DX.nettoyage.accents(c.cel.valeur))));
      if (dom.table.size < 2) continue;
      for (const c of liste) {
        const v = nettoyerTexte(DX.nettoyage.accents(c.cel.valeur));
        if (v !== dom.valeur) items.push(ctx.item(c.cel, { maj: { type: 'variante', valeur: dom.valeur }, brutAvant: undefined, apres: '« ' + dom.valeur + ' »', action: 'Harmoniser avec « ' + dom.valeur + ' » (valeur la plus fréquente de la colonne).' }));
      }
    }
    if (items.length) ctx.ajouter({ code: 'VARIANTES', gravite: 'mineur', categorie: CAT.typ, feuille: f.nom, colonne: colonne.col, titre: 'Même valeur écrite de plusieurs façons (' + decrireColonne(colonne) + ')', detail: 'Majuscules, accents ou ponctuation différents : les filtres et tableaux croisés les comptent comme des valeurs distinctes. La forme proposée est la plus fréquente de la colonne : ne cochez que ce qui doit vraiment être identique.', cellules: items, correction: { type: 'texte', risque: 'a-valider', libelle: 'Harmoniser avec l’écriture la plus fréquente', unitaire: true } });
  }

  function controlerManquants(ctx, f, colonne, zone) {
    if (ctx.seuils.ignorerManquants) return; // RG-14 : réglage « lignes partiellement complétées »
    const total = colonne.cases.length;
    const remplies = colonne.cases.filter((c) => c.info.classe !== 'vide' && c.info.classe !== 'espaces').length;
    if (!total || !remplies || remplies === total || remplies / total < ctx.seuils.remplissageMinimum) return;
    const items = colonne.cases.filter((c) => c.info.classe === 'vide').map((c) => {
      const ctxLigne = B().contexteLigne(f, c.row, colonne.col);
      return { ref: c.ref, avant: '(vide)', action: 'Renseigner la valeur manquante' + (ctxLigne ? ' (ligne de « ' + ctxLigne + ' »)' : '') + '.' };
    });
    if (items.length) ctx.ajouter({ code: 'DONNEE-MANQUANTE', gravite: 'important', categorie: CAT.don, feuille: f.nom, colonne: colonne.col, titre: 'Donnée manquante (' + decrireColonne(colonne) + ')', detail: 'La colonne est remplie à ' + Math.round(100 * remplies / total) + ' % : ces cellules vides sont probablement des oublis.', cellules: items });
  }

  function controlerColonnes(ctx, f, zone, colonnes) {
    for (const colonne of colonnes) {
      const c = colonne.compte;
      const total = (c.nombre || 0) + (c.date || 0) + (c.texte || 0) + (c['texte-nombre'] || 0) + (c['texte-nombre-ambigu'] || 0) + (c['texte-zero'] || 0) + (c['texte-unite'] || 0) + (c['texte-date'] || 0) + (c.booleen || 0);
      controlerManquants(ctx, f, colonne, zone);
      if (total < 2) continue;
      const nbNombre = (c.nombre || 0) + (c['texte-nombre'] || 0) + (c['texte-nombre-ambigu'] || 0) + (c['texte-unite'] || 0);
      const nbDate = (c.date || 0) + (c['texte-date'] || 0);
      const seuil = ctx.seuils.majoriteType;
      if (nbDate / total >= seuil && nbDate >= nbNombre) controlerDates(ctx, f, colonne);
      else if (nbNombre / total >= seuil && (c.nombre || 0) + (c['texte-nombre'] || 0) + (c['texte-nombre-ambigu'] || 0) > 0) controlerNombres(ctx, f, colonne);
      else if ((c.texte || 0) / total >= 0.8) { controlerTexte(ctx, f, colonne); controlerVariantes(ctx, f, colonne); }
    }
  }

  // ---------- Texte : espaces parasites, lignes vides, doublons ----------
  function controlerEspaces(ctx, f, zone) {
    const items = [];
    for (const c of f.cellules.values()) {
      if (c.genre !== 'texte' || c.formule || (zone.enteteRow && c.row === zone.enteteRow)) continue;
      const brut = String(c.valeur); const propre = DX.nettoyage.espaces(brut);
      if (propre === brut) continue;
      items.push(ctx.item(c, { apres: propre === '' ? '(vide)' : '« ' + propre + ' »', maj: { type: 'espaces' }, brutAvant: undefined }));
    }
    if (items.length) ctx.ajouter({ code: 'ESPACES-PARASITES', gravite: 'mineur', categorie: CAT.typ, feuille: f.nom, titre: 'Espaces ou caractères invisibles en trop', detail: 'Espaces au début, à la fin, en double, insécables ou caractères invisibles : les recherches (RECHERCHEV), les doublons et les filtres les traitent comme des valeurs différentes.', cellules: items.slice(0, 20000), correction: { type: 'texte', risque: 'sur', libelle: 'Supprimer ces espaces et caractères en trop' } });
  }

  function controlerLignes(ctx, f, zone) {
    if (!zone.entete) return;
    const vides = [];
    const remplies = new Set(zone.lignes);
    for (let r = zone.enteteRow + 1; r < zone.derniereLigne; r++) if (!remplies.has(r)) vides.push(r);
    if (vides.length && vides.length < 5000) {
      ctx.ajouter({ code: 'LIGNE-VIDE', gravite: 'mineur', categorie: CAT.don, feuille: f.nom, titre: 'Lignes vides au milieu du tableau', detail: 'Les lignes ' + DX.analyseStructure.plageLignes(vides).slice(0, 8).join(', ') + ' sont vides : un tri, un filtre ou un tableau croisé s’arrêtent à la première ligne vide.', cellules: vides.slice(0, 500).map((r) => ({ ref: 'Ligne ' + r, avant: '(vide)', action: 'Supprimer la ligne vide (clic droit sur son numéro > Supprimer), sauf si elle sépare volontairement deux tableaux.' })) });
    }
    // Une formule se compare par sa forme (=F5*2 et =F6*2 sont la même) ET son résultat : un compteur ou un cumul n'est pas un doublon.
    const vus = new Map(); const doubles = [];
    for (const row of zone.lignesTable) {
      const lig = f.lignes.get(row);
      const sig = lig.cellules.filter(B().estRemplie).map((c) => c.col + '=' + (c.formule ? '=' + DX.formules.formeRelative(c.formule.texte, c.row, c.col) + ':' + c.valeur : c.genre + ':' + c.valeur)).join('\u0001');
      if (lig.cellules.filter(B().estRemplie).length < Math.min(2, zone.colMax - zone.colMin + 1)) continue;
      if (vus.has(sig)) doubles.push({ ligne: row, modele: vus.get(sig) });
      else vus.set(sig, row);
    }
    if (doubles.length) DX.nettoyage.ajouterDoublons(ctx, f, doubles);
  }

  function* genererDonnees(ctx) {
    for (const f of ctx.classeur.feuilles) {
      const zone = B().detecterZone(f);
      if (!zone) continue;
      ctx.zones.set(f.nom, zone);
      if (ctx.options.feuillesIgnorees && ctx.options.feuillesIgnorees.has(f.nom)) continue;
      const colonnes = [];
      for (let col = zone.colMin; col <= zone.colMax; col++) { colonnes.push(lireColonne(ctx, f, zone, col)); if (col % 10 === 0) yield; }
      if (DX.nettoyage.colonneUnique(ctx, f, zone)) { DX.nettoyage.controlerAccents(ctx, f); yield; continue; }
      controlerEntetes(ctx, f, zone, colonnes); yield;
      controlerColonnes(ctx, f, zone, colonnes); yield;
      controlerEspaces(ctx, f, zone); yield;
      controlerLignes(ctx, f, zone); yield;
      DX.nettoyage.controlerAccents(ctx, f); DX.nettoyage.controlerTelephones(ctx, f, zone, colonnes); yield;
    }
  }
  function analyserDonnees(ctx) { for (const _ of genererDonnees(ctx)); }

  DX.analyseDonnees = { analyserDonnees, genererDonnees, classer, nettoyerTexte, plusFrequent };
})(typeof globalThis !== 'undefined' ? globalThis : this);
