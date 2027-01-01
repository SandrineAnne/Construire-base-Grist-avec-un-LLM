# Maintenance de la base, pour la DSI

> Pour la direction des systèmes d'information, ou toute personne qui administre l'instance Grist. **Pas de service informatique ?** La section suivante suffit. L'installation d'une base : `fiche-service-informatique.md`. Ici : la garder en marche, la restaurer, la faire évoluer, l'arrêter proprement.
> Une fiche à compléter sort pour chaque base : `python3 scripts/fiches.py ma-base.json --pour dsi --dossier fiches`.

## Sans service informatique
Une association, un commerce, une personne seule : prendre un Grist **hébergé** plutôt que l'installer. Versions, pannes et certificats sont alors l'affaire de l'hébergeur. Restent cinq gestes :
1. **Une copie par mois, ailleurs que dans Grist** : partage, « Télécharger » le document. Elle contient tout, données comprises : la ranger à l'abri.
2. **La rouvrir une fois par an** : « Ajouter », « Importer un document », compter les lignes, supprimer l'essai.
3. **Deux propriétaires** dès qu'on est plusieurs. Mot de passe solide, double vérification du compte si l'hébergeur la propose.
4. **Des données de personnes ?** Regarder où l'hébergeur les range, et ce que dit son contrat, avant de les y mettre. La CNIL a des [guides pour les petites structures](https://www.cnil.fr/fr/thematiques/tpe-pme).
5. **Une panne** : « Historique du document », « Instantanés » ; à défaut, la copie du mois.

