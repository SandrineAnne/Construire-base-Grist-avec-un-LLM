# Treize images qui remplacent un tableau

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
| Qu'est-ce qui est libre ? | [des cases, on clique sur la bonne](#quest-ce-qui-est-libre-) |
| Que se passe-t-il ces prochains jours ? | [un jour, une pile de points](#que-se-passe-t-il-ces-prochains-jours-) |
| Qui resterait, si je dis oui ? | [les absents, jour par jour](#qui-resterait-si-je-dis-oui-) |
| Depuis quand ? | [du plus récent au plus ancien](#depuis-quand-) |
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
Ce qui est déjà pris, ce qu'on demande, ce qui dépasse. *Pour : budgets, places, heures.*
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

## Qu'est-ce qui est libre ?
![« Week-end du 2 janvier : 2 salles libres sur 4 » : une ligne par salle, une colonne par week-end ; en pointillé les cases libres](images/base-salles-reserver.png)
Une case prise s'ouvre. Une case libre ouvre une réservation déjà remplie : la salle, la date. *Pour : salles, terrains, bornes, créneaux de la semaine.*
Code : [`pret-salles/reserver.js`](../construire-base-grist/assets/bases-types/pret-salles/reserver.js)

## Que se passe-t-il ces prochains jours ?
![« 2 retours en retard, 5 départs cette semaine » : une colonne par jour, en bleu ce qui part, en vert ce qui revient, en rouge ce qui aurait dû revenir](images/base-pret-comptoir.png)
Au comptoir, on regarde aujourd'hui, demain, samedi. Et la page refuse de promettre deux fois la même table aux mêmes dates. *Pour : prêts, salles, livraisons, rendez-vous.*
Code : [`pret-materiel/comptoir.js`](../construire-base-grist/assets/bases-types/pret-materiel/comptoir.js)

## Qui resterait, si je dis oui ?
![« 5 demandes à valider, 2 laisseraient une équipe sous son minimum » : les absents des dix jours à venir ; sur une carte, « Le 29 décembre, il ne resterait que 1 présent »](images/base-planning-valider.png)
La conséquence est écrite sur la demande, avant le clic. *Pour : congés, dérogations, tout ce qu'on accorde.*
Code : [`planning-equipe/valider.js`](../construire-base-grist/assets/bases-types/planning-equipe/valider.js)

## Depuis quand ?
![« 4 organisations sans nouvelles depuis six mois » : un point par organisation, de « moins d'un mois » à « jamais »](images/base-crm-fiche.png)
Ce qu'on oublie ne se voit nulle part dans un tableau. Ici, les oubliés sont à droite, en rouge. *Pour : communes, partenaires, adhérents, sites jamais visités.*
Code : [`relation-communes/visite.js`](../construire-base-grist/assets/bases-types/relation-communes/visite.js)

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

Le tableau complet pour choisir : [`references/ecrans.md`](../construire-base-grist/references/ecrans.md), partie D. Les essayer en vrai : [les onze bases, et la question de chacune](ecrans.md#onze-bases-onze-questions).

## Ce qui n'est pas encore là
**Le pas à pas avec un essai pour de faux** (on s'exerce sur une question inventée, rien n'est enregistré) n'existe que dans des bases réelles. Il viendra ici quand il sera réglable en quelques lignes, comme les autres.
