/* Documents Word fabriqués dans le navigateur, sans bibliothèque : rapport, annexe, délibération, annexe à la délibération, fiches.
   Le nom de la collectivité, l'en-tête et les textes viennent des tables « Organisation » et « Textes ». Ce qui manque est surligné en jaune, jamais inventé. */
var W = (function () {
  var x = function (t) { return String(t == null ? '' : t).replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); };
  /* t : texte, avec **gras**, __souligné__ et [[à compléter]] */
  function run(t, o) { o = o || {}; return '<w:r><w:rPr>' + (o.f ? '<w:rFonts w:ascii="' + o.f + '" w:hAnsi="' + o.f + '" w:cs="' + o.f + '"/>' : '') + (o.b ? '<w:b/>' : '') + (o.i ? '<w:i/>' : '') + (o.jaune ? '<w:highlight w:val="yellow"/>' : '') + (o.s ? '<w:sz w:val="' + o.s * 2 + '"/>' : '') + (o.u ? '<w:u w:val="single"/>' : '') + '</w:rPr><w:t xml:space="preserve">' + x(t) + '</w:t></w:r>'; }
  function riche(t, o) {
    return String(t).split(/(\*\*.+?\*\*|__.+?__|\[\[.+?\]\]|\t)/).filter(Boolean).map(function (m) {
      var p = Object.assign({}, o);
      if (m === '\t') return '<w:r><w:tab/></w:r>';
      if (/^\*\*/.test(m)) { p.b = 1; return run(m.slice(2, -2), p); } if (/^__/.test(m)) { p.u = 1; return run(m.slice(2, -2), p); } if (/^\[\[/.test(m)) { p.jaune = 1; return run('[' + m.slice(2, -2) + ']', p); }
      return run(m, p);
    }).join('');
  }
  function par(t, o) {
    o = o || {}; var pb = o.cadre ? '<w:pBdr>' + ['top', 'left', 'bottom', 'right'].map(function (c) { return '<w:' + c + ' w:val="single" w:sz="4" w:space="4" w:color="000000"/>'; }).join('') + '</w:pBdr>' : o.traits ? '<w:pBdr><w:top w:val="single" w:sz="4" w:space="10" w:color="000000"/><w:bottom w:val="single" w:sz="4" w:space="10" w:color="000000"/></w:pBdr>' : '';
    return '<w:p><w:pPr>' + (o.suite ? '<w:keepNext/>' : '') + (o.saut ? '<w:pageBreakBefore/>' : '') + pb + '<w:spacing w:before="' + (o.av || 0) + '" w:after="' + (o.ap == null ? 160 : o.ap) + '"/>' + (o.g || o.r ? '<w:ind w:left="' + (o.g || 0) + '"' + (o.r ? ' w:hanging="' + o.r + '"' : '') + '/>' : '') + (o.al ? '<w:jc w:val="' + o.al + '"/>' : '') + '</w:pPr>' + (Array.isArray(t) ? t.map(function (z) { return riche(z[0], Object.assign({}, o, z[1])); }).join('') : riche(t, o)) + '</w:p>';
  }
  var bord = function (n, c) { return ['top', 'left', 'bottom', 'right', 'insideH', 'insideV'].map(function (k) { return '<w:' + k + ' w:val="' + (n ? 'single' : 'nil') + '" w:sz="4" w:space="0" w:color="' + (c || '000000') + '"/>'; }).join(''); };
  /* cellule : { t, l (largeur), fond, b, al, s, col (fusion), vf ('restart' | 'suite') } */
  function cel(c) { return '<w:tc><w:tcPr><w:tcW w:w="' + c.l + '" w:type="dxa"/>' + (c.col ? '<w:gridSpan w:val="' + c.col + '"/>' : '') + (c.vf ? '<w:vMerge' + (c.vf === 'restart' ? ' w:val="restart"' : '') + '/>' : '') + (c.fond ? '<w:shd w:val="clear" w:color="auto" w:fill="' + c.fond + '"/>' : '') + '<w:vAlign w:val="' + (c.haut ? 'top' : 'center') + '"/></w:tcPr>' + (c.brut || par(c.t == null ? '' : c.t, { b: c.b, i: c.i, al: c.al || 'center', s: c.s || 9, ap: 20, av: 20, suite: c.suite })) + '</w:tc>'; }
  function lig(C, titre) { return '<w:tr><w:trPr><w:cantSplit/>' + (titre ? '<w:tblHeader/>' : '') + '</w:trPr>' + C.map(cel).join('') + '</w:tr>'; }
  function tab(larg, lignes, sansBord) { return '<w:tbl><w:tblPr><w:tblW w:w="' + larg.reduce(function (a, b) { return a + b; }, 0) + '" w:type="dxa"/><w:jc w:val="center"/><w:tblBorders>' + bord(!sansBord) + '</w:tblBorders><w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="70" w:type="dxa"/><w:right w:w="70" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>' + larg.map(function (l) { return '<w:gridCol w:w="' + l + '"/>'; }).join('') + '</w:tblGrid>' + lignes.join('') + '</w:tbl>'; }
  var champ = function (c, s) { return '<w:r><w:rPr><w:sz w:val="' + s * 2 + '"/></w:rPr><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:rPr><w:sz w:val="' + s * 2 + '"/></w:rPr><w:instrText xml:space="preserve"> ' + c + ' </w:instrText></w:r><w:r><w:rPr><w:sz w:val="' + s * 2 + '"/></w:rPr><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:rPr><w:sz w:val="' + s * 2 + '"/></w:rPr><w:t>1</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r>'; };

  /* Archive ZIP sans compression */
  var TC = (function () { var t = [], c, n, k; for (n = 0; n < 256; n++) { c = n; for (k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
  function crc(u) { var c = 0xffffffff; for (var i = 0; i < u.length; i++) c = TC[(c ^ u[i]) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; }
  function zip(F) {
    var enc = new TextEncoder(), P = [], C = [], pos = 0, n = 0;
    function ent(sig, u, nom, plus) { var b = new Uint8Array((sig ? 46 : 30) + nom.length), v = new DataView(b.buffer), o = 0; v.setUint32(0, sig ? 0x02014b50 : 0x04034b50, true); if (sig) { v.setUint16(4, 20, true); o = 2; } v.setUint16(4 + o, 20, true); v.setUint16(6 + o, 0x800, true); v.setUint16(12 + o, 0x5a21, true); v.setUint32(14 + o, crc(u), true); v.setUint32(18 + o, u.length, true); v.setUint32(22 + o, u.length, true); v.setUint16(26 + o, nom.length, true); if (sig) v.setUint32(42, plus, true); b.set(nom, sig ? 46 : 30); return b; }
    Object.keys(F).forEach(function (k) { var u = typeof F[k] === 'string' ? enc.encode(F[k]) : F[k], nom = enc.encode(k), e = ent(0, u, nom); P.push(e, u); C.push(ent(1, u, nom, pos)); pos += e.length + u.length; n++; });
    var tc = C.reduce(function (a, b) { return a + b.length; }, 0), f = new Uint8Array(22), v = new DataView(f.buffer); v.setUint32(0, 0x06054b50, true); v.setUint16(8, n, true); v.setUint16(10, n, true); v.setUint32(12, tc, true); v.setUint32(16, pos, true);
    var out = new Uint8Array(pos + tc + 22), o = 0; P.concat(C, [f]).forEach(function (b) { out.set(b, o); o += b.length; }); return out;
  }
  function docx(corps, o) {
    var ns = ' xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"', T = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>', pk = 'http://schemas.openxmlformats.org/package/2006/', od = 'http://schemas.openxmlformats.org/officeDocument/2006/', wm = 'application/vnd.openxmlformats-officedocument.wordprocessingml.';
    var l = o.paysage ? [16838, 11906] : [11906, 16838], mg = o.marges || [1134, 1134];
    return zip({
      '[Content_Types].xml': T + '<Types xmlns="' + pk + 'content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="' + wm + 'document.main+xml"/><Override PartName="/word/styles.xml" ContentType="' + wm + 'styles+xml"/><Override PartName="/word/header1.xml" ContentType="' + wm + 'header+xml"/><Override PartName="/word/header2.xml" ContentType="' + wm + 'header+xml"/><Override PartName="/word/footer1.xml" ContentType="' + wm + 'footer+xml"/></Types>',
      '_rels/.rels': T + '<Relationships xmlns="' + pk + 'relationships"><Relationship Id="rId1" Type="' + od + 'relationships/officeDocument" Target="word/document.xml"/></Relationships>',
      'word/_rels/document.xml.rels': T + '<Relationships xmlns="' + pk + 'relationships"><Relationship Id="rId1" Type="' + od + 'relationships/styles" Target="styles.xml"/><Relationship Id="rId2" Type="' + od + 'relationships/header" Target="header1.xml"/><Relationship Id="rId3" Type="' + od + 'relationships/footer" Target="footer1.xml"/><Relationship Id="rId4" Type="' + od + 'relationships/header" Target="header2.xml"/></Relationships>',
      'word/styles.xml': T + '<w:styles' + ns + '><w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial" w:eastAsia="Arial"/><w:sz w:val="22"/><w:szCs w:val="22"/><w:lang w:val="fr-FR"/></w:rPr></w:rPrDefault></w:docDefaults><w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style></w:styles>',
      'word/header1.xml': T + '<w:hdr' + ns + '>' + (o.entete || '<w:p/>') + '</w:hdr>', 'word/header2.xml': T + '<w:hdr' + ns + '>' + (o.entete1 || '<w:p/>') + '</w:hdr>',
      'word/footer1.xml': T + '<w:ftr' + ns + '>' + (o.pied || '<w:p/>') + '</w:ftr>',
      'word/document.xml': T + '<w:document' + ns + '><w:body>' + corps + '<w:sectPr><w:headerReference w:type="default" r:id="rId2"/><w:headerReference w:type="first" r:id="rId4"/><w:footerReference w:type="default" r:id="rId3"/><w:footerReference w:type="first" r:id="rId3"/><w:pgSz w:w="' + l[0] + '" w:h="' + l[1] + '"' + (o.paysage ? ' w:orient="landscape"' : '') + '/><w:pgMar w:top="1021" w:right="' + mg[1] + '" w:bottom="1021" w:left="' + mg[0] + '" w:header="567" w:footer="454" w:gutter="0"/><w:titlePg/></w:sectPr></w:body></w:document>'
    });
  }

  var E = R.eur, vide = function (v, t) { return v ? String(v) : '[[' + t + ']]'; }, cp = function (r) { return r.Date_CP ? R.dateLongue(r.Date_CP) : '[[date de la séance]]'; }, num = function (r) { return r.Numero ? '**' + r.Numero + '**' : '[[à attribuer]]'; };
  var ACT = function (a) { var c = a.Code_action || ''; return c || '[[action budgétaire]]'; };
  var MA = function (t) { return String(t).toUpperCase(); }, inst = function (o) { return R.maj(o.Instance); };
  /* « Le Président du Conseil départemental », « La Maire de Beauval » : la fonction, telle qu'elle est écrite dans Organisation. */
  var exec = function (o) { return o.Executif; }, titre = function (o) { return R.maj(String(o.Executif).replace(/^(le |la |l[’'])/i, '')); };
  var RBF = 'conformément au règlement budgétaire et financier', liste = function (T) { return T.length < 2 ? T.join('') : T.slice(0, -1).join(', ') + ' et ' + T[T.length - 1]; };
  function duDes(t) { return / et |,/.test(t || '') ? 'des ' : 'du '; }
  function objet(r, k) { var T = k.actions.map(function (a) { return a.aide.Intitule; }), t = vide(r.Theme, 'début de l’objet'); if (k.effectifs) return t + ' - ' + T[0]; k.reductions.forEach(function (x) { if (x.aide.Intitule && T.indexOf(x.aide.Intitule) < 0) T.push(x.aide.Intitule); }); return t + T.map(function (i) { return ' - "' + i + '"'; }).join(''); }
  /* Un exemple inventé ne doit jamais passer pour un acte. */
  function fictif(r) { return r.Exemple ? par('[[EXEMPLE FICTIF, SANS VALEUR]]', { b: 1, al: 'center', s: 12, ap: 120 }) : ''; }
  function entete(r, type, b) {
    var B = 'Arial Black', o = b.org;
    return fictif(r) + tab([6300, 3338], ['<w:tr>' + cel({ l: 6300, brut: par(o.Assemblee, { s: 16, f: B, ap: 0 }) }) + cel({ l: 3338, brut: par('__REPUBLIQUE FRANCAISE__', { s: 9.5, f: B, al: 'center', ap: 0 }) + par(MA(o.Nom), { s: 9.5, f: B, al: 'center', ap: 0 }) }) + '</w:tr>'], 1) +
      par('', { s: 4, av: 80, ap: 0 }) + String(o.Entete || '').split('\n').filter(Boolean).map(function (t) { return par(MA(t), { b: 1, i: 1, s: 11, ap: 0 }); }).join('') + par('', { s: 4, ap: 100 }) +
      par('Ref : ' + vide(r.Reference, 'référence'), { s: 8, ap: 60 }) + par((type || '') + 'N° ' + num(r), { s: 14, al: 'right', ap: 300 }) +
      par('__' + inst(o) + ' du__ ' + (r.Date_CP ? '**' + cp(r) + '**' : cp(r)), { s: 14, ap: 360 });
  }
  function signature(r, b) { return par(R.maj(exec(b.org)) + ',', { al: 'center', g: 4600, av: 480, ap: 800, suite: 1 }) + par(vide(r.Signataire || b.org.Signataire, 'signataire'), { al: 'center', g: 4600, ap: 480 }); }
  var J = { al: 'both' }, puce = { al: 'both', g: 700, r: 340 }, tiret = { al: 'both', g: 1100, r: 340, ap: 100 };
  function versements(k, b) {
    var P = [];
    ['Fonctionnement', 'Manifestation'].forEach(function (f) {
      var D = k.dossiers.filter(function (d) { return (b.aides[d.Aide] || {}).Famille === f; }); if (!D.length) return;
      var s = E((b.aides[D[0].Aide] || {}).Seuil_deux_fois || 0), n = f === 'Manifestation' ? 'Les subventions pour les manifestations' : 'Les subventions de fonctionnement', F2 = D.filter(function (d) { return R.modalite(d, b) === 'En deux fois'; }).length;
      var un = ' feront l’objet d’un versement unique, ' + RBF + '.', deux = ' feront l’objet de deux versements successifs, ' + RBF + '.';
      if (!F2) P.push(n + ', étant inférieures à ' + s + ',' + un); else { if (F2 < D.length) P.push(n + ' inférieures à ' + s + un); P.push(n + ' égales ou supérieures à ' + s + deux); }
    });
    return P;
  }
  function reductions(k) {
    var G = {}; k.reductions.forEach(function (x) { var c = x.aide.id + '|' + x.d.Rapport; (G[c] = G[c] || []).push(x); });
    return Object.keys(G).map(function (c) {
      var L = G[c], a = L[0].aide, n = L.length, t = L.reduce(function (s, x) { return s + (x.r.Montant || 0); }, 0), M = {}; L.forEach(function (x) { M[x.r.Motif] = 1; });
      var an = M['Manifestation annulée'], de = M['Dépenses inférieures au prévu'], tot = L.every(function (x) { return x.r.Montant >= (R.retenu(x.d) || 0); });
      var motif = Object.keys(M).length > 1 ? 'pour les motifs indiqués en annexe' : an ? (n > 1 ? 'les manifestations ayant été annulées' : 'la manifestation ayant été annulée') : de ? 'une partie seulement des dépenses prévues ayant été réalisée' : '[[motif]]';
      return 'réduire ' + (n > 1 ? 'des subventions attribuées' : 'une subvention attribuée') + ' lors de la séance du ' + cp(L[0].vote) + ' au titre de l’action ' + ACT(a) + ' « ' + vide(a.Intitule, 'intitulé') + ' » et demander la restitution de ' + E(t) + ', ' + motif + ' (réduction ' + (tot ? 'totale' : 'partielle' + (n > 1 ? ' ou totale' : '')) + ' du mandat), sur le chapitre ' + (a.Chapitre || '[[chapitre]]') + ', la nature ' + (a.Nature || '[[nature]]');
    });
  }

  function rapport(r, b) {
    var k = R.contenu(r, b), T = k.actions.map(function (a) { return '« ' + a.aide.Intitule + ' »'; }), n = T.length, C = entete(r, '', b), manif = k.dossiers.some(function (d) { return (b.aides[d.Aide] || {}).Famille === 'Manifestation'; });
    C += par([['__Objet__ :\t'], [objet(r, k), { b: 1 }]], { g: 900, r: 900, ap: 400 }) + par('**POUR DECISION**', { al: 'right', traits: 1, ap: 400 });
    C += par('Le présent rapport a pour objet de vous proposer les demandes de subventions déposées au titre ' + (n > 1 ? 'des actions ' : 'de l’action ') + liste(T) + '.', { al: 'both', i: 1, cadre: 1, ap: 0 });
    C += par('La Commission ' + vide(r.Commission, 'commission préalable') + ' ' + duDes(r.Dates_commission) + vide(r.Dates_commission, 'date') + ' a émis un avis favorable sur les dossiers en instance joints en annexe et soumis à votre délibération.', { al: 'both', i: 1, cadre: 1, ap: 320 });
    C += par('I. __Contexte__ :', { b: 1, suite: 1 });
    String(r.Contexte || R.texte(b, 'Rapport', 'Contexte') || '[[contexte à rédiger]]').split('\n').filter(Boolean).forEach(function (t) { C += par(t, J); });
    C += par('L’ensemble des dossiers étudiés et des propositions de la Commission vous est communiqué en annexe au présent rapport.', { al: 'both', ap: 320 }) + par('II. __Décisions proposées__ :', { b: 1, suite: 1 });
    if (k.effectifs) {
      var a = k.actions[0].aide;
      C += par('•\tattribuer des subventions pour un montant total de ' + E(k.total, 1) + ', aux bénéficiaires dont la liste figure en annexe au présent rapport ;', puce);
      C += par('•\timputer la dépense, d’un montant de ' + E(k.total, 1) + ', sur le chapitre ' + a.Chapitre + ', la nature ' + a.Nature + ', de l’action ' + ACT(a) + ' « ' + a.Intitule + ' » du budget ' + r.Exercice + ', faisant l’objet d’un versement unique, ' + RBF + '.', puce);
    } else {
      C += par('•\tattribuer des subventions pour un montant total de ' + E(k.total) + (k.reductions.length ? ' et annuler partiellement ou totalement des subventions votées pour un montant total de ' + E(k.totalReductions) : '') + ', au titre du programme ' + vide(r.Programme, 'programme') + ', qui seront imputées comme suit au titre du budget ' + r.Exercice + ' :', puce);
      k.actions.forEach(function (x, i) { var a = x.aide; C += par('-\t' + E(x.total) + ' au chapitre ' + vide(a.Chapitre, 'chapitre') + ', nature ' + vide(a.Nature, 'nature') + ', action ' + ACT(a) + ' « ' + a.Intitule + ' », sur laquelle les crédits disponibles s’élèvent à ' + (x.disponible == null ? '[[crédits disponibles]]' : E(x.disponible)) + (x.disponible != null && x.total > x.disponible ? ' [[(transferts de crédits en cours)]]' : '') + (i < n - 1 ? ' ;' : '.'), tiret); });
      versements(k, b).forEach(function (t, i) { C += par(t, { al: 'both', av: i ? 0 : 160 }); });
      reductions(k).forEach(function (t) { C += par('•\t' + t + ' ;', puce); });
      C += par('•\tm’autoriser à signer, au nom ' + R.de(b.org.Nom) + ', tous les documents relatifs aux subventions allouées aux termes du présent rapport, notamment les conventions constituées selon le modèle approuvé ' + vide(r.Session_conventions, 'le …') + '.', puce);
    }
    C += par('J’ai l’honneur de soumettre le présent rapport à vos délibérations.', { av: 400 }) + signature(r, b);
    C += par('__Annexe__ : ' + (k.effectifs ? 'Dossiers éligibles' : 'Propositions de la Commission ' + vide(r.Commission, 'commission préalable') + ' ' + duDes(r.Dates_commission) + vide(r.Dates_commission, 'date')), J);
    return docx(C, { entete: '<w:p><w:pPr><w:jc w:val="center"/></w:pPr>' + champ('PAGE', 11) + '</w:p>' });
  }

  /* Projet de délibération : tableaux dans le corps, annexe seulement pour les effectifs. */
  function insec(t) { return String(t || '').replace(/^(M\.|Mme) /, '$1\u00a0'); }
  function noms(L) { return L.map(function (e) { return insec(e.Nom); }).join(', '); }
  function salle(r, b) {
    var s = R.assemblee(r, b), LG = [1700, 7938], lg = function (t, L) { return '<w:tr>' + cel({ l: LG[0], haut: 1, brut: par(t, { s: 8.5, ap: 120 }) }) + cel({ l: LG[1], haut: 1, brut: L.map(function (x, i) { return par(x, { s: 8.5, ap: i === L.length - 1 ? 120 : 0 }); }).join('') }) + '</w:tr>'; };
    if (!s) return { h: tab(LG, [lg('Etaient Présents :', ['[[à compléter en séance]]']), lg('Absents excusés :', ['[[à compléter en séance]]'])], 1), p: '[[pouvoirs éventuels]]' };
    var g = function (f) { return s.presents.filter(function (e) { return e.Fonction === f; }); }, P = g('Président'), V = g('Vice-président'), M = g('Membre'), T = [];
    if (P.length) T.push(noms(P) + ', ' + titre(b.org)); if (V.length) T.push(noms(V) + ', ' + (/maire/i.test(exec(b.org)) ? 'adjoints' : 'vice-présidents')); if (M.length) T.push(noms(M) + ', membres.');
    var W1 = s.absents.filter(function (x) { return x.pouvoir; }).map(function (x) { return 'par ' + insec(x.elu.Nom) + ' à ' + insec(x.pouvoir.Nom); });
    return { h: tab(LG, [lg('Etaient Présents :', T), lg('Absents excusés :', [s.absents.length ? noms(s.absents.map(function (x) { return x.elu; })) + '.' : r.Etat === 'Voté' ? 'Néant.' : '[[aucun noté à ce jour]]'])], 1), p: W1.length ? 'Compte tenu ' + (W1.length > 1 ? 'des pouvoirs remis ' : 'du pouvoir remis ') + liste(W1) + ',' : '' };
  }
  function vote(r) { var t = r.Resultat_vote || ''; if (!t) return '[[Compte tenu du vote favorable exprimé à l’unanimité]],'; return /contre|abst/i.test(t) ? 'Compte tenu du vote exprimé : ' + t + ',' : 'Compte tenu du vote favorable exprimé à l’unanimité,'; }
  /* Tableau d'un article : discipline fusionnée, structure, objet, montant, code. */
  function tableau(D, b, T, LG, der) {
    var C = [lig(T.map(function (t, i) { return { t: t, l: LG[i], b: 1, fond: BLEU, suite: 1 }; }), 1)], av = null;
    D.forEach(function (x, j) { var c = R.cle(x.d.Discipline); C.push(lig([{ t: c && c === av ? '' : (x.d.Discipline || '[[discipline]]').toUpperCase(), vf: c && c === av ? 'suite' : 'restart' }, { t: R.nomDe(x.d, b).toUpperCase() }, { t: x.t || x.d.Objet || '[[description]]' }].concat(der(x)).map(function (y, i) { y.l = LG[i]; y.suite = j === D.length - 1; return y; }))); av = c; });
    return C;
  }
  function total(LG, n, t) { var g = 0; LG.slice(0, n).forEach(function (l) { g += l; }); return lig([{ t: 'TOTAL', l: g, col: n, b: 1 }, { t: t, l: LG.slice(n).reduce(function (a, c) { return a + c; }, 0), col: LG.length - n > 1 ? LG.length - n : null, b: 1 }]); }
  function deliberation(r, b) {
    var k = R.contenu(r, b), s = salle(r, b), n = 1, B = 'Arial Black', C, vt = r.Etat === 'Voté';
    var A = function (t, su) { C += par('__Article ' + n++ + '__ : ' + t, { al: 'both', av: 160, suite: su }); }, S = function (t) { C += par(t, { al: 'both', av: 160 }); };
    C = fictif(r) + tab([6300, 3338], ['<w:tr>' + cel({ l: 6300, brut: par(b.org.Assemblee, { s: 15, f: B, ap: 40 }) + par('Ref : ' + vide(r.Reference, 'référence'), { s: 7, ap: 40 }) + par('__' + inst(b.org) + ' du__ ' + (r.Date_CP ? '**' + cp(r) + '**' : cp(r)), { s: 12.5, ap: 0 }) }) + cel({ l: 3338, brut: par('REPUBLIQUE FRANCAISE', { s: 9, f: B, al: 'center', ap: 0 }) + par(MA(b.org.Nom), { s: 9, f: B, al: 'center', ap: 0 }) }) + '</w:tr>'], 1);
    C += par((vt ? '' : '[[PROJET]] ') + 'Délibération N° ' + num(r), { s: 13, al: 'center', av: 200, ap: 280 });
    C += par([['__Objet__ :\t'], [objet(r, k), { b: 1 }]], { g: 1300, r: 1300, ap: 280 }) + s.h + par('', { ap: 80, s: 6 });
    C += par(R.le(b.org.Instance, 1) + ',') + par('Vu le rapport présenté,') + (s.p ? par(s.p, J) : '');
    var X = R.deports(k, b).filter(function (x) { return !x.designe; });
    if (X.length) C += par((vt ? '' : '[[À confirmer en séance]] ') + liste(X.map(function (x) { return x.elu; })) + ' n’ayant pas pris part au vote,', J);
    C += par(vote(r), J) + par('DELIBERE', { b: 1, al: 'center', av: 240, ap: 0 }) + par('========', { b: 1, al: 'center', ap: 240 });
    A('Le rapport et son annexe sont adoptés avec ' + vide(r.Resultat_vote, 'résultat du vote : … voix pour') + '.');
    k.actions.forEach(function (x) {
      var a = x.aide, un = x.nb === 1, F1 = 0, F2 = 0, T = E(x.total, k.effectifs), nomA = 'l’action ' + ACT(a) + ' « ' + a.Intitule + ' »'; x.rubriques.forEach(function (q) { q.dossiers.forEach(function (d) { if (R.modalite(d, b) === 'En deux fois') F2++; else F1++; }); });
      if (k.effectifs) {
        A('Il est décidé, au titre de ' + nomA + ', d’attribuer des subventions pour un montant total de ' + T + ', aux bénéficiaires dont la liste figure en annexe à la présente délibération, faisant l’objet d’un versement unique, ' + RBF + '.');
        S('La dépense, d’un montant de ' + T + ', est imputée sur le chapitre ' + vide(a.Chapitre, 'chapitre') + ', la nature ' + vide(a.Nature, 'nature') + ' de ' + nomA + ' du budget ' + r.Exercice + '.'); return;
      }
      A('Il est décidé, au titre de ' + nomA + ', du budget ' + r.Exercice + ', d’attribuer ' + (un ? 'la subvention suivante' : 'les subventions suivantes') + ' d’un montant total de ' + T + ' :', 1);
      var LG = [1500, 2550, 3200, 1150, 1250], plus = x.rubriques.length > 1;
      x.rubriques.forEach(function (q) {
        if (plus) C += par(MA(q.aide.Intitule_annexe || q.aide.Nom_court), { b: 1, av: 200, ap: 120, suite: 1 });
        var D = q.dossiers.slice().sort(function (y, z) { return ordre(y.Discipline).localeCompare(ordre(z.Discipline), 'fr'); }).map(function (d) { return { d: d }; });
        var G = tableau(D, b, ['Discipline', 'Intitulé de la structure', 'Objet de la demande', 'Décision', 'Versement'], LG, function (y) { return [{ t: E(R.retenu(y.d)) }, { t: R.modalite(y.d, b) }]; });
        if (D.length > 1 || plus) G.push(total(LG, 3, E(q.total))); C += tab(LG, G);
      });
      if (plus) C += par('', { ap: 0, s: 6 }) + tab([7250, 2400], [lig([{ t: 'TOTAL DE L’ACTION', l: 7250, b: 1 }, { t: T, l: 2400, b: 1 }])]);
      S((un ? 'Cette subvention, d’un montant total de ' + T + ', est imputée' : 'Ces subventions, d’un montant total de ' + T + ', sont imputées') + ' sur les crédits disponibles du chapitre ' + vide(a.Chapitre, 'chapitre') + ', nature ' + vide(a.Nature, 'nature') + ' et ' + (un ? 'fait' : 'font') + ' l’objet ' + (F1 && F2 ? 'd’un versement unique ou de deux versements successifs' : F2 ? 'de deux versements successifs' : 'd’un versement unique') + ', ' + RBF + '.');
    });
    var G = {}; k.reductions.forEach(function (x) { var c = x.aide.id + '|' + x.d.Rapport; (G[c] = G[c] || []).push(x); });
    Object.keys(G).forEach(function (c) {
      var L = G[c], a = L[0].aide, un = L.length === 1, t = L.reduce(function (m, x) { return m + (x.r.Montant || 0); }, 0), tot = L.filter(function (x) { return x.r.Montant >= (R.retenu(x.d) || 0); }).length, an = L.every(function (x) { return x.r.Motif === 'Manifestation annulée'; }), LG = [1500, 2650, 3900, 1600], cause = L[0].r.Precision;
      A('Il est décidé, au titre de l’action ' + ACT(a) + ' « ' + vide(a.Intitule, 'intitulé') + ' », de procéder à la réduction ' + (tot === L.length ? 'totale' : tot ? 'partielle ou totale' : 'partielle') + ' du mandat ' + (un ? 'de la subvention suivante votée' : 'des subventions suivantes votées') + ' lors de la séance du ' + cp(L[0].vote) + ' :', 1);
      var Q = tableau(L.slice().sort(function (x, y) { return ordre(x.d.Discipline).localeCompare(ordre(y.d.Discipline), 'fr'); }), b, ['Discipline', 'Intitulé de la structure', an ? 'Manifestation annulée' : 'Objet de la demande', 'Réduction du mandat'], LG, function (x) { return [{ t: E(x.r.Montant) }]; });
      if (!un) Q.push(total(LG, 3, E(t))); C += tab(LG, Q); if (an && cause) C += par('Cause : ' + cause, { s: 9, av: 40, ap: 0 });
      S('Le montant ' + (un ? '' : 'total ') + 'de ' + E(t) + ' qui fait l’objet ' + (un ? 'd’un titre de recettes' : 'de titres de recettes') + ', est reversé sur le chapitre ' + vide(a.Chapitre, 'chapitre') + ', la nature ' + vide(a.Nature, 'nature') + ' du budget ' + r.Exercice + '.');
    });
    A(k.effectifs ? R.maj(exec(b.org)) + ' reçoit pouvoir de signer tous les documents relatifs aux subventions attribuées par la présente délibération.' : R.maj(exec(b.org)) + ' reçoit pouvoir de signer, au nom ' + R.de(b.org.Nom) + ', tous les documents relatifs aux subventions allouées aux termes de la présente délibération, notamment les conventions selon le modèle approuvé ' + vide(r.Session_conventions, 'le …') + '.', 1);
    C += par(vt ? '(Adopté)' : '[[(Adopté)]]', { b: 1, av: 320, ap: 200, suite: 1 }) + par('Pour extrait conforme,', { al: 'center', g: 4600, ap: 640, suite: 1 }) + par(vide(r.Signataire || b.org.Signataire, 'signataire'), { al: 'center', g: 4600, ap: 0, suite: 1 }) + par(titre(b.org), { al: 'center', g: 4600, ap: 320 });
    if (k.effectifs) C += par('__Annexe__ : Dossiers éligibles', J);
    return docx(C, { entete: '<w:p><w:pPr><w:jc w:val="center"/></w:pPr>' + champ('PAGE', 11) + '</w:p>' });
  }

  /** Convention pré-remplie d'après la table « Textes » (document « Convention ») ; D : dossiers du rapport pour une même structure. Ce que la base ne connaît pas reste en jaune. */
  function convention(D, r, b) {
    var st = b.structures[D[0].Structure] || {}, man = D.every(function (d) { return (b.aides[d.Aide] || {}).Famille === 'Manifestation'; }), a = b.aides[D[0].Aide] || {}, o = b.org, M = R.textes(b, 'Convention'), som = R.rond(D.reduce(function (m, d) { return m + (R.retenu(d) || 0); }, 0)), nb = function (n) { return R.nombre(n) + '\u00a0euros'; };
    var dl = r.Etat === 'Voté' && r.Numero ? r.Numero : r.Numero ? r.Numero + ' [[à confirmer après le vote]]' : '[[n° de la délibération]]', C = fictif(r) + par('CONVENTION DE SUBVENTIONNEMENT – ' + (man ? 'MANIFESTATIONS' : 'FONCTIONNEMENT'), { b: 1, al: 'center', s: 14, ap: 60 }) + par(String(r.Exercice), { b: 1, al: 'center', s: 14, ap: 320 });
    C += par('**Entre :**') + par(R.le(o.Nom, 1) + ', représenté' + (R.genre(o.Nom) === 'm' ? '' : 'e') + ' par ' + vide(r.Signataire || o.Signataire, 'signataire') + ', ' + titre(o) + ', autorisé par la délibération ' + dl + ' ' + R.de(o.Instance) + ' du ' + cp(r) + ', ci-après « la collectivité »,', J) + par('D’une part,', { al: 'right' }) + par('**Et :**');
    C += par((/^soci/i.test(D[0].Discipline || '') ? '[[Société sportive : adapter la présentation de la structure.]] ' : '') + 'L’association **' + (st.Nom || '') + '**, représentée par [[prénom, nom et fonction]], association régie par la loi du 1er juillet 1901, déclarée le [[date]], dont le siège est situé [[adresse' + (st.Commune ? ' à ' + st.Commune : '') + ']], ci-après « le bénéficiaire »,', J) + par('D’autre part,', { al: 'right' });
    C += par('Vu la délibération ' + dl + ' ' + R.de(o.Instance) + ' du ' + cp(r) + '.', { al: 'both', ap: 280 });
    if (!M.length) C += par('[[Modèle de convention absent : le rédiger dans « Textes des documents ».]]', J);
    M.forEach(function (x) {
      var g = x.Genre, t = String(x.Texte || '').replace(/\{ANNEE\}/g, r.Exercice).replace(/\{COLLECTIVITE\}/g, o.Nom).replace(/\{CHAPITRE\}/g, a.Chapitre || '[[chapitre]]').replace(/\{NATURE\}/g, a.Nature || '[[nature]]');
      if (g === 'Titre') C += par('**' + t + '**', { av: 240, ap: 120, suite: 1 });
      else if (g === 'Tiret') C += par('-\t' + t, puce);
      else if (g === 'Montant') { C += par('Le montant de ' + (D.length > 1 ? 'l’ensemble des subventions' : 'la subvention') + ' s’établit à **' + nb(som) + '**' + (D.length > 1 ? ' :' : '.'), J); if (D.length > 1) D.forEach(function (d) { C += par('-\t' + nb(R.retenu(d)) + ' : ' + (d.Objet || '') + ' ;', puce); }); }
      else if (g === 'Versements') {
        var F2 = D.filter(function (d) { return R.modalite(d, b) === 'En deux fois'; }), F1 = D.filter(function (d) { return R.modalite(d, b) !== 'En deux fois'; }), z = R.rond(F2.reduce(function (m, d) { return m + R.retenu(d); }, 0)), pa = R.par(b, 'acompte'), ac = R.rond(z * pa);
        if (F2.length) C += par('•\taprès le vote du budget primitif ' + r.Exercice + ', un acompte de ' + R.pct(pa) + ' du montant de la subvention annuelle, soit ' + nb(ac) + ', à la signature de la présente convention,', puce) + par('•\tle solde du montant de la subvention annuelle, soit ' + nb(R.rond(z - ac)) + ', sur présentation du ' + (man ? 'bilan financier de la manifestation.' : 'compte de résultat arrêté au [[date]].'), puce);
        if (F1.length) C += par('•\t[[versement à confirmer : ' + nb(R.rond(F1.reduce(function (m, d) { return m + R.retenu(d); }, 0))) + ' en une seule fois]].', puce);
      } else C += par(t, J);
    });
    C += par('Fait en deux exemplaires originaux,', { av: 240, ap: 60, suite: 1 }) + par('Fait à [[lieu]], le [[date]]', { ap: 320, suite: 1 }) + tab([4819, 4819], ['<w:tr><w:trPr><w:cantSplit/></w:trPr>' + cel({ l: 4819, haut: 1, brut: par('Pour le Bénéficiaire,', { al: 'center' }) }) + cel({ l: 4819, brut: par('Pour ' + R.le(o.Nom) + ',', { al: 'center' }) + par(R.maj(exec(o)) + ',', { al: 'center', ap: 900 }) + par(vide(r.Signataire || o.Signataire, 'signataire'), { al: 'center' }) }) + '</w:tr>'], 1);
    return docx(C, { pied: pages() });
  }

  var BLEU = 'C6D9F1', GRIS = 'D9D9D9';
  /* Les sociétés sportives passent en tête, comme dans les annexes actuelles. */
  function ordre(t) { return (/^soci/i.test(t || '') ? ' ' : '') + (t || ''); }
  function annexe(r, b, delib) {
    var k = R.contenu(r, b), titre = 'ANNEXE ' + (delib ? 'à la délibération' : 'au rapport') + ' N° : ' + vide(r.Numero, 'à attribuer') + ' « ' + objet(r, k) + ' »', C = fictif(r) + par(titre, { b: 1, al: 'center', s: k.effectifs ? 12 : 10.5, ap: 240 }), D = delib ? 'Décision' : 'Proposition';
    var h = function (t, l) { return { t: t, l: l, b: 1, fond: BLEU, suite: 1 }; }, nomb = R.nombre;
    if (k.effectifs) {
      C += par('__DOSSIERS ELIGIBLES__', { b: 1, al: 'center', ap: 160 });
      var LG = [1450, 2350, 2000, 1150, 1050, 1150, 1500], P = {}, tot = [0, 0, 0, 0, 0], add = function (z, d) { z[0]++; z[1] += d.Licencies || 0; z[2] += d.Arbitres || 0; z[3] += d.Licencies_handicap || 0; z[4] += R.retenu(d) || 0; };
      k.dossiers.forEach(function (d) { var c = (b.structures[d.Structure] || {}).Canton || '[[canton]]'; (P[c] = P[c] || []).push(d); });
      var bilan = function (t, z) { return lig([{ t: t + ' – ' + z[0] + ' club' + (z[0] > 1 ? 's' : ''), l: LG[0] + LG[1] + LG[2], col: 3 }, { t: nomb(z[1]), l: LG[3] }, { t: nomb(z[2]), l: LG[4] }, { t: nomb(z[3]), l: LG[5] }, { t: E(z[4], 1), l: LG[6], al: 'right' }].map(function (c) { c.b = 1; c.fond = 'FFFF00'; return c; })); };
      var K = Object.keys(P).sort(function (x, y) { return x.localeCompare(y, 'fr'); });
      K.forEach(function (c, i) {
        var z = [0, 0, 0, 0, 0], T = [lig(['Canton', 'Club', 'Disciplines', 'Licenciés', 'Arbitres', 'Licenciés Handi', D].map(function (t, i) { return h(t, LG[i]); }), 1)];
        P[c].sort(function (x, y) { return R.nomDe(x, b).localeCompare(R.nomDe(y, b), 'fr'); }).forEach(function (d, j) { add(z, d); add(tot, d); T.push(lig([{ t: j ? '' : c.toUpperCase(), l: LG[0], b: 1, vf: j ? 'suite' : 'restart' }, { t: R.nomDe(d, b).toUpperCase(), l: LG[1], b: 1 }, { t: d.Discipline, l: LG[2] }, { t: nomb(d.Licencies), l: LG[3] }, { t: nomb(d.Arbitres), l: LG[4] }, { t: nomb(d.Licencies_handicap), l: LG[5] }, { t: E(R.retenu(d), 1), l: LG[6], al: 'right' }])); });
        T.push(bilan('Somme ' + c.toUpperCase(), z)); if (i === K.length - 1) T.push(bilan('TOTAL GENERAL', tot));
        C += tab(LG, T) + par('', { ap: 0, s: 4 });
      });
      return docx(C, { marges: [620, 620], entete1: ref(r), entete: ref(r), pied: pages() });
    }
    var budg = function (q) { return q.dossiers.some(function (d) { return d.Budget; }); };
    k.actions.forEach(function (x, i) {
      x.rubriques.forEach(function (q, j) {
        var a = q.aide, B = !delib && budg(q), LG = delib ? [1500, 3300, 6500, 1700, 1300] : B ? [1500, 3000, 5400, 1700, 1500, 1500] : [1500, 3300, 6300, 1700, 1700], tl = (a.Intitule_annexe || a.Intitule || '').toUpperCase();
        C += par('ACTION ' + ACT(a) + ' : ' + tl, { b: 1, s: 10.5, saut: i > 0 && j === 0, av: j ? 300 : 0, ap: 100, suite: 1 });
        if (!delib && !j) C += par('__Crédits disponibles__ : ' + (x.disponible == null ? '[[à renseigner]]' : E(x.disponible)), { s: 10.5, ap: 160, suite: 1 });
        var T = [lig((delib ? ['Dossier', 'Bénéficiaire', 'Description de la demande de subvention', D, 'Versement'] : ['Dossier', 'Bénéficiaire', 'Description de la demande de subvention'].concat(B ? ['Montant du budget'] : [], [a.Titre_demande || 'Montant sollicité', D])).map(function (t, i) { return h(t, LG[i]); }), 1)], cour = null, large = LG.reduce(function (s, l) { return s + l; }, 0);
        q.dossiers.slice().sort(function (x, y) { return a.Par_discipline ? ordre(x.Discipline).localeCompare(ordre(y.Discipline), 'fr') : 0; }).forEach(function (d) {
          if (a.Par_discipline && R.cle(d.Discipline) !== cour) { cour = R.cle(d.Discipline); T.push(lig([{ t: (d.Discipline || '[[discipline]]').toUpperCase(), l: large, col: LG.length, b: 1, al: 'left', fond: GRIS, suite: 1 }])); }
          T.push(lig([{ t: R.numeroDe(d) || '[[n°]]' }, { t: R.nomDe(d, b).toUpperCase() }, { t: d.Objet || '[[description]]' }].concat(delib ? [{ t: E(R.retenu(d)) }, { t: R.modalite(d, b) }] : [].concat(B ? [{ t: E(d.Budget) }] : [], [{ t: E(d.Demande) }, { t: E(R.retenu(d)) }])).map(function (c, i) { c.l = LG[i]; return c; })));
        });
        if (q.dossiers.length > 1) { var nb = LG.length, dr = delib ? 2 : 1, g = LG.slice(0, nb - dr).reduce(function (s, l) { return s + l; }, 0); T.push(lig([{ t: 'TOTAL', l: g, col: nb - dr, b: 1 }, { t: E(q.total), l: LG[nb - dr], b: 1 }].concat(delib ? [{ t: '', l: LG[4] }] : []))); }
        C += tab(LG, T);
      });
      if (x.rubriques.length > 1) C += par('TOTAL DE L’ACTION : ' + E(x.total), { b: 1, s: 10.5, al: 'right', av: 160 });
    });
    if (k.reductions.length) {
      var LG = [1400, 2700, 4300, 1600, 1500, 1500, 1500];
      C += par('RÉDUCTIONS DE SUBVENTIONS DÉJÀ VOTÉES', { b: 1, s: 10.5, saut: k.actions.length > 0, ap: 100, suite: 1 }) + par('Réduction partielle ou totale du mandat', { i: 1, s: 10, ap: 160, suite: 1 });
      var T = [lig(['Dossier', 'Bénéficiaire', 'Description de la demande de subvention', 'Date de vote', 'Subvention votée', 'Factures acquittées', delib ? 'Réduction' : 'Proposition réduction de mandat'].map(function (t, i) { return h(t, LG[i]); }), 1)];
      k.reductions.forEach(function (x) { T.push(lig([R.numeroDe(x.d), R.nomDe(x.d, b).toUpperCase(), (x.d.Objet || '') + (x.r.Precision ? ' (' + x.r.Precision + ')' : ''), R.dateCourte(x.vote.Date_CP), E(R.retenu(x.d)), x.r.Factures == null ? '' : E(x.r.Factures), E(x.r.Montant)].map(function (t, i) { return { t: t, l: LG[i] }; }))); });
      T.push(lig([{ t: 'TOTAL', l: LG.slice(0, 6).reduce(function (s, l) { return s + l; }, 0), col: 6, b: 1 }, { t: E(k.totalReductions), l: LG[6], b: 1 }])); C += tab(LG, T);
    }
    return docx(C, { paysage: 1, entete1: ref(r), entete: ref(r), pied: pages() });
  }
  function ref(r) { return par('réf : ' + (r.Reference || '…'), { s: 8.5, ap: 160 }); }
  function pages() { return '<w:p><w:pPr><w:jc w:val="center"/></w:pPr>' + run('Page ', { s: 8.5 }) + champ('PAGE', 8.5) + run(' sur ', { s: 8.5 }) + champ('NUMPAGES', 8.5) + '</w:p>'; }

  /** Une page par dossier : la fiche de présentation, avec le calcul et les points vérifiés. */
  function fiches(D, b) {
    var C = '';
    D.forEach(function (d, i) {
      var a = b.aides[d.Aide] || {}, s = b.structures[d.Structure] || {}, c = R.calcul(d, b), av = R.precedent(d, b), P = R.controles(d, b).filter(function (x) { return x.niv !== 'info'; });
      var L = [['Aide', a.Intitule], ['Action budgétaire', a.Code_action], ['Structure', R.nomDe(d, b) + (s.Commune ? ' (' + s.Commune + ')' : '')], ['SIRET', s.Siret], ['N° du logiciel / N° de dépôt', (d.Num_logiciel || '—') + ' / ' + (d.Num_depot || '—')], ['Discipline et niveau', [d.Discipline, d.Niveau].filter(Boolean).join(' · ')], ['Description', d.Objet], ['Budget', E(d.Budget)], [a.Titre_demande || 'Montant sollicité', E(d.Demande)], ['Voté en ' + (d.Exercice - 1), av == null ? 'Aucun dans la base' : E(av)], ['Calcul', c.montant == null ? c.manque : E(c.montant) + (c.sens === 'maximum' ? ' au maximum' : '') + ' : ' + c.texte], ['Montant proposé', '**' + E(R.retenu(d)) + '**' + (R.modalite(d, b) ? ' (' + R.modalite(d, b) + ')' : '')], ['Justification', d.Justification], ['Points vérifiés', P.filter(function (x) { return x.fait; }).map(function (x) { return x.titre; }).join(' ; ') || '—'], ['Points encore ouverts', P.filter(function (x) { return !x.fait; }).map(function (x) { return x.titre; }).join(' ; ') || 'Aucun']];
      C += par('Fiche de présentation – ' + R.nomDe(d, b), { b: 1, s: 14, saut: i > 0, ap: 200 }) + tab([2900, 6700], L.map(function (l) { return lig([{ t: l[0], l: 2900, b: 1, fond: BLEU, al: 'left', s: 10 }, { t: l[1] || '—', l: 6700, al: 'left', s: 10 }]); }));
    });
    return docx(C, { pied: pages() });
  }
  /** Fiche du rapporteur : une feuille pour présenter le rapport en séance. */
  function rapporteur(r, b) {
    var k = R.contenu(r, b), n = k.dossiers.length, X = R.deports(k, b), C = par('Fiche du rapporteur', { b: 1, s: 17, ap: 40 }) + par((r.Libelle || '') + ' · Subventions sportives', { s: 11, ap: 200 }), H = function (t) { C += par(t, { b: 1, s: 12.5, av: 160, ap: 80, suite: 1 }); }, L = function (t) { C += par('•\t' + t, puce); };
    H('À dire en ouverture'); L('**' + E(k.total, k.effectifs) + '** pour **' + R.nombre(n) + ' dossier' + (n > 1 ? 's' : '') + '**.'); if (r.Commission) L('Avis favorable de la commission ' + r.Commission + (r.Dates_commission ? ', le ' + r.Dates_commission : '') + '.'); if (k.reductions.length) L(E(k.totalReductions) + ' de subventions déjà votées sont annulés ou réduits.');
    H('Ce que contient le rapport'); C += tab([5200, 1300, 1700, 1700], [lig([{ t: 'Action', l: 5200, b: 1, fond: BLEU, al: 'left' }, { t: 'Dossiers', l: 1300, b: 1, fond: BLEU }, { t: 'Montant', l: 1700, b: 1, fond: BLEU }, { t: 'Reste après vote', l: 1700, b: 1, fond: BLEU }], 1)].concat(k.actions.map(function (x) { return lig([{ t: x.aide.Intitule, l: 5200, al: 'left' }, { t: R.nombre(x.nb), l: 1300 }, { t: E(x.total, k.effectifs), l: 1700 }, { t: x.disponible == null ? '—' : E(R.rond(x.disponible - x.total)), l: 1700 }]); })));
    H('Les plus gros montants'); k.dossiers.slice().sort(function (x, y) { return R.retenu(y) - R.retenu(x); }).slice(0, 5).forEach(function (d) { L(R.nomDe(d, b) + ' : ' + E(R.retenu(d), k.effectifs)); });
    H('Vote'); if (X.length) X.forEach(function (x) { L('**' + x.elu + '** (' + x.qualite.toLowerCase() + ', ' + x.dossiers.map(function (d) { return R.nomDe(d, b); }).join(', ') + ') : ' + (x.designe ? 'représente la collectivité ; à vérifier s’il est rémunéré à ce titre.' : 'ne prend pas part au vote.')); }); else L('Aucun lien entre un élu et une structure n’est noté dans la base.');
    H('Questions probables');
    L('**Comment les montants sont-ils fixés ?** Par le règlement des aides : barème par niveau, pourcentage ou forfait selon l’aide.'); var F2 = k.dossiers.filter(function (d) { return R.modalite(d, b) === 'En deux fois'; }).length; L('**Quand l’argent est-il versé ?** ' + (F2 ? 'En deux fois pour ' + F2 + ' dossier' + (F2 > 1 ? 's' : '') + ', en une fois pour les autres.' : 'En une seule fois.'));
    var cv = R.conventions(k, r, b); L('**Une convention est-elle signée ?** ' + (cv.length ? cv.length + ' structure' + (cv.length > 1 ? 's dépassent' : ' dépasse') + ' 23 000 € sur l’année : convention obligatoire.' : 'Aucune structure ne dépasse 23 000 € sur l’année.'));
    var ec = b.dossiers.filter(function (d) { return d.Exercice === r.Exercice && d.Etape === 'Écarté'; }).length; if (ec) L('**Des demandes ont-elles été refusées ?** ' + ec + ' dossier' + (ec > 1 ? 's' : '') + ' écarté' + (ec > 1 ? 's' : '') + ' cette année.');
    return docx(C, {});
  }
  /** Fiche d'évaluation pour les élus : une feuille recto verso. d : totaux préparés par la page « Évaluation ». */
  function evaluation(d, b) {
    var C = par('Politique sportive ' + d.ex + ' : où en sont les objectifs ?', { b: 1, s: 17, ap: 60 }) + par('Fiche d’évaluation' + '. ' + b.org.Nom + '.', { s: 10.5, ap: 160 }), H = function (t, o) { C += par(t, Object.assign({ b: 1, s: 12.5, av: 180, ap: 80, suite: 1 }, o)); }, L = function (t) { C += par('•\t' + t, { g: 340, r: 340, s: 10.5, ap: 60 }); }, sg = function (v) { return (v > 0 ? '+' : '−') + R.nombre(Math.abs(Math.round(v * 10) / 10), 1).replace(/0$/, '') + '\u00a0%'; }, LG = [4650, 1700, 900, 2388];
    H('L’essentiel', { av: 0 }); if (d.moyens) L('**' + E(d.moyens.Fonctionnement) + '** de fonctionnement inscrits en ' + d.ex + '.'); if (d.tend.l) L('Licences de ' + d.tend.l.a + ' à ' + d.tend.l.z + ' : ' + d.tend.N.l + ' **' + sg(d.tend.l.v) + '**' + (d.tend.r ? ', ' + d.tend.N.r + ' ' + sg(d.tend.r.v) : '') + (d.tend.f ? ', ' + d.tend.N.f + ' ' + sg(d.tend.f.v) : '') + '.'); L('L’effet propre des aides n’est pas encore démontré : il faut plusieurs années de données.');
    H('Objectifs et indicateurs'); var T = [lig(['Indicateur', 'Valeur', 'Année', 'Cible'].map(function (t, i) { return { t: t, l: LG[i], b: 1, fond: BLEU, al: i ? 'center' : 'left' }; }), 1)];
    d.obj.forEach(function (o, i) { T.push(lig([{ t: (i + 1) + '. ' + o.nom, l: 9638, col: 4, b: 1, al: 'left', fond: 'EAF6F9', suite: 1 }])); o.L.forEach(function (x) { T.push(lig([{ t: x.nom, l: LG[0], al: 'left' }, { t: '**' + x.v + '**', l: LG[1] }, { t: x.an, l: LG[2] }, { t: x.cible === 'à fixer' ? '[[à fixer]]' : x.cible, l: LG[3] }])); }); }); C += tab(LG, T);
    H('Ce que l’on peut déjà dire', { saut: 1, av: 0 }); d.q.filter(function (q) { return q.Reponse_possible === 'Oui'; }).forEach(function (q) { L('**' + q.Question + '** ' + q.Constat); });
    H('Ce qui n’est dit qu’en partie'); d.q.filter(function (q) { return q.Reponse_possible === 'En partie'; }).forEach(function (q) { L('**' + q.Question + '** ' + q.Constat); });
    H('Ce que l’on ne sait pas encore'); d.q.filter(function (q) { return q.Reponse_possible === 'Pas encore'; }).forEach(function (q) { L('**' + q.Question + '** À réunir : ' + q.Donnee_a_reunir.charAt(0).toLowerCase() + q.Donnee_a_reunir.slice(1)); });
    H('Décisions à prendre'); L('Fixer une cible pour les indicateurs retenus.'); L('Ajouter aux formulaires : SIRET obligatoire, nombre de femmes, nombre de moins de 18 ans.'); L('Rendre le bilan systématique après versement, puis refaire cette fiche chaque année.');
    return docx(C, { pied: pages() });
  }
  return { evaluation: evaluation, zip: zip, convention: convention, rapporteur: rapporteur, rapport: rapport, annexe: annexe, deliberation: deliberation, fiches: fiches };
})();
if (typeof module !== 'undefined') module.exports = W;
