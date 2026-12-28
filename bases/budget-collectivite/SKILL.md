---
name: budget-collectivite-grist
description: "Transforme l'extraction du logiciel financier d'une collectivité (commune, intercommunalité, département) en base Grist « Budget : suivi, DM et BP » : écran par direction (voté, engagé, payé, fin d'année probable, points d'attention, tendances), propositions des directions pour les décisions modificatives et le budget suivant, consolidation pour les finances, synthèses pour les élus et rapports en Word. Utiliser dès que quelqu'un veut suivre l'exécution de son budget, préparer une DM ou un BP avec les directions, montrer le budget aux élus, refaire cette base avec les chiffres de sa collectivité, ou mettre à jour ses chiffres dans Grist."
license: EUPL-1.2
---

# Le budget d'une collectivité dans Grist

Reproduit, avec les chiffres d'une collectivité, la base livrée en exemple (`assets/bases-types/budget-collectivite.grist`, département inventé). Tout est dans ce dossier : la base, le code de ses écrans, les scripts.

## Règles
1. **L'assistant ne lit jamais l'extraction**, ni `controle.md`, ni le dossier `import/`. Les scripts tournent sur le poste de la personne ; leurs messages ne contiennent ni montant ni libellé, ce sont eux qu'on lit.
2. **Un budget non voté est un document préparatoire** : demander où la base sera hébergée et qui y sera invité avant d'y mettre de vrais chiffres. À défaut de réponse, rester sur les données inventées.
3. **La base ne remplace pas le logiciel financier.** Elle lit une extraction ; elle ne tient pas de comptabilité et n'y renvoie rien.
4. Clé d'API : dans la variable `GRIST_API_KEY`, jamais dans une commande ni dans la conversation.
5. Dire ce qui a été vérifié et ce qui ne l'a pas été. Aucun total n'est annoncé juste tant que la personne n'a pas comparé `controle.md` à son logiciel.

## Déroulé
### 0. Montrer d'abord
Remettre `assets/bases-types/budget-collectivite.grist` : dans Grist, **Ajouter > Importer un document**. Trois choses à essayer : choisir une direction, ajouter un besoin puis le retrouver dans « Arbitrer », ouvrir la feuille des élus de la DM n° 2. Si cela répond au besoin, continuer.

### 1. Demander l'extraction
Une question à la fois : quelle collectivité, quelle année, quel logiciel, qui fait l'extraction. Il faut **une ligne par ligne de crédits**, en CSV ou Excel, avec au moins : sens ou nature, budget voté. Très utiles : engagé, mandaté, fonction ou action, service ou direction, libellé, réalisé des années passées. Le texte de demande aux finances est plus bas.

### 2. Essayer sans réseau
```bash
python3 scripts/preparer_budget.py extraction.csv --annee 2027 --date 2027-04-30 --organisation "Ville de …" --type commune
```
Sans extraction sous la main : `assets/exemples/extraction-budget-fictive.csv`, une ville inventée.
Lire les messages avec la personne :
- **colonnes reconnues** : un titre oublié se désigne avec `--colonne engage="Titre exact"` ;
- **« À VOIR »** : montants illisibles, lignes sans sens, doublons ; donner les numéros de ligne, jamais les valeurs ;
- **budget équilibré** : « non » a toujours une cause (opérations d'ordre, reports, une section absente) ; la chercher dans `controle.md`, que la personne ouvre elle-même.

### 3. Compléter la répartition
`repartition.csv` s'ouvre dans un tableur : une ligne par action, avec sa **commission** (« A · Écoles et enfance » ; la lettre G pour les finances), sa **direction** et sa **thématique**. C'est l'étape qui rend les écrans parlants : écrire des mots que tout le monde comprend. Puis relancer avec `--repartition repartition.csv`.

### 4. Créer la base
Même commande, avec `--serveur https://… --espace 12345`. Le script crée la base, charge les chiffres, relit les totaux et les compare à l'extraction. Sans clé d'API : importer le `.grist`, vider les données de démonstration et importer les fichiers de `import/` (`references/base-budget.md`).

### 5. Vérifier, puis ouvrir
1. La personne compare `controle.md` aux totaux de son logiciel (mouvements réels), direction par direction.
2. Elle ouvre deux ou trois lignes qu'elle connaît bien.
3. **Décider qui voit quoi**, avec les cinq questions de `references/droits.md`. Dans cette base, une direction ne modifie que ses propositions, et une personne absente de la liste ne voit rien.
4. Page « Gérer la base » : **« Poser les droits »**, puis inscrire les personnes (gestionnaire, responsables aux finances, correspondants de direction, lecteurs). Essayer avec un compte de chaque profil. Rien n'est posé au départ, et un formulaire de saisie ne protège rien.
5. Nommer **le gestionnaire et son remplaçant** (`references/gerer-la-base.md`), remettre les trois fiches : `python3 scripts/fiches.py assets/bases-types/budget-collectivite.json --dossier fiches`. Celle de la DSI renvoie à `references/maintenance-dsi.md`.
6. Commencer par une ou deux directions volontaires.

### 6. Mettre à jour les chiffres
Nouvelle extraction, même commande avec `--doc IDENTIFIANT` au lieu de `--espace` ; d'abord `--simulation`. Seuls les montants changent : propositions, commissions et intitulés corrigés dans la base sont gardés. Le script refuse une extraction plus ancienne, d'une autre année ou nettement plus courte.

## Demande à faire aux finances
> Pour que les directions suivent leur budget sans vous solliciter, pourriez-vous nous fournir une extraction des lignes de crédits de l'année, en CSV ou Excel, mouvements réels : clé ou numéro de ligne, sens, section, nature et son libellé, fonction ou action et son libellé, service gestionnaire, libellé de la ligne, budget primitif, total voté, engagé, mandaté ou titré, et le réalisé des trois années passées ? Un échantillon de quelques lignes suffit pour commencer.

## Adapter
- **Commune ou intercommunalité** : les écrans parlent de « la collectivité ». Les rapports Word suivent la forme d'un conseil départemental : à adapter dans `assets/bases-types/budget-collectivite/syntheses.html`, ou s'en tenir aux synthèses.
- **Écrans** : trois pages HTML lisibles, sans bibliothèque ni appel réseau. Aucun réglage dans le code : commissions, directions, thématiques et regroupements viennent des tables. Échapper toute valeur affichée.
- **Structure** : `assets/bases-types/budget-collectivite.json`, contrôlée par `scripts/fabriquer_base.py … --controle`.
- Un besoin plus large (autre base, autre domaine) : skill `construire-base-grist`, même dépôt.

Source, tests et versions : https://github.com/SandrineAnne/construire-base-grist-avec-un-llm
