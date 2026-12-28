/* Haut de page commun à tous les écrans : le logo de la table « Organisation » s'il y en a un, sinon le nom du territoire. */
function habiller(o) {
  var l = document.getElementById('logo'); if (!l) return; l.textContent = '';
  if (/^data:image\/(png|jpeg|svg\+xml|webp);base64,[A-Za-z0-9+/=]+$/.test(o.Logo || '')) { var i = document.createElement('img'); i.src = o.Logo; i.alt = o.Nom; l.appendChild(i); return; }
  var t = document.createElement('b'); t.textContent = o.Territoire || o.Nom; l.appendChild(t);
}
