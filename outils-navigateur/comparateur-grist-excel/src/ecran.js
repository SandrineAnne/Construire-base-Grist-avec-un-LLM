// SPDX-License-Identifier: EUPL-1.2
/* Comparateur Grist et Excel — écran. RG-01 : tout ce qui vient d'un fichier est inséré avec textContent, jamais en HTML. */
(function (racine) {
  'use strict';
  const CG = racine.CG;
  const S = { g: null, x: null, reglage: CG.reglageVide(), carte: null, titres: [], cle: [], R0: null, ctx: null, fix: null };
  const $ = s => document.querySelector(s);
  const tick = () => new Promise(r => setTimeout(r, 15));
  const fmt = CG.fmtInt;

  function h(tag, props) {
    const e = document.createElement(tag);
    if (props) Object.keys(props).forEach(k => {
      const v = props[k]; if (v === null || v === undefined || v === false) return;
      if (k === 'class') e.className = v;
      else if (k === 'text') e.textContent = v;
      else if (k.slice(0, 2) === 'on') e.addEventListener(k.slice(2), v);
      else e.setAttribute(k, v === true ? '' : v);
    });
    for (let i = 2; i < arguments.length; i++) [].concat(arguments[i]).forEach(c => { if (c == null || c === false) return; e.appendChild(typeof c === 'string' || typeof c === 'number' ? document.createTextNode(String(c)) : c); });
    return e;
  }
  function statut(msg, genre) { const s = $('#statut'); s.textContent = msg || ''; s.className = genre || ''; }
  function erreur(msg) { const e = $('#erreur'); e.textContent = msg || ''; e.hidden = !msg; }
  function telecharger(nom, contenu, type) {
    const url = URL.createObjectURL(contenu instanceof Blob ? contenu : new Blob([contenu], { type: type || 'text/csv;charset=utf-8' }));
    const a = h('a', { href: url, download: nom, class: 'sr' }); document.body.appendChild(a); a.click();
    setTimeout(() => { URL.revokeObjectURL(url); a.remove(); }, 1500);
  }
  const taille = o => o < 1048576 ? Math.max(1, Math.round(o / 1024)) + ' Ko' : (o / 1048576).toFixed(1).replace('.', ',') + ' Mo';
  function horodatage() { const d = new Date(); const z = n => String(n).padStart(2, '0'); return d.getFullYear() + z(d.getMonth() + 1) + z(d.getDate()) + '_' + z(d.getHours()) + z(d.getMinutes()); }
  function carte(libelle, valeur, sous, genre) { return h('div', { class: 'carte ' + (genre || '') }, h('div', { class: 'valeur', text: valeur }), h('div', { class: 'libelle', text: libelle }), sous ? h('div', { class: 'meta', text: sous }) : null); }
  function clsDiag(r) { const d = r.diagnostic || ''; return /^Conforme$/.test(d) ? 'ok' : /^Introuvable|Inconnu|autre valeur|plusieurs valeurs/.test(d) ? 'ko' : /non vérifiable/i.test(d) ? 'discret' : 'attention'; }

  /* tableau filtrable, exportable en CSV (cellules neutralisées) */
  function tableau(titre, cols, lignes, o) {
    o = o || {}; const PAS = o.pas || 300; let montre = PAS, q = '';
    const boite = h('div', { class: 'bloc-tableau' });
    const compte = h('span', { class: 'meta' });
    const filtre = h('input', { type: 'search', placeholder: 'Filtrer…', 'aria-label': 'Filtrer : ' + titre });
    const btn = h('button', { type: 'button', text: 'Exporter en CSV' });
    boite.appendChild(h('div', { class: 'tete-tableau' }, h('h3', { text: titre }), compte, filtre, btn));
    if (o.note) boite.appendChild(h('p', { class: 'meta', text: o.note }));
    const hote = h('div', { class: 'defile' }); boite.appendChild(hote);
    const plus = h('button', { type: 'button', class: 'lien', text: 'Afficher plus de lignes' }); boite.appendChild(plus);
    const filtrees = () => { if (!q) return lignes; const n = q.toLowerCase(); return lignes.filter(r => cols.some(c => String(r[c.k] == null ? '' : r[c.k]).toLowerCase().indexOf(n) >= 0)); };
    function dessiner() {
      const f = filtrees();
      if (!f.length) { hote.replaceChildren(h('p', { class: 'meta', text: 'Aucune ligne.' })); }
      else {
        const t = h('table', null, h('caption', { class: 'sr', text: titre }), h('thead', null, h('tr', null, cols.map(c => h('th', { scope: 'col', class: c.num ? 'num' : null, text: c.t })))));
        const tb = h('tbody');
        f.slice(0, montre).forEach(r => tb.appendChild(h('tr', null, cols.map(c => { const v = r[c.k]; return h('td', { class: [c.num ? 'num' : '', typeof c.cls === 'function' ? c.cls(r) : (c.cls || '')].join(' ').trim() || null, text: v == null ? '' : String(v) }); }))));
        t.appendChild(tb); hote.replaceChildren(t);
      }
      compte.textContent = fmt(f.length) + ' ligne(s)' + (f.length > montre ? ' · ' + fmt(montre) + ' affichées' : '');
      plus.hidden = f.length <= montre;
    }
    filtre.addEventListener('input', () => { q = filtre.value.trim(); montre = PAS; dessiner(); });
    plus.addEventListener('click', () => { montre += 500; dessiner(); });
    btn.addEventListener('click', () => telecharger((o.fichier || 'export') + '.csv', CG.versCSV(cols, filtrees())));
    dessiner(); return boite;
  }
  /* onglets accessibles (flèches gauche/droite) */
  function onglets(hote, liste) {
    const barre = h('div', { class: 'onglets', role: 'tablist', 'aria-label': 'Résultats' }); const panneaux = [], boutons = [];
    liste.forEach((t, i) => {
      const id = 'ong-' + t.id;
      const b = h('button', { type: 'button', role: 'tab', id: id + '-b', 'aria-controls': id, 'aria-selected': i === 0 ? 'true' : 'false', tabindex: i === 0 ? '0' : '-1', text: t.libelle });
      const p = h('section', { role: 'tabpanel', id, 'aria-labelledby': id + '-b', class: 'panneau-resultat' }, t.noeud); p.hidden = i !== 0;
      const ouvrir = () => { boutons.forEach((x, j) => { x.setAttribute('aria-selected', j === i ? 'true' : 'false'); x.tabIndex = j === i ? 0 : -1; panneaux[j].hidden = j !== i; }); };
      b.addEventListener('click', ouvrir);
      b.addEventListener('keydown', e => { if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { const j = (i + (e.key === 'ArrowRight' ? 1 : liste.length - 1)) % liste.length; boutons[j].click(); boutons[j].focus(); e.preventDefault(); } });
      barre.appendChild(b); boutons.push(b); panneaux.push(p);
    });
    hote.replaceChildren(barre, ...panneaux);
  }

  /* ---------- réglages ---------- */
  function listeReglages() {
    const sel = $('#reglage'); sel.replaceChildren(h('option', { value: '', text: 'Générique (aucun réglage métier)' }));
    (racine.COMPARATEUR_PROFILS || []).forEach((p, i) => sel.appendChild(h('option', { value: 'p' + i, text: p.nom })));
  }
  function appliquerReglage(r) {
    S.reglage = r; S.tableCarte = null;
    $('#reglage-desc').textContent = r.description || (r.nom === 'Générique' ? 'Rapprochement des colonnes par leur titre ; aucun contrôle métier.' : '');
    if (r.entete) $('#entete').value = r.entete;
    if (S.g && r.table && S.g.T[r.table]) $('#table').value = r.table;
    if (S.x && r.onglets) cocherOnglets(r.onglets);
    if (S.g && S.x) majTitres();
  }
  function enregistrerReglage() {
    if (!S.g || !S.carte) { statut('Chargez d’abord les deux fichiers et vérifiez la correspondance des colonnes.', 'mauvais'); return; }
    const gt = S.g.T[$('#table').value];
    const colonnes = {}; S.titres.forEach(t => { const m = S.carte.get(t.k); colonnes[t.brut] = m && m.cible ? m.cible : ''; });
    const r = S.reglage;
    const sortie = {
      format: 'comparateur-grist-excel', version: 1, nom: r.nom === 'Générique' ? 'Réglage ' + gt.tableId : r.nom, description: r.description || '',
      table: gt.tableId, onglets: r.onglets || '', entete: parseInt($('#entete').value, 10) || 1, alias: r.alias, colonnes,
      cle: S.cle.map(id => (gt.cols.find(c => c.colId === id) || {}).label || id), separateurs: r.separateurs, comparerParNumero: r.comparerParNumero, regles: r.regles,
      _note: 'Réglage sans aucune donnée : noms de tables et de colonnes, règles. Il peut être partagé.',
    };
    telecharger('reglage-' + gt.tableId + '.json', JSON.stringify(sortie, null, 2), 'application/json');
    statut('Réglage enregistré (il ne contient aucune donnée).', 'bon');
  }

  /* ---------- fichiers ---------- */
  function brancherDepot(zone, input, traiter) {
    const z = $(zone), i = $(input);
    ['dragenter', 'dragover'].forEach(ev => z.addEventListener(ev, e => { e.preventDefault(); z.classList.add('survol'); }));
    ['dragleave', 'drop'].forEach(ev => z.addEventListener(ev, e => { e.preventDefault(); z.classList.remove('survol'); }));
    z.addEventListener('drop', e => { if (e.dataTransfer.files[0]) traiter(e.dataTransfer.files[0]); });
    i.addEventListener('change', () => { if (i.files[0]) traiter(i.files[0]); });
  }
  async function chargerGrist(f) {
    erreur('');
    try {
      if (!/\.grist$/i.test(f.name)) throw new Error('Il faut le document Grist au format .grist (menu de partage du document, « Télécharger le document »).');
      statut('Lecture du document Grist…'); await tick();
      S.g = await CG.ouvrirGrist(new Uint8Array(await f.arrayBuffer()), f.name);
      $('#nom-grist').textContent = f.name + ' · ' + taille(f.size);
      const sel = $('#table'); sel.replaceChildren();
      Object.keys(S.g.T).sort().forEach(n => sel.appendChild(h('option', { value: n, text: n + ' (' + fmt(S.g.T[n].count) + ' lignes)' })));
      if (S.reglage.table && S.g.T[S.reglage.table]) sel.value = S.reglage.table;
      $('#opts-grist').hidden = false;
      statut('Document Grist chargé.', 'bon');
      if (S.x) { choisirMeilleureTable(); majTitres(); }
    } catch (e) { S.g = null; erreur(e.message); statut(''); }
    majBouton();
  }
  async function chargerExcel(f) {
    erreur('');
    try {
      if (!/\.(xlsx|xlsm|xls|xlsb|ods)$/i.test(f.name)) throw new Error('Il faut un classeur Excel (.xlsx, .xlsm, .xls) ou OpenDocument (.ods).');
      statut('Ouverture du classeur (quelques secondes pour un gros fichier)…'); await tick();
      const octets = new Uint8Array(await f.arrayBuffer());
      S.x = { octets, nom: f.name, onglets: CG.listerOnglets(octets) };
      $('#nom-excel').textContent = f.name + ' · ' + taille(f.size);
      const boite = $('#liste-onglets'); boite.replaceChildren();
      S.x.onglets.forEach((n, i) => {
        const cb = h('input', { type: 'checkbox', id: 'ong' + i, value: n });
        cb.addEventListener('change', () => { majTitres(); majBouton(); });
        boite.appendChild(h('label', { for: 'ong' + i }, cb, ' ' + n));
      });
      if (!cocherOnglets(S.reglage.onglets) && S.x.onglets.length === 1) boite.querySelector('input').checked = true;
      $('#opts-excel').hidden = false;
      statut('Classeur chargé : cochez les onglets à comparer.', 'bon');
      if (S.g) { choisirMeilleureTable(); majTitres(); }
    } catch (e) { S.x = null; erreur('Impossible de lire ce classeur : ' + e.message + '. S’il est protégé par un mot de passe, retirez la protection dans Excel puis enregistrez-le.'); statut(''); }
    majBouton();
  }
  function cocherOnglets(motif) {
    if (!motif) return false; let re; try { re = new RegExp(motif, 'i'); } catch (e) { return false; }
    let n = 0; document.querySelectorAll('#liste-onglets input').forEach(c => { c.checked = re.test(c.value); if (c.checked) n++; });
    return n > 0;
  }
  const ongletsCoches = () => Array.from(document.querySelectorAll('#liste-onglets input:checked')).map(c => c.value);
  function choisirMeilleureTable() {
    if (S.reglage.table && S.g.T[S.reglage.table]) { $('#table').value = S.reglage.table; return; }
    const noms = ongletsCoches().length ? ongletsCoches() : S.x.onglets.slice(0, 1);
    let titres;
    try { titres = new Set(CG.titresReunis(CG.lireOnglets(S.x.octets, noms, parseInt($('#entete').value, 10) || 1, 5, S.reglage.alias)).map(t => t.k)); } catch (e) { return; }
    let best = null, score = 0;
    Object.keys(S.g.T).forEach(n => { const s = S.g.T[n].cols.filter(c => titres.has(CG.norm(c.label)) || titres.has(CG.norm(c.colId))).length; if (s > score) { score = s; best = n; } });
    if (best) $('#table').value = best;
  }

  /* ---------- correspondance des colonnes ---------- */
  function majTitres() {
    const zone = $('#etape-colonnes');
    if (!S.g || !S.x || !ongletsCoches().length) { zone.hidden = true; S.carte = null; return; }
    try {
      const entete = Math.max(1, parseInt($('#entete').value, 10) || 1);
      const tables = CG.lireOnglets(S.x.octets, ongletsCoches(), entete, 300, S.reglage.alias);
      S.titres = CG.titresReunis(tables);
      const gt = S.g.T[$('#table').value];
      if (!S.titres.length) { zone.hidden = true; erreur('Aucun titre de colonne trouvé à la ligne ' + entete + ' : vérifiez le numéro de la ligne des titres.'); return; }
      erreur('');
      /* les choix faits à la main et la clé sont gardés tant que la table ne change pas */
      const memeTable = S.tableCarte === gt.tableId;
      const manuels = new Map(); if (memeTable && S.carte) S.carte.forEach((m, k) => { if (m.etat === 'manuel' || (m.etat === 'reglage' && !m.cible)) manuels.set(k, m); });
      const cleAvant = memeTable ? S.cle.slice() : [];
      S.carte = CG.proposerColonnes(S.titres, gt, S.reglage);
      manuels.forEach((m, k) => { if (S.carte.has(k) && (!m.cible || gt.cols.some(c => c.colId === m.cible))) S.carte.set(k, { cible: m.cible, etat: m.etat }); });
      S.tableCarte = gt.tableId;
      const cibles = new Set(Array.from(S.carte.values()).map(m => m.cible).filter(Boolean));
      S.cle = cleAvant.length && cleAvant.every(id => cibles.has(id)) ? cleAvant : CG.cleParDefaut(gt, S.reglage, S.carte);
      dessinerColonnes(gt); zone.hidden = false;
    } catch (e) { erreur('Lecture des titres impossible : ' + e.message); }
  }
  const ETATS = { auto: 'Même titre', reglage: 'Fixé par le réglage', propose: 'Titre ressemblant : à vérifier', manuel: 'Choisi par vous', aucun: 'Non reliée' };
  function dessinerColonnes(gt) {
    const tb = h('tbody');
    S.titres.forEach((t, i) => {
      const m = S.carte.get(t.k);
      const sel = h('select', { id: 'map' + i, 'aria-label': 'Colonne Grist pour « ' + t.brut + ' »' }, h('option', { value: '', text: '— ne pas importer —' }));
      gt.cols.filter(c => !c.isFormula).forEach(c => sel.appendChild(h('option', { value: c.colId, text: c.label + (c.label !== c.colId ? ' [' + c.colId + ']' : '') + ' · ' + c.type })));
      const calc = gt.cols.filter(c => c.isFormula);
      if (calc.length) { const og = h('optgroup', { label: 'Colonnes calculées (rien à importer)' }); calc.forEach(c => og.appendChild(h('option', { value: c.colId, text: c.label + ' · calculée' }))); sel.appendChild(og); }
      sel.value = m.cible || '';
      const etat = h('td', { class: m.etat === 'propose' ? 'attention' : (m.cible ? 'ok' : (t.remplies ? 'ko' : 'discret')), text: m.cible || m.etat === 'reglage' ? ETATS[m.etat] : (t.remplies ? 'Non reliée : données perdues' : 'Non reliée (vide)') });
      sel.addEventListener('change', () => {
        m.cible = sel.value; m.etat = sel.value ? 'manuel' : 'reglage';
        etat.className = sel.value ? 'ok' : 'discret'; etat.textContent = sel.value ? ETATS.manuel : 'Écartée par vous';
        dessinerCle(gt);
      });
      tb.appendChild(h('tr', null, h('td', null, h('b', { text: t.brut })), h('td', { class: 'meta', text: Object.keys(t.parOnglet).join(', ') }), h('td', { class: 'num', text: fmt(t.remplies) }), h('td', { class: 'meta', text: t.exemples.join(' · ') }), h('td', null, sel), etat));
    });
    $('#table-colonnes').replaceChildren(h('table', null, h('caption', { class: 'sr', text: 'Correspondance des colonnes' }),
      h('thead', null, h('tr', null, ['Colonne Excel', 'Onglets', 'Remplies (300 premières lignes)', 'Exemples', 'Colonne Grist', 'État'].map(x => h('th', { scope: 'col', text: x })))), tb));
    dessinerCle(gt);
  }
  function dessinerCle(gt) {
    const cibles = new Set(Array.from(S.carte.values()).map(m => m.cible).filter(Boolean));
    S.cle = S.cle.filter(id => cibles.has(id));
    const boite = $('#cle-colonnes'); boite.replaceChildren();
    gt.cols.filter(c => cibles.has(c.colId) && !c.isFormula).forEach((c, i) => {
      const cb = h('input', { type: 'checkbox', id: 'cle' + i, value: c.colId }); cb.checked = S.cle.indexOf(c.colId) >= 0;
      cb.addEventListener('change', () => { S.cle = Array.from(document.querySelectorAll('#cle-colonnes input:checked')).map(x => x.value); });
      boite.appendChild(h('label', { for: 'cle' + i }, cb, ' ' + c.label));
    });
    if (!boite.children.length) boite.appendChild(h('span', { class: 'meta', text: 'Reliez d’abord des colonnes.' }));
  }
  function majBouton() { $('#lancer').disabled = !(S.g && S.x && ongletsCoches().length && S.carte); }

  /* ---------- comparaison ---------- */
  async function lancer() {
    erreur('');
    try {
      $('#lancer').disabled = true; $('#resultats').hidden = true;
      const entete = Math.max(1, parseInt($('#entete').value, 10) || 1);
      const max = Math.max(100, parseInt($('#max-lignes').value, 10) || 20000);
      statut('Lecture des onglets Excel…'); await tick();
      const tables = CG.lireOnglets(S.x.octets, ongletsCoches(), entete, max, S.reglage.alias);
      statut('Comparaison en cours…'); await tick();
      S.ctx = CG.contexte(S.g, $('#table').value, tables, S.carte, S.cle, S.reglage);
      S.R0 = CG.analyser(S.ctx, 70); S.fix = null;
      afficher(S.R0);
      statut('Comparaison terminée.', 'bon');
      $('#resultats').hidden = false; $('#titre-resultats').focus();
    } catch (e) { console.error(e); erreur('La comparaison a échoué : ' + e.message); statut(''); }
    finally { majBouton(); }
  }

  function afficher(R) {
    const ctx = R.ctx, gt = ctx.gt, liste = [];
    /* Synthèse */
    const syn = h('div');
    syn.appendChild(h('p', { text: 'Document Grist : ' + ctx.g.file + ' · table « ' + R.tableId + ' » (' + fmt(gt.count) + ' lignes) · onglets Excel : ' + R.onglets.join(', ') + ' · réglage : ' + ctx.reglage.nom + '.' }));
    const pbVal = R.pbValeurs.filter(r => r._p <= 1).reduce((a, r) => a + r.occ, 0);
    syn.appendChild(h('div', { class: 'cartes' },
      carte('Lignes Excel lues', fmt(R.nbLignes), R.onglets.length + ' onglet(s)'),
      carte('Colonnes reliées', fmt(R.nb.reliees), fmt(R.nb.aVerifier) + ' à vérifier', R.nb.aVerifier ? 'attention' : ''),
      carte('Colonnes Excel non reliées', fmt(R.nb.excelSeul), 'avec des données qui seraient perdues', R.nb.excelSeul ? 'critique' : ''),
      carte('Valeurs hors liste ou référentiel', fmt(pbVal), 'cellules à corriger avant l’import', pbVal ? 'critique' : ''),
      carte('Valeurs de type incorrect', fmt(R.nbTypesKo), 'dates, nombres, cases à cocher illisibles', R.nbTypesKo ? 'critique' : ''),
      R.cle ? carte('Lignes déjà dans Grist', fmt(R.cle.paires.length), fmt(R.cle.avecEcarts) + ' avec écarts · ' + fmt(R.cle.seulesExcel.length) + ' nouvelles', R.cle.avecEcarts ? 'attention' : '') : carte('Lignes déjà dans Grist', '—', 'choisissez une clé pour le savoir', 'mineur'),
      carte('Alertes', fmt(R.alertes.length), 'contrôles du réglage, doublons, clés incomplètes', R.alertes.length ? 'attention' : '')));
    const notes = h('ul');
    if (gt.count === 0) notes.appendChild(h('li', { text: 'La table Grist est vide dans ce fichier : seuls la structure et le contrôle des valeurs sont utiles. Pour un contrôle complet, téléchargez le document en service.' }));
    if (R.synValeurs.some(s => s.nonVerifiables)) notes.appendChild(h('li', { text: 'Certaines tables liées sont vides dans ce fichier : leurs valeurs sont « non vérifiables ».' }));
    if (R.nb.excelSeul) notes.appendChild(h('li', { text: R.nb.excelSeul + ' colonne(s) Excel portent des données sans colonne Grist reliée (onglet Colonnes).' }));
    R.parOnglet.filter(o => o.limite).forEach(o => notes.appendChild(h('li', { class: 'alerte-texte', text: 'Limite de lecture atteinte pour l’onglet ' + o.onglet + ' : augmentez le nombre maximum de lignes lues.' })));
    if (!ctx.cle.length) notes.appendChild(h('li', { text: 'Aucune clé choisie : l’outil ne peut pas dire quelles lignes sont déjà dans Grist. Cochez les colonnes qui identifient une ligne (étape 4) puis relancez.' }));
    if (notes.children.length) syn.appendChild(notes);
    syn.appendChild(tableau('Lecture par onglet', [{ k: 'onglet', t: 'Onglet' }, { k: 'lignes', t: 'Lignes avec données', num: 1 }, { k: 'erreurs', t: 'Cellules en erreur (#N/A…)', num: 1 }, { k: 'limite', t: 'Limite atteinte' }], R.parOnglet, { fichier: 'lecture_onglets' }));
    liste.push({ id: 'synthese', libelle: 'Synthèse', noeud: syn });

    /* Colonnes */
    const col = h('div');
    col.appendChild(tableau('Comparaison colonne par colonne', [{ k: 'colonne', t: 'Colonne' }, { k: 'statut', t: 'Statut', cls: r => r.statut === 'Reliée' ? (r._p <= 1 ? 'attention' : 'ok') : (r._p === 0 ? 'ko' : 'discret') }, { k: 'excel', t: 'Excel (onglet, colonne, nature, remplissage)', cls: 'pre' }, { k: 'grist', t: 'Grist (titre, identifiant, type)' }, { k: 'remarque', t: 'Remarque' }], R.colonnes, { fichier: 'comparaison_colonnes', note: 'Écarts en premier. Pour changer une correspondance, revenez à l’étape 4 puis relancez.' }));
    if (R.series.length) col.appendChild(tableau('Séries de colonnes numérotées', [{ k: 'serie', t: 'Série' }, { k: 'colonnes', t: 'Colonnes', num: 1 }, { k: 'premiere', t: 'Première' }, { k: 'derniere', t: 'Dernière' }, { k: 'remplies', t: 'Cellules remplies', num: 1 }, { k: 'grist', t: 'Dans Grist' }, { k: 'conseil', t: 'Conseil' }], R.series, { fichier: 'series_repetees' }));
    liste.push({ id: 'colonnes', libelle: 'Colonnes', noeud: col });

    /* Valeurs */
    const val = h('div');
    val.appendChild(tableau('Valeurs à rapprocher des listes de choix et des tables liées', [{ k: 'referentiel', t: 'Liste ou table liée' }, { k: 'colonnes', t: 'Colonnes' }, { k: 'distinctes', t: 'Valeurs distinctes', num: 1 }, { k: 'occ', t: 'Cellules', num: 1 }, { k: 'conformes', t: 'Conformes', num: 1 }, { k: 'normaliser', t: 'À normaliser', num: 1 }, { k: 'introuvables', t: 'Introuvables', num: 1 }, { k: 'nonVerifiables', t: 'Non vérifiables', num: 1 }], R.synValeurs, { fichier: 'valeurs_synthese' }));
    val.appendChild(tableau('Valeurs non conformes', [{ k: 'referentiel', t: 'Liste ou table liée' }, { k: 'colonnes', t: 'Colonnes' }, { k: 'valeur', t: 'Valeur dans Excel' }, { k: 'occ', t: 'Cellules', num: 1 }, { k: 'diagnostic', t: 'Diagnostic', cls: clsDiag }, { k: 'proposition', t: 'Valeur Grist proche' }, { k: 'exemples', t: 'Exemples (onglet:ligne)' }], R.pbValeurs, { fichier: 'valeurs_non_conformes', note: 'Une valeur introuvable dans une table liée doit y être créée avant l’import, ou corrigée dans « Corriger et exporter » ; sinon la référence reste vide ou en rouge.' }));
    val.appendChild(tableau('Dates, nombres et cases à cocher', [{ k: 'colonne', t: 'Colonne Grist' }, { k: 'type', t: 'Type' }, { k: 'valeur', t: 'Valeur dans Excel' }, { k: 'n', t: 'Cellules', num: 1 }, { k: 'probleme', t: 'Ce qui se passera', cls: r => r.ok ? 'attention' : 'ko' }, { k: 'ex', t: 'Exemples' }], R.types.map(x => Object.assign({}, x, { probleme: (x.ok ? 'Converti : ' : 'Laissé tel quel (en rouge dans Grist) : ') + x.probleme, ex: x.ex.join(' ; ') })), { fichier: 'valeurs_types', note: 'Les dates sont lues jour/mois/année. Une valeur « laissée telle quelle » s’affichera en rouge dans Grist : corrigez-la dans Excel.' }));
    liste.push({ id: 'valeurs', libelle: 'Valeurs', noeud: val });

    /* Lignes */
    if (R.cle) {
      const L = R.cle, lig = h('div');
      lig.appendChild(h('p', { text: 'Rapprochement par la clé : ' + L.colonnes.join(' + ') + '. ' + fmt(L.paires.length) + ' ligne(s) Excel déjà dans Grist (' + fmt(L.identiques) + ' identiques, ' + fmt(L.avecEcarts) + ' avec écarts), ' + fmt(L.seulesExcel.length) + ' absente(s) de Grist, ' + fmt(L.seulesGrist.length) + ' ligne(s) Grist absente(s) d’Excel, ' + fmt(L.doublons) + ' doublon(s) dans Excel, ' + fmt(L.incompletes) + ' clé(s) incomplète(s).' }));
      const colsCle = ctx.cle.map(id => gt.cols.find(c => c.colId === id));
      const vueExcel = rec => { const o = { onglet: rec._onglet, ligne: rec._ref }; ctx.reliees.slice(0, 8).forEach(x => { o[x.k] = rec.v[x.k] === undefined ? '' : String(rec.v[x.k]); }); return o; };
      const colsVue = [{ k: 'onglet', t: 'Onglet' }, { k: 'ligne', t: 'Ligne', num: 1 }].concat(ctx.reliees.slice(0, 8).map(x => ({ k: x.k, t: x.titre.brut })));
      lig.appendChild(tableau('Lignes Excel absentes de Grist (à importer)', colsVue, L.seulesExcel.map(vueExcel), { fichier: 'lignes_absentes_de_grist' }));
      lig.appendChild(tableau('Lignes déjà dans Grist : écarts colonne par colonne', [{ k: 'cle', t: 'Clé' }, { k: 'onglet', t: 'Onglet' }, { k: 'ligne', t: 'Ligne Excel', num: 1 }, { k: 'idGrist', t: 'Ligne Grist', num: 1 }, { k: 'colonne', t: 'Colonne' }, { k: 'excel', t: 'Excel' }, { k: 'grist', t: 'Grist' }], L.ecarts, { fichier: 'ecarts_lignes' }));
      lig.appendChild(tableau('Lignes Grist absentes d’Excel', [{ k: 'id', t: 'Ligne Grist', num: 1 }, { k: 'cle', t: 'Clé' }], L.seulesGrist.map(r => ({ id: r.id, cle: colsCle.map(c => CG.valeurGrist(ctx.g, c, r[c.colId], 0)).join(' · ') })), { fichier: 'lignes_grist_absentes_d_excel' }));
      liste.push({ id: 'lignes', libelle: 'Lignes', noeud: lig });
    }

    /* Contrôles */
    if (R.alertes.length || R.couples) {
      const ctl = h('div');
      const parType = {}; R.alertes.forEach(a => { parType[a.probleme] = (parType[a.probleme] || 0) + 1; });
      ctl.appendChild(tableau('Synthèse des alertes', [{ k: 'probleme', t: 'Alerte' }, { k: 'n', t: 'Nombre', num: 1 }], Object.keys(parType).map(p => ({ probleme: p, n: parType[p] })).sort((a, b) => b.n - a.n), { fichier: 'alertes_synthese' }));
      if (R.couples) ctl.appendChild(tableau('Couples ' + R.couples.libelle + ' à rattacher à ' + R.couples.table, [{ k: 'a', t: R.couples.ta }, { k: 'b', t: R.couples.tb }, { k: 'occ', t: 'Lignes', num: 1 }, { k: 'diagnostic', t: 'Diagnostic', cls: clsDiag }, { k: 'exemples', t: 'Exemples' }], R.couples.lignes, { fichier: 'couples_a_rattacher', note: R.couples.vide ? 'La table ' + R.couples.table + ' est vide dans ce fichier.' : fmt(R.couples.ok) + ' couple(s) conforme(s) sur ' + fmt(R.couples.total) + ' (non listés).' }));
      ctl.appendChild(tableau('Détail des alertes (ligne Excel à reprendre)', [{ k: 'onglet', t: 'Onglet' }, { k: 'ligne', t: 'Ligne', num: 1 }, { k: 'probleme', t: 'Alerte' }, { k: 'detail', t: 'Détail' }], R.alertes, { fichier: 'alertes_detail' }));
      liste.push({ id: 'controles', libelle: 'Contrôles', noeud: ctl });
    }

    liste.push({ id: 'corriger', libelle: 'Corriger et exporter', noeud: ecranCorrection(R) });
    liste.push({ id: 'aide', libelle: 'Aide', noeud: aide() });
    onglets($('#onglets-resultats'), liste);
  }

  /* ---------- correction et export ---------- */
  function ecranCorrection(R) {
    const racineC = h('div');
    const fx = S.fix = { params: { seuil: 70, autoNorm: true, autoChoix: true }, corr: [], filtre: 'prop', q: '', montre: 300, ap: null, R2: null, ctx2: null };
    fx.corr = CG.construireCorrespondance(R, fx.params);
    racineC.appendChild(h('p', { text: 'Remplacez les valeurs Excel par celles qu’attend Grist : correspondance exacte, puis à la casse et aux accents près, puis approximative. Rien n’est modifié dans votre classeur : l’outil prépare un nouveau fichier.' }));
    racineC.appendChild(h('ul', null,
      h('li', { text: 'Accepté d’office (réglable) : les valeurs identiques à la casse, aux accents ou aux espaces près ; et, pour les listes de choix, les valeurs approchantes.' }),
      h('li', { text: 'Jamais sans votre accord : les rapprochements approximatifs sur des noms ou des tables liées, les mots permutés, les numéros. Un rapprochement approximatif peut confondre deux personnes (homonymes).' }),
      h('li', { text: 'Une valeur sans « valeur retenue » reste telle quelle : rien n’est effacé. Elle est listée dans la feuille A_traiter_dans_Grist.' })));
    const seuil = h('input', { type: 'number', id: 'seuil', min: '50', max: '100', value: '70' });
    const autoN = h('input', { type: 'checkbox', id: 'auto-norm' }); autoN.checked = true;
    const autoC = h('input', { type: 'checkbox', id: 'auto-choix' }); autoC.checked = true;
    racineC.appendChild(h('div', { class: 'filtres' },
      h('label', { for: 'seuil' }, 'Seuil de ressemblance (50 à 100)', seuil),
      h('label', { for: 'auto-norm', class: 'en-ligne' }, autoN, ' Accepter d’office les écarts de casse, d’accents et d’espaces'),
      h('label', { for: 'auto-choix', class: 'en-ligne' }, autoC, ' Accepter d’office les valeurs approchantes des listes de choix'),
      h('button', { type: 'button', text: 'Recalculer les propositions', onclick: () => {
        if (fx.corr.some(m => m.retenue !== m.auto) && !racine.confirm('Recalculer efface vos choix dans la table. Continuer ?')) return;
        fx.params = { seuil: Math.min(100, Math.max(50, parseFloat(seuil.value) || 70)), autoNorm: autoN.checked, autoChoix: autoC.checked };
        fx.corr = CG.construireCorrespondance(R, fx.params); fx.montre = 300; dessiner();
      } })));

    const hote = h('div', { class: 'bloc-tableau' }); racineC.appendChild(hote);
    const filtre = h('select', { 'aria-label': 'Lignes affichées' }, h('option', { value: 'prop', text: 'Avec une proposition' }), h('option', { value: 'todo', text: 'Sans valeur retenue' }), h('option', { value: 'valider', text: 'Propositions à valider' }), h('option', { value: 'ok', text: 'Avec valeur retenue' }), h('option', { value: 'tout', text: 'Toutes' }));
    filtre.addEventListener('change', () => { fx.filtre = filtre.value; fx.montre = 300; dessiner(); });
    const cherche = h('input', { type: 'search', placeholder: 'Filtrer…', 'aria-label': 'Filtrer la table de correspondance' });
    cherche.addEventListener('input', () => { fx.q = cherche.value.trim().toLowerCase(); fx.montre = 300; dessiner(); });
    const scoreMin = h('input', { type: 'number', id: 'score-bloc', min: '50', max: '100', value: '85' });
    const avecRef = h('input', { type: 'checkbox', id: 'bloc-ref' });
    const enBloc = h('button', { type: 'button', text: 'Accepter les propositions au-dessus du score', onclick: () => {
      const min = parseFloat(scoreMin.value) || 85; let n = 0;
      fx.corr.forEach(m => { if (CG.clean(m.retenue) || !m.candidat || CG.A_VALIDER.indexOf(m.methode) < 0 || m.score < min) return; if (m.kind === 'Ref' && !avecRef.checked) return; m.retenue = m.candidat; n++; });
      statut(n + ' proposition(s) acceptée(s).', 'bon'); dessiner();
    } });
    const exp = h('button', { type: 'button', text: 'Exporter la table (CSV)', onclick: () => telecharger('table_de_correspondance.csv', CG.versCSV([{ k: 'referentiel', t: 'Liste ou table liée' }, { k: 'valeur', t: 'Valeur Excel' }, { k: 'occ', t: 'Cellules' }, { k: 'meth', t: 'Méthode' }, { k: 'score', t: 'Score' }, { k: 'candidat', t: 'Proposition' }, { k: 'retenue', t: 'Valeur retenue' }], fx.corr.map(m => Object.assign({ meth: CG.METHODES[m.methode] }, m)))) });
    const imp = h('input', { type: 'file', id: 'recharger', accept: '.csv' });
    imp.addEventListener('change', async () => {
      if (!imp.files[0]) return;
      const rows = CG.lireCSV(await imp.files[0].text()); const t = (rows[0] || []).map(CG.norm);
      const ir = t.indexOf('liste ou table liee'), iv = t.indexOf('valeur excel'), ik = t.indexOf('valeur retenue');
      if (ir < 0 || iv < 0 || ik < 0) { statut('Fichier non reconnu : colonnes attendues « Liste ou table liée », « Valeur Excel », « Valeur retenue ».', 'mauvais'); return; }
      const idx = new Map(fx.corr.map(m => [m.referentiel + CG.SEP + m.valeur, m])); let n = 0;
      rows.slice(1).forEach(r => { const m = idx.get(r[ir] + CG.SEP + r[iv]); if (m && CG.clean(r[ik])) { m.retenue = r[ik]; n++; } });
      statut(n + ' valeur(s) retenue(s) rechargée(s).', 'bon'); dessiner(); imp.value = '';
    });
    const etatCls = m => CG.clean(m.retenue) ? 'ok' : (CG.A_VALIDER.indexOf(m.methode) >= 0 ? 'attention' : 'ko');
    function dessiner() {
      const reste = fx.corr.filter(m => !CG.clean(m.retenue));
      const vis = fx.corr.filter(m => {
        const a = !!CG.clean(m.retenue);
        if (fx.filtre === 'todo' && a) return false;
        if (fx.filtre === 'prop' && !m.candidat) return false;
        if (fx.filtre === 'valider' && (a || CG.A_VALIDER.indexOf(m.methode) < 0)) return false;
        if (fx.filtre === 'ok' && !a) return false;
        if (fx.q && ![m.referentiel, m.valeur, m.retenue, m.candidat, m.colonnes].some(x => String(x || '').toLowerCase().indexOf(fx.q) >= 0)) return false;
        return true;
      });
      const t = h('table', null, h('caption', { class: 'sr', text: 'Table de correspondance' }), h('thead', null, h('tr', null, ['Liste ou table liée', 'Valeur dans Excel', 'Cellules', 'Méthode', 'Propositions (cliquer pour retenir)', 'Valeur retenue (modifiable)', 'Exemples'].map(x => h('th', { scope: 'col', text: x })))));
      const tb = h('tbody');
      vis.slice(0, fx.montre).forEach((m, i) => {
        const inp = h('input', { type: 'text', class: 'saisie', 'aria-label': 'Valeur retenue pour « ' + m.valeur + ' »' }); inp.value = m.retenue;
        const meth = h('td', { class: etatCls(m), text: CG.METHODES[m.methode] + (m.score && ['FUZZY', 'NUMERO_MULTIPLE'].indexOf(m.methode) >= 0 ? ' · ' + m.score : '') + '' });
        inp.addEventListener('input', () => { m.retenue = inp.value; meth.className = etatCls(m); });
        const props = h('td');
        m.candidats.slice(0, 6).forEach(c => props.appendChild(h('button', { type: 'button', class: 'pastille', text: c, title: 'Retenir cette valeur', onclick: () => { m.retenue = c; inp.value = c; meth.className = 'ok'; } })));
        if (m.candidats.length > 6) props.appendChild(h('span', { class: 'meta', text: ' … +' + (m.candidats.length - 6) }));
        tb.appendChild(h('tr', null, h('td', { text: m.referentiel }), h('td', { text: m.valeur }), h('td', { class: 'num', text: fmt(m.occ) }), meth, props, h('td', null, inp), h('td', { class: 'meta', text: m.exemples })));
      });
      t.appendChild(tb);
      hote.replaceChildren(
        h('div', { class: 'tete-tableau' }, h('h3', { text: 'Table de correspondance : valeur Excel → valeur Grist' }), h('span', { class: 'meta', text: fmt(fx.corr.length - reste.length) + ' avec valeur retenue · ' + fmt(reste.length) + ' sans (' + fmt(reste.reduce((a, m) => a + m.occ, 0)) + ' cellules)' }), filtre, cherche),
        h('div', { class: 'tete-tableau' }, h('label', { for: 'score-bloc' }, 'Score minimal ', scoreMin), h('label', { for: 'bloc-ref', class: 'en-ligne' }, avecRef, ' y compris les tables liées (noms…)'), enBloc, exp, h('label', { for: 'recharger' }, 'Recharger une table : ', imp)),
        h('p', { class: 'meta', text: 'Les valeurs déjà conformes ne figurent pas ici. La table exportée contient des valeurs de vos fichiers : gardez-la sur votre poste.' }),
        h('div', { class: 'defile' }, vis.length ? t : h('p', { class: 'meta', text: 'Aucune ligne pour ce filtre.' })),
        ...(vis.length > fx.montre ? [h('button', { type: 'button', class: 'lien', text: 'Afficher plus (' + fmt(vis.length - fx.montre) + ' restantes)', onclick: () => { fx.montre += 500; dessiner(); } })] : []));
    }
    dessiner();

    /* options et application */
    const opt = (id, texte, coche, cache) => { const c = h('input', { type: 'checkbox', id }); c.checked = !!coche; return { c, l: cache ? null : h('label', { for: id, class: 'en-ligne' }, c, ' ' + texte) }; };
    const oNouv = opt('o-nouv', 'N’exporter que les lignes absentes de Grist (même clé) : évite les doublons', R.cle && R.ctx.gt.count > 0, !R.cle);
    const oCle = opt('o-cle', 'Exclure les lignes dont la clé est incomplète', !!R.cle, !R.cle);
    const aPerime = (R.ctx.reglage.regles || []).some(r => r.type === 'perime' && r.exclure);
    const oPer = opt('o-per', 'Exclure les lignes signalées comme périmées par le réglage', false, !aPerime);
    const oCop = opt('o-cop', 'Ajouter une copie corrigée de chaque onglet Excel', true);
    const apres = h('div');
    const dl = h('button', { type: 'button', class: 'principal', text: 'Télécharger le fichier à importer (.xlsx)', disabled: true, onclick: () => {
      try {
        const options = { nouvellesSeules: oNouv.c.checked, exclureCle: oCle.c.checked, exclurePerime: oPer.c.checked, copies: oCop.c.checked };
        const E = CG.construireImport(fx.ctx2, fx.R2, options);
        const octets = CG.classeurImport(fx.ctx2, fx.R2, E, fx.corr, fx.ap.journal, S.R0, options);
        telecharger('Import_' + fx.ctx2.tableId + '_' + horodatage() + '.xlsx', new Blob([octets], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' }));
        statut('Fichier préparé : ' + fmt(E.lignes.length) + ' ligne(s) à importer, ' + fmt(E.exclues.length) + ' exclue(s).', 'bon');
      } catch (e) { console.error(e); erreur('Erreur pendant la préparation du fichier : ' + e.message); }
    } });
    const appliquer = h('button', { type: 'button', class: 'principal', text: 'Appliquer les corrections et vérifier', onclick: async () => {
      try {
        appliquer.disabled = true; statut('Application des corrections…'); await tick();
        fx.ap = CG.appliquerCorrespondance(R.ctx, fx.corr);
        fx.ctx2 = CG.contexte(R.ctx.g, R.tableId, fx.ap.tables, R.ctx.carte, R.ctx.cle, R.ctx.reglage);
        fx.R2 = CG.analyser(fx.ctx2, fx.params.seuil);
        dessinerApres(); dl.disabled = false; statut('Corrections appliquées, deuxième vérification faite.', 'bon');
      } catch (e) { console.error(e); erreur('Erreur : ' + e.message); } finally { appliquer.disabled = false; }
    } });
    racineC.appendChild(h('div', { class: 'cadre-export' }, [oNouv.l, oCle.l, oPer.l, oCop.l].filter(Boolean).map(l => h('div', null, l)), h('div', { class: 'actions' }, appliquer, dl)));
    racineC.appendChild(apres);
    function dessinerApres() {
      const R2 = fx.R2, pb = R.pbValeurs.filter(r => r._p <= 1), pa = R2.pbValeurs.filter(r => r._p <= 1);
      const oB = pb.reduce((a, r) => a + r.occ, 0), oA = pa.reduce((a, r) => a + r.occ, 0);
      apres.replaceChildren(h('h3', { text: 'Après correction' }),
        h('div', { class: 'cartes' },
          carte('Cellules corrigées', fmt(fx.ap.journal.length), 'remplacées par la valeur Grist retenue'),
          carte('Cellules hors liste ou référentiel', fmt(oB) + ' → ' + fmt(oA), 'avant → après', oA ? 'attention' : ''),
          carte('Valeurs encore à traiter', fmt(pa.length), 'valeurs distinctes (feuille A_traiter_dans_Grist)', pa.length ? 'attention' : ''),
          carte('Valeurs de type incorrect', fmt(R2.nbTypesKo), 'à corriger dans Excel', R2.nbTypesKo ? 'critique' : '')),
        tableau('Reste à traiter', [{ k: 'referentiel', t: 'Liste ou table liée' }, { k: 'valeur', t: 'Valeur restante' }, { k: 'occ', t: 'Cellules', num: 1 }, { k: 'diagnostic', t: 'Diagnostic', cls: clsDiag }, { k: 'proposition', t: 'Proposition' }, { k: 'exemples', t: 'Exemples' }], pa, { fichier: 'reste_a_traiter' }),
        tableau('Journal des corrections', [{ k: 'onglet', t: 'Onglet' }, { k: 'ligne', t: 'Ligne', num: 1 }, { k: 'colonne', t: 'Colonne' }, { k: 'avant', t: 'Avant' }, { k: 'apres', t: 'Après' }, { k: 'methode', t: 'Méthode' }], fx.ap.journal, { fichier: 'journal_corrections' }));
    }
    return racineC;
  }

  function aide() {
    const d = h('div', { class: 'aide' });
    const bloc = (titre, items) => { d.appendChild(h('h3', { text: titre })); d.appendChild(h('ul', null, items.map(t => h('li', { text: t })))); };
    bloc('À quoi sert l’outil', ['Avant d’importer un classeur Excel dans une table Grist existante : vérifier que les colonnes se correspondent, que les valeurs respectent les listes de choix et les tables liées, et repérer les lignes déjà présentes.', 'Préparer un fichier propre à importer, avec la trace de chaque correction.']);
    bloc('Confidentialité', ['La page fonctionne sans connexion : les fichiers sont lus par votre navigateur, en mémoire, et rien n’est envoyé (la page interdit toute connexion).', 'Fermez l’onglet et tout est effacé. Les fichiers exportés contiennent vos données : rangez-les et supprimez-les comme les fichiers sources.', 'Un réglage enregistré (.json) ne contient aucune donnée : il peut être partagé.']);
    bloc('Fichiers attendus', ['Grist : le document téléchargé au format .grist (menu de partage du document, « Télécharger le document »). Un export Excel ou CSV ne convient pas.', 'Excel : un classeur .xlsx, .xlsm, .xls ou .ods. Ce sont les valeurs enregistrées qui sont lues (résultats des formules compris). Avant, le Diagnostic de classeur Excel peut le nettoyer.']);
    bloc('Ce qui est contrôlé', ['Colonnes : rapprochées par leur titre (accents, casse et ponctuation ignorés) ; vous pouvez changer chaque correspondance. Colonnes calculées, colonnes Excel sans équivalent, séries numérotées (« Participant 1 … 10 »).', 'Valeurs : comparées aux choix de la colonne ou aux valeurs de la table liée ; dates, nombres et cases à cocher convertis ou signalés.', 'Lignes (si vous choisissez une clé) : doublons, lignes déjà dans Grist et leurs écarts, lignes absentes.', 'Contrôles du réglage : règles propres à un métier (champs obligatoires, valeurs périmées, séries, couples de valeurs).']);
    bloc('Limites', ['Le contrôle des tables liées n’a de sens que si le document Grist contient ces tables remplies.', 'Le rapprochement des lignes est exact sur la clé (à la casse et aux accents près) : choisissez des colonnes fiables.', 'Les dates écrites en texte sont lues jour/mois/année.']);
    return d;
  }

  /* ---------- démarrage ---------- */
  document.addEventListener('DOMContentLoaded', () => {
    const v = $('#v'); if (v) v.textContent = racine.APP_VERSION;
    const dv = $('#dv'); if (dv) dv.textContent = String(racine.APP_DATE_VERSION || '').split('-').reverse().join('/');
    listeReglages();
    brancherDepot('#depot-grist', '#fichier-grist', chargerGrist);
    brancherDepot('#depot-excel', '#fichier-excel', chargerExcel);
    $('#table').addEventListener('change', () => { majTitres(); majBouton(); });
    $('#entete').addEventListener('change', () => { majTitres(); majBouton(); });
    $('#reglage').addEventListener('change', e => {
      const val = e.target.value;
      appliquerReglage(val ? CG.validerReglage(racine.COMPARATEUR_PROFILS[parseInt(val.slice(1), 10)]) : CG.reglageVide());
      majBouton();
    });
    $('#fichier-reglage').addEventListener('change', async e => {
      const f = e.target.files[0]; if (!f) return;
      try { appliquerReglage(CG.validerReglage(JSON.parse(await f.text()))); $('#reglage').value = ''; statut('Réglage « ' + S.reglage.nom + ' » chargé.', 'bon'); }
      catch (err) { erreur('Réglage illisible : ' + err.message); }
      e.target.value = ''; majBouton();
    });
    $('#enregistrer-reglage').addEventListener('click', enregistrerReglage);
    $('#lancer').addEventListener('click', lancer);
    racine.__comparateur = S;
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);
