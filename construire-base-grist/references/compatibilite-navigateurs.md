# Compatibilité navigateurs : Edge, Chrome, Firefox, Safari, y compris anciens

## Ce qui s'est passé sur un cas réel (novembre 2026)
Dans l'instance auto-hébergée d'une collectivité, le widget d'analyse des rapports a d'abord échoué avec « Iterator is not defined », puis « Promise.withResolvers is not a function ». Le navigateur des postes ne connaît pas plusieurs fonctions récentes dont pdf.js 6 a besoin. Tout fonctionne après le correctif ci-dessous.

## Diagnostic
En retirant une à une une vingtaine de fonctions récentes et en relançant la lecture d'un PDF (Node, `delete …` avant l'import de pdf.js), celles qui manquent à pdf.js 6.5.438 « legacy » sont : `Promise.withResolvers`, `Array.prototype.toSorted`, `Array.prototype.at`, `structuredClone` ; la version standard exige en plus `Iterator`.

## Correctif à appliquer d'office à tout widget qui charge pdf.js (ou une bibliothèque récente)
1. **Version « legacy »** de pdf.js : `…/pdfjs-dist@6.5.438/legacy/build/pdf.min.mjs` et `pdf.worker.min.mjs`.
2. **Compléments** : insérer `assets/complements-navigateurs.js` dans un `<script>` placé avant tout autre code (ils ne font rien si la fonction existe déjà). Attention : `structuredClone(v, options)` reçoit un second argument à ignorer.
3. **Moteur dans la page** : les compléments ne s'appliquent pas à un « worker » séparé ; charger le moteur dans la page :
   ```js
   const lib = await import(PDFJS);
   globalThis.pdfjsWorker = await import(PDFJS_WORKER);   // moteur exécuté dans la page
   lib.GlobalWorkerOptions.workerSrc = PDFJS_WORKER;
   ```
4. **Tester** en navigateur ancien simulé : `scripts/tester_widget.py … --ancien` (injecte `assets/navigateur_ancien.js`).

Leaflet 1.9.4 (carte) fonctionne sur ces navigateurs.

## Tous les moteurs
- Ne pas utiliser d'expressions régulières à « lookbehind » (`(?<=…)`, `(?<!…)`) : refusées par les Safari antérieurs à 16.4. Les modèles n'en contiennent plus (recherche en avant uniquement).
- Tester chaque widget sur les trois moteurs : `scripts/tester_widget.py widget.html donnees.json --navigateur chromium` (Edge, Chrome), `--navigateur firefox`, `--navigateur webkit` (Safari) ; plus `--ancien` pour un Chromium non à jour. Installer les moteurs une fois : `python3 -m playwright install chromium firefox webkit`.
- Lire un fichier `.xlsx` dans un widget sans bibliothèque demande la décompression intégrée au navigateur (`DecompressionStream`) : Edge et Chrome 103, Firefox 113, Safari 16.4 ou plus récents. Sur un navigateur plus ancien, le guichet le dit et propose de copier-coller les cellules, ce qui marche partout.
- Choisir un dossier entier (`<input type="file" webkitdirectory>`) : Edge, Chrome, Firefox et Safari récents ; le navigateur demande de confirmer la lecture. Vérifié dans un vrai Grist avec Chromium ; à vérifier dans l'instance cible avec le navigateur des utilisateurs.
- Imprimer depuis un widget : selon la version de Grist, le cadre isolé n'autorise pas la fenêtre d'impression et l'appel est ignoré sans erreur. Le guichet le détecte (pas d'événement `beforeprint`) et propose la fiche en téléchargement (`guichet.md`).
- Les 6 widgets modèles passent sur les trois moteurs et en navigateur ancien simulé (vérifié par l'auteur le 30/11/2026, le guichet le 06/12/2026 ; à refaire à chaque version, les trois moteurs devant être installés sur la machine de test).

## Message pour le service informatique
Un navigateur qui ignore ces fonctions (ajoutées en 2022-2024) ne reçoit probablement plus de correctifs de sécurité : la mise à jour des navigateurs des postes reste la vraie solution ; les compléments ne font que permettre aux outils de fonctionner en attendant.

## Icônes (emoji) dans les noms de pages et les widgets
Les postes sous Windows ancien (Windows 8.1, Server 2012 R2 et versions proches, encore fréquents derrière un bureau à distance) n'affichent que les emoji d'Unicode 6.0 (2010) : un symbole plus récent devient un carré vide dans le menu. S'en tenir à cette série (🏠 📋 📊 🏢 📚 ⭐ 🔧 📥 📄 📝 ⚠️ ✅ 📹 🔎 📂…) et éviter les symboles ajoutés ensuite (boussole, bouclier, boîte à outils, pièce de puzzle…). Un nom de page doit rester compréhensible sans son icône.
