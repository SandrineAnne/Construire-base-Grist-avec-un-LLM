// SPDX-License-Identifier: EUPL-1.2
/* CÔTÉ GUICHET : afficher une page intégrée (voir pont.html) — skill « construire-base-grist »
   À copier dans le widget guichet. Le guichet contient : <div id="zone-page" hidden></div>, placé HORS de la zone que le guichet
   réécrit à chaque affichage (un cadre réécrit se recharge et perd sa saisie).
   PAGES = { nom: '<!DOCTYPE html>…page complète, pont compris…' } (texte inséré à la construction du widget).
   Sécurité : seuls les messages du cadre ouvert sont écoutés, et seuls trois appels sont relayés. */
const PagesIntegrees = (function () {
  'use strict';
  const PERMIS = ['fetchTable', 'applyUserActions', 'getAccessToken'];
  let cadre = null, info = null;
  function fermer() { if (cadre) cadre.remove(); cadre = null; info = null; const z = document.getElementById('zone-page'); if (z) z.hidden = true; }
  /** options : { quandPret(envoyer), quandEcrit(), quandEchap() } ; envoyer(valeur) transmet une donnée à la page (fichiers, identifiant…). */
  function ouvrir(PAGES, nom, titre, options) {
    fermer();
    const z = document.getElementById('zone-page');
    cadre = document.createElement('iframe'); cadre.title = titre; cadre.setAttribute('data-page', nom);
    cadre.style.cssText = 'width:100%;border:0;display:block;height:240px'; cadre.srcdoc = PAGES[nom];
    info = options || {}; z.appendChild(cadre); z.hidden = false;
  }
  window.addEventListener('message', async (e) => {
    if (!cadre || e.source !== cadre.contentWindow) return; // jamais un autre cadre ni une autre fenêtre
    const d = e.data || {}, src = e.source;
    if (d.pont === 'appel') {
      try {
        if (!PERMIS.includes(d.m)) throw new Error('appel refusé');
        const res = await grist.docApi[d.m](...(d.a || [])); src.postMessage({ pont: 'rep', id: d.id, res }, '*');
      } catch (err) { src.postMessage({ pont: 'rep', id: d.id, err: String(err && err.message ? err.message : err) }, '*'); }
    } else if (d.pont === 'hauteur') { if (cadre) cadre.style.height = Math.max(120, +d.h || 0) + 'px'; }
    else if (d.pont === 'pret') { if (info.quandPret) info.quandPret((valeur) => src.postMessage({ pont: 'donnee', valeur }, '*')); }
    else if (d.pont === 'ecrit') { if (info.quandEcrit) info.quandEcrit(); }
    else if (d.pont === 'echap') { if (info.quandEchap) info.quandEchap(); }
  });
  return { ouvrir, fermer, ouverte: () => (cadre ? cadre.getAttribute('data-page') : null) };
})();
