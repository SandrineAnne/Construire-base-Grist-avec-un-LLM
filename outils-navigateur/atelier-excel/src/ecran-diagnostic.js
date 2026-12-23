// SPDX-License-Identifier: EUPL-1.2
/* Écran de l'outil : sept étapes (analyse, propositions, correction, vérification, comparaison, liste à faire, export).
 * RG-01 : le fichier reste dans le navigateur ; l'original n'est jamais modifié ; seul un téléchargement produit un nouveau fichier. */
(function (racine) {
  'use strict';
  const DX = racine.DX;
  const { h, vider, tableau, telecharger, nomSur, formaterTaille, nombre, entier } = DX.ui;
  const G = DX.config.GRAVITES;
  const $ = (s) => document.querySelector(s);

  const ETAPES = [
    { n: 1, titre: 'Analyser le fichier', court: 'Analyse' },
    { n: 2, titre: 'Voir les propositions de correction', court: 'Propositions' },
    { n: 3, titre: 'Corriger automatiquement', court: 'Correction' },
    { n: 4, titre: 'Vérifier le fichier corrigé', court: 'Vérification' },
    { n: 5, titre: 'Comparer avant et après', court: 'Comparaison' },
    { n: 6, titre: 'Corrections à faire directement dans Excel', court: 'À faire dans Excel' },
    { n: 7, titre: 'Exporter le nouveau fichier Excel', court: 'Export' },
  ];

  const etat = {
    nomFichier: '', octets: null, analyse: null, ignorees: new Set(), seuils: {}, choix: new Map(),
    corrige: null, etape: 1, filtres: { gravites: new Set(['critique', 'important', 'mineur']), feuille: '', categorie: '', texte: '' },
    occupe: false,
  };

  // ---------- Messages ----------
  function statut(texte) { $('#statut').textContent = texte; }
  function erreur(texte) {
    const z = $('#erreur'); z.hidden = !texte; z.textContent = texte || '';
  }
  function messageErreur(e) {
    if (e && e.code && /^E-/.test(e.code)) return e.message;
    console.error('Erreur technique (journal) :', e);
    const detail = e && e.message ? ' (détail technique à transmettre au référent : ' + (e.name || 'Erreur') + ' — ' + String(e.message).slice(0, 160) + (etat.phase ? ' — phase : ' + etat.phase : '') + ')' : '';
    return 'Le classeur n’a pas pu être analysé : il est peut-être très abîmé ou d’un format inhabituel. Essayez de l’ouvrir et de l’enregistrer à nouveau dans Excel, puis recommencez.' + detail;
  }
  const attendre = () => new Promise((r) => setTimeout(r, 30));

  // ---------- Navigation ----------
  function etapeDisponible(n) {
    if (n === 1) return true;
    if (n === 2 || n === 3 || n === 6) return !!etat.analyse;
    return !!etat.corrige; // 4, 5, 7
  }

  function dessinerNav() {
    const ol = vider($('#liste-etapes'));
    for (const e of ETAPES) {
      ol.appendChild(h('li', null, h('button', {
        type: 'button', 'aria-current': e.n === etat.etape ? 'step' : null, disabled: !etapeDisponible(e.n), onclick: () => aller(e.n), 'data-etape': e.n,
      }, h('span', { class: 'num', 'aria-hidden': 'true' }, e.n), h('span', { class: 'texte' }, e.court))));
    }
  }

  function aller(n, sansFocus) {
    if (!etapeDisponible(n)) return;
    etat.etape = n;
    document.querySelectorAll('.panneau').forEach((p) => { p.hidden = Number(p.dataset.etape) !== n; });
    dessinerNav();
    rendre(n);
    if (!sansFocus) { const t = $('#etape-' + n + ' h2'); if (t) t.focus(); }
  }

  function rendre(n) {
    ({ 1: rendreAnalyse, 2: rendrePropositions, 3: rendreCorrection, 4: rendreVerification, 5: rendreComparaison, 6: rendreAFaire, 7: rendreExport })[n]();
  }

  // ---------- Chargement et analyse ----------
  function cleConstat(c) {
    return [c.code, c.feuille || '', c.colonne || '', c.correction ? c.correction.type : '', c.cellules[0] ? c.cellules[0].ref : ''].join('|');
  }

  function optionsAnalyse() { return { feuillesIgnorees: etat.ignorees, seuils: etat.seuils }; }

  /** Affiche la phase en cours et le temps écoulé, et garde la trace des phases pour le détail technique. */
  function suivi(prefixe) {
    const debut = Date.now();
    return (texte) => {
      etat.phase = texte;
      statut(prefixe + texte + ' — ' + Math.round((Date.now() - debut) / 1000) + ' s. Un gros classeur peut demander une à deux minutes : ne fermez pas la page.');
    };
  }

  async function lancerAnalyse() {
    const suivre = suivi('');
    const cl = await DX.lecture.lireClasseur(etat.octets, etat.nomFichier, suivre, optionsAnalyse());
    etat.analyse = await DX.analyse.analyserAsync(cl, optionsAnalyse(), suivre);
    etat.classeur = cl; // gardé pour la correction : évite de relire et réanalyser le fichier (une fois utilisé, il est jeté)
    etat.analyse.feuillesNoms = cl.feuilles.map((f) => f.nom);
    etat.analyse.date1904 = cl.date1904;
    const anciens = etat.choix; etat.choix = new Map();
    initialiserChoix(anciens);
  }

  async function chargerFichier(fichier) {
    erreur('');
    if (!fichier) return;
    if (!/\.(xlsx|xlsm)$/i.test(fichier.name)) {
      erreur('Ce fichier n’est pas un classeur Excel récent (.xlsx ou .xlsm) : « ' + fichier.name + ' ». Ouvrez-le dans Excel et enregistrez-le au format .xlsx.');
      return;
    }
    if (fichier.size > DX.lecture.LIMITES.tailleOctets) {
      erreur('Ce fichier fait ' + formaterTaille(fichier.size) + ' : au-delà de ' + Math.round(DX.lecture.LIMITES.tailleOctets / 1048576) + ' Mo, il est trop gros pour être analysé ici. L’onglet « Découpe » peut le couper en plusieurs fichiers (en valeurs, sans les formules).');
      return;
    }
    statut('Ouverture du fichier…'); await attendre();
    try {
      etat.octets = new Uint8Array(await fichier.arrayBuffer());
      etat.nomFichier = fichier.name; etat.ignorees = new Set(); etat.choix = new Map(); etat.corrige = null;
      etat.analyse = null; etat.classeur = null; etat.attenteChoix = false;
      etat.onglets = await DX.lecture.listerOnglets(etat.octets, etat.nomFichier);
      if (etat.onglets.length >= 2) {
        etat.attenteChoix = true;
        statut('Fichier ouvert : ' + etat.onglets.length + ' onglets. Choisissez ceux à analyser, puis lancez l’analyse.');
        dessinerNav(); aller(1, true);
        return;
      }
      await analyserMaintenant();
    } catch (e) {
      etat.analyse = null; etat.octets = null; etat.attenteChoix = false; statut(''); erreur(messageErreur(e)); dessinerNav(); aller(1, true);
    }
  }

  async function analyserMaintenant() {
    erreur('');
    statut('Lecture et analyse en cours… un gros classeur peut demander une à deux minutes, ne fermez pas la page.'); await attendre();
    try {
      await lancerAnalyse();
      etat.attenteChoix = false;
      const r = etat.analyse.resume;
      statut('Analyse terminée : ' + (r.nbConstats === 0 ? 'aucun problème détecté.' : r.nbConstats + ' problème(s) détecté(s), dont ' + r.critique + ' critique(s).'));
      aller(1, true);
    } catch (e) {
      etat.analyse = null; etat.classeur = null; statut(''); erreur(messageErreur(e)); dessinerNav(); aller(1, true);
    }
  }

  /** Choix des onglets avant l'analyse (RG-16) : les onglets décochés ne sont même pas lus. */
  function rendreChoixOnglets(zone) {
    const cases = new Map();
    const bouton = h('button', { type: 'button', class: 'principal', id: 'btn-lancer', onclick: async () => {
      etat.ignorees = new Set(etat.onglets.filter((o) => !cases.get(o.nom).checked).map((o) => o.nom));
      await analyserMaintenant();
    } }, 'Lancer l’analyse');
    const maj = () => { const n = [...cases.values()].filter((c) => c.checked).length; bouton.disabled = n === 0; $('#compte-onglets').textContent = n + ' onglet(s) sur ' + etat.onglets.length + ' seront analysés.' + (n === 0 ? ' Cochez-en au moins un.' : ''); };
    const fieldset = h('fieldset', { class: 'choix-onglets' }, h('legend', null, 'Onglets à analyser'));
    for (const o of etat.onglets) {
      const c = h('input', { type: 'checkbox', checked: true, onchange: maj });
      cases.set(o.nom, c);
      fieldset.appendChild(h('label', null, c, ' ' + o.nom + (o.masquee ? ' (onglet masqué)' : '')));
    }
    const tout = (v) => () => { cases.forEach((c) => { c.checked = v; }); maj(); };
    zone.appendChild(h('p', null, h('strong', null, 'Fichier : '), etat.nomFichier + ' (' + formaterTaille(etat.octets.length) + ')'));
    zone.appendChild(h('p', { class: 'aide-etape' }, 'Les onglets décochés ne sont pas lus : l’analyse est plus rapide sur un gros classeur, et ils ne sont ni analysés ni modifiés. Les formules qui les citent ne sont pas vérifiées en profondeur.'));
    zone.appendChild(fieldset);
    zone.appendChild(h('p', { class: 'compteur', id: 'compte-onglets', role: 'status' }));
    zone.appendChild(h('div', { class: 'actions' }, bouton, h('button', { type: 'button', onclick: tout(true) }, 'Tout cocher'), h('button', { type: 'button', onclick: tout(false) }, 'Tout décocher')));
    maj();
  }

  // ---------- Étape 1 : analyse ----------
  function badge(g) { return h('span', { class: 'badge ' + g, title: G[g].aide }, G[g].symbole + ' ' + G[g].libelle); }

  function lignesCellules(c) {
    return c.cellules.map((i) => ({ ref: (i.feuille && i.feuille !== c.feuille ? i.feuille + ' ! ' : '') + i.ref, avant: i.avant || '', apres: i.apres || '', note: i.note || '' }));
  }

  function tableauCellules(c, avecApres) {
    const cols = [{ titre: 'Cellule', valeur: (l) => l.ref }, { titre: 'Valeur actuelle', valeur: (l) => l.avant }];
    if (avecApres) cols.push({ titre: 'Après correction', valeur: (l) => l.apres });
    cols.push({ titre: 'Remarque', valeur: (l) => l.note });
    return tableau('Cellules concernées : ' + c.titre, cols, lignesCellules(c), { taille: 25 });
  }

  function carteConstat(c) {
    const lib = c.cellules.length ? entier.format(c.cellules.length) + ' élément(s)' : 'fichier ou feuille entière';
    const corps = h('div', { class: 'corps' }, h('p', null, c.detail));
    if (c.cellules.length) corps.appendChild(tableauCellules(c, c.cellules.some((i) => i.apres)));
    corps.appendChild(c.correction
      ? h('p', { class: 'proposition' }, h('strong', null, 'Correction automatique possible : '), c.correction.libelle + ' ', h('span', { class: 'badge ' + (c.correction.risque === 'sur' ? 'sur' : '') }, c.correction.risque === 'sur' ? 'Sûre' : 'À valider'))
      : h('p', { class: 'proposition' }, h('strong', null, 'À corriger à la main dans Excel : '), c.consigne || 'voir la liste précise de l’étape 6.'));
    return h('details', { class: 'constat ' + c.gravite },
      h('summary', null, badge(c.gravite), h('span', { class: 'titre-constat' }, c.titre), h('span', { class: 'meta' }, (c.feuille ? 'Feuille « ' + c.feuille + ' » · ' : '') + lib + ' · ' + c.categorie)), corps);
  }

  function filtrer(constats) {
    const f = etat.filtres; const t = f.texte.trim().toLowerCase();
    return constats.filter((c) => f.gravites.has(c.gravite) && (!f.feuille || c.feuille === f.feuille) && (!f.categorie || c.categorie === f.categorie)
      && (!t || (c.titre + ' ' + c.detail + ' ' + c.code + ' ' + c.cellules.map((i) => i.ref).join(' ')).toLowerCase().indexOf(t) >= 0));
  }

  function rendreResume(a) {
    const r = a.resume;
    const carte = (cl, valeur, texte) => h('div', { class: 'carte ' + cl }, h('div', { class: 'valeur' }, entier.format(valeur)), h('div', null, texte));
    return h('div', { class: 'cartes', 'data-tuto': 'resume' },
      carte('critique', r.critique, '▲ critique(s) : Excel risque de réparer ou refuser le fichier'),
      carte('', r.important, '● important(s) : données ou calculs possiblement faux'),
      carte('mineur', r.mineur, '○ à surveiller'),
      carte('', r.corrigeables, 'problème(s) avec correction automatique proposée'));
  }

  function rendreFiltres(a) {
    const feuilles = [...new Set(a.constats.map((c) => c.feuille).filter(Boolean))];
    const gr = h('fieldset', null, h('legend', null, 'Gravité'));
    for (const g of ['critique', 'important', 'mineur']) {
      gr.appendChild(h('label', null, h('input', { type: 'checkbox', checked: etat.filtres.gravites.has(g), onchange: (e) => { e.target.checked ? etat.filtres.gravites.add(g) : etat.filtres.gravites.delete(g); rendreListe(); } }), ' ' + G[g].libelle));
    }
    const sel = (id, titre, options, cle) => h('label', null, titre, h('select', { id, onchange: (e) => { etat.filtres[cle] = e.target.value; rendreListe(); } }, h('option', { value: '' }, 'Toutes'), options.map((o) => h('option', { value: o, selected: etat.filtres[cle] === o }, o))));
    return h('div', { class: 'filtres', 'data-tuto': 'filtres' }, gr, sel('f-feuille', 'Feuille', feuilles, 'feuille'), sel('f-cat', 'Catégorie', DX.config.CATEGORIES, 'categorie'),
      h('label', null, 'Rechercher', h('input', { type: 'text', value: etat.filtres.texte, oninput: (e) => { etat.filtres.texte = e.target.value; rendreListe(); } })));
  }

  function rendreReglages() {
    const noms = etat.analyse.feuillesNoms || [];
    const feuilles = h('fieldset', null, h('legend', null, 'Feuilles à analyser'), noms.map((n) => h('label', null, h('input', { type: 'checkbox', checked: !etat.ignorees.has(n), 'data-feuille': n, onchange: (e) => { e.target.checked ? etat.ignorees.delete(n) : etat.ignorees.add(n); } }), ' ' + n + '  ')));
    const seuils = Object.assign({}, DX.config.SEUILS, etat.seuils);
    const champ = (id, titre, val, min, max) => h('label', null, titre, h('input', { type: 'number', id, value: val, min, max, step: 1 }));
    return h('details', { class: 'reglages' }, h('summary', null, 'Réglages (feuilles à ignorer, seuils)'),
      feuilles,
      h('div', { class: 'filtres' }, champ('r-min', 'Année minimale plausible', seuils.anneeMin, 1900, 2200), champ('r-max', 'Année maximale plausible', seuils.anneeMax, 1900, 2200),
        champ('r-rempl', 'Colonne « presque remplie » à partir de (%)', Math.round(seuils.remplissageMinimum * 100), 50, 100),
        h('button', { type: 'button', onclick: relancer }, 'Relancer l’analyse')));
  }

  async function relancer() {
    const lire = (id) => Number($('#' + id).value);
    etat.seuils = { anneeMin: lire('r-min'), anneeMax: lire('r-max'), remplissageMinimum: lire('r-rempl') / 100, ignorerManquants: $('#r-ignorer').checked };
    etat.corrige = null;
    statut('Nouvelle analyse en cours…'); await attendre();
    try { await lancerAnalyse(); statut((etat.seuils.ignorerManquants ? 'Données manquantes ignorées. ' : '') + 'Analyse refaite avec vos réglages : ' + etat.analyse.resume.nbConstats + ' problème(s).'); } catch (e) { erreur(messageErreur(e)); }
    aller(1, true);
  }

  function rendreListe() {
    const zone = vider($('#liste-constats'));
    const liste = filtrer(etat.analyse.constats);
    zone.appendChild(h('p', { class: 'meta', role: 'status' }, liste.length + ' problème(s) affiché(s) sur ' + etat.analyse.constats.length + '.'));
    if (!etat.analyse.constats.length) zone.appendChild(h('p', { class: 'bilan' }, 'Aucun problème détecté : le classeur est sain selon les contrôles de l’outil.'));
    for (const c of liste) zone.appendChild(carteConstat(c));
  }

  function rendreAnalyse() {
    const zone = vider($('#resultat-analyse'));
    $('#depot').classList.toggle('survol', false);
    if (!etat.analyse) { if (etat.attenteChoix) rendreChoixOnglets(zone); return; }
    const a = etat.analyse;
    zone.appendChild(h('p', null, h('strong', null, 'Fichier : '), etat.nomFichier + ' (' + formaterTaille(a.taille) + ', ' + a.nbFeuilles + ' feuille(s))'));
    zone.appendChild(rendreResume(a));
    zone.appendChild(h('div', { class: 'actions' }, h('button', { type: 'button', class: 'principal', onclick: () => aller(2) }, 'Voir les propositions de correction →')));
    zone.appendChild(h('p', null, h('label', null,
      h('input', { type: 'checkbox', id: 'r-ignorer', checked: !!etat.seuils.ignorerManquants, onchange: relancer }),
      ' Ignorer les données manquantes (lignes volontairement partiellement complétées : les cellules vides ne sont pas signalées)')));
    zone.appendChild(rendreReglages());
    zone.appendChild(rendreFiltres(a));
    zone.appendChild(h('div', { id: 'liste-constats', 'data-tuto': 'liste' }));
    rendreListe();
  }

  // ---------- Étape 2 : propositions ----------
  // ---------- Étape 2 : que nettoyer, puis quoi exactement ----------
  // Fragment inséré par build.py dans l'écran du diagnostic (il utilise ses variables : etat, h, vider, $, cleConstat…).
  // Corrections dont on peut écarter ou retenir chaque élément ; les autres s'appliquent d'un bloc.
  const PAR_ELEMENT = ['convertir', 'texte', 'accents', 'doublons', 'remplacer-formule'];
  const parElement = (c) => c.cellules.length > 0 && PAR_ELEMENT.includes(c.correction.type);
  const unitaire = (c) => !!c.correction.unitaire;
  const familleDe = (c) => DX.nettoyage.famille(c.code);
  const toutesRefs = (c) => new Set(c.cellules.map((i) => i.ref));

  /** RG-N09 : les corrections sûres sont cochées ; doublons et écritures différentes ne le sont jamais d'avance. */
  function initialiserChoix(anciens) {
    const avant = anciens.size ? etat.retenus : new Map();
    if (!anciens.size || !etat.ecartees) etat.ecartees = new Set();
    etat.retenus = new Map();
    for (const c of etat.analyse.constats) {
      if (!c.correction) continue;
      const cle = cleConstat(c);
      const coche = anciens.has(cle) ? anciens.get(cle) : c.correction.risque === 'sur';
      etat.choix.set(cle, coche);
      if (parElement(c)) etat.retenus.set(cle, avant.get(cle) || (coche && !unitaire(c) ? toutesRefs(c) : new Set()));
    }
  }

  function nbRetenus(c) {
    if (etat.ecartees.has(familleDe(c))) return 0;
    if (parElement(c)) return etat.retenus.get(cleConstat(c)).size;
    return etat.choix.get(cleConstat(c)) ? Math.max(1, c.cellules.length) : 0;
  }

  /** Les constats à appliquer, réduits aux éléments cochés. */
  function choisirCorrections(constats) {
    return constats.filter((c) => c.correction && nbRetenus(c) > 0).map((c) => {
      if (!parElement(c)) return c;
      const refs = etat.retenus.get(cleConstat(c));
      return Object.assign({}, c, { cellules: c.cellules.filter((i) => refs.has(i.ref)) });
    });
  }

  function compterChoix() {
    let nb = 0; let cellules = 0;
    for (const c of etat.analyse.constats) {
      if (!c.correction) continue;
      const n = nbRetenus(c);
      if (n) { nb += 1; cellules += n; }
    }
    return { nb, cellules };
  }

  function majCompteur() {
    const { nb, cellules } = compterChoix();
    let reste = 0;
    for (const c of etat.analyse.constats) if (c.correction && unitaire(c) && !etat.ecartees.has(familleDe(c))) reste += c.cellules.length - nbRetenus(c);
    $('#compteur-choix').textContent = nb + ' correction(s) cochée(s), ' + entier.format(cellules) + ' élément(s) modifié(s).' + (reste ? ' ' + entier.format(reste) + ' doublon(s) ou écriture(s) non coché(s) : ils resteront tels quels.' : '');
    $('#btn-appliquer').disabled = nb === 0 || etat.occupe;
  }

  function ligneProposition(c) {
    const cle = cleConstat(c); const n = c.cellules.length; const fin = parElement(c); const doublon = c.correction.type === 'doublons';
    const cases = []; const compte = h('span', { class: 'meta' });
    let caseGroupe = null;
    const coches = () => etat.retenus.get(cle);
    const rafraichir = () => {
      const k = fin ? coches().size : (etat.choix.get(cle) ? n : 0);
      if (caseGroupe) { caseGroupe.checked = fin ? k === n : !!etat.choix.get(cle); caseGroupe.indeterminate = fin && k > 0 && k < n; }
      compte.textContent = fin ? ' · ' + entier.format(k) + ' coché(s) sur ' + entier.format(n) : ' · ' + entier.format(Math.max(1, n)) + ' élément(s)';
    };
    const caseElement = (i) => {
      const nom = doublon ? 'Supprimer la ' + i.ref.toLowerCase() + ', ' + (i.note || '') : 'Modifier ' + i.ref + ' : ' + (i.avant || '') + ' devient ' + (i.apres || '');
      const x = h('input', { type: 'checkbox', checked: coches().has(i.ref), 'aria-label': nom, 'data-ref': i.ref, onchange: (e) => { if (e.target.checked) coches().add(i.ref); else coches().delete(i.ref); etat.choix.set(cle, coches().size > 0); rafraichir(); majCompteur(); } });
      cases.push(x);
      return x;
    };
    const titre = [h('strong', null, c.correction.libelle), ' ', h('span', { class: 'badge ' + (c.correction.risque === 'sur' ? 'sur' : '') }, unitaire(c) ? 'Un par un' : (c.correction.risque === 'sur' ? 'Sûre' : 'À valider')),
      h('br'), h('span', { class: 'meta' }, c.titre + (c.feuille ? ' · feuille « ' + c.feuille + ' »' : '')), compte];
    let tete;
    if (unitaire(c)) tete = h('p', { class: 'liste-corr' }, h('span', null, titre));
    else {
      caseGroupe = h('input', { type: 'checkbox', id: 'cc-' + c.id, onchange: (e) => {
        const v = e.target.checked; etat.choix.set(cle, v);
        if (fin) { etat.retenus.set(cle, v ? toutesRefs(c) : new Set()); cases.forEach((x) => { x.checked = v; }); }
        rafraichir(); majCompteur();
      } });
      tete = h('label', { for: 'cc-' + c.id, class: 'liste-corr' }, caseGroupe, h('span', null, titre));
    }
    let detail = null;
    if (n) {
      const colonnes = doublon
        ? [{ titre: 'Supprimer', valeur: caseElement }, { titre: 'Ligne', valeur: (i) => i.ref }, { titre: 'Contenu', valeur: (i) => i.avant || '' }, { titre: 'Remarque', valeur: (i) => i.note || '' }]
        : (fin ? [{ titre: 'Appliquer', valeur: caseElement }] : []).concat([{ titre: 'Cellule', valeur: (i) => i.ref }, { titre: 'Valeur actuelle', valeur: (i) => i.avant || '' }, { titre: 'Après correction', valeur: (i) => i.apres || '' }, { titre: 'Remarque', valeur: (i) => i.note || '' }]);
      detail = h('details', { open: unitaire(c) }, h('summary', null, unitaire(c) ? 'Choisir un par un' : (fin ? 'Voir les éléments avant / après et en écarter' : 'Voir les éléments avant / après')),
        tableau('Éléments concernés : ' + c.titre, colonnes, c.cellules, { taille: 25 }));
    }
    rafraichir();
    return h('div', { class: 'constat ' + c.gravite, style: 'padding:6px 12px' }, tete, detail);
  }

  /** La liste est redessinée : le clavier doit rester sur le bouton actionné. */
  function cocher(filtre, toutVider, action) {
    for (const c of etat.analyse.constats) {
      if (!c.correction) continue;
      if (unitaire(c) && !toutVider) continue;
      const v = filtre(c); etat.choix.set(cleConstat(c), v);
      if (parElement(c)) etat.retenus.set(cleConstat(c), v ? toutesRefs(c) : new Set());
    }
    rendrePropositions();
    document.querySelector('#propositions [data-action="' + action + '"]').focus();
  }

  /** RG-N10 : la personne choisit d'abord les familles de données à nettoyer. */
  function blocFamilles() {
    const constats = etat.analyse.constats;
    const bloc = h('fieldset', { class: 'familles' }, h('legend', null, 'Que voulez-vous nettoyer ?'), h('p', { class: 'meta' }, 'Décochez une famille pour la laisser de côté : rien n’y sera modifié.'));
    if (constats.some((c) => c.code === 'UNE-SEULE-COLONNE')) bloc.appendChild(h('p', { class: 'proposition' }, h('strong', null, 'Une feuille tient dans une seule colonne. '), 'Ses doublons, dates et espaces ne sont pas encore contrôlés : répartissez les colonnes, téléchargez le fichier, puis analysez-le à nouveau.'));
    for (const f of DX.nettoyage.FAMILLES) {
      const siennes = constats.filter((c) => DX.nettoyage.famille(c.code) === f.id);
      const auto = siennes.filter((c) => c.correction); const main = siennes.filter((c) => !c.correction);
      if (!siennes.length && !f.toujours) continue;
      if (f.id === 'fichier' && !auto.length) continue;
      const n = auto.reduce((s, c) => s + Math.max(1, c.cellules.length), 0);
      const nbMain = main.reduce((s, c) => s + Math.max(1, c.cellules.length), 0);
      let texte = 'rien trouvé';
      if (n) texte = entier.format(n) + (f.id === 'doublons' ? ' ligne(s)' : ' élément(s)') + (auto.some(unitaire) ? ', à cocher un par un' : '') + (nbMain ? ' ; ' + entier.format(nbMain) + ' autre(s) à traiter à la main' : '');
      else if (nbMain) texte = entier.format(nbMain) + ' trouvé(s), à traiter à la main (étape 6)';
      const x = h('input', { type: 'checkbox', 'data-famille': f.id, checked: n > 0 && !etat.ecartees.has(f.id), disabled: n === 0, onchange: (e) => {
        if (e.target.checked) etat.ecartees.delete(f.id); else etat.ecartees.add(f.id);
        rendrePropositions(); document.querySelector('[data-famille="' + f.id + '"]').focus();
      } });
      bloc.appendChild(h('label', null, x, h('span', null, h('strong', null, f.nom), ' : ' + texte)));
    }
    return bloc;
  }

  function rendrePropositions() {
    const zone = vider($('#propositions'));
    const avec = etat.analyse.constats.filter((c) => c.correction);
    const sans = etat.analyse.constats.filter((c) => !c.correction);
    zone.appendChild(blocFamilles());
    zone.appendChild(h('div', { class: 'actions' },
      h('button', { type: 'button', 'data-action': 'sures', onclick: () => cocher((c) => c.correction.risque === 'sur', false, 'sures') }, 'Cocher les corrections sûres'),
      h('button', { type: 'button', 'data-action': 'tout', onclick: () => cocher(() => true, false, 'tout') }, 'Tout cocher, sauf le « un par un »'),
      h('button', { type: 'button', 'data-action': 'rien', onclick: () => cocher(() => false, true, 'rien') }, 'Tout décocher')));
    zone.appendChild(h('p', { class: 'compteur', id: 'compteur-choix', role: 'status' }));
    if (!avec.length) zone.appendChild(h('p', null, 'Aucune correction automatique n’est possible sur ce fichier : tout est à faire à la main (étape 6).'));
    for (const c of avec) if (!etat.ecartees.has(familleDe(c))) zone.appendChild(ligneProposition(c));
    zone.appendChild(h('p', { class: 'proposition' }, h('strong', null, entier.format(sans.length) + ' problème(s) n’ont pas de correction automatique'), ' : ils demandent une décision de votre part (valeur manquante, formule à reprendre…). Ils sont listés précisément à l’étape 6.'));
    zone.appendChild(h('div', { class: 'actions' }, h('button', { type: 'button', class: 'principal', id: 'btn-vers-3', onclick: () => aller(3) }, 'Passer à la correction →')));
    majCompteur();
  }

  // ---------- Étape 3 : correction ----------
  async function appliquer() {
    if (etat.occupe) return;
    etat.occupe = true; $('#btn-appliquer').disabled = true;
    erreur(''); statut('Correction en cours…'); await attendre();
    try {
      const suivre = suivi('Correction : ');
      let cl = etat.classeur; let an = etat.analyse;
      etat.classeur = null; // la correction modifie ce classeur : il ne servira qu'une fois
      if (!cl) {
        cl = await DX.lecture.lireClasseur(etat.octets, etat.nomFichier, suivre, optionsAnalyse());
        an = await DX.analyse.analyserAsync(cl, optionsAnalyse(), suivre);
      }
      suivre('application des corrections'); await attendre();
      const choisis = choisirCorrections(an.constats);
      const { journal, lignesSupprimees } = DX.correction.appliquer(cl, choisis);
      suivre('écriture du fichier corrigé'); await attendre();
      const octets = await DX.correction.exporter(cl);
      cl = null; // libère la mémoire avant la relecture de vérification
      const verif = suivi('Deuxième vérification : ');
      await attendre();
      const nom = nomCorrige();
      const cl2 = await DX.lecture.lireClasseur(octets, nom, verif, optionsAnalyse());
      const apres = await DX.analyse.analyserAsync(cl2, optionsAnalyse(), verif);
      apres.feuillesNoms = cl2.feuilles.map((f) => f.nom);
      etat.corrige = { octets, nom, apres, journal, comparaison: DX.comparaison.comparer(DX.nettoyage.decaler(an, lignesSupprimees), apres, journal), nbChoisis: choisis.length };
      statut('Corrections appliquées : ' + journal.length + ' modification(s). Vérification terminée : ' + apres.resume.nbConstats + ' problème(s) restant(s).');
    } catch (e) { erreur(messageErreur(e)); statut(''); }
    etat.occupe = false;
    aller(3, true);
  }

  function nomCorrige() {
    const m = /^(.*?)(\.(?:xlsx|xlsm))$/i.exec(etat.nomFichier);
    return nomSur((m ? m[1] : etat.nomFichier) + '_corrigé') + (m ? m[2].toLowerCase() : '.xlsx');
  }

  function rendreCorrection() {
    const zone = vider($('#resultat-correction'));
    const { nb } = compterChoix();
    $('#btn-appliquer').disabled = nb === 0 || etat.occupe;
    $('#resume-choix').textContent = nb ? nb + ' correction(s) cochée(s) seront appliquées à une copie du fichier. Votre fichier d’origine ne bouge pas.' : 'Aucune correction n’est cochée : retournez à l’étape 2.';
    const c = etat.corrige;
    if (!c) return;
    const parType = {};
    for (const j of c.journal) parType[j.code] = (parType[j.code] || 0) + 1;
    zone.appendChild(h('p', { class: 'bilan' }, entier.format(c.journal.length) + ' modification(s) effectuée(s).'));
    zone.appendChild(h('ul', null, Object.entries(parType).map(([code, n]) => h('li', null, code + ' : ' + n))));
    if (c.journal.length) {
      zone.appendChild(tableau('Détail des modifications (cellule par cellule)', [{ titre: 'Feuille', valeur: (l) => l.feuille }, { titre: 'Cellule', valeur: (l) => l.ref }, { titre: 'Avant', valeur: (l) => l.avant }, { titre: 'Après', valeur: (l) => l.apres }], c.journal, { taille: 50 }));
    }
    zone.appendChild(h('div', { class: 'actions' }, h('button', { type: 'button', class: 'principal', onclick: () => aller(4) }, 'Voir la deuxième vérification →')));
  }

  // ---------- Étape 4 : vérification ----------
  function rendreVerification() {
    const zone = vider($('#resultat-verification'));
    const c = etat.corrige; const r = c.apres.resume; const av = etat.analyse.resume;
    const critiques = r.critique === 0;
    zone.appendChild(h('p', { class: 'bilan' }, critiques ? '✔ Le fichier corrigé ne présente plus aucun problème critique.' : '▲ Il reste ' + r.critique + ' problème(s) critique(s) dans le fichier corrigé.'));
    zone.appendChild(h('p', null, 'Cette vérification relit le nouveau fichier tel qu’il sera téléchargé (et non celui qui est en mémoire) puis refait toute l’analyse.'));
    zone.appendChild(tableau('Problèmes avant et après correction', [{ titre: 'Gravité', valeur: (l) => l.g }, { titre: 'Avant', num: true, valeur: (l) => l.a }, { titre: 'Après', num: true, valeur: (l) => l.b }],
      [{ g: '▲ Critique', a: av.critique, b: r.critique }, { g: '● Important', a: av.important, b: r.important }, { g: '○ À surveiller', a: av.mineur, b: r.mineur }, { g: 'Total', a: av.nbConstats, b: r.nbConstats }], { taille: 10 }));
    if (c.comparaison.nouveaux.length) {
      zone.appendChild(h('p', { class: 'proposition' }, h('strong', null, '⚠ ' + c.comparaison.nouveaux.length + ' point(s) nouveau(x) sont apparus après correction : '), 'à examiner avant de diffuser le fichier (étape 5).'));
    }
    const restants = c.apres.constats.filter((x) => x.gravite !== 'mineur');
    if (restants.length) { zone.appendChild(h('h3', null, 'Problèmes critiques et importants restants')); for (const x of restants) zone.appendChild(carteConstat(x)); }
    zone.appendChild(h('div', { class: 'actions' }, h('button', { type: 'button', class: 'principal', onclick: () => aller(5) }, 'Comparer avant et après →')));
  }

  // ---------- Étape 5 : comparaison ----------
  function rendreComparaison() {
    const zone = vider($('#resultat-comparaison'));
    const cmp = etat.corrige.comparaison;
    zone.appendChild(h('div', { class: 'cartes' },
      h('div', { class: 'carte' }, h('div', { class: 'valeur' }, entier.format(cmp.resolus.length)), h('div', null, 'élément(s) corrigé(s) ou disparus')),
      h('div', { class: 'carte critique' }, h('div', { class: 'valeur' }, entier.format(cmp.restants.length)), h('div', null, 'élément(s) toujours à traiter')),
      h('div', { class: 'carte mineur' }, h('div', { class: 'valeur' }, entier.format(cmp.nouveaux.length)), h('div', null, 'nouveau(x) point(s) apparus'))));
    const inexpliques = cmp.feuilles.filter((f) => f.ecartInexplique !== 0 || f.cellulesPerdues > 0);
    zone.appendChild(h('p', { class: 'bilan' }, inexpliques.length ? '⚠ Écart inexpliqué sur ' + inexpliques.length + ' feuille(s) : à contrôler ci-dessous.' : '✔ Rapprochement chiffré : aucune cellule perdue, aucun écart inexpliqué sur les sommes.'));
    zone.appendChild(tableau('Contrôle d’intégrité par feuille (RG-09)', [
      { titre: 'Feuille', valeur: (l) => l.nom }, { titre: 'Cellules remplies avant', num: true, valeur: (l) => entier.format(l.avant.remplies) }, { titre: 'après', num: true, valeur: (l) => entier.format(l.apres.remplies) },
      { titre: 'Formules avant', num: true, valeur: (l) => entier.format(l.avant.formules) }, { titre: 'après', num: true, valeur: (l) => entier.format(l.apres.formules) },
      { titre: 'Somme des nombres avant', num: true, valeur: (l) => nombre.format(l.avant.sommeNombres) }, { titre: 'Effet des conversions', num: true, valeur: (l) => nombre.format(l.effetConversions) },
      { titre: 'Somme attendue', num: true, valeur: (l) => nombre.format(l.sommeAttendue) }, { titre: 'Somme après', num: true, valeur: (l) => nombre.format(l.apres.sommeNombres) }, { titre: 'Écart inexpliqué', num: true, valeur: (l) => nombre.format(l.ecartInexplique) },
    ], cmp.feuilles, { taille: 30 }));
    zone.appendChild(h('h3', null, 'Cellules modifiées'));
    zone.appendChild(cmp.journal.length ? tableau('Avant / après, cellule par cellule', [{ titre: 'Feuille', valeur: (l) => l.feuille }, { titre: 'Cellule', valeur: (l) => l.ref }, { titre: 'Avant', valeur: (l) => l.avant }, { titre: 'Après', valeur: (l) => l.apres }], cmp.journal, { taille: 100 }) : h('p', null, 'Aucune cellule modifiée.'));
    if (cmp.nouveaux.length) {
      zone.appendChild(h('h3', null, 'Points nouveaux après correction'));
      zone.appendChild(tableau('À examiner', [{ titre: 'Problème', valeur: (l) => l.constat.titre }, { titre: 'Élément', valeur: (l) => l.cle.split('|').slice(1).join(' · ') }], cmp.nouveaux, { taille: 30 }));
    }
    zone.appendChild(h('div', { class: 'actions' }, h('button', { type: 'button', class: 'principal', onclick: () => aller(6) }, 'Voir ce qui reste à faire dans Excel →')));
  }

  // ---------- Étape 6 : à faire dans Excel ----------
  function rendreAFaire() {
    const zone = vider($('#resultat-afaire'));
    const source = etat.corrige ? etat.corrige.apres : etat.analyse;
    const lignes = DX.comparaison.listeAFaire(source);
    zone.appendChild(h('p', { class: 'aide-etape' }, etat.corrige ? 'Liste établie sur le fichier corrigé : ce qui reste à faire à la main une fois les corrections automatiques appliquées.' : 'Liste établie sur le fichier d’origine, avant toute correction automatique.'));
    zone.appendChild(h('div', { class: 'actions' },
      h('button', { type: 'button', class: 'principal', onclick: () => exporterCsv(lignes) }, 'Télécharger la liste (CSV pour Excel)'),
      h('button', { type: 'button', onclick: () => copierListe(lignes) }, 'Copier la liste'),
      h('button', { type: 'button', onclick: () => window.print() }, 'Imprimer')));
    zone.appendChild(h('p', { class: 'meta' }, mentionProduit()));
    zone.appendChild(h('p', { class: 'meta no-print' }, 'La liste reprend des extraits de votre classeur : traitez-la comme lui (ne la diffusez pas hors de votre organisation si le classeur contient des données de personnes).'));
    if (!lignes.length) { zone.appendChild(h('p', { class: 'bilan' }, 'Rien à faire à la main : aucun problème restant.')); return; }
    zone.appendChild(tableau('Gestes à faire dans Excel (' + entier.format(lignes.length) + ')', [
      { titre: 'Feuille', valeur: (l) => l.feuille }, { titre: 'Cellule', valeur: (l) => l.cellule }, { titre: 'Gravité', valeur: (l) => l.gravite },
      { titre: 'Problème', valeur: (l) => l.probleme }, { titre: 'Valeur actuelle', valeur: (l) => l.valeur }, { titre: 'À faire', valeur: (l) => l.action },
    ], lignes, { taille: 100 }));
  }

  /** Mention de traçabilité : quel outil, quelle version, quand, à partir de quel fichier. */
  function mentionProduit() {
    return 'Produit avec Diagnostic de classeur Excel v' + racine.APP_VERSION + ' le ' + new Date().toLocaleDateString('fr-FR') + ' à partir de « ' + etat.nomFichier + ' ». Propositions à vérifier.';
  }

  function exporterCsv(lignes) {
    const nom = nomSur(etat.nomFichier.replace(/\.[^.]+$/, '') + '_a-faire-dans-Excel') + '.csv';
    const trace = DX.comparaison.neutraliser(mentionProduit());
    telecharger(DX.comparaison.versCsv(lignes) + '"' + trace.replace(/"/g, '""') + '"\r\n', nom, 'text/csv;charset=utf-8');
    statut('Liste téléchargée : « ' + nom + ' » (dossier Téléchargements de votre navigateur). Elle s’ouvre avec Excel.');
  }

  async function copierListe(lignes) {
    const texte = lignes.map((l) => [l.feuille, l.cellule, l.gravite, l.probleme, l.valeur, l.action].join('\t')).join('\n');
    try { await navigator.clipboard.writeText(DX.comparaison.neutraliser('') + texte); statut('Liste copiée (' + lignes.length + ' ligne(s)) : collez-la dans Excel avec Ctrl + V.'); } catch (e) {
      statut('La copie n’a pas fonctionné sur ce poste : utilisez « Télécharger la liste (CSV pour Excel) ».');
    }
  }

  // ---------- Étape 7 : export ----------
  function rendreExport() {
    const zone = vider($('#resultat-export')); const c = etat.corrige;
    zone.appendChild(h('p', null, 'Le nouveau fichier contient toutes les corrections cochées (' + c.journal.length + ' modification(s)). Mises en forme, graphiques et macros du fichier d’origine sont conservés ; votre fichier d’origine n’est jamais modifié.'));
    zone.appendChild(h('p', { class: 'bilan' }, c.apres.resume.critique === 0 ? '✔ Aucun problème critique dans ce fichier.' : '▲ Il reste ' + c.apres.resume.critique + ' problème(s) critique(s) : voyez l’étape 4 avant de le diffuser.'));
    zone.appendChild(h('div', { class: 'actions' },
      h('button', { type: 'button', class: 'principal', 'data-tuto': 'telecharger', onclick: () => {
        telecharger(c.octets, c.nom, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet');
        statut('Fichier téléchargé : « ' + c.nom + ' » (' + formaterTaille(c.octets.length) + '), dans le dossier Téléchargements de votre navigateur.');
      } }, 'Télécharger « ' + c.nom + ' »'),
      h('button', { type: 'button', onclick: () => aller(6) }, 'Retour à la liste à faire dans Excel')));
    if (/\.xlsm$/i.test(c.nom)) zone.appendChild(h('p', { class: 'meta' }, 'Ce classeur contient des macros : elles sont conservées sans être modifiées.'));
  }

  // ---------- Démarrage ----------
  function brancherDepot() {
    const depot = $('#depot'); const champ = $('#fichier');
    champ.addEventListener('change', () => { chargerFichier(champ.files[0]); champ.value = ''; });
    ['dragenter', 'dragover'].forEach((ev) => depot.addEventListener(ev, (e) => { e.preventDefault(); depot.classList.add('survol'); }));
    ['dragleave', 'drop'].forEach((ev) => depot.addEventListener(ev, (e) => { e.preventDefault(); depot.classList.remove('survol'); }));
    depot.addEventListener('drop', (e) => chargerFichier(e.dataTransfer.files[0]));
    $('#btn-appliquer').addEventListener('click', appliquer);
  }

  function demarrer() {
    DX.xml.configurer({
      analyser: (t) => new DOMParser().parseFromString(t, 'application/xml'),
      serialiser: (d) => new XMLSerializer().serializeToString(d),
    });
    $('#v').textContent = racine.APP_VERSION; $('#dv').textContent = DX.ui.dateFr(racine.APP_DATE_VERSION);
    brancherDepot(); dessinerNav(); aller(1, true);
  }

  DX.app = { demarrer, aller, etat, charger: chargerFichier };
  document.addEventListener('DOMContentLoaded', demarrer);
})(typeof globalThis !== 'undefined' ? globalThis : this);
