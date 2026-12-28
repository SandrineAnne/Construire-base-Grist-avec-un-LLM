/* Mettre à jour les écrans de la base en un clic. Générique : une boîte dans la page, une adresse, et le fichier « versions.json » que publie le dépôt.
   Compare chaque écran en service à celui du dépôt, dit ce qui change, puis remplace les écrans choisis en une seule action de Grist. Ne touche jamais aux données, ne fait rien tout seul.
   P : { boite, adresse, version, esc, mot(texte) } */
window.MAJ = function (P) {
  'use strict';
  const $ = s => P.boite.querySelector(s), esc = P.esc; let adresse = P.adresse, V = null, L = [], dit = '', occupe = false, ouvert = false;
  /* L'empreinte d'un texte (SHA-256), écrite ici : le navigateur ne la donne pas sur une adresse sans https. */
  const K = [], H0 = []; for (let n = 2; K.length < 64; n++) { let p = true; for (let d = 2; d * d <= n; d++) if (n % d === 0) { p = false; break; } if (p) { const f = x => ((x - Math.floor(x)) * 4294967296) | 0; if (H0.length < 8) H0.push(f(Math.sqrt(n))); K.push(f(Math.cbrt(n))); } }
  const empreinte = texte => {
    const o = new TextEncoder().encode(texte), n = o.length, T = new Uint8Array(((n + 72) >> 6) << 6), v = new DataView(T.buffer), W = new Int32Array(64), h = H0.slice(), r = (x, k) => (x >>> k) | (x << (32 - k)); T.set(o); T[n] = 128; v.setUint32(T.length - 8, Math.floor(n / 536870912)); v.setUint32(T.length - 4, n << 3);
    for (let i = 0; i < T.length; i += 64) { for (let j = 0; j < 64; j++) W[j] = j < 16 ? v.getInt32(i + j * 4) : (r(W[j - 2], 17) ^ r(W[j - 2], 19) ^ (W[j - 2] >>> 10)) + W[j - 7] + (r(W[j - 15], 7) ^ r(W[j - 15], 18) ^ (W[j - 15] >>> 3)) + W[j - 16]; let [a, b, c, d, e, f, g, k] = h;
      for (let j = 0; j < 64; j++) { const x = (k + (r(e, 6) ^ r(e, 11) ^ r(e, 25)) + ((e & f) ^ (~e & g)) + K[j] + W[j]) | 0, y = ((r(a, 2) ^ r(a, 13) ^ r(a, 22)) + ((a & b) ^ (a & c) ^ (b & c))) | 0; k = g; g = f; f = e; e = (d + x) | 0; d = c; c = b; b = a; a = (x + y) | 0; } [a, b, c, d, e, f, g, k].forEach((x, j) => { h[j] = (h[j] + x) | 0; }); }
    return h.map(x => (x >>> 0).toString(16).padStart(8, '0')).join('');
  };
  const pl = (n, un, des) => n + '\u00a0' + (n > 1 ? des : un), jour = d => new Date(d + 'T00:00:00Z').toLocaleDateString('fr-FR', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' }).replace(/^1 /, '1er ');
  const prendre = async f => { const r = await fetch(adresse + f, { cache: 'no-store' }); if (!r.ok) throw new Error('réponse ' + r.status); const t = await r.text(); if (t.length > 300000) throw new Error('fichier trop gros'); return t; };
  async function chercher() {
    if (occupe) return; occupe = true; V = null; L = []; dit = 'Recherche en cours…'; montrer();
    try {
      let v; try { v = JSON.parse(await prendre('versions.json')); } catch (e) { throw new Error('Aucune mise à jour trouvée à cette adresse (' + e.message + '). La base marche sans.'); }
      if (!v || !/^\d+\.\d+\.\d+$/.test(v.version) || !Array.isArray(v.ecrans) || v.ecrans.some(e => !/^[\w-]+\.html$/.test(e.fichier) || !/^[0-9a-f]{64}$/.test(e.sha256))) throw new Error('Le fichier trouvé à cette adresse n’est pas une mise à jour d’écrans.');
      const [S, T, C] = await Promise.all(['_grist_Views_section', '_grist_Tables', '_grist_Tables_column'].map(t => grist.docApi.fetchTable(t))), a = new Set(C.id.map((_, i) => T.tableId[T.id.indexOf(C.parentId[i])] + '.' + C.colId[i])), manque = Object.entries(v.colonnes || {}).flatMap(([t, l]) => l.filter(c => !a.has(t + '.' + c)).map(c => '« ' + c + ' » de « ' + t + ' »'));
      S.id.forEach((id, i) => { if (S.parentKey[i] !== 'creator') return; let o; try { o = JSON.parse(S.options[i]); } catch (e) { return; } if (!o || !o.html) return; const t = (o.html.match(/<title>([^<]*)<\/title>/) || [])[1], e = v.ecrans.find(x => x.titre === t || (x.autres || []).includes(t)); if (!e) return; const h = empreinte(o.html); L.push({ id, e, options: S.options[i], nom: e.titre, etat: h === e.sha256 ? 'jour' : (e.anciens || []).includes(h) ? 'neuf' : 'ici', oui: h !== e.sha256 && (e.anciens || []).includes(h) }); });
      V = v; V.manque = manque; dit = '';
    } catch (e) { dit = e.message; } occupe = false; montrer();
  }
  async function poser() {
    const C = L.filter(x => x.oui); if (occupe || !C.length) return; occupe = true; dit = 'Mise à jour en cours…'; montrer();
    try {
      const A = []; for (const x of C) { const h = await prendre(x.e.fichier); if (empreinte(h) !== x.e.sha256) throw new Error('l’écran « ' + x.nom + ' » est arrivé abîmé, ou le dépôt est en train de changer. Réessayer dans quelques minutes'); A.push(['UpdateRecord', '_grist_Views_section', x.id, { options: JSON.stringify({ ...JSON.parse(x.options), html: h }) }]); }
      await grist.docApi.applyUserActions(A); dit = ''; P.mot(pl(A.length, 'écran mis à jour', 'écrans mis à jour') + '. Pour revenir en arrière : la flèche « Annuler », en haut de Grist.'); occupe = false; return chercher();
    } catch (e) { dit = 'Rien n’a changé : ' + (/access|denied|permission|blocked/i.test(e.message) ? 'seul un gestionnaire, « propriétaire » du document dans Grist, met à jour les écrans.' : e.message + '.'); } occupe = false; montrer();
  }
  const ETAT = { jour: ['À jour', 'v'], neuf: ['Nouvelle version', 'j'], ici: ['Modifié ici', 'r'] };
  function montrer() {
    const n = L.filter(x => x.oui).length, R = L.filter(x => x.etat !== 'jour'), d = $('details'); if (d) ouvert = d.open;
    P.boite.innerHTML = `<h2>Les écrans de la base</h2><p class="sec">Version ${esc(P.version)} en service. Une mise à jour change les écrans, jamais les données. Elle ne se fait jamais toute seule.</p>${dit ? `<p class="esp-p" role="status">${esc(dit)}</p>` : ''}${!V ? '' : V.manque.length ? `<p class="esp-p" role="status"><strong>La version ${esc(V.version)} demande une colonne de plus.</strong> Il manque ${V.manque.slice(0, 3).map(esc).join(', ')}. L’ajouter d’abord : la notice du dépôt dit comment.</p>`
      : !R.length ? `<p class="esp-p" role="status"><span class="et v">À jour</span> ${L.length ? `${pl(L.length, 'écran', 'écrans')}, version ${esc(V.version)} du ${jour(V.date)}.` : 'Aucun écran de cette base n’est reconnu.'}</p>`
      : `<p class="esp-p" role="status"><strong>Version ${esc(V.version)}, du ${jour(V.date)}.</strong></p>${V.dit && V.dit.length ? `<ul class="puces-t">${V.dit.map(t => `<li>${esc(t)}</li>`).join('')}</ul>` : ''}<ul class="lignes">${R.map(x => `<li><label class="prend"><input type="checkbox" data-e="${x.id}"${x.oui ? ' checked' : ''}> <strong>${esc(x.nom)}</strong></label> <span class="et ${ETAT[x.etat][1]}">${ETAT[x.etat][0]}</span>${x.etat === 'ici' ? '<br><span class="sec petit">Cet écran a été changé dans cette base. Le cocher remplace ce changement.</span>' : ''}</li>`).join('')}</ul>`}
      <p class="esp-p">${V && R.length && !V.manque.length ? `<button class="b" data-poser${n && !occupe ? '' : ' disabled'}>${n ? 'Mettre à jour ' + pl(n, 'écran', 'écrans') : 'Aucun écran choisi'}</button> ` : ''}<button class="b l" data-chercher${occupe ? ' disabled' : ''}>${V ? 'Chercher encore' : 'Chercher une mise à jour'}</button></p>
      <details class="guide esp-p"${ouvert ? ' open' : ''}><summary>D’où viennent les écrans ?</summary><p>D’un dépôt public, où chaque version est datée. Une organisation peut tenir sa propre copie, sur GitHub ou sur GitLab, et écrire son adresse ici.</p><p class="esp-p"><strong>À savoir.</strong> Un écran lit toute la base. N’écrire que l’adresse d’origine, ou celle de sa propre copie.</p><label class="esp-p" style="display:block">Adresse des mises à jour<input type="url" data-adresse-maj value="${esc(adresse)}" spellcheck="false"></label><p class="esp-p"><button class="b l m" data-garder>Garder cette adresse</button>${adresse === P.adresse ? '' : ' <button class="lien" data-origine>Remettre l’adresse d’origine</button>'}</p></details>`;
  }
  const garder = async a => { try { await grist.setOption('adresse_ecrans', a === P.adresse ? null : a); adresse = a; V = null; L = []; dit = 'Adresse gardée.'; } catch (e) { dit = 'Adresse non gardée : seul un gestionnaire, « propriétaire » dans Grist, la change.'; } montrer(); };
  P.boite.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; const D = b.dataset; if ('chercher' in D) chercher(); else if ('poser' in D) poser(); else if ('origine' in D) garder(P.adresse); else if ('garder' in D) { const a = $('[data-adresse-maj]').value.trim().replace(/\/*$/, '/'); if (/^https:\/\/[^\s"'<>?#]+\/$/.test(a)) garder(a); else { dit = 'L’adresse commence par https:// et se recopie en entier.'; montrer(); } } });
  P.boite.addEventListener('change', e => { const x = L.find(y => y.id === +e.target.dataset.e); if (x) { x.oui = e.target.checked; montrer(); const c = $(`[data-e="${x.id}"]`); if (c) c.focus(); } });
  Promise.resolve(grist.getOption && grist.getOption('adresse_ecrans')).then(a => { if (/^https:\/\//.test(a || '')) { adresse = a; montrer(); } }).catch(() => {}); montrer(); return { montrer, empreinte };
};
