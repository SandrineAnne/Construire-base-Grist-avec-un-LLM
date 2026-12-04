# Journal des versions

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
