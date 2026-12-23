// SPDX-License-Identifier: EUPL-1.2
/* Petits outils d'interface. RG-01 : tout ce qui vient du classeur est inséré avec textContent / createTextNode, jamais avec innerHTML.
 * Toute action (copie, téléchargement) confirme ce qui s'est passé (retour visible). */
(function (racine) {
  'use strict';
  const DX = racine.DX || (racine.DX = {});

  const nombre = new Intl.NumberFormat('fr-FR', { maximumFractionDigits: 2 });
  const entier = new Intl.NumberFormat('fr-FR');

  function ajouter(parent, enfants) {
    for (const e of enfants.flat(Infinity)) {
      if (e === null || e === undefined || e === false) continue;
      parent.appendChild(e.nodeType ? e : document.createTextNode(String(e)));
    }
    return parent;
  }

  /** Crée un élément : h('button', { class: 'principal', onclick: f }, 'Texte', autreElement). */
  function h(balise, props, ...enfants) {
    const el = document.createElement(balise);
    for (const [k, v] of Object.entries(props || {})) {
      if (v === null || v === undefined || v === false) continue;
      if (k === 'class') el.className = v;
      else if (k === 'checked' || k === 'disabled' || k === 'value' || k === 'hidden') el[k] = v;
      else if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
      else el.setAttribute(k, v === true ? '' : String(v));
    }
    return ajouter(el, enfants);
  }

  function vider(el) { while (el.firstChild) el.removeChild(el.firstChild); return el; }

  /** Tableau lisible par un lecteur d'écran : titre, en-têtes <th scope>, défilement horizontal si besoin. */
  function tableau(titre, colonnes, lignes, options) {
    const opt = Object.assign({ taille: 50 }, options || {});
    const corps = h('tbody');
    const table = h('table', null, h('caption', null, titre), h('thead', null, h('tr', null, colonnes.map((c) => h('th', { scope: 'col', class: c.num ? 'num' : '' }, c.titre)))), corps);
    let affiches = 0;
    const plus = h('button', { type: 'button', class: 'lien' });
    const dessiner = () => {
      const fin = Math.min(lignes.length, affiches + opt.taille);
      for (; affiches < fin; affiches++) {
        const l = lignes[affiches];
        corps.appendChild(h('tr', null, colonnes.map((c) => h('td', { class: c.num ? 'num' : '' }, c.valeur(l)))));
      }
      plus.hidden = affiches >= lignes.length;
      plus.textContent = 'Afficher ' + Math.min(opt.taille, lignes.length - affiches) + ' lignes de plus (' + entier.format(lignes.length - affiches) + ' restantes)';
    };
    plus.addEventListener('click', dessiner);
    dessiner();
    return h('div', null, h('div', { class: 'defile' }, table), plus);
  }

  /** Télécharge un nouveau fichier : seule façon dont l'outil produit un fichier (jamais d'écriture directe sur le poste). */
  function telecharger(contenu, nom, type) {
    const blob = new Blob([contenu], { type });
    const url = URL.createObjectURL(blob);
    const a = h('a', { href: url, download: nom, class: 'sr' });
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 5000);
  }

  function nomSur(nom) {
    return String(nom).replace(/[^\p{L}\p{N} ._-]/gu, '_').replace(/\s+/g, ' ').slice(0, 120);
  }

  function formaterTaille(octets) {
    if (octets < 1024) return octets + ' octets';
    if (octets < 1048576) return nombre.format(octets / 1024) + ' Ko';
    return nombre.format(octets / 1048576) + ' Mo';
  }

  function dateFr(iso) { const [a, m, j] = iso.split('-'); return j + '/' + m + '/' + a; }

  DX.ui = { h, vider, ajouter, tableau, telecharger, nomSur, formaterTaille, dateFr, nombre, entier };
})(typeof globalThis !== 'undefined' ? globalThis : this);
