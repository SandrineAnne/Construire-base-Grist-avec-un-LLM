/* recherche-listes (modèle 2.7.5) : un champ de recherche au-dessus de chaque liste déroulante d'au moins 7 choix du widget.
   On tape quelques mots, dans n'importe quel ordre, sans accents ni majuscules : la liste se déplie avec les seuls choix qui les contiennent tous.
   Entrée choisit le seul choix restant ; Flèche bas passe dans la liste. Le choix en cours reste toujours dans la liste (la ligne vide, elle, disparaît pendant la recherche).
   Les options sont des copies des options d'origine (jamais de HTML recomposé à partir des données). Une liste peut s'en passer : data-sans-recherche.
   Source : assets/widgets-modeles/recherche-listes.js ; à recopier tel quel dans un <script> juste après celui de grist-plugin-api.js (tests/verifier.py contrôle les copies). */
(function () {
  'use strict';
  if (window.__rechercheListes) return; window.__rechercheListes = true;
  var MIN = 7, memo = {};
  function sa(t) { return String(t || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase(); }
  function libelle(sel) {
    var l = sel.id && document.querySelector('label[for="' + (window.CSS && CSS.escape ? CSS.escape(sel.id) : sel.id) + '"]');
    return ((l && l.textContent) || sel.getAttribute('aria-label') || '').replace(/\s+/g, ' ').trim();
  }
  function equiper(sel) {
    if (sel.getAttribute('data-recherche-faite') || sel.hasAttribute('data-sans-recherche') || sel.multiple || sel.options.length < MIN || !sel.parentNode) return;
    sel.setAttribute('data-recherche-faite', '1');
    var tous = [], obs = null, cle = sel.id || sel.name || sel.getAttribute('data-f') || '';
    function copier() { tous = Array.prototype.map.call(sel.options, function (o) { return o.cloneNode(true); }); }
    copier();
    function total() { return tous.filter(function (o) { return o.value !== ''; }).length; } // la ligne vide « — Choisir — » n'est pas un choix
    var champ = document.createElement('input');
    if (sel.id) champ.id = sel.id + '__recherche'; // même identifiant après un réaffichage : le curseur y revient
    champ.type = 'search'; champ.autocomplete = 'off'; champ.className = 'recherche-liste';
    champ.placeholder = 'Rechercher parmi les ' + total() + ' choix…';
    champ.setAttribute('aria-label', 'Rechercher dans la liste' + (libelle(sel) ? ' « ' + libelle(sel) + ' »' : ''));
    champ.style.cssText = (sel.closest('td') ? 'min-width:9em;' : '') + 'display:block;width:100%;box-sizing:border-box;margin:2px 0 4px;padding:6px 8px;font:inherit;font-size:0.95em;border:1px solid #c5cad6;border-radius:6px;background:#fff';
    var compte = document.createElement('div');
    compte.setAttribute('aria-live', 'polite'); compte.style.cssText = 'font-size:0.85em;color:#5e6478;margin:0 0 3px;min-height:0';
    sel.parentNode.insertBefore(champ, sel); sel.parentNode.insertBefore(compte, sel);
    function filtrer() {
      var mots = sa(champ.value).split(/[\s,;]+/).filter(Boolean), courant = sel.value, n = 0;
      var garde = tous.filter(function (o) {
        var t = sa(o.textContent), ok = mots.every(function (m) { return t.indexOf(m) >= 0; });
        if (ok && mots.length && o.value !== '') n++;
        return ok && (o.value !== '' || !mots.length) || (o.value === courant && courant !== '');
      });
      while (sel.options.length) sel.remove(0);
      garde.forEach(function (o) { sel.appendChild(o.cloneNode(true)); });
      sel.value = courant;
      if (obs) obs.takeRecords(); // nos propres changements ne sont pas « la vue a changé la liste »
      sel.size = mots.length ? Math.max(2, Math.min(8, garde.length)) : 0; if (mots.length && courant === '') sel.selectedIndex = -1; // liste dépliée tant qu'on cherche
      compte.textContent = mots.length ? (n ? n + ' choix sur ' + total() + ' : cliquez sur le bon.' : 'Aucun choix ne contient tous ces mots.') : '';
      if (cle) { if (champ.value) memo[cle] = champ.value; else delete memo[cle]; }
    }
    function choisir(v) { sel.value = v; champ.value = ''; filtrer(); sel.dispatchEvent(new Event('change', { bubbles: true })); }
    champ.addEventListener('input', filtrer);
    champ.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowDown') { e.preventDefault(); sel.focus(); return; }
      if (e.key === 'Enter') {
        e.preventDefault();
        var mots = sa(champ.value).split(/[\s,;]+/).filter(Boolean);
        var l = tous.filter(function (o) { var t = sa(o.textContent); return o.value !== '' && mots.length && mots.every(function (m) { return t.indexOf(m) >= 0; }); });
        if (l.length === 1) choisir(l[0].value); else sel.focus();
      }
      if (e.key === 'Escape' && champ.value) { e.stopPropagation(); champ.value = ''; filtrer(); }
    });
    // un choix fait : la recherche s'efface et la liste se replie (avant les autres écouteurs, qui voient la valeur choisie)
    sel.addEventListener('change', function () { if (champ.value) { var v = sel.value; champ.value = ''; filtrer(); sel.value = v; } }, true);
    // la vue remplace elle-même les options (autre site, autre prestation) : on reprend la nouvelle liste
    obs = new MutationObserver(function () { copier(); champ.placeholder = 'Rechercher parmi les ' + total() + ' choix…'; if (champ.value) filtrer(); });
    obs.observe(sel, { childList: true });
    if (cle && memo[cle]) { champ.value = memo[cle]; filtrer(); }
  }
  function balayer(racine) { Array.prototype.forEach.call((racine || document).querySelectorAll('select:not([data-recherche-faite])'), equiper); }
  function demarrer() {
    balayer(document);
    new MutationObserver(function (ms) { for (var i = 0; i < ms.length; i++) if (ms[i].addedNodes.length) { balayer(document); return; } }).observe(document.body, { childList: true, subtree: true });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', demarrer); else demarrer();
})();
