# Les droits : qui voit, qui change, jusqu'à la cellule

À traiter **avant** d'inviter qui que ce soit. C'est, de l'avis de ceux qui les écrivent, le réglage le plus long de Grist : formules à rédiger table par table, essais profil par profil, tout à refaire après une évolution. Ici, on **répond à des questions** ; les règles s'écrivent seules, se relisent en français, se posent en un clic.

## Ce qui protège, ce qui ne protège pas
| | Simplifie | Protège |
|---|---|---|
| Un guichet, un écran, un formulaire de saisie | oui | **non** |
| Masquer une page, ranger un tableau dans « Données source » | oui | **non** : il s'ouvre, s'exporte et se lit par l'API |
| Une règle d'accès de Grist | – | **oui**, partout : écrans, tableau, export, API |

Un écran lit les tables **avec les droits de la personne connectée**. Ce qu'une règle cache n'arrive pas jusqu'à lui. Le **formulaire natif de Grist** (lien public) convient à qui n'a pas de compte : il dépose, il ne voit rien.

## Les questions à poser, au cadrage
**Une personne seule s'en sert ?** Rien à régler, passer cette page (`gerer-la-base.md`, « D'abord, la taille »). Sinon, une à la fois, avec la proposition par défaut. Beaucoup de services s'arrêtent à la première.

