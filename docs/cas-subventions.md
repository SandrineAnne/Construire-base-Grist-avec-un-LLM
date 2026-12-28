# Cas d'usage : les subventions sportives, du dépôt en ligne à la délibération

[Accueil](../README.md) · [Découvrir](decouvrir.md) · [Construire sa base](construire.md) · [Exemples](exemples.md) · [Onze bases à ouvrir](demonstrations.md) · [Technique](technique.md)

**Le problème.** Les clubs déposent leur demande en ligne. Ensuite, tout se refait à la main : recopier dans un tableau, recalculer d'après le barème, ressaisir dans le logiciel financier, puis encore dans le rapport, l'annexe, la délibération et la convention. Une faute de frappe se retrouve devant les élus.

**La réponse.** Une base Grist qui part du fichier de la plateforme et va jusqu'au Word de la délibération. Chaque information est saisie une fois. Le montant se calcule, la base dit ce qui cloche, une personne décide.

Cette base n'est pas une maquette. Elle a été faite pour le service des sports d'un département, à partir de ses délibérations et de son règlement. Ici, l'outil est le même ; **le territoire, les clubs, les élus, les barèmes et les montants sont inventés**.

**[Essayer en ligne, sans compte ni installation →](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=subventions)**

![« Subventions sportives 2027 » : 74 jours avant la séance, 47 dossiers importés, 16 à instruire, 177 678 € proposés, puis une piste d'athlétisme où chaque aide avance vers la ligne d'arrivée de ses crédits](images/base-subventions-guichet.png)

## Ce que chacun y trouve
| | |
|---|---|
| **La personne qui instruit** | « Guichet ». Elle dépose le fichier de la plateforme, les dossiers arrivent. Pour chacun : le montant du barème et son calcul, ce qui a été voté l'an dernier, les points à vérifier (budget recopié d'un autre club, mauvaise année, pièce absente). Ce qui est simple se propose d'un coup. |
| **Qui prépare la séance** | Le rapport, l'annexe, la délibération et les conventions en Word, déjà remplis. Ce qui manque sort en jaune. Les absents, les pouvoirs, les voix, et les élus qui ne votent pas. |
| **Qui présente aux élus** | « Séance » : huit écrans, à avancer d'une flèche. Un club cité ? On tape trois lettres, son dossier s'ouvre. |
| **La direction** | « Cartes » par canton, commune ou intercommunalité. « Statistiques » par discipline, par territoire, par taille d'aide. |
| **Qui évalue la politique** | « Évaluation » : six objectifs, vingt indicateurs, et les questions auxquelles on **ne sait pas** encore répondre, avec la donnée à réunir. |

![Une demande ouverte : montant demandé, montant voté l'an dernier, montant calculé et sa règle, montant proposé ; à droite, « Même budget qu'une autre structure. Erreur de copie ? »](images/base-subventions-instruire.png)

