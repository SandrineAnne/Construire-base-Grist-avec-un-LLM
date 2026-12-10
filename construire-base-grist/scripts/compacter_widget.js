// SPDX-License-Identifier: EUPL-1.2
/* Compacte le code d'un widget avant de l'envoyer par le connecteur Grist.

   Usage : node compacter_widget.js widget.html widget.compact.html
   Prérequis (une fois, dans le dossier de travail) : npm install terser@5 clean-css@5

   Pourquoi : l'outil du connecteur qui enregistre le code d'un widget (set_creator_html) reçoit
   la page entière dans un seul appel. Un widget de 100 à 160 Ko doit être recopié tel quel par
   l'assistant : plus il est court, moins il y a de risque d'erreur et de coupure.
   Ce que fait le script :
   - JavaScript en ligne : noms locaux raccourcis, commentaires retirés, noms globaux conservés
     (les boutons qui appellent une fonction par onclick="…" continuent de marcher) ;
   - CSS : espaces et commentaires retirés ;
   - caractères invisibles (espace insécable, liant U+200D des émojis) écrits en code
     (  dans le JavaScript, &#8205; dans le HTML) pour ne pas être perdus à la recopie.
   Le fonctionnement ne change pas : relancer ensuite le banc d'essai (banc_widget.py) sur la
   version compacte, puis vérifier après envoi avec verifier_widgets.py. */
'use strict';
const fs = require('fs');
let minify, CleanCSS;
const req = require('module').createRequire(process.cwd() + '/');   /* outils installés dans le dossier de travail */
try { ({ minify } = req('terser')); CleanCSS = req('clean-css'); }
catch (e) { console.error('Installez d\'abord les outils : npm install terser@5 clean-css@5'); process.exit(2); }

const INVISIBLES = /[ ​‍  ﻿]/g;
function codeJs(c) { return '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0'); }
function codeHtml(c) { return '&#' + c.charCodeAt(0) + ';'; }

(async () => {
  const [src, dst] = process.argv.slice(2);
  if (!src || !dst) { console.error('Usage : node compacter_widget.js widget.html widget.compact.html'); process.exit(1); }
  const h = fs.readFileSync(src, 'utf8');
  const re = /<script>([\s\S]*?)<\/script>|<style>([\s\S]*?)<\/style>/g;
  let m, last = 0, out = '';
  while ((m = re.exec(h))) {
    out += h.slice(last, m.index).replace(INVISIBLES, codeHtml);
    if (m[1] !== undefined) {
      const r = await minify(m[1], { ecma: 5, compress: { passes: 1 }, mangle: { toplevel: false },
        format: { ascii_only: false, comments: false } });
      if (r.code === undefined) throw new Error('Compaction impossible d\'un bloc <script>');
      out += '<script>' + r.code.replace(INVISIBLES, codeJs) + '</script>';
    } else {
      out += '<style>' + new CleanCSS({ level: 1 }).minify(m[2]).styles.replace(INVISIBLES, codeHtml) + '</style>';
    }
    last = re.lastIndex;
  }
  out += h.slice(last).replace(INVISIBLES, codeHtml);
  out = out.replace(/>\s*\n\s*</g, '><');
  fs.writeFileSync(dst, out);
  console.log(`${src} : ${h.length} -> ${out.length} caractères (${Math.round(100 - 100 * out.length / h.length)} % de moins)`);
})().catch((e) => { console.error('Erreur :', e.message); process.exit(1); });
