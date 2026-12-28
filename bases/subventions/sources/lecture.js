/* Lecture des fichiers sur le poste : classeur .xlsx, .csv ou cellules collées. Aucune bibliothèque, aucun envoi.
   Les titres de colonnes attendus sont ceux que produit la plateforme demarches.adullact.org (code public de Démarches simplifiées). */
var L = (function () {
  /* Décompression « deflate » écrite ici : elle marche aussi sur les navigateurs anciens des postes. */
  var LB = [3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258], LX = [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0];
  var DB = [1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577], DX = [0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13], ORD = [16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15];
  function gonfler(src, taille) {
    var out = new Uint8Array(taille), o = 0, p = 0, b = 0, n = 0;
    function bits(k) { while (n < k) { b |= src[p++] << n; n += 8; } var v = b & ((1 << k) - 1); b >>>= k; n -= k; return v; }
    function table(l) { var c = new Uint16Array(16), f = new Uint16Array(16), s = new Uint16Array(l.length), i; for (i = 0; i < l.length; i++) c[l[i]]++; c[0] = 0; for (i = 1; i < 16; i++) f[i] = f[i - 1] + c[i - 1]; for (i = 0; i < l.length; i++) if (l[i]) s[f[l[i]]++] = i; return { c: c, s: s }; }
    function sym(t) { var code = 0, prem = 0, idx = 0; for (var l = 1; l < 16; l++) { code |= bits(1); var k = t.c[l]; if (code - k < prem) return t.s[idx + code - prem]; idx += k; prem = (prem + k) << 1; code <<= 1; } throw new Error('fichier abîmé'); }
    var fin, i;
    do {
      fin = bits(1); var type = bits(2), tl, td;
      if (type === 0) { b = 0; n = 0; var q = src[p] | src[p + 1] << 8; p += 4; out.set(src.subarray(p, p + q), o); o += q; p += q; continue; }
      if (type === 1) { var x = []; for (i = 0; i < 288; i++) x.push(i < 144 ? 8 : i < 256 ? 9 : i < 280 ? 7 : 8); tl = table(x); x = []; for (i = 0; i < 30; i++) x.push(5); td = table(x); }
      else { var nl = bits(5) + 257, nd = bits(5) + 1, nc = bits(4) + 4, cl = []; for (i = 0; i < 19; i++) cl.push(0); for (i = 0; i < nc; i++) cl[ORD[i]] = bits(3); var tc = table(cl), ls = []; while (ls.length < nl + nd) { var s = sym(tc), r = 1, v = s; if (s === 16) { v = ls[ls.length - 1]; r = 3 + bits(2); } else if (s === 17) { v = 0; r = 3 + bits(3); } else if (s === 18) { v = 0; r = 11 + bits(7); } while (r--) ls.push(v); } tl = table(ls.slice(0, nl)); td = table(ls.slice(nl)); }
      for (;;) { var c = sym(tl); if (c < 256) out[o++] = c; else if (c === 256) break; else { c -= 257; var len = LB[c] + bits(LX[c]), dd = sym(td), dist = DB[dd] + bits(DX[dd]); while (len--) { out[o] = out[o - dist]; o++; } } }
    } while (!fin);
    return out;
  }
  function ouvrirZip(tampon, quoi) {
    var u8 = new Uint8Array(tampon), dv = new DataView(tampon), dec = new TextDecoder(), p = u8.length - 22, F = {};
    while (p >= 0 && dv.getUint32(p, true) !== 0x06054b50) p--;
    if (p < 0) throw new Error('ce fichier n’est pas un ' + quoi + ' lisible');
    var n = dv.getUint16(p + 10, true), o = dv.getUint32(p + 16, true);
    for (var i = 0; i < n && dv.getUint32(o, true) === 0x02014b50; i++) { var nl = dv.getUint16(o + 28, true); F[dec.decode(u8.subarray(o + 46, o + 46 + nl))] = { m: dv.getUint16(o + 10, true), t: dv.getUint32(o + 20, true), g: dv.getUint32(o + 24, true), pos: dv.getUint32(o + 42, true) }; o += 46 + nl + dv.getUint16(o + 30, true) + dv.getUint16(o + 32, true); }
    function xml(nom) { var f = F[nom]; if (!f) return null; var d = f.pos + 30 + dv.getUint16(f.pos + 26, true) + dv.getUint16(f.pos + 28, true), z = u8.subarray(d, d + f.t); return new DOMParser().parseFromString(dec.decode(f.m ? gonfler(z, f.g) : z), 'application/xml'); }
    function els(doc, nom) { return doc ? Array.prototype.slice.call(doc.getElementsByTagNameNS('*', nom)) : []; }
    return { F: F, xml: xml, els: els };
  }
  /** Document Word : lignes de tableau (texte de chaque cellule) et texte complet. */
  function lireDocx(tampon) {
    var z = ouvrirZip(tampon, 'document Word'), doc = z.xml('word/document.xml'); if (!doc) throw new Error('ce fichier n’est pas un document Word (.docx)');
    var tx = function (n) { return z.els(n, 'p').map(function (p) { return z.els(p, 't').map(function (t) { return t.textContent; }).join(''); }).join(' ').replace(/\s+/g, ' ').trim(); };
    return { lignes: z.els(doc, 'tr').map(function (l) { return z.els(l, 'tc').map(tx); }), texte: tx(doc) };
  }
  function lireXlsx(tampon) {
    var z = ouvrirZip(tampon, 'classeur'), F = z.F, xml = z.xml, els = z.els;
    var cl = xml('xl/workbook.xml'); if (!cl) throw new Error(F['content.xml'] ? 'le format .ods ne se lit pas ici : demander l’export en .xlsx ou en .csv' : 'ce fichier n’est pas un classeur Excel (.xlsx)');
    var liens = {}; els(xml('xl/_rels/workbook.xml.rels'), 'Relationship').forEach(function (r) { liens[r.getAttribute('Id')] = r.getAttribute('Target'); });
    var ch = els(xml('xl/sharedStrings.xml'), 'si').map(function (s) { return els(s, 't').filter(function (t) { return t.parentNode.localName !== 'rPh'; }).map(function (t) { return t.textContent; }).join(''); });
    var st = xml('xl/styles.xml'), fm = {}; els(st, 'numFmt').forEach(function (f) { fm[f.getAttribute('numFmtId')] = f.getAttribute('formatCode') || ''; });
    var xf = els(st, 'cellXfs')[0], dates = xf ? els(xf, 'xf').map(function (x) { var id = +x.getAttribute('numFmtId'); return (id >= 14 && id <= 22) || (id >= 45 && id <= 47) || (!!fm[id] && /[dmy]/i.test(fm[id].replace(/"[^"]*"|\[[^\]]*\]|\\./g, ''))); }) : [];
    return els(cl, 'sheet').map(function (s) {
      var c = liens[s.getAttribute('r:id')] || '', doc = xml(c.charAt(0) === '/' ? c.slice(1) : 'xl/' + c), G = [];
      els(doc, 'row').forEach(function (row, i) {
        var R0 = [], col = -1;
        els(row, 'c').forEach(function (c) {
          var ref = /^([A-Z]+)/.exec(c.getAttribute('r') || ''); if (ref) { col = 0; for (var k = 0; k < ref[1].length; k++) col = col * 26 + ref[1].charCodeAt(k) - 64; col--; } else col++;
          var t = c.getAttribute('t'), v = els(c, 'v')[0], x = v ? v.textContent : null, val = null;
          if (t === 'inlineStr') val = els(c, 't').map(function (y) { return y.textContent; }).join('');
          else if (x == null || x === '' || t === 'e') val = null; else if (t === 's') val = ch[+x]; else if (t === 'str') val = x; else if (t === 'b') val = x === '1' ? 'Oui' : 'Non';
          else { val = +x; if (dates[+c.getAttribute('s')]) val = new Date(Math.round((val - 25569) * 86400000)); }
          R0[col] = typeof val === 'string' && !val.trim() ? null : val;
        });
        G[(+row.getAttribute('r') || i + 1) - 1] = R0;
      });
      for (var i = 0; i < G.length; i++) G[i] = G[i] || [];
      return { nom: s.getAttribute('name') || '', lignes: G };
    }).filter(function (f) { return f.lignes.some(function (l) { return l.length; }); });
  }
  function lireCsv(t) {
    t = t.replace(/^\ufeff/, ''); var tete = t.slice(0, 4000).split('\n')[0], d = [';', '\t', ','].sort(function (a, b) { return tete.split(b).length - tete.split(a).length; })[0];
    var G = [], l = [], c = '', q = false;
    for (var i = 0; i < t.length; i++) { var k = t[i]; if (q) { if (k === '"') { if (t[i + 1] === '"') { c += '"'; i++; } else q = false; } else c += k; } else if (k === '"' && c === '') q = true; else if (k === d) { l.push(c); c = ''; } else if (k === '\n') { l.push(c); G.push(l); l = []; c = ''; } else if (k !== '\r') c += k; }
    if (c !== '' || l.length) { l.push(c); G.push(l); }
    return G.map(function (l) { return l.map(function (x) { return x.trim() === '' ? null : x; }); }).filter(function (l) { return l.some(function (x) { return x != null; }); });
  }
  function lire(tampon, nom) {
    var u = new Uint8Array(tampon.slice(0, 4));
    if (u[0] === 0x50 && u[1] === 0x4b) return lireXlsx(tampon);
    if (u[0] === 0xd0) throw new Error('l’ancien format .xls ne se lit pas ici : demander l’export en .xlsx ou en .csv');
    var t; try { t = new TextDecoder('utf-8', { fatal: true }).decode(tampon); } catch (e) { t = new TextDecoder('windows-1252').decode(tampon); }
    return [{ nom: nom, lignes: lireCsv(t) }];
  }
  function versNombre(v) { if (typeof v === 'number') return v; if (v == null || v instanceof Date) return null; var m = String(v).replace(/[\s\u00a0\u202f€]/g, '').replace(/^(-?\d{1,3})(?:\.(\d{3}))+(?=,|$)/, function (x) { return x.replace(/\./g, ''); }).replace(',', '.').match(/-?\d+(\.\d+)?/); return m ? +m[0] : null; }
  var MO = ['janv', 'fevr', 'mars', 'avri', 'mai', 'juin', 'juil', 'aout', 'sept', 'octo', 'nove', 'dece'];
  function versDate(v) {
    if (v == null) return null; if (v instanceof Date) return Math.floor(v / 86400000) * 86400; if (typeof v === 'number') return v > 20000 && v < 80000 ? Math.floor(v - 25569) * 86400 : null;
    var t = String(v).trim(), m; if ((m = /^(\d{4})-(\d\d)-(\d\d)/.exec(t))) return Date.UTC(+m[1], m[2] - 1, +m[3]) / 1000; if ((m = /^(\d{1,2})[\/.\-](\d{1,2})[\/.\-](\d{4})/.exec(t))) return Date.UTC(+m[3], m[2] - 1, +m[1]) / 1000;
    if ((m = /^(\d{1,2})(?:er)?\s+(\S+)\s+(\d{4})/.exec(t))) { var i = MO.map(function (x) { return R.sa(m[2]).indexOf(x) === 0; }).indexOf(true); if (i >= 0) return Date.UTC(+m[3], i, +m[1]) / 1000; } return null;
  }

  /* Champs de la base et titres de colonnes qui y mènent. « = » : titre exact ; sinon le titre commence par ou contient ces mots. */
  var CHAMPS = [
    ['Num_depot', 'N° de dépôt', 't', ['=id', '=dossierid', '=nadullact', '=numerodedossier', '=numerodudossier']],
    ['Num_logiciel', 'N° du logiciel', 't', ['=nlogiciel', '=numerologiciel', '=dossier', '=ndossier', '=referencedossier']],
    ['Exercice', 'Exercice', 'n', ['=exercice', '=annee']],
    ['nomAide', 'Aide', 't', ['=aide', '=dispositif']],
    ['nom', 'Nom de la structure', 't', ['=structure', '=beneficiaire', '=entrepriseraisonsociale', '=associationtitre', '=denomination', '=club', 'nomdelassociation']],
    ['siret', 'SIRET', 't', ['=etablissementsiret', '=siret']],
    ['commune', 'Commune', 't', ['=etablissementlocalite', '=commune']],
    ['canton', 'Canton', 't', ['=canton', 'cantondelassociation']],
    ['Date_depot', 'Déposé le', 'd', ['=deposele', '=datededepot']],
    ['Etat_depot', 'État sur la plateforme', 't', ['=etatdudossier']],
    ['Discipline', 'Discipline', 't', ['=discipline', '=disciplines', 'nomdeladisciplinesportive', 'disciplinesportive']],
    ['Niveau', 'Niveau ou type', 't', ['=niveau', 'niveaudecompetition', 'niveaudepratique', 'typedemanifestation', 'niveaudelamanifestation', 'typedefederation']],
    ['Objet', 'Description', 't', ['=description', 'descriptionpourlannexe', 'descriptiondumateriel', 'intituledelamanifestation', 'intituleduprojet', 'nomduprojet', 'titreduprojet', 'nomdelamanifestation', 'intituledelaction', '=intitule', 'descriptiondelademande']],
    ['Budget', 'Budget', 'n', ['=budget', 'montantdubudget', 'budgetprevisionneldela', 'budgetprevisionneltotal', 'budgettotal', 'montanttotalduprojet', 'couttotal']],
    ['Demande', 'Montant sollicité', 'n', ['=montantsollicite', '=devistotal', 'montantdelasubvention', 'montantdelademande', 'montantdemande', 'montantdelacquisition', 'subventionsollicitee', 'montantsollicite']],
    ['Vote', 'Montant voté', 'n', ['=montantvote', '=decision']],
    ['Licencies', 'Licenciés', 'n', ['=licencies', 'nombredelicenciespour', '=nombredelicencies']],
    ['Licencies_handicap', 'Licenciés en situation de handicap', 'n', ['licenciesensituationdehandicap', 'nombredelicenciesensituation', 'licencieshandi']],
    ['Arbitres', 'Arbitres officiels', 'n', ['=arbitres', 'nombredarbitres']],
    ['Clubs', 'Clubs affiliés', 'n', ['nombredeclubs', 'nombredassociationsaffiliees']],
    ['Federation', 'Fédération', 't', ['federationdaffiliation', 'aquelreseau']],
    ['rapport', 'Rapport', 't', ['=rapport']],
    ['Montant_logiciel', 'Montant dans le logiciel', 'n', ['=montantlogiciel', '=montantpropose', '=montant']]
  ];
  var PERSO = /mail|courriel|telephone|prenom|nomduresponsable|nomdelenfant|naissance|qualite|instructeur|franceconnect|mandataire|civilite|rib|iban|adresse|enfant|depotpouruntiers|representant|jeconsens|jaipris|jecertifie|numerovoie|typevoie|nomvoie/, SEULS = /^(nom|mail|email|prenom|age|sexe|fonction|profession|contact|signataire)$/;
  /* Une somme déjà accordée ou demandée ailleurs n'est pas la somme demandée ici. */
  var AILLEURS = /accorde|attribue|obtenu|precedent|anterieur|versee/, ETATS = /construction|instruction|accept|refus|sanssuite|brouillon/;
  var FICHIER = /\.(pdf|docx?|xlsx?|odt|ods|csv|jpe?g|png|heic|tiff?|zip|rar|7z|msg|eml|pptx?|txt)\s*(,|;|$)/i, COURRIEL = /[^\s@,;:<>()]+@[^\s@,;:<>()]+\.[a-z]{2,}/gi, TEL = /(?:\+33|\b0)\s?[1-9](?:[\s.\-]?\d{2}){4}\b/g, CIVIL = /(^|[^A-Za-zÀ-ÿ])(M\.|Mr\.?|Mme|Mlle|Monsieur|Madame|Mademoiselle)\s+[A-ZÀ-Ý][A-Za-zÀ-ÿ'’\-]+(?:\s+[A-ZÀ-Ý][A-Za-zÀ-ÿ'’\-]+)?/g, IBAN = /\bFR\d{2}(?:\s?[0-9A-Z]{4}){5}\s?[0-9A-Z]{3}\b/g;
  var TECH = /^(etablissement|entreprise|association)(siege|naf|libelle|numero|type|nom|complement|code|siren|capital|forme|siret|date|etat|rna|objet|prenom|enseigne)|^(aarchiver|dernieremiseajour|passeeninstruction|traitele|motivation|groupeinstructeur|formejuridique|etablissement$)/;
  /** Destination proposée pour chaque colonne : un champ, 'complement', 'perso' (écartée) ou 'technique' (écartée). */
  function correspondance(titres) {
    var pris = {}, K = titres.map(function (t) { return R.cle(t); }), out = K.map(function () { return null; });
    [true, false].forEach(function (exact) {
      CHAMPS.forEach(function (c) {
        if (pris[c[0]]) return;
        for (var s = 0; s < c[3].length; s++) { var x = c[3][s], e = x[0] === '='; if (e !== exact) continue; if (e) x = x.slice(1); for (var i = 0; i < K.length; i++) if (!out[i] && K[i] && (e ? K[i] === x : K[i].indexOf(x) >= 0) && !((c[0] === 'Demande' || c[0] === 'Budget') && AILLEURS.test(K[i]))) { out[i] = c[0]; pris[c[0]] = 1; return; } }
      });
    });
    return out.map(function (x, i) { return x || (!K[i] ? 'technique' : TECH.test(K[i]) ? 'technique' : PERSO.test(K[i]) || SEULS.test(K[i]) ? 'perso' : 'complement'); });
  }
  /** Trouve la feuille et la ligne de titres ; joint la feuille « Etablissements » d'un export .xlsx (SIRET, commune). */
  function preparer(feuilles) {
    var f = feuilles.filter(function (x) { return R.cle(x.nom) === 'dossiers'; })[0] || feuilles[0], h = 0, best = -1;
    for (var i = 0; i < Math.min(12, f.lignes.length); i++) { var n = correspondance(f.lignes[i].map(function (x) { return x instanceof Date || typeof x === 'number' ? '' : x || ''; })).filter(function (x) { return ['complement', 'perso', 'technique'].indexOf(x) < 0; }).length; if (n > best) { best = n; h = i; } }
    var titres = [], src = f.lignes[h] || []; for (var j = 0; j < src.length; j++) titres.push(src[j] == null ? '' : String(src[j]).trim());
    var lignes = f.lignes.slice(h + 1).filter(function (l) { return l.some(function (x) { return x != null; }); });
    var e = feuilles.filter(function (x) { return R.cle(x.nom) === 'etablissements'; })[0];
    if (e && R.cle(titres.join()).indexOf('etablissementsiret') < 0) {
      var t = (e.lignes[0] || []).map(R.cle), iD = t.indexOf('dossierid'), iS = t.indexOf('etablissementsiret'), iL = t.indexOf('etablissementlocalite'), iC = t.indexOf('champ'), id = titres.map(R.cle).indexOf('id'), M = {};
      if (iD >= 0 && iS >= 0 && id >= 0) { e.lignes.slice(1).forEach(function (l) { var k = String(l[iD]); if (!M[k] || !l[iC]) M[k] = l; }); titres.push('Établissement SIRET', 'Établissement localité'); lignes = lignes.map(function (l) { var m = M[String(l[id])] || [], r = []; for (var i = 0; i < titres.length - 2; i++) r.push(l[i] == null ? null : l[i]); r.push(m[iS] || null, m[iL] || null); return r; }); }
    }
    var blocs = joindreBlocs(feuilles, titres, lignes); titres = titres.concat(blocs.titres); lignes = blocs.lignes;
    return { titres: titres, lignes: lignes, dest: parContenu(titres, lignes, correspondance(titres), blocs), reconnus: best };
  }
  var nbFichiers = function (v) { return String(v).split(/,\s+/).filter(function (x) { return FICHIER.test(x); }).length || 1; };
  function part(V, f) { return V.length ? V.filter(f).length / V.length : 0; }
  var estFichier = function (v) { return typeof v === 'string' && FICHIER.test(v); }, estPerso = function (v) { v = String(v); COURRIEL.lastIndex = TEL.lastIndex = 0; return v.length < 60 && (COURRIEL.test(v) || TEL.test(v)); };
  /** Un export .xlsx range chaque bloc répétable dans une feuille « (numéro) Nom » : une ligne par réponse. On les rattache au dossier, sans les colonnes de personnes. */
  function joindreBlocs(feuilles, titres, lignes) {
    var id = titres.map(R.cle).indexOf('id'), T = [], N = [], M = []; if (id < 0) return { titres: T, notes: N, lignes: lignes };
    feuilles.forEach(function (f) {
      var m = /^\((\d+)\)\s*(.+)$/.exec(f.nom), t = f.lignes[0] || []; if (!m || R.cle(t[0]) !== 'dossierid' || R.cle(t[1]) !== 'ligne') return;
      var K = t.map(function (x) { return R.cle(x); }), G = {}, note = /annotation|note|commentaire/.test(R.cle(m[2])), garde = K.map(function (k, i) { var V = f.lignes.slice(1).map(function (l) { return l[i]; }).filter(function (v) { return v != null; }); return i > 1 && V.length > 0 && !PERSO.test(k) && !SEULS.test(k) && part(V, estPerso) < 0.3 ? (part(V, estFichier) > 0.6 ? 2 : 1) : 0; });
      f.lignes.slice(1).forEach(function (l) { var r = []; K.forEach(function (k, i) { if (garde[i] && l[i] != null) r.push((garde.filter(Boolean).length > 1 ? t[i] + ' ' : '') + (garde[i] === 2 ? nbFichiers(l[i]) + (nbFichiers(l[i]) > 1 ? ' fichiers' : ' fichier') : texte(l[i]))); }); if (r.length) (G[l[0]] = G[l[0]] || []).push(r.join(', ')); });
      if (Object.keys(G).length) { T.push(m[2]); N.push(note); M.push(G); }
    });
    return { titres: T, notes: N, lignes: M.length ? lignes.map(function (l) { var r = []; for (var i = 0; i < titres.length; i++) r.push(l[i] == null ? null : l[i]); M.forEach(function (G) { r.push(G[l[id]] ? G[l[id]].join(' ; ') : null); }); return r; }) : lignes };
  }
  /** Le titre ne suffit pas : le contenu départage. Fichiers joints, coordonnées, état du dossier, colonnes vides. */
  function parContenu(titres, lignes, dest, blocs) {
    var K = titres.map(function (t) { return R.cle(t); }), n0 = titres.length - blocs.titres.length, V = titres.map(function (t, i) { return lignes.map(function (l) { return l[i]; }).filter(function (v) { return v != null && v !== ''; }); });
    dest = dest.map(function (d, i) {
      if (i >= n0) return blocs.notes[i - n0] ? 'technique' : 'complement';
      if (V[i].length && part(V[i], estFichier) > 0.6) return 'piece';
      if (!V[i].length && (d === 'complement' || d === 'perso')) return 'technique';
      return (d === 'complement' || d === 'technique') && part(V[i], estPerso) > 0.3 ? 'perso' : d;
    });
    K.forEach(function (k, i) { if (k !== 'etatdudossier' || !V[i].length) return; dest[i] = part(V[i], function (v) { return ETATS.test(R.cle(v)); }) > 0.5 && dest.indexOf('Etat_depot') !== i && dest.slice(0, i).indexOf('Etat_depot') < 0 ? 'Etat_depot' : 'complement'; });
    return dest;
  }
  /** Titres et destinations, sans aucune valeur : de quoi signaler une colonne mal reconnue sans transmettre de données. */
  function titresSeuls(prep, dest) { return prep.titres.map(function (t, i) { var n = prep.lignes.filter(function (l) { return l[i] != null; }).length; return t + ' → ' + ((CHAMPS.filter(function (c) { return c[0] === dest[i]; })[0] || [])[1] || { complement: 'autres réponses', perso: 'laissée de côté', technique: 'non reprise', piece: 'pièce jointe' }[dest[i]]) + ' (' + (n ? n === prep.lignes.length ? 'toujours remplie' : 'parfois vide' : 'toujours vide') + ')'; }).join('\n'); }
  /** Texte repris : dates à la française, cases cochées en clair, coordonnées glissées dans une réponse libre retirées. */
  function texte(v) { if (v == null) return ''; if (v instanceof Date) return R.dateCourte(versDate(v)); v = String(v).trim(); if (v === 'on') return 'Oui'; if (v === 'off') return 'Non'; if (/^\d{4}-\d\d-\d\d$/.test(v)) return R.dateCourte(versDate(v)); return v.replace(COURRIEL, '[courriel retiré]').replace(IBAN, '[IBAN retiré]').replace(TEL, '[téléphone retiré]').replace(CIVIL, '$1$2 [nom retiré]'); }
  /** Le déposant se nomme parfois dans une réponse libre : on retire « prénom nom » et « nom prénom » de ce dossier, sans toucher au nom du club. */
  function sansNoms(t, P) { P.forEach(function (r) { t = t.replace(r, '[nom retiré]'); }); return t; }
  function noms(cle, dest, l) {
    var prop = function (v) { return String(v || '').trim().replace(/[^A-Za-zÀ-ÿ'’\- ]/g, '').split(/\s+/).filter(function (x) { return x.length > 1; }); }, N = [], F = [], P = [];
    cle.forEach(function (k, i) { if (dest[i] !== 'perso' || typeof l[i] !== 'string' || l[i].length > 60) return; if (/prenom/.test(k) && /nom/.test(k.replace('prenom', ''))) { var m = prop(l[i]); if (m.length > 1) P.push(m); } else if (/^prenom/.test(k)) F.push(prop(l[i])); else if (/^nom/.test(k)) N.push(prop(l[i])); });
    N.forEach(function (n, i) { if (n.length && F[i] && F[i].length) P.push(F[i].concat(n)); });
    return P.reduce(function (T, m) { [m, m.slice(-1).concat(m.slice(0, -1)), m.slice(1).concat(m.slice(0, 1))].forEach(function (x) { T.push(new RegExp('(?:(?:M\\.|Mme|Mr|Monsieur|Madame)\\s+)?' + x.map(function (w) { return w.replace(/[\-'’]/g, "[\\-'’ ]"); }).join('[\\s\\-]+') + '(?![A-Za-zÀ-ÿ])', 'gi')); }); return T; }, []);
  }
  /** Lignes du fichier traduites en champs de la base ; prot : dossiers de mineurs, on ne garde que la structure. */
  function traduire(prep, dest, prot) {
    var T = {}; CHAMPS.forEach(function (c) { T[c[0]] = c[2]; });
    var GARDE = ['Num_depot', 'Num_logiciel', 'Exercice', 'nomAide', 'nom', 'siret', 'commune', 'canton', 'Date_depot', 'Etat_depot', 'Vote', 'Demande', 'rapport', 'Montant_logiciel', 'Objet'];
    var cle = prep.titres.map(function (t) { return R.cle(t); }), iI = cle.indexOf('passeeninstructionle'), iT = cle.indexOf('traitele');
    return prep.lignes.map(function (l) {
      var o = {}, comp = [], pcs = [], qui = noms(cle, dest, l);
      dest.forEach(function (d, i) {
        var v = l[i]; if (d === 'piece') { if (!prot) pcs.push(prep.titres[i] + ' : ' + (v == null ? 'aucun fichier' : nbFichiers(v) + (nbFichiers(v) > 1 ? ' fichiers' : ' fichier'))); return; }
        if (v == null || d === 'perso' || d === 'technique') return;
        if (d === 'complement') { if (!prot) comp.push(prep.titres[i] + ' : ' + sansNoms(texte(v), qui)); return; }
        if (prot && GARDE.indexOf(d) < 0) return;
        var x = T[d] === 'n' ? versNombre(v) : T[d] === 'd' ? versDate(v) : d === 'Objet' ? sansNoms(texte(v), qui) : texte(v); if (x != null && x !== '') o[d] = x;
      });
      if (o.siret) o.siret = o.siret.replace(/\D/g, '');
      if (comp.length) o.Complements = comp.join('\n');
      if (pcs.length) o.Pieces_deposees = pcs.join('\n');
      if (!o.Etat_depot && (iI >= 0 || iT >= 0)) o.Etat_depot = iT >= 0 && l[iT] != null ? 'Traité sur la plateforme, décision à vérifier' : iI >= 0 && l[iI] != null ? 'En instruction' : 'En construction';
      return o;
    }).filter(function (o) { return o.nom || o.Num_depot || o.Num_logiciel; });
  }
  return { lireDocx: lireDocx, lire: lire, lireCsv: lireCsv, preparer: preparer, correspondance: correspondance, traduire: traduire, titresSeuls: titresSeuls, CHAMPS: CHAMPS, versNombre: versNombre, versDate: versDate, gonfler: gonfler };
})();
if (typeof module !== 'undefined') module.exports = L;