![Quatre documents Word d'un département inventé : le rapport, son annexe, le projet de délibération et une convention, avec en jaune ce que la base ne connaît pas](images/base-subventions-word.png)

![Carte d'un territoire inventé, commune par commune : plus c'est foncé, plus l'aide par habitant est forte ; un cercle pour le montant, des hachures là où personne n'est aidé](images/base-subventions-carte.png)

![« 177 678 € pour 27 structures sportives » : le premier écran de la séance, avec une piste d'athlétisme où chaque couloir porte une discipline](images/base-subventions-seance.png)

![« 6 objectifs, 20 indicateurs » : pour chacun, sa dernière valeur, son évolution, sa limite, et une case où la cible attend une décision](images/base-subventions-evaluation.png)

## Tout récupérer
| | Pour | |
|---|---|---|
| **Le modèle** | l'avoir dans son Grist, avec le département inventé | [Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/subventions.grist), puis dans Grist : **Ajouter > Importer un document** |
| **La skill** | la refaire avec ses aides et son barème, guidé par un assistant IA | [Télécharger la skill](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/bases/subventions/subventions-grist.skill) · [la lire](../bases/subventions/SKILL.md) |
| **Le code source** | adapter, vérifier, contribuer | [plus bas](#le-code-source) |

## La méthode : comment elle a été faite
Sept étapes. Elles valent pour toute base qui finit par un document officiel.

1. **Partir du dernier document, pas du premier tableau.** On a posé sur la table une délibération votée et son annexe. Chaque case de l'annexe est devenue une question : d'où vient-elle, qui la connaît, quand ?
2. **Écrire les règles en français avant tout écran.** Un barème, un pourcentage plafonné, un forfait, un tarif par licencié, une formule pour les comités, et « au cas par cas ». Six règles couvrent toutes les aides.
3. **Prouver les règles sur l'année passée.** La base a recalculé des centaines de montants déjà votés. Un écart a toujours une raison : une règle mal comprise, ou une vraie exception. C'est l'étape qui donne confiance. Ne pas la sauter.
4. **Lire un vrai export, tel qu'il sort.** Les titres de colonnes ne sont jamais ceux qu'on imagine. Exemple vécu : « montant de la subvention accordée » par quelqu'un d'autre était pris pour le montant demandé.
5. **Laisser dehors ce qui n'a rien à faire là.** Courriels, téléphones, RIB, noms d'enfants : l'import les reconnaît et ne les reprend pas.
6. **La machine calcule et signale, une personne décide.** Un montant différent du calcul est permis : il faut écrire pourquoi. Le vote demande deux clics.
7. **Dire ce qu'on ne sait pas.** La page « Évaluation » ne prétend jamais qu'une aide a produit un effet. Elle dit quelle donnée manque pour le savoir.

### Ce qu'il faut réunir avant de commencer
- Une délibération votée, son rapport et son annexe ; si possible, l'année entière.
- Le règlement des aides et le barème.
- Un export de la plateforme de dépôt, **titres de colonnes seulement** : au guichet, « Copier les titres sans les données ».
- Le modèle de convention approuvé.
- La liste des élus de l'instance, dans l'ordre de la délibération.
- Une heure avec la personne qui instruit, et une avec celle qui prépare les séances.

### Ce qu'on peut dire à l'assistant IA
> Voici notre règlement des aides et une délibération votée. Pars de la base « subventions ». Liste nos aides, la règle de calcul de chacune, et ce qui manque pour les calculer. Pose-moi tes questions une par une. N'écris rien avant mon accord.

> Voici les montants votés l'an dernier. Recalcule-les avec nos règles et montre-moi seulement les écarts, avec une explication possible pour chacun.

Une délibération publiée peut se montrer à un assistant en ligne. Un dossier de demande, non : il contient des noms, des adresses, des comptes bancaires.

## La refaire chez vous
### Sans rien installer
1. **[Essayer en ligne](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=subventions)** : au guichet, « Importer », puis « Essayer avec un export inventé ».
2. **Télécharger la base** et l'importer dans votre Grist.
3. **« Entretenir la base »** : « Effacer tous les exemples ». Dossiers, clubs, élus et crédits inventés partent ; les règles et les listes restent.
4. **« La collectivité »** : votre nom, votre service, vos élus, votre modèle de convention. Le logo : au guichet, onglet « Aide ».
5. **« Crédits et barèmes »** : vos aides, votre barème, vos crédits.
6. **« Guichet »** : votre premier export.

À ce stade tout marche, sauf la carte et les licences : ce sont encore celles du territoire inventé.

### Avec votre territoire
Un script va chercher les données publiques de votre département ou de votre intercommunalité : communes, population, cantons, contours, licences et clubs par discipline, équipements sportifs. Une minute, sans compte ni clé.
```bash
cd construire-base-grist/scripts
python3 preparer_subventions.py --dep 58 --nom "Département de …" --court "…" --dossier ma-base
```
Pour une intercommunalité : `--epci` et son numéro SIREN à la place de `--dep`. Le dossier `ma-base` contient la base prête à fabriquer, ses écrans avec votre carte, et trois fichiers à importer si votre base existe déjà. Puis, avec une [clé d'accès à Grist](technique.md) :
```bash
python3 fabriquer_base.py ma-base/subventions.json --serveur https://votre-grist --espace 12
```
Sans clé : ouvrir `ma-base/subventions/cartes.html`, tout copier, et le coller à la place du code de la page « Cartes » ; faire de même avec `seance.html`. Puis importer les trois fichiers de `a-importer`.

| Donnée publique | D'où elle vient |
|---|---|
| Communes, population, intercommunalités, contours | [geo.api.gouv.fr](https://geo.api.gouv.fr), Etalab, INSEE et IGN |
| Cantons | [code officiel géographique](https://www.data.gouv.fr/datasets/code-officiel-geographique-1), INSEE |
| Licences et clubs, par commune et fédération | [recensement des licences et clubs](https://www.data.gouv.fr/datasets/donnees-geocodees-issues-du-recensement-des-licences-et-clubs-aupres-des-federations-sportives-agreees-par-le-ministere-charge-des-sports), ministère chargé des sports |
| Équipements sportifs | [Data ES](https://equipements.sports.gouv.fr), ministère chargé des sports |

### Pour autre chose que le sport
Culture, vie associative, environnement : le chemin est le même. Dans « Crédits et barèmes », changer les aides et les règles. Dans « Listes et réglages », « Fédérations » devient la liste de vos domaines, avec les mots qui les désignent. Les mots « discipline » et « licenciés » sont écrits dans les écrans : demander à l'assistant de les remplacer dans les sources, puis de réassembler. **Cela n'a pas encore été fait** : si vous vous lancez, racontez-le-nous.

## Le code source
| Fichier | Rôle |
|---|---|
| [`subventions.json`](../construire-base-grist/assets/bases-types/subventions.json) | la base entière : 29 tables, contrôles, gestes d'entretien, menu, données inventées |
| [`regles.js`](../bases/subventions/sources/regles.js) | **le cœur** : les calculs, les points à vérifier, les crédits, le quorum et les voix. Commun aux cinq écrans : une règle n'est écrite qu'une fois |
| [`lecture.js`](../bases/subventions/sources/lecture.js) | lire un fichier Excel ou CSV dans le navigateur, reconnaître les colonnes, écarter les données personnelles |
| [`documents.js`](../bases/subventions/sources/documents.js) | fabriquer les Word, sans logiciel ni serveur |
| [`guichet.js`](../bases/subventions/sources/guichet.js), [`seance.js`](../bases/subventions/sources/seance.js), [`cartes.js`](../bases/subventions/sources/cartes.js), [`statistiques.js`](../bases/subventions/sources/statistiques.js), [`evaluation.js`](../bases/subventions/sources/evaluation.js) | un écran chacun ; [`fond.js`](../bases/subventions/sources/fond.js) dessine la carte, [`stats.js`](../bases/subventions/sources/stats.js) compte |
| [`structures.js`](../construire-base-grist/assets/bases-types/subventions/structures.js), [`credits.js`](../construire-base-grist/assets/bases-types/subventions/credits.js), [`collectivite.js`](../construire-base-grist/assets/bases-types/subventions/collectivite.js) | les pages de réglage, avec le [moteur commun](../construire-base-grist/assets/ecrans/LISEZMOI.md) |
| [`assembler.py`](../bases/subventions/assembler.py) | réunit les sources en cinq écrans. Modifier les sources, jamais les écrans |
| [`donnees_fictives.js`](../bases/subventions/donnees_fictives.js) | le département inventé, toujours le même ; les montants viennent des règles |
| [`preparer_subventions.py`](../construire-base-grist/scripts/preparer_subventions.py) | votre territoire, avec les données publiques |
| [tests](../tests/test_subventions.py), [sur un vrai Grist](../tests/test_subventions_grist_reel.py) | ce qui est vérifié à chaque version |

Changer une règle : la modifier dans `regles.js`, écrire le cas dans les tests, puis
```bash
python3 bases/subventions/assembler.py && node bases/subventions/donnees_fictives.js && python3 -m pytest tests/test_subventions.py -q
```
Aucune bibliothèque, aucun appel extérieur, sauf le fond de plan de l'IGN si on coche la case. Licence publique de l'Union européenne : on peut reprendre, modifier et partager.

## Ce qui a été vérifié, et ce qui ne l'a pas été
**Vérifié** : les règles de calcul une par une ; le quorum et les pouvoirs, qui ne se comptent pas pareil dans un département et dans une commune ; un export importé deux fois sans doublon ; les Word s'ouvrent ; des données piégées ne déclenchent rien ; le parcours complet, de l'export au vote, sur un vrai Grist 1.7.23 ; le script sur deux départements et une intercommunalité. Les articles de loi cités ont été relus le 28 décembre 2026.

**Pas encore** : une année entière en service réel ; une commune qui s'en sert pour de vrai ; un Grist plus ancien ; l'accessibilité (aucun audit RGAA) ; un autre domaine que le sport.

## Avant de se lancer
- **La base ne remplace pas le logiciel financier.** Le paiement y reste. La base prépare la saisie, puis compare les deux montants.
- **Le modèle de convention est un exemple.** Il cite les textes en vigueur, mais c'est votre service juridique qui l'approuve.
- **Les noms et coordonnées des responsables d'associations sont des données personnelles.** L'import les laisse de côté. Pour les aides aux jeunes sportifs, seul le club est repris, jamais l'enfant. Prévenir la personne chargée de la protection des données.
- **Aucun droit n'est posé dans le modèle.** Avant d'inviter quelqu'un, page « Gérer la base », « Poser les droits ». Un vote enregistré n'est alors modifié que par un responsable ou le gestionnaire : [ce que chacun peut faire](../construire-base-grist/references/droits.md).
- **La taille compte.** Essayée avec 1 100 dossiers, elle reste rapide. La formule gratuite de Grist en ligne s'arrête à 5 000 lignes.

**Vous aviez l'ancienne base « Subventions, de la demande au bilan » ?** Elle continue de marcher chez vous, avec ses enveloppes et ses versements. Ses écrans ne se mettent plus à jour d'ici. Son code reste dans [l'historique, version 2.23.1](https://github.com/SandrineAnne/Construire-base-Grist-avec-un-LLM/tree/8ed4b93/construire-base-grist/assets/bases-types).

Une question, une idée, un défaut ? [Le dire ici](../../../issues) (compte GitHub gratuit nécessaire), sans joindre de vraies données.
