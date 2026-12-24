<!-- Page fabriquée par bases/assembler.py : modifier catalogue.json ou la base, puis relancer. -->
# 🏥 Aides aux étudiants et professionnels de santé

[Accueil](../../README.md) · [Les onze bases](../README.md)

Bourses, aides à l'installation, forfaits kilométriques, projets : de la demande au dernier versement, avec l'engagement de service et l'enveloppe de chaque dispositif.

[![Aperçu de la base « Aides aux étudiants et professionnels de santé », avec des données inventées](apercu.png)](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=sante-etudiants-professionnels)

**[▶ Essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=sante-etudiants-professionnels)** · **[Télécharger la base Grist](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/sante-etudiants-professionnels.grist)** · **[Télécharger la skill](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/bases/sante-etudiants-professionnels/sante-etudiants-professionnels-grist.skill)** · [Le code](../../construire-base-grist/assets/bases-types/sante-etudiants-professionnels.json) · [Les écrans](ecrans/)

L'essai ouvre un vrai Grist dans le navigateur : ni compte, ni installation. Noms et montants sont inventés, rien n'est enregistré, on ne peut rien casser.

**À la place de** : un tableau par dispositif, l'échéancier des versements, le suivi des engagements.

**À essayer**
- Guichet, « Voir une personne » : la fiche à 360° avec ses aides, ses versements et ses contacts
- Guichet, « Faire les versements » : les échéances en retard remontent toutes seules
- « Nouvelle demande de bourse » : la même demande deux fois de suite est refusée
- Page « Dispositifs et enveloppes » : l’enveloppe dépassée passe au rouge

| Je débute | Je connais un peu Grist | Je développe |
|---|---|---|
| [La refaire pas à pas](#je-débute--la-refaire-pas-à-pas) | [L'adapter à mon service](#je-connais-un-peu-grist--ladapter) | [Le code et les outils](#je-développe--le-code-et-les-outils) |

## Je débute : la refaire pas à pas
1. **[Essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=sante-etudiants-professionnels)**, cinq minutes, en suivant « À essayer » ci-dessus.
2. **[Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/sante-etudiants-professionnels.grist)**. Dans Grist, choisir **Ajouter > Importer un document** et prendre ce fichier. Elle est à vous. Pas encore de Grist ? [Comment en ouvrir un gratuitement](../../docs/decouvrir.md).
3. **Se faire aider par un assistant IA.** [Télécharger la skill](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/bases/sante-etudiants-professionnels/sante-etudiants-professionnels-grist.skill), l'ajouter aux skills de Claude, puis lui dire :
   > Je voudrais adapter cette base à mon service. Pose-moi tes questions une par une, puis montre-moi un résumé avant de construire.

   Avec un autre assistant : lui joindre [`SKILL.md`](SKILL.md) et [le code de la base](../../construire-base-grist/assets/bases-types/sante-etudiants-professionnels.json), puis dire la même phrase.
4. **Préparer vos réponses.** L'assistant vous demandera :
   - Quels dispositifs, quels montants, quelles enveloppes ?
   - Combien de versements par aide, et à quel rythme ?
   - Quel engagement en échange, et combien d'années ?
   - Qui rappelle les personnes, et à quel moment ?
5. **Mettre vos vraies données**, sur votre poste, sans les montrer à l'assistant. [`preparer-import-grist.html`](../../construire-base-grist/assets/outils-navigateur/) prépare toutes les tables d'un coup, sur votre poste. [Comment s'en servir](../../construire-base-grist/references/reprise-donnees.md).

## Je connais un peu Grist : l'adapter
**D'abord les listes.** Remplacer les valeurs inventées de : « Universités », « Lieux d’exercice », « Dispositifs et enveloppes ». Le reste suit.

| Table | Ce que c'est | Colonnes | dont calculées |
|---|---|---|---|
| Universités | liste de réglage | 1 | – |
| Lieux d’exercice | liste de réglage | 3 | – |
| Dispositifs et enveloppes | liste de réglage | 5 | 3 |
| Personnes accompagnées | ce qu'on suit | 12 | 3 |
| Aides | ce qui se passe | 13 | 5 |
| Versements | ce qui se passe | 9 | 3 |
| Demandes et contacts | ce qui se passe | 7 | – |

**Les écrans, à copier-coller.** Ouvrir le code, tout copier. Dans Grist : ajouter une vue « Widget Creator » (« Custom Widget Builder » sur une ancienne version), coller, choisir la table et donner l'accès complet. Les réglages (tables, colonnes, mots) sont dans le bloc `CONFIG`, en tête du code.

| Page | Ce qu'elle fait | Code prêt à coller | Modèle d'origine |
|---|---|---|---|
| Guichet unique | La page d'entrée : chercher, voir une fiche, saisir, suivre, importer un tableur | [`guichet-unique.html`](ecrans/guichet-unique.html) | [`guichet.html`](../../construire-base-grist/assets/widgets-modeles/guichet.html) |
| Tableau de bord des aides | Tableau de bord, territoires et cartes ; se règle tout seul sur la table choisie | [`tableau-de-bord-des-aides.html`](ecrans/tableau-de-bord-des-aides.html) | [`indicateurs.html`](../../construire-base-grist/assets/widgets-modeles/indicateurs.html) |

Créer la structure sans les données inventées : `--sans-donnees`, voir ci-dessous. Poser les droits avant d'inviter l'équipe : [comment](../../construire-base-grist/references/droits.md).

## Je développe : le code et les outils
**La base entière tient dans [`sante-etudiants-professionnels.json`](../../construire-base-grist/assets/bases-types/sante-etudiants-professionnels.json)** : 7 tables, 50 colonnes dont 14 calculées, 2 écrans, menu et données inventées. [Le format, sur un exemple de vingt lignes](../../docs/technique.md#une-base-dans-un-fichier).

```bash
cd construire-base-grist
python3 scripts/fabriquer_base.py assets/bases-types/sante-etudiants-professionnels.json --controle          # vérifie le fichier, sans réseau

export GRIST_API_KEY=…        # Windows : set GRIST_API_KEY=…      ne la donner à personne
python3 scripts/fabriquer_base.py assets/bases-types/sante-etudiants-professionnels.json --serveur https://docs.getgrist.com --espace 12345
```
`--sans-donnees` ne garde que la structure et les listes ; `--sortie base.grist` télécharge le résultat. Pour votre version : copier le `.json`, le modifier, contrôler, fabriquer.

- **Lire les formules** sans rien installer : [essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=sante-etudiants-professionnels), puis « Vue du code » dans le menu de gauche.
- **Tests** : `python3 -m pytest tests/test_bases_types.py -k sante-etudiants-professionnels` ; sur un vrai Grist, `tests/test_bases_types_grist_reel.py`.
- **Contribuer** : [les règles](../../AGENTS.md), [comment proposer](../../CONTRIBUTING.md). Licence EUPL 1.2.

## Avant de se lancer
- Des personnes et des montants d'aide : registre des traitements et avis du délégué à la protection des données avant toute vraie donnée.
- Aucune information médicale n'a sa place dans cette base.
- **La base livrée ne pose aucun droit d'accès.** Décider qui voit, qui saisit, qui décide, avant d'inviter : [le guide, et la commande qui pose les règles](../../construire-base-grist/references/droits.md).

**La même base peut servir pour** : des bourses d'études, des aides à l'emploi, toute aide versée en plusieurs fois contre un engagement.
