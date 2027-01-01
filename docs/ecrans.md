# Des écrans, pas des tableaux

[Accueil](../README.md) · [Découvrir](decouvrir.md) · [Construire sa base](construire.md) · [Qui tient la base](gerer.md) · [Exemples](exemples.md) · [Onze bases à ouvrir](demonstrations.md) · [Technique](technique.md)

![Avant : la table des équipements telle que Grist l'affiche, seize lignes et des titres de colonnes. Après : la même table en écran, avec le titre « 16 équipements : 2 en retard, 3 bientôt », douze mois d'échéances et une carte par équipement](images/ecran-avant-apres.png)
*Les deux images montrent les mêmes seize lignes, dans le même Grist. Données inventées.*

> **La règle.** Personne ne doit avoir à comprendre la base pour faire son travail.
>
> **Le garde-fou.** Si on ne sait pas dire qui ouvre un écran, et quand, on ne le construit pas : on le regroupe avec un autre.

## Pourquoi
Un tableau convient à la personne qui l'a construit. Pour les autres, il pose des questions avant de rendre service : que veut dire cette colonne ? où dois-je écrire ? ai-je le droit de changer ça ? Alors on ne l'ouvre plus, et l'ancien fichier Excel revient.

Un écran répond avant qu'on demande : où on en est, ce qui presse, quoi faire.

**Les tableaux ne disparaissent pas.** Ils restent dans « Données source », en bas du menu de Grist, pour qui veut trier, comparer ou coller cinquante lignes.

## Ce que fait chaque écran
| De haut en bas | Exemple |
|---|---|
| son rôle, en une phrase | « Voir ce qui est à contrôler, et noter un contrôle fait. » |
| où on en est, en grand | « 16 équipements : 2 en retard, 3 bientôt » |
| une image choisie pour la question du jour | douze mois, un point par équipement |
| une carte par ligne, avec le geste le plus courant | « Contrôlé aujourd'hui » |
| un bouton pour ajouter, avec le verbe du métier | « Signaler une anomalie » |

Partout les mêmes gestes : ajouter, corriger, retirer, **annuler**. Un texte commencé n'est jamais perdu. Un refus s'explique en français.

