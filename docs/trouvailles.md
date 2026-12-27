# Neuf images qui remplacent un tableau

[Accueil](../README.md) · [Des écrans, pas des tableaux](ecrans.md) · [Ce qui se fait tout seul](automatiser.md) · [Onze bases à ouvrir](demonstrations.md) · [Technique](technique.md)

Devant un tableau, on cherche. Devant la bonne image, on voit. Chacune répond à **une** question, et chaque point est une ligne de la base : on le survole, on clique, sa fiche s'ouvre.

Tout est inventé. Tout est prêt à reprendre : le code est à côté de chaque image.

| La question | L'image |
|---|---|
| Où en est chaque dossier ? | [un chemin, un point par dossier](#où-en-est-chaque-dossier-) |
| A-t-on encore de quoi ? | [une barre par enveloppe](#a-t-on-encore-de-quoi-) |
| Qu'est-ce qui arrive à échéance ? | [douze mois, un point par échéance](#quest-ce-qui-arrive-à-échéance-) |
| Quels jours sont pris ? | [le calendrier de l'année](#quels-jours-sont-pris-) |
| Qu'est-ce qui change, et quand ? | [une ligne avec « aujourd'hui »](#quest-ce-qui-change-et-quand-) |
| Que verra l'autre personne ? | [un aperçu pendant la frappe](#que-verra-lautre-personne-) |
| Que change ce réglage ? | [une phrase avec de vraies dates](#que-change-ce-réglage-) |
| Où ça ? | [une carte claire](#où-ça-) |
| Où est la fiche ? | [la réponse pendant qu'on tape](#où-est-la-fiche-) |

## Où en est chaque dossier ?
![« 6 dossiers attendent un geste », puis un chemin en sept stations, de « À instruire » à « Clos », avec un point par dossier : plus il est gros, plus la somme est forte](images/base-subventions-dossiers.png)
Le chemin que suit une demande. On voit d'un coup où ça bloque. *Pour : dossiers, demandes, travaux, recrutements.*
Code : [`subventions/dossiers.js`](../construire-base-grist/assets/bases-types/subventions/dossiers.js)

## A-t-on encore de quoi ?
![« 6 dossiers prêts, 159 800 € demandés », une barre par enveloppe ; « Culture » est en rouge : dépasse de 10 000 €](images/base-subventions-commission.png)
Ce qui est déjà pris, ce qu'on demande, ce qui dépasse. *Pour : budgets, stocks, places, heures.*
Code : [`subventions/commission.js`](../construire-base-grist/assets/bases-types/subventions/commission.js)

## Qu'est-ce qui arrive à échéance ?
![« 16 équipements : 2 en retard, 3 bientôt », puis douze mois côte à côte avec un point par équipement, rouge, jaune ou vert](images/image-douze-mois.png)
Un clic sur un mois ne garde que lui. Sur chaque carte, une jauge dit combien il reste. *Pour : contrôles, contrats, assurances, formations.*
Code : [`equipements.js`](../construire-base-grist/assets/ecrans/ecrans/equipements.js)

## Quels jours sont pris ?
![« Prochaine date limite : 4 janvier 2027, dans 8 jours », puis un calendrier par mois : en bleu les réunions, en jaune les dates limites](images/image-calendrier.png)
Cliquer sur un jour libre ajoute une réunion à cette date. Cliquer sur un jour pris ouvre sa fiche. *Pour : réunions, permanences, fermetures.*
Code : [`calendrier.js`](../construire-base-grist/assets/ecrans/ecrans/calendrier.js)

## Qu'est-ce qui change, et quand ?
![« 4 règles : 2 à venir, 1 à relire », puis une ligne : à gauche ce qui s'applique déjà, un repère « Aujourd'hui », à droite ce qui vient](images/image-ligne.png)
Et rien ne compte sans la relecture d'une **seconde** personne : le bouton refuse celle qui a écrit. *Pour : règles, tarifs, procédures.*
Code : [`changements.js`](../construire-base-grist/assets/ecrans/ecrans/changements.js)

## Que verra l'autre personne ?
<img src="images/image-apercu.png" width="440" alt="Fiche « Écrire un message » : on tape « L'accueil ferme à 16 h les 24 et 31 décembre », et l'encadré jaune que verront les usagers se remplit en même temps">

L'aperçu se remplit à chaque lettre. On corrige avant d'enregistrer, pas après. *Pour : messages, affiches, courriers types.*
Code : [`annonces.js`](../construire-base-grist/assets/ecrans/ecrans/annonces.js)

## Que change ce réglage ?
![« Répondre à un signalement en 3 jours ouvrés », et dessous : « Une anomalie signalée aujourd'hui : première réponse avant le 30 décembre »](images/image-reglages.png)
Personne ne sait ce que veut dire « délai = 3 ». La phrase le dit, avec la date du jour, et change dès qu'on change le nombre. Au-dessus, un point par tâche sous chaque fonction : qui porte quoi. *Pour : tous les réglages.*
Code : [`equipe.js`](../construire-base-grist/assets/ecrans/ecrans/equipe.js)

## Où ça ?
![Carte d'un territoire inventé, claire, les intercommunalités du bleu pâle au bleu foncé selon le nombre de dossiers, et le classement à droite](images/base-subventions-carte.png)
Une carte claire, son classement à côté, et les communes où il ne se passe rien. *Pour : tout ce qui a une commune.*
Réglage : [`indicateurs.html`](../construire-base-grist/assets/widgets-modeles/indicateurs.html), d'autres exemples dans [les modèles illustrés](exemples.md)

## Où est la fiche ?
![« chav » dans la recherche : la Commune de Chavent apparaît, avec ses deux dossiers en cours et ce qu'elle a reçu](images/image-recherche.png)
Quatre lettres, sans accent ni majuscule, et la fiche est là, avec tout ce qui s'y rattache. *Pour : répondre au téléphone pendant que la personne parle.*
Code : [`subventions/organismes.js`](../construire-base-grist/assets/bases-types/subventions/organismes.js)

## Les règles derrière ces images
- **Une question, une image.** Si on ne sait pas dire la question, pas d'image.
- **Rien n'est décoratif.** Un point est une ligne, il s'ouvre.
- **Une couleur a un seul sens** : rouge, à traiter ; jaune, bientôt ; vert, fait ; gris, rien à faire.
- **Le grand titre donne la réponse** avant même de regarder l'image.
- **Une carte claire**, jamais sur fond noir.

Le tableau complet pour choisir : [`references/ecrans.md`](../construire-base-grist/references/ecrans.md), partie D. Les essayer en vrai : [la base « Subventions » dans le navigateur](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=subventions).

## Ce qui n'est pas encore là
**Le pas à pas avec un essai pour de faux** (on s'exerce sur une question inventée, rien n'est enregistré) n'existe que dans des bases réelles. Il viendra ici quand il sera réglable en quelques lignes, comme les autres.
