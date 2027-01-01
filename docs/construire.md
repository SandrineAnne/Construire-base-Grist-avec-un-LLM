# Construire sa base

[Accueil](../README.md) · [Découvrir](decouvrir.md) · **Construire sa base** · [Qui tient la base](gerer.md) · [Exemples](exemples.md) · [Onze bases à ouvrir](demonstrations.md) · [Technique](technique.md)

Vous avez ouvert une base ou deux, vous vous servez parfois d'un assistant IA, et vous avez un vrai besoin. Voici le chemin complet.

![Partir de zéro ou moderniser une base existante, essayer un prototype en données fictives, l'installer dans son Grist, y mettre ses données sur son poste, puis le faire évoluer sur une copie sans données](images/visuel-appel.svg)

## 1. Choisir son point de départ
| Vous avez… | Dites à l'assistant |
|---|---|
| **un besoin proche d'une [base prête](../bases/README.md)** (le plus rapide) | « Pars de la base *subventions* et adapte-la aux aides à la vie associative de ma commune. » |
| **des tableurs**, une réunion, une idée | « Je voudrais remplacer notre fichier Excel de suivi par une base Grist. » |
| **une base Grist devenue pénible** | « Voici la structure de notre base, sans ses données. Réorganise-la en gardant toutes ses fonctions. » |

**À préparer** : la ligne de titres de vos fichiers, ou une capture avec les noms masqués ; ce qui doit alerter ; ce que votre responsable demande chaque année. Pas les données.

**Deux questions viennent tôt** : qui s'en servira (vous seul, une petite équipe, une organisation), et qui la tiendra dans un an. [Pourquoi elles changent tout](gerer.md).

## 2. Donner la méthode à l'assistant
| Assistant | Comment |
|---|---|
| Claude | Importer `construire-base-grist.skill` ([dernière version](../../../releases)) dans les skills |
| ChatGPT, Le Chat, Copilot | Coller [`PROMPT-SYSTEME.md`](../construire-base-grist/PROMPT-SYSTEME.md) dans les instructions d'un assistant personnalisé, joindre les fichiers de [`references/`](../construire-base-grist/references/) |
| Modèle installé chez vous (Open WebUI, LibreChat…) | Même chose |
| Aucun | Suivre [`SKILL.md`](../construire-base-grist/SKILL.md) soi-même |

## 3. Avancer pas à pas
| Étape | Vous | L'assistant |
|---|---|---|
| **Dire** | Répondez à une question à la fois ; chacune vient avec une proposition | Résume le tout sur une page et **attend votre accord** |
| **Essayer** | Cliquez, saisissez, critiquez | Construit la base avec des données inventées, puis corrige |
| **Installer** | Transmettez la fiche au service informatique, s'il y en a un | Prépare la base, sa notice et cette fiche |
| **Remplir** | Préparez vos fichiers sur votre poste (étape 4) | Vous guide d'après les rapports, sans voir vos données |
| **Faire vivre** | Dites ce qui manque ou ce qui coince (étape 6) | Prépare le changement sur une copie sans données |

**Demandez des écrans, pas des tableaux.** « Commence par un seul écran, celui que nous ouvrons le plus. » [Pourquoi, et à quoi cela ressemble](ecrans.md).

**Le bon réflexe** : faites essayer le prototype à la personne la moins à l'aise de l'équipe, sans l'aider. Là où elle hésite, c'est la base qu'il faut changer.

## 4. Y mettre ses vraies données
Cinq chemins, selon ce que vous avez. Les trois premiers sont de simples pages : un double-clic, rien à installer, aucune connexion, et vos fichiers d'origine ne sont pas modifiés. Pour les récupérer : ouvrir le lien, puis cliquer sur la flèche de téléchargement, en haut à droite du fichier.

| Votre situation | L'outil |
|---|---|
| Mon tableur est abîmé, trop lourd, plein de doublons | **[Atelier Excel](../construire-base-grist/assets/outils-navigateur/atelier-excel.html)** |
| Ma base est neuve : il faut remplir toutes ses tables | **[Préparer un import Grist](../construire-base-grist/assets/outils-navigateur/preparer-import-grist.html)** |
| Ma table contient déjà des lignes, je veux la compléter | **[Comparateur Grist et Excel](../construire-base-grist/assets/outils-navigateur/comparateur-grist-excel.html)** |
| Mon planning Excel a une colonne par jour, et l'équipe est au temps annualisé | la page **« Reprendre un Excel »** de la base [Planning en temps annualisé](../bases/planning-annualise/README.md) : une question par code, un numéro à la place de chaque nom, et toute l'année est remplie |
| Un autre planning, avec une colonne par jour | le menu à double-cliquer ([`lanceurs/`](../construire-base-grist/lanceurs/)), option 3 (demande Python) |

![Préparer un import Grist : deux tables reconnues, ce qui a été corrigé seul, les valeurs à rapprocher avec une proposition](images/preparer-import.png)

Ce qui est sûr est corrigé seul ; ce qui est douteux vous est demandé **une fois par valeur**, avec une proposition. Après l'import, « Comparer » de l'Atelier Excel vérifie qu'il ne manque rien. Ordre conseillé : [préparer un fichier Excel avant de l'importer](astuces/diagnostic-excel-avant-import.md).

