# Le robot de nuit

**Le service travaille dans Grist la journée. Au matin, la page publique est à jour.** Personne ne touche à un fichier.

[➜ La page fabriquée par le robot, avec des données inventées](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/docs/robot/) · [➜ Son journal](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/docs/robot/journal.html)

## Ce qu'il sait faire

| Travail | Dans `robot.json` | Exemple |
|---|---|---|
| **Publier** une page tirée de la base, avec sa recherche et son fichier pour tableur | `pages` | les subventions votées, un annuaire de services, un agenda |
| **Surveiller** la base : un courriel si un contrôle passe au rouge | `surveiller` seul | la page « Entretenir la base », lue chaque nuit |
| **Relever** un fichier public et le ranger pour un écran de la base | `releves` | une liste officielle de data.gouv.fr |

La mise à jour des écrans en un clic est à part : `../ecrans/LISEZMOI.md`.

## Avant tout : ce qui sort est public
- **Seules les colonnes nommées sortent.** Les autres restent dans Grist.
- **Il refuse un courriel ou un numéro de téléphone**, sauf si on l'écrit : `"coordonnees": true`.
- **Il ne dit jamais le contenu d'une case dans ses messages** : le journal d'un dépôt public se lit de partout.
- **Une base sur des personnes ne se publie pas.** La personne chargée de la protection des données donne son accord avant la première nuit.
- **Pas de copie de la base dans un dépôt.** Une sauvegarde se garde ailleurs, dans un endroit fermé.

## Le mettre en route
1. Dans le dépôt : copier ce dossier sous le nom `automatique/` (sans `exemple/`), et `exemple/robot.json` à la racine.
2. Dans `robot.json` : `serveur`, `base` (l'identifiant, dans l'adresse du document), les colonnes. Enlever `"exemples": true`. Mettre `"site": "site"`.
3. Dans Grist : un compte qui peut **seulement lire** cette base. Sa clé : « Paramètres du profil », « Clé d'API ».
4. Dans le dépôt : ranger la clé dans un secret nommé `GRIST_CLE`. Jamais dans un fichier, jamais dans une conversation avec un assistant.
5. Copier `tache-github.yml` sous le nom `.github/workflows/nuit.yml`. Pour GitLab : `gitlab-ci.yml` sous le nom `.gitlab-ci.yml`.
6. Mettre le site en ligne (GitHub : Settings, Pages), puis lancer une première fois à la main (Actions, « Run workflow »).

Essayer d'abord sur son poste : `python3 automatique/robot.py robot.json --essai`. Aucun module à installer.

## Les réglages d'une page

| Réglage | Ce qu'il fait |
|---|---|
| `fichier`, `titre`, `role` | le nom du fichier, le titre, une phrase |
| `une`, `des` | « 320 **subventions votées** » |
| `table`, `garder` | la table, et les lignes à garder : `{"Situation": ["En cours", "Clos"]}` |
| `colonnes` | `[{ lire, nom, unite, total, filtre }]`. La première est le titre de la carte, la deuxième la ligne dessous. `Organisme.Nom` suit un lien |
| `trier` | un nom de colonne publiée ; `-Montant` : du plus grand au plus petit |
| `au_moins`, `baisse_max` | en dessous de tant de lignes, ou s'il en disparaît plus de 30 % d'un coup, il ne publie pas |
| `coordonnees`, `exemples` | laisse passer courriels et téléphones ; laisse passer les lignes d'exemple, en le disant |

Un relevé : `{ "adresse": "https://…", "fichier": "communes.json", "colonnes": {"code": "code_commune"}, "au_moins": 100 }`. Un écran le lit à l'adresse du site ; il n'entre pas dans la base.

## Ce qu'il vérifie chaque nuit
Les contrôles de la base sont au vert, les colonnes existent, aucune formule en erreur, assez de lignes, pas de baisse brutale, chaque carte a un titre, aucun courriel ni téléphone. **Un seul refus, et l'ancienne version reste.**

## Ce qu'il ne fait pas
- **Il n'écrit jamais dans la base.** Une clé en lecture seule lui suffit.
- **Il ne décide de rien** : ce qui doit être relu l'est par une personne, avant. Pour qu'une ligne attende une signature, la filtrer avec `garder`.
- **Il n'appelle aucune IA.**
- **GitHub arrête les tâches de nuit** d'un dépôt public resté soixante jours sans activité. Un clic les relance.

## Ce qui a été essayé
Sur un fichier `.grist` et sur un vrai Grist avec une clé. La tâche GitHub reprend celle d'un robot en service sur une autre base. **GitLab : écrit, jamais essayé.**

```
robot.py            lit, vérifie, fabrique. Python seul, aucun module
page.html           l'allure de la page publique
journal.html        l'allure du journal
tache-github.yml    la tâche de nuit, GitHub
gitlab-ci.yml       la même, GitLab
exemple/            les réglages de la page des subventions votées ; le résultat est dans « docs/robot » du dépôt
```
