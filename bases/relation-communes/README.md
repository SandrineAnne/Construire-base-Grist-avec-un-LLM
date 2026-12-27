<!-- Page fabriquée par bases/assembler.py : modifier catalogue.json ou la base, puis relancer. -->
# 📇 Relation avec les communes et partenaires

[Accueil](../../README.md) · [Les onze bases](../README.md)

Tout ce qu'on sait d'une commune sur une seule fiche : contacts, demandes, projets, échanges. Les réponses en retard et les communes sans nouvelles depuis six mois remontent seules.

[![Aperçu de la base « Relation avec les communes et partenaires », avec des données inventées](apercu.png)](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=relation-communes)

**[▶ Essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=relation-communes)** · **[Télécharger la base Grist](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/relation-communes.grist)** · **[Télécharger la skill](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/bases/relation-communes/relation-communes-grist.skill)** · [Le code](../../construire-base-grist/assets/bases-types/relation-communes.json) · [Les écrans](ecrans/)

L'essai ouvre un vrai Grist dans le navigateur : ni compte, ni installation. Noms et montants sont inventés, rien n'est enregistré, on ne peut rien casser.

**À la place de** : le carnet d'adresses partagé, le tableau des demandes, les comptes rendus de visite éparpillés.

**À essayer**
- « Préparer une visite » : « Copier la fiche de visite », puis la coller dans un message
- « Répondre » : prendre une demande en charge, puis y répondre
- « Projets » : faire passer un projet à l'étape suivante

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
**D'abord les listes.** Remplacer les valeurs inventées de : « Thèmes et délais », « Fonctions ». Le reste suit.

| Table | Ce que c'est | Colonnes | dont calculées |
|---|---|---|---|
| Thèmes et délais | liste de réglage | 2 | – |
| Organisations | ce qu'on suit | 8 | 4 |
| Contacts | ce qu'on suit | 6 | – |
| Demandes | ce qui se passe | 12 | 4 |
| Projets accompagnés | ce qu'on suit | 9 | – |
| Échanges et relances | ce qui se passe | 10 | 1 |
| Fonctions | liste de réglage | 2 | – |
| Contrôles | suivi | 8 | 4 |
| Entretien | ce qui se passe | 9 | 2 |

**Les écrans, à copier-coller.** Ouvrir le code, tout copier. Dans Grist : ajouter une vue « Widget Creator » (« Custom Widget Builder » sur une ancienne version), coller, choisir la table et donner l'accès complet. Les réglages (tables, colonnes, mots) sont dans le bloc `CONFIG`, en tête du code.

| Page | Ce qu'elle fait | Code prêt à coller | Modèle d'origine |
|---|---|---|---|
| GUICHET UNIQUE | La page d'entrée : chercher, voir une fiche, saisir, suivre, importer un tableur | [`guichet-unique.html`](ecrans/guichet-unique.html) | [`guichet.html`](../../construire-base-grist/assets/widgets-modeles/guichet.html) |
| 📬 RÉPONDRE | Les demandes qui attendent, et le temps qu'il reste | [`repondre.html`](ecrans/repondre.html) | [`repondre.js`](../../construire-base-grist/assets/bases-types/relation-communes/repondre.js) |
| 🔹 Échanges et relances | Ce qui s'est dit, et les rappels promis | [`echanges-et-relances.html`](ecrans/echanges-et-relances.html) | [`relances.js`](../../construire-base-grist/assets/bases-types/relation-communes/relances.js) |
| 🤝 PRÉPARER UNE VISITE | Tout savoir d'une commune avant d'aller la voir | [`preparer-une-visite.html`](ecrans/preparer-une-visite.html) | [`visite.js`](../../construire-base-grist/assets/bases-types/relation-communes/visite.js) |
| 🔸 Projets | Où en est chaque projet accompagné | [`projets.html`](ecrans/projets.html) | [`projets.js`](../../construire-base-grist/assets/bases-types/relation-communes/projets.js) |
| RENDRE COMPTE | Demandes, délais et territoires | [`rendre-compte.html`](ecrans/rendre-compte.html) | [`indicateurs.html`](../../construire-base-grist/assets/widgets-modeles/indicateurs.html) |
| Chiffres des projets | Montants et étapes des projets accompagnés | [`chiffres-des-projets.html`](ecrans/chiffres-des-projets.html) | [`indicateurs.html`](../../construire-base-grist/assets/widgets-modeles/indicateurs.html) |
| 🔧 ENTRETENIR LA BASE | Ce qui cloche, les gestes à refaire, la mise à jour des écrans, effacer les exemples | [`entretenir-la-base.html`](ecrans/entretenir-la-base.html) | [`entretenir.js`](../../construire-base-grist/assets/ecrans/ecrans/entretenir.js) |
| 🔹 Listes et réglages | Les listes que les autres pages proposent, et les fonctions du service | [`listes-et-reglages.html`](ecrans/listes-et-reglages.html) | [`listes.js`](../../construire-base-grist/assets/ecrans/ecrans/listes.js) |

Créer la structure sans les données inventées : `--sans-donnees`, voir ci-dessous. Poser les droits avant d'inviter l'équipe : [comment](../../construire-base-grist/references/droits.md).

## Je développe : le code et les outils
**La base entière tient dans [`relation-communes.json`](../../construire-base-grist/assets/bases-types/relation-communes.json)** : 9 tables, 66 colonnes dont 15 calculées, 9 écrans, menu et données inventées. [Le format, sur un exemple de vingt lignes](../../docs/technique.md#une-base-dans-un-fichier).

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
