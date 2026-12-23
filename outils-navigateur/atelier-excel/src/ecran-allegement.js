// SPDX-License-Identifier: EUPL-1.2
/* Écran « Alléger un fichier lourd ». Rien n'est coché d'avance : on montre, l'utilisateur choisit, on retire sur une copie. */
(function (racine) {
  'use strict';
  const DX = racine.DX;
  const { h, vider, tableau, telecharger, formaterTaille, entier, nombre, nomSur } = DX.ui;
  const A = DX.allegement;
  const $ = (s) => document.querySelector(s);
  const XLSX = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet';
  const etat = { examen: null, choix: null, occupe: false };
  const ETATS = { visible: 'visible', hidden: 'masqué', veryHidden: 'très masqué' };

  const statut = (t) => { $('#a-statut').textContent = t; };
  function erreur(t) { const z = $('#a-erreur'); z.hidden = !t; z.textContent = t || ''; }
  function message(e) {
    if (e && e.code && /^E-/.test(e.code)) return e.message;
    console.error('Erreur technique (journal) :', e);
    return 'L’opération n’a pas abouti : le fichier est peut-être trop gros pour ce poste, ou abîmé. Aucun fichier n’a été produit. (détail technique à transmettre au référent : ' + String((e && e.message) || e).slice(0, 160) + ')';
  }
  const attendre = () => new Promise((r) => setTimeout(r, 30));
  function occuper(oui) { etat.occupe = oui; for (const el of document.querySelectorAll('#outil-allegement input, #a-alleger')) el.disabled = oui; if (!oui) majBouton(); }
  const vide = () => ({ nettoyer: new Set(), retirer: new Set(), images: new Set() });

  /** Réduit une image dans le navigateur. Retourne null si le navigateur n'y arrive pas. */
  async function reduire(octets, type, cote) {
    try {
      const mime = type === 'png' ? 'image/png' : 'image/jpeg';
      const image = await createImageBitmap(new Blob([octets], { type: mime }));
      const k = Math.min(1, cote / Math.max(image.width, image.height));
      const toile = document.createElement('canvas');
      toile.width = Math.max(1, Math.round(image.width * k)); toile.height = Math.max(1, Math.round(image.height * k));
      const dessin = toile.getContext('2d'); dessin.imageSmoothingQuality = 'high';
      dessin.drawImage(image, 0, 0, toile.width, toile.height); image.close();
      const blob = await new Promise((r) => toile.toBlob(r, mime, 0.82));
      return blob ? new Uint8Array(await blob.arrayBuffer()) : null;
    } catch (e) { console.warn('Image non réduite :', e); return null; }
  }

  async function charger(fichier) {
    if (!fichier || etat.occupe) return;
    erreur(''); vider($('#a-analyse')); vider($('#a-resultat')); etat.examen = null; etat.choix = vide();
    if (!/\.(xlsx|xlsm)$/i.test(fichier.name)) { statut(''); erreur('Ce fichier n’est pas un classeur Excel récent (.xlsx ou .xlsm) : « ' + fichier.name + ' ».'); return; }
    if (fichier.size > DX.decoupe.LIMITES.tailleOctets) { statut(''); erreur('Ce fichier fait ' + formaterTaille(fichier.size) + ' : au-delà de ' + Math.round(DX.decoupe.LIMITES.tailleOctets / 1048576) + ' Mo, cet outil ne l’ouvre pas.'); return; }
    occuper(true); statut('Ouverture du fichier…'); await attendre();
    try {
      etat.examen = await A.analyser(new Uint8Array(await fichier.arrayBuffer()), fichier.name, (t) => statut('Analyse : ' + t + '…'));
      rendre();
      statut('Analyse terminée. Cochez ce que vous voulez retirer : rien n’est coché d’avance.');
    } catch (e) { statut(''); erreur(message(e)); }
    occuper(false);
  }

  function majBouton() {
    const b = $('#a-alleger'); if (!b) return;
    const c = etat.choix; b.disabled = etat.occupe || !(c.nettoyer.size || c.retirer.size || c.images.size);
  }
  function case_(ensemble, cle, etiquette, id) {
    return h('label', { class: 'case' }, h('input', { type: 'checkbox', id, checked: etat.choix[ensemble].has(cle), 'aria-label': etiquette,
      onchange: (e) => { if (e.target.checked) etat.choix[ensemble].add(cle); else etat.choix[ensemble].delete(cle); vider($('#a-resultat')); majBouton(); } }), ' ' + etiquette.split(' :')[0]);
  }

  function rendre() {
    const zone = vider($('#a-analyse')); const x = etat.examen;
    const total = x.categories.reduce((s, c) => s + c.compresse, 0) || 1;
    zone.appendChild(h('p', null, h('strong', null, 'Fichier : '), x.nomFichier + ' (' + formaterTaille(x.taille) + ')'));
    zone.appendChild(tableau('Ce qui pèse dans le fichier', [
      { titre: 'Élément', valeur: (c) => c.categorie },
      { titre: 'Poids dans le fichier', num: true, valeur: (c) => formaterTaille(c.compresse) },
      { titre: 'Part', num: true, valeur: (c) => nombre.format(Math.round(1000 * c.compresse / total) / 10) + ' %' },
    ], x.categories, { taille: 20 }));

    zone.appendChild(tableau('Feuilles', [
      { titre: 'Onglet', valeur: (f) => f.nom + (f.etat !== 'visible' ? ' (' + ETATS[f.etat] + ')' : '') + (f.remplies === 0 ? ' (vide)' : '') },
      { titre: 'Poids', num: true, valeur: (f) => formaterTaille(f.compresse) },
      { titre: 'Cellules remplies', num: true, valeur: (f) => (f.remplies === null ? '?' : entier.format(f.remplies)) },
      { titre: 'Vides mises en forme en trop', valeur: (f) => {
        if (f.tropGrosse) return 'feuille trop volumineuse pour être nettoyée ici';
        if (f.illisible || f.sansRef) return 'structure inhabituelle : non nettoyée';
        if (!f.retirables && !f.lignesRetirables) return 'aucune';
        return h('div', null, h('div', null, entier.format(f.retirables) + ' cellule(s), ' + entier.format(f.lignesRetirables) + ' ligne(s)' + (f.gainEstime > 1024 ? ' · gain estimé ' + formaterTaille(f.gainEstime) : '')),
          case_('nettoyer', f.nom, 'Nettoyer : cellules vides de la feuille ' + f.nom));
      } },
      { titre: 'Retirer l’onglet', valeur: (f) => {
        if (!f.retrait) return '—';
        return f.retrait.retirable ? case_('retirer', f.nom, 'Retirer : onglet ' + f.nom) : 'Non : ' + f.retrait.motif;
      } },
    ], x.feuilles, { taille: 50 }));

    if (x.images.length) zone.appendChild(tableau('Images', [
      { titre: 'Image', valeur: (i) => i.nom },
      { titre: 'Poids', num: true, valeur: (i) => formaterTaille(i.octets) },
      { titre: 'Dimensions', valeur: (i) => (i.largeur ? i.largeur + ' × ' + i.hauteur + ' px' : '?') },
      { titre: 'Réduire', valeur: (i) => (i.reductible ? case_('images', i.chemin, 'Réduire : image ' + i.nom) : 'Non : ' + i.motif) },
    ], x.images, { taille: 20 }));

    const regles = ['Le nettoyage garde toujours ' + A.LIMITES.margeLignes + ' lignes et ' + A.LIMITES.margeColonnes + ' colonnes de marge après la dernière valeur. Une trame à remplir qui va plus loin perdrait sa mise en forme au-delà.'];
    if (x.images.some((i) => i.reductible)) regles.push('Réduire une image baisse sa qualité (côté le plus long ramené à ' + A.LIMITES.coteImage + ' px au plus). Sa taille à l’écran ne change pas.');
    if (x.feuilles.some((f) => f.retrait && f.retrait.retirable)) regles.push('Avant de retirer un onglet, ouvrez-le dans Excel : je vérifie les formules, graphiques et noms, pas vos usages (copier-coller manuel, consignes, liste de référence).');
    if (x.aMacros) regles.push('Ce classeur contient des macros : je ne peux pas lire les onglets qu’elles utilisent. Ne retirez aucun onglet sans l’avis de leur auteur.');
    regles.push('Cet outil allège, il n’expurge pas : ne vous en servez pas pour retirer des données avant de diffuser un fichier.');
    zone.appendChild(h('div', { class: 'alerte' }, h('h3', null, '▲ Avant de cocher'), h('ul', null, regles.map((t) => h('li', null, t)))));
    zone.appendChild(h('div', { class: 'actions' }, h('button', { type: 'button', class: 'principal', id: 'a-alleger', disabled: true, onclick: lancer }, 'Alléger une copie')));
  }

  async function lancer() {
    if (etat.occupe || !etat.examen) return;
    erreur(''); vider($('#a-resultat')); occuper(true); await attendre();
    try {
      const r = await A.alleger(etat.examen, etat.choix, reduire, (t) => statut('Allègement : ' + t + '…'));
      rendreResultat(r);
      statut('Copie allégée et contrôlée.');
    } catch (e) { statut(''); erreur(message(e)); }
    occuper(false);
  }

  function rendreResultat(r) {
    const zone = vider($('#a-resultat'));
    const m = /^(.*?)(\.(?:xlsx|xlsm))$/i.exec(etat.examen.nomFichier);
    const nom = nomSur((m ? m[1] : etat.examen.nomFichier) + '_allégé') + (m ? m[2].toLowerCase() : '.xlsx');
    const gain = r.avant - r.apres;
    zone.appendChild(h('p', { class: 'bilan' }, formaterTaille(r.avant) + ' → ' + formaterTaille(r.apres) + (gain > 0 ? ' (−' + Math.round(100 * gain / r.avant) + ' %)' : ' : aucun gain')));
    zone.appendChild(h('p', { class: 'bilan' }, '✔ Contrôle réussi : ' + entier.format(r.cellules) + ' cellules remplies des onglets gardés sont identiques à l’original.'));
    zone.appendChild(h('ul', null, r.journal.map((t) => h('li', null, t))));
    zone.appendChild(h('p', { class: 'meta' }, 'Le contrôle porte sur les cellules, pas sur l’apparence : ouvrez la copie dans Excel avant de remplacer quoi que ce soit, et gardez l’original.'));
    const fichier = () => new File([r.octets], nom, { type: XLSX });
    zone.appendChild(h('div', { class: 'actions' },
      h('button', { type: 'button', class: 'principal', id: 'a-telecharger', onclick: () => { telecharger(r.octets, nom, XLSX); statut('Téléchargé : « ' + nom + ' » (' + formaterTaille(r.octets.length) + '), dans le dossier Téléchargements.'); } }, 'Télécharger « ' + nom + ' »'),
      h('button', { type: 'button', id: 'a-diagnostiquer', onclick: () => { DX.outils.ouvrir('diagnostic', true); DX.app.charger(fichier()); } }, 'Diagnostiquer la copie'),
      h('button', { type: 'button', id: 'a-decouper', onclick: () => { DX.outils.ouvrir('decoupe', true); DX.outils.chargerDecoupe(fichier()); } }, 'Découper la copie')));
  }

  function demarrer() { DX.outils.brancherDepot('#a-depot', '#a-fichier', charger); }
  document.addEventListener('DOMContentLoaded', demarrer);
})(typeof globalThis !== 'undefined' ? globalThis : this);
