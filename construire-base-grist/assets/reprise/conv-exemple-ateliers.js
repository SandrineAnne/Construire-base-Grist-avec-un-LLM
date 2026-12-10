// SPDX-License-Identifier: EUPL-1.2
/* EXEMPLE COMPLET (cas réel, décembre 2026) : ancienne base « Suivi des participants et ateliers » -> modèle v2.
   À recopier puis adapter : bloc des correspondances fixes, lecture des tables, en-têtes H (= LIBELLÉS des colonnes
   de destination), plan des fichiers, BASCULES. Garder : clean/iso/refId/yesNo, anomalie(), toCsv, l'ordre des fichiers. */
/* ==========================================================================
   Conversion de l'ancienne base « Suivi des participants et ateliers » (fichier .grist)
   vers les fichiers CSV d'import de la nouvelle base (v2).
   Tout se passe sur le poste : aucune donnée n'est envoyée.
   Entrée : une base sql.js ouverte sur le fichier .grist.
   Sortie : { files: [{name, table, rows, csv}], anomalies: [...], stats: {...} }
   ========================================================================== */
var Reprise = (function () {
  'use strict';

  /* ---------- Correspondances fixes ---------- */
  var ATELIERS = [ /* colonne statut, colonne date, clé du catalogue */
    ['Atelier_0','Date_0','0'],['FAQ','date_FAQ','FAQ'],['Atelier_1','Date_1','1'],['Atelier_23','Date_23','23'],
    ['Atelier_2','Date_2','2'],['Atelier_3','Date_3','3'],['Atelier_3_B','date_3_B','3.B'],['Atelier_4_1','Date_4_1','4.1'],
    ['Atelier_5','Date_5','5'],['Atelier_4_2','Date_4_2','4.2'],['Atelier_5_B','Date_5_B','5.B'],['Atelier_7','Date_7','7'],
    ['Atelier_8','Date_8','8'],['Atelier_6','Date_6','6'],['Atelier_8_B','Date_8_B','8.B'],['Atelier_14_1','Date_14_1','14.1'],
    ['Atelier_14_2','Date_14_2','14.2'],['Atelier_15','Date_15','15'],['Atelier_17','Date_17','17'],['Atelier_15_B','Date_15_B','15.B'],
    ['Atelier_3_1','Date_3_1','3.1'],['Atelier_20_1','Date_20_1','20.1'],['Atelier_20_2','Date_20_2','20.2'],['Atelier_25','Date_25','25'],
    ['Atelier_24','Date_24','24'],['Atelier_13','Date_13','13'],['Atelier_4','Date_4','4'],['Atelier_14','Date_14','14'],
    ['Atelier_18','Date_18','18'],['Atelier_8_1','Date_8_1','8.1'],['Atelier_8_B2','Date_8_B2','8.B2'],['Atelier_26','Date_26','26'],
    ['Atelier_19','Date_19','19'],['Atelier_10','Date_10','10'],['Atelier_11','Date_11','11'],['Atelier_12','Date_12','12'],
    ['Atelier_9','Date_9','9'],['Atelier_20','Date_20','20'],['Atelier_9_1','Date_9_1','9.1'],['Atelier_21','Date_21','21'],
    ['Atelier_22','Date_22','22'],['Atelier_27','Date_27','27'],['Atelier_28','Date_28','28'],['Atelier_29','Date_29','29'],
    ['Atelier_30','Date_30','30'],['Atelier_31','Date_31','31'],['Atelier_32','Date_32','32']
  ];
  var CAMPAGNES = [
    ['Envoi_mail_sept_octo_23', 'Programmation sept.-oct. 2023'],
    ['Envoi_mail_programmation_Nov_Dec_23', 'Programmation nov.-déc. 2023'],
    ['Envoi_mail_sept_dev24', 'Programmation sept.-déc. 2024']
  ];
  var PRESENCES = ['Inscrit', 'Présent', 'Absent', 'Excusé'];
  /* Colonnes de l'ancienne base désormais calculées par la nouvelle base (non reprises) */
  var RECALCULEES = ['Est_inscrit','c1ere_participation','Derniere_participation','a_participe_a_un_atelier','Nombre_d_absence',
    'Verif_est_inscrit_avec_FAQ_','Verif_est_inscrit_','Verif_est_inscrit_2','Ateliers_en_2021','Ateliers_en_2022','Ateliers_en_2023'];

  /* ---------- Utilitaires ---------- */
  function clean(v) {
    if (v === null || v === undefined) return '';
    if (v instanceof Uint8Array) return '';
    if (typeof v === 'number') return Number.isInteger(v) ? String(v) : String(v);
    return String(v).replace(/[\s ]+/g, ' ').trim();
  }
  function keepLines(v) { /* texte long : on garde les retours à la ligne */
    if (v === null || v === undefined || v instanceof Uint8Array) return '';
    return String(v).replace(/\r\n?/g, '\n').replace(/[ \t ]+/g, ' ').trim();
  }
  function norm(v) {
    return clean(v).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '')
      .replace(/[’']/g, ' ').replace(/[^a-z0-9]+/g, ' ').replace(/\b(st)\b/g, 'saint').replace(/\b(ste)\b/g, 'sainte').trim();
  }
  function pad(n) { n = String(n); while (n.length < 4) n = '0' + n; return n; }
  function iso(v) {
    if (v === null || v === undefined || v === '' || v instanceof Uint8Array) return '';
    if (typeof v === 'number') {
      if (!isFinite(v) || v === 0) return '';
      var d = new Date(v * 1000);
      if (isNaN(d)) return '';
      var y = d.getUTCFullYear(); if (y < 1990 || y > 2100) return '';
      return y + '-' + ('0' + (d.getUTCMonth() + 1)).slice(-2) + '-' + ('0' + d.getUTCDate()).slice(-2);
    }
    var s = clean(v), m;
    if ((m = /^(\d{4})-(\d{2})-(\d{2})/.exec(s))) return m[1] + '-' + m[2] + '-' + m[3];
    if ((m = /^(\d{1,2})[\/.\-](\d{1,2})[\/.\-](\d{2,4})$/.exec(s))) {
      var yy = +m[3]; if (yy < 100) yy += 2000;
      var dd = new Date(Date.UTC(yy, +m[2] - 1, +m[1]));
      if (dd.getUTCMonth() !== +m[2] - 1) return '';
      return yy + '-' + ('0' + m[2]).slice(-2) + '-' + ('0' + m[1]).slice(-2);
    }
    return '';
  }
  function refId(v) { return (typeof v === 'number' && v > 0 && Number.isInteger(v)) ? v : 0; }
  function yesNo(v) { /* -> 'Oui' | 'Non' | '' | null (valeur non reconnue) */
    var n = norm(v);
    if (!n) return '';
    if (/^(oui|o|x|vrai|true|yes|1|ok|fait|faite|remis|remise|coche|envoye|envoyee)$/.test(n)) return 'Oui';
    if (/^(non|n|faux|false|no|0|aucun|aucune)$/.test(n)) return 'Non';
    return null;
  }
  function today() { var d = new Date(); return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }

  /* ---------- Lecture de la base ---------- */
  function tables(db) {
    var r = db.exec("SELECT name FROM sqlite_master WHERE type='table'");
    return r.length ? r[0].values.map(function (x) { return x[0]; }) : [];
  }
  function columns(db, t) {
    var r = db.exec('PRAGMA table_info("' + t + '")');
    return r.length ? r[0].values.map(function (x) { return x[1]; }) : [];
  }
  function readTable(db, t) {
    var st = db.prepare('SELECT * FROM "' + t + '" ORDER BY id'), out = [];
    while (st.step()) out.push(st.getAsObject());
    st.free();
    return out;
  }

  /* ---------- CSV ---------- */
  function csvCell(v) {
    if (v === null || v === undefined) return '';
    var s = typeof v === 'boolean' ? (v ? 'true' : 'false') : String(v);
    return /[",\n\r]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
  }
  function toCsv(headers, rows) {
    var lines = [headers.map(csvCell).join(',')];
    rows.forEach(function (r) { lines.push(headers.map(function (h) { return csvCell(r[h]); }).join(',')); });
    return lines.join('\r\n') + '\r\n';
  }

  /* ========================================================================
     CONVERSION
     ======================================================================== */
  function convert(db, opts) {
    opts = opts || {};
    var COORDS = opts.coords || {};
    var COORDS_NOMS = {};                         /* nom normalisé -> code INSEE, pour une commune sans code */
    Object.keys(opts.coordsNoms || {}).forEach(function (n) { COORDS_NOMS[norm(n)] = opts.coordsNoms[n]; });
    var A = [];                                     /* anomalies */
    function anomalie(niveau, categorie, ref, detail) { A.push({ niveau: niveau, categorie: categorie, ref: ref || '', detail: detail || '' }); }

    /* --- Vérification de la structure --- */
    var T = tables(db);
    var requises = ['Participants', 'Ateliers_2', 'Salles_Ateliers', 'Liste_conforme', 'Liste_COMM_CANTONS_EPCI', 'Donnees'];
    var manquantes = requises.filter(function (t) { return T.indexOf(t) < 0; });
    if (manquantes.length) throw new Error("Ce fichier n'est pas l'ancienne base attendue : table(s) introuvable(s) : " + manquantes.join(', ') +
      '. Vérifiez que vous avez choisi le fichier .grist de l\'ancienne base « Suivi des participants et ateliers ».');
    if (T.indexOf('Communes') >= 0 && T.indexOf('Inscriptions') >= 0)
      throw new Error('Ce fichier est déjà une base au nouveau format. Choisissez le fichier de l\'ancienne base.');

    var D = {};
    requises.concat(T.indexOf('Prioritaires') >= 0 ? ['Prioritaires'] : []).forEach(function (t) {
      D[t] = readTable(db, t);
      var byId = {}; D[t].forEach(function (r) { byId[r.id] = r; }); D[t].byId = byId;
    });
    var colsL = columns(db, 'Participants'), colsA = columns(db, 'Ateliers_2');
    function has(cols, c) { return cols.indexOf(c) >= 0; }
    var don = D.Donnees.byId;
    function donLabel(v, col) {                     /* Référence vers Donnees -> texte affiché */
      if (typeof v === 'number') { var id = refId(v); return id && don[id] ? clean(don[id][col]) : ''; }   /* 0 = case vide */
      return clean(v);                               /* valeur texte résiduelle (référence cassée) */
    }

    /* ---------------- 1. Communes ---------------- */
    var communeById = {}, communeByNorm = {}, communesOut = [];
    D.Liste_COMM_CANTONS_EPCI.forEach(function (r) {
      var nom = clean(r.Commune);
      if (!nom) { if (clean(r.Code_INSEE)) anomalie('À vérifier', 'Commune sans nom', 'insee ' + clean(r.Code_INSEE), 'ligne ignorée'); return; }
      var k = norm(nom);
      if (communeByNorm[k]) { communeById[r.id] = communeByNorm[k]; anomalie('Info', 'Commune en double dans la liste', nom, 'fusionnée avec la première'); return; }
      var insee = clean(r.Code_INSEE).replace(/\.0+$/, ''), siren = clean(r.SIREN_EPCI).replace(/\.0+$/, '');
      if (insee === '0') insee = '';                /* nombre vide dans Grist = 0 */
      if (siren === '0') siren = '';
      var c = COORDS[insee] || null;
      if (!c && COORDS_NOMS[k]) { c = COORDS[COORDS_NOMS[k]]; if (!insee) insee = COORDS_NOMS[k]; }
      if (!c && Object.keys(COORDS).length) anomalie('À vérifier', 'Commune sans position sur la carte', nom,
        'code INSEE « ' + (insee || 'vide') + ' » et nom non retrouvés : saisir latitude et longitude dans ⚙ Paramètres > Communes');
      var row = { 'Commune': nom, 'Code INSEE': insee, 'Commune (majuscules)': clean(r.COMMUNE_MAJ_) || nom.toUpperCase(),
        'Canton': clean(r.CANTON), 'Communauté de communes (EPCI)': clean(r.EPCI), 'SIREN EPCI': siren,
        'Secteur': clean(r.Secteurs_Commune), 'Latitude': c ? c[0] : '', 'Longitude': c ? c[1] : '' };
      communesOut.push(row); communeByNorm[k] = nom; communeById[r.id] = nom;
    });
    function communeOf(v) { var id = refId(v); return id ? (communeById[id] || '') : ''; }
    function matchCommune(txt) { return communeByNorm[norm(txt)] || ''; }

    /* ---------------- 2. Médiateurs ---------------- */
    var medByNorm = {}, medOrder = [];
    function addMed(v) { var p = clean(v); if (!p) return ''; var k = norm(p); if (!medByNorm[k]) { medByNorm[k] = p; medOrder.push(p); } return medByNorm[k]; }
    D.Donnees.forEach(function (r) { addMed(r.Mediateurs); });
    var emails = {};
    try {
      var f = db.exec("SELECT formula FROM _grist_Tables_column WHERE colId='mail_mediateur2'");
      var txt = f.length ? String(f[0].values[0][0] || '') : '', m, re = /==\s*['"]([^'"]+)['"]\s*:\s*return\s*['"]([^'"\s]+@[^'"\s]+)['"]/g;
      while ((m = re.exec(txt))) emails[norm(m[1])] = m[2];
    } catch (e) { /* pas de formule : pas de courriel */ }

    /* ---------------- 3. Volontaires ---------------- */
    var volByNorm = {}, volOrder = [];
    function addVol(v) { var p = clean(v); if (!p) return ''; var k = norm(p); if (!volByNorm[k]) { volByNorm[k] = p; volOrder.push(p); } return volByNorm[k]; }
    D.Donnees.forEach(function (r) { addVol(r.Volontaires_SC); });

    /* ---------------- 4. Catalogue ---------------- */
    var catByNorm = {}, catOut = [], catByOldId = {}, catByKey = {};
    function codeOf(intitule) {
      var m = /^atelier\s+([0-9]+(?:[.\s_]?[0-9a-z]{1,2})?)\s*[-–—:]/i.exec(intitule);
      if (m) return m[1].replace(/[\s_]/g, '.').toUpperCase();
      if (/^permanence\s+faq/i.test(intitule)) return 'FAQ';
      return '';
    }
    function addCat(intitule, them, niv) {
      var k = norm(intitule);
      if (catByNorm[k]) return catByNorm[k];
      var code = codeOf(intitule);
      catOut.push({ 'Intitulé complet': intitule, 'Code': code, 'Thématique': them || '', 'Niveau': niv || '',
        'Type': /^permanence/i.test(intitule) ? 'Permanence' : 'Atelier', "Ordre d'affichage": catOut.length + 1, 'Proposé actuellement': true });
      catByNorm[k] = intitule;
      if (code && !catByKey[code]) catByKey[code] = intitule;
      return intitule;
    }
    D.Liste_conforme.forEach(function (r) {
      var t = clean(r.Atelier_Theme);
      if (!t) return;
      catByOldId[r.id] = addCat(t, clean(r.Atelier_Thematique), clean(r.Atelier_Niveau));
    });
    function catForKey(key, why) {
      var k = String(key).toUpperCase();
      if (catByKey[k]) return catByKey[k];
      var lib = k === 'FAQ' ? 'Permanence FAQ' : 'Atelier ' + k;
      anomalie('À vérifier', 'Atelier absent du catalogue', lib, 'ajouté au catalogue (' + why + ') : complétez son intitulé dans Paramètres');
      var r = addCat(lib, '', ''); catByKey[k] = r; return r;
    }
    function catSante() {
      var found = catOut.filter(function (c) { return /\bsante\b/.test(norm(c['Intitulé complet'])); });
      if (found.length) return found[0]['Intitulé complet'];
      anomalie('À vérifier', 'Atelier absent du catalogue', 'Atelier Santé', 'ajouté au catalogue');
      return addCat('Atelier Santé', '', '');
    }

    /* ---------------- 5. Salles ---------------- */
    var salleById = {}, salleCommune = {}, sallesOut = [], salleNorm = {};
    function uniqueSalle(nom, commune) {
      var n = nom;
      if (salleNorm[norm(n)] && commune) n = nom + ' (' + commune + ')';
      var i = 2; while (salleNorm[norm(n)]) n = nom + ' (' + (commune ? commune + ' ' : '') + i++ + ')';
      salleNorm[norm(n)] = true; return n;
    }
    D.Salles_Ateliers.forEach(function (r) {
      var commune = communeOf(r.Commune_salle);
      var base = clean(r.Nom_Salle) || clean(r.Localisation_Salle);
      if (!base && !commune) return;
      if (!base) { base = 'Salle n°' + r.id; anomalie('À vérifier', 'Salle sans nom', base, 'nom provisoire donné'); }
      var nom = uniqueSalle(base, commune);
      if (nom !== base) anomalie('Info', 'Salles de même nom', base, 'renommée « ' + nom + ' » pour la distinguer');
      /* salle sans commune : traitée après les séances (commune déduite si possible) */
      salleById[r.id] = nom; salleCommune[nom] = commune;
      sallesOut.push({ 'Salle': nom, 'Adresse / localisation': clean(r.Localisation_Salle), 'Commune': commune,
        'Contact sur place': clean(r.Nom_contact_salle), 'Courriel du contact': clean(r.Mail_contact) });
    });
    var placeholder = {};
    function lieuNonPrecise(commune) {
      if (placeholder[commune]) return placeholder[commune];
      var nom = uniqueSalle('Lieu non précisé – ' + commune, '');
      placeholder[commune] = nom; salleCommune[nom] = commune;
      sallesOut.push({ 'Salle': nom, 'Adresse / localisation': '', 'Commune': commune, 'Contact sur place': '', 'Courriel du contact': '' });
      return nom;
    }

    /* ---------------- 6. participants ---------------- */
    var lCode = {}, loiOut = [], homonymes = {};
    D.Participants.forEach(function (r) {
      var code = 'L-' + pad(r.id); lCode[r.id] = code;
      var nom = clean(r.Nom);
      if (!nom) { nom = '(sans nom) ' + code; anomalie('À corriger', 'Participant sans nom', code, 'nom provisoire « ' + nom + ' »'); }
      var k = norm(nom); (homonymes[k] = homonymes[k] || []).push(code);
      var obs = keepLines(r.Observations);
      if (has(colsL, 'Inscrit_permanence_FAQ') && clean(r.Inscrit_permanence_FAQ)) obs += (obs ? '\n' : '') + '[Reprise] Inscrit permanence FAQ : ' + clean(r.Inscrit_permanence_FAQ);
      function yn(col, label) {
        if (!has(colsL, col)) return '';
        var v = col.indexOf('J_') === 0 || col === 'Je_viendrai_avec_mon_materiel' ? donLabel(r[col], 'Oui_Non') : r[col];
        var y = yesNo(v);
        if (y === null) { anomalie('À vérifier', 'Valeur Oui/Non non reconnue', code, label + ' : « ' + clean(v) + ' » recopié tel quel'); return clean(v); }
        return y;
      }
      var med = addMed(r.Mediateur);
      loiOut.push({ 'Code de reprise': code, 'Nom Prénom': nom, 'Civilité': clean(r.Civilite), "Tranche d'âge": clean(r.Tranche_d_age),
        'Commune': communeOf(r.Commune_Participant), 'Téléphone fixe': clean(r.N_Telephone_Fixe), 'Téléphone portable': clean(r.N_Telephone_Portable),
        'Courriel': clean(r.Adresse_email), 'Accord RGPD': clean(r.Accord_RGPD), 'Exclu': yn('Exclu', 'Exclu'), 'Médiateur référent': med,
        'Premier contact': iso(r.Date_PREMIER_contact), 'Dernier contact tél.': iso(r.Date_DERNIER_contact_tel),
        'Message laissé / SMS-mail reçu': keepLines(r.Mess_laisse_un_messageSMS_Mail_recu_du_Participant), 'Observations': obs,
        'A déjà une adresse mail': yn('J_ai_deja_une_adresse_mail', 'A déjà une adresse mail'),
        'Utilise régulièrement sa messagerie': yn('J_utilise_regulierement_ma_messagerie', 'Utilise sa messagerie'),
        'Viendra avec son matériel': yn('Je_viendrai_avec_mon_materiel', 'Viendra avec son matériel'),
        'Fiche de suivi remise': yn('Fiche_suivi_remise', 'Fiche de suivi remise'), 'Livret de suivi remis': yn('Livret_suivi_2022', 'Livret de suivi'),
        'Ajouté aux contacts Outlook': yn('Ajout_contact_Outlook', 'Contact Outlook') });
      if (clean(r.Commune_Participant) && !communeOf(r.Commune_Participant)) anomalie('À vérifier', 'Commune introuvable', code, 'commune du participant non retrouvée dans la liste des communes');
    });
    Object.keys(homonymes).forEach(function (k) {
      if (homonymes[k].length > 1) anomalie('À vérifier', 'Même nom sur plusieurs fiches', homonymes[k].join(' ; '), 'homonymes ou doublon : fiches gardées séparément');
    });

    /* ---------------- 7. Séances + 8. Inscriptions ---------------- */
    var seancesOut = [], insOut = [], vides = 0, partKey = {};
    D.Ateliers_2.forEach(function (r) {
      var code = 'S-' + pad(r.id);
      var parts = [];
      for (var i = 1; i <= 10; i++) {
        var pc = 'Participant_' + i, prc = 'c' + i + '_Presenteisme';
        if (!has(colsA, pc)) continue;
        parts.push({ i: i, pid: refId(r[pc]), raw: r[pc], pres: clean(r[prc]) });
      }
      var anyPart = parts.some(function (p) { return p.pid || (typeof p.raw === 'string' && clean(p.raw)); });
      if (!iso(r.Date) && !refId(r.Nom_atelier) && !refId(r.Salle) && !refId(r.Commune_Atelier) && !anyPart && !clean(r.Statut_de_l_Atelier)) { vides++; return; }

      var atelier = refId(r.Nom_atelier) ? (catByOldId[refId(r.Nom_atelier)] || '') : '';
      if (!atelier && typeof r.Nom_atelier === 'string' && clean(r.Nom_atelier)) atelier = catByNorm[norm(r.Nom_atelier)] || addCat(clean(r.Nom_atelier), '', '');
      if (!atelier) anomalie('À corriger', 'Séance sans atelier', code, 'à compléter dans Grist après l\'import');
      var date = iso(r.Date);
      if (!date) anomalie('À corriger', 'Séance sans date', code, 'à compléter dans Grist après l\'import');
      var communeS = communeOf(r.Commune_Atelier), salle = refId(r.Salle) ? (salleById[refId(r.Salle)] || '') : '';
      if (!salle && communeS) { salle = lieuNonPrecise(communeS); anomalie('Info', 'Séance sans salle', code, 'rattachée à « ' + salle + ' » pour garder sa commune'); }
      else if (!salle) anomalie('À vérifier', 'Séance sans salle ni commune', code, 'commune inconnue : choisir la salle dans Grist');
      else if (communeS && salleCommune[salle] && norm(salleCommune[salle]) !== norm(communeS))
        anomalie('À vérifier', 'Commune de la séance ≠ commune de la salle', code, 'ancienne commune « ' + communeS + ' », salle à ' + salleCommune[salle] + ' : la nouvelle base retient la commune de la salle');

      var vus = {}, nb = 0;
      parts.forEach(function (p) {
        if (!p.pid) {
          if (typeof p.raw === 'string' && clean(p.raw)) anomalie('À corriger', 'Participant non rattaché', code, 'participant ' + p.i + ' saisi en texte (« ' + clean(p.raw) + ' ») : à inscrire à la main');
          else if (p.pres) anomalie('Info', 'Présence sans participant', code, 'case ' + p.i + ' : présence « ' + p.pres + ' » sans personne, ignorée');
          return;
        }
        if (!lCode[p.pid]) { anomalie('À corriger', 'Participant introuvable', code, 'participant ' + p.i + ' : fiche n°' + p.pid + ' absente de la table participants'); return; }
        if (vus[p.pid]) { anomalie('Info', 'Participant saisi deux fois', code, lCode[p.pid] + ' : une seule inscription gardée'); return; }
        vus[p.pid] = true; nb++;
        var pres = p.pres || 'Inscrit';
        var ok = PRESENCES.filter(function (x) { return norm(x) === norm(pres); })[0];
        if (!ok) anomalie('À vérifier', 'Présence non reconnue', code, '« ' + pres + ' » recopié tel quel');
        insOut.push({ 'Séance': code, 'Participant': lCode[p.pid], 'Présence': ok || pres, 'Commentaire': '' });
        if (atelier) partKey[lCode[p.pid] + '|' + norm(atelier)] = true;
      });
      var stat = clean(r.Statut_de_l_Atelier);
      seancesOut.push({ 'Code de reprise': code, 'Date': date, 'Horaires': clean(r.Horaires), 'Atelier': atelier, 'Salle': salle,
        'Statut': stat, 'Médiateur': addMed(r.Mediateur), 'Volontaire service civique': addVol(donLabel(r.Volontaires, 'Volontaires_SC')),
        'Places': Math.max(10, nb), "Créé dans l'outil carto": yesNo(donLabel(r.Atelier_cree_outil_carto, 'Oui_Non')) || '',
        "Mis à jour après l'atelier (carto)": yesNo(donLabel(r.MAJ_post_atelier_outil_carto, 'Oui_Non')) || '',
        'Semaine prochaine': clean(r.Semaine_Prochaine), "Contact (structure d'accueil)": clean(r.Nom_du_contact),
        'Courriel du contact': clean(r.Mail_du_contact), 'Courriel du contact 2': clean(r.Mail_du_contact_2) });
    });

    /* Salles sans commune : commune la plus fréquente de leurs séances (sinon la carte ne peut pas les placer) */
    var communesDesSalles = {};
    D.Ateliers_2.forEach(function (r) {
      var nomS = refId(r.Salle) ? salleById[refId(r.Salle)] : '', cS = communeOf(r.Commune_Atelier);
      if (nomS && cS && !salleCommune[nomS]) { var m = communesDesSalles[nomS] = communesDesSalles[nomS] || {}; m[cS] = (m[cS] || 0) + 1; }
    });
    sallesOut.forEach(function (sa) {
      var m = communesDesSalles[sa['Salle']];
      if (!sa['Commune'] && m) {
        var c = Object.keys(m).sort(function (x, y) { return m[y] - m[x]; })[0];
        sa['Commune'] = c; salleCommune[sa['Salle']] = c;
        anomalie('Info', 'Commune de salle déduite des séances', sa['Salle'], 'commune « ' + c + ' » reprise des séances qui s\'y sont tenues');
      }
    });

    /* ---------------- 9. Fiches participants : souhaits et participations anciennes ---------------- */
    var souhaits = {}, souOrder = [], histo = {}, histoOrder = [], dejaVues = 0;
    function addSouhait(lc, atelier, avis) {
      var k = lc + '|' + norm(atelier);
      var s = souhaits[k];
      if (!s) { s = souhaits[k] = { 'Participant': lc, 'Atelier': atelier, 'Avis': avis, 'Prioritaire': false, 'Commune souhaitée': '',
        'Disponibilités / dates souhaitées': '', 'Commentaire': '', 'Date de la demande': '' }; souOrder.push(k); }
      else if (avis === 'Souhaite') s['Avis'] = 'Souhaite';
      return s;
    }
    function classe(label) {
      var n = norm(label);
      if (!n) return '';
      if (n.indexOf('pas inter') >= 0 || n.indexOf('pas interes') >= 0) return 'N';
      if (n.indexOf('souhait') >= 0) return 'S';
      if (n.indexOf('particip') >= 0 || n === 'present' || n === 'fait') return 'P';
      if (n.indexOf('inscrit') >= 0) return 'I';
      return '?';
    }
    function traiteStatut(r, lc, label, date, atelierFn, nomCol) {
      var c = classe(label);
      if (!c) return;
      if (c === '?') { anomalie('À vérifier', 'Statut d\'atelier non reconnu', lc, nomCol + ' : « ' + label + ' » non repris'); return; }
      var atelier = atelierFn();
      if (c === 'S') { addSouhait(lc, atelier, 'Souhaite'); return; }
      if (c === 'N') { addSouhait(lc, atelier, 'Pas intéressé'); return; }
      if (partKey[lc + '|' + norm(atelier)]) { dejaVues++; return; }   /* déjà présent dans les séances */
      var hk = norm(atelier) + '|' + (date || '');
      var h = histo[hk];
      if (!h) { h = histo[hk] = { atelier: atelier, date: date, ins: [] }; histoOrder.push(hk); }
      if (h.ins.some(function (x) { return x.lc === lc; })) return;
      h.ins.push({ lc: lc, pres: c === 'P' ? 'Présent' : 'Inscrit' });
      partKey[lc + '|' + norm(atelier)] = true;
    }
    D.Participants.forEach(function (r) {
      var lc = lCode[r.id];
      ATELIERS.forEach(function (a) {
        if (!has(colsL, a[0])) return;
        var label = donLabel(r[a[0]], 'Choix');
        if (!label) return;
        traiteStatut(r, lc, label, has(colsL, a[1]) ? iso(r[a[1]]) : '', function () { return catForKey(a[2], 'colonne ' + a[0]); }, a[0]);
      });
      if (has(colsL, 'Atelier_Sante') && clean(r.Atelier_Sante)) {
        var lab = clean(r.Atelier_Sante), dt = iso(r.Date_Atelier_Sante);
        traiteStatut(r, lc, classe(lab) === '?' ? 'A participé' : lab, dt, catSante, 'Atelier_Sante');
      }
    });
    histoOrder.forEach(function (hk, i) {
      var h = histo[hk], code = 'H-' + pad(i + 1);
      seancesOut.push({ 'Code de reprise': code, 'Date': h.date, 'Horaires': '', 'Atelier': h.atelier, 'Salle': '',
        'Statut': h.date && h.date < today() ? 'Réalisé' : 'Planifié', 'Médiateur': '', 'Volontaire service civique': '', 'Places': Math.max(10, h.ins.length),
        "Créé dans l'outil carto": '', "Mis à jour après l'atelier (carto)": '', 'Semaine prochaine': '', "Contact (structure d'accueil)": '',
        'Courriel du contact': '', 'Courriel du contact 2': '' });
      h.ins.forEach(function (x) { insOut.push({ 'Séance': code, 'Participant': x.lc, 'Présence': x.pres, 'Commentaire': 'Reprise : participation notée sur la fiche du participant' }); });
    });
    if (histoOrder.length) anomalie('Info', 'Participations anciennes sans séance', histoOrder.length + ' séance(s) H-…',
      'participations notées seulement sur les fiches participants : regroupées par atelier et par date, sans salle');

    /* ---------------- Liste prioritaire ---------------- */
    if (D.Prioritaires) D.Prioritaires.forEach(function (r) {
      var pid = refId(r.Nom), lc = lCode[pid];
      if (!lc) { if (clean(r.Themes) || clean(r.Villes) || clean(r.Commentaires)) anomalie('À corriger', 'Liste prioritaire : personne introuvable', 'ligne ' + r.id, 'ligne non reprise'); return; }
      var themes = clean(r.Themes), trouves = [], reste = [];
      themes.split(/[,;\/+\n]|\s+et\s+/i).map(clean).filter(Boolean).forEach(function (t) {
        var nt = norm(t), lib = '';
        if (catByNorm[nt]) lib = catByNorm[nt];
        else if (/faq/.test(nt)) lib = catByKey.FAQ || '';
        else {
          var m = /(?:^|\s)(\d{1,2}(?:[.\s_]?(?:\d{1,2}|b2?))?)(?:\s|$)/i.exec(nt.replace(/^atelier\s+/, ' '));
          if (m) lib = catByKey[m[1].replace(/[\s_]/g, '.').toUpperCase()] || '';
          if (!lib && nt.length >= 5) {
            var c = catOut.filter(function (x) { return norm(x['Intitulé complet']).indexOf(nt) >= 0; });
            if (c.length === 1) lib = c[0]['Intitulé complet'];
          }
        }
        if (lib) trouves.push(lib); else reste.push(t);
      });
      var villes = clean(r.Villes), commune = villes ? matchCommune(villes) : '';
      var dispo = typeof r.Dates === 'number' ? iso(r.Dates) : (r.Dates instanceof Uint8Array ? '' : clean(r.Dates));
      var comm = [];
      if (clean(r.Commentaires)) comm.push(keepLines(r.Commentaires));
      if (reste.length) comm.push('Thème(s) non reconnu(s) : ' + reste.join(', '));
      if (villes && !commune) comm.push('Villes : ' + villes);
      if (reste.length) anomalie('À vérifier', 'Liste prioritaire : thème non reconnu', lc, '« ' + reste.join(', ') + ' » gardé en commentaire');
      (trouves.length ? trouves : ['']).forEach(function (lib) {
        var s = addSouhait(lc, lib, 'Souhaite');
        s['Prioritaire'] = true;
        if (commune) s['Commune souhaitée'] = commune;
        if (dispo) s['Disponibilités / dates souhaitées'] = dispo;
        if (comm.length) s['Commentaire'] = comm.join(' — ');
      });
    });
    var souOut = souOrder.map(function (k) { return souhaits[k]; });

    /* ---------------- 10. Envois de mails ---------------- */
    var envOut = [];
    D.Participants.forEach(function (r) {
      CAMPAGNES.forEach(function (c) {
        if (!has(colsL, c[0])) return;
        var v = r[c[0]], t = clean(v);
        if (!t) return;
        var y = yesNo(t), d = typeof v === 'number' ? iso(v) : iso(t);
        if (y === 'Non') return;
        var mode = /sms/i.test(t) ? 'SMS' : (/courrier|papier|poste/i.test(t) ? 'Courrier' : 'Mail');
        if (y === null && !d && mode === 'Mail') anomalie('Info', 'Envoi : valeur libre', lCode[r.id], c[1] + ' : « ' + t + ' » compté comme envoyé par mail');
        envOut.push({ 'Campagne': c[1], 'Participant': lCode[r.id], "Date d'envoi": d, 'Mode': mode });
      });
    });

    /* ---------------- Colonnes non reprises (information) ---------------- */
    RECALCULEES.forEach(function (c) {
      if (!has(colsL, c)) return;
      var n = D.Participants.filter(function (r) { var v = r[c]; return v !== null && v !== '' && v !== 0 && !(v instanceof Uint8Array && !v.length); }).length;
      if (n) anomalie('Info', 'Colonne recalculée par la nouvelle base', c, n + ' valeur(s) non reprises : la nouvelle base les recalcule');
    });
    ['Type_materiels', 'Jours_de_dispo'].forEach(function (c) {
      var n = D.Donnees.filter(function (r) { return clean(r[c]); }).length;
      if (n) anomalie('Info', 'Liste non reprise', 'Donnees.' + c, n + ' valeur(s) : liste non utilisée dans la nouvelle base');
    });
    if (vides) anomalie('Info', 'Lignes vides ignorées', 'Ateliers_2', vides + ' ligne(s) entièrement vide(s)');
    sallesOut.forEach(function (sa) { if (!sa['Commune']) anomalie('À vérifier', 'Salle sans commune', sa['Salle'], 'ni commune ni séance pour la déduire : ses séances n\'apparaîtront pas sur la carte'); });

    /* ---------------- Fichiers ---------------- */
    var medOut = medOrder.map(function (p) { return { 'Prénom': p, 'Nom': '', 'Courriel': emails[norm(p)] || '', 'Actif': true }; });
    var volOut = volOrder.map(function (p) { return { 'Volontaire service civique': p, 'Actif': true }; });
    var H = {
      Communes: ['Commune', 'Code INSEE', 'Commune (majuscules)', 'Canton', 'Communauté de communes (EPCI)', 'SIREN EPCI', 'Secteur', 'Latitude', 'Longitude'],
      Mediateurs: ['Prénom', 'Nom', 'Courriel', 'Actif'],
      Volontaires: ['Volontaire service civique', 'Actif'],
      Catalogue: ['Intitulé complet', 'Code', 'Thématique', 'Niveau', 'Type', "Ordre d'affichage", 'Proposé actuellement'],
      Salles: ['Salle', 'Adresse / localisation', 'Commune', 'Contact sur place', 'Courriel du contact'],
      Participants: ['Code de reprise', 'Nom Prénom', 'Civilité', "Tranche d'âge", 'Commune', 'Téléphone fixe', 'Téléphone portable', 'Courriel', 'Accord RGPD', 'Exclu',
        'Médiateur référent', 'Premier contact', 'Dernier contact tél.', 'Message laissé / SMS-mail reçu', 'Observations', 'A déjà une adresse mail',
        'Utilise régulièrement sa messagerie', 'Viendra avec son matériel', 'Fiche de suivi remise', 'Livret de suivi remis', 'Ajouté aux contacts Outlook'],
      Seances: ['Code de reprise', 'Date', 'Horaires', 'Atelier', 'Salle', 'Statut', 'Médiateur', 'Volontaire service civique', 'Places', "Créé dans l'outil carto",
        "Mis à jour après l'atelier (carto)", 'Semaine prochaine', "Contact (structure d'accueil)", 'Courriel du contact', 'Courriel du contact 2'],
      Inscriptions: ['Séance', 'Participant', 'Présence', 'Commentaire'],
      Souhaits: ['Participant', 'Atelier', 'Avis', 'Prioritaire', 'Commune souhaitée', 'Disponibilités / dates souhaitées', 'Commentaire', 'Date de la demande'],
      Envois_mail: ['Campagne', 'Participant', "Date d'envoi", 'Mode']
    };
    var plan = [
      ['01_Communes.csv', 'Communes', communesOut], ['02_Mediateurs.csv', 'Mediateurs', medOut], ['03_Volontaires.csv', 'Volontaires', volOut],
      ['04_Catalogue.csv', 'Catalogue', catOut], ['05_Salles.csv', 'Salles', sallesOut], ['06_Participants.csv', 'Participants', loiOut],
      ['07_Seances.csv', 'Seances', seancesOut], ['08_Inscriptions.csv', 'Inscriptions', insOut], ['09_Souhaits.csv', 'Souhaits', souOut],
      ['10_Envois_mail.csv', 'Envois_mail', envOut]
    ];
    var BASCULES = { Inscriptions: 'Séance et Participant : afficher « Code de reprise »', Souhaits: 'Participant : afficher « Code de reprise »',
      Envois_mail: 'Participant : afficher « Code de reprise »' };
    var files = plan.map(function (p) { return { name: p[0], table: p[1], rows: p[2].length, csv: toCsv(H[p[1]], p[2]), bascule: BASCULES[p[1]] || '' }; });
    var niveaux = { 'À corriger': 0, 'À vérifier': 1, 'Info': 2 };
    A.sort(function (a, b) { return niveaux[a.niveau] - niveaux[b.niveau] || a.categorie.localeCompare(b.categorie, 'fr'); });
    return { files: files, anomalies: A,
      stats: { kpis: [['Fiches participants', D.Participants.length], ['Séances', D.Ateliers_2.length - vides]], anciens: { participants: D.Participants.length, seances: D.Ateliers_2.length - vides, salles: D.Salles_Ateliers.length, communes: D.Liste_COMM_CANTONS_EPCI.length },
               historiques: histoOrder.length, dejaVues: dejaVues, sansCoord: communesOut.filter(function (c) { return c.Latitude === ''; }).length } };
  }

  function anomaliesCsv(A) {
    return toCsv(['Niveau', 'Catégorie', 'Référence', 'Détail'], A.map(function (a) { return { 'Niveau': a.niveau, 'Catégorie': a.categorie, 'Référence': a.ref, 'Détail': a.detail }; }));
  }

  return { convert: convert, anomaliesCsv: anomaliesCsv, _norm: norm, _iso: iso };
})();
if (typeof module !== 'undefined') module.exports = Reprise;
