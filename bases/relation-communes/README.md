<!-- Page fabriquée par bases/assembler.py : modifier catalogue.json ou la base, puis relancer. -->
# 📇 Relation avec les communes et partenaires

[Accueil](../../README.md) · [Les onze bases](../README.md)

Tout ce qu'on sait d'une commune sur une seule fiche : contacts, demandes, projets, échanges. Les réponses en retard et les communes sans nouvelles depuis six mois remontent seules.

[![Aperçu de la base « Relation avec les communes et partenaires », avec des données inventées](apercu.png)](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=relation-communes)

**[▶ Essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=relation-communes)** · **[Télécharger la base Grist](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/relation-communes.grist)** · **[Télécharger la skill](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/bases/relation-communes/relation-communes-grist.skill)** · [Le code](../../construire-base-grist/assets/bases-types/relation-communes.json) · [Les écrans](ecrans/)

L'essai ouvre un vrai Grist dans le navigateur : ni compte, ni installation. Noms et montants sont inventés, rien n'est enregistré, on ne peut rien casser.

**À la place de** : le carnet d'adresses partagé, le tableau des demandes, les comptes rendus de visite éparpillés.

**À essayer**
- « Voir une organisation », puis cliquer sur un contact : les fiches s’enchaînent
- Le chiffre « sans échange depuis 6 mois »
- Tableau de bord des projets : le montant par étape

| Je débute | Je connais un peu Grist | Je développe |
|---|---|---|
| [La refaire pas à pas](#je-débute--la-refaire-pas-à-pas) | [L'adapter à mon service](#je-connais-un-peu-grist--ladapter) | [Le code et les outils](#je-développe--le-code-et-les-outils) |

## Je débute : la refaire pas à pas
1. **[Essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=relation-communes)**, cinq minutes, en suivant « À essayer » ci-dessus.
2. **[Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/relation-communes.grist)**. Dans Grist, choisir **Ajouter > Importer un document** et prendre ce fichier. Elle est à vous. Pas encore de Grist ? [Comment en ouvrir un gratuitement](../../docs/decouvrir.md).
3. **Se faire aider par un assistant IA.** [Télécharger la skill](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/bases/relation-communes/relation-communes-grist.skill), l'ajouter aux skills de Claude, puis lui dire :
   > Je voudrais adapter cette base à mon service. Pose-moi tes questions une par une, puis montre-moi un résumé avant de construire.

   Avec un autre assistant : lui joindre [`SKILL.md`](SKILL.md) et [le code de la base](../../construire-base-grist/assets/bases-types/relation-communes.json), puis dire la même phrase.
4. **Préparer vos réponses.** L'assistant vous demandera :
   - Qui suivez-vous : communes, intercommunalités, associations, entreprises ?
   - Quels thèmes de demande, et quel délai de réponse pour chacun ?
   - Par quelles étapes passe un projet accompagné ?
   - Au bout de combien de temps sans échange faut-il s'inquiéter ?
5. **Mettre vos vraies données**, sur votre poste, sans les montrer à l'assistant. [`preparer-import-grist.html`](../../construire-base-grist/assets/outils-navigateur/) prépare toutes les tables d'un coup, sur votre poste. [Comment s'en servir](../../construire-base-grist/references/reprise-donnees.md).

## Je connais un peu Grist : l'adapter
**D'abord les listes.** Remplacer les valeurs inventées de : « Thèmes et délais ». Le reste suit.

| Table | Ce que c'est | Colonnes | dont calculées |
|---|---|---|---|
| Thèmes et délais | liste de réglage | 2 | – |
| Organisations | ce qu'on suit | 7 | 4 |
| Contacts | ce qu'on suit | 5 | – |
| Demandes | ce qui se passe | 11 | 4 |
| Projets accompagnés | ce qu'on suit | 8 | – |
| Échanges et relances | ce qui se passe | 9 | 1 |

**Les écrans, à copier-coller.** Ouvrir le code, tout copier. Dans Grist : ajouter une vue « Widget Creator » (« Custom Widget Builder » sur une ancienne version), coller, choisir la table et donner l'accès complet. Les réglages (tables, colonnes, mots) sont dans le bloc `CONFIG`, en tête du code.

| Page | Ce qu'elle fait | Code prêt à coller | Modèle d'origine |
|---|---|---|---|
| Guichet unique | La page d'entrée : chercher, voir une fiche, saisir, suivre, importer un tableur | [`guichet-unique.html`](ecrans/guichet-unique.html) | [`guichet.html`](../../construire-base-grist/assets/widgets-modeles/guichet.html) |
| Tableau de bord des demandes | Tableau de bord, territoires et cartes ; se règle tout seul sur la table choisie | [`tableau-de-bord-des-demandes.html`](ecrans/tableau-de-bord-des-demandes.html) | [`indicateurs.html`](../../construire-base-grist/assets/widgets-modeles/indicateurs.html) |
| Tableau de bord des projets | Tableau de bord, territoires et cartes ; se règle tout seul sur la table choisie | [`tableau-de-bord-des-projets.html`](ecrans/tableau-de-bord-des-projets.html) | [`indicateurs.html`](../../construire-base-grist/assets/widgets-modeles/indicateurs.html) |

Créer la structure sans les données inventées : `--sans-donnees`, voir ci-dessous. Poser les droits avant d'inviter l'équipe : [comment](../../construire-base-grist/references/droits.md).

## Je développe : le code et les outils
**La base entière tient dans [`relation-communes.json`](../../construire-base-grist/assets/bases-types/relation-communes.json)** : 6 tables, 42 colonnes dont 9 calculées, 3 écrans, menu et données inventées. [Le format, sur un exemple de vingt lignes](../../docs/technique.md#une-base-dans-un-fichier).

```bash
cd construire-base-grist
python3 scripts/fabriquer_base.py assets/bases-types/relation-communes.json --controle          # vérifie le fichier, sans réseau

export GRIST_API_KEY=…        # Windows : set GRIST_API_KEY=…      ne la donner à personne
python3 scripts/fabriquer_base.py assets/bases-types/relation-communes.json --serveur https://docs.getgrist.com --espace 12345
```
`--sans-donnees` ne garde que la structure et les listes ; `--sortie base.grist` télécharge le résultat. Pour votre version : copier le `.json`, le modifier, contrôler, fabriquer.

- **Lire les formules** sans rien installer : [essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=relation-communes), puis « Vue du code » dans le menu de gauche.
- **Tests** : `python3 -m pytest tests/test_bases_types.py -k relation-communes` ; sur un vrai Grist, `tests/test_bases_types_grist_reel.py`.
- **Contribuer** : [les règles](../../AGENTS.md), [comment proposer](../../CONTRIBUTING.md). Licence EUPL 1.2.

## Avant de se lancer
- Contacts et comptes rendus : des faits, jamais d'appréciation sur une personne. Chacun peut demander à lire sa fiche.
- Prévoir qui supprime les contacts qui ont quitté leurs fonctions.
- **La base livrée ne pose aucun droit d'accès.** Décider qui voit, qui saisit, qui décide, avant d'inviter : [le guide, et la commande qui pose les règles](../../construire-base-grist/references/droits.md).

**La même base peut servir pour** : le suivi des usagers d'un service, un réseau de partenaires, des entreprises accompagnées.