Limites de l'offre gratuite de getgrist.com, relevées le 28 décembre 2026 : 5 000 lignes par document, instantanés gardés 30 jours ([tarifs](https://www.getgrist.com/pricing/)), dix membres par site d'équipe ([limites](https://support.getgrist.com/limits/)). À revérifier avant de les annoncer.

Les parties 4, 7, 8, 10 et 11 ci-dessous servent à tous. Les autres supposent qu'on tient le serveur.

## Six règles
1. **Sauvegarder avant tout geste**, et avoir déjà restauré une fois.
2. **Remettre en marche avant de comprendre.** Revenir à la dernière copie saine, chercher ensuite.
3. **Ne jamais changer la forme de la base en service** (colonnes, formules, écrans) : copie, essai, report.
4. **Un défaut corrigé, un contrôle ajouté** : dans la base (« Entretenir la base ») ou dans les essais.
5. **Chaque intervention est notée** : date, symptôme, cause, remède, durée.
6. **Aucune donnée réelle hors de l'instance** : ni ticket, ni capture, ni assistant IA. Un défaut se rejoue avec des données inventées.

## 1. Qui fait quoi
| | Gestionnaire de la base | DSI | Assistant IA |
|---|---|---|---|
| Accès des personnes, listes, gestes d'entretien | **fait** | – | – |
| Droits | pose, d'un clic ; vérifie | relit sur demande | prépare la description |
| Copie manuelle du mois | **fait** | – | – |
| Sauvegarde du serveur, restauration | demande | **fait** | – |
| Version de Grist, failles, certificats | prévenu | **fait** | aide à lire les notes de version |
| Évolution de la base | décide, valide l'essai | applique, ou laisse le gestionnaire appliquer | **prépare**, sur une copie sans données |
| Incident | premier contact des utilisateurs | **résout** | rejoue le cas, inventé |
| Données de personnes exposées ou perdues | prévient aussitôt | **RSSI, DPO** : 72 heures pour notifier la CNIL s'il y a un risque | – |

## 2. À la mise en service
- [ ] **Où vit le document** : dans un espace de travail d'un **site d'équipe** dont la DSI est propriétaire, avec l'accès hérité. Un document rangé dans l'espace personnel de quelqu'un part avec lui.
- [ ] **Classe** : essentielle (le service s'arrête sans elle), importante, confort. Elle fixe la fréquence des sauvegardes et le délai de remise en marche.
- [ ] **Connexion obligatoire** : `GRIST_FORCE_LOGIN=true` ; aucun document partagé publiquement, sauf décision écrite.
- [ ] **Formules isolées** : `GRIST_SANDBOX_FLAVOR=gvisor`. Une formule est du Python exécuté sur le serveur.
- [ ] **Sorties** : `ALLOWED_WEBHOOK_DOMAINS` vide ou limité ; `GRIST_TELEMETRY_LEVEL=off`.
- [ ] **Écrans** : « Widget Creator » autorisé ; code relu ; adresses de la fiche ouvertes, ou bibliothèques hébergées en interne.
- [ ] **Droits posés** et essayés, deux gestionnaires inscrits.
- [ ] **Une restauration réussie**, chronométrée.

## 3. Sauvegarder
| Quoi | Où, par défaut dans l'image Docker | Pourquoi |
|---|---|---|
| Les documents, `*.grist` | `/persist/docs` | tout le contenu, droits et écrans compris |
| La base centrale, `home.sqlite3` ou PostgreSQL | `/persist` | qui existe, qui partage quoi, dans quel espace |
| Les réglages : fichier compose, variables, `GRIST_SESSION_SECRET` | hors du volume | redémarrer ailleurs |
| Les pièces jointes, si elles sont rangées à l'extérieur | stockage compatible S3 | sinon elles sont dans le `.grist` |

- **À chaud**, ne pas copier un `.grist` ouvert : `sqlite3 document.grist ".backup copie.grist"`, ou l'API, `GET /api/docs/{id}/download`. À froid : arrêter le service, copier le volume.
- **Prendre documents et base centrale ensemble** : un `.grist` renommé, ou inconnu de la base centrale, n'apparaît plus dans Grist.
- **Les instantanés de Grist ne sont pas une sauvegarde.** Sur sa propre instance, ils demandent un stockage compatible S3 avec versions. Et ils disparaissent avec le document : corbeille de 30 jours, puis plus rien.
- Fréquence proposée : chaque nuit, gardée un mois ; une par mois, gardée un an ; une copie hors du serveur. Essentielle : ajouter un passage à midi. Vérifier que cette durée respecte celle des données de personnes.

## 4. Restaurer
**Jamais par-dessus, d'abord à côté.**
1. Prévenir : plus personne ne saisit.
2. Importer la copie comme nouveau document (« Ajouter », « Importer un document »).
3. Comparer : nombre de lignes des tables principales, dernière saisie, les écrans s'ouvrent.
4. Remplacer sur place : `POST /api/docs/{id}/replace`, corps `{"sourceDocId": "…"}`. **Le lien et les partages restent.** À défaut, garder la copie sous un autre nom et refaire les partages.
5. Regarder « Gérer la base » : les droits sont dans le document, ils reviennent avec lui. Rouvrir. Ressaisir ce qui manque depuis la copie.
6. Supprimer la copie de travail : elle contient de vraies données.

**L'exercice, une fois par an.** Restaurer une copie de la veille, chronométrer, noter. Une sauvegarde jamais restaurée n'en est pas une. Essai du 28 décembre 2026, Grist 1.7.23 : copie à chaud, trois lignes effacées, restauration sur place ; 30 lignes sur 30, partages intacts.

| Date | Copie du | Durée | Lignes attendues, retrouvées | Écrans | Par |
|---|---|---|---|---|---|
| … | … | … | … | … | … |

## 5. Tenir Grist à jour
- **Figer la version** dans le fichier compose (`gristlabs/grist:1.7.23`), jamais `latest` en production.
- Des versions sortent très souvent. Passer **chaque mois**, et sans attendre pour une faille annoncée : dépôt `gristlabs/grist-core` (versions et avis de sécurité), bulletins du CERT-FR, sans oublier Node.js, le frontal et l'image de base.
- **Une mise à jour convertit les documents.** Un document ouvert par la nouvelle version peut être refusé par l'ancienne : revenir en arrière veut dire restaurer. Donc : sauvegarde, instance de test avec une copie, puis production.
- **Essai de dix minutes** sur la copie : chaque page s'affiche ; une saisie, une correction, une annulation ; le tableau de bord ; un PDF ; « Gérer la base » dit toujours « Les droits sont posés » ; un compte lecteur ne voit pas plus qu'avant.
- Plusieurs instances : même version partout, sinon un modèle fait sur l'une est refusé par l'autre.

## 6. Comptes, partages, clés
- **Tous les six mois**, avec le gestionnaire : la liste de « Gérer la base », les partages du document, ceux de l'espace et du site d'équipe. Ils doivent dire la même chose.
- **Un accès au site d'équipe donne tous ses documents.** Partager le document, pas le site.
- **Une clé d'API vaut le compte entier**, tous ses documents compris. Une par usage, sur un compte dédié, avec le profil le plus bas possible ; rangée dans un coffre ; supprimée quand l'usage cesse. Le robot de nuit n'a besoin que de lire (`assets/automatique/LISEZMOI.md`).
- **Pas de compte générique** : l'historique et « Créé par » n'auraient plus de sens.
- Un départ : couper le compte dans l'annuaire ne retire pas la clé d'API. Vérifier les deux.

## 7. Faire évoluer
Méthode : `maintenance-base-en-service.md` et `evolution-sans-perte.md`. L'essentiel :
1. Les demandes retenues sortent de « Gérer la base », groupées.
2. L'assistant travaille sur une copie sans données ; le gestionnaire l'essaie.
3. `scripts/reporter_evolutions.py` compare, simule, sauvegarde, applique, puis compte chaque ligne et chaque valeur. Il ne supprime ni ne renomme rien, et ne touche pas aux droits. D'abord sur une copie de la base en service.
4. **« Refaire les droits »**, tour des profils, fiches refaites, version notée.

**Les écrans seuls** se mettent à jour dans « Entretenir la base », par un propriétaire. « Planning en temps annualisé » y met aussi à jour ses calculs, dans une base déjà remplie ([comment](maintenance-base-en-service.md)) : copier alors `structure.json` avec `versions.json`. L'adresse proposée est celle d'un dépôt public. Pour la tenir en interne : copier le dossier `ecrans/` de la base et son `versions.json` sur un serveur interne ou un GitLab, relire chaque version, écrire cette adresse dans la page. Un écran lit toute la base : ne prendre que d'une adresse de confiance.

## 8. En cas d'incident
| Ce qu'on voit | D'abord | Ensuite |
|---|---|---|
| Grist ne répond plus | relancer le service, prévenir les gestionnaires | journal du serveur, place sur le disque, mémoire, certificat |
| **Un seul** document ne s'ouvre plus | un propriétaire choisit « Passer en mode récupération », ou `POST /api/docs/{id}/recover` : formules arrêtées, propriétaires seuls | corriger la formule, recharger (`POST /api/docs/{id}/force-reload`) ; sinon restaurer |
| La base est lente | combien de lignes, combien de personnes ; recharger le document | minuteur de formules (`…/timing/start`, puis `stop`) ; une formule qui parcourt toute une table à chaque ligne ; pièces jointes |
| Une page reste blanche | F5, autre navigateur | accès complet du widget, adresse bloquée, navigateur ancien (`compatibilite-navigateurs.md`) |
| « La structure de la base a changé » | annuler le dernier changement de colonne | remettre le nom d'origine de la colonne |
| « Ce compte peut lire, pas modifier » | son profil dans « Gérer la base » | son rôle dans le partage |
| Une personne voit trop | **retirer son accès**, puis regarder | droits posés ? colonne calculée qui répète (`droits.md`) ? partage du site d'équipe ? DPO |
| Des lignes ont disparu | plus personne ne saisit | « Historique du document » dit qui et quand ; restaurer à côté, comparer |
| Plus aucun propriétaire | un propriétaire du **site d'équipe** reprend le document | inscrire deux gestionnaires ; si le document était dans un espace personnel, le déplacer |
| Une clé ou un compte a fui | supprimer la clé, couper le compte | historique du document, RSSI, DPO |

**Mode dégradé** : la dernière copie du mois, exportée en Excel, rangée dans un dossier protégé, suffit souvent à tenir une journée. L'écrire dans la fiche pour une base essentielle.

## 9. Surveiller
- **Chaque nuit, sans rien installer dans Grist** : `assets/automatique/` prévient quand un contrôle de la base passe au rouge, ou quand elle ne répond plus.
- Tous les six mois : taille du `.grist`, nombre de lignes, pièces jointes inutiles (`POST …/attachments/removeUnused`).
- L'adresse `/status` de l'instance se branche sur la supervision habituelle.

## 10. Données de personnes
- **L'historique garde ce qu'on efface.** Une fiche supprimée reste lisible dans l'historique, les instantanés et les sauvegardes. Quand un effacement est dû : effacer, raccourcir l'historique (`POST /api/docs/{id}/states/remove`, corps `{"keep": 1}`), puis laisser vieillir les sauvegardes. Le dire au DPO.
- Les durées de conservation sont des gestes d'« Entretenir la base », avec quelqu'un en face.
- **Un fichier « structure » peut être plein.** Avant de transmettre une base à qui que ce soit : `python3 scripts/cartographier_grist.py fichier.grist --vide`. Pour une copie vide : « Dupliquer le document », case « Comme modèle ».

## 11. Arrêter une base
Décision du service et de l'archiviste. Exporter en Excel et garder le `.grist` (un fichier SQLite, lisible sans Grist) selon la durée prévue ; retirer les partages, laisser un propriétaire ; supprimer les clés et le robot ; après la corbeille de 30 jours, il ne reste que les sauvegardes. Noter la date de leur effacement.

**Changer d'outil, d'IA ou d'hébergeur** reste possible à tout moment : le `.json` de la base la reconstruit sur une autre instance, le `.grist` s'importe ailleurs, aucun écran n'appelle une IA.

## 12. Le dossier, et l'heure annuelle
À garder ensemble : la description `.json`, une copie **vide** du document, les trois fiches, le journal des versions et des incidents, le tableau des restaurations.
**Une heure par an**, DSI et gestionnaire : la base sert-elle encore ? qui la tient ? restauration refaite ? version de Grist ? clés ? durées de conservation ? demandes en attente ?

## Sources
[Installer et tenir sa propre instance](https://support.getgrist.com/self-managed/) · [Instantanés, page publiée par l'État](https://grist-docs.beta.numerique.gouv.fr/automatic-backups/) · [Variables de Grist](https://github.com/gristlabs/grist-core#environment-variables) · code de `grist-core` 1.7.23 pour les adresses de l'API. Lu le 28 décembre 2026. **Pas essayé** : stockage S3, PostgreSQL, plusieurs serveurs.
