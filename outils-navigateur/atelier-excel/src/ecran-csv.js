// SPDX-License-Identifier: EUPL-1.2
/* Écran « Importer un CSV ». RG-01 : tout ce qui vient du fichier est inséré comme du texte ; l'original n'est jamais modifié. */
(function (racine) {
  'use strict';
  const DX = racine.DX;
  const { h, vider, tableau, telecharger, formaterTaille, entier, nomSur } = DX.ui;
  const C = DX.csv;
  const $ = (s) => document.querySelector(s);
  const XLSX = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet';
  const NOM_SEP = { ';': 'Point-virgule ( ; )', ',': 'Virgule ( , )', '\t': 'Tabulation', '|': 'Barre verticale ( | )' };
  const etat = { octets: null, nom: '', taille: 0, examen: null, types: [], occupe: false, resultat: null };

  const statut = (t) => { $('#c-statut').textContent = t; };
  function erreur(t) { const z = $('#c-erreur'); z.hidden = !t; z.textContent = t || ''; }
  function message(e) {
    if (e && e.code && /^E-/.test(e.code)) return e.message;
    console.error('Erreur technique (journal) :', e);
    return 'La conversion n’a pas abouti : aucun fichier n’a été produit. (détail technique à transmettre au référent : ' + String((e && e.message) || e).slice(0, 160) + ')';
  }
  const attendre = () => new Promise((r) => setTimeout(r, 30));
  function occuper(oui) { etat.occupe = oui; for (const el of document.querySelectorAll('#outil-csv input, #outil-csv select, #c-convertir')) el.disabled = oui; }

  async function charger(fichier) {
    if (!fichier || etat.occupe) return;
    erreur(''); vider($('#c-reglages')); vider($('#c-resultat')); etat.examen = null; etat.resultat = null;
    if (!/\.(csv|txt|tsv)$/i.test(fichier.name)) { statut(''); erreur('Cette tuile attend un fichier .csv, .txt ou .tsv : « ' + fichier.name + ' » n’en est pas un.'); return; }
    if (fichier.size > C.LIMITES.tailleOctets) { statut(''); erreur('Ce fichier fait ' + formaterTaille(fichier.size) + ' : au-delà de ' + Math.round(C.LIMITES.tailleOctets / 1048576) + ' Mo, cet outil ne le convertit pas.'); return; }
    occuper(true); statut('Lecture du fichier…'); await attendre();
    try {
      etat.octets = new Uint8Array(await fichier.arrayBuffer()); etat.nom = fichier.name; etat.taille = fichier.size;
    } catch (e) { occuper(false); statut(''); erreur(message(e)); return; }
    occuper(false);
    await lire({});
  }

  async function lire(options) {
    erreur(''); vider($('#c-resultat')); etat.resultat = null; occuper(true); statut('Analyse des colonnes…'); await attendre();
    try {
      etat.examen = C.examiner(etat.octets, options);
      etat.types = etat.examen.colonnes.map((c) => c.type);
      rendre();
      statut('Fichier lu. Vérifiez le type de chaque colonne, puis créez le classeur.');
    } catch (e) { vider($('#c-reglages')); etat.examen = null; statut(''); erreur(message(e)); }
    occuper(false);
  }

  const relire = async (changement, idFocus) => {
    const x = etat.examen;
    await lire(Object.assign({ sep: x.sep, titres: x.titres, reparer: x.reparer }, changement));
    const el = idFocus && $(idFocus); if (el) el.focus();
  };

  function alertes() {
    const x = etat.examen; const forts = []; const infos = [];
    if (x.largeur === 1) forts.push('Tout le fichier tient sur une seule colonne : vérifiez le séparateur.');
    if (x.irregulieres.length) forts.push(entier.format(x.irregulieres.length) + ' ligne(s) n’ont pas le même nombre de colonnes que la première (ligne ' + x.irregulieres.slice(0, 5).join(', ') + (x.irregulieres.length > 5 ? '…' : '') + ') : leurs valeurs sont peut-être décalées.');
    if (x.guillemetsOuverts) forts.push(entier.format(x.guillemetsOuverts) + ' guillemet(s) jamais refermé(s) : pris comme des caractères ordinaires. Vérifiez ces lignes.');
    if (x.perdus) forts.push(entier.format(x.perdus) + ' caractère(s) « � » : ils étaient déjà perdus dans le fichier reçu, je ne peux pas les retrouver. Demandez un nouvel export.');
    if (x.multiLignes) infos.push(entier.format(x.multiLignes) + ' champ(s) contiennent un retour à la ligne : ils restent dans une seule cellule.');
    if (x.vides) infos.push(entier.format(x.vides) + ' ligne(s) vide(s) conservée(s).');
    if (x.controle) infos.push(entier.format(x.controle) + ' caractère(s) invisible(s) interdit(s) par Excel retiré(s).');
    return { forts, infos };
  }

  function rendre() {
    const zone = vider($('#c-reglages')); const x = etat.examen;
    const donnees = x.lignes.length - (x.titres ? 1 : 0);
    zone.appendChild(h('p', null, h('strong', null, 'Fichier : '), etat.nom + ' (' + formaterTaille(etat.taille) + ') · encodage reconnu : ' + x.encodage));
    zone.appendChild(h('p', { class: 'bilan' }, entier.format(Math.max(0, donnees)) + ' ligne(s) de données, ' + entier.format(x.largeur) + ' colonne(s)'));
    const separateurs = C.SEPARATEURS.indexOf(x.sep) >= 0 ? C.SEPARATEURS : C.SEPARATEURS.concat([x.sep]);
    const champs = h('div', { class: 'filtres' },
      h('label', null, 'Séparateur de colonnes', h('select', { id: 'c-sep', onchange: (e) => relire({ sep: e.target.value }, '#c-sep') },
        separateurs.map((s) => h('option', { value: s, selected: s === x.sep }, NOM_SEP[s] || s)))),
      h('fieldset', null, h('legend', { class: 'sr' }, 'Options de lecture'),
        h('label', { class: 'case' }, h('input', { type: 'checkbox', id: 'c-titres', checked: x.titres, onchange: (e) => relire({ titres: e.target.checked }, '#c-titres') }), ' La première ligne contient les titres'),
        x.reparations ? h('label', { class: 'case' }, h('input', { type: 'checkbox', id: 'c-reparer', checked: x.reparer, onchange: (e) => relire({ reparer: e.target.checked }, '#c-reparer') }), ' Réparer les accents cassés (' + entier.format(x.reparations) + ')') : null));
    zone.appendChild(champs);
    if (x.reparations) zone.appendChild(h('p', { class: 'meta' }, 'Accents : ' + x.exemplesReparation.map(([a, b]) => '« ' + a + ' » → « ' + b + ' »').join(' · ')));
    const a = alertes();
    if (a.forts.length) zone.appendChild(h('div', { class: 'alerte' }, h('h3', null, '▲ À vérifier'), h('ul', null, a.forts.map((t) => h('li', null, t)))));
    if (a.infos.length) zone.appendChild(h('div', { class: 'proposition' }, h('ul', null, a.infos.map((t) => h('li', null, t)))));

    const nomColonne = (i) => x.colonnes[i].titre || 'Colonne ' + (i + 1);
    zone.appendChild(tableau('Type de chaque colonne (en cas de doute, laissez « Texte » : rien n’est modifié)', [
      { titre: 'Colonne', valeur: (i) => nomColonne(i) },
      { titre: 'Exemples', valeur: (i) => x.colonnes[i].exemples.join(' · ') },
      { titre: 'Type', valeur: (i) => h('select', { id: 'c-type-' + i, 'aria-label': 'Type de la colonne ' + nomColonne(i), onchange: (e) => { etat.types[i] = e.target.value; vider($('#c-resultat')); } },
        [['texte', 'Texte'], ['nombre', 'Nombre'], ['date', 'Date']].map(([v, t]) => h('option', { value: v, selected: etat.types[i] === v }, t))) },
      { titre: 'Pourquoi', valeur: (i) => h('span', { class: x.colonnes[i].aVerifier ? 'fort' : '' }, (x.colonnes[i].aVerifier ? '▲ ' : '') + x.colonnes[i].raison) },
    ], x.colonnes.map((c, i) => i), { taille: 50 }));

    const debut = x.titres ? 1 : 0;
    const apercu = x.lignes.slice(debut, debut + 8);
    const nbCol = Math.min(x.largeur, 12);
    if (apercu.length) zone.appendChild(tableau('Aperçu des premières lignes' + (x.largeur > nbCol ? ' (12 premières colonnes)' : ''),
      Array.from({ length: nbCol }, (_, c) => ({ titre: nomColonne(c), valeur: (l) => l[c] || '' })), apercu, { taille: 8 }));
    zone.appendChild(h('div', { class: 'actions' }, h('button', { type: 'button', class: 'principal', id: 'c-convertir', onclick: convertir }, 'Créer le classeur Excel')));
  }

  async function convertir() {
    if (etat.occupe || !etat.examen) return;
    erreur(''); vider($('#c-resultat')); occuper(true); statut('Création du classeur…'); await attendre();
    try {
      const nomBase = etat.nom.replace(/\.[^.]*$/, '');
      const r = await C.fabriquer(etat.examen, etat.types, nomBase);
      statut('Contrôle du fichier produit…'); await attendre();
      const relu = await C.verifier(r.octets);
      if (relu.cellules !== r.cellules || relu.empreinte !== r.empreinte) throw new DX.xml.ErreurDiag('E-CSV-07', 'Contrôle en échec : le classeur produit ne contient pas exactement les valeurs attendues. Aucun fichier n’est proposé.');
      etat.resultat = { octets: r.octets, nom: nomSur(nomBase) + '.xlsx' };
      rendreResultat(r);
      statut('Classeur créé et contrôlé.');
    } catch (e) { statut(''); erreur(message(e)); }
    occuper(false);
  }

  function rendreResultat(r) {
    const zone = vider($('#c-resultat')); const res = etat.resultat; const x = etat.examen;
    zone.appendChild(h('p', { class: 'bilan' }, '✔ Contrôle réussi : ' + entier.format(r.cellules) + ' cellules relues dans le classeur, identiques à ce qui devait être écrit.'));
    const refus = r.nonConverties.map((n, i) => [n, i]).filter(([n]) => n);
    if (refus.length) zone.appendChild(h('div', { class: 'alerte' }, h('h3', null, '▲ Valeurs gardées en texte pour ne pas les abîmer'), h('ul', null, refus.map(([n, i]) => h('li', null, (x.colonnes[i].titre || 'Colonne ' + (i + 1)) + ' : ' + entier.format(n) + ' valeur(s)')))));
    const fichier = () => new File([res.octets], res.nom, { type: XLSX });
    zone.appendChild(h('div', { class: 'actions' },
      h('button', { type: 'button', class: 'principal', id: 'c-telecharger', onclick: () => { telecharger(res.octets, res.nom, XLSX); statut('Téléchargé : « ' + res.nom + ' » (' + formaterTaille(res.octets.length) + '), dans le dossier Téléchargements.'); } }, 'Télécharger « ' + res.nom + ' »'),
      h('button', { type: 'button', id: 'c-diagnostiquer', onclick: () => { DX.outils.ouvrir('diagnostic', true); DX.app.charger(fichier()); } }, 'Diagnostiquer ce classeur'),
      h('button', { type: 'button', id: 'c-decouper', onclick: () => { DX.outils.ouvrir('decoupe', true); DX.outils.chargerDecoupe(fichier()); } }, 'Découper ce classeur')));
  }

  function demarrer() { DX.outils.brancherDepot('#c-depot', '#c-fichier', charger); }
  document.addEventListener('DOMContentLoaded', demarrer);
})(typeof globalThis !== 'undefined' ? globalThis : this);
