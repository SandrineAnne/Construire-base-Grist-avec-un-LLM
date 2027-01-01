# Qui tient la base, qui voit quoi

[Accueil](../README.md) · [Découvrir](decouvrir.md) · [Construire sa base](construire.md) · [Des écrans, pas des tableaux](ecrans.md) · **Qui tient la base** · [Technique](technique.md)

Une base que personne ne tient se dégrade sans bruit. Une base que tout le monde peut modifier aussi. Trois questions se posent donc **avant** de construire, et l'assistant les pose. Une quatrième vient plus tard.

## 1. Qui s'en servira ?
La réponse décide du reste. La méthode est la même pour tous ; ce qu'on met autour, non.

| | Une personne seule | Une petite équipe | Une organisation |
|---|---|---|---|
| Par exemple | un indépendant, un trésorier, un étudiant | un club, un commerce, un cabinet, une classe | une collectivité, une entreprise, un hôpital |
| Accès et droits | rien à régler | deux gestionnaires, des contributeurs, des lecteurs | la même chose, jusqu'à la cellule si besoin |
| Pages en plus | « Entretenir la base » | « Entretenir » et « Gérer la base » | les mêmes |
| À remettre | un mémo d'une page | deux fiches, dont « Sans service informatique » | trois fiches |

## 2. Qui la tiendra dans un an ?
« Qui s'en occupera, et qui remplacera cette personne pendant ses congés ? » Deux noms, sinon la base ne s'ouvre pas à l'équipe.

| Le rôle | Ce qu'il fait | Son écran, sa fiche |
|---|---|---|
| **Utilisateur** | son travail | les écrans du métier ; une fiche d'une page |
| **Responsable** | décide, tient les listes | les mêmes |
| **Gestionnaire**, et son remplaçant | ouvre et ferme les accès, fait garder des copies, reçoit les demandes | « Gérer la base » ; une fiche à lui |
| **Informatique**, ou l'hébergeur | sauvegarde, versions, pannes | hors de la base ; une fiche « Maintenance » |

![Page « Gérer la base » : « Les droits sont posés », ce que chacun peut faire, puis une carte par personne avec son profil et le bouton « Fermer l'accès »](images/ecran-gerer.png)

## 3. Qui voit quoi ?
C'est le réglage le plus long de Grist. Ici, on ne l'écrit pas : **on répond à des questions**, l'assistant en tire les règles et les relit en français. La page « Gérer la base » les pose en deux clics.

1. Tout le monde peut-il tout lire et tout corriger ?
2. Y a-t-il une information que quelqu'un, ici, ne devrait pas voir ?
3. Qui ne doit pas la voir ?
4. Toujours, ou seulement dans certains cas ?
5. Qui peut changer quoi, et jusqu'à quand ?

On peut ainsi cacher un tableau entier, une colonne, certaines lignes, ou **une seule case** : le motif, mais seulement quand la demande est refusée.

![Le même écran ouvert par un lecteur : un bandeau « Ce profil ne voit pas tout », les montants visibles et les noms remplacés par « réservé »](images/ecran-reserve.png)
*Une information cachée n'est pas une panne : l'écran le dit.*

### Deux idées fausses
- **« Les tableaux sont rangés dans un coin, donc ils sont protégés. »** Non. Les ranger simplifie le menu ; n'importe quel invité peut encore les ouvrir et les exporter. Seuls les droits ferment.
- **« J'ai caché la colonne des noms, c'est réglé. »** Pas toujours. Une autre colonne, calculée, affiche peut-être « Bourse · Mme X ». L'outil cherche ces répétitions et les signale. Il en a trouvé une que nous avions oubliée.

## 4. Et quand une nouvelle version sort ?
De temps en temps, la personne qui tient la base ouvre « Entretenir la base », puis « Chercher une mise à jour ». Il faut être « propriétaire » du document.

1. **Garder une copie** : icône de partage, puis « Télécharger ».
2. **Lire la liste** : ce qui change, écran par écran. Rien n'est remplacé avant l'accord.
3. **« Modifié ici » ?** Cet écran a été changé sur place. Il reste tel quel, sauf si on le coche.
4. **Attendre la fin**, puis ouvrir deux ou trois pages.

Ce qui a été saisi ne bouge pas. [Ce qui se met à jour seul, et ce qui demande la notice](../construire-base-grist/references/maintenance-base-en-service.md).

## Et pour l'informatique
Sauvegarder, restaurer pour de vrai une fois par an, passer les versions de Grist, traiter un incident, arrêter proprement : [« Maintenance de la base »](../construire-base-grist/references/maintenance-dsi.md). **Pas de service informatique ?** La première section tient en cinq gestes.

## Ce qui est essayé, ce qui ne l'est pas
Essayé dans un vrai Grist, avec cinq comptes : chaque page ouverte par un lecteur, aucun nom visible ; une restauration, trente lignes sur trente. **Pas encore** : par une équipe qui ne connaît pas le projet, ni sur une base déjà en service. [Dites-nous](https://sandrineanne.github.io/ecrire/?outil=grist-ia).

## Aller plus loin
[Les questions et les règles, une par une](../construire-base-grist/references/droits.md) · [Le rôle de gestionnaire, le premier jour, le départ](../construire-base-grist/references/gerer-la-base.md) · [Faire évoluer une base en service](../construire-base-grist/references/maintenance-base-en-service.md)
