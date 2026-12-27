# Ce qui se fait tout seul

[Accueil](../README.md) · [Des écrans, pas des tableaux](ecrans.md) · [Treize images](trouvailles.md) · [Onze bases à ouvrir](demonstrations.md) · [Technique](technique.md)

Une base tient si elle demande peu. Voici ce qu'elle peut faire seule, et ce qui reste à une personne.

| Quoi | Quand | Qui clique |
|---|---|---|
| **Les calculs et les alertes** : retards, restes à verser, situation d'un dossier | à chaque changement | personne |
| **Les contrôles** : doublon, lien cassé, date oubliée ([Entretenir la base](ecrans.md)) | à chaque changement | personne |
| **La page publique** : le service travaille le jour, la page est à jour au matin | chaque nuit | personne |
| **Le courriel d'alerte**, si un contrôle de la base passe au rouge | chaque nuit | personne |
| **Un fichier officiel** relevé et rangé pour un écran | chaque nuit | personne |
| **Les écrans de la base**, quand une meilleure version existe | quand on veut | une personne, un clic |
| **Vérifier un texte, signer, décider** | toujours | **une personne, jamais la machine** |

## Le robot de nuit
![Page publique fabriquée par le robot : « 18 subventions accordées, 506 200 € », une recherche, des boutons par enveloppe, une carte par subvention](images/robot-page.png)
*Fabriquée par le robot depuis la base « Subventions ». Données inventées. **[L'ouvrir](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/construire-base-grist/assets/automatique/exemple/sortie/)***

Chaque nuit :
1. il lit la base, avec une clé qui peut **seulement lire** ;
2. il garde les lignes et les colonnes qu'on lui a nommées, rien d'autre ;
3. il vérifie : contrôles de la base au vert, assez de lignes, pas de baisse brutale, aucun courriel ni téléphone ;
4. **tout est vert** : il met la page à jour et l'écrit dans [son journal](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/construire-base-grist/assets/automatique/exemple/sortie/journal.html). **Un seul refus** : l'ancienne version reste, et un courriel part.

Il n'appelle aucune IA, n'écrit jamais dans la base, et ne demande aucun logiciel à installer.

### À quoi il peut servir
- la liste des subventions accordées, à publier pour les habitants ;
- un annuaire de services, un agenda, une liste d'équipements ouverts au public ;
- une base interne, seulement surveillée : pas de page, un courriel quand quelque chose cloche.

### Avant de le lancer
**Ce qu'il publie, tout le monde peut le lire.** Une base sur des personnes ne se publie pas. La personne chargée de la protection des données donne son accord avant la première nuit.

## GitHub ou GitLab
| | GitHub | GitLab de votre organisation |
|---|---|---|
| Le robot de nuit | [`tache-github.yml`](../construire-base-grist/assets/automatique/tache-github.yml), à copier | [`gitlab-ci.yml`](../construire-base-grist/assets/automatique/gitlab-ci.yml), à copier |
| Essayé | la lecture d'un vrai Grist, oui ; la même tâche tourne déjà pour une autre base | **pas encore** : dites-nous si vous le faites |

## Le demander à l'assistant
« **Fais une page publique avec ces colonnes de ma base, mise à jour chaque nuit.** » Il prépare les fichiers. La clé, c'est une personne qui la range, dans les secrets du dépôt : **jamais dans une conversation**.

Le mode d'emploi complet : [`assets/automatique/LISEZMOI.md`](../construire-base-grist/assets/automatique/LISEZMOI.md).
