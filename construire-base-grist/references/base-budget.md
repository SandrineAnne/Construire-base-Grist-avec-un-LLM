# La base « Budget : suivi, DM et BP »

`assets/bases-types/budget-collectivite` : la plus aboutie des bases prêtes. Chaque direction suit ses crédits et propose ses ajustements, les finances arbitrent, les élus ont leur feuille, les rapports se préparent en Word. Département **inventé**, montants inventés, scénario arrêté au 30 juin 2027.

Elle complète le logiciel financier, elle ne le remplace pas : elle lit une extraction, ne tient aucune comptabilité et n'y renvoie rien.

## Les pages
| Page | Pour | Ce qu'on y fait |
|---|---|---|
| **Suivre le budget** | directions, chefs de service | où en est le budget, ligne par ligne ; points d'attention ; tendances depuis 2019 ; besoins pour la DM et le BP suivant ; dossier d'audition |
| **Arbitrer** | finances | toutes les propositions validées, regroupées au choix ; ouvrir une DM de plus ; export pour Excel |
| **Synthèses, rapports** | élus, cabinet, finances | feuille recto verso par DM, pour l'ensemble des DM et pour le BP, par commission ; rapports budgétaires en Word |
| **Chercher une ligne** | utilisateur occasionnel | voir une ligne, proposer un ajustement, suivre la réponse |
| **Calendrier des votes** | finances | ouvrir une DM, la fermer, la dire votée, puis dire que les chiffres la contiennent |
| **Bilan des propositions** | pilotage | propositions par budget, état, direction, motif |
| **Préparer la lecture** | finances, directions | expliquer les plus grosses lignes, réunir celles qui se lisent ensemble, corriger un intitulé, une direction ou une commission |
| **Entretenir la base** | qui la tient | dix contrôles, les gestes du mois, effacer les exemples |
| **Listes et réglages** | qui la tient | commissions, directions, politiques, actions, thématiques, natures |

« Suivre le budget », « Arbitrer » et « Synthèses, rapports » sont des écrans propres à cette base (`assets/bases-types/budget-collectivite/`). Ils n'ont **aucun réglage dans le code** : tout vient des tables.

## Ce qui est calculé, et comment
- **Fin d'année probable** : le plus grand de l'engagé et du payé prolongé au rythme de l'année ; pour l'investissement et les subventions, l'engagé seul.
- **Points d'attention** : plus engagé que voté, risque de dépassement d'ici décembre, crédits dormants.
- **Prévu / réalisé** : le budget d'une ligne face au plus bas et au plus haut des trois dernières années. Une année non close (avant le 31 janvier suivant) ne sert jamais de plus bas.
- **Une DM n'est jamais comptée deux fois** : la DM votée s'ajoute au budget jusqu'à ce qu'on clique, page « Calendrier des votes », sur « Les chiffres la contiennent ». Un contrôle le rappelle un mois après le vote.
- **Ce que compte une proposition** : arbitrée, le montant retenu ; sinon, le montant demandé ; jamais un brouillon ni une demande écartée.
- Reports (001, 002), affectation du résultat (1068) et dette neutre (16449) ne comptent pas dans les tendances.

## En faire sa base
`scripts/preparer_budget.py` part de l'extraction du logiciel financier (CSV ou Excel, une ligne par ligne de crédits) et fait tout le chemin. Essai avec une ville inventée : `assets/exemples/extraction-budget-fictive.csv`.

1. **Préparer, sans réseau** : `python3 scripts/preparer_budget.py extraction.csv --annee 2027 --date 2027-04-30 --organisation "Ville de …" --type commune`. Les colonnes sont reconnues par leur titre ; une colonne oubliée se désigne avec `--colonne engage="Titre exact"`. Sans action ni politique, la fonction de la nomenclature en tient lieu. Sans clé d'imputation, une clé stable est composée.
2. **Compléter `repartition.csv`** : commission (« A · Écoles et enfance » ; la lettre G est réservée aux finances), direction et thématique de chaque action. Relancer avec `--repartition`.
3. **Créer** : même commande avec `--serveur … --espace …`. Les totaux relus dans la base sont comparés à l'extraction ; en cas d'écart, rien n'est annoncé réussi.
4. **Comparer `controle.md`** aux totaux du logiciel financier. Ce fichier contient des montants : il reste sur le poste.
5. **Poser et tester les droits** avant d'ouvrir (voir plus bas).

