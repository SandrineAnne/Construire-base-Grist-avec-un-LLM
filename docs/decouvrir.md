# Découvrir

[Accueil](../README.md) · **Découvrir** · [Construire sa base](construire.md) · [Qui tient la base](gerer.md) · [Exemples](exemples.md) · [Onze bases à ouvrir](demonstrations.md) · [Technique](technique.md)

Aucune connaissance n'est nécessaire. Cinq minutes suffisent pour savoir si c'est fait pour vous.

## Est-ce pour moi ?
Oui, si vous vous reconnaissez dans l'une de ces phrases :
- « On a trois versions du fichier, je ne sais plus laquelle est la bonne. »
- « Il faut l'ouvrir chacun son tour. »
- « Le code couleur, une seule collègue le connaît. »
- « Je découvre les retards quand on me téléphone. »
- « Tous les ans, je passe deux jours à refaire le bilan. »

Probablement pas, si votre fichier tient sur un écran, si vous êtes seul à vous en servir, ou s'il sert surtout à calculer. Gardez Excel : il fait cela très bien. Et si ce fichier est abîmé, l'[Atelier Excel](astuces/diagnostic-excel-avant-import.md) le répare, sans Grist.

## Excel ou Grist : la différence en un coup d'œil
| | Fichier Excel partagé | Base Grist |
|---|---|---|
| La même commune, dans cinquante dossiers | écrite cinquante fois, de trois façons | écrite une fois, choisie dans une liste |
| Un dossier en retard | quelqu'un pense à le colorier | il passe au rouge tout seul |
| À plusieurs en même temps | des copies, des conflits | chacun voit la saisie des autres |
| Retrouver tout ce qui concerne quelqu'un | ouvrir quatre fichiers | ouvrir sa fiche |
| Une erreur | espérer qu'il existe une sauvegarde | l'annuler, et retrouver qui a changé quoi dans l'historique |

## Essayer tout de suite
Un clic, et la base s'ouvre dans cette fenêtre. Ni compte, ni installation, rien n'est enregistré. Quatre bons choix pour commencer :

