# Publier le dépôt pas à pas

Deux lieux de publication complémentaires :
- **GitHub** : la plus grande visibilité, y compris hors du secteur public ;
- **la forge de l'ADULLACT** (GitLab), coanimée avec la DINUM, pensée pour les collectivités et administrations.

Conseil : choisir **un dépôt de référence** (où l'on travaille) et faire de l'autre un **miroir** automatique, pour ne jamais maintenir deux versions à la main. Ci-dessous : la forge comme référence, GitHub en miroir (l'inverse fonctionne aussi).

Avant de commencer : dézipper `construire-base-grist-depot-github.zip` sur le poste. Le dossier obtenu contient `README.md`, `LICENSE`, `construire-base-grist/`, `tests/`…

---

## 1. GitHub (par le site, sans ligne de commande)

### 1.1 Le compte de l'organisation
1. Se connecter à github.com avec un compte professionnel (adresse de l'organisation).
2. Vérifier si l'organisation a déjà un compte GitHub (chercher son nom). Sinon : avatar en haut à droite → **Your organizations** → **New organization** → offre **Free**, nom explicite (ex. `departement-xxx`), adresse de contact générique.
3. Inviter au moins une seconde personne comme propriétaire (**People** → **Invite member**, rôle *Owner*), pour que le compte survive aux départs.

### 1.2 Le dépôt
1. Dans l'organisation : **Repositories** → **New repository**.
2. Nom : `construire-base-grist` ; description : « Méthode et scripts pour concevoir une base Grist avec un assistant IA » ; **Public**.
3. Ne cocher **ni** README, **ni** .gitignore, **ni** licence (ils sont déjà dans le dossier) → **Create repository**.

### 1.3 Déposer les fichiers
1. Sur la page du dépôt vide : lien **uploading an existing file**.
2. Glisser **le contenu** du dossier dézippé (les fichiers et sous-dossiers, pas le dossier lui-même) dans la fenêtre. Edge et Chrome acceptent les dossiers.
3. Vérifier que `.github/` et `.gitignore` sont bien partis : l'explorateur Windows masque parfois les fichiers commençant par un point ; sinon, les créer ensuite par **Add file** → **Create new file** en recopiant leur contenu.
4. Message de validation : « Version 2.28.0 » → **Commit changes**.

### 1.4 Présentation et vérification
1. Roue dentée à côté de **About** : ajouter les sujets `grist`, `base-de-donnees`, `ia`, `agent-skills`, `collectivites`, `secteur-public`, `francais`.
2. Onglet **Actions** : la vérification (`tests/verifier.py`) se lance seule ; attendre la coche verte. En cas de croix rouge, ouvrir le détail et transmettre le message.
3. **Settings** → **General** : laisser **Issues** activé (les retours arrivent là).

### 1.5 La version téléchargeable (Release)
1. Colonne de droite → **Releases** → **Create a new release**.
2. **Choose a tag** : taper `V2.28.0` → **Create new tag**.
3. Titre : « 2.28.0 » ; texte : recopier la section 2.28.0 de `CHANGELOG.md`.
4. Glisser le fichier `construire-base-grist.skill` dans la zone des fichiers joints, **attendre la fin de l'envoi**, puis **Publish release**. Sans lui, le README renvoie les utilisateurs de Claude vers une page vide : vérifier qu'il apparaît sous **Assets** (oublié ? bouton crayon, glisser le fichier, **Update release**).

### 1.6 Variante en ligne de commande (pour un informaticien)
```bash
cd construire-base-grist            # dossier dézippé
git init -b main && git add . && git commit -m "Version 2.28.0"
git remote add origin https://github.com/<organisation>/construire-base-grist.git
git push -u origin main
git tag V2.28.0 && git push origin V2.28.0
```

### 1.7 Le site d'essai (une seule fois)
1. Dans le dépôt : **Settings** → **Pages**.
2. **Source** : *Deploy from a branch* ; **Branch** : `main`, dossier `/ (root)` → **Save**.
3. Attendre une à deux minutes : l'adresse s'affiche en haut de la page. Le site se met ensuite à jour tout seul à chaque changement.

La page d'accueil du site est `index.html` ; elle propose les onze bases, à essayer dans le navigateur ou à télécharger. Dans une copie du dépôt sous un autre nom, changer `SITE`, `BRUT` et `DEPOT` en tête de `bases/assembler.py`, puis le relancer.

### 1.8 Montrer les démonstrations dans votre propre Grist
Ne jamais partager un compte ni une clé d'API : partager les **documents**, un par un, en lecture seule.
1. Dans [docs.getgrist.com](https://docs.getgrist.com), créer un espace réservé aux démonstrations et y importer les fichiers `.grist` de `construire-base-grist/assets/bases-types/`.
2. Pour chaque document : **Partager > Gérer les utilisateurs > Accès public : activé**, rôle **Lecteur**.
3. Copier l'adresse du document et lui ajouter `/m/fork` : le visiteur peut tout essayer, saisie comprise, **dans sa propre copie** ; l'original ne change pas. Sans `/m/fork`, il ne peut que regarder.
4. Vérifier dans une fenêtre de navigation privée, puis ajouter ces liens dans le tableau de `docs/demonstrations.md`, et dans `bases/catalogue.json` (clé `"grist"`) : l'assembleur les écrit sur la page de la base et sur celle du site.

Ces documents ne contiennent que des données fictives : ne jamais y mettre autre chose, tout y est public. Essayé le 23/12/2026 sur Grist 1.7.23, visiteur non connecté.

---

## 2. La forge de l'ADULLACT (GitLab)

### 2.1 L'accès
- La forge est une instance GitLab mise à disposition des membres de l'ADULLACT. Vérifier si l'organisation est adhérente, et les conditions d'ouverture d'un compte, sur le site de l'ADULLACT ou auprès de l'association : elles peuvent avoir évolué.
- Demander, si besoin, la création d'un **groupe** au nom de l'organisation, pour y ranger ses projets.

### 2.2 Le projet
1. Dans le groupe : **Nouveau projet** → **Créer un projet vide**.
2. Nom `construire-base-grist`, niveau de visibilité **Public**, **décocher** « Initialiser le dépôt avec un README ».
3. Déposer les fichiers : dans le projet vide, **Envoyer un fichier**, ou (plus simple pour un dossier entier) utiliser la variante en ligne de commande ci-dessous.
```bash
git remote add forge https://<adresse-de-la-forge>/<groupe>/construire-base-grist.git
git push -u forge main && git push forge V2.28.0
```
4. Le fichier `.gitlab-ci.yml` lance la vérification à chaque dépôt : **Compilation** (ou CI/CD) → **Pipelines**, attendre le statut « réussi ». Si la forge n'a pas d'exécuteur de pipelines disponible, le pipeline restera « en attente » : ce n'est pas une erreur du dépôt.
5. **Déploiement** → **Versions** → **Nouvelle version** : étiquette `V2.28.0`, notes reprises du `CHANGELOG.md`, et joindre `construire-base-grist.skill` (dans la description, glisser le fichier, ou l'ajouter comme lien vers le fichier).

### 2.3 Le miroir vers GitHub
Dans le projet de la forge : **Paramètres** → **Dépôt** → **Mise en miroir des dépôts** :
- adresse : `https://github.com/<organisation>/construire-base-grist.git` ;
- sens : **Push** ;
- authentification : un **jeton GitHub** (GitHub → Settings → Developer settings → *Fine-grained tokens*, accès au seul dépôt, droit *Contents : Read and write*) ;
- valider. Chaque modification sur la forge part ensuite seule vers GitHub.

---

## 3. Faire connaître le projet

1. **code.gouv.fr** recense les comptes et dépôts publics des organismes publics : suivre la procédure indiquée sur le site pour faire référencer le compte GitHub ou le groupe de la forge de l'organisation (une fois le compte référencé, ses dépôts publics apparaissent).
2. **Comptoir du libre** (ADULLACT) : catalogue des logiciels libres utilisés par les collectivités ; y déclarer le projet et l'organisation comme utilisatrice.
3. Annoncer : post LinkedIn, réseaux métiers (Grist, numérique territorial), communauté Grist.

---

## 4. Après la publication
- **Répondre aux tickets** selon l'engagement affiché dans le README (même « sans support garanti », un mot de réponse est apprécié).
- **Nouvelle version** : modifier, `python3 tests/verifier.py`, mettre à jour `CHANGELOG.md`, nouvelle étiquette (`V2.28.0`), nouvelle version publiée avec le fichier `.skill` régénéré.
- **Jamais de données réelles** dans les exemples, les tests ou les tickets.
