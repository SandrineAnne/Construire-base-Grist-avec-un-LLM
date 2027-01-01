# Maintenir et faire évoluer une base en service, sans que l'assistant lise les données

Une base adoptée vit : une formule à corriger, une colonne à ajouter, un widget à améliorer, une nouvelle table de suivi. L'assistant peut faire tout ce travail **sans jamais voir une donnée réelle et sans être branché sur la base en service**. Il travaille sur une copie qui a la même structure et des données fictives ; une personne habilitée reporte ensuite les changements avec un script lancé sur son poste.

## Pourquoi ne pas brancher l'assistant sur la base en service
- **Des droits « structure sans données » ne sont pas étanches.** Un compte qui peut ajouter une table et une formule peut, par une formule de recherche (`Table.lookupRecords(...)`), recopier dans une table qu'il voit des valeurs d'une table qui lui est cachée. Ne pas s'appuyer dessus.
- **Un assistant en ligne se connecte depuis Internet.** L'instance de l'organisation devrait être exposée ; ce n'est ni utile ni souhaitable.
- **Une erreur sur la copie ne coûte rien.** Sur la base en service, elle touche le travail de tous.

## La méthode
1. **Faire une copie sans données.** Dans Grist, menu de partage, « Dupliquer le document », case **« Comme modèle »** : toute la structure, les formules, les pages et les widgets, aucune ligne. La placer là où l'assistant travaille (Grist en ligne, données fictives acceptées) et la remplir de données fictives réalistes, cas difficiles compris. Pour une simple question de structure, `scripts/cartographier_grist.py` suffit (lancé sur le poste, il ne lit aucune valeur).
2. **L'assistant fait évoluer la copie** : il corrige, ajoute, réécrit, et teste tout sur les données fictives (`tester_widget.py`, `banc_widget.py`, parcours de test). Il tient la liste des changements en mots métier : ce sera le journal de la version.
3. **Télécharger la copie modifiée** (sans historique) et la remettre à la personne habilitée avec le journal.
4. **Reporter les évolutions** avec `scripts/reporter_evolutions.py`, sur le poste (lanceur, option 8) :
   - **Comparer** : `python3 reporter_evolutions.py copie.grist --base base.grist` (fichier de la base téléchargé sans historique, aucune clé). Le plan `evolutions/plan-evolutions.md` dit ce que le script reportera, ce qui reste à faire à la main et ce qui est laissé tel quel ; il ne contient aucune valeur des données et peut être transmis à l'assistant.
   - **Simuler sur la base en service** : `--serveur https://… --doc ID` avec la clé d'API dans `GRIST_API_KEY`. Le script télécharge une sauvegarde complète, compare, n'écrit rien.
   - **Appliquer**, d'abord sur une copie de la base en service (« Dupliquer le document », avec les données, sur l'instance), puis sur la vraie, base fermée aux autres utilisateurs : ajouter `--appliquer`.
5. **Faire les gestes à la main** listés dans le plan (cases à cocher), puis F5 et contrôle de cinq minutes.

## Ce que le script reporte, et ce qu'il laisse à la main
| Reporté par le script | À la main, listé dans le plan |
|---|---|
| tables et colonnes nouvelles (une page au nom de la table est créée avec elle) | renommer une table ou une colonne (à faire **avant** : le script refuse d'appliquer tant qu'un renommage est en attente) |
| formules, type des colonnes calculées | changer le type d'une colonne de saisie (Grist convertit les valeurs) |
| colonne de saisie qui devient calculée : recopie dans `<colonne>_avant_evol_<date>`, contrôlée **avant** de poser la formule | supprimer une table, une colonne, une page (jamais fait par le script) |
| colonne calculée qui devient une colonne de saisie (les valeurs sont gardées) | créer une page et ses affichages ; ranger le menu |
| libellés (sans renommer la colonne), descriptions, options d'affichage | coller le code d'un widget **nouveau** (fichier prêt dans `evolutions/widgets/`) et régler son accès |
| listes de choix, en gardant les valeurs ajoutées dans la base | couleurs conditionnelles |
| colonne affichée des références | droits d'accès (le script n'y touche jamais) |
| code des widgets Widget Creator déjà présents | |

