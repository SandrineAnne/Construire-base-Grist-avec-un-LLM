// SPDX-License-Identifier: EUPL-1.2
/* Contrôles de la structure du fichier : ce qui fait qu'Excel « répare » ou refuse d'ouvrir un classeur.
 * RG-03 (gravité et catégorie), RG-06 (correction automatique seulement si une seule lecture est possible). */
(function (racine) {
  'use strict';
  const DX = racine.DX || (racine.DX = {});
  const X = () => DX.xml;
  const B = () => DX.base;
  const CAT = { fichier: 'Fichier et structure', liens: 'Liens et noms' };

  function controlerFeuilles(ctx) {
    const verrou = X().premier(ctx.classeur.racineClasseur, 'workbookProtection');
    if (verrou && /^(1|true)$/.test(verrou.getAttribute('lockStructure') || '')) ctx.ajouter({ code: 'CLASSEUR-PROTEGE', gravite: 'mineur', categorie: CAT.fichier, titre: 'Structure du classeur protégée', detail: 'On ne peut pas ajouter, déplacer, renommer ni réafficher d’onglet tant que cette protection est en place.', consigne: 'Onglet Révision > Protéger le classeur (cliquer de nouveau pour la retirer).', correction: { type: 'deprotection-classeur', risque: 'a-valider', libelle: 'Retirer la protection de la structure du classeur (seulement si vous avez le droit de modifier ce fichier)' } });
    for (const f of ctx.classeur.feuilles) {
      const vide = ![...f.cellules.values()].some(B().estRemplie);
      if (f.etat === 'veryHidden') {
        ctx.ajouter({ code: 'FEUILLE-TRES-MASQUEE', gravite: 'important', categorie: CAT.fichier, feuille: f.nom, titre: 'Feuille « très masquée »', detail: 'Cette feuille est invisible dans Excel et ne peut pas être réaffichée par le clic droit habituel : elle peut contenir des données ou des calculs que personne ne voit.', consigne: 'Demander à l’auteur du fichier ce que contient cette feuille ; elle ne se réaffiche qu’avec l’éditeur de macros (Alt + F11).' });
      } else if (f.etat === 'hidden') {
        ctx.ajouter({ code: 'FEUILLE-MASQUEE', gravite: 'mineur', categorie: CAT.fichier, feuille: f.nom, titre: 'Feuille masquée', detail: 'Cette feuille est masquée : vérifiez qu’elle doit bien l’être, car ses données peuvent alimenter des calculs.', consigne: 'Clic droit sur un onglet > Afficher… pour la réafficher et la contrôler.' });
      }
      if (vide) ctx.ajouter({ code: 'FEUILLE-VIDE', gravite: 'mineur', categorie: CAT.fichier, feuille: f.nom, titre: 'Feuille vide', detail: 'Cette feuille ne contient aucune donnée.', consigne: 'Supprimer la feuille si elle est inutile (clic droit sur l’onglet > Supprimer).' });
      if (X().premier(f.racine, 'sheetProtection')) ctx.ajouter({ code: 'FEUILLE-PROTEGEE', gravite: 'mineur', categorie: CAT.fichier, feuille: f.nom, titre: 'Feuille protégée', detail: 'La feuille est protégée : les corrections à faire à la main demandent d’abord de lever la protection.', consigne: 'Onglet Révision > Ôter la protection de la feuille.', correction: { type: 'deprotection', risque: 'a-valider', libelle: 'Retirer la protection de la feuille (seulement si vous avez le droit de modifier ce fichier)' } });
    }
  }

  /** Lignes et cellules dans un ordre ou avec des références qu'Excel n'accepte pas. */
  function controlerOrdre(ctx) {
    for (const f of ctx.classeur.feuilles) {
      if (f.doublonsLignes.length) {
        ctx.ajouter({ code: 'LIGNES-DESORDRE', gravite: 'critique', categorie: CAT.fichier, feuille: f.nom, titre: 'Lignes en double ou dans le désordre', detail: 'Le fichier déclare plusieurs fois la même ligne ou des lignes dans le désordre : Excel propose alors de « réparer » le fichier.', cellules: f.doublonsLignes.slice(0, 200).map((r) => ({ ref: 'Ligne ' + r, avant: 'déclarée plusieurs fois ou dans le désordre' })), correction: { type: 'ordre-cellules', risque: 'sur', libelle: 'Remettre les lignes et cellules en ordre' } });
      }
      const mauvaises = [...f.cellulesDesordre, ...f.doublonsCellules, ...f.refsIncoherentes];
      if (mauvaises.length) {
        ctx.ajouter({ code: 'CELLULES-DESORDRE', gravite: 'critique', categorie: CAT.fichier, feuille: f.nom, titre: 'Cellules en double ou mal rangées', detail: 'Des cellules sont déclarées deux fois, dans le désordre ou dans la mauvaise ligne : Excel propose de « réparer » le fichier et peut supprimer des valeurs.', cellules: [...new Set(mauvaises)].slice(0, 500).map((r) => ({ ref: r, avant: 'cellule mal rangée ou en double' })), correction: { type: 'ordre-cellules', risque: 'sur', libelle: 'Remettre les lignes et cellules en ordre (en cas de doublon, la dernière valeur est gardée)' } });
      }
    }
  }

  /** Index de style, de texte partagé ou valeur qui n'existent pas : cause classique du message « Excel a rencontré un problème ». */
  function controlerIndex(ctx) {
    const nbXfs = ctx.classeur.styles.nbXfs;
    for (const f of ctx.classeur.feuilles) {
      const styles = []; const chaines = []; const illisibles = [];
      for (const c of f.cellules.values()) {
        if (nbXfs && c.s >= nbXfs) styles.push(c);
        if (c.genre === 'ss-invalide') chaines.push(c);
        if (c.genre === 'invalide') illisibles.push(c);
      }
      if (styles.length) ctx.ajouter({ code: 'STYLE-INVALIDE', gravite: 'critique', categorie: CAT.fichier, feuille: f.nom, titre: 'Mise en forme introuvable', detail: 'Des cellules demandent une mise en forme qui n’existe pas dans le fichier : Excel le « répare ».', cellules: styles.slice(0, 500).map((c) => ctx.item(c, { apres: 'mise en forme standard' })), correction: { type: 'style-invalide', risque: 'sur', libelle: 'Remettre la mise en forme standard sur ces cellules' } });
      if (chaines.length) ctx.ajouter({ code: 'TEXTE-INTROUVABLE', gravite: 'critique', categorie: CAT.fichier, feuille: f.nom, titre: 'Texte introuvable dans le fichier', detail: 'Ces cellules renvoient vers un texte qui n’existe plus dans le fichier : le contenu d’origine est perdu et Excel « répare » le fichier.', cellules: chaines.slice(0, 500).map((c) => ctx.item(c, { apres: '(vide)', action: 'Ressaisir le texte d’origine (si vous le retrouvez dans une ancienne version du fichier).' })), correction: { type: 'chaine-invalide', risque: 'sur', libelle: 'Vider ces cellules pour que le fichier s’ouvre sans réparation' } });
      if (illisibles.length) ctx.ajouter({ code: 'VALEUR-ILLISIBLE', gravite: 'critique', categorie: CAT.fichier, feuille: f.nom, titre: 'Valeur illisible dans une cellule numérique', detail: 'Ces cellules sont déclarées comme des nombres mais contiennent autre chose : Excel « répare » le fichier.', cellules: illisibles.slice(0, 500).map((c) => ctx.item(c, { apres: 'texte conservé' })), correction: { type: 'valeur-illisible', risque: 'sur', libelle: 'Les enregistrer comme du texte (rien n’est perdu)' } });
    }
  }

  function controlerDimension(ctx) {
    for (const f of ctx.classeur.feuilles) {
      if (!f.dimension) continue;
      const refs = [...f.cellules.values()];
      let attendu = 'A1';
      if (refs.length) {
        const r = refs.map((c) => c.row); const k = refs.map((c) => c.col);
        const a = X().refDe(X().minDe(r), X().minDe(k)); const b = X().refDe(X().maxDe(r), X().maxDe(k));
        attendu = a === b ? a : a + ':' + b;
      }
      const declare = f.dimension.replace(/\$/g, '');
      if (declare !== attendu && !(attendu.indexOf(':') < 0 && declare === attendu + ':' + attendu)) {
        ctx.ajouter({ code: 'DIMENSION-FAUSSE', gravite: 'mineur', categorie: CAT.fichier, feuille: f.nom, titre: 'Étendue de la feuille mal déclarée', detail: 'Le fichier annonce la plage ' + declare + ' alors que les cellules occupent ' + attendu + ' : Ctrl + Fin et l’impression peuvent alors se tromper.', cellules: [{ ref: declare, avant: 'plage annoncée', apres: attendu }], correction: { type: 'dimension', risque: 'sur', libelle: 'Recalculer l’étendue de la feuille' } });
      }
      const videsFormates = [...f.lignes.values()].filter((l) => l.cellules.length && !l.cellules.some(B().estRemplie)).length;
      if (videsFormates > ctx.seuils.maxLignesVidesFormatees) {
        ctx.ajouter({ code: 'LIGNES-VIDES-FORMATEES', gravite: 'mineur', categorie: CAT.fichier, feuille: f.nom, titre: 'Beaucoup de lignes vides mises en forme', detail: videsFormates + ' lignes sont vides mais enregistrées avec une mise en forme : le fichier est plus lourd et plus lent que nécessaire.', consigne: 'Sélectionner les lignes vides sous les données (Ctrl + Maj + Flèche bas), clic droit > Supprimer (ou utiliser la tuile « Alléger »), puis enregistrer.' });
      }
    }
  }

  function chevauche(a, b) { return a.c1 <= b.c2 && b.c1 <= a.c2 && a.r1 <= b.r2 && b.r1 <= a.r2; }

  function controlerFusions(ctx) {
    for (const f of ctx.classeur.feuilles) {
      if (f.fusions.length > 3000) continue; // trop de fusions : contrôle sauté, annoncé par le nombre élevé lui-même
      const triees = f.fusions.slice().sort((a, b) => a.r1 - b.r1);
      const chevauchantes = [];
      for (let i = 0; i < triees.length; i++) {
        for (let j = i + 1; j < triees.length && triees[j].r1 <= triees[i].r2; j++) {
          if (chevauche(triees[i], triees[j])) chevauchantes.push(triees[j]);
        }
      }
      if (chevauchantes.length) {
        ctx.ajouter({ code: 'FUSION-CHEVAUCHANTE', gravite: 'critique', categorie: CAT.fichier, feuille: f.nom, titre: 'Cellules fusionnées qui se chevauchent', detail: 'Deux fusions occupent les mêmes cellules : Excel « répare » le fichier en supprimant des fusions.', cellules: chevauchantes.map((m) => ({ ref: m.ref, avant: 'fusion qui chevauche une autre', apres: 'fusion retirée' })), correction: { type: 'fusion-chevauchante', risque: 'a-valider', libelle: 'Retirer la fusion en trop (la première est gardée)' } });
      }
    }
  }

  function decoderNomTable(nom) {
    return String(nom).replace(/_x([0-9A-Fa-f]{4})_/g, (m, h) => String.fromCharCode(parseInt(h, 16)));
  }

  /** Tableau Excel dont un titre de colonne ne correspond plus à la cellule d'en-tête : Excel supprime alors le tableau. */
  function controlerTables(ctx) {
    for (const f of ctx.classeur.feuilles) {
      for (const t of f.tables) {
        if (!t.ref || t.lignesEntete === 0) continue;
        const [a, b] = t.ref.split(':'); const p1 = X().analyserRef(a); const p2 = X().analyserRef(b || a);
        if (!p1 || !p2) continue;
        const ecarts = []; const vus = new Map();
        t.colonnes.forEach((col, i) => {
          const cel = B().celluleEn(f, p1.row, p1.col + i);
          const texteCel = cel && (cel.genre === 'texte' || (cel.genre === 'nombre' && !cel.estDate)) ? String(cel.valeur) : '';
          const nom = decoderNomTable(col.nom);
          if (texteCel !== nom) ecarts.push({ ref: X().refDe(p1.row, p1.col + i), avant: texteCel ? '« ' + texteCel + ' »' : '(vide)', apres: '« ' + nom + ' » dans le tableau « ' + t.nom + ' »' , note: 'tableau ' + t.nom });
          const cle = nom.toLowerCase();
          if (vus.has(cle)) ecarts.push({ ref: X().refDe(p1.row, p1.col + i), avant: 'titre en double : « ' + nom + ' »', apres: '(à renommer à la main)', manuel: true });
          vus.set(cle, true);
        });
        const aCorriger = ecarts.filter((e) => !e.manuel);
        if (aCorriger.length) {
          ctx.ajouter({ code: 'TABLEAU-ENTETES', gravite: 'critique', categorie: CAT.fichier, feuille: f.nom, titre: 'Tableau « ' + t.nom + ' » : titres de colonnes incohérents', detail: 'Le nom d’une colonne du tableau diffère du texte de la cellule d’en-tête : Excel supprime alors le tableau lors de l’ouverture.', cellules: aCorriger, correction: { type: 'tableau-entetes', risque: 'sur', libelle: 'Aligner le nom des colonnes du tableau sur les cellules d’en-tête', donnees: { tableau: t.chemin } } });
        }
        const doubles = ecarts.filter((e) => e.manuel);
        if (doubles.length) ctx.ajouter({ code: 'TABLEAU-DOUBLON', gravite: 'critique', categorie: CAT.fichier, feuille: f.nom, titre: 'Tableau « ' + t.nom + ' » : deux colonnes portent le même titre', detail: 'Un tableau Excel exige des titres de colonnes tous différents.', cellules: doubles, consigne: 'Renommer l’un des deux titres dans la cellule d’en-tête.' });
      }
    }
  }

  function formulesLiees(ctx) {
    const liees = [];
    for (const f of ctx.classeur.feuilles) {
      for (const c of f.cellules.values()) {
        if (c.formule && /\[\d+\]/.test(c.formule.texte)) liees.push({ f, c });
      }
    }
    return liees;
  }

  function controlerLiens(ctx) {
    const cl = ctx.classeur;
    if (cl.liensExternes.length) {
      const liees = formulesLiees(ctx);
      const nomsLies = cl.nomsDefinis.filter((n) => /\[\d+\]/.test(n.ref));
      const cibles = cl.liensExternes.map((l) => l.cible || '(adresse inconnue)').slice(0, 5).join(' ; ');
      const corrigeable = nomsLies.length === 0;
      ctx.ajouter({
        code: 'LIEN-EXTERNE', gravite: 'important', categorie: CAT.liens, feuille: null,
        titre: 'Liaison vers ' + cl.liensExternes.length + ' autre(s) classeur(s)',
        detail: 'Le fichier va chercher des valeurs dans : ' + cibles + '. Si ces fichiers sont déplacés ou absents, les chiffres ne se mettent plus à jour et Excel affiche un message d’alerte à l’ouverture.',
        cellules: liees.slice(0, 2000).map(({ f, c }) => ({ ref: c.ref, feuille: f.nom, avant: B().afficherCellule(cl, c), apres: 'valeur seule, sans liaison' })),
        correction: corrigeable ? { type: 'liens-valeurs', risque: 'a-valider', libelle: 'Remplacer ces formules par leurs valeurs et supprimer la liaison (les chiffres actuels sont gardés)' } : null,
        consigne: corrigeable ? '' : 'Des noms définis utilisent la liaison : Données > Modifier les liens > Rompre la liaison, après avoir contrôlé les noms (Formules > Gestionnaire de noms).',
      });
    }
    const casses = cl.nomsDefinis.filter((n) => /#REF!/.test(n.ref));
    if (casses.length) {
      const toutesFormules = [];
      for (const f of cl.feuilles) for (const c of f.cellules.values()) if (c.formule) toutesFormules.push(c.formule.texte);
      const texteFormules = toutesFormules.join('\n').toLowerCase();
      const items = casses.map((n) => {
        const utilise = texteFormules.indexOf(n.nom.toLowerCase()) >= 0;
        return { ref: 'Nom « ' + n.nom + ' »', avant: n.ref, apres: utilise ? '(utilisé dans des formules : à reprendre à la main)' : 'nom supprimé', nom: n.nom, utilise, action: 'Formules > Gestionnaire de noms : corriger ou supprimer le nom « ' + n.nom + ' ».' };
      });
      ctx.ajouter({ code: 'NOM-CASSE', gravite: 'important', categorie: CAT.liens, feuille: null, titre: 'Noms définis qui pointent vers des cellules supprimées', detail: 'Ces noms renvoient à #REF! : toute formule qui les utilise est fausse.', cellules: items, correction: items.some((i) => !i.utilise) ? { type: 'noms-casses', risque: 'sur', libelle: 'Supprimer les noms cassés qui ne servent à aucune formule' } : null });
    }
    for (const f of cl.feuilles) {
      const hyp = X().premier(f.racine, 'hyperlinks');
      const locaux = [];
      for (const h of X().enfants(hyp, 'hyperlink')) {
        const rel = f.rels.get(DX.lecture.attrLocal(h, 'id'));
        if (rel && rel.externe && /^(file:|[A-Za-z]:\\|\\\\|\.\.[\\/])/.test(rel.cible)) locaux.push({ ref: h.getAttribute('ref'), avant: rel.cible, action: 'Remplacer ce lien par une adresse accessible à tous (SharePoint, lecteur réseau) ou le supprimer.' });
      }
      if (locaux.length) ctx.ajouter({ code: 'LIEN-LOCAL', gravite: 'mineur', categorie: CAT.liens, feuille: f.nom, titre: 'Liens vers un fichier de votre disque', detail: 'Ces liens pointent vers un dossier de l’ordinateur de l’auteur : ils ne fonctionneront pas chez un collègue.', cellules: locaux.slice(0, 500) });
    }
  }

  function controlerClasseur(ctx) {
    const cl = ctx.classeur;
    if (cl.calculManuel) ctx.ajouter({ code: 'CALCUL-MANUEL', gravite: 'important', categorie: CAT.fichier, titre: 'Calcul en mode manuel', detail: 'Excel ne recalcule pas les formules tout seul : les chiffres affichés peuvent être périmés.', correction: { type: 'calcul-auto', risque: 'a-valider', libelle: 'Repasser en calcul automatique' }, consigne: 'Formules > Options de calcul > Automatique.' });
    if (cl.date1904) ctx.ajouter({ code: 'DATES-1904', gravite: 'mineur', categorie: CAT.fichier, titre: 'Dates en « système 1904 »', detail: 'Ce classeur compte les dates à partir de 1904 : en copiant des dates vers un autre classeur, elles se décalent de 4 ans et 1 jour.', consigne: 'À connaître avant de copier des dates vers un autre fichier (Fichier > Options > Options avancées).' });
    if (cl.aMacros) ctx.ajouter({ code: 'MACROS', gravite: 'mineur', categorie: CAT.fichier, titre: 'Le classeur contient des macros', detail: 'Les macros sont conservées telles quelles à l’export (non analysées). Enregistrez le fichier corrigé en .xlsm.', consigne: '' });
    const n = cl.styles.nbXfs;
    if (n >= ctx.seuils.maxStylesAlerte) ctx.ajouter({ code: 'STYLES-NOMBREUX', gravite: n >= ctx.seuils.maxStylesCritique ? 'critique' : 'important', categorie: CAT.fichier, titre: n + ' mises en forme différentes dans le fichier', detail: 'Excel est limité à environ 64 000 mises en forme : au-delà il refuse d’en ajouter, ou répare le fichier. Les copier-coller depuis plusieurs sources les multiplient.', consigne: 'Onglet Accueil ou Données > « Inspecter le classeur », ou copier les feuilles utiles dans un nouveau classeur en « Collage spécial > Valeurs et formats de nombres ».' });
  }

  function plageLignes(lignes) {
    const res = []; let debut = lignes[0]; let prec = lignes[0];
    for (let i = 1; i <= lignes.length; i++) {
      if (lignes[i] !== prec + 1) { res.push(debut === prec ? String(debut) : debut + ' à ' + prec); debut = lignes[i]; }
      prec = lignes[i];
    }
    return res;
  }

  function controlerVisibilite(ctx) {
    for (const f of ctx.classeur.feuilles) {
      const masquees = [...f.lignes.values()].filter((l) => l.masquee && l.cellules.some(B().estRemplie)).map((l) => l.row).sort((a, b) => a - b);
      const filtre = X().premier(f.racine, 'autoFilter');
      const filtreActif = !!filtre && X().enfants(filtre, 'filterColumn').length > 0;
      if (masquees.length) {
        ctx.ajouter({ code: 'LIGNES-MASQUEES', gravite: 'mineur', categorie: CAT.fichier, feuille: f.nom, titre: masquees.length + ' ligne(s) masquée(s) contenant des données', detail: 'Les lignes ' + plageLignes(masquees).join(', ') + ' sont masquées' + (filtreActif ? ' (filtre actif)' : '') + ' : les totaux visibles à l’écran peuvent différer des vrais totaux.', cellules: masquees.slice(0, 500).map((r) => ({ ref: 'Ligne ' + r, avant: 'masquée', action: 'Vérifier qu’elle doit rester masquée (sélectionner les lignes voisines, clic droit > Afficher).' })) });
      } else if (filtreActif) {
        ctx.ajouter({ code: 'FILTRE-ACTIF', gravite: 'mineur', categorie: CAT.fichier, feuille: f.nom, titre: 'Un filtre est actif', detail: 'Un filtre est enregistré dans la feuille : certaines lignes peuvent être cachées sans que cela se voie.', consigne: 'Données > Effacer (dans le groupe Trier et filtrer) pour tout réafficher.' });
      }
      if (f.colonnesMasquees.length) ctx.ajouter({ code: 'COLONNES-MASQUEES', gravite: 'mineur', categorie: CAT.fichier, feuille: f.nom, titre: 'Colonne(s) masquée(s)', detail: 'Des colonnes sont masquées : elles peuvent contenir des données ou des calculs qui alimentent le reste.', cellules: f.colonnesMasquees.slice(0, 100).map((m) => ({ ref: 'Colonne ' + X().indexVersCol(m.min) + (m.max > m.min ? ' à ' + X().indexVersCol(Math.min(m.max, 16384)) : ''), avant: 'masquée', action: 'Vérifier qu’elle doit rester masquée (sélectionner les colonnes voisines, clic droit > Afficher).' })) });
    }
  }

  function controlerReglesCassees(ctx) {
    for (const f of ctx.classeur.feuilles) {
      const cassees = [];
      const dv = X().premier(f.racine, 'dataValidations');
      for (const v of X().enfants(dv, 'dataValidation')) {
        if (X().enfants(v).some((e) => /#REF!/.test(e.textContent))) cassees.push({ ref: v.getAttribute('sqref') || '', avant: 'liste de validation cassée (#REF!)', action: 'Données > Validation des données : reprendre la source de la liste.' });
      }
      for (const cf of X().enfants(f.racine, 'conditionalFormatting')) {
        for (const r of X().enfants(cf, 'cfRule')) {
          if (X().enfants(r, 'formula').some((e) => /#REF!/.test(e.textContent))) cassees.push({ ref: cf.getAttribute('sqref') || '', avant: 'mise en forme conditionnelle cassée (#REF!)', action: 'Accueil > Mise en forme conditionnelle > Gérer les règles : corriger ou supprimer la règle.' });
        }
      }
      if (cassees.length) ctx.ajouter({ code: 'REGLE-CASSEE', gravite: 'mineur', categorie: CAT.liens, feuille: f.nom, titre: 'Règles de validation ou de mise en forme cassées', detail: 'Ces règles pointent vers des cellules supprimées (#REF!) et ne fonctionnent plus.', cellules: cassees.slice(0, 200) });
    }
  }

  /** Générateur : une pause possible après chaque contrôle (l'analyse asynchrone en profite pour rendre la main). */
  function* genererStructure(ctx) {
    for (const controle of [controlerFeuilles, controlerOrdre, controlerIndex, controlerDimension, controlerFusions,
      controlerTables, controlerLiens, controlerClasseur, controlerVisibilite, controlerReglesCassees]) {
      controle(ctx); yield;
    }
  }
  function analyserStructure(ctx) { for (const _ of genererStructure(ctx)); }

  DX.analyseStructure = { analyserStructure, genererStructure, plageLignes };
})(typeof globalThis !== 'undefined' ? globalThis : this);