![Écran « Anomalies » : trois anomalies ouvertes dont une critique, un chemin en trois étapes, signalée, confiée, réparée, avec un point par anomalie, puis une carte par anomalie avec le bouton « C'est réparé »](images/ecran-anomalies.png)
*Une autre table, une autre question, une autre image : ici, où en est chaque anomalie sur son chemin.*

**[Voir les douze images, et la question à laquelle chacune répond →](trouvailles.md)**

## « Entretenir la base », dans toutes les bases
Une base que personne n'entretient se dégrade sans bruit. Cette page est dans tous les menus :

![Page « Entretenir la base » : « La base est saine », quatre contrôles refaits tout seuls, puis les gestes du mois avec leur jauge et le bouton « Fait aujourd'hui »](images/ecran-entretenir.png)

- **ce qui cloche** : des contrôles qui se refont tout seuls, et la page où corriger ;
- **les gestes à refaire** : pourquoi, comment, tous les combien, qui, et qui remplace ;
- **les exemples à effacer**, d'un coup, avant de commencer pour de vrai ;
- **les écrans à mettre à jour**, en un clic.

Juste après elle, dès qu'on est plusieurs : **« Gérer la base »**, pour dire qui a accès, poser les droits en deux clics et noter ce qui doit évoluer. [Qui tient la base, qui voit quoi →](gerer.md)

## Mettre à jour les écrans en un clic
Le code des écrans vit dans un dépôt : un dossier en ligne qui garde toutes les versions. La page « Entretenir la base » compare, dit ce qui change en une phrase, et remplace les écrans cochés.

- **Jamais tout seul** : une personne clique.
- **Jamais les données** : seul le code des écrans change.
- **Toujours réversible** : la flèche « Annuler » de Grist remet les anciens.
- **Un écran retouché sur place** est signalé, et n'est jamais remplacé sans accord.

### GitHub, GitLab : au choix
| | GitHub | GitLab de votre organisation |
|---|---|---|
| Pour | montrer, partager avec tous | garder la main, chez soi |
| Mettre en ligne | *Settings > Pages* | le fichier `.gitlab-ci.yml` fourni |
| À vérifier | rien | que le serveur accepte d'être lu depuis Grist (c'est le réglage d'origine de GitLab Pages, un administrateur peut le couper) |
| Essayé | oui, sur une vraie base | **pas encore** : dites-nous si vous le faites |

**[Et le reste : un robot de nuit pour publier une page ou surveiller la base →](automatiser.md)**

L'adresse se change dans la page elle-même. Une organisation peut donc partir de ce dépôt, tenir sa propre copie, et ne plus dépendre de personne. **C'est le sens du projet : un commun, que chacun peut reprendre chez soi.**

À savoir : un écran lit toute la base. On ne prend donc ses écrans que d'une adresse de confiance.

## Le faire pour votre base
Dites à l'assistant : « **Remplace les tableaux du menu par des écrans. Commence par un seul, celui que nous ouvrons le plus.** »

Il vous demandera qui ouvre chaque page, et quand. Puis :
1. il fait **un** écran, avec des données inventées ;
2. trois à cinq collègues l'essaient, quinze minutes, sans aide ;
3. il corrige, et seulement après il fait les autres.

Cet essai compte plus que tous les contrôles automatiques. Dans une base réelle, deux pages annonçaient l'une 9 questions, l'autre 12. Aucun contrôle ne l'avait vu ; une utilisatrice, en dix secondes.

## Ce qu'un écran ne fait pas
- **Protéger.** Cacher un tableau ne le ferme pas : il faut poser les [droits d'accès](gerer.md#3-qui-voit-quoi-).
- **Savoir qui est connecté.** Une fonction choisie dans une liste n'est pas une signature.
- **Remplacer une IA, ni en avoir besoin.** L'assistant aide à fabriquer l'écran. Ensuite, l'écran tourne sans aucune IA, sans abonnement, et rien ne sort de la base.

## Pour les personnes techniques
Un moteur commun, un court réglage par page : [`assets/ecrans/LISEZMOI.md`](../construire-base-grist/assets/ecrans/LISEZMOI.md). La règle complète et la liste de contrôle : [`references/ecrans.md`](../construire-base-grist/references/ecrans.md). Coût à prévoir : ces écrans sont du code. Un seul moteur les rend tenables ; dix moteurs différents, non.

## Onze bases, onze questions
Les onze bases prêtes suivent la règle. Aucune n'est la copie d'une autre : pour chacune, on est parti de qui l'ouvre, et quand. La question change, donc l'image change.

| Base | Qui l'ouvre en premier | Sa question | L'image |
|---|---|---|---|
| [Subventions](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=subventions) | qui instruit, chaque matin | Que reste-t-il à faire avant la séance ? | cinq dossards, et une piste vers les crédits |
| [Prêt de salles](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=pret-salles) | l’accueil de la mairie, au téléphone | La salle est-elle libre ce samedi ? | les week-ends, salle par salle |
| [Bâtiments](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=batiments-maintenance) | qui suit la sécurité, chaque semaine | Quel contrôle arrive ? | douze mois d’échéances |
| [Ateliers et permanences](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=ateliers-permanences) | qui organise | Où reste-t-il des places ? | un calendrier |
| [Aides en santé](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=sante-etudiants-professionnels) | qui instruit, avant de dire oui | Reste-t-il de quoi ? | une barre par enveloppe |
| [Planning d’équipe](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=planning-equipe) | qui valide les absences | Qui resterait présent ? | les dix jours à venir |
| [Planning en temps annualisé](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=planning-annualise) | l’agent, sur son téléphone ; qui tient le planning | Quand est-ce que je travaille ? Qui manque, et qui peut venir ? | toute l’année en ligne d’eau, puis la semaine comme au mur |
| [Conventions et contrats](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=conventions-contrats) | qui les tient, une fois par mois | Que décider, et avant quand ? | les mois, au jour du préavis |
| [Prêt de matériel](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=pret-materiel) | l’accueil, au comptoir | Qu’est-ce qui part, qu’est-ce qui revient ? | les jours, un par un |
| [Parc de véhicules](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=parc-vehicules) | qui gère le parc | Lequel ne doit plus rouler ? | les mois, au contrôle technique |
| [Budget d’une collectivité](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=budget-collectivite) | chaque direction, une fois par mois | Où en est le budget ? | une phrase, et une barre |

Un clic sur un nom ouvre la base dans le navigateur : données inventées, rien à installer, rien n'est enregistré.

## Une base, page par page : « Subventions »
[![La base des subventions : au menu, guichet, séance, cartes, statistiques, évaluation, structures, puis les pages pour tenir la base. À l'écran, cinq dossards disent ce qu'il reste à faire avant la séance, et une piste montre où en est chaque aide](images/base-subventions-guichet.png)](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=subventions)

Onze pages, aucun tableau.

| La page | Qui l'ouvre, et quand |
|---|---|
| Guichet | la personne qui instruit, chaque jour ; qui prépare la séance, les semaines d'avant |
| Séance | qui présente le rapport aux élus, le jour même |
| Cartes, Statistiques | la direction et les élus, pour voir où vont les aides |
| Évaluation | qui rend compte de la politique, une ou deux fois par an |
| Structures | toute l'équipe, quand une association appelle |
| Crédits et barèmes | la personne qui tient les crédits, au budget et à chaque virement |
| La collectivité | le gestionnaire, une fois au départ, puis à chaque changement d'élus |
| Entretenir la base | toute l'équipe : chaque geste a sa fonction, chaque semaine |
| Gérer la base | le gestionnaire, quand quelqu'un arrive ou s'en va |
| Listes et réglages | le gestionnaire, quand une fonction ou une liste change |

![Le premier écran de la page « Séance » : « 177 678 € pour 27 structures sportives », trois grands chiffres, et une piste où chaque couloir porte une discipline](images/base-subventions-seance.png)
*Une question par page. Ici : de quoi parle-t-on ce matin ?*

**[Comment elle a été faite, et comment la refaire →](cas-subventions.md)**
