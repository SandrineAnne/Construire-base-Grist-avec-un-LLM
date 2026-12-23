// SPDX-License-Identifier: EUPL-1.2
/* Réglages d'accessibilité (texte plus grand, contraste renforcé, lecture vocale locale) et page « Accessibilité ».
   Aucune dépendance, aucun appel réseau, aucun innerHTML avec les données de configuration.
   Configuration : <script type="application/json" id="accessibilite-config">. Version du module : 1.2.0
   Sans « organisation » dans la configuration, la page ne publie AUCUNE déclaration : elle dit à qui revient de l'établir.
   La mention de conformité se calcule à partir d'un audit daté ; elle ne se déclare pas à la main. */
(function (racine) {
  'use strict';
  const MODULE = '1.2.0';
  const doc = document;
  const NIVEAUX = [1, 1.25, 1.5];
  const ROUTES = { '#accessibilite': 'reglages', '#accessibilite/declaration': 'declaration', '#accessibilite/tests': 'tests' };
  const NOMS = { reglages: 'Réglages', declaration: 'Déclaration d’accessibilité', tests: 'Page de test' };
  const ACTIONNABLES = 'button,a[href],input,select,textarea,label,summary,[role="button"],[role="tab"],[tabindex]:not([tabindex="-1"])';
  let C, etat, page, annonce, bouton, panneau, voixActive = false, titreInitial = '', retour = null, horsRoute = '';
  let dernierPointeur = '', appuiAnnonce = null, laisserPasser = 0;

  /* ---------- petits outils ---------- */
  function el(balise, attrs, ...enfants) {
    const e = doc.createElement(balise);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (v === null || v === undefined || v === false) continue;
      if (k === 'class') e.className = v;
      else if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
      else e.setAttribute(k, v === true ? '' : v);
    }
    for (const x of enfants.flat()) if (x !== null && x !== undefined && x !== false) e.append(x.nodeType ? x : doc.createTextNode(String(x)));
    return e;
  }
  const liste = (items, vide) => (items && items.length ? el('ul', null, items.map((t) => el('li', null, t))) : el('p', null, vide));
  const adresseSure = (u) => (/^(https:\/\/|tel:\+?[0-9]+$|mailto:)/i.test(String(u || '')) ? u : null);
  function lien(url, texte) {
    const u = adresseSure(url);
    if (!u) return el('span', null, texte + ' : adresse non renseignée');
    const externe = u.startsWith('https:');
    return el('a', { href: u, target: externe ? '_blank' : null, rel: externe ? 'noopener noreferrer' : null }, texte + (externe ? ' (nouvelle fenêtre)' : ''));
  }
  const annoncer = (t) => { annonce.textContent = ''; setTimeout(() => { annonce.textContent = t; }, 60); };
  const memoire = {
    lire() { try { return JSON.parse(racine.localStorage.getItem('accessibilite:' + C.appli)) || {}; } catch (e) { return {}; } },
    ecrire(v) { try { racine.localStorage.setItem('accessibilite:' + C.appli, JSON.stringify(v)); } catch (e) { /* réglage gardé pour la séance seulement */ } },
  };

  /* ---------- la mention se calcule à partir d'un audit : elle ne se déclare pas ---------- */
  function niveau() {
    const a = C.audit;
    if (!a || typeof a.taux !== 'number' || a.taux < 0 || a.taux > 100 || !a.date || !a.auditeur) return 'non';
    const age = (Date.now() - new Date(a.date).getTime()) / 31557600000;   // en années ; validité maximale : 3 ans
    if (!(age >= 0 && age < 3)) return 'non';
    return a.taux === 100 ? 'total' : a.taux >= 50 ? 'partiel' : 'non';
  }
  const MENTIONS = { non: 'Accessibilité : non conforme', partiel: 'Accessibilité : partiellement conforme', total: 'Accessibilité : totalement conforme' };

  /* ---------- réglages ---------- */
  function appliquerTaille() {
    const z = NIVEAUX[etat.taille] || 1;
    doc.querySelectorAll(C.selecteurs.zoom).forEach((e) => { e.style.zoom = z === 1 ? '' : String(z); });
    doc.querySelectorAll('[data-a11y="taille"]').forEach((b) => {
      b.querySelector('.a11y-niveau').textContent = z === 1 ? '' : ' : ' + Math.round(z * 100) + ' %';
      b.classList.toggle('actif', z !== 1);
    });
    doc.documentElement.classList.toggle('a11y-grand', z !== 1);
    doc.documentElement.dataset.a11yTaille = String(Math.round(z * 100));
  }
  function appliquerContraste() {
    doc.documentElement.classList.toggle('a11y-contraste', !!etat.contraste);
    doc.querySelectorAll('[data-a11y="contraste"]').forEach((b) => b.setAttribute('aria-pressed', String(!!etat.contraste)));
  }
  function tailleSuivante() {
    etat.taille = (etat.taille + 1) % NIVEAUX.length; memoire.ecrire(etat); appliquerTaille(); defilables();
    annoncer('Taille du texte : ' + Math.round(NIVEAUX[etat.taille] * 100) + ' %');
  }
  function basculerContraste() {
    etat.contraste = !etat.contraste; memoire.ecrire(etat); appliquerContraste();
    annoncer(etat.contraste ? 'Contraste renforcé activé' : 'Contraste renforcé désactivé');
  }
  function reinitialiser() {
    etat = { taille: 0, contraste: false }; memoire.ecrire(etat); appliquerTaille(); appliquerContraste(); arreterVoix();
    annoncer('Réglages remis à zéro');
  }

  /* ---------- lecture vocale : voix installées sur l'appareil, jamais une voix en ligne ---------- */
  const synthese = () => racine.speechSynthesis;
  function voixLocale() {
    if (!synthese() || !racine.SpeechSynthesisUtterance) return null;
    const v = synthese().getVoices().filter((x) => x.localService === true && /^fr([-_]|$)/i.test(x.lang));
    return v.find((x) => /^fr[-_]FR/i.test(x.lang)) || v[0] || null;
  }
  function attendreVoix() {
    return new Promise((ok) => {
      if (voixLocale() || !synthese()) return ok(voixLocale());
      const fini = () => { if (synthese().removeEventListener) synthese().removeEventListener('voiceschanged', fini); ok(voixLocale()); };
      if (synthese().addEventListener) synthese().addEventListener('voiceschanged', fini);
      setTimeout(fini, 1200);
    });
  }
  function dire(texte, suite) {
    const voix = voixLocale();
    if (!voixActive || !voix || !texte) return;
    if (!suite) synthese().cancel();
    for (const morceau of String(texte).replace(/\s+/g, ' ').match(/[^.!?;]{1,180}[.!?;]?|.{1,180}/g) || []) {
      const u = new racine.SpeechSynthesisUtterance(morceau.trim()); u.voice = voix; u.lang = voix.lang; synthese().speak(u);
    }
  }
  const visible = (e) => !!e && e.getClientRects().length > 0 && getComputedStyle(e).visibility !== 'hidden';
  function texteEcran() {
    const h1 = doc.querySelector('h1'), sorties = [h1 ? h1.textContent : titreInitial];
    let total = 0;
    (function lire(n) {
      if (total > 1800) return;
      if (n.nodeType === 3) { const t = n.textContent.trim(); if (t) { sorties.push(t); total += t.length; } return; }
      if (n.nodeType !== 1 || /^(SCRIPT|STYLE|TEMPLATE|SVG|INPUT|SELECT|TEXTAREA)$/i.test(n.tagName) || n.getAttribute('aria-hidden') === 'true' || !visible(n)) return;
      if (n.tagName === 'TABLE') {
        const c = n.querySelector('caption');
        sorties.push('Tableau ' + (c ? c.textContent : '') + ', ' + n.querySelectorAll('tbody tr').length + ' lignes, non lu');
        return;
      }
      n.childNodes.forEach(lire);
    })(doc.querySelector(C.selecteurs.lecture) || doc.body);
    return sorties.join('. ').replace(/\.(\s*\.)+/g, '.');
  }
  /* Le nom lu ne comprend pas les pictogrammes décoratifs. */
  function sansDecor(e) {
    const copie = e.cloneNode(true); copie.querySelectorAll('[aria-hidden="true"]').forEach((x) => x.remove()); return copie.textContent;
  }
  function nomDe(e) {
    const par = (e.getAttribute('aria-labelledby') || '').split(' ').map((i) => doc.getElementById(i)).filter(Boolean).map((x) => x.textContent).join(' ');
    const etiquette = e.labels && e.labels.length ? sansDecor(e.labels[0]) : '';
    const champ = /^(INPUT|SELECT|TEXTAREA)$/.test(e.tagName);
    const nom = e.getAttribute('aria-label') || par || etiquette || (champ ? (e.value || '') : sansDecor(e)) || e.getAttribute('title') || '';
    const type = e.getAttribute('role') === 'tab' ? 'onglet' + (e.getAttribute('aria-selected') === 'true' ? ' sélectionné' : '')
      : e.type === 'checkbox' ? 'case à cocher, ' + (e.checked ? 'cochée' : 'non cochée')
      : e.tagName === 'BUTTON' ? 'bouton' + (e.hasAttribute('aria-expanded') ? (e.getAttribute('aria-expanded') === 'true' ? ' déplié' : ' replié') : '') + (e.getAttribute('aria-pressed') === 'true' ? ' activé' : '') + (e.disabled ? ' indisponible' : '')
      : e.tagName === 'A' ? 'lien' : e.tagName === 'SELECT' ? 'liste de choix' : e.tagName === 'INPUT' ? 'champ' : '';
    return (nom.replace(/\s+/g, ' ').trim() + (type ? ', ' + type : '')).slice(0, 400);
  }
  /* Écran tactile, lecture activée : le premier appui lit, le second sur le même élément valide. */
  function appuiTactile(e) {
    if (!voixActive || dernierPointeur !== 'touch' || !e.isTrusted || Date.now() - laisserPasser < 300) return;
    const cible = e.target.closest && e.target.closest(ACTIONNABLES);
    if (!cible || cible.matches('[data-a11y="voix"], [data-a11y="voix-stop"], input[type="file"]')) return;
    if (cible === appuiAnnonce) { appuiAnnonce = null; laisserPasser = Date.now(); return; }
    e.preventDefault(); e.stopImmediatePropagation(); appuiAnnonce = cible;
    dire(nomDe(cible) + '. Appuyez de nouveau pour valider.');
  }
  function messageVoix(t) { doc.querySelectorAll('.a11y-etat-voix').forEach((x) => { x.textContent = t; x.hidden = !t; }); if (t) annoncer(t); }
  function majBoutonsVoix() {
    doc.querySelectorAll('[data-a11y="voix"]').forEach((b) => b.setAttribute('aria-pressed', String(voixActive)));
    doc.querySelectorAll('[data-a11y="voix-stop"]').forEach((b) => { b.hidden = !voixActive; });
  }
  function arreterVoix() { voixActive = false; appuiAnnonce = null; if (synthese()) synthese().cancel(); majBoutonsVoix(); messageVoix(''); }
  async function basculerVoix() {
    if (voixActive) { arreterVoix(); annoncer('Lecture vocale arrêtée'); return; }
    if (!(await attendreVoix())) { messageVoix('Lecture vocale indisponible : aucune voix française n’est installée sur cet appareil. Les voix en ligne sont écartées pour que rien ne le quitte.'); return; }
    voixActive = true; majBoutonsVoix(); messageVoix('');
    dire('Lecture vocale activée. ' + texteEcran());
  }

  /* ---------- zones à défilement atteignables au clavier ---------- */
  function defilables() {
    const zones = new Set(doc.querySelectorAll(C.selecteurs.defilement));
    doc.querySelectorAll('table').forEach((t) => {
      for (let p = t.parentElement; p && p !== doc.body; p = p.parentElement) if (/(auto|scroll)/.test(getComputedStyle(p).overflowX)) { zones.add(p); break; }
    });
    zones.forEach((z) => {
      const deborde = z.clientWidth > 0 && (z.scrollWidth > z.clientWidth + 1 || z.scrollHeight > z.clientHeight + 1);
      if (deborde && !z.hasAttribute('tabindex')) {
        const titre = z.querySelector('caption');
        z.setAttribute('tabindex', '0'); z.setAttribute('role', 'region'); z.dataset.a11yDefile = '1';
        if (!z.hasAttribute('aria-label')) z.setAttribute('aria-label', ((titre && titre.textContent.trim()) || 'Tableau') + ' (faire défiler avec les flèches)');
      } else if (!deborde && z.dataset.a11yDefile && z !== doc.activeElement) {
        z.removeAttribute('tabindex'); z.removeAttribute('role'); z.removeAttribute('aria-label'); delete z.dataset.a11yDefile;
      }
    });
  }

  /* ---------- les trois réglages ---------- */
  function boutons() {
    return [
      el('button', { type: 'button', class: 'a11y-btn', 'data-a11y': 'taille', onclick: tailleSuivante },
        el('span', { 'aria-hidden': 'true' }, 'A+ '), el('span', null, 'Texte plus grand', el('span', { class: 'a11y-niveau' }))),
      el('button', { type: 'button', class: 'a11y-btn', 'data-a11y': 'contraste', 'aria-pressed': 'false', onclick: basculerContraste },
        el('span', { 'aria-hidden': 'true' }, '◐ '), 'Contraste renforcé'),
      el('button', { type: 'button', class: 'a11y-btn', 'data-a11y': 'voix', 'aria-pressed': 'false', onclick: basculerVoix },
        el('span', { 'aria-hidden': 'true' }, '♪ '), 'Lecture vocale'),
    ];
  }

  /* ---------- en-tête : un bouton « Accessibilité » qui déplie les réglages, puis le logo ----------
     config.reglages = 'visibles' (borne, écran tactile public) : les réglages restent affichés en permanence. */
  const toujoursVisibles = () => C.reglages === 'visibles';
  const logoEnBandeau = () => !!C.logo && C.logoBandeau !== false;
  function deplier(ouvert) {
    if (toujoursVisibles()) return;
    panneau.hidden = !ouvert; bouton.setAttribute('aria-expanded', String(ouvert));
  }
  function monterEntete(header) {
    const fixes = toujoursVisibles();
    bouton = fixes ? null : el('button', { type: 'button', class: 'a11y-btn', 'data-a11y': 'menu', 'aria-expanded': 'false', 'aria-controls': 'a11y-panneau',
      onclick: () => { deplier(panneau.hidden); if (voixActive) dire(nomDe(bouton)); } }, 'Accessibilité', el('span', { 'aria-hidden': 'true' }, ' ▾'));
    const couper = fixes ? null : el('button', { type: 'button', class: 'a11y-btn actif', 'data-a11y': 'voix-stop', hidden: true,
      onclick: () => { arreterVoix(); annoncer('Lecture vocale arrêtée'); bouton.focus(); } }, 'Couper la lecture vocale');
    const logo = logoEnBandeau() ? el('img', { class: 'a11y-logo a11y-logo-bandeau', src: C.logo, alt: C.logoAlt || C.organisation || '' }) : null;
    const rubrique = (route, texte, attrs) => el('a', Object.assign({ class: 'a11y-lien', href: route, onclick: () => deplier(false) }, attrs), texte);
    panneau = el('div', { id: 'a11y-panneau', class: 'a11y-panneau', role: 'group', 'aria-label': 'Réglages d’accessibilité', hidden: !fixes }, boutons(),
      fixes ? rubrique('#accessibilite', 'Accessibilité', { 'data-a11y': 'page' })
        : [rubrique('#accessibilite/declaration', 'Déclaration d’accessibilité'), rubrique('#accessibilite/tests', 'Page de test')]);
    header.append(el('div', { class: 'a11y-coin' }, bouton, couper, logo), panneau);
    if (fixes) return;
    doc.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !panneau.hidden) { deplier(false); bouton.focus(); } }, true);
    doc.addEventListener('click', (e) => { if (!panneau.hidden && !panneau.contains(e.target) && !bouton.contains(e.target)) deplier(false); });
  }

  /* ---------- la page « Accessibilité » ---------- */
  function vueReglages() {
    return [
      el('h3', null, 'Réglages d’affichage et de lecture'),
      el('div', { class: 'a11y-reglages', role: 'group', 'aria-label': 'Réglages' }, boutons()),
      el('p', { class: 'a11y-etat-voix a11y-note', hidden: true }),
      el('dl', null,
        el('dt', null, 'Texte plus grand'), el('dd', null, 'Trois tailles, l’une après l’autre : 100 %, 125 %, 150 %. Le zoom du navigateur (touches Ctrl et +) reste disponible.'),
        el('dt', null, 'Contraste renforcé'), el('dd', null, 'Fond noir, texte blanc, liens et boutons jaunes.'),
        el('dt', null, 'Lecture vocale'), el('dd', null, 'Lit l’écran affiché, puis chaque élément atteint au clavier et chaque message. Sur écran tactile, le premier appui lit et le second valide. La touche Échap coupe la phrase en cours. Seule une voix installée sur l’appareil est utilisée. Les tableaux ne sont pas lus. Elle ne remplace pas un lecteur d’écran.')),
      el('p', null, el('button', { type: 'button', class: 'a11y-btn', onclick: reinitialiser }, 'Remettre les réglages à zéro')),
      el('p', null, 'La taille et le contraste sont retenus sur cet appareil quand le navigateur le permet. La lecture vocale est éteinte à chaque ouverture.'),
    ];
  }

  function tableau(titre, colonnes, lignes) {
    return el('div', { class: 'a11y-defile' }, el('table', null, el('caption', null, titre),
      el('thead', null, el('tr', null, colonnes.map((c) => el('th', { scope: 'col' }, c)))),
      el('tbody', null, lignes.map((l) => el('tr', null, l.map((v, i) => el(i === 0 ? 'th' : 'td', i === 0 ? { scope: 'row' } : null, v)))))));
  }

  function vueDeclaration() {
    if (!C.organisation) {
      return [
        el('h3', null, 'Déclaration à établir par l’organisation qui diffuse l’outil'),
        el('p', null, C.appli + ' est un outil libre. Aucun audit RGAA n’a été réalisé : il est donc présenté comme non conforme, même s’il a été construit pour être utilisable au clavier, avec un lecteur d’écran et en grand texte.'),
        el('p', null, 'Une administration qui le met à disposition doit publier sa propre déclaration, avec son contact et, si elle en a fait un, son audit. Elle complète pour cela le fichier « accessibilite.json » des sources, puis réassemble l’outil.'),
        el('p', null, 'Les contrôles déjà faits et leurs limites sont dans la ', el('a', { href: '#accessibilite/tests' }, 'page de test'), '.'),
      ];
    }
    const n = niveau(), c = C.contact || {}, a = C.audit, schema = C.schema || {};
    const etatTexte = { non: 'non conforme', partiel: 'partiellement conforme', total: 'totalement conforme' }[n];
    return [
      C.logo && !logoEnBandeau() ? el('img', { class: 'a11y-logo', src: C.logo, alt: C.logoAlt || C.organisation || '', width: '207' }) : null,
      el('h3', null, MENTIONS[n]),
      el('p', null, C.organisation + ' s’engage à rendre ses services numériques accessibles conformément à l’article 47 de la loi n° 2005-102 du 11 février 2005.'),
      el('p', null, 'Schéma pluriannuel de mise en accessibilité : ', schema.url ? lien(schema.url, 'consulter le schéma') : (schema.etat || 'lien non renseigné') + '.', ' Plan d’action de l’année : ', schema.planUrl ? lien(schema.planUrl, 'consulter le plan') : (schema.planEtat || 'lien non renseigné') + '.'),
      el('p', null, 'Cette déclaration d’accessibilité s’applique à ' + C.appli + ', version ' + C.version + '.'),
      el('h4', null, 'État de conformité'),
      el('p', null, C.appli + ' est ' + etatTexte + ' avec le référentiel général d’amélioration de l’accessibilité (RGAA), version 4.1.2.' + (n === 'non' && !a ? ' Aucun audit en cours de validité ne permet de mesurer le respect des critères.' : '')),
      el('h4', null, 'Résultat des tests'),
      a && a.taux !== undefined ? el('p', null, 'L’audit réalisé par ' + a.auditeur + ' le ' + a.date + ' montre que ' + a.taux + ' % des critères RGAA sont respectés.')
        : el('p', null, 'Aucun audit RGAA n’a été réalisé. Les contrôles automatiques et leurs limites sont décrits dans la ', el('a', { href: '#accessibilite/tests' }, 'page de test'), '.'),
      el('h4', null, 'Contenus non accessibles'),
      el('h5', null, 'Non-conformités'), liste(C.nonConformites, 'Faute d’audit, tous les contenus sont à considérer comme non vérifiés.'),
      el('h5', null, 'Dérogations pour charge disproportionnée'), liste(C.derogations, 'Aucune dérogation n’est invoquée.'),
      el('h5', null, 'Contenus non soumis à l’obligation d’accessibilité'), liste(C.horsChamp, 'Aucun contenu exempté n’est identifié.'),
      el('h4', null, 'Établissement de cette déclaration d’accessibilité'),
      el('p', null, 'Cette déclaration a été établie le ' + (C.dateDeclaration || '(date non renseignée)') + (C.dateMaj ? '. Elle a été mise à jour le ' + C.dateMaj : '') + '.'),
      el('h5', null, 'Technologies utilisées'), liste(C.technologies, 'Non renseigné.'),
      el('h5', null, 'Environnement de test'), liste(C.environnementTest, 'Aucun agent utilisateur ni technologie d’assistance n’a été utilisé.'),
      el('h5', null, 'Outils utilisés lors de l’évaluation'), liste(C.outilsTest, 'Aucun.'),
      el('h5', null, 'Pages ou écrans vérifiés'), liste(C.pages, 'Aucun.'),
      el('h4', null, 'Retour d’information et contact'),
      el('p', null, 'Si vous n’arrivez pas à accéder à un contenu ou à un service, contactez ' + C.organisation + ' pour être orienté vers une alternative accessible ou obtenir le contenu sous une autre forme.'),
      c.propreAlOutil ? null : el('p', { class: 'a11y-note' }, 'Il s’agit d’un contact général : aucun référent propre à cette application n’est désigné.'),
      el('ul', null,
        c.formulaire ? el('li', null, lien(c.formulaire, 'Envoyer un message par le formulaire de contact')) : null,
        c.adresse ? el('li', null, c.adresse) : null,
        c.telephone ? el('li', null, 'Téléphone : ', lien('tel:' + c.telephone.replace(/\s/g, '').replace(/^0/, '+33'), c.telephone)) : null),
      el('h4', null, 'Voies de recours'),
      el('p', null, 'À utiliser si vous avez signalé un défaut d’accessibilité qui vous empêche d’accéder à un contenu ou à un service et que vous n’avez pas obtenu de réponse satisfaisante.'),
      el('ul', null,
        el('li', null, lien('https://www.defenseurdesdroits.fr/nous-contacter-355', 'Écrire un message au Défenseur des droits')),
        el('li', null, lien('https://www.defenseurdesdroits.fr/carte-des-delegues', 'Contacter le délégué du Défenseur des droits près de chez vous')),
        el('li', null, 'Envoyer un courrier par la poste (gratuit, sans timbre) : Défenseur des droits, Libre réponse 71120, 75342 Paris CEDEX 07')),
    ];
  }

  function vueTests() {
    const t = C.tests || {};
    return [
      el('h3', null, 'Page de test : auto-évaluation'),
      el('p', { class: 'a11y-note' }, el('strong', null, 'Cette page n’est pas une déclaration d’accessibilité. '), 'Elle prépare un audit : une déclaration de conformité suppose l’examen des 106 critères sur un échantillon d’écrans, par une personne formée.'),
      el('h4', null, 'Référentiel visé'), liste(t.referentiel, 'RGAA 4.1.2.'),
      el('h4', null, 'Contrôles automatiques'),
      t.version && t.version !== C.version ? el('p', { class: 'a11y-note' }, 'Ces contrôles datent de la version ' + t.version + ' ; l’outil est en version ' + C.version + '. Ils sont à refaire.') : null,
      t.resume ? el('p', null, t.resume) : null,
      t.resultats && t.resultats.length ? tableau('Éléments en faute par écran', ['Écran', 'Grand écran', 'Écran étroit'], t.resultats.map((r) => [r.ecran, r.large, r.etroit])) : el('p', null, 'Aucun résultat enregistré pour cette version.'),
      el('h4', null, 'Les 13 thématiques du RGAA'),
      t.themes && t.themes.length ? tableau('État par thématique, à confirmer par audit', ['Thématique', 'Statut', 'Ce qui est fait', 'À vérifier lors de l’audit'], t.themes.map((x) => [x.n + '. ' + x.theme, x.statut, x.fait, x.verifier])) : el('p', null, 'Non renseigné.'),
      t.aides && t.aides.length ? el('h4', null, 'Aides proposées') : null,
      t.aides && t.aides.length ? tableau('Situation et aide proposée', ['Situation', 'Aide dans l’application'], t.aides.map((x) => [x.situation, x.aide])) : null,
      el('h4', null, 'Essai de cinq minutes par une personne'),
      el('p', null, t.essaiHumain || 'Non réalisé.'),
      el('ol', null, ['Sans souris : tout parcourir avec Tab, Entrée, Espace, flèches et Échap ; le focus doit toujours se voir.', 'Zoom du navigateur à 200 % : rien ne doit être coupé ni superposé.', 'Contraste renforcé : chaque texte, bouton et état reste visible.', 'Lecteur d’écran (NVDA) : titres, boutons, champs, messages et tableaux sont annoncés correctement.'].map((x) => el('li', null, x))),
      el('h4', null, 'Prochaines étapes'), liste(t.prochaines, 'Non renseigné.'),
    ];
  }

  /* La page masque le contenu de l'application : si le titre principal disparaît avec lui, la page en remet un. */
  function titrePrincipalVisible() {
    const main = page.parentElement;
    return [...doc.querySelectorAll('h1')].some((h) => !main.contains(h) && h.getClientRects().length > 0);
  }
  const VUES = { reglages: vueReglages, declaration: vueDeclaration, tests: vueTests };
  function afficher(vue) {
    const nav = el('nav', { class: 'a11y-rubriques', 'aria-label': 'Rubriques de la page Accessibilité' },
      Object.keys(NOMS).map((k) => el('a', { href: k === 'reglages' ? '#accessibilite' : '#accessibilite/' + k, 'aria-current': k === vue ? 'page' : null }, NOMS[k])));
    const titre = el('h2', { id: 'a11y-titre', tabindex: '-1' }, 'Accessibilité');
    page.replaceChildren(...[el('p', null, el('button', { type: 'button', class: 'a11y-btn', onclick: fermerPage }, el('span', { 'aria-hidden': 'true' }, '← '), 'Retour à ' + C.appli)),
      titrePrincipalVisible() ? null : el('h1', { class: 'a11y-appli' }, C.appli), titre, el('p', null, el('strong', null, MENTIONS[niveau()])), nav, el('div', { class: 'a11y-vue', 'data-vue': vue }, ...VUES[vue]().filter(Boolean))].filter(Boolean));
    deplier(false);
    page.hidden = false; doc.documentElement.classList.add('a11y-page-ouverte');
    doc.title = 'Accessibilité, ' + NOMS[vue].toLowerCase() + ' — ' + titreInitial;
    appliquerTaille(); appliquerContraste(); majBoutonsVoix(); defilables();
    racine.scrollTo(0, 0); titre.focus();
    if (voixActive) dire(texteEcran());
  }
  function masquer() {
    if (page.hidden) return;
    page.hidden = true; page.replaceChildren(); doc.documentElement.classList.remove('a11y-page-ouverte'); doc.title = titreInitial;
  }
  function fermerPage() {
    masquer();
    try { racine.history.pushState(null, '', racine.location.pathname + racine.location.search + horsRoute); } catch (e) { racine.location.hash = horsRoute; }
    if (retour && retour.isConnected && visible(retour)) retour.focus();
    else { const b = doc.querySelector('[data-a11y="menu"], [data-a11y="page"]'); if (b) b.focus(); }
  }
  function router() {
    const vue = ROUTES[racine.location.hash];
    if (vue) afficher(vue); else { horsRoute = racine.location.hash; masquer(); }
  }

  /* ---------- montage ---------- */
  function init(config) {
    C = Object.assign({ appli: doc.title, version: racine.APP_VERSION || '', nonConformites: [], derogations: [], horsChamp: [] }, config);
    C.selecteurs = Object.assign({ zoom: 'body > header, body > main, body > footer', lecture: 'main', defilement: '.a11y-defile' }, config.selecteurs || {});
    etat = Object.assign({ taille: 0, contraste: false }, memoire.lire());
    titreInitial = doc.title;
    if (!doc.documentElement.lang) doc.documentElement.lang = 'fr';

    let main = doc.querySelector('main');
    if (!main) { main = el('main', null); while (doc.body.firstChild) main.append(doc.body.firstChild); doc.body.append(main); }
    if (!main.id) main.id = 'contenu';
    let header = doc.querySelector('body > header');
    if (!header) { header = el('header', null); doc.body.insertBefore(header, main); }
    let footer = doc.querySelector('body > footer');
    if (!footer) { footer = el('footer', null); main.after(footer); }

    annonce = el('p', { class: 'a11y-annonce', role: 'status', 'aria-live': 'polite' });
    monterEntete(header);
    header.append(el('p', { class: 'a11y-etat-voix a11y-note', hidden: true }), annonce);
    const evitement = el('a', { class: 'a11y-evitement', href: '#' + main.id, onclick: (e) => { e.preventDefault(); main.setAttribute('tabindex', '-1'); main.focus(); } }, 'Aller au contenu');
    doc.body.insertBefore(evitement, doc.body.firstChild);
    footer.querySelectorAll('[data-a11y-mention]').forEach((x) => x.remove());
    footer.append(el('p', { 'data-a11y-mention': '' }, el('a', { href: '#accessibilite/declaration' }, el('strong', null, MENTIONS[niveau()]))));
    page = el('section', { id: 'a11y-page', 'aria-labelledby': 'a11y-titre', hidden: true });
    main.append(page);

    doc.addEventListener('pointerdown', (e) => { dernierPointeur = e.pointerType; }, true);
    doc.addEventListener('click', appuiTactile, true);
    // Un bouton de l'application dans l'en-tête (aide, menu) ramène d'abord à l'application.
    header.addEventListener('click', (e) => { if (!page.hidden && e.target.closest('button, a') && !e.target.closest('.a11y-coin, .a11y-panneau')) fermerPage(); }, true);
    doc.addEventListener('click', (e) => { const a = e.target.closest && e.target.closest('a[href^="#accessibilite"]'); if (a && page.hidden) retour = a; }, true);
    doc.addEventListener('keydown', (e) => { if (e.key === 'Escape' && voixActive && synthese()) synthese().cancel(); }, true);
    doc.addEventListener('focusin', (e) => { if (voixActive && e.target !== doc.body && e.target.id !== 'a11y-titre') dire(nomDe(e.target)); });
    let attente = 0;
    const plusTard = () => { clearTimeout(attente); attente = setTimeout(defilables, 150); };
    new MutationObserver((lots) => {
      if (voixActive) for (const m of lots) {
        const noeud = m.target.nodeType === 3 ? m.target.parentElement : m.target;
        const zone = noeud && noeud.closest('[role="status"], [role="alert"], [aria-live]');
        if (zone && !zone.classList.contains('a11y-annonce') && visible(zone)) dire(zone.textContent, true);
      }
      plusTard();
    }).observe(doc.body, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ['hidden', 'open'] });
    racine.addEventListener('resize', plusTard);
    racine.addEventListener('hashchange', router);
    racine.addEventListener('popstate', router);
    racine.addEventListener('pagehide', () => { if (synthese()) synthese().cancel(); });

    appliquerTaille(); appliquerContraste(); defilables(); router();
  }

  racine.Accessibilite = { init, niveau: () => niveau(), MODULE };
  function demarrer() {
    const bloc = doc.getElementById('accessibilite-config');
    if (bloc) init(JSON.parse(bloc.textContent));
  }
  if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', demarrer); else demarrer();
})(typeof globalThis !== 'undefined' ? globalThis : this);
