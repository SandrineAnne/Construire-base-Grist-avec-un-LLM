# Douze images qui remplacent un tableau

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
| Que verra l'autre personne ? | [un aperçu pendant la frappe](#que-verra-lautre-personne-) |
| Que change ce réglage ? | [une phrase avec de vraies dates](#que-change-ce-réglage-) |
| Où ça ? | [une carte claire](#où-ça-) |
| Où est la fiche ? | [la réponse pendant qu'on tape](#où-est-la-fiche-) |

## Où en est chaque dossier ?
![Un chemin en étapes, de « signalé » à « réglé », avec un point par ligne : on voit d'un coup où ça bloque](images/ecran-anomalies.png)
Le chemin que suit une demande. On voit d'un coup où ça bloque. *Pour : dossiers, demandes, travaux, recrutements.*
Code : [`anomalies.js`](../construire-base-grist/assets/ecrans/ecrans/anomalies.js)

## A-t-on encore de quoi ?
![« Crédits 2027 : où en est chaque aide » : une piste d'athlétisme, un couloir par aide ; la barre avance vers une ligne d'arrivée en damier, le montant des crédits](images/base-subventions-guichet.png)
Une piste, une ligne d'arrivée : ce qui est voté, ce qui est proposé, ce qui reste. L'image vient du métier, ici le sport ; la question ne change pas. *Pour : budgets, places, heures.*
Code : [`guichet.js`](../bases/subventions/sources/guichet.js), fonction `vPiste` ; en plus sobre, [`sante-etudiants-professionnels/aides.js`](../construire-base-grist/assets/bases-types/sante-etudiants-professionnels/aides.js)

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

## Que verra l'autre personne ?
<img src="images/image-apercu.png" width="440" alt="Fiche « Écrire un message » : on tape « L'accueil ferme à 16 h les 24 et 31 décembre », et l'encadré jaune que verront les usagers se remplit en même temps">

L'aperçu se remplit à chaque lettre. On corrige avant d'enregistrer, pas après. *Pour : messages, affiches, courriers types.*
Code : [`annonces.js`](../construire-base-grist/assets/ecrans/ecrans/annonces.js)

## Que change ce réglage ?
![« Répondre à un signalement en 3 jours ouvrés », et dessous : « Une anomalie signalée aujourd'hui : première réponse avant le 30 décembre »](images/image-reglages.png)
Personne ne sait ce que veut dire « délai = 3 ». La phrase le dit, avec la date du jour, et change dès qu'on change le nombre. Au-dessus, un point par tâche sous chaque fonction : qui porte quoi. *Pour : tous les réglages.*
Code : [`equipe.js`](../construire-base-grist/assets/ecrans/ecrans/equipe.js)

## Où ça ?
![Carte claire d'un territoire inventé, commune par commune, du bleu pâle au bleu foncé ; des cercles pour les montants, des hachures là où personne n'est aidé](images/base-subventions-carte.png)
Une carte claire, et les communes où il ne se passe rien, hachurées : ce sont souvent elles qu'on cherche. Cantons et intercommunalités se dessinent tout seuls, à partir de la liste des communes. *Pour : tout ce qui a une commune.*
Code : [`cartes.js`](../bases/subventions/sources/cartes.js) et [`fond.js`](../bases/subventions/sources/fond.js). Sans rien écrire : le modèle [`indicateurs.html`](../construire-base-grist/assets/widgets-modeles/indicateurs.html), et d'autres exemples dans [les modèles illustrés](exemples.md)

## Et si c'était chez vous ?
![« Choisir son territoire » : la Nièvre est choisie, la base annonce 309 communes, 46 375 licences, 1 105 équipements sportifs, et attend l'accord avant d'enregistrer](images/base-subventions-choisir.png)
On choisit son département dans une liste. La base lit les sites publics, dit ce qu'elle a trouvé, et attend un accord. Les exemples inventés partent en même temps : un faux chiffre sous un vrai nom serait pris pour vrai. *Pour : tout outil qu'on veut faire adopter ailleurs.*
Code : [`annuelles.js`](../bases/subventions/sources/annuelles.js), fonctions `territoire` et `poser`

## Que dit ce chiffre ?
![« Une structure est aidée dans 54 communes sur 100 : 82 habitants sur 100 y vivent » : une phrase par objectif, puis une fiche par indicateur, avec cent carrés pour une part et une colonne par année pour un nombre](images/base-subventions-evaluation.png)
Une phrase d'abord, le dessin ensuite. Une part se lit sur cent carrés, un nombre en colonnes qui partent de zéro, un écart entre deux noms. Une petite courbe sans échelle, elle, transforme 0,2 point en bond. *Pour : tout ce qu'on montre à des élus.*
Code : [`fiches.js`](../bases/subventions/sources/fiches.js)

## Où est la fiche ?
![« prebruy hand » dans la recherche : le club de handball du Prébruy-les-Prés apparaît, avec ses dossiers et ce qu'il a reçu](images/image-recherche.png)
Quelques lettres, sans accent ni majuscule, et la fiche est là, avec tout ce qui s'y rattache. *Pour : répondre au téléphone pendant que la personne parle.*
Code : [`subventions/structures.js`](../construire-base-grist/assets/bases-types/subventions/structures.js)

## Les règles derrière ces images
- **Une question, une image.** Si on ne sait pas dire la question, pas d'image.
- **Rien n'est décoratif.** Un point est une ligne, il s'ouvre.
- **Une couleur a un seul sens** : rouge, à traiter ; jaune, bientôt ; vert, fait ; gris, rien à faire.
- **Le grand titre donne la réponse** avant même de regarder l'image.
- **Une carte claire**, jamais sur fond noir.

Le tableau complet pour choisir : [`references/ecrans.md`](../construire-base-grist/references/ecrans.md), partie D. Les essayer en vrai : [les onze bases, et la question de chacune](ecrans.md#onze-bases-onze-questions).

## Ce qui n'est pas encore là
**Le pas à pas avec un essai pour de faux** (on s'exerce sur une question inventée, rien n'est enregistré) n'existe que dans des bases réelles. Il viendra ici quand il sera réglable en quelques lignes, comme les autres.
