// SPDX-License-Identifier: EUPL-1.2
/* Comparer deux fichiers (v0.9.0) : cellules modifiées, lignes ajoutées et supprimées. RG-C01 à RG-C07.
 * Les lignes sont appariées par la colonne repère ou par leur contenu, jamais par leur numéro : une ligne insérée ne décale rien. */
(function (racine) {
  'use strict';
  const DX = racine.DX || (racine.DX = {});
  const X = () => DX.xml;
  const TEXTE_MAX = 32000;
  const blanc = (t) => !String(t).replace(/[\s\u200b\ufeff]+/g, '');
  const deux = (n) => String(n).padStart(2, '0');

  function heure(serie) {
    const s = Math.round((serie - Math.floor(serie)) * 86400);
    return deux(Math.floor(s / 3600) % 24) + ':' + deux(Math.floor(s / 60) % 60) + (s % 60 ? ':' + deux(s % 60) : '');
  }

  /** Une case : sa nature (k), ce qu’on affiche (t) et ce qu’on compare (c). Les formules sont comparées par leur résultat. */
  function lireCase(classeur, cel) {
    let k = 'vide'; let t = ''; let c = '';
    if (cel.genre === 'texte') { if (!blanc(cel.valeur)) { k = 'texte'; t = String(cel.valeur); c = t.normalize('NFC'); } }
    else if (cel.genre === 'nombre') {
      if (cel.estDate) {
        k = 'date';
        const fraction = cel.valeur - Math.floor(cel.valeur) > 1e-6;
        t = cel.valeur < 1 ? heure(cel.valeur) : DX.valeurs.dateDepuisSerie(cel.valeur, classeur.date1904) + (fraction ? ' ' + heure(cel.valeur) : '');
        c = t;
      } else {
        k = 'nombre';
        const n = Number(cel.valeur.toPrecision(15));
        c = String(n);
        const code = String(classeur.infosStyle(cel.s).code || '');
        t = /%/.test(code) ? String(Number((n * 100).toPrecision(12))) + ' %' : c;
      }
    } else if (cel.genre === 'booleen') { k = 'booleen'; t = cel.valeur ? 'VRAI' : 'FAUX'; c = t; }
    else if (cel.genre !== 'vide') { k = cel.genre === 'erreur' ? 'erreur' : 'autre'; t = String(cel.valeur === null ? '?' : cel.valeur); c = t; }
    else if (cel.formule && cel.el.getAttribute('t') !== 'str') { k = 'sans-resultat'; t = '=' + (cel.formule.texte || '') + ' (sans résultat enregistré)'; c = t; }
    return { k, t, c, f: !!cel.formule };
  }

  /** Une saisie ou un résultat qui compte : des formules préparées qui rendent « », 0 ou FAUX ne font pas une ligne. */
  const compte = (v) => v.k !== 'vide' && !(v.f && ((v.k === 'nombre' && v.c === '0') || (v.k === 'booleen' && v.c === 'FAUX')));

  /** Le contenu d’une feuille : colonnes nommées par leur titre (ou leur lettre sans titres) et lignes de données. */
  function tableau(classeur, feuille, entete) {
    const lignes = []; const titres = new Map(); let max = 0;
    for (const ligne of [...feuille.lignes.values()].sort((a, b) => a.row - b.row)) {
      if (ligne.row < entete) continue;
      const cases = new Map(); let donnees = false;
      for (const cel of ligne.cellules) {
        const v = lireCase(classeur, cel);
        if (v.k === 'vide') continue;
        if (cel.col > max) max = cel.col;
        if (ligne.row === entete) titres.set(cel.col, v.t.replace(/\s+/g, ' ').trim().slice(0, 60));
        else { cases.set(cel.col, v); if (compte(v)) donnees = true; }
      }
      if (ligne.row > entete && donnees) lignes.push({ numero: ligne.row, cases, masquee: ligne.masquee });
    }
    const colonnes = []; const vus = new Map();
    for (let col = 1; col <= max; col++) {
      const lettre = X().indexVersCol(col); const nom = titres.get(col) || '';
      let cle = nom ? DX.decoupe.cleProche(nom) : '@' + lettre;
      const n = (vus.get(cle) || 0) + 1; vus.set(cle, n);
      if (n > 1) cle += '#' + n;
      if (!nom && !lignes.some((l) => l.cases.has(col))) continue;
      colonnes.push({ col, cle, lettre, nom: nom ? nom + (n > 1 ? ' (' + n + 'e colonne de ce nom)' : '') : 'colonne ' + lettre });
    }
    return { colonnes, lignes };
  }

  const colonnesCommunes = (a, b) => {
    const parCle = new Map(a.colonnes.map((k) => [k.cle, k]));
    return b.colonnes.filter((k) => parCle.has(k.cle)).map((k) => ({ cle: k.cle, nom: k.nom, a: parCle.get(k.cle).col, b: k.col }));
  };

  /** RG-C02 : la forme comparée. « formes » ignore la casse, les espaces en trop et les nombres ou dates saisis en texte. */
  function normaliser(v, formes) {
    if (!v) return '';
    if (!formes) return v.k + '\u0002' + v.c;
    let s = v.c.replace(/[\s\u00a0\u202f]+/g, ' ').trim();
    if (v.k === 'texte') {
      const nombre = DX.valeurs.lireNombreTexte(s);
      if (nombre && !nombre.zeroInitial && !nombre.ambigu && !nombre.unite && Number.isFinite(nombre.valeur) && s.replace(/\D/g, '').length <= 15) return String(Number(nombre.valeur.toPrecision(15)));
      const d = /^(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})$/.exec(s);
      if (d) return deux(+d[1]) + '/' + deux(+d[2]) + '/' + d[3];
    }
    return s.toLocaleLowerCase('fr');
  }

  /** Repère proposé : un titre qui ressemble à un identifiant, rempli et sans répétition des deux côtés. */
  function proposerRepere(a, b) {
    const NOM = /(^|[^\p{L}])(id|identifiant|code|n°|numéro|numero|matricule|siret|siren|réf|ref|référence|reference|courriel|e-?mail|mail)([^\p{L}]|$)/iu;
    for (const k of colonnesCommunes(a, b)) {
      if (!NOM.test(k.nom)) continue;
      const valeurs = (t, col) => t.lignes.map((l) => (l.cases.has(col) ? normaliser(l.cases.get(col), true) : ''));
      const va = valeurs(a, k.a).filter(Boolean); const vb = valeurs(b, k.b).filter(Boolean);
      if (!va.length || !vb.length || va.length < a.lignes.length * 0.95 || vb.length < b.lignes.length * 0.95) continue;
      if (new Set(va).size !== va.length || new Set(vb).size !== vb.length) continue;
      const sb = new Set(vb);
      if (va.filter((v) => sb.has(v)).length < Math.min(va.length, vb.length) * 0.3) continue;
      return k.cle;
    }
    return '';
  }

  /** RG-C03 : lignes identiques d’abord, puis les plus ressemblantes (majorité des cases égales). */
  async function apparierParContenu(restesA, restesB, communes, formes, paires, progres) {
    const sig = (l, cote) => communes.map((k) => normaliser(l.cases.get(k[cote]), formes)).join('\u0001');
    const parSig = new Map();
    for (const l of restesB) { const s = sig(l, 'b'); if (!parSig.has(s)) parSig.set(s, []); parSig.get(s).push(l); }
    const pris = new Set(); const seulsA = [];
    for (const l of restesA) {
      const file = parSig.get(sig(l, 'a'));
      if (file && file.length) { const autre = file.shift(); pris.add(autre); paires.push([l, autre]); } else seulsA.push(l);
    }
    const libres = restesB.filter((l) => !pris.has(l));
    const valeursB = libres.map((l) => communes.map((k) => normaliser(l.cases.get(k.b), formes)));
    const index = new Map();
    valeursB.forEach((vals, j) => vals.forEach((v, i) => { if (!v) return; const cle = i + '\u0001' + v; let liste = index.get(cle); if (!liste) index.set(cle, liste = []); if (liste.length <= 60) liste.push(j); }));
    const utilises = new Array(libres.length).fill(false);
    const supprimees = [];
    for (let n = 0; n < seulsA.length; n++) {
      const l = seulsA[n];
      const vals = communes.map((k) => normaliser(l.cases.get(k.a), formes));
      const candidats = new Set();
      vals.forEach((v, i) => { if (!v) return; const liste = index.get(i + '\u0001' + v); if (liste && liste.length <= 60) for (const j of liste) if (!utilises[j]) candidats.add(j); });
      const position = Math.round(n * libres.length / Math.max(1, seulsA.length));
      for (let j = Math.max(0, position - 5); j < Math.min(libres.length, position + 6); j++) if (!utilises[j]) candidats.add(j);
      let meilleur = -1; let score = 0; let ecart = Infinity;
      for (const j of candidats) {
        let egales = 0; let remplies = 0;
        for (let i = 0; i < vals.length; i++) { if (vals[i] || valeursB[j][i]) { remplies += 1; if (vals[i] === valeursB[j][i]) egales += 1; } }
        if (egales * 2 <= remplies || (egales < 2 && remplies > 1)) continue;
        const note = egales / remplies; const d = Math.abs(libres[j].numero - l.numero);
        if (note > score || (note === score && d < ecart)) { meilleur = j; score = note; ecart = d; }
      }
      if (meilleur >= 0) { utilises[meilleur] = true; paires.push([l, libres[meilleur]]); } else supprimees.push(l);
      if (n % 2000 === 1999) { if (progres) progres('Rapprochement des lignes : ' + (n + 1) + ' sur ' + seulsA.length); await X().cede(); }
    }
    return { supprimees, ajoutees: libres.filter((l, j) => !utilises[j]) };
  }

  const couper = (t) => (t.length > TEXTE_MAX ? t.slice(0, TEXTE_MAX) + '…' : t);
  const contenu = (t, l) => couper(t.colonnes.filter((k) => l.cases.has(k.col)).map((k) => k.nom + ' : ' + l.cases.get(k.col).t).join(' ; '));
  const TYPES = { texte: 'texte', nombre: 'nombre', date: 'date', booleen: 'vrai ou faux', erreur: 'erreur' };

  const sansResultat = (t) => t.lignes.reduce((n, l) => n + [...l.cases.values()].filter((v) => v.k === 'sans-resultat').length, 0);

  /** « reglages » = { reperes: [clé, …], formes }. Rend les différences ; ne modifie rien. */
  async function comparer(a, b, reglages, progres) {
    const communes = colonnesCommunes(a, b);
    if (!communes.length) throw new (X().ErreurDiag)('E-COMP-01', 'Aucune colonne en commun : les titres ne correspondent pas. Vérifiez la ligne des titres de chaque fichier.');
    const formes = !!reglages.formes;
    const reperes = (reglages.reperes || []).map((c) => communes.find((k) => k.cle === c)).filter(Boolean);
    const paires = []; let resteA = a.lignes; let resteB = b.lignes; let doublons = 0;
    const supprimees = []; const ajoutees = [];
    if (reperes.length) {
      const cle = (l, cote) => { const p = reperes.map((k) => normaliser(l.cases.get(k[cote]), true)); return p.every((x) => !x) ? '' : p.join('\u0001'); };
      const grouper = (liste, cote) => { const m = new Map(); const sans = []; for (const l of liste) { const c = cle(l, cote); if (!c) { sans.push(l); continue; } if (!m.has(c)) m.set(c, []); m.get(c).push(l); } return { m, sans }; };
      const ga = grouper(a.lignes, 'a'); const gb = grouper(b.lignes, 'b');
      for (const [c, listeA] of ga.m) {
        const listeB = gb.m.get(c) || [];
        if (listeA.length > 1 || listeB.length > 1) doublons += 1;
        // Même repère répété : les lignes identiques d’abord, puis dans l’ordre du fichier.
        const sig = (l, cote) => communes.map((k) => normaliser(l.cases.get(k[cote]), formes)).join('\u0001');
        const libres = listeB.slice(); const restants = [];
        for (const l of listeA) { const s = sig(l, 'a'); const i = libres.findIndex((x) => sig(x, 'b') === s); if (i >= 0) paires.push([l, libres.splice(i, 1)[0]]); else restants.push(l); }
        for (const l of restants) { if (libres.length) paires.push([l, libres.shift()]); else supprimees.push(l); }
        ajoutees.push(...libres);
        gb.m.delete(c);
      }
      for (const [, listeB] of gb.m) { if (listeB.length > 1) doublons += 1; ajoutees.push(...listeB); }
      resteA = ga.sans; resteB = gb.sans;
    }
    const sansRepere = reperes.length ? resteA.length + resteB.length : 0;
    const libres = await apparierParContenu(resteA, resteB, communes, formes, paires, progres);
    supprimees.push(...libres.supprimees); ajoutees.push(...libres.ajoutees);
    paires.sort((x, y) => x[1].numero - y[1].numero);

    // RG-C04 : une colonne renommée (même place, valeurs en majorité égales) est comparée, et dite.
    let seulesA = a.colonnes.filter((k) => !communes.some((c) => c.a === k.col));
    let seulesB = b.colonnes.filter((k) => !communes.some((c) => c.b === k.col));
    const renommees = [];
    for (const ka of seulesA.slice()) {
      const kb = seulesB.find((k) => k.col === ka.col);
      if (!kb) continue;
      let egales = 0; let remplies = 0;
      for (const [x, y] of paires) { const va = normaliser(x.cases.get(ka.col), true); const vb = normaliser(y.cases.get(kb.col), true); if (va || vb) { remplies += 1; if (va === vb) egales += 1; } }
      if (remplies && egales * 2 >= remplies) { renommees.push({ cle: kb.cle, nom: kb.nom, ancien: ka.nom, a: ka.col, b: kb.col }); seulesA = seulesA.filter((k) => k !== ka); seulesB = seulesB.filter((k) => k !== kb); }
    }
    const comparees = communes.concat(renommees).sort((x, y) => x.b - y.b);

    const nomRepere = (t, l, cote) => {
      const cols = reperes.length ? reperes.map((k) => k[cote]) : comparees.map((k) => k[cote]).filter((col) => l.cases.has(col)).slice(0, 2);
      return couper(cols.map((col) => (l.cases.has(col) ? l.cases.get(col).t : '')).filter(Boolean).join(' / ')).slice(0, 120) || '(sans repère)';
    };
    const modifiees = []; let identiques = 0; let cellules = 0;
    for (const [x, y] of paires) {
      const ecarts = [];
      for (const k of comparees) {
        const va = x.cases.get(k.a); const vb = y.cases.get(k.b);
        if (normaliser(va, formes) === normaliser(vb, formes)) continue;
        const notes = [];
        if (va && vb && va.k !== vb.k) notes.push(va.t === vb.t ? 'même affichage, type différent (' + (TYPES[va.k] || va.k) + ' devenu ' + (TYPES[vb.k] || vb.k) + ')' : (TYPES[va.k] || va.k) + ' devenu ' + (TYPES[vb.k] || vb.k));
        else if (va && vb && va.k === 'texte' && va.t.replace(/\s+/g, ' ').trim().toLocaleLowerCase('fr') === vb.t.replace(/\s+/g, ' ').trim().toLocaleLowerCase('fr')) notes.push('seuls les majuscules ou les espaces changent');
        if (va && va.f && !(vb && vb.f)) notes.push('la formule a été remplacée par une valeur ou effacée');
        else if (vb && vb.f && !(va && va.f)) notes.push('la valeur a été remplacée par une formule');
        ecarts.push({ colonne: k.nom, avant: va ? va.t : '', apres: vb ? vb.t : '', note: notes.join(' ; ') });
      }
      if (ecarts.length) { modifiees.push({ a: x.numero, b: y.numero, repere: nomRepere(b, y, 'b'), cellules: ecarts }); cellules += ecarts.length; } else identiques += 1;
    }
    const tri = (x, y) => x.numero - y.numero;
    return {
      modifiees, cellules, identiques,
      ajoutees: ajoutees.sort(tri).map((l) => ({ b: l.numero, repere: nomRepere(b, l, 'b'), contenu: contenu(b, l) })),
      supprimees: supprimees.sort(tri).map((l) => ({ a: l.numero, repere: nomRepere(a, l, 'a'), contenu: contenu(a, l) })),
      colonnesAjoutees: seulesB.map((k) => k.nom), colonnesSupprimees: seulesA.map((k) => k.nom),
      renommees: renommees.map((k) => ({ ancien: k.ancien, nom: k.nom })),
      reperes: reperes.map((k) => k.nom), doublons, sansRepere,
      lignesA: a.lignes.length, lignesB: b.lignes.length, appariees: paires.length,
      masquees: a.lignes.filter((l) => l.masquee).length + b.lignes.filter((l) => l.masquee).length,
      sansResultat: sansResultat(a) + sansResultat(b),
    };
  }

  /** Les différences à plat : une entrée par cellule modifiée, par ligne ajoutée ou supprimée. */
  function aPlat(res) {
    const liste = [];
    for (const m of res.modifiees) for (const c of m.cellules) liste.push({ type: 'Modifiée', repere: m.repere, a: m.a, b: m.b, colonne: c.colonne, avant: c.avant, apres: c.apres, note: c.note });
    for (const l of res.supprimees) liste.push({ type: 'Supprimée', repere: l.repere, a: l.a, b: '', colonne: '(ligne entière)', avant: l.contenu, apres: '', note: '' });
    for (const l of res.ajoutees) liste.push({ type: 'Ajoutée', repere: l.repere, a: '', b: l.b, colonne: '(ligne entière)', avant: '', apres: l.contenu, note: '' });
    return liste;
  }

  /** RG-C06 : le rapport dans un classeur neuf, tout en texte (aucune formule possible). */
  async function rapport(res, noms) {
    const lignes = [['Changement', 'Repère', 'Ligne avant', 'Ligne après', 'Colonne', 'Avant', 'Après', 'Remarque']];
    const info = (colonne, texte) => lignes.push(['Information', '', '', '', colonne, '', '', couper(texte)]);
    info('Fichiers', 'Avant : ' + noms.a + ' — Après : ' + noms.b);
    info('Repère', res.reperes.length ? res.reperes.join(' + ') : 'aucun : lignes rapprochées par leur contenu');
    if (res.colonnesAjoutees.length) info('Colonnes ajoutées', res.colonnesAjoutees.join(', ') + ' (valeurs non comparées)');
    if (res.colonnesSupprimees.length) info('Colonnes supprimées', res.colonnesSupprimees.join(', ') + ' (valeurs non comparées)');
    if (res.renommees.length) info('Colonnes renommées', res.renommees.map((r) => r.ancien + ' devenue ' + r.nom).join(', '));
    if (res.sansResultat) info('À vérifier', res.sansResultat + ' formule(s) sans résultat enregistré : leur valeur n’a pas pu être comparée.');
    for (const d of aPlat(res)) {
      if (lignes.length >= 1048575) { lignes[lignes.length - 1] = ['Information', '', '', '', 'Rapport coupé', '', '', 'Trop de différences pour une seule feuille Excel.']; break; }
      lignes.push([d.type, d.repere, String(d.a), String(d.b), d.colonne, couper(d.avant), couper(d.apres), d.note]);
    }
    return (await DX.csv.fabriquer({ lignes, largeur: 8, titres: true }, ['texte', 'texte', 'nombre', 'nombre', 'texte', 'texte', 'texte', 'texte'], 'Différences')).octets;
  }

  DX.deuxFichiers = { tableau, colonnesCommunes, proposerRepere, comparer, aPlat, rapport };
})(typeof globalThis !== 'undefined' ? globalThis : this);
