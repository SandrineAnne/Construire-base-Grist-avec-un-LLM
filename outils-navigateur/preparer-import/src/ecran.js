// SPDX-License-Identifier: EUPL-1.2
/* Préparer un import Grist — écran. Tout ce qui vient d'un fichier est inséré avec textContent, jamais en HTML. */
(function (racine) {
  'use strict';
  const PI = racine.PI, MAX = 60 * 1048576, $ = (s) => document.querySelector(s);
  const S = { modele: null, sources: [], retenues: {}, cles: {}, R: null };
  const tick = () => new Promise((r) => setTimeout(r, 20)), nb = (n) => Number(n).toLocaleString('fr-FR');
  const pl = (n, un, des) => nb(n) + ' ' + (n > 1 ? des : un);

  function h(tag, props) {
    const e = document.createElement(tag);
    Object.keys(props || {}).forEach((k) => {
      const v = props[k]; if (v === null || v === undefined || v === false) return;
      if (k === 'class') e.className = v; else if (k === 'text') e.textContent = v;
      else if (k.slice(0, 2) === 'on') e.addEventListener(k.slice(2), v); else e.setAttribute(k, v === true ? '' : v);
    });
    for (let i = 2; i < arguments.length; i++) [].concat(arguments[i]).forEach((c) => { if (c != null && c !== false) e.appendChild(typeof c === 'object' ? c : document.createTextNode(String(c))); });
    return e;
  }
  const statut = (m, g) => { const s = $('#statut'); s.textContent = m || ''; s.className = g || ''; };
  const erreur = (m) => { const e = $('#erreur'); e.textContent = m || ''; e.hidden = !m; };
  function tableau(titre, tetes, lignes) {
    return h('div', { class: 'defile', tabindex: '0', role: 'region', 'aria-label': titre }, h('table', null, h('caption', { class: 'sr', text: titre }), h('thead', null, h('tr', null, tetes.map((t) => h('th', { scope: 'col', text: t })))), h('tbody', null, lignes.map((l) => h('tr', null, l.map((c) => h('td', null, c)))))));
  }

  /* ---------- dépôt des fichiers ---------- */
  function depot(zone, champ, suite) {
    const z = $(zone), c = $(champ);
    c.addEventListener('change', () => { const f = Array.from(c.files); c.value = ''; if (f.length) suite(f); });
    ['dragover', 'dragenter'].forEach((t) => z.addEventListener(t, (e) => { e.preventDefault(); z.classList.add('survol'); }));
    ['dragleave', 'drop'].forEach((t) => z.addEventListener(t, (e) => { e.preventDefault(); z.classList.remove('survol'); }));
    z.addEventListener('drop', (e) => { const f = Array.from(e.dataTransfer.files); if (f.length) suite(f); });
  }
  async function octets(f) { if (f.size > MAX) throw new Error('« ' + f.name + ' » dépasse 60 Mo.'); return new Uint8Array(await f.arrayBuffer()); }
  async function chargerModele(fs) {
    erreur(''); statut('Lecture de la base…'); await tick();
    try {
      S.modele = await PI.lireModele(await octets(fs[0])); S.R = null; S.cles = {};
      $('#nom-modele').textContent = fs[0].name + ' · ' + pl(Object.keys(S.modele.struct).length, 'table', 'tables');
      S.sources.forEach((s) => { s.table = PI.tableDuNom(S.modele.struct, s.nom); s.titres = null; });
      statut(S.sources.length ? '' : 'Déposez maintenant les données.');
    } catch (e) { S.modele = null; $('#nom-modele').textContent = ''; statut(''); erreur(e.message || 'Base illisible.'); }
    afficherSources();
  }
  function reprendre(rows) {                                  // correspondances.csv : table ; colonne ; valeur ; nombre ; proposition ; valeur retenue
    let n = 0; rows.slice(1).forEach((r) => { if (r.length >= 6 && r[5].trim()) { S.retenues[PI.cleRet(r[0], r[1], r[2])] = r[5].trim(); n++; } }); return n;
  }
  async function chargerDonnees(fs) {
    erreur(''); statut('Lecture des fichiers…'); await tick(); const refus = []; let repris = 0;
    for (const f of fs) {
      try {
        const o = await octets(f), base = f.name.replace(/\.[^.]+$/, '');
        if (/\.grist$/i.test(f.name)) throw new Error('« ' + f.name + ' » est une base Grist : déposez-la dans le premier cadre.');
        if (/\.csv$/i.test(f.name)) {
          const rows = PI.lireCSV(PI.decoder(o));
          if (/^correspondances/i.test(base)) { repris += reprendre(rows); continue; }
          if (/^a_corriger/i.test(base)) continue;
          ajouter(f.name, base, rows);
        } else PI.lireClasseur(o).forEach((x, i, t) => { if (x.rows.some((r) => r.some((c) => c.trim()))) ajouter(f.name + ' · ' + x.nom, t.length === 1 && S.modele && !PI.tableDuNom(S.modele.struct, x.nom) ? base : x.nom, x.rows); });
      } catch (e) { refus.push(/Mo\.|Grist/.test(e.message || '') ? e.message : '« ' + f.name + ' » est illisible (fichier abîmé ou protégé par un mot de passe ?).'); }
    }
    S.R = null; if (refus.length) erreur(refus.join(' '));
    statut(repris ? pl(repris, 'choix repris', 'choix repris') + ' du passage précédent.' : S.modele ? '' : 'Déposez aussi la base Grist.'); afficherSources();
  }
  function ajouter(affiche, nom, rows) {
    const s = { affiche, nom, rows, table: S.modele ? PI.tableDuNom(S.modele.struct, nom) : '', titres: null }, i = S.sources.findIndex((x) => x.affiche === affiche);
    if (i >= 0) { s.table = S.sources[i].table || s.table; S.sources[i] = s; } else S.sources.push(s);
  }

  function afficherSources() {
    const L = $('#liste-fichiers'); $('#etape-tables').hidden = !(S.modele && S.sources.length); $('#resultats').hidden = !S.R; L.replaceChildren();
    if (S.modele) {
      S.sources.forEach((s, i) => {
        if (s.titres === null) s.titres = s.table ? PI.devinerTitres(s.rows, S.modele.struct[s.table]) + 1 : 1;
        const sel = h('select', { id: 'table-' + i }, h('option', { value: '', text: 'ne pas utiliser' }), Object.keys(S.modele.struct).sort().map((t) => h('option', { value: t, selected: t === s.table, text: t })));
        sel.addEventListener('change', () => { s.table = sel.value; s.titres = null; S.R = null; afficherSources(); $('#table-' + i).focus(); });
        const li = h('input', { type: 'number', id: 'titres-' + i, min: '1', max: '50', value: String(s.titres) });
        li.addEventListener('change', () => { s.titres = Math.max(1, Math.min(50, Number(li.value) || 1)); S.R = null; $('#resultats').hidden = true; });
        L.appendChild(h('div', { class: 'fichier' + (s.table ? '' : ' ignore') }, h('strong', { text: s.affiche }), h('label', { for: 'table-' + i }, 'Table : ', sel), h('label', { for: 'titres-' + i }, 'Ligne des titres : ', li),
          h('button', { type: 'button', class: 'lien', 'aria-label': 'Retirer ' + s.affiche, text: 'Retirer', onclick: () => { S.sources.splice(i, 1); S.R = null; afficherSources(); } })));
      });
    }
    $('#lancer').disabled = !(S.modele && S.sources.some((s) => s.table));
  }

  /* ---------- contrôle et résultat ---------- */
  async function controler(focus) {
    erreur(''); const f = {}, debuts = {};
    for (const s of S.sources) if (s.table) { if (f[s.table]) { erreur('Deux feuilles remplissent la table « ' + s.table + ' » : réunissez-les, ou mettez l’une des deux sur « ne pas utiliser ».'); return; } f[s.table] = s.rows.slice(s.titres - 1); debuts[s.table] = s.titres; }
    statut('Contrôle en cours…'); await tick();
    try { S.R = PI.preparer(S.modele, f, S.retenues, S.cles, debuts); } catch (e) { statut(''); erreur('Le contrôle s’est arrêté : ' + (e.message || 'erreur inconnue') + '.'); return; }
    statut('Contrôle terminé.'); resultat(); if (focus) $('#titre-resultats').focus();
  }
  function resultat() {
    const R = S.R, B = $('#corps-resultats'); $('#resultats').hidden = false; B.replaceChildren();
    B.appendChild(R.graves ? h('p', { class: 'bloque', text: pl(R.graves, 'point à décider', 'points à décider') + ' avant l’import. Les fichiers peuvent être téléchargés, mais ces valeurs seraient mal importées.' }) : h('p', { class: 'pret', text: 'Prêt à importer : aucun point à décider.' }));
    B.appendChild(h('div', { class: 'actions' }, h('button', { type: 'button', class: 'principal', id: 'telecharger', text: 'Télécharger les fichiers prêts (.zip)', onclick: telecharger }), h('span', { class: 'meta', id: 'fait', role: 'status' })));
    B.appendChild(h('h3', { text: 'Les tables, dans l’ordre d’import' }));
    B.appendChild(tableau('Tables dans l’ordre d’import', ['Ordre', 'Table', 'Lignes lues', 'Lignes prêtes', 'Une ligne est unique par…'], R.ordre.map((t, i) => {
      const cles = S.cles[t] || [], cols = S.modele.struct[t].filter((x) => !x.formule);
      const choix = (rang) => {                                     // une colonne, ou deux ensemble (Site + Repère)
        const id = 'cle-' + i + '-' + rang, sel = h('select', { id, 'aria-label': (rang ? 'Deuxième colonne' : 'Colonne') + ' qui identifie une ligne de ' + t }, h('option', { value: '', text: rang ? '(rien d’autre)' : '(non contrôlé)' }), cols.filter((x) => !rang || x.id !== cles[0]).map((x) => h('option', { value: x.id, selected: cles[rang] === x.id, text: x.label })));
        sel.addEventListener('change', async () => { S.cles[t] = (rang ? [cles[0], sel.value] : [sel.value]).filter(Boolean); if (!S.cles[t].length) delete S.cles[t]; await controler(false); const e = $('#' + id); if (e) e.focus(); });
        return sel;
      };
      return [String(i + 1), t, nb(R.comptes[t].lues), nb(R.comptes[t].pretes), h('span', null, choix(0), cles[0] ? ' et ' : null, cles[0] ? choix(1) : null)];
    })));
    const inc = [...R.inconnues.values()];
    if (inc.length) {
      B.appendChild(h('h3', { text: 'Valeurs à rapprocher' }));
      B.appendChild(h('p', { class: 'aide-etape', text: 'Pour chaque valeur que la base ne connaît pas, choisissez celle à retenir. Une ressemblance est seulement proposée.' }));
      if (inc.some((x) => x.proposition && !x.retenue)) B.appendChild(h('p', null, h('button', { type: 'button', id: 'accepter', text: 'Retenir toutes les propositions', onclick: () => { inc.forEach((x) => { if (x.proposition && !x.retenue) S.retenues[PI.cleRet(x.table, x.colonne, x.valeur)] = x.proposition; }); controler(true); } })));
      const vus = inc.slice(0, 200);
      B.appendChild(tableau('Valeurs à rapprocher', ['Table', 'Colonne', 'Valeur trouvée', 'Lignes', 'Valeur à retenir'], vus.map((x, i) => {
        const poss = x.possibles.slice().sort((a, b) => a.localeCompare(b, 'fr')), tri = x.proposition ? [x.proposition].concat(poss.filter((p) => p !== x.proposition)) : poss;
        const sel = h('select', { id: 'val-' + i, 'aria-label': 'Valeur à retenir pour ' + x.valeur }, h('option', { value: '', text: '(à décider)' }), [...new Set(tri)].slice(0, 2000).map((p) => h('option', { value: p, selected: p === x.retenue, text: p === x.proposition && !x.retenue ? p + '  (proposition)' : p })));
        sel.addEventListener('change', async () => { const k = PI.cleRet(x.table, x.colonne, x.valeur); if (sel.value) S.retenues[k] = sel.value; else delete S.retenues[k]; await controler(false); const e = $('#val-' + i); if (e) e.focus(); });
        return [x.table, x.colonne, x.valeur, nb(x.n), h('span', null, sel, x.proposition && !x.retenue ? h('span', { class: 'meta', text: ' proposition : ' + x.proposition }) : null)];
      })));
      if (inc.length > 200) B.appendChild(h('p', { class: 'meta', text: 'Les 200 premières sur ' + nb(inc.length) + '. Corrigez plutôt le fichier d’origine, ou remplissez « correspondances.csv » du téléchargement puis redéposez-le.' }));
    }
    const G = PI.regrouper(R);
    if (G.length) {
      B.appendChild(h('h3', { text: 'À regarder' }));
      B.appendChild(tableau('Points à regarder', ['Table', 'Problème', 'Où', 'Que faire'], G.map((g) => [g.table, g.probleme + (g.grave ? ' (à décider)' : ''), h('span', null, g.colonnes.map((c) => h('div', { text: c.colonne + (c.lignes.length ? ' : ligne' + (c.lignes.length > 1 ? 's ' : ' ') + c.lignes.slice(0, 12).join(', ') + (c.lignes.length > 12 ? '… (' + nb(c.lignes.length) + ')' : '') : '') }))), g.quoi])));
    }
    const A = Object.keys(R.auto); if (A.length) { B.appendChild(h('h3', { text: 'Corrigé automatiquement' })); B.appendChild(h('ul', null, A.map((k) => h('li', { text: k + ' : ' + nb(R.auto[k]) })))); }
    B.appendChild(h('h3', { text: 'Ensuite, dans Grist' }));
    B.appendChild(h('ol', { class: 'ordre' }, h('li', { text: 'Pour chaque fichier, dans l’ordre des numéros : Ajouter > Importer depuis un fichier, puis choisir la table existante comme destination.' }), h('li', { text: 'Vérifier le nombre de lignes, et qu’aucune cellule n’est rouge dans les colonnes qui visent une autre table.' }), h('li', { text: 'Supprimer les fichiers téléchargés : ils contiennent les données.' })));
  }
  /** Une cellule qui commence comme une formule est neutralisée dans les fichiers destinés à être relus dans un tableur. */
  const neutre = (v) => (/^[=+\-@\t\r]/.test(String(v)) && !/^-?[\d.,]+$/.test(String(v)) ? '\'' + v : v);
  function fichiersPrets() {
    const R = S.R, F = {}; R.ordre.forEach((t, i) => { F[(i + 1) + '_' + t + '.csv'] = PI.versCSV(R.tables[t]); });
    F['preparation.md'] = PI.rapport(R);
    F['a_corriger.csv'] = PI.versCSV([['table', 'ligne du fichier', 'colonne', 'valeur lue', 'problème', 'proposition ou remarque']].concat(R.details.map((l) => l.map(neutre))), ';');
    F['correspondances.csv'] = PI.versCSV([['table', 'colonne', 'valeur trouvée', 'nombre de lignes', 'proposition', 'valeur retenue']].concat([...R.inconnues.values()].map((x) => [x.table, x.colonne, x.valeur, x.n, x.proposition, x.retenue])), ';');
    return F;
  }
  async function telecharger() {
    const z = new racine.JSZip(), F = fichiersPrets(); Object.keys(F).forEach((n) => z.file(n, F[n]));
    const url = URL.createObjectURL(await z.generateAsync({ type: 'blob', compression: 'DEFLATE' })), a = h('a', { href: url, download: 'import_pret.zip', class: 'sr' });
    document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(url); a.remove(); }, 1500);
    $('#fait').textContent = 'Téléchargé : import_pret.zip (' + pl(S.R.ordre.length, 'table', 'tables') + ').';
  }

  $('#v').textContent = racine.APP_VERSION; $('#dv').textContent = String(racine.APP_DATE_VERSION).split('-').reverse().join('/');
  depot('#depot-modele', '#fichier-modele', chargerModele); depot('#depot-donnees', '#fichier-donnees', chargerDonnees);
  $('#lancer').addEventListener('click', () => controler(true));
  window.addEventListener('beforeunload', (e) => { if (S.sources.length && Object.keys(S.retenues).length) { e.preventDefault(); e.returnValue = ''; } });
  racine.__preparer = { S, fichiersPrets, controler };
})(typeof globalThis !== 'undefined' ? globalThis : this);
