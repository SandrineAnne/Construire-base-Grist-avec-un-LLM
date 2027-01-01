# Démonstrations : tout ce qu'on peut faire avec Grist, à essayer soi-même

[Accueil](../README.md) · [Découvrir](decouvrir.md) · [Construire sa base](construire.md) · [Qui tient la base](gerer.md) · [Exemples](exemples.md) · **Onze bases à ouvrir** · [Technique](technique.md)

Onze bases complètes, pensées pour des collectivités. Communes, organismes, personnes et montants sont **inventés**. Chaque base s'essaie dans le navigateur, se télécharge et se manipule sans risque ; son code complet est fourni pour la reproduire ou en faire la vôtre.

![Six des onze bases : aides aux étudiants et professionnels de santé, subventions, prêt de salles, conventions et contrats, bâtiments, planning d'équipe](images/bases-pretes.png)

## Essayer en cinq minutes
**[Les ouvrir dans le navigateur](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/)** : un clic, ni compte, ni installation, rien n'est enregistré. Suivre la colonne « Essayer ».

Pour les garder : télécharger le fichier `.grist`, puis dans Grist (gratuit sur [docs.getgrist.com](https://docs.getgrist.com), ou l'instance de votre organisation) **Ajouter > Importer un document**.

[Chaque base a sa page](../bases/README.md) : la refaire pas à pas, l'adapter, ou lire son code.

| Base | Essayer | Fichiers |
|---|---|---|
| **Budget d'une collectivité : suivi, DM et BP**<br>Chaque direction suit son budget et propose ses ajustements ; les finances arbitrent ; les synthèses pour les élus et les rapports se mettent à jour seuls. Département inventé. | • « Suivre le budget » : choisir une direction, puis « Points d’attention » et « Tendances »<br>• Ajouter un besoin sur une ligne, puis le retrouver dans « Arbitrer »<br>• « Calendrier des votes » : fermer les propositions de la DM n° 2<br>• « Synthèses, rapports » : la feuille pour les élus de la DM n° 2, puis un rapport en Word | [**Essayer en ligne**](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=budget-collectivite)<br>[Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/budget-collectivite.grist)<br>[Tout pour la refaire](../bases/budget-collectivite/README.md) |
| **Aides aux étudiants et professionnels de santé**<br>Que les futurs soignants restent : décider vite, verser à temps, et ne perdre personne de vue entre la fac et l’installation. | • « Instruire les aides » : cliquer « Accorder », la page dit ce qu’il resterait avant de confirmer<br>• « Versements » : prévoir douze mensualités en deux clics<br>• « Accompagner » : ouvrir une personne, ses aides et ses appels sont là | [**Essayer en ligne**](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=sante-etudiants-professionnels)<br>[Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/sante-etudiants-professionnels.grist)<br>[Tout pour la refaire](../bases/sante-etudiants-professionnels/README.md) |
| **Subventions sportives, du dépôt au vote**<br>Import des dossiers déposés en ligne, calcul et contrôle, rapport, annexe, délibération et convention dans Word, séance, cartes, statistiques et évaluation. Onze pages, aucun tableau à déchiffrer. | • « Guichet », onglet « Importer » : « Essayer avec un export inventé », six dossiers arrivent avec leurs points à vérifier<br>• « Guichet », onglet « Rapports » : télécharger le rapport, l’annexe et la délibération dans Word<br>• « Séance » : passer en plein écran, avancer avec les flèches<br>• « Cartes » : changer d’indicateur, puis cliquer un canton<br>• « Évaluation » : ce que les données disent, et ce qu’elles ne disent pas encore | [**Essayer en ligne**](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=subventions)<br>[Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/subventions.grist)<br>[Tout pour la refaire](../bases/subventions/README.md) |
| **Prêt de salles**<br>Répondre au téléphone sans raccrocher, ne rien oublier avant de donner la clé, et savoir ce que chaque salle rapporte et coûte. | • « Réserver » : cliquer sur un week-end libre, l’option s’ouvre déjà remplie<br>• Réserver la même salle le même jour : la page dit laquelle est libre à la place<br>• « Dossiers en cours » : cliquer « Assurance reçue », la barre se remplit<br>• « Remettre les clés » : « Rendue, avec un souci », puis « C’est réglé » | [**Essayer en ligne**](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=pret-salles)<br>[Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/pret-salles.grist)<br>[Tout pour la refaire](../bases/pret-salles/README.md) |
| **Bâtiments : maintenance et sécurité**<br>Savoir ce qui arrive à échéance, réparer ce qui cloche, et partir sur un site en sachant tout de lui. | • « Ce qui arrive » : noter un contrôle en retard, la prochaine échéance se calcule<br>• « Connaître un site » : ses équipements, ses échéances, ses anomalies, en une fiche<br>• « Visite de sécurité » : la fiche d’un site en une page, à emporter<br>• « Lire un rapport PDF » : un rapport inventé est déjà joint<br>• Au guichet, « Importer un fichier Excel », avec un tableur inventé | [**Essayer en ligne**](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=batiments-maintenance)<br>[Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/batiments-maintenance.grist)<br>[Tout pour la refaire](../bases/batiments-maintenance/README.md) |
| **Ateliers et permanences**<br>Remplir les séances, aller vers ceux qui ne viennent jamais, et montrer aux élus où il reste des zones blanches. | • « Inscrire » : une personne en attente, la bonne séance est déjà proposée<br>• « Faire l’appel » : « Tous présents », puis corriger un absent<br>• « Rendre compte » : zones blanches et bassin d’origine, puis le PDF A4 paysage<br>• « Carte des séances » : filtrer par dates, intervenant et thème | [**Essayer en ligne**](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=ateliers-permanences)<br>[Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/ateliers-permanences.grist)<br>[Tout pour la refaire](../bases/ateliers-permanences/README.md) |
| **Planning d’équipe**<br>Fini le tableau que chacun colorie : on pose ses jours en trois temps, le responsable valide en voyant qui reste. | • « Planning de l’équipe », « Poser des jours » : trois temps, le solde est annoncé avant d’enregistrer<br>• « Valider les absences » : la page dit qui resterait présent<br>• « Agents » : une barre par personne, les congés qui restent | [**Essayer en ligne**](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=planning-equipe)<br>[Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/planning-equipe.grist)<br>[Tout pour la refaire](../bases/planning-equipe/README.md) |
| **Planning en temps annualisé**<br>Piscine, office de tourisme, ATSEM : la semaine à tenir, qui peut remplacer, et les 1 607 heures de chacun, expliquées ligne par ligne. | • « Préparer la semaine » : deux créneaux sont à pourvoir, cliquer sur un remplaçant proposé<br>• « Planning d’un agent » : lire d’où viennent ses heures, puis imprimer<br>• « Organiser l’année » : choisir une semaine type, cliquer sur une semaine, les heures de l’équipe changent<br>• « Reprendre un Excel » : y déposer [un planning inventé](fichiers/planning-excel-invente.xlsx) | [**Essayer en ligne**](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=planning-annualise)<br>[L'ouvrir sur getgrist.com](https://docs.getgrist.com/wGGpffLU7DqT/planning-annualise/m/fork)<br>[Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/planning-annualise.grist)<br>[Tout pour la refaire](../bases/planning-annualise/README.md) |
| **Conventions et contrats**<br>Ne plus découvrir trop tard qu’une convention est repartie toute seule : la fin du préavis, pas la fin du contrat. | • « Renouveler » une convention : la nouvelle période se calcule<br>• « Rendez-vous de suivi » : le comité oublié est en rouge<br>• « Partenaires » : tout ce qui lie à lui, pendant qu’il est au téléphone | [**Essayer en ligne**](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=conventions-contrats)<br>[Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/conventions-contrats.grist)<br>[Tout pour la refaire](../bases/conventions-contrats/README.md) |
| **Prêt de matériel**<br>Barnums, tables, sonorisation : savoir ce qui part, ce qui revient, et ne plus promettre deux fois la même table. | • Réserver 50 tables alors qu’il y en a 40 : la page dit combien il en reste ces jours-là<br>• Cliquer « Rendu, en bon état » : le matériel est de nouveau disponible<br>• « Matériel » : une barre par matériel, dehors, réservé, sur l’étagère | [**Essayer en ligne**](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=pret-materiel)<br>[Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/pret-materiel.grist)<br>[Tout pour la refaire](../bases/pret-materiel/README.md) |
| **Parc de véhicules**<br>Aucun véhicule sur la route sans contrôle technique valable, et des conducteurs qui voient que leurs signalements avancent. | • Au guichet, « Signaler un problème », comme un conducteur<br>• « Suivre le parc » : cliquer « Contrôle technique fait », la prochaine date se calcule<br>• « Problèmes signalés » : le faire avancer jusqu’à « Réglé » | [**Essayer en ligne**](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=parc-vehicules)<br>[Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/parc-vehicules.grist)<br>[Tout pour la refaire](../bases/parc-vehicules/README.md) |

Les dates sont calculées le jour de la fabrication : avec le temps, la démonstration affiche de plus en plus de retards. La refabriquer (voir plus bas) les remet au jour.

## Le budget d'une collectivité, de bout en bout
Le logiciel financier sait tout, mais seules les finances l'ouvrent. Ici, un directeur choisit sa direction et lit en une phrase où en est son budget : ce qui est voté, engagé, payé, et vers quoi l'année se dirige.

![Écran d'une direction fictive : 37,6 M€ de budget, 68 % engagés, 35 % payés à la moitié de l'année, une ligne en tension, et trois actions proposées pour commencer](images/base-budget-directions.png)

**D'où vient le budget, et est-il juste ?** Huit années de réalisé, ce qui a fait bouger le total, et les lignes où le prévu s'écarte de ce qui se dépense vraiment.

![Tendances d'une direction fictive : les dépenses de 2019 à 2026 en barres, les thématiques qui expliquent l'évolution, puis chaque ligne du budget comparée à ses trois dernières années](images/base-budget-tendances.png)

**De la demande au vote.** Une équipe note un besoin, la direction le valide, les finances arbitrent. La feuille pour les élus et les rapports en Word se mettent à jour à chaque étape, pour autant de décisions modificatives qu'il y en a dans l'année. Le « Calendrier des votes » dit laquelle est ouverte, et jusqu'à quand.

![Synthèse pour les élus d'une décision modificative fictive : 800 k€ de dépenses en plus, le passage du budget primitif au budget après décision, les mouvements par commission](images/base-budget-synthese.png)

**[Le cas complet : modèle, code source, et la skill pour la refaire avec vos chiffres →](cas-budget.md)**

## La salle des fêtes, de l'appel à la clé rendue
Le téléphone sonne : « La salle est libre le 13 ? » On regarde les dix week-ends à venir, on clique sur une case libre, l'option est posée. Si la salle est prise, la page dit laquelle est libre à la place. Le prix vient des tarifs votés ; s'il en manque un, elle le dit au lieu d'inventer.

![« Week-end du 2 janvier : 2 salles libres sur 4 » : une ligne par salle, une colonne par week-end, et dans chaque case « Libre », « Option », « Prise » ou « Fermée »](images/base-salles-reserver.png)

Ensuite, trois personnes, trois pages. L'accueil suit **ce qui manque** avant de donner la clé. L'agent technique voit **les clés** à remettre et à reprendre. L'élu voit **ce que chaque salle rapporte**, et la valeur de ce qui est prêté gratuitement.

![« 2 dossiers en retard, 5 à compléter » : une barre par réservation, coupée en autant de parts que de pièces à recevoir](images/base-salles-dossiers.png)

![« 1 clé à récupérer, 2 à remettre cette semaine » : une colonne par salle, un point par clé, et trois boutons, rendue, rendue avec un souci, copier le rappel](images/base-salles-cles.png)

## Des aides, de la demande au dernier versement
### Aides aux étudiants et professionnels de santé
Bourses, aides à l'installation, forfaits kilométriques, projets : de la demande au dernier versement, avec l'engagement de service et l'enveloppe de chaque dispositif. La question du jour : reste-t-il de quoi dire oui ?

![« 9 demandes à décider, 75 300 € » : une barre par enveloppe, ce qui est engagé, ce qui est demandé, et trois enveloppes qui seraient dépassées si tout était accordé](images/base-sante-fiche.png)

### Subventions sportives
Le fichier de la plateforme arrive au guichet. Le montant se calcule d'après le barème, la base signale ce qui cloche, une personne propose. Le rapport, l'annexe, la délibération et la convention sortent en Word, déjà remplis.

![Une demande ouverte au guichet : montant demandé, montant voté l'an dernier, montant calculé, montant proposé, et « Même budget qu'une autre structure. Erreur de copie ? »](images/base-subventions-instruire.png)

![Quatre documents Word d'un département inventé : le rapport, l'annexe, le projet de délibération et une convention](images/base-subventions-word.png)

**[Le cas complet : la méthode, le code source, et comment la refaire avec votre territoire →](cas-subventions.md)**

## Une piscine, une année, 1 607 heures
Des semaines hautes, des semaines basses, et le compte qui doit tomber juste au bout de l'année. Dans un tableur, chaque absence casse trois feuilles. Ici, deux personnes ont chacune leur entrée : l'agent, et celle ou celui qui tient le planning.

**L'agent ouvre sa page, sur un ordinateur ou un téléphone.** Ses prochains jours, ses heures, ses congés encore à poser. Il demande un congé ou signale ses heures en deux gestes, et lit la réponse au même endroit.

![« Agent 8 » : l'année en haut, une barre par semaine à sa vraie hauteur ; les trois prochaines semaines ; trois boutons, demander un congé, signaler des heures faites, faire vérifier un chiffre](images/base-annualise-releve.png)

**Le service voit qui manque, à quelle heure**, et répond aux demandes en un clic. Chaque poste a sa couleur ; sous la grille, l'effectif demi-heure par demi-heure.

![« 2 créneaux à pourvoir » : la semaine d'un centre aquatique comme sur le mur, une ligne par agent, les congés hachurés, et un cadre rouge sur la journée où un repos est trop court](images/base-annualise-semaine.png)

**Qui peut venir sans gêner un repos ?** Un bouton par personne possible. Pour les autres, la raison.

![« Il manque 1 personne », un bouton par remplaçant possible, puis les demandes des agents avec « Accepter » et « Pas possible »](images/base-annualise-remplacer.png)

**L'année tombe-t-elle juste ?** Une balance par personne : à gauche, des heures à placer ; à droite, des heures en trop. Des congés pas encore posés sont dits comme tels : ce ne sont pas des heures supplémentaires.

![Le registre des ressources humaines : une ligne par agent, une balance autour du point d'équilibre, puis les heures, les congés à poser, les dimanches, les jours fériés, les nuits et les repos](images/base-annualise-heures.png)

Les agents portent un numéro ou un prénom, jamais un nom de famille, et une absence n'a jamais de motif. Une fois les droits posés, chacun ne voit que lui, et les horaires de ses collègues si le service le veut bien. Chaque seuil contrôlé donne son texte et la date où il a été relu.

**Et la délibération ?** C'est elle qui autorise le temps annualisé. « Règles du temps » lui donne une place : sa date, son PDF, et sept points, chacun « fixé », « pas encore » ou « sans objet ». En face, ce que la base compte vraiment. L'agent la télécharge depuis sa page.

![« Délibération du 11 décembre 2025 », inventée : deux points à décider sur sept, et un service pour lequel rien n'est encore noté, avec le bouton « Noter la délibération »](images/base-annualise-deliberation.png)

**L'année est déjà dans Excel ?** La page « Reprendre un Excel » lit la grille telle qu'elle est : une feuille par mois, par semaine ou pour l'année, des codes, des heures ou seulement des couleurs. Une question par code, jamais par case. Chaque nom devient un numéro avant d'entrer dans la base, les semaines types se retrouvent seules, et chaque journée est relue après l'écriture. Essayer avec [un planning inventé](fichiers/planning-excel-invente.xlsx).

![« 3 réponses à donner » : la carte du fichier, une ligne par personne et un point par jour ; en corail, ce qui reste à expliquer ; dessous, une question par code, « De quand à quand ? »](images/base-annualise-reprise.png)

**Déjà installée, déjà remplie ?** « Entretenir la base », « Chercher une mise à jour » : elle montre les calculs corrigés et les nouveaux écrans, puis les pose sans toucher à ce qui a été saisi.

## Ne rien laisser passer : conventions, absences, prêts, contrôles, séances
La même règle partout, « [des écrans, pas des tableaux](ecrans.md) », et une image différente à chaque fois, parce que la question n'est pas la même.

![« 4 décisions à prendre, 1 en discussion » : une convention par point, rangée au mois où il faut décider ; sous chaque carte, « Renouveler », « On en discute », « Ne pas renouveler »](images/base-conventions-decider.png)

![« 5 demandes à valider, 2 laisseraient une équipe sous son minimum » : les absents des dix jours à venir, puis chaque demande avec ce qu'il resterait de présents](images/base-planning-valider.png)

![« 2 retours en retard, 5 départs cette semaine » : ce qui part et ce qui revient, jour par jour](images/base-pret-comptoir.png)

![« 6 contrôles en retard, 3 jamais faits, 8 dans les 60 jours » : l'année d'un parc de bâtiments, un point par contrôle à refaire](images/base-batiments-echeances.png)

![« Prochaine séance dans 2 jours » : quatre mois d'ateliers, les séances où il reste des places, celles qui sont complètes](images/base-ateliers-seances.png)

## Ce qu'il ne faut pas lui demander
Dit avant de commencer, pour éviter les déceptions :
- **pas de comptabilité, de paie ni de facture à valeur légale**, pas de signature électronique ni de télétransmission. La base prépare et suit ; le logiciel financier reste le logiciel financier ;
- **un statut n'est pas un visa** : qui peut le changer se règle par les [droits d'accès](gerer.md), à poser et à tester ;
- **les courriels automatiques** demandent un outil à côté ou les automatisations de Grist, selon la version ;
- **le volume** : à l'aise jusqu'à quelques dizaines de milliers de lignes par base ; la formule gratuite de Grist en ligne s'arrête à 5 000 ;
- **les données sensibles** passent d'abord par le délégué à la protection des données.

## Toutes les possibilités, et où les voir
| Possibilité | Où la voir | Où cliquer |
|---|---|---|
| **Entrer** | | |
| Une seule page d'entrée, dans les mots du métier | sept bases, là où des personnes de passage saisissent | « Guichet unique » |
| Une page par personne et par moment, sans aucun tableau au menu | toutes | le menu de gauche |
| Accueil du nouvel arrivant, lexique, visite guidée | idem | « Nouveau dans l'équipe ? », « ? Prise en main » |
| Aide qui répond avec les mots de l'agent, sans IA ni connexion | idem | « Une question ? » |
| Retrouver une fiche en tapant quatre lettres | toutes | le champ sous le titre |
| Où on en est, en une phrase, puis en une image | toutes | le grand titre de chaque page |
| **Consulter** | | |
| Tout sur une personne, et d'un nom à l'autre | `ateliers-permanences`, `sante-…` | au guichet, « Voir un habitant », puis une séance |
| Fiche de préparation en une page | `batiments-maintenance` | « Visite de sécurité » |
| Message de rappel déjà écrit, à coller | `subventions`, `pret-salles` | « Demander des pièces », « Copier le rappel » |
| Imprimer ou enregistrer une fiche | les bases à guichet | « Imprimer » sur une fiche |
| **Saisir** | | |
| Court formulaire, valeurs proposées, nombres « 1 234,50 € » | `sante-…` | « Nouvelle demande » |
| Cliquer sur une case libre, la fiche s'ouvre déjà remplie | `pret-salles` | « Réserver » |
| Doublon refusé, même écrit autrement ou à deux en même temps | `sante-…` | la même bourse deux fois |
| Faire avancer un dossier, date posée toute seule | `sante-…` | « Instruire les aides », « Versements » |
| Importer l'export d'une plateforme, sans courriel, téléphone ni RIB | `subventions` | « Essayer avec un export inventé » |
| Poser ses congés en trois temps, solde annoncé | `planning-equipe` | « Poser des jours » |
| Saisie de terrain, pièces jointes | `batiments-maintenance` | « Relevé sur place » |
| Choisir son département : communes, carte et chiffres officiels arrivent seuls | `subventions` | « Importer », « Données publiques » |
| Préparer la nouvelle année : un classeur prérempli, un prompt, un contrôle au retour | `subventions` | « Importer », « Données publiques » |
| Comparer ce qui est déclaré et ce que dit un autre fichier | `subventions` | « États des fédérations » |
| Faire l'appel d'un geste, puis corriger les absents | `ateliers-permanences` | « Faire l'appel » |
| **Calculer, alerter** | | |
| Fin d'année probable, dépassement annoncé avant décembre | `budget-collectivite` | « Points d'attention » |
| Situation, échéance et retard calculés, en couleur | toutes | les étiquettes de chaque carte |
| Enveloppe suivie, dépassement signalé | `subventions`, `sante-…` | « Guichet », « Instruire les aides » |
| Montant calculé d'après un barème, un taux, des effectifs, avec son explication | `subventions` | une demande, au guichet |
| Quorum, pouvoirs, voix, élus qui ne votent pas | `subventions` | « Séance et suites » |
| Disponibilité aux dates demandées, et ce qui est libre à la place | `pret-salles`, `pret-materiel` | « Réserver », « Sortir et rendre » |
| Prix calculé d'après les tarifs votés | `pret-salles` | « Salles et tarifs » |
| Préavis avant tacite reconduction | `conventions-contrats` | « Décider à temps » |
| Qui resterait présent si on dit oui | `planning-equipe` | « Valider les absences » |
| Qui peut remplacer sans gêner un repos, et pourquoi pas les autres | `planning-annualise` | « Préparer la semaine » |
| Heures de l'année, durées et repos obligatoires, selon le statut | `planning-annualise` | « Suivre les heures », « Règles du temps » |
| Un total expliqué ligne par ligne à la personne concernée | `planning-annualise` | « Planning d'un agent » |
| Une demande envoyée par un agent, acceptée en un clic | `planning-annualise` | « Planning d'un agent », « Préparer la semaine » |
| Chacun ne voit que ses propres lignes | `planning-annualise` | « Gérer la base » |
| Un texte voté, son PDF, et ce qu'il fixe, en face de ce que la base compte | `planning-annualise` | « Règles du temps » |
| Une année écrite dans un tableur, reprise sans la ressaisir et sans un nom | `planning-annualise` | « Reprendre un Excel » |
| Mettre à jour une base déjà remplie, calculs compris | `planning-annualise` | « Entretenir la base » |
| **Piloter** | | |
| Prévu face au réalisé des trois dernières années | `budget-collectivite` | « Tendances » |
| Feuille pour les élus et rapport en Word, toujours à jour | `budget-collectivite` | « Synthèses, rapports » |
| Les plus grosses lignes, expliquées avant la question | `budget-collectivite` | « Préparer la lecture » |
| Tableau de bord qui lit seul la structure de la table | sept bases | « Rendre compte », onglet « Réglages » |
| Cartes par commune, canton, intercommunalité | `subventions` | « Cartes » |
| Rapport, annexe, délibération et convention en Word | `subventions` | « Rapports », onglet « Documents » |
| Présenter en séance, écran après écran | `subventions` | « Séance » |
| Suivre plusieurs années, et qui reçoit plus ou moins qu'avant | `subventions` | « Statistiques », « Toutes » |
| Évaluer une politique : une phrase par objectif, et ce qu'on ne sait pas | `subventions` | « Évaluation » |
| Zones blanches, bassin d'origine, PDF A4 pour les élus | `ateliers-permanences` | « Rendre compte » |
| Carte de lieux, noms lisibles, couleur selon l'état | `batiments-maintenance` | « Carte des sites » |
| Carte filtrée par dates, thème, intervenant | `ateliers-permanences` | « Carte des séances » |
| Contrôles qui se refont seuls, gestes d'entretien, exemples effacés d'un clic | toutes | « Entretenir la base » |
| **Reprendre l'existant** | | |
| Importer un fichier Excel tel qu'il est | les bases à guichet ; `conventions-contrats` | « Importer un fichier », « Reprendre un Excel » |
| Importer un dossier entier de tableurs | idem | « Importer un dossier entier » |
| Lire un rapport PDF et en tirer les anomalies | `batiments-maintenance` | « Lire un rapport PDF » (rapport fictif joint) |
| Préparer toutes les tables d'un coup, sans rien installer | hors de Grist | [`preparer-import-grist.html`](../construire-base-grist/assets/outils-navigateur/) |
| Nettoyer, alléger, découper, comparer des tableurs | hors de Grist | [`atelier-excel.html`](../construire-base-grist/assets/outils-navigateur/) |
| Compléter une table déjà remplie | hors de Grist | [`comparateur-grist-excel.html`](../construire-base-grist/assets/outils-navigateur/) |
| **Faire vivre** | | |
| Refondre une base existante sans perdre une fonction | méthode | [`refonte-base-existante.md`](../construire-base-grist/references/refonte-base-existante.md) |
| Reporter une évolution sans perdre une ligne | méthode et outil | [`maintenance-base-en-service.md`](../construire-base-grist/references/maintenance-base-en-service.md) |
| Fiches pour les utilisateurs, le gestionnaire et l'informatique | toutes | `fiches.py` |
| Accès ouverts et fermés, droits posés en deux clics, jusqu'à la case ; demandes d'évolution | toutes | « Gérer la base » |
| Une information cachée à certains, et l'écran qui le dit | `sante-etudiants-professionnels` | clé `droits`, `cache` |

![Carte de sites fictifs : la couleur dit si un contrôle est en retard, un rapport manquant, ou si tout est à jour](images/base-batiments-carte.png)

**La fiche remise aux agents** sort du même fichier que la base : ce qui arrive et où cliquer, ce que disent les couleurs, trois réflexes, qui appeler. Une page A4, modifiable dans le navigateur.

![Fiche d'une page pour les utilisateurs de la base santé](images/fiche-utilisateur.png)

## Le code complet
Chaque base tient dans un fichier `.json` lisible (tables, formules, couleurs, guichet, tableaux de bord, menu, données fictives) et un court réglage par écran, rangé à côté. Un script le transforme en base.

```bash
cd construire-base-grist/scripts
python3 fabriquer_base.py ../assets/bases-types/subventions.json --controle          # vérifie le fichier, sans rien envoyer

export GRIST_API_KEY=…        # Windows : set GRIST_API_KEY=…      Grist > Profil > Clé d'API ; ne la donner à personne
python3 fabriquer_base.py ../assets/bases-types/subventions.json --serveur https://docs.getgrist.com --espace 12345
```

Pour en faire votre base : copier le `.json`, changer les tables et les mots, contrôler, fabriquer. Ou plus simplement, avec la skill, dire à l'assistant : *« Pars de la base subventions et adapte-la aux aides à la vie associative de ma commune. »*

Le format du fichier, sur un exemple de vingt lignes : [Technique](technique.md#une-base-dans-un-fichier). Mode d'emploi détaillé : [`references/bases-types.md`](../construire-base-grist/references/bases-types.md).