Sans clé d'API : importer le `.grist` de démonstration, vider toutes ses tables, puis importer les fichiers du dossier `import/` dans cet ordre : Organisation, Commissions, Politiques, Natures, Directions, Actions, Thematiques, Cles, Budgets, Chargements, Historique (`reprise-donnees.md`).

**Mettre à jour les chiffres** : nouvelle extraction, même commande avec `--doc IDENTIFIANT` ; d'abord `--simulation`. Seuls les montants changent. Une commission, une direction ou un intitulé corrigés dans la base sont gardés, les propositions ne sont jamais touchées, une clé disparue passe à zéro. Une extraction plus ancienne, d'une autre année ou nettement plus courte est refusée.

**Une décision modificative est votée** : page « Calendrier des votes », « C'est voté » (les propositions arbitrées deviennent inscrites) ; quand l'extraction la contient, « Les chiffres la contiennent ».

Le bandeau « Démonstration » s'affiche tant que le nom du dernier fichier chargé contient « fictif » ou « fictive ».

**Changer d'année** : `--annee 2028` fabrique directement une base pour 2028. Ses écrans ne se mettent pas à jour en un clic : ceux du site sont écrits pour les colonnes de 2027. Pour garder la même base : les écrans lisent l'année dans le nom des colonnes (la plus récente de `Engage_AAAA`). Pour 2028 : ajouter `BP_2028`, `Vote_2028`, `Engage_2028`, `Realise_2028`, `Propose_2029` et `Arbitre_2029`. Les colonnes de 2027 deviennent l'historique ; ne pas les supprimer.

**Commune ou intercommunalité** : les écrans parlent de « la collectivité » et fonctionnent tels quels avec ses propres directions et commissions. Les rapports Word suivent, eux, la forme d'un rapport de conseil départemental : les adapter dans `syntheses.html`, ou n'utiliser que les synthèses.

## Avant d'ouvrir aux directions
La démonstration ne pose **aucune règle d'accès** : tout compte invité comme éditeur peut tout modifier. Les règles sont prêtes, il faut les poser :
```bash
python3 scripts/poser_droits.py --base assets/bases-types/budget-collectivite.json --serveur https://… --doc IDENTIFIANT --responsable prenom.nom@exemple.fr
```
Elles s'appuient sur une table « Accès », une ligne par personne :
- **finances** (profil « Responsable ») : tout, sauf la structure ; elles seules arbitrent, fixent le montant retenu et modifient une proposition arbitrée ;
- **correspondant de direction** (profil « Contributeur », et sa direction dans « Périmètre ») : lit tout, ne crée et ne modifie que les propositions de sa direction, plus celles qu'il note pour une autre ; ne supprime que les siennes ;
- **lecteur** : lit ; **personne absente de la table** : rien.

Les lignes de crédits, les listes et les dates des DM ne sont modifiées que par les responsables. Un total partiel serait trompeur : c'est pourquoi tout le monde lit tout. Pour limiter aussi la lecture, et pour vérifier profil par profil : `droits.md`.

Un budget non voté est un document préparatoire : choisir l'instance (celle de l'organisation de préférence) et les personnes invitées avant d'y mettre de vrais chiffres.

## « Une question ? »
L'écran des directions a son assistant, en bas à droite. On écrit comme on parle : « combien reste-t-il pour les collèges ? », « qu'est-ce qui dépasse ? », « et l'an dernier ? », « il faut 20 000 € de plus pour… ». **Ce n'est pas une IA** : il reconnaît de quoi on parle, puis lit les montants de l'écran. Il n'invente aucun chiffre, dit quand il ne sait pas, n'envoie et n'enregistre rien. Une demande de crédits ouvre le formulaire rempli, que la personne relit et valide.

## Limites
- Le temps à prévoir est surtout celui des listes : la qualité des écrans dépend des intitulés, à écrire en clair.
- Pas de lien direct avec le logiciel financier : il faut une extraction. Quand elle est déposée chaque nuit dans un dossier, le service informatique peut programmer la commande de mise à jour.
- Les vocabulaires de tous les logiciels financiers n'ont pas été essayés : les colonnes non reconnues sont listées, jamais devinées.
- Essayée sur Grist 1.7.23 auto-hébergé, avec Chromium. Le téléphone affiche les trois écrans, la rédaction des rapports demande un ordinateur.
