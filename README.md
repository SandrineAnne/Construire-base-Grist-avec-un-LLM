# Construire une base Grist, en partant de vos besoins

Une méthode et des outils pour qu'un agent **non informaticien**, accompagné d'un assistant IA, remplace ses tableurs partagés et ses fichiers éparpillés par une vraie base de données [Grist](https://www.getgrist.com/) : pensée à partir de ce qu'il doit suivre, testée avec des données fictives, installée dans l'instance de son organisation, puis alimentée avec ses données réelles.

> Ce que l'agent doit faire ou décider est écrit pour lui. Ce qui relève de l'informatique est rassemblé dans une fiche à transmettre au service informatique.

## Pour qui, pour quoi
- Un service qui suit des équipements, des dossiers, des demandes, un planning, des contrôles… dans des fichiers Excel partagés, des mails ou des documents.
- Un point de départ quelconque : une réunion, des **captures d'écran**, des fichiers vides (Word, Excel), la ligne d'en-têtes d'un tableur, des exports, une base existante, ou simplement une idée.
- Toute infrastructure : Grist en ligne, Grist installé dans l'organisation, instance mutualisée (par exemple celle de l'État) ; assistant IA en ligne, modèle installé localement, ou pas d'assistant du tout.

## Comment ça se passe
1. **Le besoin** : l'assistant pose une question à la fois, propose toujours une réponse par défaut, puis résume tout sur une fiche d'une page. Rien n'est construit sans votre accord.
2. **Le prototype** : la base est construite avec des **données fictives** (tables, calculs, alertes, pages, formulaires, tableaux de bord), puis vous la testez.
3. **L'installation** : le modèle est installé dans l'instance de votre organisation, avec une notice.
4. **Vos données réelles** : elles sont remises en forme et importées **sur votre poste**, avec des contrôles avant toute écriture. L'assistant ne les voit jamais : il lit seulement les messages des outils, qui ne contiennent aucun nom.

## Utiliser la skill
- **Avec Claude** : ajoutez le dossier `construire-base-grist` comme skill (dans les réglages de Claude, rubrique des skills, ou dans le dossier de skills de Claude Code / Cowork). Demandez ensuite simplement : « Je voudrais remplacer notre fichier Excel de suivi par une base Grist ».
- **Avec un autre assistant** (ChatGPT, Le Chat, Copilot, modèle local via Open WebUI, AnythingLLM, LibreChat…) : collez le contenu de [`PROMPT-SYSTEME.md`](PROMPT-SYSTEME.md) dans ses instructions et joignez les fichiers de `references/`.
- **Sans assistant** : suivez [`SKILL.md`](SKILL.md) étape par étape ; les outils se lancent avec les menus de `lanceurs/`.

## Les outils (dossier `scripts/`)
| Outil | À quoi il sert |
|---|---|
| `analyser_tableurs.py`, `analyser_structure.py`, `analyser_documents.py`, `analyser_formats.py` | Comprendre l'existant (tableurs, en-têtes collés, formulaires, dossiers, exports) sans transmettre de données |
| `valider_schema.py` | Contrôler le modèle avant de le construire |
| `creer_base_grist.py` | Construire la base par l'API de Grist |
| `tester_widget.py` | Tester un widget dans un Grist simulé, sur plusieurs navigateurs |
| `inspecter_grist.py` | Vérifier un fichier .grist avant de l'installer ou de le partager (historique, adresses, version) |
| `modeles_import.py` | Préparer les fichiers d'import vides et la liste des valeurs acceptées |
| `convertir_grille.py` | Convertir une grille calendrier (personnes × jours) en table d'événements |
| `importer_grist.py` | Importer des CSV dans la base par l'API, avec contrôles (clé d'API nécessaire ; sinon import par l'interface de Grist) |

**Lanceurs à double-cliquer** : `lanceurs/assistant-donnees.command` (Mac, Linux) et `lanceurs/assistant-donnees.bat` (Windows). Sur Mac, si le double-clic est refusé : clic droit > Ouvrir, ou dans un terminal `bash lanceurs/assistant-donnees.command`.

## Prérequis
- Python 3.9 ou plus sur le poste ; `openpyxl` pour lire Excel (`python3 -m pip install -r requirements.txt`, ou installé automatiquement par le lanceur).
- Pour tester les widgets : `playwright` et ses navigateurs (`python3 -m playwright install chromium firefox webkit`).
- Pour l'import par l'API : une clé d'API Grist et l'accord du service informatique (facultatif).

## Données personnelles
La méthode est conçue pour que les données réelles ne passent ni par l'assistant en ligne, ni par un espace public : prototype en données fictives, conversion et import sur le poste, rapports sans noms, suppression des fichiers intermédiaires. Pour des données sensibles (santé, social…), parlez-en à votre délégué à la protection des données avant d'ouvrir la base à tous.

## Limites connues
- Un widget Grist ne connaît pas la personne connectée et ne mémorise rien d'une visite à l'autre.
- Certaines instances n'autorisent pas les widgets personnalisés ou les clés d'API : la méthode prévoit des solutions de repli.
- `convertir_grille.py` traite les grilles avec les personnes en lignes et les jours en colonnes.
- Le lanceur Windows n'a pas été éprouvé sur toutes les configurations : signalez les problèmes.

## Contribuer
Les retours d'usage, corrections et nouveaux modèles de widgets sont les bienvenus (tickets ou demandes de fusion). Merci de ne jamais joindre de données réelles ni de captures non masquées.

## Licence
© 2026 [titulaire des droits à compléter]. Distribué sous la **Licence publique de l'Union européenne (EUPL) v1.2** : voir [`LICENSE`](LICENSE). L'EUPL existe dans toutes les langues officielles de l'Union, toutes les versions ayant la même valeur (texte français : [EUR-Lex, décision d'exécution (UE) 2017/863](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX:32017D0863)).
Composants et services tiers : voir [`NOTICE-tiers.md`](NOTICE-tiers.md).
