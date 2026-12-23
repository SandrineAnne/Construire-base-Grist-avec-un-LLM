// SPDX-License-Identifier: EUPL-1.2
/* Écran « Découpe de gros fichiers » et choix de l'outil (page de garde à tuiles, onglets).
 * RG-01 : tout ce qui vient du classeur est inséré comme du texte ; l'original n'est jamais modifié. */
(function (racine) {
  'use strict';
  const DX = racine.DX;
  const { h, vider, tableau, telecharger, formaterTaille, entier } = DX.ui;
  const D = DX.decoupe;
  const $ = (s) => document.querySelector(s);
  const etat = { classeur: null, examen: null, occupe: false, taille: 30000, entete: 0, accepte: false, mode: 'lignes', col: 0, lecture: null, separes: new Set(), verifie: false };

  // ---------- Choix de l'outil ----------
  const OUTILS = ['accueil', 'diagnostic', 'allegement', 'csv', 'decoupe', 'validation', 'comparaison'];
  function ouvrirOutil(nom, avecFocus) {
    for (const o of OUTILS) {
      const onglet = $('#onglet-' + o); const actif = o === nom;
      onglet.setAttribute('aria-selected', actif ? 'true' : 'false'); onglet.tabIndex = actif ? 0 : -1;
      $('#outil-' + o).hidden = !actif;
      if (actif && avecFocus) onglet.focus();
    }
  }
  function brancherOnglets() {
    OUTILS.forEach((o, i) => {
      const onglet = $('#onglet-' + o);
      onglet.addEventListener('click', () => ouvrirOutil(o));
      onglet.addEventListener('keydown', (e) => {
        const pas = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
        if (pas) { e.preventDefault(); ouvrirOutil(OUTILS[(i + pas + OUTILS.length) % OUTILS.length], true); }
      });
    });
  }

  /** Zone de dépôt : choisir ou glisser un fichier. Partagée par les écrans ajoutés après le diagnostic. */
  function brancherDepot(zone, champ, charger) {
    const depot = $(zone); const entree = $(champ);
    entree.addEventListener('change', () => { charger(entree.files[0]); entree.value = ''; });
    ['dragenter', 'dragover'].forEach((ev) => depot.addEventListener(ev, (e) => { e.preventDefault(); depot.classList.add('survol'); }));
    ['dragleave', 'drop'].forEach((ev) => depot.addEventListener(ev, (e) => { e.preventDefault(); depot.classList.remove('survol'); }));
    depot.addEventListener('drop', (e) => charger(e.dataTransfer.files[0]));
  }

  // ---------- Messages ----------
  function statut(t) { $('#d-statut').textContent = t; }
  function erreur(t) { const z = $('#d-erreur'); z.hidden = !t; z.textContent = t || ''; }
  function message(e) {
    if (e && e.code && /^E-/.test(e.code)) return e.message;
    console.error('Erreur technique (journal) :', e);
    const detail = e && e.message ? ' (détail technique à transmettre au référent : ' + (e.name || 'Erreur') + ' — ' + String(e.message).slice(0, 160) + ')' : '';
    return 'La découpe n’a pas abouti : le fichier est peut-être trop gros pour ce poste, ou abîmé. Aucun fichier n’a été produit.' + detail;
  }
  const attendre = () => new Promise((r) => setTimeout(r, 30));
  function occuper(oui) {
    etat.occupe = oui;
    for (const el of document.querySelectorAll('#outil-decoupe input, #outil-decoupe select, #btn-decouper, #d-lister')) el.disabled = oui;
  }

  // ---------- Chargement ----------
  async function charger(fichier) {
    if (!fichier || etat.occupe) return;
    erreur(''); vider($('#d-reglages')); vider($('#d-resultat'));
    etat.classeur = null; etat.examen = null;
    if (!/\.(xlsx|xlsm)$/i.test(fichier.name)) { statut(''); erreur('Ce fichier n’est pas un classeur Excel récent (.xlsx ou .xlsm) : « ' + fichier.name + ' ». Ouvrez-le dans Excel et enregistrez-le au format .xlsx.'); return; }
    if (fichier.size > D.LIMITES.tailleOctets) { statut(''); erreur('Ce fichier fait ' + formaterTaille(fichier.size) + ' : au-delà de ' + Math.round(D.LIMITES.tailleOctets / 1048576) + ' Mo, cet outil ne le découpe pas.'); return; }
    occuper(true); statut('Ouverture du fichier…'); await attendre();
    try {
      etat.classeur = await D.ouvrir(new Uint8Array(await fichier.arrayBuffer()), fichier.name);
      etat.classeur.taille = fichier.size;
      const i = Math.max(0, etat.classeur.feuilles.findIndex((f) => !f.masquee));
      await examiner(i);
    } catch (e) { statut(''); erreur(message(e)); }
    // occuper(false) réactive tout : majPlan rétablit ensuite le blocage du bouton.
    occuper(false); if (etat.examen) majPlan();
  }

  async function examiner(index) {
    etat.examen = null; etat.accepte = false; etat.col = 0; etat.lecture = null; etat.separes = new Set(); etat.verifie = false; vider($('#d-resultat'));
    const nom = etat.classeur.feuilles[index].nom;
    const debut = Date.now();
    etat.examen = await D.examiner(etat.classeur, index, (t) => statut('Lecture de la feuille « ' + nom + ' » : ' + t + ' — ' + Math.round((Date.now() - debut) / 1000) + ' s'));
    etat.entete = D.detecterEntete(etat.examen);
    statut('Feuille « ' + nom + ' » lue. Vérifiez les réglages, puis lancez la découpe.');
    rendreReglages();
  }

  // ---------- Réglages ----------
  function avertissements(plan) {
    const x = etat.examen; const c = etat.classeur; const forts = []; const infos = [];
    if (x.formulesSansResultat) forts.push(entier.format(x.formulesSansResultat) + ' formule(s) n’ont aucun résultat enregistré : ces cellules seront VIDES dans les fichiers découpés. Ouvrez le fichier dans Excel, enregistrez-le, puis recommencez.');
    if (plan.totaux) forts.push('Lignes « Total » ou « Moyenne » repérées dans les données : ' + plan.totaux + '. Elles sont copiées comme des lignes ordinaires : leur chiffre ne correspondra pas au fichier qui les reçoit.');
    if (x.textesPerdus) forts.push(entier.format(x.textesPerdus) + ' texte(s) introuvable(s) dans le fichier : passez d’abord par l’onglet Diagnostic.');
    if (x.formules > x.formulesSansResultat) infos.push(entier.format(x.formules - x.formulesSansResultat) + ' formule(s) remplacée(s) par leur dernier résultat calculé (les fichiers découpés ne contiennent que des valeurs).');
    const autres = c.feuilles.filter((f, i) => i !== x.index).map((f) => '« ' + f.nom + ' »');
    if (autres.length) infos.push('Les autres onglets ne sont pas repris : ' + autres.join(', ') + '.');
    if (x.ignores.length) infos.push('Non repris : ' + x.ignores.join(', ') + '.');
    if (c.aMacros) infos.push('Les macros ne sont pas reprises (les fichiers produits sont des .xlsx).');
    if (plan.fusionsPerdues) infos.push(entier.format(plan.fusionsPerdues) + ' fusion(s) de cellules dans les données non reprise(s).');
    if (plan.lignesVides) infos.push(entier.format(plan.lignesVides) + ' ligne(s) vide(s) non recopiée(s).');
    if (x.lignesMasquees) infos.push(entier.format(x.lignesMasquees) + ' ligne(s) masquée(s) ou filtrée(s) : elles sont copiées et redeviennent visibles.');
    if (x.colonnesMasquees) infos.push('Les colonnes masquées sont copiées et restent masquées.');
    return { forts, infos };
  }

  // ---------- Modes « par valeur » et « par mois » ----------
  const parGroupe = () => etat.mode !== 'lignes';
  const lectureAJour = () => !!etat.lecture && etat.lecture.col === etat.col && etat.lecture.mode === etat.mode && etat.lecture.entete === etat.entete;
  const groupesActuels = () => D.grouper(etat.lecture, etat.separes);

  /** Le bouton « Découper » ne s'active que si tout ce qui doit être vérifié l'a été. */
  function majBouton() {
    const bouton = $('#btn-decouper'); if (!bouton) return;
    let pret = false;
    try {
      if (!parGroupe()) { const p = D.planifier(etat.examen, etat.entete, etat.taille); pret = p.nbLignes > 0 && p.nbParties <= D.LIMITES.maxParties; }
      else if (lectureAJour()) { const g = groupesActuels(); pret = etat.lecture.lignes > 0 && g.length <= D.LIMITES.maxParties && (etat.verifie || !g.some((x) => x.reunit)); }
    } catch (e) { pret = false; /* le message de saisie est déjà affiché */ }
    bouton.disabled = etat.occupe || !pret || (etat.examen.formulesSansResultat > 0 && !etat.accepte);
  }

  function planLignes(zone, plan) {
    const trop = plan.nbParties > D.LIMITES.maxParties;
    zone.appendChild(h('p', { class: 'bilan' }, !plan.nbLignes ? 'Aucune ligne de données sous les titres.' : entier.format(plan.nbLignes) + ' ligne(s) de données → ' + plan.nbParties + ' fichier(s)' + (plan.nbParties === 1 ? ' : la découpe n’est pas nécessaire avec ce réglage.' : '.')));
    if (trop) zone.appendChild(h('p', { class: 'alerte' }, 'Plus de ' + D.LIMITES.maxParties + ' fichiers : augmentez le nombre de lignes par fichier.'));
  }

  const ecrit = (brut) => '« ' + brut.replace(/^\s+|\s+$/g, (m) => '␣'.repeat(m.length)) + ' »';
  const listeEcritures = (g) => g.ecritures.slice(0, 6).map((e) => ecrit(e.brut) + ' (' + entier.format(e.n) + ')').join(', ') + (g.ecritures.length > 6 ? ', …' : '');

  /** RG-D11 : les écritures proches sont réunies d'office, mais la personne doit les avoir vues avant de découper. */
  function blocRegroupements(candidats) {
    const bloc = h('fieldset', { class: 'familles' }, h('legend', null, 'Écritures proches : est-ce la même valeur ?'),
      h('p', { class: 'meta' }, 'Cochée : un seul fichier. Décochée : un fichier par écriture. Deux valeurs différentes réunies à tort se retrouveraient dans le même fichier. Le signe ␣ marque un espace en trop.'));
    for (const g of candidats) {
      const proche = g.cle.slice(1);
      bloc.appendChild(h('label', null, h('input', { type: 'checkbox', 'data-cle': proche, checked: !etat.separes.has(proche), onchange: (e) => {
        if (e.target.checked) etat.separes.delete(proche); else etat.separes.add(proche);
        etat.verifie = false; majPlan();
        const x = [...document.querySelectorAll('#d-plan [data-cle]')].find((c) => c.dataset.cle === proche); if (x) x.focus();
      } }), h('span', null, listeEcritures(g))));
    }
    return bloc;
  }

  function planGroupes(zone) {
    if (!etat.col) { zone.appendChild(h('p', { class: 'meta' }, 'Choisissez la colonne, puis « Voir les fichiers produits ».')); return; }
    if (!lectureAJour()) { zone.appendChild(h('p', { class: 'meta' }, 'Cliquez sur « Voir les fichiers produits » pour lire la colonne.')); return; }
    const l = etat.lecture; const groupes = groupesActuels();
    zone.appendChild(h('p', { class: 'bilan' }, !l.lignes ? 'Aucune ligne de données sous les titres.' : entier.format(l.lignes) + ' ligne(s) de données → ' + entier.format(groupes.length) + ' fichier(s).'));
    if (groupes.length > D.LIMITES.maxParties) zone.appendChild(h('p', { class: 'alerte' }, 'Plus de ' + D.LIMITES.maxParties + ' fichiers : cette colonne a trop de valeurs différentes. Choisissez-en une autre.'));
    const alertes = [];
    const vide = groupes.find((g) => g.vide); const illisible = groupes.find((g) => g.illisible);
    if (vide) alertes.push(entier.format(vide.lignes) + ' ligne(s) sans valeur dans cette colonne : elles iront dans un fichier « sans valeur ».');
    if (illisible) alertes.push(entier.format(illisible.lignes) + ' ligne(s) dont la date n’est pas reconnue : elles iront dans un fichier « date illisible ».');
    if (l.sansResultat) alertes.push(entier.format(l.sansResultat) + ' ligne(s) ont dans cette colonne une formule sans résultat : ouvrez le fichier dans Excel, enregistrez-le, puis recommencez.');
    if (l.datesTexte) alertes.push(entier.format(l.datesTexte) + ' date(s) écrite(s) en texte, lues jour/mois/année' + (l.datesAmbigues ? ', dont ' + entier.format(l.datesAmbigues) + ' où jour et mois pourraient être inversés.' : '.'));
    if (alertes.length) zone.appendChild(h('div', { class: 'alerte' }, h('h3', null, '▲ Lignes à regarder'), h('ul', null, alertes.map((x) => h('li', null, x)))));
    const candidats = D.grouper(l, new Set()).filter((g) => g.reunit);
    if (candidats.length) {
      zone.appendChild(blocRegroupements(candidats));
      if (groupes.some((g) => g.reunit)) zone.appendChild(h('p', null, h('label', null, h('input', { type: 'checkbox', id: 'd-verifie', checked: etat.verifie, onchange: (e) => { etat.verifie = e.target.checked; majBouton(); } }), ' J’ai vérifié les écritures réunies')));
    }
    const noms = D.nommerGroupes(D.nomDeBase(etat.classeur.nomFichier), groupes, etat.mode);
    zone.appendChild(tableau('Fichiers qui seront produits', [
      { titre: 'Fichier', valeur: (x) => x.nom },
      { titre: 'Valeur', valeur: (x) => x.g.etiquette },
      { titre: 'Lignes', num: true, valeur: (x) => entier.format(x.g.lignes) },
      { titre: 'Écritures réunies', valeur: (x) => (x.g.reunit ? listeEcritures(x.g) : '—') },
    ], groupes.map((g, i) => ({ g, nom: noms[i] })), { taille: 25 }));
  }

  function majPlan() {
    const zone = vider($('#d-plan')); const bouton = $('#btn-decouper');
    vider($('#d-resultat'));
    let plan;
    for (const champ of [$('#d-entete'), $('#d-taille')]) if (champ) { champ.removeAttribute('aria-invalid'); champ.removeAttribute('aria-describedby'); }
    try { plan = D.planifier(etat.examen, etat.entete, parGroupe() ? 1 : etat.taille); } catch (e) {
      // Le champ en faute est désigné au lecteur d'écran et relié à son message.
      const fautif = parGroupe() || (Number.isInteger(etat.taille) && etat.taille >= 1 && etat.taille <= D.LIMITES.maxLignesParPartie) ? $('#d-entete') : $('#d-taille');
      zone.appendChild(h('p', { class: 'alerte', role: 'alert', id: 'd-saisie-erreur' }, message(e))); fautif.setAttribute('aria-invalid', 'true'); fautif.setAttribute('aria-describedby', 'd-saisie-erreur'); bouton.disabled = true; return;
    }
    const titres = etat.examen.apercu.find((l) => l.numero === etat.entete);
    zone.appendChild(h('p', { class: 'meta' }, etat.entete === 0 ? 'Aucune ligne de titres répétée.' : titres && titres.valeurs.length ? 'Titres lus en ligne ' + etat.entete + ' : ' + titres.valeurs.join(' · ') + (titres.textes > titres.valeurs.length ? ' · …' : '') : 'La ligne ' + etat.entete + ' ne contient pas de texte : vérifiez.'));
    if (parGroupe()) planGroupes(zone); else planLignes(zone, plan);
    if (plan.nbLignes > 300000) zone.appendChild(h('p', { class: 'alerte' }, 'Gros volume : comptez plusieurs minutes et fermez les autres applications. La page peut manquer de mémoire sur certains postes : dans ce cas votre fichier n’est pas abîmé, mais il faudra le découper autrement.'));
    const a = avertissements(plan);
    if (parGroupe()) {
      if (etat.entete > 1) a.forts.unshift('Les lignes au-dessus des titres sont recopiées dans chaque fichier : vérifiez qu’elles ne disent rien des autres.');
      a.forts.unshift('Chaque fichier garde toutes les colonnes : avant de l’envoyer, vérifiez qu’aucune ne parle des autres (total général, rang, part, commentaire).');
    }
    if (a.forts.length) zone.appendChild(h('div', { class: 'alerte' }, h('h3', null, '▲ À régler avant de diffuser'), h('ul', null, a.forts.map((t) => h('li', null, t)))));
    if (etat.examen.formulesSansResultat) zone.appendChild(h('p', null, h('label', null, h('input', { type: 'checkbox', id: 'd-accepte', checked: etat.accepte, onchange: (e) => { etat.accepte = e.target.checked; majBouton(); } }), ' J’accepte que ces cellules soient vides dans les fichiers produits')));
    if (a.infos.length) zone.appendChild(h('div', { class: 'proposition' }, h('h3', null, 'Ce que la découpe change'), h('ul', null, a.infos.map((t) => h('li', null, t)))));
    majBouton();
  }

  function rendreReglages() {
    const zone = vider($('#d-reglages')); const c = etat.classeur; const x = etat.examen;
    zone.appendChild(h('p', null, h('strong', null, 'Fichier : '), c.nomFichier + ' (' + formaterTaille(c.taille) + ') · ' + entier.format(x.colonneMax) + ' colonne(s)'));
    const modes = [['lignes', 'Par nombre de lignes'], ['valeur', 'Un fichier par valeur d’une colonne (client, région…)'], ['mois', 'Un fichier par mois (colonne de dates)']];
    zone.appendChild(h('fieldset', { class: 'familles' }, h('legend', null, 'Comment découper ?'), modes.map(([v, nom]) => h('label', null, h('input', { type: 'radio', name: 'd-mode', value: v, checked: etat.mode === v, onchange: () => {
      etat.mode = v; etat.separes = new Set(); etat.verifie = false; erreur('');
      rendreReglages(); document.querySelector('input[name="d-mode"][value="' + v + '"]').focus();
    } }), h('span', null, nom)))));
    const champs = h('div', { class: 'filtres' });
    const optionsColonnes = () => [h('option', { value: 0, selected: !etat.col }, 'Choisir…')].concat(D.colonnes(x, etat.entete).map((k) => h('option', { value: k.col, selected: k.col === etat.col }, k.lettre + (k.nom ? ' — ' + k.nom : ''))));
    if (c.feuilles.length > 1) {
      champs.appendChild(h('label', null, 'Onglet à découper', h('select', { id: 'd-feuille', onchange: async (e) => {
        const i = Number(e.target.value); occuper(true); erreur('');
        try { await examiner(i); $('#d-feuille').focus(); } catch (er) { statut(''); erreur(message(er)); vider($('#d-reglages')); }
        occuper(false); if (etat.examen) majPlan();
      } }, c.feuilles.map((f, i) => h('option', { value: i, selected: i === x.index }, f.nom + (f.masquee ? ' (masqué)' : ''))))));
    }
    const nombre = (id, titre, valeur, min, max, maj) => h('label', null, titre, h('input', { type: 'number', id, value: valeur, min, max, step: 1, oninput: (e) => { maj(e.target.value === '' ? NaN : Number(e.target.value)); majPlan(); } }));
    champs.appendChild(nombre('d-entete', 'Ligne des titres (0 = aucune)', etat.entete, 0, D.LIMITES.maxLignesEntete, (v) => {
      etat.entete = v; const liste = $('#d-colonne'); if (liste) { vider(liste); optionsColonnes().forEach((o) => liste.appendChild(o)); }
    }));
    if (!parGroupe()) champs.appendChild(nombre('d-taille', 'Lignes de données par fichier', etat.taille, 1, D.LIMITES.maxLignesParPartie, (v) => { etat.taille = v; }));
    else champs.appendChild(h('label', null, etat.mode === 'mois' ? 'Colonne des dates' : 'Colonne qui décide du fichier', h('select', { id: 'd-colonne', onchange: (e) => { etat.col = Number(e.target.value); etat.separes = new Set(); etat.verifie = false; erreur(''); majPlan(); } }, optionsColonnes())));
    zone.appendChild(champs);
    zone.appendChild(h('p', { class: 'meta' }, 'La ligne des titres et les lignes au-dessus sont répétées en tête de chaque fichier.'));
    if (parGroupe()) zone.appendChild(h('div', { class: 'actions' }, h('button', { type: 'button', id: 'd-lister', onclick: lister }, 'Voir les fichiers produits')));
    zone.appendChild(h('div', { id: 'd-plan' }));
    zone.appendChild(h('div', { class: 'actions' }, h('button', { type: 'button', class: 'principal', id: 'btn-decouper', onclick: lancer }, 'Découper')));
    majPlan();
  }

  async function lister() {
    if (etat.occupe || !etat.examen) return;
    if (!etat.col) { statut(''); erreur('Choisissez d’abord la colonne.'); $('#d-colonne').focus(); return; }
    erreur(''); occuper(true); await attendre();
    try {
      etat.lecture = await D.lireColonne(etat.classeur, etat.examen, { entete: etat.entete, col: etat.col, mode: etat.mode }, (t) => statut('Lecture de la colonne : ' + t));
      etat.verifie = false;
      statut('Colonne lue. Vérifiez la liste des fichiers, puis « Découper ».');
    } catch (e) { statut(''); erreur(message(e)); }
    occuper(false); majPlan(); $('#d-lister').focus();
  }

  // ---------- Découpe et contrôle ----------
  async function lancer() {
    if (etat.occupe || !etat.examen || $('#btn-decouper').disabled) return;
    erreur(''); vider($('#d-resultat')); occuper(true); await attendre();
    const debut = Date.now();
    const suivre = (t) => statut('Découpe : ' + t + ' — ' + Math.round((Date.now() - debut) / 1000) + ' s. Ne fermez pas la page.');
    try {
      suivre('démarrage');
      if (parGroupe()) {
        const groupes = groupesActuels();
        const res = await D.decouperParGroupe(etat.classeur, etat.examen, etat.lecture, groupes, suivre);
        const relu = await D.verifierGroupes(etat.classeur, etat.lecture, groupes, res.parties, suivre);
        if (relu.cellules !== res.source.cellules) throw new DX.xml.ErreurDiag('E-DECOUPE-06', 'Contrôle en échec : des cellules manquent dans les fichiers produits. Aucun fichier n’est proposé.');
        rendreResultat(res, relu);
        statut('Découpe terminée et contrôlée : ' + res.parties.length + ' fichier(s).');
        occuper(false); $('#btn-zip').focus();
        return;
      }
      const res = await D.decouper(etat.classeur, etat.examen, { entete: etat.entete, taille: etat.taille }, suivre);
      const relu = await D.verifier(res.parties, etat.entete, suivre);
      if (!D.memeEmpreinte(res.source, relu)) throw new DX.xml.ErreurDiag('E-DECOUPE-06', 'Contrôle en échec : les fichiers produits ne contiennent pas exactement les valeurs de la source (' + relu.lignes + ' lignes et ' + relu.cellules + ' cellules relues, ' + res.source.lignes + ' et ' + res.source.cellules + ' attendues). Aucun fichier n’est proposé.');
      rendreResultat(res, relu);
      statut('Découpe terminée et contrôlée : ' + res.parties.length + ' fichier(s).');
    } catch (e) { statut(''); erreur(message(e)); }
    occuper(false);
  }

  function rendreResultat(res, relu) {
    const zone = vider($('#d-resultat'));
    const xlsx = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet';
    zone.appendChild(h('p', { class: 'bilan' }, '✔ Contrôle réussi : ' + entier.format(relu.lignes) + ' lignes et ' + entier.format(relu.cellules) + ' cellules de données relues dans les fichiers produits, ' + (parGroupe() ? 'identiques à la source. Chaque ligne est dans le fichier de sa valeur, et seulement là.' : 'identiques à la source et dans le même ordre.')));
    if (etat.examen.formulesSansResultat) zone.appendChild(h('p', { class: 'alerte' }, '▲ ' + entier.format(etat.examen.formulesSansResultat) + ' cellule(s) à formule sans résultat sont vides dans ces fichiers : le contrôle ne porte pas sur elles.'));
    zone.appendChild(h('p', { class: 'meta' }, 'Le contrôle porte sur les valeurs, pas sur l’apparence : ouvrez au moins un fichier dans Excel avant de diffuser. Ces fichiers contiennent les mêmes données que l’original : mêmes règles de diffusion.'));
    const nomZip = D.nomDeBase(etat.classeur.nomFichier) + '_decoupe.zip';
    zone.appendChild(h('div', { class: 'actions' }, h('button', { type: 'button', class: 'principal', id: 'btn-zip', onclick: async () => {
      try { statut('Préparation du ZIP…'); const z = await D.assembler(res.parties); telecharger(z, nomZip, 'application/zip'); statut('Téléchargé : « ' + nomZip + ' » (' + formaterTaille(z.length) + '), dans le dossier Téléchargements. Extrayez les fichiers avant de les ouvrir.'); } catch (e) { erreur(message(e)); }
    } }, 'Télécharger les ' + res.parties.length + ' fichier(s) (ZIP)')));
    zone.appendChild(tableau('Fichiers produits', [
      { titre: 'Fichier', valeur: (p) => p.nom },
      { titre: 'Lignes de données', num: true, valeur: (p) => entier.format(p.lignes) },
      parGroupe() ? { titre: 'Valeur', valeur: (p) => p.etiquette } : { titre: 'Lignes de la source', valeur: (p) => entier.format(p.de) + ' à ' + entier.format(p.a) },
      { titre: 'Taille', num: true, valeur: (p) => formaterTaille(p.octets.length) },
      { titre: 'Seul', valeur: (p) => h('button', { type: 'button', class: 'lien', 'aria-label': 'Télécharger ' + p.nom, onclick: () => { telecharger(p.octets, p.nom, xlsx); statut('Téléchargé : « ' + p.nom + ' ».'); } }, 'Télécharger') },
    ], res.parties, { taille: 50 }));
  }

  function demarrer() {
    brancherOnglets();
    for (const tuile of document.querySelectorAll('.tuile')) tuile.addEventListener('click', () => ouvrirOutil(tuile.dataset.outil, true));
    brancherDepot('#d-depot', '#d-fichier', charger);
    // Un fichier lâché à côté d'une zone de dépôt ferait quitter l'outil : on l'ignore.
    ['dragover', 'drop'].forEach((ev) => document.addEventListener(ev, (e) => e.preventDefault()));
  }

  DX.outils = { ouvrir: ouvrirOutil, etatDecoupe: etat, brancherDepot, chargerDecoupe: charger };
  document.addEventListener('DOMContentLoaded', demarrer);
})(typeof globalThis !== 'undefined' ? globalThis : this);
