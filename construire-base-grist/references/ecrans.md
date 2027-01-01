# Des écrans, pas des tableaux

> **Règle n° 1.** Personne ne doit avoir à comprendre la base pour faire son travail.
> **Garde-fou.** Si on ne sait pas dire qui ouvre un écran, et quand, on ne le construit pas : on le regroupe.

Une page du menu ne montre jamais un tableau brut. Elle montre un écran pensé pour la personne qui s'en sert, pas pour celle qui gère la base, et réussi dès la première ouverture. Les tableaux existent toujours, dans « Données source », en bas du menu : ils servent à dépanner, à trier, à coller cinquante lignes.

Modèle prêt à régler : `assets/ecrans/` (moteur commun, huit écrans d'exemple, assembleur, essais). Mode d'emploi : `assets/ecrans/LISEZMOI.md`.

## A. Partir du geste, pas de la table

Avant la fiche de cadrage, écrire une ligne par geste :

| Qui | Quand | Fait quoi | Tables touchées | Si on se trompe |
|---|---|---|---|---|
| l'agent de maintenance | chaque lundi | voir ce qui arrive à échéance, noter un contrôle | équipements, contrôles | une échéance manquée |

Puis choisir le niveau, geste par geste :

| Geste | Interface | Pourquoi |
|---|---|---|
| fréquent, ou l'erreur coûte cher | **écran réglé** (`assets/ecrans/`) | on y passe chaque jour |
| rare et simple | formulaire ou fiches de Grist, présentés avec le même soin | aucun code à entretenir |
| en masse : coller, trier, comparer | le tableau, dans « Données source » | rien ne fait mieux |

- **Un geste peut croiser plusieurs tables.** Les pages les plus utiles ne correspondent à aucune table.
- **Deux gestes de la même personne au même moment** tiennent sur le même écran, en deux parties.
- **Une table que personne n'ouvre** (liste de référence) se règle dans « Listes et réglages » (`ecrans/listes.js`), pas dans une page à elle.
- **Deux bases ne posent pas la même question.** Ne jamais recopier les pages d'une base sur une autre : en relisant les menus côte à côte, deux premières pages identiques sont un signe qu'on a copié au lieu de demander.

## B. Le guichet unique

Un guichet est la première page de la base quand il est justifié. Alors on le privilégie, et on y met le plus de soin.

**Justifié** si une même personne fait au moins trois gestes différents, ou si elle vient rarement, ou si d'autres services viendront signaler quelque chose.
**Inutile** si la base ne sert qu'à un geste : il ajouterait un clic. La première page est alors l'écran de ce geste.

Une seule barre de recherche, les gestes dits avec les mots du métier, ce qui presse aujourd'hui. Tout ce qui y commence s'y termine. Modèle et règles : `guichet.md`.

## C. Ce que contient chaque écran

De haut en bas, toujours dans cet ordre :
1. **Le nom et qui le lit** : « 🔒 Réservé à l’équipe », « 👀 Visible par les clients ». Jamais une étiquette qu'il faut deviner : « Lu par… » n'a pas été compris, « Visible par… » l'est.
2. **Le rôle**, une phrase courte qui commence par un verbe : ce qu'on vient y faire.
3. **Où on en est**, en grand : « 16 équipements : 2 en retard, 3 bientôt ». Jamais un titre vide comme « Gestion des équipements ».
4. **Une image faite pour cette table** (D).
5. **Des cartes.** Un clic ouvre la fiche.
6. **Un bouton pour ajouter**, avec le verbe du métier : « Signaler une anomalie ».

Et les mêmes gestes partout : ajouter, corriger, retirer ou supprimer, annuler.
- Un texte commencé n'est jamais perdu, même avec la touche Échap.
- Supprimer demande deux clics, et s'annule.
- Un refus de Grist s'explique en français, et la fiche reste ouverte.
- Un champ obligatoire vide depuis toujours n'empêche pas de corriger le reste de la ligne.
- Une liste vide dit quoi faire : « Aucun équipement. Ajouter le premier. »
- Une colonne ajoutée plus tard par le service apparaît toute seule en bas de la fiche.

## D. L'image juste

Une image se choisit pour la question que l'on se pose devant cette table. **Un point est une ligne : il se survole, il s'ouvre.** Rien n'est décoratif.

| La question | L'image | Dans le moteur |
|---|---|---|
| Qu'est-ce qui arrive, et quand ? | douze mois, un point par ligne | `o.colonnes` |
| Où en est chaque chose, sur un chemin ? | des stations reliées, un point par ligne | `o.parcours` |
| Qu'est-ce qui a changé, qu'est-ce qui vient ? | une ligne avec « aujourd'hui » | `o.ligne`, `ecrans/changements.js` |
| A-t-on encore de quoi ? | une barre par enveloppe | `o.barres`, `bases-types/sante-etudiants-professionnels/aides.js` |
| Qu'est-ce qui est libre ? | des cases, un lieu par ligne, un jour par colonne ; une case libre se clique | `o.cases`, `bases-types/pret-salles/reserver.js` |
| Que se passe-t-il ces prochains jours ? | une colonne par jour | `bases-types/pret-materiel/comptoir.js` |
| Qui resterait, si je dis oui ? | les absents par jour, et la conséquence écrite sur la carte | `bases-types/planning-equipe/valider.js` |
| Qui travaille quand, et où manque-t-il quelqu'un ? | toute l'année en ligne d'eau, puis la semaine affichée au mur ; une case se change d'un clic | `bases-types/planning-annualise/semaine.js` |
| L'année tombe-t-elle juste, personne par personne ? | une balance : à placer à gauche, en trop à droite | `bases-types/planning-annualise/heures.js` |
| Quel modèle s'applique à quelle semaine ? | l'année semaine par semaine, on choisit puis on clique | `bases-types/planning-annualise/annee.js` |
| Quand est-ce que je travaille, et d'où vient ce total ? | la page d'une seule personne : ses jours, ses demandes, son compte ligne par ligne ; une liste sur un téléphone, une feuille à l'impression | `bases-types/planning-annualise/releve.js` |
| Que reste-t-il à comprendre dans ce fichier ? | la carte du fichier, un point par personne et par jour ; ce qui n'est pas compris reste en corail, et s'éteint à chaque réponse ; une question par code, jamais par case | `bases-types/planning-annualise/reprise.js` |
| Depuis quand ? | des tranches, du plus récent à « jamais », un point par ligne | `o.colonnes` |
| Quels jours sont pris ? | le calendrier de l'année, on clique sur un jour | `ecrans/calendrier.js` |
| Combien reste-t-il avant de refaire ? | une jauge sur chaque carte | `jauge` |
| Quelle part est couverte ? | une jauge et ses deux nombres, « 262 sur 325 » | `jauge` |
| Qui porte quoi ? | un point par tâche sous chaque nom | `nb`, `ecrans/equipe.js` |
| Où ? | une carte claire | `indicateurs.html` |
| Que verra le destinataire ? | un aperçu, pendant la frappe | `apercu`, `ecrans/annonces.js` |
| Que change ce réglage ? | une phrase avec de vraies dates : « réponse avant le 30 décembre » | `carte`, `ecrans/equipe.js` |

Une couleur a un seul sens dans toute la base : rouge, à traiter ; jaune, bientôt ou à relire ; vert, fait ; bleu, en attente d'un autre ; gris, rien à faire. Une légende à chaque image.

## E. La première fois

La personne ouvre la base sans formation, un lundi matin. Elle doit réussir son premier geste seule.
- **Le premier écran** est celui du geste le plus courant.
- **Une visite de neuf bulles au plus** (`GristDocTour`) : le menu, le premier geste, ce qui se passe ensuite.
- **Des exemples inventés**, marqués comme tels, et un bouton qui les efface tous avant l'usage réel.
- **Un essai qui n'écrit rien** pour tout ce qui se fait en plusieurs étapes.
- **Des mots simples.** Un sigle, un mot du service ou un mot d'informatique se remplace ou s'explique.

**L'essai qui compte : de vraies personnes.** Après le **premier** écran, pas à la fin : trois à cinq personnes qui n'ont pas vu la base, trois tâches, quinze minutes chacune. Regarder sans aider. Noter où elles hésitent. Les essais automatiques trouvent les pannes ; elles seules trouvent les incompréhensions.

Vécu : deux pages annonçaient 9 et 12 questions, « mettre à jour » sans dire quoi, une famille du menu que personne ne comprenait. Aucun essai automatique ne l'avait vu. Une utilisatrice, si, en dix secondes.

## F. Le menu

- **Une famille par verbe** : « Répondre », « Informer », « Entretenir ». Trois à cinq familles.
- **Le titre d'une famille se comprend seul.** Le lire à quelqu'un qui n'a pas vu la base et lui demander ce qu'il y a dessous.
- **Titre en capitales, avec une icône bien visible.** Grist ne connaît pas le gras. Les fausses lettres grasses (Unicode) sont mal lues par les lecteurs d'écran et introuvables par la recherche.
- **Les pages d'une famille : un petit repère discret, d'une couleur par famille** (🔹, 🔸, ▪️). Jamais de lettre : Grist en affiche une quand le nom n'a pas d'icône.
- **Tout ouvert à l'arrivée.** Cliquer sur un titre ouvre sa page mais ne déplie rien : seule une petite flèche déplie, et un débutant ne la voit pas.
- **Des noms de 22 signes au plus** pour une page en retrait, sinon la fin est coupée.
- **Dix-huit pages sont déjà beaucoup.** Regrouper avant d'ajouter.
- **« Entretenir la base » est dans le menu de toutes les bases** (G), à la fin ; « Gérer la base » la suit dès qu'on est plusieurs.

## G. « Entretenir la base », toujours ; « Gérer la base », à plusieurs

Une base sans entretien se dégrade sans que personne ne le voie. Deux pages, deux lecteurs : l'équipe entretient, le gestionnaire gère.

**« 🔧 Entretenir la base »** réunit :
1. **Ce qui cloche** : des contrôles, écrits en formules dans la base, qui se refont tout seuls. Un par lien, un par oubli possible. Chacun dit le défaut, la liste, et la page où le corriger.
2. **Les gestes à refaire** : lire les contrôles, garder une copie, rouvrir une copie, revoir les accès. Pour chacun : pourquoi, comment, tous les combien, qui, et **qui remplace**.
3. **La mise à jour des écrans en un clic** (H).
4. **Effacer les exemples** d'un coup, avant l'usage réel.

Deux tables suffisent : `Controles_base` et `Entretien` (colonnes et formules : `assets/ecrans/LISEZMOI.md`).

**« 🔐 Gérer la base »** réunit : les droits, posés en un clic ; qui a accès, avec quel profil ; ce qui doit évoluer. « Listes et réglages » est rangée dessous. Deux tables, `Acces` et `Evolutions`. Rôle, premier jour, départ : `gerer-la-base.md`. Ce que la DSI fait de son côté : `maintenance-dsi.md`.

## H. Tenir les écrans à jour

Le code des écrans vit dans un dépôt, GitHub ou GitLab, avec ses versions. La page « Entretenir la base » compare, dit ce qui change, et remplace les écrans cochés en une seule action.
- **Jamais tout seul.** Une personne clique.
- **Jamais les données.** Seul le code change ; la flèche « Annuler » de Grist revient en arrière.
- **Un écran modifié sur place** est signalé, et jamais remplacé sans être coché.
- **L'adresse se change** : une organisation peut tenir sa propre copie. À dire clairement : un écran lit toute la base, on ne prend donc que d'une adresse de confiance.

`python3 assembler.py --publier <dossier du site>` écrit les écrans et `versions.json`.

**Les calculs aussi**, pour une base déjà remplie ailleurs : la seconde partie de `maj.js` remplace la première ([`maintenance-base-en-service.md`](maintenance-base-en-service.md)).

**Un écran pour qui regarde.** Quand une page sert au service mais que d'autres peuvent l'ouvrir, lire la table « Accès » : une personne sans droit n'y voit que sa ligne. L'écran retire alors ses boutons (`lecture`) et dit où faire sa demande (`PL.lis`, `bases-types/planning-annualise/commun.js`).

**Le reste, chaque nuit** : publier une page tirée de la base, ou recevoir un courriel quand un contrôle passe au rouge : `assets/automatique/LISEZMOI.md`. Seules les colonnes nommées sortent, la clé peut seulement lire, et un refus laisse l'ancienne version en place.

## I. Les règles vivent dans Grist, pas dans l'écran

Un import, un tableau ou un autre outil contourne l'écran. Donc :
- **Les droits** sont des règles d'accès, jusqu'à la cellule (`droits.md`). Cacher une table, ou la laisser dans « Données source », ne la protège pas. Un écran dit « 🔒 réservé » là où une règle cache quelque chose : un zéro ne ment pas.
- **Les calculs et les états** sont des formules. L'écran les lit, il ne les refait pas.
- **Les oublis** sont signalés par des contrôles, même quand l'écran les empêche déjà.
- **Une fonction choisie dans une liste n'est pas une preuve d'identité.** Le dire. Pour une vraie preuve : les comptes de Grist et son historique.

## J. L'IA fabrique, l'outil tourne sans elle

L'assistant écrit les réglages, les essais et les notices. Une fois livrés, les écrans n'appellent aucune IA : pas de coût à l'usage, pas de donnée qui sort, pas de fournisseur obligé. Si une IA aide le service, c'est par un message prêt à copier, dans l'outil que le service a choisi, et une personne signe.

Le prix d'un écran doit rester bas : **un seul moteur, un court réglage par page**. Dès qu'un écran demande son propre moteur, se demander s'il le vaut.

## K. Avant de dire « c'est prêt »

```bash
cd assets/ecrans
python3 assembler.py --types types.json
python3 tester.py --donnees donnees.json --types types.json      # puis --firefox
```
- [ ] pour chaque page : qui l'ouvre, et quand ;
- [ ] aucun tableau dans le menu, « Entretenir la base » et « Gérer la base » présentes ;
- [ ] les droits ont été demandés, relus en français avec la personne, posés, et essayés avec un compte de chaque profil ;
- [ ] un gestionnaire et un remplaçant sont nommés, la DSI a sa fiche ;
- [ ] chaque nombre est le même partout où il apparaît ;
- [ ] chaque page a été regardée à 990 × 475, 1280 × 640 et 1920 × 1080 ;
- [ ] la même charte partout : bandeau, titre, boutons, cartes, étiquettes ;
- [ ] chaque texte qui cite une page cite un nom qui existe ;
- [ ] ajouter, corriger, supprimer, annuler essayés dans un **vrai Grist**, sur une copie, avec un compte qui n'est pas propriétaire ;
- [ ] le tour de l'ergonome est fait (L), et ce qu'il a changé est écrit ;
- [ ] chaque page a été ouverte sur un téléphone, parcourue au clavier, imprimée (M, 5) ;
- [ ] trois personnes ont réussi leur premier geste sans aide, ou l'on dit clairement que cela reste à faire.

## L. Le tour de l'ergonome, personne par personne

Quand la base marche, avant la liste K, et à chaque version. Celui qui a fait un écran le trouve clair : il faut changer de place.

1. **Une ligne par personne qui ouvrira la base** : celle qui arrive aujourd'hui, celle qui saisit chaque jour, celle qui décide, celle qui vient une fois par an, et **celle dont la base parle**. Pour chacune : où elle est, sur quoi (téléphone, poste partagé, feuille au mur), combien de temps elle a, et sa question en arrivant.
2. **Prendre sa place pour de vrai** : son compte, ses droits, sa largeur d'écran, la base vide, puis pleine. Jamais en lisant le code.
3. **Faire son geste du début à la fin.** Compter les clics. Noter chaque arrêt, même court.
4. **Poser six questions.** À droite, ce qu'elles ont changé dans le planning annualisé :

| La question | Ce qu'on a vu, puis corrigé |
|---|---|
| La réponse se voit-elle sans rien faire ? | Sur un téléphone, l'agent cherchait son jour dans sept colonnes. C'est devenu une liste, un jour par ligne. |
| Sait-elle ce qui va se passer avant de cliquer ? | On acceptait un congé sans voir qui manquerait. Les jours à découvert s'affichent avant « Accepter ». |
| Voit-elle ce qui ne la regarde pas ? | La semaine affichée au mur disait qui était en congé ou absent. Elle ne dit plus que qui travaille. |
| Y a-t-il plus à lire qu'à faire ? | Les ressources humaines parcouraient toute l'équipe. Seuls les comptes à revoir restent ouverts. |
| Que voit-elle quand il n'y a rien ? | Une base vide n'expliquait rien. Elle dit par où commencer, et où l'on en est. |
| Y arrive-t-elle sans souris ? | Cinquante-deux semaines, cinquante-deux arrêts au clavier. Un seul maintenant, puis les flèches. |

5. **Corriger, puis passer à la personne suivante, et revenir à la première** : ce qui aide l'une gêne souvent l'autre.
6. **Écrire ce que le tour a changé**, dans les nouveautés. Un tour qui ne change rien n'a pas été fait.

Ce tour ne remplace pas l'essai par de vraies personnes (E). Il évite de leur faire perdre leur quart d'heure.

## M. Dessiner un habit à une base

Facultatif : la charte commune suffit le plus souvent. Il se justifie quand la base est ouverte chaque jour, ou par beaucoup de monde.

1. **Partir du métier, pas d'une mode.** Un objet ou une matière que les gens connaissent : pour un centre aquatique, les lignes d'eau d'un bassin, et l'année y flotte, une barre par semaine. **Une seule idée forte** ; tout le reste se tait.
2. **Peu de couleurs, un seul sens chacune**, le même dans toutes les pages (D). Ne pas mêler ce qui désigne (un poste) et ce qui alerte (à traiter). Jamais la couleur seule : une forme ou un mot avec.
3. **Des filets plutôt que des boîtes.** Une carte, seulement si elle se clique d'un bloc.
4. **Une police lisible**, embarquée, sa licence notée, des chiffres qui s'alignent.
5. **Mesurer, ne pas estimer** : contraste d'au moins 4,5 pour un texte, 3 pour un grand titre ou un repère, en clair et en sombre ; aucun défilement de côté à 320, 390, 850 et 1280 pixels ; l'élément actif visible au clavier ; les animations coupées pour qui le demande ; l'impression sur une feuille A4, en noir et blanc.
6. **Regarder toutes les pages côte à côte**, pas l'une après l'autre : c'est là que les écarts se voient.
7. **Retirer une chose** avant de publier.

Où l'écrire : `<base>/habit.css` ([`bases-types.md`](bases-types.md)). L'exemple entier : `assets/bases-types/planning-annualise/habit.css`.
