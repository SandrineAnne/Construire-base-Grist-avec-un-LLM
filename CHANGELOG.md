# Journal des versions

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
