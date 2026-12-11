# Instructions pour les agents de code et assistants IA

Ce dépôt contient une méthode et des scripts pour concevoir et construire une base de données Grist.

- La méthode complète est dans `construire-base-grist/SKILL.md` (format « Agent Skills », lisible par tout assistant) ; les détails sont dans `construire-base-grist/references/`.
- Pour un assistant sans prise en charge des skills : `construire-base-grist/PROMPT-SYSTEME.md`.
- Scripts (Python 3.10+, dans `construire-base-grist/scripts/`) : analyser l'existant (`analyser_structure.py`, `analyser_tableurs.py`, `analyser_documents.py`, `analyser_formats.py`), valider le schéma (`valider_schema.py`), construire par l'API (`creer_base_grist.py`), inspecter un .grist (`inspecter_grist.py`), tester un widget (`tester_widget.py`), reprendre les données réelles (`modeles_import.py`, `convertir_grille.py`, `preparer_import.py`, `importer_grist.py`), reporter les évolutions d'une copie sans données vers la base en service (`reporter_evolutions.py`). Menus pour les utilisateurs : `construire-base-grist/lanceurs/`.
- Avant de proposer une modification : `python3 -m pytest tests/ -q` et `python3 tests/verifier.py` doivent passer ; ajouter un test pour tout défaut corrigé.
- Règle absolue : aucune donnée réelle dans les exemples, les tests ou Grist public ; un assistant en ligne ne lit jamais les fichiers de données d'un utilisateur, seulement les messages des scripts.
- Widgets qui écrivent : aucune saisie ni relance ne doit créer de doublon (clé métier simplifiée, relecture avant et après l'écriture) ; `tests/test_guichet.py` et `tests/test_relance_sans_doublon.py` doivent passer.
- Guichet : le modèle `guichet.html` n'utilise aucune bibliothèque extérieure (lecteur `.xlsx` inclus) ; toute fonction ajoutée a son test dans `tests/test_guichet.py` et son passage dans le test d'injection ; `tests/test_guichet_grist_reel.py` se lance contre un Grist de test (variables `GRIST_URL` et `GRIST_CLE`).
- Guichet, import d'un dossier : n'est écrit sans l'utilisateur que ce qui est sûr (modèle déjà validé ou titres exacts, tous les noms connus, action à clé) ; aucun objet n'est créé pour rattacher une ligne ; un dossier repassé n'écrit rien.
- Guichet, impression : `window.print()` peut être ignoré sans erreur dans le cadre isolé ; garder la détection par `beforeprint` et le téléchargement de secours.
- Guichet : une action s'y termine toujours (pas de renvoi vers une autre page) ; une page intégrée passe par `assets/pages-integrees/` et `tests/test_pages_integrees.py` doit passer.
- Maintenance : un assistant n'est jamais branché sur une base en service ; il travaille sur une copie sans données. `reporter_evolutions.py` ne supprime ni ne renomme rien, ne touche pas aux droits, sauvegarde avant d'écrire et contrôle l'inventaire avant et après ; `tests/test_evolutions.py` doit passer.
- Widgets : échapper toute valeur venant des données (nombres compris), couleurs en hexadécimal uniquement, bibliothèques vérifiées par empreinte ; `tests/test_securite.py` doit passer.
