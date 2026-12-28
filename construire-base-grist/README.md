# La skill `construire-base-grist`

Ce dossier contient tout ce qu'il faut à un assistant IA pour aider une personne **non informaticienne** à construire une base [Grist](https://www.getgrist.com/), puis à y mettre ses données sans les lui montrer. Il se suffit à lui-même : c'est lui qui est livré dans le fichier `.skill`.

**Vous découvrez le projet ?** La présentation illustrée est sur la [page d'accueil du dépôt](https://github.com/SandrineAnne/construire-base-grist-avec-un-llm) : [découvrir](https://github.com/SandrineAnne/construire-base-grist-avec-un-llm/blob/main/docs/decouvrir.md), [construire sa base](https://github.com/SandrineAnne/construire-base-grist-avec-un-llm/blob/main/docs/construire.md), [technique](https://github.com/SandrineAnne/construire-base-grist-avec-un-llm/blob/main/docs/technique.md).

## S'en servir
| Assistant | Comment |
|---|---|
| Claude | Ajouter ce dossier, ou le fichier `.skill`, dans les skills |
| ChatGPT, Le Chat, Copilot, modèle local | Coller [`PROMPT-SYSTEME.md`](PROMPT-SYSTEME.md) dans les instructions, joindre les fichiers de [`references/`](references/) |
| Aucun | Suivre [`SKILL.md`](SKILL.md) ; lancer les outils avec les menus de [`lanceurs/`](lanceurs/) |

Puis dire, par exemple : « Je voudrais remplacer notre fichier Excel de suivi par une base Grist », ou « Pars de la base subventions et adapte-la à mon service ».

## Ce qu'il y a dedans
| Dossier | Contenu |
|---|---|
| [`SKILL.md`](SKILL.md) | la méthode, en huit étapes |
| [`references/`](references/) | le détail de chaque étape |
| [`assets/bases-types/`](assets/bases-types/) | onze bases complètes : `.grist` à importer dans Grist, `.json` à adapter ([mode d'emploi](references/bases-types.md)) |
| [`assets/ecrans/`](assets/ecrans/LISEZMOI.md) | les écrans qui remplacent les tableaux : un moteur commun, sept exemples, les essais, la mise à jour en un clic ([la règle](references/ecrans.md)) |
| [`assets/automatique/`](assets/automatique/LISEZMOI.md) | le robot de nuit : il lit la base, vérifie, publie une page ou alerte |
| [`assets/widgets-modeles/`](assets/widgets-modeles/) | les pages déjà faites, à régler : guichet, suivi des demandes, planning, tableaux de bord, cartes ([lequel choisir](references/widgets.md)) |
| [`assets/outils-navigateur/`](assets/outils-navigateur/) | trois pages à ouvrir d'un double-clic pour préparer ses fichiers, sans rien installer ([mode d'emploi](references/reprise-donnees.md)) |
| [`scripts/`](scripts/), [`lanceurs/`](lanceurs/) | les outils en Python, et leurs menus à double-cliquer (Windows, Mac, Linux) |

## Prérequis
- Pour essayer une base ou préparer ses fichiers : un navigateur.
- Pour les scripts : Python 3.9 ou plus, et `openpyxl` pour lire Excel (`python3 -m pip install -r requirements.txt`, ou installé par le lanceur). Sur Mac, si le double-clic est refusé : clic droit > Ouvrir.
- Pour écrire dans Grist par un script : une clé d'API, avec l'accord du service informatique. Facultatif : tout peut s'importer à la main.
- Pour l'assistant qui teste ou compacte un widget : `playwright` et ses navigateurs ; `node` avec `terser@5`, `clean-css@5` et `sql.js@1.12.0`.

## Données personnelles
Les données réelles ne passent ni par un assistant en ligne ni par un espace public : base construite avec des données fictives, fichiers préparés et importés sur le poste, rapports sans noms, fichiers intermédiaires supprimés. Pour des données sensibles (santé, social…), consulter le délégué à la protection des données avant d'ouvrir la base.

## Licence
© 2026 Les contributeurs de construire-base-grist. Licence publique de l'Union européenne [EUPL 1.2](LICENSE). Composants tiers : [`NOTICE-tiers.md`](NOTICE-tiers.md).
