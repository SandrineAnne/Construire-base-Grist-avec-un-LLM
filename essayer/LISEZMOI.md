# L'essai en ligne

[Accueil](../README.md) · [Les onze bases](../bases/README.md) · [Technique](../docs/technique.md)

Ouvre une base du dépôt dans un vrai Grist, dans le navigateur : ni compte, ni serveur, rien n'est enregistré.

| Fichier | Rôle |
|---|---|
| [`index.html`](index.html) | le bandeau et l'attente ; `?base=subventions` choisit la base |
| [`grist.html`](grist.html) | lit le fichier `.grist` du dépôt et le confie au moteur |
| [`ecran.html`](ecran.html) | montre les écrans sur mesure |
| `catalogue.js` | la liste des bases, fabriquée par [`bases/assembler.py`](../bases/assembler.py) |
| `moteur/` | [grist-static](https://github.com/gristlabs/grist-static) de Grist Labs, version figée, installé par [`installer_moteur.py`](installer_moteur.py) |

**Comment ça marche.** Les écrans des bases sont des vues « Widget Creator », que ce moteur ne connaît pas encore. À l'ouverture, `grist.html` lit leur code dans la base, en mémoire, et les remplace par des vues personnalisées qui pointent vers `ecran.html`. Le fichier du dépôt n'est jamais modifié, et aucune copie n'est à tenir à jour.

**Ce que l'essai ne fait pas** : enregistrer, importer un fichier par le menu de Grist, gérer les droits, garder les pièces jointes. Le bouton correspondant est masqué. Les cartes appellent l'IGN et cdnjs ; tout le reste vient de ce site.

**Le voir sur son poste** : `python3 -m http.server` à la racine du dépôt, puis <http://localhost:8000/>. Il faut un serveur : ouvert d'un double-clic, un navigateur refuse de charger le moteur.

**Pourquoi héberger le moteur** (43 Mo) plutôt que l'appeler chez son éditeur : l'essai partage son adresse avec d'autres outils ; on n'y fait tourner que du code dont l'empreinte est vérifiée.
