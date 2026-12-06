# Journal des versions

## 1.4.0 — 2026-12-06
- **Le modèle de guichet fait désormais tout ce que décrit la méthode** (`assets/widgets-modeles/guichet.html`, version 2.0.0). Jusqu'ici, le modèle ne savait qu'ajouter des lignes ; le reste était à reconstruire à partir du texte. On n'adapte toujours que le bloc `CONFIG`.
- **Importer un fichier Excel, un CSV ou des cellules copiées-collées**, sans rien installer : lecteur `.xlsx` inclus dans le widget (aucune bibliothèque extérieure), ligne des titres et colonnes retrouvées d'après les synonymes (`syn`), feuilles aux mêmes titres importées d'un coup (un onglet par site ou par famille), « la même valeur pour toutes les lignes », noms écrits autrement reconnus, nom inconnu rattaché à la main puis appris, aperçu, une seule écriture. Fichier réimporté : rien à écrire ; valeur déjà saisie : jamais remplacée ; correspondance retenue dans une table `Modeles_import` (facultative).
- **Consulter** : action « Voir… » (fiche d'identité d'un objet, rubriques liées, bouton de l'action utile dans chaque rubrique, impression). **Suivre** : changer un statut, noter la suite donnée, date de clôture posée seule, sans écraser ce qu'un collègue vient de modifier.
- **Accueil pensé pour un nouvel arrivant** : encadré « Nouveau dans l'équipe ? » (situations du métier → action, lexique), recherche, chiffres du jour, « Je faisais ça dans mon tableur », actions rangées par intention, une phrase sous le titre de chaque action.
- **Retour toujours possible** : barre collée en haut, bouton en bas, touche Échap, confirmation si une saisie n'est pas enregistrée ; le site sur lequel on travaille est gardé d'une action à l'autre.
- Tests : `tests/test_guichet.py` étendu (nouvel arrivant, « Voir », retour, suivi, import d'un classeur à deux feuilles, d'un CSV, de cellules collées, import simultané d'un collègue, dates des tableurs) sur Chromium, Firefox et WebKit ; test d'injection étendu à toutes les vues et vérifié par des failles volontaires ; nouveau `tests/test_guichet_grist_reel.py`, à lancer contre un Grist de test.
- README : captures d'écran du modèle (accueil, import, fiche), sur les données fictives.

## 1.3.0 — 2026-12-06
- **Tout se termine au guichet.** Nouvelle règle dans `references/guichet.md`, tirée d'une impasse rencontrée en service : le guichet reconnaissait un fichier puis renvoyait vers une autre page, sans rien importer. Une page existante s'affiche désormais dans le guichet : `assets/pages-integrees/pont.html` (remplace l'accès direct à Grist dans la page) et `hote.js` (cadre côté guichet, messages limités à trois appels et acceptés du seul cadre ouvert). Test `tests/test_pages_integrees.py` sur Chromium, Firefox et WebKit.
- **Importer n'importe quel tableur au guichet** : méthode de l'assistant (ligne des titres, nature des lignes, correspondance des colonnes par synonymes, colonnes sans équivalent gardées en commentaire, valeurs saisies jamais remplacées, modèle de fichier retenu) et pièges rencontrés (motifs trop larges, fiche prise pour un tableau de suivi).
- Guichet : suivre autant que créer (lever une anomalie, noter un contrôle), retour toujours visible, recherche et chiffres du jour à l'accueil, encadré « Je faisais ça dans mon tableur ».
- Icônes : symboles Unicode 6.0 seulement (carrés vides sur les postes sous Windows ancien), dans `compatibilite-navigateurs.md`.

## 1.2.0 — 2026-12-05
- **Guichet : une seule page d'entrée pour faire adopter la base.** Nouveau modèle `assets/widgets-modeles/guichet.html` : des actions dans les mots du métier (ajouter un site, un équipement, enregistrer un contrôle avec son rapport, signaler une anomalie) qui écrivent directement dans les vraies tables, sans table « surcouche ». On n'adapte que le bloc `CONFIG` (tables, champs, clé métier, cas proches) ; les colonnes absentes de la base sont ignorées et signalées.
- **Aucun doublon, en deux vérifications** : avant d'écrire, relecture de la base et comparaison sur une clé simplifiée (« P 12 », « p-12 » et « P12 » sont égaux) : doublon exact refusé, date à quelques jours près, texte très proche ou fichier du même nom à confirmer ; après avoir écrit, nouvelle relecture : si un collègue a enregistré la même chose au même instant, les deux lignes sont réunies (la plus ancienne reste, chacun ne retire que la sienne). Double clic sans effet, écriture en une seule action (Ctrl+Z).
- Nouvelle fiche `references/guichet.md` : pourquoi pas une table surcouche, quand proposer un guichet, questions à poser (actions, utilisateurs d'aujourd'hui et de demain, ce qui se crée tout seul, suite des signalements), clés métier, pièces jointes (en-tête `X-Requested-With` exigé par Grist), menu « Pour aller plus loin », droits par profil (mainteneur, chargé, lecteur, contributeur) et leurs limites avec les widgets.
- Méthode : étape 4 bis dans `SKILL.md`, principe « une base adoptée a une porte d'entrée », question et signaux dans le questionnaire, ordre du menu et clé métier dans la modélisation, rubriques guichet et utilisateurs dans la fiche de cadrage, profils et règles d'accès dans la fiche pour le service informatique, `PROMPT-SYSTEME.md`.
- `widgets.md` : dépôt d'un fichier en pièce jointe ; règle « vérifier encore après avoir écrit ».
- Tests : `tests/test_guichet.py` (même chose écrite autrement, double clic, deux enregistrements simultanés, date proche, texte proche, fichier déjà déposé, colonnes absentes) sur Chromium, Firefox et WebKit ; test d'injection étendu au guichet ; `verifier.py` contrôle les 6 widgets.

## 1.1.0 — 2026-12-04
- **Analyseur de rapports (widget 0.3.0) : relancer l'analyse d'un même rapport remplace la précédente au lieu de s'y ajouter.** Les constats sont rapprochés un pour un des anomalies déjà produites par le widget et les mettent à jour (texte, gravité, équipement) sans changer leur statut ni le commentaire du bureau ; une anomalie du même rapport qui n'est plus retenue est retirée, sauf si elle est déjà suivie (statut changé, date de levée, commentaire) ; une anomalie saisie à la main n'est jamais touchée. Bandeau qui annonce les ajouts, mises à jour, retraits et anomalies gardées ; écriture en une seule action (un seul Ctrl+Z) ; garde contre le double clic ; relecture de la table avant d'analyser et avant d'écrire (un statut changé entre-temps par un collègue est pris en compte).
- Règles « widget qui écrit » (`references/widgets.md`) : relire avant d'écrire, clé tolérante, refaire remplace au lieu d'ajouter, ne jamais toucher à ce qu'un humain a saisi ou suivi, annoncer puis dire ce qui a été écrit, un seul enregistrement à la fois ; écriture groupée par `applyUserActions`. Même règle dans `SKILL.md` et `PROMPT-SYSTEME.md`.
- Reprise des données (`references/reprise-donnees.md`) : import par vagues d'une base en service, sans vider ni dupliquer (mise à jour sur une clé stable, réimport testé deux fois), repérage des doublons venus d'une saisie à la main.
- `tester_widget.py` : `applyUserActions` simulé (tout ou rien, colonne inconnue refusée comme dans Grist) ; page de test déclarée en UTF-8 (accents corrects sous WebKit).
- Schéma d'exemple et données de test : colonnes `Famille`, `Date_constat`, `Date_levee` et `Suite` de la table Anomalies, que les widgets modèles écrivaient déjà (une base construite d'après l'exemple refusait l'enregistrement).

## 1.0.0 — 2026-12 (première publication)
- **Parcours selon l'infrastructure** : assistant en ligne ou local, Grist en ligne, auto-hébergé ou instance mutualisée ; une seule question posée à l'agent (`references/parcours.md`).
- **Nouvelle étape 7 « Reprendre les données réelles »** (`references/reprise-donnees.md`) : modèles d'import, remise en forme sur le poste, import par l'interface ou par l'API, contrôles.
- **Nouveaux outils** : `modeles_import.py`, `convertir_grille.py` (grilles calendrier, avec ou sans matin / après-midi, jours fériés calculés), `importer_grist.py` (contrôles avant écriture, références résolues, comptes vérifiés).
- **Lanceurs à double-cliquer** (Mac, Linux, Windows).
- **Fiche pour le service informatique** (`references/fiche-service-informatique.md`).
- **Point de départ « captures d'écran »**, avec rappel de masquer les noms.
- `inspecter_grist.py` : signale l'historique du document, les adresses de courriel présentes, la langue et le fuseau.
- `creer_base_grist.py` : certificat interne (`--cafile`), erreurs réseau expliquées, fuseau Europe/Paris, références non trouvées signalées, clé de table reprise du schéma.
- `tester_widget.py` : le Grist simulé garde les écritures.
- `analyser_tableurs.py` : repère les grilles calendrier.
- Documentation : limites des widgets (identité, mémoire), téléchargement sans historique, plan de repli quand le connecteur ne peut pas ajouter de colonne.
- Licence EUPL 1.2, mentions des composants tiers.
