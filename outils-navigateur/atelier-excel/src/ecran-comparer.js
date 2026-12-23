// SPDX-License-Identifier: EUPL-1.2
/* Écran « Comparer deux fichiers ». RG-01 : tout ce qui vient des classeurs est inséré comme du texte. */
(function (racine) {
  'use strict';
  const DX = racine.DX;
  const { h, vider, tableau, telecharger, formaterTaille, entier } = DX.ui;
  const C = DX.deuxFichiers;
  const $ = (s) => document.querySelector(s);
  const XLSX = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet';
  const NOMS = { a: 'ancien', b: 'nouveau' };
  const etat = { a: null, b: null, reperes: ['', ''], propose: '', formes: false, occupe: false, res: null };

  const statut = (t) => { $('#k-statut').textContent = t; };
  const erreur = (t) => { const z = $('#k-erreur'); z.hidden = !t; z.textContent = t || ''; };
  function message(e) {
    if (e && e.code && /^E-/.test(e.code)) return e.message;
    console.error('Erreur technique (journal) :', e);
    return 'La comparaison n’a pas abouti : un des fichiers est peut-être trop gros pour ce poste, ou abîmé.' + (e && e.message ? ' (détail technique : ' + String(e.message).slice(0, 160) + ')' : '');
  }
  const attendre = () => new Promise((r) => setTimeout(r, 30));
  function occuper(oui) {
    etat.occupe = oui;
    for (const el of document.querySelectorAll('#outil-comparaison input, #outil-comparaison select, #outil-comparaison button')) el.disabled = oui;
  }
  const oublierResultat = () => { etat.res = null; vider($('#k-resultat')); };

  async function charger(cote, fichier) {
    if (!fichier || etat.occupe) return;
    erreur(''); oublierResultat();
    const nomZone = $('#k-nom-' + cote);
    etat[cote] = null; nomZone.textContent = 'Aucun fichier choisi.'; vider($('#k-reglages'));
    if (!/\.(xlsx|xlsm)$/i.test(fichier.name)) { statut(''); erreur('Ce fichier n’est pas un classeur Excel récent (.xlsx ou .xlsm) : « ' + fichier.name + ' ».'); return; }
    if (fichier.size > DX.lecture.LIMITES.tailleOctets) { statut(''); erreur('« ' + fichier.name + ' » fait ' + formaterTaille(fichier.size) + ' : au-delà de ' + Math.round(DX.lecture.LIMITES.tailleOctets / 1048576) + ' Mo, il est trop gros pour être comparé ici.'); return; }
    occuper(true); statut('Lecture du fichier ' + NOMS[cote] + '…'); await attendre();
    try {
      const classeur = await DX.lecture.lireClasseur(new Uint8Array(await fichier.arrayBuffer()), fichier.name, statut);
      if (!classeur.feuilles.length) throw new DX.xml.ErreurDiag('E-FICHIER-10', 'Aucune feuille de données dans « ' + fichier.name + ' ».');
      etat[cote] = { classeur, index: Math.max(0, classeur.feuilles.findIndex((f) => f.etat === 'visible')), entete: 0, table: null };
      nomZone.textContent = 'Fichier choisi : ' + classeur.nomFichier + ' (' + formaterTaille(classeur.taille) + ')';
      preparer(cote);
      statut(etat.a && etat.b ? 'Les deux fichiers sont lus. Vérifiez les réglages, puis « Comparer ».' : 'Fichier ' + NOMS[cote] + ' lu. Choisissez maintenant l’autre.');
    } catch (e) { etat[cote] = null; statut(''); erreur(message(e)); }
    occuper(false);
    rendreReglages();
  }

  function lireTable(cote) {
    const e = etat[cote];
    e.table = C.tableau(e.classeur, e.classeur.feuilles[e.index], e.entete);
  }

  /** Choix de départ : quand les deux sont là, l’onglet de même nom ; la ligne des titres détectée. */
  function preparer(cote) {
    const e = etat[cote]; const autre = etat[cote === 'a' ? 'b' : 'a'];
    if (autre) {
      const i = e.classeur.feuilles.findIndex((f) => f.nom === autre.classeur.feuilles[autre.index].nom);
      if (i >= 0) e.index = i;
    }
    e.entete = DX.validation.detecterEntete(e.classeur.feuilles[e.index]);
    lireTable(cote);
    proposer();
  }

  function proposer() {
    etat.reperes = ['', '']; etat.propose = '';
    if (etat.a && etat.b) { etat.propose = C.proposerRepere(etat.a.table, etat.b.table); etat.reperes[0] = etat.propose; }
  }

  function blocFichier(cote) {
    const e = etat[cote]; const titre = cote === 'a' ? 'Ancien fichier (avant)' : 'Nouveau fichier (après)';
    const bloc = h('fieldset', null, h('legend', null, titre + ' : ' + e.classeur.nomFichier));
    if (e.classeur.feuilles.length > 1) bloc.appendChild(h('label', null, 'Onglet', h('select', { id: 'k-feuille-' + cote, 'aria-label': 'Onglet du fichier ' + NOMS[cote], onchange: (ev) => {
      e.index = Number(ev.target.value); e.entete = DX.validation.detecterEntete(e.classeur.feuilles[e.index]); lireTable(cote); proposer(); oublierResultat(); rendreReglages(); $('#k-feuille-' + cote).focus();
    } }, e.classeur.feuilles.map((f, i) => h('option', { value: i, selected: i === e.index }, f.nom + (f.etat !== 'visible' ? ' (masqué)' : ''))))));
    bloc.appendChild(h('label', null, 'Ligne des titres (0 = aucune)', h('input', { type: 'number', id: 'k-entete-' + cote, 'aria-label': 'Ligne des titres du fichier ' + NOMS[cote] + ' (0 = aucune)', min: 0, max: DX.decoupe.LIMITES.maxLignesEntete, step: 1, value: e.entete, onchange: (ev) => {
      const n = Number(ev.target.value);
      if (!Number.isInteger(n) || n < 0 || n > DX.decoupe.LIMITES.maxLignesEntete) { erreur('La ligne des titres doit être un nombre entier entre 0 et ' + DX.decoupe.LIMITES.maxLignesEntete + '.'); ev.target.setAttribute('aria-invalid', 'true'); return; }
      erreur(''); e.entete = n; lireTable(cote); proposer(); oublierResultat(); rendreReglages(); $('#k-entete-' + cote).focus();
    } })));
    bloc.appendChild(h('span', { class: 'meta' }, entier.format(e.table.lignes.length) + ' ligne(s) de données, ' + e.table.colonnes.length + ' colonne(s)'));
    return bloc;
  }

  function rendreReglages() {
    const zone = vider($('#k-reglages'));
    if (!etat.a || !etat.b) return;
    zone.appendChild(h('div', { class: 'filtres' }, blocFichier('a'), blocFichier('b')));
    const communes = C.colonnesCommunes(etat.a.table, etat.b.table);
    const liste = (i, texte, id) => h('label', null, texte, h('select', { id, onchange: (ev) => { etat.reperes[i] = ev.target.value; oublierResultat(); } },
      [h('option', { value: '' }, i ? 'Aucune' : 'Aucune : comparer le contenu des lignes')].concat(communes.map((k) => h('option', { value: k.cle, selected: etat.reperes[i] === k.cle }, k.nom)))));
    zone.appendChild(h('div', { class: 'filtres' }, liste(0, 'Colonne qui identifie chaque ligne (repère)', 'k-repere'), liste(1, 'Seconde colonne repère (facultatif)', 'k-repere-2')));
    zone.appendChild(h('p', { class: 'meta' }, etat.propose ? 'Repère proposé d’après son titre : ses valeurs sont toutes différentes dans les deux fichiers. Vérifiez que c’est le bon.' : 'Aucun repère proposé. S’il existe une colonne unique par ligne (numéro de dossier, SIRET, courriel), choisissez-la : le résultat sera plus juste.'));
    zone.appendChild(h('p', null, h('label', null, h('input', { type: 'checkbox', id: 'k-formes', checked: etat.formes, onchange: (ev) => { etat.formes = ev.target.checked; oublierResultat(); } }), ' Ignorer les différences de pure forme (majuscules, espaces en trop, nombre ou date saisis en texte)')));
    zone.appendChild(h('div', { class: 'actions' },
      h('button', { type: 'button', class: 'principal', id: 'k-comparer', onclick: lancer }, 'Comparer'),
      h('button', { type: 'button', id: 'k-inverser', onclick: () => {
        [etat.a, etat.b] = [etat.b, etat.a];
        for (const c of ['a', 'b']) $('#k-nom-' + c).textContent = 'Fichier choisi : ' + etat[c].classeur.nomFichier + ' (' + formaterTaille(etat[c].classeur.taille) + ')';
        proposer(); oublierResultat(); rendreReglages(); statut('Fichiers inversés : « ' + etat.a.classeur.nomFichier + ' » est maintenant l’ancien.'); $('#k-inverser').focus();
      } }, 'Inverser ancien et nouveau')));
  }

  async function lancer() {
    if (etat.occupe || !etat.a || !etat.b) return;
    erreur(''); oublierResultat(); occuper(true); statut('Comparaison en cours…'); await attendre();
    try {
      etat.res = await C.comparer(etat.a.table, etat.b.table, { reperes: [...new Set(etat.reperes.filter(Boolean))], formes: etat.formes }, statut);
      rendreResultat();
      const r = etat.res;
      statut('Comparaison terminée : ' + entier.format(r.modifiees.length) + ' ligne(s) modifiée(s), ' + entier.format(r.ajoutees.length) + ' ajoutée(s), ' + entier.format(r.supprimees.length) + ' supprimée(s).');
    } catch (e) { statut(''); erreur(message(e)); }
    occuper(false); $('#k-titre-resultat') && $('#k-titre-resultat').focus();
  }

  function rendreResultat() {
    const zone = vider($('#k-resultat')); const r = etat.res;
    const rien = !r.modifiees.length && !r.ajoutees.length && !r.supprimees.length && !r.colonnesAjoutees.length && !r.colonnesSupprimees.length && !r.renommees.length;
    zone.appendChild(h('h3', { id: 'k-titre-resultat', tabindex: '-1' }, rien ? (r.sansResultat ? 'Aucune différence trouvée, mais des valeurs n’ont pas pu être comparées' : 'Aucune différence de valeur') : entier.format(r.modifiees.length) + ' modifiée(s), ' + entier.format(r.ajoutees.length) + ' ajoutée(s), ' + entier.format(r.supprimees.length) + ' supprimée(s)'));
    zone.appendChild(h('ul', null,
      h('li', null, entier.format(r.lignesA) + ' ligne(s) avant, ' + entier.format(r.lignesB) + ' après ; ' + entier.format(r.identiques) + ' identique(s), ' + entier.format(r.cellules) + ' cellule(s) modifiée(s).'),
      h('li', null, r.reperes.length ? 'Lignes rapprochées par : ' + r.reperes.join(' + ') + '.' : 'Lignes rapprochées par leur contenu : une ligne très modifiée apparaît comme supprimée puis ajoutée.'),
      r.doublons ? h('li', null, h('strong', null, 'À vérifier : '), entier.format(r.doublons) + ' repère(s) reviennent sur plusieurs lignes ; elles sont rapprochées dans l’ordre du fichier.') : null,
      r.sansRepere ? h('li', null, entier.format(r.sansRepere) + ' ligne(s) sans repère (totaux, lignes incomplètes) rapprochées par leur contenu.') : null,
      r.reperes.length && !r.appariees && r.lignesA && r.lignesB ? h('li', null, h('strong', null, 'Aucune ligne en commun : '), 'vérifiez la colonne repère.') : null,
      r.colonnesAjoutees.length ? h('li', null, 'Colonne(s) ajoutée(s), non comparée(s) : ' + r.colonnesAjoutees.join(', ') + '.') : null,
      r.colonnesSupprimees.length ? h('li', null, 'Colonne(s) supprimée(s), non comparée(s) : ' + r.colonnesSupprimees.join(', ') + '.') : null,
      r.renommees.length ? h('li', null, 'Colonne(s) renommée(s), comparée(s) : ' + r.renommees.map((x) => x.ancien + ' devenue ' + x.nom).join(', ') + '.') : null,
      r.sansResultat ? h('li', null, h('strong', null, 'À vérifier : '), entier.format(r.sansResultat) + ' formule(s) n’ont pas de résultat enregistré : leur valeur n’a pas pu être comparée. Ouvrez les deux fichiers dans Excel, enregistrez-les, puis recommencez.') : null,
      r.masquees ? h('li', null, 'Les lignes masquées ou filtrées sont comparées comme les autres.') : null));
    zone.appendChild(h('p', { class: 'meta' }, 'Sont comparées les valeurs d’un onglet de chaque fichier (pour une formule, son résultat). La mise en forme, les commentaires, les images et les autres onglets ne le sont pas.'));
    const plat = C.aPlat(r);
    if (!plat.length && rien) return;
    zone.appendChild(h('div', { class: 'actions' }, h('button', { type: 'button', class: 'principal', id: 'k-rapport', onclick: async () => {
      erreur(''); occuper(true); statut('Préparation du rapport…'); await attendre();
      try {
        const octets = await C.rapport(r, { a: etat.a.classeur.nomFichier, b: etat.b.classeur.nomFichier });
        const nom = DX.decoupe.nomDeBase(etat.b.classeur.nomFichier) + '_différences.xlsx';
        telecharger(octets, nom, XLSX); statut('Téléchargé : « ' + nom + ' » (' + formaterTaille(octets.length) + '), dans le dossier Téléchargements.');
      } catch (e) { statut(''); erreur(message(e)); }
      occuper(false); $('#k-rapport').focus();
    } }, 'Télécharger le rapport (.xlsx)')));
    if (plat.length) zone.appendChild(h('div', { id: 'k-differences' }, tableau('Différences', [
      { titre: 'Changement', valeur: (d) => d.type },
      { titre: 'Repère', valeur: (d) => d.repere },
      { titre: 'Ligne', valeur: (d) => (d.a && d.b ? (d.a === d.b ? String(d.a) : d.a + ' → ' + d.b) : d.a ? d.a + ' (avant)' : d.b + ' (après)') },
      { titre: 'Colonne', valeur: (d) => d.colonne },
      { titre: 'Avant', valeur: (d) => d.avant.slice(0, 200) },
      { titre: 'Après', valeur: (d) => d.apres.slice(0, 200) },
      { titre: 'Remarque', valeur: (d) => d.note },
    ], plat, { taille: 25 })));
  }

  document.addEventListener('DOMContentLoaded', () => {
    DX.outils.brancherDepot('#k-depot-a', '#k-fichier-a', (f) => charger('a', f));
    DX.outils.brancherDepot('#k-depot-b', '#k-fichier-b', (f) => charger('b', f));
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);
