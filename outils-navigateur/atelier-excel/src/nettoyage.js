// SPDX-License-Identifier: EUPL-1.2
/* Nettoyage (v0.6.0) : accents cassés, tableau resté dans une seule colonne, numéros de téléphone,
 * lignes en double et écritures différentes d’une même valeur.
 * RG-N01 à RG-N10. L’analyse ne modifie rien ; chaque correction est proposée, jamais imposée. */
(function (racine) {
  'use strict';
  const DX = racine.DX || (racine.DX = {});
  const X = () => DX.xml;
  const B = () => DX.base;
  const TYPES = 'Types de données';
  const FICHIER = 'Fichier et structure';

  // ---------- Transformations de texte ----------
  // Espace insécable qui fait partie d'un accent cassé (« Ã » + insécable = « à ») : y toucher détruit la lettre.
  const ACCENT_A_PROTEGER = /[\u00C2\u00C3\u00C5\u00CB]\u00A0|\u00E2\u20AC\u00A0|\u00E2\u201A\u00A0/g;

  /** RG-N01 : nettoie les espaces sans jamais toucher à un accent encore cassé. */
  function espaces(texte) {
    const gardes = [];
    const protege = String(texte).replace(ACCENT_A_PROTEGER, (m) => { gardes.push(m); return '\uE000' + (gardes.length - 1) + '\uE001'; });
    return DX.analyseDonnees.nettoyerTexte(protege).replace(/\uE000(\d+)\uE001/g, (m, i) => gardes[Number(i)]);
  }

  function accents(texte) { return DX.csv.reparer(String(texte)).texte; }

  /** RG-N05 : numéro français à dix chiffres, écrit « 02 38 12 34 56 ». Retourne null si la valeur n'en est pas un. */
  function telephone(valeur) {
    const s = String(valeur).trim();
    if (!/^\+?[\d\s().\-\u00A0\u202F]+$/.test(s)) return null;
    let d = s.replace(/[\s().\-\u00A0\u202F]/g, '');
    if (/^(\+|00)33/.test(d)) d = '0' + d.replace(/^(\+|00)33/, '').replace(/^0/, '');
    else if (/^[1-9]\d{8}$/.test(d)) d = '0' + d; // zéro de tête perdu quand Excel a lu un nombre
    if (!/^0[1-9]\d{8}$/.test(d)) return null;
    return d.replace(/(\d\d)(?=\d)/g, '$1 ');
  }

  /** Traduit une correction « calculée sur la valeur actuelle » en texte à écrire : les corrections se cumulent sans s'écraser. */
  function resoudre(maj, cel) {
    if (!maj) return null;
    let t;
    if (maj.type === 'accents') t = accents(cel.valeur);
    else if (maj.type === 'espaces') t = espaces(cel.valeur);
    else if (maj.type === 'telephone') t = telephone(cel.valeur);
    else if (maj.type === 'variante') t = maj.valeur;
    else return maj;
    if (t === null || t === undefined || (cel.genre === 'texte' && t === cel.valeur)) return null;
    return { type: 'texte', valeur: t };
  }

  // ---------- Contrôles ----------
  const court = (t, n) => { const s = String(t); return s.length > n ? s.slice(0, n - 1) + '…' : s; };

  function controlerAccents(ctx, f) {
    const items = []; const perdus = [];
    for (const c of f.cellules.values()) {
      if (c.genre !== 'texte' || c.formule) continue;
      const brut = String(c.valeur);
      if (brut.indexOf('\uFFFD') >= 0) perdus.push(ctx.item(c, { action: 'Des caractères sont définitivement perdus (« \uFFFD ») : retaper le mot, ou réimporter le fichier source avec le bon encodage.' }));
      const bon = accents(brut);
      if (bon !== brut) items.push(ctx.item(c, { apres: '« ' + bon + ' »', maj: { type: 'accents' }, brutAvant: undefined }));
    }
    if (items.length) ctx.ajouter({ code: 'ACCENTS-CASSES', gravite: 'important', categorie: TYPES, feuille: f.nom, titre: 'Accents cassés (« Ã© » à la place de « é »)', detail: 'Le fichier a été importé avec le mauvais encodage : les mots sont illisibles, et les recherches et les tris ne les reconnaissent plus.', cellules: items.slice(0, 20000), correction: { type: 'accents', risque: 'sur', libelle: 'Réparer les accents' } });
    if (perdus.length) ctx.ajouter({ code: 'ACCENTS-PERDUS', gravite: 'important', categorie: TYPES, feuille: f.nom, titre: 'Caractères définitivement perdus', detail: 'Ces textes contiennent le caractère de remplacement « \uFFFD » : la lettre d’origine n’est plus dans le fichier, aucun outil ne peut la retrouver.', cellules: perdus.slice(0, 2000) });
  }

  const SEPARATEURS = [[';', 'point-virgule', 2, 0.9], ['\t', 'tabulation', 2, 0.9], ['|', 'barre verticale', 2, 0.9], [',', 'virgule', 3, 0.95]];

  function champs(texte, sep) {
    const r = DX.csv.lireLignes(String(texte), sep);
    return r.lignes.length === 1 ? r.lignes[0] : null;
  }

  /** RG-N03 : tout le tableau est resté dans une seule colonne. Retourne vrai si le constat est posé. */
  function colonneUnique(ctx, f, zone) {
    if (!zone.entete || zone.colMin !== zone.colMax) return false;
    const remplies = [...f.cellules.values()].filter(B().estRemplie);
    const textes = remplies.filter((c) => c.genre === 'texte' && !c.formule);
    if (textes.length < 3 || textes.length < remplies.length * 0.95) return false;
    const entete = f.cellules.get(X().refDe(zone.enteteRow, zone.colMin));
    let trouve = null;
    for (const [sep, nom, mini, part] of SEPARATEURS) {
      const titres = champs(entete.valeur, sep);
      if (!titres || titres.length < mini) continue;
      const conformes = textes.filter((c) => { const ch = champs(c.valeur, sep); return ch && ch.length === titres.length; }).length;
      if (conformes / textes.length >= part) { trouve = { sep, nom, nb: titres.length, ecarts: textes.length - conformes }; break; }
    }
    if (!trouve) return false;
    const items = textes.map((c) => ctx.item(c, { avant: '« ' + court(c.valeur, 80) + ' »', apres: court((champs(c.valeur, trouve.sep) || [c.valeur]).join('  ▏ '), 90), maj: { type: 'colonnes', sep: trouve.sep }, brutAvant: undefined, action: 'Sélectionner la colonne, puis Données > Convertir (Texte en colonnes), séparateur ' + trouve.nom + '.' }));
    const bloque = f.fusions.length ? 'des cellules sont fusionnées' : ((f.tables && f.tables.length) ? 'la feuille contient un tableau Excel' : '');
    ctx.ajouter({ code: 'UNE-SEULE-COLONNE', gravite: 'important', categorie: FICHIER, feuille: f.nom, titre: 'Tout le tableau est dans une seule colonne', detail: 'Chaque ligne contient ' + trouve.nb + ' informations séparées par des caractères « ' + trouve.nom + ' » : impossible de trier ou de filtrer.' + (trouve.ecarts ? ' ' + trouve.ecarts + ' ligne(s) n’ont pas ce nombre d’informations : contrôlez-les.' : '') + ' Les autres contrôles de cette feuille n’ont pas de sens avant la répartition : relancez l’analyse sur le fichier corrigé.', cellules: items.slice(0, 20000), consigne: bloque ? 'Répartition non proposée car ' + bloque + ' : utiliser Données > Convertir dans Excel.' : '', correction: bloque ? null : { type: 'colonnes', risque: 'a-valider', libelle: 'Répartir en ' + trouve.nb + ' colonnes (séparateur : ' + trouve.nom + ')' } });
    return true;
  }

  const TITRE_TELEPHONE = /(^|[^a-zà-ÿ])(t[ée]l|t[ée]l[ée]phones?|portable|mobile|gsm|fax)([^a-zà-ÿ]|$)/i;

  function controlerTelephones(ctx, f, zone, colonnes) {
    for (const colonne of colonnes) {
      if (!colonne.nom || !TITRE_TELEPHONE.test(colonne.nom)) continue;
      const items = []; const douteux = [];
      for (const c of colonne.cases) {
        const cel = c.cel;
        if (!cel || cel.formule || (cel.genre !== 'texte' && cel.genre !== 'nombre') || cel.estDate || !String(cel.valeur).trim()) continue;
        const bon = telephone(cel.valeur);
        if (bon === null) douteux.push(ctx.item(cel, { action: 'Vérifier ce numéro : incomplet, étranger, ou accompagné d’un commentaire.' }));
        else if (bon !== cel.valeur) items.push(ctx.item(cel, { apres: '« ' + bon + ' »', maj: { type: 'telephone' }, brutAvant: undefined }));
      }
      const lib = 'colonne ' + X().indexVersCol(colonne.col) + ' « ' + B().tronquer(colonne.nom, 40) + ' »';
      if (items.length) ctx.ajouter({ code: 'TEL-FORMAT', gravite: 'mineur', categorie: TYPES, feuille: f.nom, colonne: colonne.col, titre: 'Numéros de téléphone écrits de façons différentes (' + lib + ')', detail: 'Écriture proposée : 02 38 12 34 56, en texte, pour garder le zéro de tête.', cellules: items, correction: { type: 'texte', risque: 'a-valider', libelle: 'Écrire les numéros sous la forme 02 38 12 34 56' } });
      if (douteux.length) ctx.ajouter({ code: 'TEL-INVALIDE', gravite: 'mineur', categorie: TYPES, feuille: f.nom, colonne: colonne.col, titre: 'Numéros de téléphone à vérifier (' + lib + ')', detail: 'Ces valeurs ne sont pas des numéros français à dix chiffres.', cellules: douteux.slice(0, 2000) });
    }
  }

  // ---------- Lignes en double ----------
  /** RG-N07 : supprimer une ligne décale les suivantes. On ne le propose que si rien ne dépend de leur position. */
  function obstacleSuppression(classeur, f, premiere, ignorees) {
    if (ignorees && ignorees.size) return 'des onglets n’ont pas été analysés, leurs formules ne sont pas connues';
    if ((f.doublonsLignes && f.doublonsLignes.length) || (f.doublonsCellules && f.doublonsCellules.length) || (f.cellulesDesordre && f.cellulesDesordre.length)) return 'le fichier a des lignes mal rangées : réparez-le d’abord puis relancez l’analyse';
    for (const c of f.cellules.values()) if (c.formule) return 'la feuille contient des formules, qu’Excel seul saura ajuster';
    const cite = (texte) => DX.formules.extraireReferences(texte).some((r) => r.feuille && r.feuille.toLowerCase() === f.nom.toLowerCase());
    for (const autre of classeur.feuilles) {
      if (autre === f) continue;
      for (const c of autre.cellules.values()) if (c.formule && c.formule.texte && cite(c.formule.texte)) return 'des formules de la feuille « ' + autre.nom + ' » lisent cette feuille';
    }
    for (const n of classeur.nomsDefinis || []) if (!/^_xlnm\./.test(n.nom) && cite(n.ref)) return 'le nom défini « ' + n.nom + ' » désigne des cellules de cette feuille';
    if ((f.fusions || []).some((m) => m.r2 >= premiere)) return 'des cellules sont fusionnées à partir de la ligne en double';
    if ([...(f.rels ? f.rels.values() : [])].some((r) => /\/(comments|threadedComment|pivotTable)$/.test(r.type))) return 'la feuille porte des commentaires ou un tableau croisé';
    if (X().premier(f.racine, 'hyperlinks')) return 'la feuille contient des liens';
    return '';
  }

  function apercuLigne(f, row, date1904) {
    const lig = f.lignes.get(row);
    return lig ? court(lig.cellules.filter(B().estRemplie).map((c) => (c.genre === 'nombre' && c.estDate) ? DX.valeurs.dateDepuisSerie(c.valeur, date1904) : String(c.valeur)).join(' · '), 70) : '';
  }

  /** Constat « lignes identiques » : contenu montré pour décider, suppression cochée ligne par ligne. */
  function ajouterDoublons(ctx, f, doubles) {
    const obstacle = obstacleSuppression(ctx.classeur, f, doubles[0].ligne, ctx.options.feuillesIgnorees);
    const cellules = doubles.map((d) => ({
      ref: 'Ligne ' + d.ligne, ligne: d.ligne, avant: apercuLigne(f, d.ligne, ctx.classeur.date1904), note: 'identique à la ligne ' + d.modele, apres: obstacle ? '' : 'ligne supprimée',
      action: 'Si c’est bien un doublon avec la ligne ' + d.modele + ' : clic droit sur le numéro de ligne > Supprimer.', maj: obstacle ? undefined : { type: 'ligne' },
    }));
    ctx.ajouter({ code: 'LIGNE-EN-DOUBLE', gravite: 'mineur', categorie: 'Données manquantes et doublons', feuille: f.nom, titre: 'Lignes entièrement identiques', detail: 'Ces lignes reproduisent exactement une ligne plus haut. Deux lignes identiques peuvent être légitimes : à vous de dire. La comparaison est stricte : nettoyez d’abord les espaces et les accents, puis relancez l’analyse, d’autres doublons peuvent apparaître.' + (obstacle ? ' Suppression non proposée : ' + obstacle + '.' : ''), cellules: cellules.slice(0, 1000), consigne: obstacle ? 'Suppression à faire dans Excel (' + obstacle + ').' : '', correction: obstacle ? null : { type: 'doublons', risque: 'a-valider', libelle: 'Supprimer les lignes en double que vous cochez', unitaire: true } });
  }

  // ---------- Corrections ----------
  function creerCellule(f, lig, row, col, s) {
    const ref = X().refDe(row, col);
    const existant = f.cellules.get(ref);
    if (existant) return existant;
    const el = X().creerElement(lig.el, 'c');
    el.setAttribute('r', ref); if (s) el.setAttribute('s', String(s));
    const suivant = X().enfants(lig.el, 'c').find((e) => ((X().analyserRef(e.getAttribute('r') || '') || {}).col || 0) > col);
    lig.el.insertBefore(el, suivant || null);
    const cel = { ref, row, col, el, s, genre: 'vide', valeur: null, brut: null, formule: null, estDate: false, ligne: lig };
    f.cellules.set(ref, cel); lig.cellules.push(cel); lig.cellules.sort((a, b) => a.col - b.col);
    return cel;
  }

  /** RG-N04 : répartit la colonne unique. Tout reste du texte (zéros de tête conservés) ; les conversions se valident ensuite. */
  function separerColonnes(ctx, constat) {
    const { journaliser, poserTexte, actualiser, marquer, feuilleNommee } = DX.correction.interne;
    const cl = ctx.classeur; const f = feuilleNommee(cl, constat.feuille);
    if (!f) return;
    const largeurs = []; let colonne = 0;
    for (const item of constat.cellules) {
      const cel = f.cellules.get(item.ref);
      if (!cel || cel.formule || cel.genre !== 'texte') continue;
      const ch = champs(cel.valeur, item.maj.sep);
      if (!ch || ch.length < 2) continue;
      colonne = cel.col;
      const lig = f.lignes.get(cel.row); lig.el.removeAttribute('spans');
      const avant = B().afficherCellule(cl, cel);
      ch.forEach((v, i) => {
        largeurs[i] = Math.max(largeurs[i] || 8, Math.min(50, v.length + 2));
        if (i === 0) {
          poserTexte(cel, v); actualiser(cl, cel);
          journaliser(ctx, constat, f, cel, avant, B().afficherCellule(cl, cel), 0);
        } else if (v !== '') {
          const nouvelle = creerCellule(f, lig, cel.row, cel.col + i, cel.s);
          poserTexte(nouvelle, v); actualiser(cl, nouvelle);
          journaliser(ctx, constat, f, nouvelle, '(vide)', B().afficherCellule(cl, nouvelle), 0);
        }
      });
    }
    if (largeurs.length) {
      const ancien = X().premier(f.racine, 'cols'); if (ancien) ancien.parentNode.removeChild(ancien);
      const cols = X().creerElement(f.racine, 'cols');
      largeurs.forEach((w, i) => {
        const c = X().creerElement(f.racine, 'col');
        c.setAttribute('min', String(colonne + i)); c.setAttribute('max', String(colonne + i)); c.setAttribute('width', String(w)); c.setAttribute('customWidth', '1');
        cols.appendChild(c);
      });
      f.racine.insertBefore(cols, f.sheetData);
      const dim = X().premier(f.racine, 'dimension');
      if (dim) {
        const cels = [...f.cellules.values()];
        dim.setAttribute('ref', X().refDe(X().minDe(cels.map((c) => c.row)), X().minDe(cels.map((c) => c.col))) + ':' + X().refDe(X().maxDe(cels.map((c) => c.row)), X().maxDe(cels.map((c) => c.col))));
      }
      marquer(cl, f.chemin);
    }
  }

  /** Nombre de valeurs de la liste triée strictement inférieures à n. */
  function avantDans(liste, n) {
    let a = 0; let b = liste.length;
    while (a < b) { const m = (a + b) >> 1; if (liste[m] < n) a = m + 1; else b = m; }
    return a;
  }

  /** Ajuste la fin d'une plage « A1:D20 » après suppression des lignes données. */
  function raccourcir(ref, supprimees) {
    const [a, b] = String(ref).split(':');
    const p = X().analyserRef(a.replace(/\$/g, '')); const q = b && X().analyserRef(b.replace(/\$/g, ''));
    if (!p || !q) return ref;
    const haut = p.row - avantDans(supprimees, p.row);
    const bas = q.row - avantDans(supprimees, q.row + 1);
    return X().refDe(haut, p.col) + ':' + X().refDe(Math.max(haut, bas), q.col);
  }

  /** RG-N08 : supprime les lignes cochées et remonte les suivantes. */
  function supprimerDoublons(ctx, constat) {
    const { contribution, marquer, feuilleNommee } = DX.correction.interne;
    const cl = ctx.classeur; const f = feuilleNommee(cl, constat.feuille);
    if (!f) return;
    const lignes = [...new Set(constat.cellules.map((i) => i.ligne))].filter((r) => f.lignes.has(r)).sort((a, b) => a - b);
    if (!lignes.length || obstacleSuppression(cl, f, lignes[0])) return;
    const aOter = new Set(lignes);
    for (const r of lignes) {
      const lig = f.lignes.get(r);
      for (const cel of lig.cellules) {
        if (!B().estRemplie(cel)) continue;
        ctx.journal.push({ feuille: f.nom, ref: cel.ref, avant: B().afficherCellule(cl, cel) + ' (ligne ' + r + ' supprimée)', apres: '(vide)', code: constat.code, type: 'doublons', effetSomme: -contribution(cl, cel), constat: constat.id });
      }
      if (lig.el.parentNode) lig.el.parentNode.removeChild(lig.el);
    }
    const restantes = [...f.lignes.values()].filter((l) => !aOter.has(l.row)).sort((a, b) => a.row - b.row);
    f.lignes = new Map(); f.cellules = new Map();
    for (const lig of restantes) {
      const n = lig.row - avantDans(lignes, lig.row);
      lig.el.setAttribute('r', String(n)); lig.row = n;
      for (const c of lig.cellules) { c.row = n; c.ref = X().refDe(n, c.col); c.el.setAttribute('r', c.ref); f.cellules.set(c.ref, c); }
      f.lignes.set(n, lig);
    }
    for (const nom of ['dimension', 'autoFilter']) {
      const el = X().premier(f.racine, nom);
      if (el) el.setAttribute('ref', raccourcir(el.getAttribute('ref'), lignes));
    }
    for (const t of f.tables || []) {
      const r = t.doc.documentElement;
      t.ref = raccourcir(t.ref, lignes); r.setAttribute('ref', t.ref);
      const filtre = X().premier(r, 'autoFilter');
      if (filtre) filtre.setAttribute('ref', raccourcir(filtre.getAttribute('ref'), lignes));
      marquer(cl, t.chemin);
    }
    for (const n of cl.nomsDefinis || []) {
      const m = /^(.*!)(\$?[A-Z]+\$?\d+:\$?[A-Z]+\$?\d+)$/.exec(n.ref);
      if (n.nom === '_xlnm._FilterDatabase' && m && n.local !== null && cl.feuilles[Number(n.local)] === f) {
        const [a, b] = raccourcir(m[2], lignes).split(':').map((x) => x.replace(/^([A-Z]+)(\d+)$/, '$$$1$$$2'));
        n.el.textContent = n.ref = m[1] + a + ':' + b; marquer(cl, cl.cheminClasseur);
      }
    }
    ctx.lignesSupprimees[f.nom] = lignes;
    marquer(cl, f.chemin);
  }

  /** Après suppression de lignes, les adresses de l'analyse « avant » sont décalées pour que la comparaison reste juste. */
  function decaler(analyse, supprimees) {
    if (!supprimees || !Object.keys(supprimees).length) return analyse;
    const constats = analyse.constats.map((c) => Object.assign({}, c, {
      cellules: c.cellules.map((i) => {
        const lignes = supprimees[i.feuille || c.feuille];
        if (!lignes) return i;
        const ligne = /^Ligne (\d+)$/.exec(i.ref);
        const p = ligne ? { row: Number(ligne[1]) } : X().analyserRef(i.ref);
        if (!p || !p.row) return i;
        if (lignes.includes(p.row)) return Object.assign({}, i, { ref: 'supprimée ' + i.ref });
        const n = p.row - avantDans(lignes, p.row);
        return Object.assign({}, i, { ref: ligne ? 'Ligne ' + n : X().refDe(n, p.col) });
      }),
    }));
    return Object.assign({}, analyse, { constats });
  }

  // ---------- Familles proposées à la personne ----------
  const FAMILLES = [
    { id: 'accents', nom: 'Accents cassés (Ã© au lieu de é)', codes: ['ACCENTS-CASSES', 'ACCENTS-PERDUS'], toujours: true },
    { id: 'espaces', nom: 'Espaces et caractères invisibles', codes: ['ESPACES-PARASITES', 'ENTETE-ESPACES'], toujours: true },
    { id: 'doublons', nom: 'Lignes en double', codes: ['LIGNE-EN-DOUBLE'], toujours: true },
    { id: 'variantes', nom: 'Même mot écrit différemment (Orléans, ORLEANS)', codes: ['VARIANTES'], toujours: true },
    { id: 'dates', nom: 'Dates', codes: ['DATE-EN-TEXTE', 'DATE-EN-TEXTE-AMBIGUE', 'NOMBRE-DANS-DATES', 'FORMAT-DATE', 'TEXTE-DANS-DATES', 'DATE-IMPROBABLE'], toujours: true },
    { id: 'nombres', nom: 'Nombres', codes: ['NOMBRE-EN-TEXTE', 'NOMBRE-EN-TEXTE-AMBIGU', 'FORMAT-NOMBRE', 'TEXTE-DANS-NOMBRES', 'NOMBRE-AVEC-UNITE'], toujours: true },
    { id: 'telephones', nom: 'Numéros de téléphone', codes: ['TEL-FORMAT', 'TEL-INVALIDE'], toujours: true },
    { id: 'colonnes', nom: 'Colonnes à séparer', codes: ['UNE-SEULE-COLONNE'] },
    { id: 'fichier', nom: 'Réparations du fichier et formules', codes: [] },
  ];
  const famille = (code) => (FAMILLES.find((f) => f.codes.includes(code)) || FAMILLES[FAMILLES.length - 1]).id;

  DX.nettoyage = { espaces, accents, telephone, resoudre, controlerAccents, colonneUnique, controlerTelephones, ajouterDoublons, obstacleSuppression, raccourcir, decaler, FAMILLES, famille, creerCellule };

  // Branchement sur le moteur de correction : les accents d'abord (les autres corrections partent du texte réparé), les suppressions de lignes en dernier.
  const C = DX.correction;
  C.ORDRE.splice(C.ORDRE.indexOf('convertir'), 0, 'accents', 'colonnes');
  C.ORDRE.splice(C.ORDRE.indexOf('dimension'), 0, 'doublons');
  C.ACTIONS.accents = C.ACTIONS.texte;
  C.ACTIONS.colonnes = separerColonnes;
  C.ACTIONS.doublons = supprimerDoublons;
})(typeof globalThis !== 'undefined' ? globalThis : this);
