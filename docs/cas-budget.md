# Cas d'usage : le budget d'une collectivité, suivi et préparé avec ses directions

[Accueil](../README.md) · [Découvrir](decouvrir.md) · [Construire sa base](construire.md) · [Qui tient la base](gerer.md) · [Exemples](exemples.md) · [Onze bases à ouvrir](demonstrations.md) · [Technique](technique.md)

**Le problème.** Le logiciel financier sait tout, mais seules les finances l'ouvrent. Les directions suivent leurs crédits dans des tableaux, redemandent les chiffres, découvrent en novembre une ligne dépassée. À chaque décision modificative, les demandes arrivent dans dix fichiers, et la synthèse pour les élus se refait à la main.

**La réponse.** Une base Grist, alimentée par l'extraction du logiciel financier. Chacun y a sa page. Rien n'est ressaisi.

**[Essayer en ligne, sans compte ni installation →](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=budget-collectivite)**

![Écran d'une direction fictive : 37,6 M€ de budget, 68 % engagés, 35 % payés à la moitié de l'année, une ligne en tension, et trois actions proposées pour commencer](images/base-budget-directions.png)

## Ce que chacun y trouve
| | |
|---|---|
| **Une directrice, un chef de service** | Où en est le budget, en une phrase. Les lignes qui demandent une décision, avec la raison. D'où vient le budget depuis plusieurs années. Une question écrite comme on parle, une réponse avec les chiffres de la base. Un bouton pour demander ou rendre des crédits. |
| **Les finances** | « Arbitrer » : toutes les propositions validées, les totaux, l'export pour Excel. « Calendrier des votes » : ouvrir une décision modificative, la fermer, la dire votée. Autant qu'il en faut, jamais comptées deux fois. |
| **Les élus** | Une feuille recto verso par décision et par commission, toujours à jour. |
| **Qui rédige** | Les rapports budgétaires en Word, montants déjà en place. « Préparer la lecture » : les dix plus grosses lignes, expliquées ou non, avant que la question ne soit posée. |
| **Qui tient la base** | Ce qui cloche, les gestes du mois, et qui les fait. |

![Tendances d'une direction fictive : les dépenses de 2019 à 2026 en barres, les thématiques qui expliquent l'évolution, puis chaque ligne du budget comparée à ses trois dernières années](images/base-budget-tendances.png)

![Synthèse pour les élus d'une décision modificative fictive : 800 k€ de dépenses en plus, le passage du budget primitif au budget après décision, les mouvements par commission](images/base-budget-synthese.png)

![« Calendrier des votes » : deux budgets ouverts aux propositions, la fin des propositions et le jour du vote de chacun, et un bouton pour fermer](images/base-budget-calendrier.png)

## Tout récupérer
| | Pour | |
|---|---|---|
| **Le modèle** | l'avoir dans son Grist, avec un département inventé | [Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/budget-collectivite.grist), puis dans Grist : **Ajouter > Importer un document** |
| **La skill** | refaire la base avec les chiffres de sa collectivité, guidé par un assistant IA | [Télécharger la skill](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/bases/budget-collectivite/budget-collectivite-grist.skill) · [la lire](../bases/budget-collectivite/SKILL.md) |
| **Le code source** | adapter, vérifier, contribuer | voir plus bas |

## Refaire la base avec vos chiffres
Commune, intercommunalité ou département, quel que soit le logiciel financier : il suffit d'un tableau où chaque ligne est une ligne de crédits.

1. **Demander l'extraction aux finances.** Le minimum : sens ou nature, budget voté. Très utile : engagé, payé, fonction ou action, service, libellé, réalisé des années passées. Un modèle de demande est dans la [skill](../bases/budget-collectivite/SKILL.md#demande-à-faire-aux-finances).
2. **Essayer, sans rien envoyer.** Le script reconnaît les colonnes, écarte les opérations d'ordre, réunit les doublons et dit si le budget est équilibré.
   ```bash
   cd construire-base-grist
   python3 scripts/preparer_budget.py assets/exemples/extraction-budget-fictive.csv --annee 2027 --date 2027-04-30 --organisation "Ville de Beauval (fictive)" --type commune
   ```
   L'exemple fourni est une ville inventée. Avec une clé d'API et `--serveur … --espace …`, la même commande crée la base remplie.
3. **Dire qui porte quoi.** Un petit tableau à compléter : la commission, la direction et la thématique de chaque action. C'est là que la base devient parlante.
4. **Comparer.** Les totaux sont écrits dans un fichier qui reste sur le poste. À rapprocher du logiciel financier avant d'ouvrir à quiconque.
5. **Mettre à jour** chaque semaine ou chaque mois : même commande. Seuls les montants changent, le travail des équipes est gardé.

**L'assistant IA ne voit jamais vos chiffres.** Le script tourne sur votre poste, et ses messages ne contiennent ni montant ni libellé.

## Le code source
| Fichier | Rôle |
|---|---|
| [`budget-collectivite.json`](../construire-base-grist/assets/bases-types/budget-collectivite.json) | la base entière : tables, formules, recherche d'une ligne, bilan, données inventées |
| [`directions.html`](../construire-base-grist/assets/bases-types/budget-collectivite/directions.html) | l'écran des directions |
| [`consolidation.html`](../construire-base-grist/assets/bases-types/budget-collectivite/consolidation.html) | la page des finances |
| [`syntheses.html`](../construire-base-grist/assets/bases-types/budget-collectivite/syntheses.html) | les synthèses pour les élus et les rapports en Word |
| [`calendrier.js`](../construire-base-grist/assets/bases-types/budget-collectivite/calendrier.js), [`lecture.js`](../construire-base-grist/assets/bases-types/budget-collectivite/lecture.js) | le calendrier des votes, les lignes expliquées |
| [`preparer_budget.py`](../construire-base-grist/scripts/preparer_budget.py) | de l'extraction à la base remplie, puis les mises à jour |
| [`fabriquer_base.py`](../construire-base-grist/scripts/fabriquer_base.py) | de la description à la base Grist |
| [`base-budget.md`](../construire-base-grist/references/base-budget.md) | les calculs, les droits à poser, les limites |
| [tests](../tests/test_base_budget.py), [de l'extraction](../tests/test_budget_collectivite.py), [sur un vrai Grist](../tests/test_budget_grist_reel.py) | ce qui est vérifié à chaque version |

Les écrans n'ont aucun réglage dans le code et n'utilisent aucune bibliothèque extérieure. Licence publique de l'Union européenne : on peut les reprendre, les modifier et les partager.

## Avant de se lancer
- **La base ne remplace pas le logiciel financier.** Elle lit une extraction et n'y renvoie rien.
- **Un budget non voté est un document préparatoire.** Choisir où héberger la base et qui y inviter avant d'y mettre de vrais chiffres.
- **Aucun droit n'est posé dans le modèle**, mais les règles sont prêtes : finances, correspondants de direction, lecteurs. À poser en deux clics, page « Gérer la base », et à essayer avant d'ouvrir ([comment](gerer.md)).
- **Les rapports Word** suivent la forme d'un conseil départemental. Une commune garde les synthèses et adapte les rapports.
- Essayé sur Grist 1.7.23 auto-hébergé. Pas encore éprouvé avec les extractions de tous les logiciels financiers : si une colonne n'est pas reconnue, [le dire ici](../../../issues) (compte GitHub gratuit nécessaire), sans joindre de vraies données.