## Les protections (celles de `evolution-sans-perte.md`)
- **Sauvegarde complète** téléchargée avant toute écriture ; si elle échoue, rien n'est fait.
- **Inventaire avant et après** de chaque table : lignes, valeurs remplies et empreinte de chaque colonne de saisie (la colonne de secours pour une colonne devenue calculée). Une ligne ou une valeur disparue ou changée : « ⚠ ARRÊT », écart noté dans `evolutions/journal-evolutions.md`, consigne de restaurer la sauvegarde.
- **Rien n'est supprimé ni renommé**, aucune règle d'accès n'est modifiée.
- **Le contrôle a été vu en échec** : `--essai-controle` (réservé aux essais, sur une copie) retire une ligne de l'inventaire final ; le script doit dire « ⚠ ARRÊT ».
- **Copie venue d'un Grist plus récent** que l'instance : signalé ; faire l'essai sur une copie de la base en service.

## Quand un défaut n'apparaît qu'avec les vraies données
Une valeur inattendue fait planter un widget, un calcul donne un résultat étrange. La personne habilitée rapporte **le message d'erreur exact** et décrit le cas **sans les valeurs** : « une date vide », « un nom avec une apostrophe », « une séance sans salle », « 2 000 lignes dans la table ». L'assistant reproduit le cas sur la copie avec une donnée fictive du même genre, corrige, ajoute le cas aux données fictives pour qu'il reste testé, puis on reporte comme ci-dessus. Ne jamais envoyer une capture ou un export de la base en service.

## Une base publiée, installée et remplie ailleurs
Une base prête évolue dans le dépôt pendant que d'autres s'en servent. Avec la clé `"mise_a_jour"` dans son `.json`, la page « Entretenir la base » fait tout, sans script ni clé :
1. `bases/assembler.py` écrit `structure.json` à côté de `versions.json` : chaque colonne, chaque formule, chaque texte livré, **et l'empreinte de ceux des versions d'avant**. Aucune ligne de données.
2. Dans la base, la page compare. Elle annonce : calculs corrigés, colonnes et tables nouvelles, écrans, pages.
3. **Une formule changée par le service ne ressemble à aucune version publiée** : elle est montrée, et laissée telle quelle si personne ne la coche.
4. **Une valeur réglée par le service n'est jamais changée.** Quand la base neuve en propose une autre, c'est une case à cocher, avec sa raison (`choix`).
5. Une ligne retirée par le service ne revient pas. Une colonne renommée ou supprimée arrête tout, sans rien écrire.
6. Ce qui a été saisi est relu avant et après, cellule par cellule ; la page dit le résultat. « Annuler » revient en arrière.

| Dans `mise_a_jour` | Sert à |
|---|---|
| `consigne` | ce que lit une base trop ancienne : elle met d'abord à jour « Entretenir la base », puis recommence |
| `choix` | ce que le service décide : `table`, les lignes visées (`si`, `vide`, `avant`), ce qu'on y met (`mettre`) |
| `droits` | ce qu'il faut savoir avant de refaire les droits |
| `renomme` | un geste d'entretien qui a changé de nom |

Avant chaque version : `tests/test_mise_a_jour_grist_reel.py` part des fichiers publiés autrefois, les remplit, les met à jour dans un vrai Grist, et vérifie que rien ne manque. `tests/test_bases.py` relit en plus chaque version de l'historique : **un écran publié mais oublié dans `versions.json` passerait pour « Modifié ici », et ne serait plus jamais mis à jour**. Un fichier donné à quelqu'un avant d'être publié pose le même problème : ajouter ses empreintes à `anciens`. Limites : le type d'une colonne saisie ne change pas, rien ne se renomme ni ne se retire.

## Ce qui reste du ressort d'un humain
Décider de la mise à jour, fermer la base pendant l'application, lancer le script avec sa clé, faire les gestes à la main, contrôler, et décider d'un retour arrière. La clé d'API reste sur le poste ; elle n'est jamais donnée à l'assistant.

## Ce que le gestionnaire fait sans assistant
L'essentiel, sans IA ni service informatique : ouvrir ou fermer un accès, tenir les listes, corriger une saisie, noter un geste, garder une copie, régler un seuil, noter une demande d'évolution. Tout est dans deux pages, « Entretenir la base » et « Gérer la base », et dans sa fiche : `gerer-la-base.md`.

**Ce qui demande une évolution**, donc cette méthode : une colonne ou une table nouvelle, une formule ou une alerte à changer, un tableau de bord ou une carte à compléter, une action au guichet, un écran à améliorer, une information à cacher à quelqu'un.

**Le chemin d'une demande** : notée dans « Gérer la base » avec un exemple inventé, retenue, regroupée avec d'autres, copiée d'un clic pour l'assistant. Une mise à jour toutes les quelques semaines vaut mieux qu'un report à chaque idée.

**Après le report** : « Refaire les droits » dans « Gérer la base », le tour des profils (`droits.md`), les fiches refaites (`scripts/fiches.py`), la demande marquée « Faite ».
