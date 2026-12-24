# Les droits : qui voit, qui saisit, qui décide

À traiter **avant** d'inviter qui que ce soit. Une base livrée n'a aucune règle : toute personne à qui on la partage comme « éditeur » peut tout lire, tout changer, tout effacer.

## Ce qui protège, ce qui ne protège pas
| | Simplifie | Protège |
|---|---|---|
| Un guichet, un écran, un formulaire de saisie | oui | **non** |
| Masquer une page ou une colonne | oui | **non** : la table reste lisible dans « Données source », à l'export et par l'API |
| Une règle d'accès de Grist | – | **oui**, partout : écrans, export, API |

- **« Et si on ne donnait que les formulaires ? »** Bonne idée pour *saisir* : c'est à cela que sert le guichet. Mais ce n'est pas une protection. Et on ne peut pas tout fermer : un écran lit les tables **avec les droits de la personne connectée** ; sans droit de lecture, il est vide.
- **Le formulaire natif de Grist** (lien public) convient à qui n'a pas de compte : il dépose, il ne voit rien, on ne sait pas qui il est. Bien pour une inscription, pas pour une équipe.
- Une donnée que certains ne doivent pas voir ne se cache pas : elle se met derrière une règle, ou dans une autre base.

## Quatre situations
| | Lire | Saisir, corriger | Supprimer | Listes de réglage | Structure et droits |
|---|---|---|---|---|---|
| **Propriétaire** (deux personnes au moins) | tout | tout | tout | oui | oui |
| **Responsable** | tout | tout | tout | oui | non |
| **Contributeur** | tout | tables d'activité | ce qu'il a créé | non | non |
| **Lecteur** | tout | non | non | non | non |
| **Personne absente de la table « Accès »** | rien | non | non | non | non |

La dernière ligne compte le plus : un partage fait trop vite n'ouvre rien.

## Poser les droits
`scripts/poser_droits.py` lit la description de la base et pose ces règles d'un coup.
```bash
python3 scripts/poser_droits.py --base assets/bases-types/subventions.json --simulation        # ce que chacun pourra faire, en clair

export GRIST_API_KEY=…        # clé d'un propriétaire, jamais dans une conversation
python3 scripts/poser_droits.py --base ma-base.json --serveur https://… --doc IDENTIFIANT --responsable prenom.nom@exemple.fr
```
1. Lire le résultat de `--simulation` avec la personne : « Est-ce bien ce que vous voulez ? »
2. Poser. Une table **« Accès »** apparaît : une ligne par personne, avec son adresse et son profil.
3. Partager le document à ces personnes comme **éditeur** ; c'est la table qui décide de la suite.

Le script s'arrête si la base a déjà des règles posées autrement. `--retirer` enlève les siennes. Il ajoute une colonne « Créé par » aux tables d'activité, pour la règle « on ne supprime que ce qu'on a créé ».

**Sans clé d'API** : « Permissions avancées », dans le menu de gauche. Créer la table `Acces` (`Courriel`, `Profil`), l'ajouter comme attribut utilisateur (`Agent`, sur l'adresse), puis recopier les conditions de `regles()` dans le script.

## Les cas particuliers
Clé `"droits"` du `.json` :
- `"lecture"` : tables que seuls les responsables modifient (les chiffres venus d'un autre logiciel) ;
- `"perimetre"` : un contributeur ne modifie que les lignes de sa direction, de son site… ; la table « Accès » gagne une colonne « Périmètre » ;
- `"fige"` : à partir d'une étape (« Arbitrée », « Votée »), seuls les responsables modifient ;
- `"reserve"` : colonnes des responsables (montant retenu, avis).

Exemple complet : `assets/bases-types/budget-collectivite.json`. Un contributeur y lit tout : pour cacher des lignes (dossiers d'un autre service, données de santé), écrire une règle de lecture et vérifier que chaque écran s'ouvre encore.

## Vérifier, profil par profil
« Permissions avancées » > **« Voir en tant que »**, ou un vrai compte de chaque profil. Pour chacun : ouvrir chaque écran ; saisir ; corriger ; supprimer la ligne d'un collègue ; modifier une liste de réglage ; ouvrir « Données source ». Et une personne absente de la table : elle ne doit rien voir.

Refaire ce tour après toute évolution : une table ajoutée est en lecture seule tant qu'aucune règle ne l'ouvre.

## À dire
- Les règles ne remplacent ni l'avis du délégué à la protection des données, ni le choix d'un hébergement.
- Un propriétaire voit tout. Ne pas multiplier les propriétaires.
- Qui peut lire peut copier ou photographier : on ne donne à lire que ce qui peut l'être.
- Essayé sur Grist 1.7.23 avec de vrais comptes, sur quatre bases (`tests/test_droits_grist_reel.py`).