| Si votre quotidien, c'est… | Essayer en ligne | La garder |
|---|---|---|
| des dossiers à instruire, une séance à préparer | **[Subventions](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=subventions)** | [Télécharger](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/subventions.grist) |
| des salles à prêter | **[Prêt de salles](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=pret-salles)** | [Télécharger](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/pret-salles.grist) |
| des congés, des présences | **[Planning d'équipe](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=planning-equipe)** | [Télécharger](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/planning-equipe.grist) |
| une piscine, un office de tourisme, des ATSEM au temps annualisé | **[Planning en temps annualisé](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=planning-annualise)** | [Télécharger](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/planning-annualise.grist) |

**[Voir les onze bases](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/)**, ou [la page de chacune](../bases/README.md).

## Essayer en trois gestes, dans votre Grist
![1. Télécharger une base. 2. Dans Grist, cliquer sur Ajouter puis Importer un document. 3. Cliquer partout : rien n'est réel](images/essayer-trois-gestes.png)

**1. Télécharger une base**, dans le tableau ci-dessus.

**2. L'ouvrir dans Grist.** Prenez le Grist de votre organisation s'il existe, sinon créez un compte gratuit sur [docs.getgrist.com](https://docs.getgrist.com). Bouton **Ajouter**, puis **Importer un document**, puis le fichier téléchargé. (En anglais : *Add new*, *Import document*.)

**3. Cliquer partout.** Dans la base des subventions, par exemple :
- ouvrir « Nouveau dans l'équipe ? Commencer ici » ;
- « Importer », puis « Essayer avec un export inventé » : six demandes arrivent, avec leurs oublis ;
- « Rapports », onglet « Documents » : le rapport et la délibération sortent en Word, déjà remplis ;
- « Aide », puis taper une question comme vous la diriez à un collègue.

Quand vous avez fini, supprimez le document. C'est tout.

> **La première page reste vide ?** Votre Grist est peut-être ancien, ou n'autorise pas les pages personnalisées. Les données se lisent quand même : « Données source », en bas du menu. Votre service informatique saura répondre ; en attendant, regardez les [captures](exemples.md).

## Les questions qu'on n'ose pas poser
<details><summary><b>Est-ce que je peux casser quelque chose ?</b></summary>

Non. Vous travaillez dans votre propre copie, avec des personnes et des communes inventées. Vos fichiers Excel ne sont jamais touchés.
</details>

<details><summary><b>J'ai déjà un fichier Excel. Faut-il tout ressaisir ?</b></summary>

Le plus souvent, non. Un outil prépare vos listes sur votre poste, et vous demande ce qu'il ne comprend pas. Un planning en temps annualisé se reprend même tel quel. Une page de la base lit la grille, ses codes et ses couleurs, puis remplit l'année. Chaque nom y devient un numéro. Pour voir : [un planning inventé](fichiers/planning-excel-invente.xlsx), à déposer dans [cette base](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=planning-annualise), page « Reprendre un Excel ».
</details>

<details><summary><b>Ma base est déjà remplie. Une nouvelle version sort : je perds tout ?</b></summary>

Non. Dans la base, la page « Entretenir la base » cherche la mise à jour, montre ce qui change, puis attend votre accord. Ce que vous avez saisi ne bouge pas. Gardez quand même une copie avant : icône de partage, puis « Télécharger ».
</details>

<details><summary><b>Est-ce que c'est gratuit ?</b></summary>

Ce projet, oui, entièrement. Grist aussi, si votre organisation l'installe sur ses serveurs. En ligne, sa formule gratuite est limitée à 5 000 lignes par document (décembre 2026) : largement assez pour essayer.
</details>

<details><summary><b>Faut-il savoir programmer ?</b></summary>

Non. Pour essayer, il suffit de cliquer. Pour construire, vous répondez à des questions en français. Certaines étapes demandent un coup de main du service informatique : une fiche est prête à lui transmettre.
</details>

<details><summary><b>L'intelligence artificielle voit-elle mes données ?</b></summary>

Non, si vous suivez la méthode. Elle construit la base avec des données inventées. Vos vrais fichiers sont préparés et importés sur votre poste. Elle ne lit que des rapports du type « 3 dates illisibles, lignes 12, 40 et 58 », sans aucun nom. Et la base terminée fonctionne sans elle.
</details>

<details><summary><b>Que se passe-t-il si la personne qui a fait la base s'en va ?</b></summary>

C'est souvent le vrai problème des fichiers Excel. Ici, la base se lit, sa description tient dans un document, et la méthode nomme dès le départ la personne qui la tient, et celle qui la remplace. Chacune reçoit sa fiche. [Comment](gerer.md).
</details>

<details><summary><b>Est-ce que ça remplace notre logiciel métier ?</b></summary>

Pas s'il fait de la comptabilité, de la paie ou des factures. Souvent, oui, s'il s'agit de fichiers bricolés autour de ce logiciel. Les limites sont [écrites noir sur blanc](demonstrations.md#ce-quil-ne-faut-pas-lui-demander).
</details>

## Petit lexique
| Mot | Ce que c'est |
|---|---|
| **Base** | Plusieurs tableaux reliés entre eux. |
| **Guichet** | La page d'accueil de la base : on y cherche, on y saisit, on y suit. |
| **Tableau de bord** | Une page de chiffres, de graphiques et de cartes, toujours à jour. |
| **Données fictives** | Des données inventées, pour essayer sans risque. |
| **Assistant IA** | ChatGPT, Claude, Le Chat, Copilot ou un modèle installé chez vous. |
| **Skill** | Un dossier d'instructions qui apprend à l'assistant un savoir-faire. Ici : construire une bonne base. |
| **Widget** | Un écran ajouté dans Grist : le guichet, une carte, un planning. |
| **Instance** | « Un Grist » installé quelque part : celui de votre organisation, par exemple. |
| **`.grist`** | Un fichier qui contient une base entière, comme `.xlsx` contient un classeur. |

## Et maintenant ?
- **J'ai envie d'en voir plus** : les [exemples illustrés](exemples.md), ou les [onze bases](demonstrations.md).
- **J'ai un besoin** : [construire sa base](construire.md).
- **Je veux convaincre mon responsable** : ouvrez devant lui la base la plus proche de son service. Une démonstration de trois minutes vaut mieux qu'une note.
