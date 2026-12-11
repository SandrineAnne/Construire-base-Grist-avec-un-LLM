# Faire évoluer une base en service sans perdre aucune donnée

Une base en service ne se réinstalle pas : on lui applique une **mise à jour** (nouvelles tables, colonnes, pages, formules, code des widgets). Les utilisateurs y ont saisi des mois de travail ; une seule valeur perdue suffit à briser leur confiance. Leçon d'un cas réel : l'utilisatrice a demandé, en toutes lettres, « la procédure qui devra être suivie pour les mises à jour de la base sans aucune perte de données ». La réponse tient en quatre protections, qui se cumulent, et une fiche d'une page pour la personne qui fait le geste.

Pour des évolutions de **structure** faites par l'assistant sur une copie sans données (colonnes, tables, formules, widgets), `scripts/reporter_evolutions.py` applique ces protections sans script à écrire : `maintenance-base-en-service.md`. Le script de mise à jour décrit ici reste utile pour une version complète livrée à plusieurs sites (pages, menus, tables de référence remplacées).

## Les quatre protections
1. **Le script de mise à jour n'efface et ne modifie aucune valeur saisie.** Il ajoute (tables, colonnes, pages), remplace ce qui est calculé ou affiché (formules, code des widgets, libellés, listes de valeurs en gardant celles ajoutées par les utilisateurs), range le menu. Il ne supprime ni table, ni colonne, ni page, ni ligne ; il ne touche pas aux pages créées par les utilisateurs ni aux droits. Supprimer ou renommer une colonne reste un geste manuel, après sauvegarde, noté au journal.
   - Une **colonne de saisie qui devient calculée** : copier d'abord ses valeurs dans une colonne de secours (`<colonne>_avant_<version>`), et le dire.
   - Une **base plus récente que le script** : refuser, sans rien modifier.
   - Le script peut être relancé sans dommage.
2. **Sauvegarde complète avant la moindre modification**, téléchargée par le script lui-même (`GET /api/docs/{id}/download?nohistory=true`) ; s'il ne peut pas la faire (droits insuffisants), il s'arrête sans rien changer.
3. **Le script contrôle lui-même le résultat.** Juste après la sauvegarde, il fait l'inventaire de chaque table (nombre de lignes ; pour chaque colonne de saisie, nombre de valeurs remplies et **empreinte** de leur contenu) ; il le refait à la fin et compare. Une ligne en moins, une valeur disparue ou changée : message « ⚠ ARRÊT » en clair (table, colonne, nombres, jamais les valeurs), écart noté dans la table du journal des versions, consigne de restaurer la sauvegarde. Une colonne devenue calculée est comparée à sa colonne de secours. Les tables de données publiques remplacées à chaque version (annuaires…) sont hors contrôle : elles ne sont pas saisies.
4. **Essai avant la base en service** : recette automatique sur un Grist de test avec la **dernière sauvegarde réelle** (`--base-precedente`), puis, pour une évolution, mise à jour d'une copie de la base (« Dupliquer le document ») avant la vraie.

La recette doit aussi **prouver que le contrôle voit une perte** : relancer la mise à jour sur la copie de test avec une option réservée aux essais qui retire une ligne de l'inventaire final, et vérifier que l'écart est signalé et noté au journal. Un contrôle jamais vu en échec n'est pas un contrôle.

## L'inventaire, en quelques lignes
```js
const remplie = (v) => !(v === null || v === undefined || v === '' || v === false || v === 0 || (Array.isArray(v) && v.length <= 1));
function empreinte(lignes, col) { // lignes triées par id ; FNV-1a sur « id=valeur »
  let h = 2166136261, n = 0;
  for (const l of lignes) { const v = l[col]; if (!remplie(v)) continue; n++; const x = l.id + '=' + JSON.stringify(v);
    for (let i = 0; i < x.length; i++) { h ^= x.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0; } }
  return { n, h };
}
// colonnes de saisie : _grist_Tables_column où isFormula est faux (sans manualSort ni gristHelper_*)
// écart si : moins de lignes ; moins de valeurs dans une colonne ; même nombre mais empreinte différente
```
`0` et `false` comptent comme vides : dans Grist, une case Nombre vide se lit `0` (`widgets.md`). Une valeur passée de 5 à 0 est donc vue comme une valeur disparue.

## La fiche du propriétaire (une page, à imprimer)
- **Avant le jour J** : rapport de recette « tout OK » joint par le chef de projet ; journal de la version lu ; utilisateurs prévenus (**base fermée pendant la mise à jour** : une suppression faite par un collègue pendant le contrôle serait vue comme une perte) ; place prévue pour deux sauvegardes.
- **Le jour J** : (évolution) d'abord sur une copie ; noter les nombres de lignes des tables principales (page « Données brutes ») et télécharger une sauvegarde manuelle ; coller le script dans la console ; garder la sauvegarde qu'il télécharge ; lire la fin du message : « Contrôle des données : aucune perte » puis « Terminé » → F5 et contrôle de cinq minutes (chaque nombre égal ou supérieur) ; « ⚠ ARRÊT » ou un nombre qui baisse → personne ne travaille dans la base, retour arrière.
- **Retour arrière** : importer la sauvegarde comme nouveau document, vérifier, échanger les noms, **refaire les partages** et l'accès complet des widgets, prévenir. Ou, par le service informatique, remplacement sur place en gardant le lien (`POST /api/docs/{id}/replace` avec `sourceDocId`), à essayer une fois sur le Grist de test.
- **Après** : sauvegardes gardées au moins trois mois sur un partage sécurisé (jamais par messagerie), tableau des mises à jour tenu sur la fiche.

## À livrer avec chaque version
Le script de mise à jour, le journal de la version en mots métier, le rapport de recette, la fiche du propriétaire, et la procédure complète dans le document de maintenance de la base.
