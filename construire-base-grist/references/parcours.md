# Les parcours : où construire, où installer, comment alimenter

> Pour l'assistant. L'utilisateur répond à une seule question (« Où vivra la base, et avez-vous un assistant IA installé chez vous ? ») ; l'assistant en déduit le parcours et l'annonce en une phrase, sans montrer ce tableau.

## Trois phases, quel que soit le parcours
| Phase | Ce qu'on fait | Données |
|---|---|---|
| 1. Fabriquer le modèle | Questionner, modéliser, construire, ajouter les widgets, faire tester | Fictives uniquement |
| 2. Installer le modèle | Télécharger sans historique, inspecter, importer dans l'instance cible, vérifier | Aucune donnée réelle |
| 3. Alimenter la base | Remettre en forme les fichiers existants, importer, contrôler | Réelles, traitées sur le poste ou dans l'instance |

## Les parcours
| Infrastructure | Phase 1 : où construire | Phase 2 : installer | Phase 3 : données réelles |
|---|---|---|---|
| **A. Assistant en ligne + Grist en ligne** (getgrist.com) | Espace Grist en ligne, connecteur ou API | Rien à installer, ou copie du document pour repartir propre | Scripts sur le poste ; import par l'interface ou l'API. L'assistant ne voit pas les données |
| **B. Assistant en ligne + Grist de l'organisation** (auto-hébergé) | Espace Grist en ligne (données fictives) | .grist sans historique importé dans l'instance ; widgets vérifiés | Idem A, vers l'instance de l'organisation |
| **C. Assistant en ligne + instance mutualisée** (instance Grist de l'État, opérée par la DINUM, Ariane à partir du 1er janvier 2027, ou toute instance hébergée par un tiers) | Espace Grist en ligne, ou directement dans l'instance si elle accepte des documents de test | Idem B, après vérification de ce que l'instance accepte (ci-dessous) | Idem A ; si l'API n'est pas ouverte, import par l'interface |
| **D. Assistant local** (modèle installé dans l'organisation : Open WebUI, Ollama, LibreChat…) + Grist de l'organisation | Directement dans l'instance, dans un document de test | Simple copie du document de test vers un document propre | Selon les règles de l'organisation : l'assistant local peut accompagner l'import et lire les rapports, voire les fichiers si c'est autorisé |
| **E. Assistant sans exécution de code ni connecteur** (simple discussion) | L'utilisateur crée les tables à la main, guidé table par table, ou lance `creer_base_grist.py` | Idem B ou C | L'utilisateur lance les lanceurs ; il rapporte les messages affichés (sans noms) |

Si l'utilisateur ne sait pas : parcours A pour une personne seule ou une petite équipe sans service informatique ; parcours B dans une organisation qui a, ou aura, son propre Grist, en vérifiant au moment de la phase 2.

## Ce qu'il faut vérifier sur l'instance cible (phase 2)
À demander au service informatique ou à l'administrateur de l'instance (questions prêtes dans `fiche-service-informatique.md`) :
1. **Version** : l'instance accepte-t-elle un document fait dans le cloud ? (sinon « version de schéma trop récente »).
2. **Widgets personnalisés** (Widget Creator) : autorisés ? Sans eux, les pages à widget restent vides ; prévoir des pages en tableaux et fiches.
3. **Clé d'API personnelle** : possible ? Sinon import par l'interface.
4. **Comptes et droits** : qui crée les comptes, qui règle les règles d'accès.

## Choix de l'import des données réelles (phase 3)
| Situation | Chemin |
|---|---|
| Pas de clé d'API, ou pas d'accord du service informatique, ou « je ne sais pas » | **Interface de Grist** (défaut) : Ajouter nouveau > Importer depuis un fichier, table existante |
| Clé d'API et accord | `scripts/importer_grist.py` : simulation, contrôles, écriture, contrôle des comptes |
| Connecteur branché sur l'instance cible et données autorisées pour cet assistant | L'assistant importe, avec les mêmes contrôles |
| Les données viennent d'une **ancienne base de structure différente** (refonte), et la personne importe elle-même | **Outil local de conversion + guide pas à pas** (`reprise-ancienne-base.md`) : un fichier HTML hors ligne produit les CSV dans l'ordre d'import ; import par l'interface |

L'import par l'interface n'est pas un pis-aller : il convient très bien aux imports ponctuels. Le script se justifie pour les gros volumes, les imports répétés ou les nombreuses références à résoudre.