1. **Faut-il des règles ?** « Dans cette équipe, tout le monde peut-il tout lire et tout corriger ? » *Défaut : tout le monde lit ; on ne supprime que ce qu'on a créé ; une personne hors de la liste ne voit rien.* Ces règles-là se posent toujours.
2. **Quoi ?** « Y a-t-il une information que quelqu'un, ici, ne devrait pas voir ? » Aider avec des exemples de sa base : des noms, un téléphone, une remarque, un montant pas encore décidé, un refus. Une table entière, une colonne, certaines lignes, ou une colonne pour certaines lignes.
3. **Pour qui ?** « Qui ne doit pas la voir ? » Les lecteurs (direction, bureau de l'association, élus, partenaires), ou aussi les contributeurs ? Gestionnaires et responsables voient tout.
4. **Dans quel cas ?** « Toujours, ou seulement parfois ? » Quand un dossier est confidentiel ; hors de son site, de son équipe, de sa classe ; pour les lignes des autres.
5. **Et pour changer ?** « Qui peut modifier quoi ? À partir de quand n'y touche-t-on plus ? » Listes de réglage, montants retenus, dossiers déjà décidés.

**Trois signaux** qui imposent la question 2 même si personne n'en parle : des noms avec un téléphone ou un courriel ; une zone de texte libre sur des personnes ; des lecteurs extérieurs à l'équipe (direction, bureau, élus, partenaires). Santé, social, ressources humaines : l'avis du délégué à la protection des données vient avant.

**Moins, c'est mieux.** Chaque règle s'essaie avec un compte de chaque profil. Si deux publics ne doivent presque rien voir en commun, faire deux bases, ou une page publiée la nuit avec les seules colonnes choisies (`assets/automatique/`).

## Trois niveaux, pour toute information sur une personne
**« Si cette information circulait, qui serait gêné ? »** La question vaut pour les clients d'un commerce, les adhérents d'un club, les élèves d'une classe ou les usagers d'un service.

| | Exemples | Qui la voit |
|---|---|---|
| 1. **Personne** | ce qui est déjà affiché, public ou convenu | tout le monde dans l'équipe, lecteurs compris |
| 2. **La personne concernée** | téléphone, adresse, pièces, impayé, demande refusée | ceux qui s'en servent pour travailler |
| 3. **La personne, gravement** | santé, ressources, situation familiale, remarque sur quelqu'un | le moins de monde possible, ou pas dans la base |

Une remarque en texte libre est toujours au niveau 3 : on ne sait pas ce qui y sera écrit.

**« Mais c'est public ! »** Souvent à moitié vrai. Exemple, l'argent public : pour la CADA, le nom du bénéficiaire et le montant d'une aide se communiquent à qui les demande si elle ne dépend pas de la situation de la personne ; si elle en dépend, non ([conseil n° 20222274](https://cada.data.gouv.fr/20222274/), [article L311-6](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000037269056), lus le 28 décembre 2026). Les coordonnées et les remarques, elles, restent au niveau 2 ou 3. Et une information communicable reste une donnée personnelle : elle ne se montre pas à une IA pour autant.

Ce tableau aide à poser la question. Le délégué à la protection des données, s'il y en a un, y répond ; sinon, la CNIL.

## Des réponses aux règles
Clé `"droits"` du `.json`. Rien à écrire si la réponse à la question 2 est non.

| Réponse | Ce qu'on écrit |
|---|---|
| « La direction ne doit pas voir les appels » | `"cache": [{"table": "Contacts", "a": ["Lecteur"]}]` |
| « Pas les téléphones » : une **colonne** | `{"table": "Personnes", "colonnes": ["Telephone"]}` |
| « Pas les dossiers confidentiels » : des **lignes** | `{"table": "Dossiers", "quand": {"colonne": "Confidentiel", "valeurs": [true]}}` |
| « Pas le motif quand c'est refusé » : des **cellules** | `{"table": "Aides", "colonnes": ["Suite"], "quand": {"colonne": "Statut", "valeurs": ["Refusée"]}}` |
| « Chacun ne voit que sa direction » | `{"table": "Propositions", "hors_perimetre": true}`, avec `perimetre` |
| « Chacun ne voit que ses demandes » | `{"table": "Demandes", "sauf_auteur": true}` |
| « Chaque agent ne voit que lui » | `"perimetre": {"table": "Agents", "colonnes": {"Agents": "Ligne", "Absences": "Agent"}}` et `{"table": "Agents", "hors_perimetre": true}` pour chaque table ; « Ligne » est une colonne calculée, `$id` |
| « Seuls les responsables changent cette liste » | `"lecture": ["Cles"]` |
| « Chacun ne modifie que sa direction » | `"perimetre": {"table": "Directions", "colonnes": {"Propositions": "Direction"}}` |
| « Une fois décidé, on n'y touche plus » | `"fige": {"Propositions": {"colonne": "Etat", "valeurs": ["Arbitrée"]}}` |
| « Le montant retenu, c'est le responsable » | `"reserve": {"Propositions": ["Ajustement_retenu"]}` |

`a` dit à qui l'on cache : contributeurs et lecteurs si rien n'est écrit. Exemples complets : `sante-etudiants-professionnels.json` (la direction suit les montants, sans un nom) `budget-collectivite.json` (une direction ne modifie que ses propositions) et `planning-annualise.json` (un agent ne lit que ses lignes et n'écrit que ses demandes).

Dans `perimetre`, `dit` nomme le choix proposé dans « Gérer la base » (« Sa ligne du planning ») et `aide` l'explique. `profils` donne le profil d'une fonction quand son nom ne le dit pas (`{"Ressources humaines": "Responsable"}`). Dans `assume`, `"Agents.*"` vaut pour toutes les colonnes d'une table dont chaque ligne ne parle que d'une personne.

**Un menu par profil.** Grist retire du menu toute page rattachée à une table que la personne ne lit pas. Rattacher donc les pages du service à une table cachée aux autres : `"table"` dans `widgets`, puis `{"table": "Signal", "a": ["Contributeur"]}` dans `cache`. Un écran se rafraîchit quand **sa** table change : « Signal » a pour cela une formule qui change dès que le planning change. Ce n'est qu'un confort : ce qui protège, ce sont les règles sur les données.

**Montrer sans tout dire.** Une équipe a besoin de savoir qui travaille, pas pourquoi quelqu'un n'est pas là. Écrire alors une colonne calculée qui ne garde que l'utile, dans une table que tous lisent (`Calendrier.Equipe` du planning annualisé : un horaire, ou rien), et cacher le reste.

## Le piège : une formule répète ce qu'on cache
Dans Grist, une formule lit toute la base, quels que soient les droits. Cacher le nom d'une personne ne sert à rien si une autre colonne affiche « Bourse · Mme X · 2026 », ou si une référence montre ce nom.
```bash
python3 scripts/poser_droits.py --base ma-base.json --simulation
```
affiche ce que chacun pourra faire, un tableau « qui voit quoi », puis **les colonnes à relire** : celles qui se servent de ce qu'on cache, et celles qui se servent de celles-là. Pour chacune : la cacher aussi, ou dire pourquoi on la laisse (`"assume": {"Aides.Commune": "suivi par commune, sans nom"}`). Un total est souvent acceptable ; dans une petite commune, il peut désigner quelqu'un.

« Entretenir la base » suit tout seul : à qui l'on cache des lignes, il dit combien clochent, pas lesquelles.
Vécu : sur la base des aides en santé, une colonne oubliée à la main laissait passer tous les noms. Le script l'a trouvée.

## Ce que montrent les écrans
Une cellule cachée n'est pas une panne. Les écrans affichent « 🔒 réservé » dans la fiche et une ligne en haut : « Ce profil ne voit pas tout. Ici, un vide ou un zéro peut être une information réservée. » Un total calculé dans l'écran ne compte que ce que la personne voit.

## Les quatre profils
| | Lire | Saisir, corriger | Supprimer | Listes | Accès | Forme de la base |
|---|---|---|---|---|---|---|
| **Gestionnaire** (deux au moins) | tout | tout | tout | oui | oui | oui, comme « propriétaire » dans Grist |
| **Responsable** | tout | tout | tout | oui | non | non |
| **Contributeur** | tout, sauf ce qui est caché | tables d'activité | ce qu'il a créé | non | non | non |
| **Lecteur** | tout, sauf ce qui est caché | non | non | non | non | non |
| **Personne absente de la liste** | rien | non | non | non | non | non |

La dernière ligne compte le plus : un partage fait trop vite n'ouvre rien. Un contributeur note aussi les gestes d'entretien qu'il a faits, sans pouvoir changer la liste.

## Poser les droits
1. Lire le résultat de `--simulation` **avec la personne** : « Est-ce bien ce que vous voulez ? »
2. Page **« Gérer la base » : « Poser les droits »**, deux clics. Aucune clé, aucune commande. Il faut être « propriétaire » du document.
3. Inscrire les personnes, puis les inviter dans Grist : gestionnaire comme « propriétaire », lecteur comme « lecteur », les autres comme « éditeur ».

Une base sans cette page, ou un service informatique qui préfère une commande :
```bash
export GRIST_API_KEY=…        # clé d'un propriétaire, jamais dans une conversation
python3 scripts/poser_droits.py --base ma-base.json --serveur https://… --doc IDENTIFIANT --gestionnaire prenom.nom@exemple.fr
```
Les deux s'arrêtent si la base a déjà des règles posées autrement. `--retirer` enlève les leurs.

**À la main**, si rien d'autre n'est possible : « Permissions avancées », créer la table `Acces` (`Courriel`, `Profil`), l'ajouter comme attribut utilisateur (`Agent`, sur l'adresse), puis recopier les conditions de `regles()`.

## Vérifier, profil par profil
« Permissions avancées » > **« Voir en tant que »**, ou un vrai compte de chaque profil. Pour chacun : ouvrir chaque écran, saisir, corriger, supprimer la ligne d'un collègue, changer une liste, ouvrir « Données source », chercher une information cachée. Et une personne absente de la liste : elle ne doit rien voir.

**Après toute évolution** : « Refaire les droits », puis ce même tour. Une table ajoutée est en lecture seule tant qu'aucune règle ne l'ouvre.

## À dire
- Les règles ne remplacent ni l'avis du délégué à la protection des données, ni le choix d'un hébergement.
- Un gestionnaire voit tout. Ne pas les multiplier.
- Qui peut lire peut copier ou photographier.
- Avec des règles, seuls les propriétaires téléchargent le document entier et ouvrent les instantanés.
- Essayé sur Grist 1.7.23 avec de vrais comptes, page par page (`tests/test_droits_grist_reel.py`, `tests/test_gerer_grist_reel.py`). Pas encore sur une base en service.