## 5. Avant d'ouvrir à toute l'équipe
- [ ] Trois dossiers pris au hasard sont identiques à l'ancien fichier.
- [ ] Les **droits** sont posés, depuis la page « Gérer la base » : qui voit, qui saisit, qui décide ([cinq questions](gerer.md#3-qui-voit-quoi-)). Un formulaire ou une page masquée ne protège rien.
- [ ] **Deux gestionnaires** sont inscrits, et chacun a sa fiche.
- [ ] Chaque profil (responsable, contributeur, lecteur) a été essayé avec un vrai compte, et une personne non prévue ne voit rien.
- [ ] Le délégué à la protection des données a donné son avis, si la base parle de personnes.
- [ ] Chacun a reçu la **fiche d'une page** : ce qui arrive et où cliquer, ce que disent les couleurs, qui appeler.
- [ ] L'ancien fichier est passé en lecture seule. Sans cela, les deux vivront en parallèle.
- [ ] Les fichiers intermédiaires sont supprimés.

<details><summary>Voir la fiche remise aux utilisateurs</summary>

![Fiche d'une page pour les utilisateurs d'une base fictive, modifiable et imprimable](images/fiche-utilisateur.png)
</details>

## 6. La faire vivre
Les accès se règlent dans « Gérer la base », les listes juste en dessous.

**Une base prête, gardée telle quelle ?** « Entretenir la base », « Chercher une mise à jour » : ses écrans se remplacent, vos données ne bougent pas. « Planning en temps annualisé » met aussi à jour ses calculs. Un écran marqué « Modifié ici » a été changé chez vous : ne le cocher que pour abandonner ce changement.

**Une base adaptée ?** Une règle : **l'assistant n'est jamais branché sur la base en service**.
1. Dans Grist, **Dupliquer le document** en cochant **« Comme modèle »** : la copie garde tout, sauf les données.
2. L'assistant fait et teste le changement sur cette copie.
3. La personne habilitée le reporte avec un outil qui compare, simule, sauvegarde, puis vérifie qu'aucune ligne ne manque.

Un défaut n'apparaît qu'avec les vraies données ? Décrivez-le sans les valeurs : le message exact, « une date vide ». Détail : [`maintenance-base-en-service.md`](../construire-base-grist/references/maintenance-base-en-service.md).

## 7. Aller plus loin
- [Choisir le bon modèle et voir ce qu'il sait faire](exemples.md) : guichet, planning, cartes, statistiques, lecture de PDF.
- [Adapter une base prête](../construire-base-grist/references/bases-types.md), en modifiant un seul fichier.
- [Réussir la page d'entrée](../construire-base-grist/references/guichet.md) : c'est elle qui fait adopter la base.
- [Moderniser une base existante](../construire-base-grist/references/refonte-base-existante.md) sans perdre une fonction.
- [Le côté technique](technique.md).

**Ce qui coince le plus souvent** : l'organisation n'autorise pas les pages personnalisées dans Grist, ou la base a été faite sur une version plus récente que la sienne. Posez la question au service informatique **avant** de construire : [la fiche à lui transmettre](../construire-base-grist/references/fiche-service-informatique.md) contient les bonnes questions.
