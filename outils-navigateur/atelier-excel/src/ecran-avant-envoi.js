// SPDX-License-Identifier: EUPL-1.2
/* Écran « Vérifier avant envoi ». RG-01 : tout ce qui vient du classeur est inséré comme du texte. */
(function (racine) {
  'use strict';
  const DX = racine.DX;
  const { h, vider, tableau, telecharger, formaterTaille, entier } = DX.ui;
  const V = DX.validation;
  const $ = (s) => document.querySelector(s);
  const XLSX = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet';
  const etat = { octets: null, classeur: null, feuille: null, entete: 0, regles: new Map(), erreurs: true, occupe: false, res: null };

  const statut = (t) => { $('#v-statut').textContent = t; };
  const erreur = (t) => { const z = $('#v-erreur'); z.hidden = !t; z.textContent = t || ''; };
  function message(e) {
    if (e && e.code && /^E-/.test(e.code)) return e.message;
    console.error('Erreur technique (journal) :', e);
    return 'La vérification n’a pas abouti : le fichier est peut-être trop gros pour ce poste, ou abîmé.' + (e && e.message ? ' (détail technique : ' + String(e.message).slice(0, 160) + ')' : '');
  }
  const attendre = () => new Promise((r) => setTimeout(r, 30));
  function occuper(oui) {
    etat.occupe = oui;
    for (const el of document.querySelectorAll('#outil-validation input, #outil-validation select, #outil-validation button')) el.disabled = oui;
    if (!oui) majBouton();
  }

  async function charger(fichier) {
    if (!fichier || etat.occupe) return;
    erreur(''); vider($('#v-reglages')); vider($('#v-resultat'));
    etat.classeur = null; etat.octets = null;
    if (!/\.(xlsx|xlsm)$/i.test(fichier.name)) { statut(''); erreur('Ce fichier n’est pas un classeur Excel récent (.xlsx ou .xlsm) : « ' + fichier.name + ' ».'); return; }
    if (fichier.size > DX.lecture.LIMITES.tailleOctets) { statut(''); erreur('Ce fichier fait ' + formaterTaille(fichier.size) + ' : au-delà de ' + Math.round(DX.lecture.LIMITES.tailleOctets / 1048576) + ' Mo, il est trop gros pour être vérifié ici.'); return; }
    occuper(true); statut('Lecture du fichier…'); await attendre();
    try {
      etat.octets = new Uint8Array(await fichier.arrayBuffer());
      etat.classeur = await DX.lecture.lireClasseur(etat.octets.slice(), fichier.name, statut);
      if (!etat.classeur.feuilles.length) throw new DX.xml.ErreurDiag('E-FICHIER-10', 'Aucune feuille de données dans ce classeur.');
      choisirFeuille(Math.max(0, etat.classeur.feuilles.findIndex((f) => f.etat === 'visible')));
    } catch (e) { etat.classeur = null; statut(''); erreur(message(e)); }
    occuper(false);
  }

  function reglesParDefaut() {
    etat.regles = new Map(V.colonnes(etat.classeur, etat.feuille, etat.entete).map((k) => [k.col, { col: k.col, obligatoire: false, format: k.propose }]));
  }

  function choisirFeuille(i) {
    etat.feuille = etat.classeur.feuilles[i]; etat.res = null;
    etat.entete = V.detecterEntete(etat.feuille);
    reglesParDefaut(); rendreReglages(i);
    statut('Feuille « ' + etat.feuille.nom + ' » lue. Choisissez ce qu’il faut contrôler.');
  }

  const regles = () => ({ entete: etat.entete, colonnes: [...etat.regles.values()], erreurs: etat.erreurs });
  const oublierResultat = () => { etat.res = null; vider($('#v-resultat')); majBouton(); };
  function majBouton() {
    const b = $('#v-controler'); if (!b) return;
    b.disabled = etat.occupe || !(etat.erreurs || [...etat.regles.values()].some((r) => r.obligatoire || r.format));
  }

  function rendreTableauColonnes() {
    const zone = vider($('#v-colonnes'));
    const liste = V.colonnes(etat.classeur, etat.feuille, etat.entete);
    if (!liste.length) { zone.appendChild(h('p', null, 'Aucune colonne remplie dans cette feuille.')); return; }
    const nom = (k) => 'colonne ' + k.lettre + (k.nom ? ' ' + k.nom : '');
    zone.appendChild(h('div', { class: 'defile' }, h('table', { class: 'donnees' },
      h('caption', null, 'Que contrôler, colonne par colonne'),
      h('thead', null, h('tr', null, ['Colonne', 'Exemple', 'Obligatoire', 'Format attendu'].map((t) => h('th', { scope: 'col' }, t)))),
      h('tbody', null, liste.map((k) => {
        const r = etat.regles.get(k.col);
        return h('tr', null,
          h('th', { scope: 'row' }, k.lettre + (k.nom ? ' — ' + k.nom : '')),
          h('td', null, k.exemple || '—'),
          h('td', null, h('input', { type: 'checkbox', checked: r.obligatoire, 'data-col': k.col, 'aria-label': 'Obligatoire : ' + nom(k), onchange: (e) => { r.obligatoire = e.target.checked; oublierResultat(); } })),
          h('td', null, h('select', { 'data-format': k.col, 'aria-label': 'Format attendu : ' + nom(k), onchange: (e) => { r.format = e.target.value; oublierResultat(); } },
            [['', 'Aucun contrôle'], ['courriel', 'Courriel'], ['siret', 'SIRET']].map(([v, t]) => h('option', { value: v, selected: r.format === v }, t))),
            k.propose ? h('span', { class: 'meta' }, ' proposé d’après le titre') : null));
      })))));
  }

  function rendreReglages(index) {
    const zone = vider($('#v-reglages')); const c = etat.classeur;
    zone.appendChild(h('p', null, h('strong', null, 'Fichier : '), c.nomFichier + ' (' + formaterTaille(c.taille) + ')'));
    const champs = h('div', { class: 'filtres' });
    if (c.feuilles.length > 1) champs.appendChild(h('label', null, 'Onglet à vérifier', h('select', { id: 'v-feuille', onchange: (e) => { vider($('#v-resultat')); choisirFeuille(Number(e.target.value)); majBouton(); $('#v-feuille').focus(); } },
      c.feuilles.map((f, i) => h('option', { value: i, selected: i === index }, f.nom + (f.etat !== 'visible' ? ' (masqué)' : ''))))));
    champs.appendChild(h('label', null, 'Ligne des titres (0 = aucune)', h('input', { type: 'number', id: 'v-entete', min: 0, max: DX.decoupe.LIMITES.maxLignesEntete, step: 1, value: etat.entete, onchange: (e) => {
      const n = Number(e.target.value);
      if (!Number.isInteger(n) || n < 0 || n > DX.decoupe.LIMITES.maxLignesEntete) { erreur('La ligne des titres doit être un nombre entier entre 0 et ' + DX.decoupe.LIMITES.maxLignesEntete + '.'); e.target.setAttribute('aria-invalid', 'true'); return; }
      erreur(''); e.target.removeAttribute('aria-invalid'); etat.entete = n; reglesParDefaut(); rendreTableauColonnes(); oublierResultat();
    } })));
    zone.appendChild(champs);
    zone.appendChild(h('div', { id: 'v-colonnes' }));
    zone.appendChild(h('p', null, h('label', null, h('input', { type: 'checkbox', id: 'v-erreurs', checked: etat.erreurs, onchange: (e) => { etat.erreurs = e.target.checked; oublierResultat(); } }), ' Signaler aussi les erreurs de formule (#REF!, #N/A…) de toutes les colonnes')));
    zone.appendChild(h('div', { class: 'actions' }, h('button', { type: 'button', class: 'principal', id: 'v-controler', onclick: lancer }, 'Contrôler')));
    rendreTableauColonnes(); majBouton();
  }

  async function lancer() {
    if (etat.occupe || !etat.classeur) return;
    erreur(''); vider($('#v-resultat')); occuper(true); statut('Contrôle en cours…'); await attendre();
    try {
      etat.res = V.controler(etat.classeur, etat.feuille, regles());
      rendreResultat();
      statut('Contrôle terminé : ' + entier.format(etat.res.anomalies.length) + ' anomalie(s).');
    } catch (e) { statut(''); erreur(message(e)); }
    occuper(false); $('#v-titre-resultat') && $('#v-titre-resultat').focus();
  }

  const nomSortie = (suffixe) => DX.decoupe.nomDeBase(etat.classeur.nomFichier) + suffixe + '.xlsx';

  async function fournir(fabrique, nom, apres) {
    erreur(''); occuper(true); await attendre();
    try { const octets = await fabrique(); telecharger(octets, nom, XLSX); statut('Téléchargé : « ' + nom + ' » (' + formaterTaille(octets.length) + '), dans le dossier Téléchargements.' + (apres ? ' ' + apres() : '')); } catch (e) { statut(''); erreur(message(e)); }
    occuper(false);
  }

  function rendreResultat() {
    const zone = vider($('#v-resultat')); const r = etat.res;
    const n = r.anomalies.length;
    zone.appendChild(h('h3', { id: 'v-titre-resultat', tabindex: '-1' }, n ? entier.format(n) + ' anomalie(s) sur ' + entier.format(r.lignesEnAnomalie) + ' ligne(s)' : 'Aucune anomalie sur les contrôles choisis'));
    const numeros = (l) => l.slice(0, 8).join(', ') + (l.length > 8 ? '…' : '');
    zone.appendChild(h('p', null, entier.format(r.lignes) + ' ligne(s) contrôlée(s).' + (r.masquees ? ' Dont ' + entier.format(r.masquees) + ' ligne(s) masquée(s) ou filtrée(s).' : '')
      + (r.totaux.length ? ' ' + entier.format(r.totaux.length) + ' ligne(s) de total non contrôlée(s) : ligne(s) ' + numeros(r.totaux) + '.' : '')
      + (r.titresInter.length ? ' ' + entier.format(r.titresInter.length) + ' intertitre(s) non contrôlé(s) : ligne(s) ' + numeros(r.titresInter) + '.' : '')
      + (r.preparees ? ' ' + entier.format(r.preparees) + ' ligne(s) ne contenant que des formules vides ou à zéro, non contrôlée(s).' : '')));
    if (etat.classeur.feuilles.length > 1) zone.appendChild(h('p', null, 'Seul l’onglet « ' + etat.feuille.nom + ' » est contrôlé' + (etat.classeur.feuilles.length === 2 ? ', pas l’autre.' : ', pas les ' + (etat.classeur.feuilles.length - 1) + ' autres.')));
    if (r.dejaAnnote) zone.appendChild(h('p', null, 'Ce fichier a déjà une colonne « À corriger » : c’est sans doute une copie annotée. Les cases déjà rouges le restent, même corrigées. Contrôlez plutôt votre original corrigé.'));
    zone.appendChild(h('p', { class: 'meta' }, 'Seule la forme est contrôlée : une adresse bien écrite peut ne pas exister, un SIRET à clé juste peut désigner un établissement fermé ou un autre.'));
    if (!n) return;
    zone.appendChild(h('p', null, 'Corrigez dans votre fichier d’origine, puis refaites le contrôle : dans la copie annotée, le rouge ne s’efface pas tout seul.'));
    const vus = new Set(etat.res.anomalies.map((a) => a.col));
    const parMotif = [...vus].sort((a, b) => a - b).map((col) => { const s = r.anomalies.filter((a) => a.col === col); return s[0].colonne + ' : ' + entier.format(s.length); });
    zone.appendChild(h('p', null, h('strong', null, 'Par colonne : '), parMotif.join(' · ')));
    zone.appendChild(h('div', { class: 'actions' },
      h('button', { type: 'button', class: 'principal', id: 'v-copie', onclick: async () => {
        let info = null;
        await fournir(async () => { info = await V.annoter(etat.octets, etat.classeur.nomFichier, etat.feuille.nom, regles(), statut); return info.octets; }, nomSortie('_à corriger'),
          () => (info.colore ? 'Cases fautives en rouge, ' : 'Ce fichier n’a pas de styles : aucune case n’est colorée, ') + 'motifs écrits en colonne ' + info.colonne + '.');
        $('#v-copie').focus();
      } }, 'Télécharger la copie annotée'),
      h('button', { type: 'button', id: 'v-liste', onclick: async () => { await fournir(() => V.rapport(r), nomSortie('_anomalies')); $('#v-liste').focus(); } }, 'Télécharger la liste des anomalies')));
    zone.appendChild(tableau('Anomalies', [
      { titre: 'Cellule', valeur: (a) => a.ref },
      { titre: 'Colonne', valeur: (a) => a.colonne },
      { titre: 'Valeur', valeur: (a) => a.valeur },
      { titre: 'Motif', valeur: (a) => a.motif },
    ], r.anomalies, { taille: 25 }));
  }

  document.addEventListener('DOMContentLoaded', () => DX.outils.brancherDepot('#v-depot', '#v-fichier', charger));
})(typeof globalThis !== 'undefined' ? globalThis : this);
