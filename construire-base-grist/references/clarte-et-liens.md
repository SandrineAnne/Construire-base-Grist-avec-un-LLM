# Une base comprise d'emblée, et des liens qui tiennent

Deux exigences pour toute base livrée. Elles se vérifient avant de dire « c'est prêt ».

## A. Le rôle de chaque page se lit en une seconde

Une personne qui ouvre la base pour la première fois doit savoir, sans défiler et sans aide : à quoi sert cette page, et quoi y faire.

1. **Le nom de la page dit de quoi il s'agit.** « Mettre à jour les règles RH », pas « Mettre à jour avec une IA » : dire ce qui est mis à jour, pas l'outil employé.
2. **Chaque écran dit son rôle en une phrase**, sous son nom (`ecrans.md`, C). Le bandeau seul (`assets/widgets-modeles/bandeau-role.html`) ne sert plus que de dépannage, au-dessus d'une page de Grist qu'on ne peut pas encore remplacer.
3. **Le grand titre dit où on en est**, pas de quoi parle la page : « 16 équipements : 2 en retard ».
4. **Une page visuelle dit son rôle dans une phrase, au-dessus du premier chiffre.**
5. **Une mise à jour se fait en pas à pas**, cinq gestes au plus, sur une ligne, avec un essai qui n'écrit rien.
6. **Tester à la taille d'un petit écran** : 1260 × 640 pour la fenêtre, soit environ 970 × 475 pour un widget. Le bandeau prend moins de quatre dixièmes de la hauteur, l'image commence sans défiler, la recherche ne chevauche rien. `assets/ecrans/tester.py` le mesure. Au besoin : `@media (max-height: 640px)`.
7. **Cartes et graphiques en clair** par défaut. Le mode sombre suit seulement le réglage de Grist.

### Écran ou tableau ?
La réponse est donnée : un écran, toujours. Une page de tableau, même avec un bandeau, reste un tableau à déchiffrer. Le choix entre écran réglé, formulaire de Grist et « Données source » se fait par geste : `ecrans.md`, A.

## B. Un même mot, un même nombre, partout

Deux pages qui donnent deux chiffres pour la même chose, et la confiance est perdue.

- Écrire la règle de comptage une fois, en une phrase : « en cours = à répondre + en attente ». Les pages, les onglets et les messages la suivent, avec les mêmes mots.
- Montrer le total **et** ses parts, qui s'additionnent : « 12 en cours : 9 à répondre, 3 en attente ».
- Les exemples inventés sont comptés partout, ou nulle part.
- Avant de livrer : ouvrir toutes les pages côte à côte et relever chaque nombre.

## C. Des liens solides

1. **Jamais un texte recopié à la place d'un lien.** Toute colonne qui désigne une ligne d'une autre table est une Référence. Aussi à l'intérieur d'une même table : « Remplace » mène à l'ancienne ligne.
2. **Une valeur du genre « aucune » n'est pas un lien** : une case à cocher à part.
3. **Un code officiel relie tout seul** : `Communes.lookupOne(Code_Insee=$Code_Insee)`.
4. **Supprimer une ligne vide sans prévenir tous les liens qui y mènent.** Pour ce qui signe ou porte un travail (fonctions, services) : une case « Ne sert plus », que les listes de choix respectent, et les anciennes signatures restent.
5. **Une ligne ajoutée à la main a son état et sa date** : formule à la création (`"À faire"`, `TODAY()`). Une ligne sans état n'est comptée nulle part.
6. **Chaque lien a son contrôle dans la base** : lien obligatoire vide, nom en double, signature sans auteur, état inconnu, ligne remplacée encore visible, travail confié à une fonction qui ne sert plus.

### Vérifier
```bash
python3 scripts/verifier_liens.py base.grist        # carte des liens, liens cassés, formules en erreur, valeurs hors liste, doublons
```
Le script signale aussi les colonnes de texte qui reprennent les valeurs d'une autre table : ce sont des liens à créer.

Puis **essayer de casser une copie**, jamais la base en service : supprimer une fonction, une commune, vider un état, donner deux fois le même nom, renommer. La base doit tout signaler, et un renommage ne doit rien casser.

## D. Un fichier à installer ailleurs

Un `.grist` téléchargé garde l'historique complet et l'adresse de courriel des auteurs.
```bash
python3 scripts/nettoyer_modele.py base.grist modele.grist Demandes:Exemple
```
Il travaille sur une copie, retire l'historique, compacte, et **refuse** s'il reste une adresse, un lien cassé, ou une ligne sans la case « Exemple ».

- **Version de l'instance cible.** Widget Creator existe depuis Grist 1.7.22 ; la structure 48 demande la 1.7.23. L'instance de l'État (`grist.numerique.gouv.fr`) servait la 1.7.23 le 26 décembre 2026.
- **Essai réel sans Docker** : le code de grist-core se construit en quelques minutes (`yarn install`, `yarn run build:prod`, Python dans `sandbox_venv3`), puis `GRIST_SANDBOX_FLAVOR=unsandboxed` sur sa propre machine. Importer, ouvrir chaque page, écrire une ligne.
- **Livrer une page de gestes** à côté du fichier : télécharger, ouvrir Grist, « Ajouter », « Importer un document », puis comment voir que tout marche.

## E. Données publiques relues par un programme

Un nom de catégorie n'est jamais écrit deux fois pareil. Vécu : « Cher (18 ) », avec une espace, faisait disparaître un département entier. Après chaque lecture, vérifier qu'**aucune catégorie attendue n'est vide**, et refuser le relevé sinon.
