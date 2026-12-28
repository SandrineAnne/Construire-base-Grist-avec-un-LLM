# Installer le modèle dans l'instance cible (organisation ou instance mutualisée)

## 1. Télécharger SANS historique, et inspecter
Un .grist téléchargé avec son historique garde toutes les actions passées (valeurs effacées comprises) et l'adresse des comptes qui ont modifié le document. Pour un modèle à transmettre : **menu de partage > Télécharger, en choisissant l'option qui supprime l'historique** (les libellés varient selon la version de Grist) ; par l'API, paramètre `nohistory=true` de `/api/docs/{doc}/download` (et `template=true` pour ne garder que la structure, sans aucune ligne). Le lien fourni par un connecteur est souvent signé pour une requête précise : on ne peut pas y ajouter ces paramètres ; passer alors par l'interface. Dans tous les cas, vérifier avec l'inspection ci-dessous (ligne « historique »).
```bash
# avec le connecteur : lien de téléchargement fourni par l'outil (valable ~15 min)
curl -sS -o modele.grist "<url>"
# avec l'API : curl -sS -H "Authorization: Bearer $GRIST_API_KEY" -o modele.grist https://<serveur>/api/docs/<docId>/download
# à la main : menu de partage du document > Télécharger > format .grist
file modele.grist            # doit être « SQLite 3.x database » ; sinon le serveur a répondu une erreur JSON : redemander un lien
python3 scripts/inspecter_grist.py modele.grist paquet/widgets
```
L'inspection donne : version de schéma (`_grist_DocInfo.schemaVersion`), tables et nombre de lignes, pages et nombre d'affichages par page (vérifier qu'il y en a un seul), widgets personnalisés, pièces jointes, puis **avant partage** : historique restant, adresses de courriel présentes (comptes des auteurs ou données), langue et fuseau du document. Elle extrait le code de chaque widget Widget Creator dans `paquet/widgets/`.

## 1 bis. Vérifier ce que l'instance cible accepte
Surtout pour une instance hébergée par un tiers (instance mutualisée de l'État, hébergeur) : version (schéma accepté), widgets personnalisés autorisés, clé d'API possible, gestion des comptes et des droits. Questions prêtes dans `fiche-service-informatique.md`. Si les widgets ne sont pas autorisés, livrer aussi des pages en tableaux et en fiches qui couvrent l'essentiel.

## 2. Composer le paquet
```
NOM_modele_AAAA-MM-JJ/
├── NOM_modele_AAAA-MM-JJ.grist
├── widgets/                 (code de chaque widget, pour réinstallation)
├── bibliotheques/           (pdf.js 6.5.438 legacy, Leaflet 1.9.4 : à héberger en interne)
└── LISEZMOI-installation.md
```
Bibliothèques : `npm install pdfjs-dist@6.5.438 leaflet@1.9.4` puis copier `pdfjs-dist/legacy/build/pdf.min.mjs`, `pdf.worker.min.mjs`, `LICENSE` et `leaflet/dist/leaflet.js`, `leaflet.css`, `images/`, `LICENSE`. Choisir des versions publiées depuis plus de 14 jours et vérifiées (`npm audit`).

## 3. Modèle de LISEZMOI-installation.md
- Contenu du paquet (tableau élément / rôle) ; version de schéma.
- Les pages (une ligne par page : ce qu'elle affiche).
- Étapes : importer en test (Ajouter, Importer un document, fichier .grist) ; vérifier page par page ; si un widget est vide, le réinstaller (tableau : fichier, page, table du widget, colonnes à afficher, accès).
- Remplacer le code d'un widget : menu ⋯ du widget, « Edit source » (ou panneau de droite, onglet Widget, « Edit code »), Ctrl+A, Suppr, coller, enregistrer ; vérifier par Ctrl+F sur le numéro de version du widget ; laisser `grist-plugin-api.js` tel quel.
- 100 % interne : héberger `bibliotheques/` et remplacer les adresses dans les widgets (constantes en tête de script).
- Avant l'usage réel : effacer les données de démonstration (à lister avec leurs nombres), faire valider les règles métier (périodicités, lots, pénalités, seuils), définir les droits et les comptes, faire relire les widgets par le service informatique ; puis reprendre les données réelles (`reprise-donnees.md`).
- Ne jamais inclure dans un paquet ni dans un dépôt public : données réelles, CSV de conversion, captures non masquées, clés d'API, adresses de serveurs internes.

## 4. Si l'instance refuse le document
Elle est plus ancienne que le cloud (version de schéma trop récente). Noter le message et la version de l'instance pour le service informatique ; ne pas tenter de modifier le fichier .grist à la main.

## 5. Après l'import
- Faire tester chaque page par la personne, captures à l'appui.
- Les corrections ultérieures se font dans l'instance de l'organisation (remplacer le code du widget) et, si le prototype cloud sert encore, dans le cloud aussi : le dire clairement.
- Pour un outil durable partagé : un gestionnaire et son remplaçant (`gerer-la-base.md`), les trois fiches (`scripts/fiches.py`), et la relecture du service informatique (`maintenance-dsi.md`).
