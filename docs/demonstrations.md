# Démonstrations : tout ce qu'on peut faire avec Grist, à essayer soi-même

[Accueil](../README.md) · [Découvrir](decouvrir.md) · [Construire sa base](construire.md) · [Exemples](exemples.md) · **Onze bases à ouvrir** · [Technique](technique.md)

Onze bases complètes, pensées pour des collectivités. Communes, organismes, personnes et montants sont **inventés**. Chaque base s'essaie dans le navigateur, se télécharge et se manipule sans risque ; son code complet est fourni pour la reproduire ou en faire la vôtre.

![Six des onze bases : aides aux étudiants et professionnels de santé, subventions, relation avec les communes, achats-stock-budget, bâtiments, planning d'équipe](images/bases-pretes.png)

## Essayer en cinq minutes
**[Les ouvrir dans le navigateur](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/)** : un clic, ni compte, ni installation, rien n'est enregistré. Suivre la colonne « Essayer ».

Pour les garder : télécharger le fichier `.grist`, puis dans Grist (gratuit sur [docs.getgrist.com](https://docs.getgrist.com), ou l'instance de votre organisation) **Ajouter > Importer un document**.

[Chaque base a sa page](../bases/README.md) : la refaire pas à pas, l'adapter, ou lire son code.

| Base | Essayer | Fichiers |
|---|---|---|
| **Budget d'une collectivité : suivi, DM et BP**<br>Chaque direction suit ses crédits et propose ses ajustements, les finances arbitrent, les synthèses pour les élus et les rapports se mettent à jour seuls. | • « Budget · directions » : choisir une direction, puis « Points d'attention » et « Tendances »<br>• Ajouter un besoin sur une ligne, puis le retrouver dans « Consolidation · finances »<br>• « Synthèses et rapports » : la feuille des élus, puis un rapport en Word | [**Essayer en ligne**](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=budget-collectivite)<br>[Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/budget-collectivite.grist)<br>[Tout pour la refaire](../bases/budget-collectivite/README.md) |
| **Aides aux étudiants et professionnels de santé**<br>Bourses, aides à l’installation, forfaits kilométriques et projets santé : de la demande au dernier versement, avec l’engagement de service et les enveloppes. | • Guichet, « Voir une personne » : la fiche à 360° avec ses aides, ses versements et ses contacts<br>• Guichet, « Faire les versements » : les échéances en retard remontent toutes seules<br>• « Nouvelle demande de bourse » : la même demande deux fois de suite est refusée | [**Essayer en ligne**](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=sante-etudiants-professionnels)<br>[Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/sante-etudiants-professionnels.grist)<br>[Tout pour la refaire](../bases/sante-etudiants-professionnels/README.md) |
| **Subventions, de la demande au bilan**<br>Demandes, instruction, commission, versements et bilans, avec les enveloppes. Sept pages, aucun tableau à déchiffrer. | • « Suivre les dossiers » : cliquer « Dossier complet », il part en commission tout seul<br>• « Commission » : « Noter la décision », l'enveloppe se vide et le versement à faire apparaît<br>• « Organismes » : ouvrir un nom, toutes ses aides sont là<br>• « Rendre compte », onglet « Cartes » : montants par commune ou intercommunalité | [**Essayer en ligne**](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=subventions)<br>[Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/subventions.grist)<br>[Tout pour la refaire](../bases/subventions/README.md) |
| **Relation avec les communes et partenaires**<br>Un CRM de collectivité : fiche à 360°, contacts, visites, demandes avec délai de réponse, projets par étape et relances. | • « Voir une organisation », puis cliquer sur un contact : les fiches s’enchaînent<br>• Le chiffre « sans échange depuis 6 mois »<br>• Tableau de bord des projets : le montant par étape | [**Essayer en ligne**](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=relation-communes)<br>[Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/relation-communes.grist)<br>[Tout pour la refaire](../bases/relation-communes/README.md) |
| **Achats, stock et budget**<br>Une petite gestion intégrée : la commande validée engage le budget, la réception remplit le stock, la facture est rapprochée de la commande. | • « Demander un achat », puis « Valider et réceptionner » : le budget et le stock bougent<br>• « Voir un article » : stock réel, commandes et sorties<br>• « Contrôler et payer les factures » : l’écart avec la commande est signalé | [**Essayer en ligne**](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=achats-stock-budget)<br>[Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/achats-stock-budget.grist)<br>[Tout pour la refaire](../bases/achats-stock-budget/README.md) |
| **Bâtiments : maintenance et sécurité**<br>La démo la plus complète : guichet, tableau de bord, cartes, fiche de commission, lecture de rapports PDF et saisie de terrain. | • « Importer un fichier Excel » au guichet, avec un tableur inventé<br>• Page « Lire un rapport PDF » : un rapport fictif est déjà joint<br>• Page « Carte des sites » : couleur selon l’état des contrôles | [**Essayer en ligne**](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=batiments-maintenance)<br>[Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/batiments-maintenance.grist)<br>[Tout pour la refaire](../bases/batiments-maintenance/README.md) |
| **Ateliers et permanences**<br>Séances, inscriptions, présences, salles à réserver et personnes prioritaires, avec statistiques, cartes et PDF pour les élus. | • « Noter les présences » : la séance passée non pointée apparaît<br>• Page « Statistiques et cartes » : zones blanches, bassin d’origine, puis PDF A4 paysage<br>• Page « Carte des séances » : filtres de dates, d’intervenant et de thème | [**Essayer en ligne**](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=ateliers-permanences)<br>[Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/ateliers-permanences.grist)<br>[Tout pour la refaire](../bases/ateliers-permanences/README.md) |
| **Planning d’équipe**<br>Le tableau Excel où chacun colorie ses jours, remplacé : présents par équipe, effectif minimum, soldes, saisie en trois temps. | • Onglet « Poser des jours » : trois temps, solde annoncé avant d’enregistrer<br>• La grille : effectif présent en rouge sous le minimum<br>• Tableau de bord : taux d’absence et jours en tension | [**Essayer en ligne**](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=planning-equipe)<br>[Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/planning-equipe.grist)<br>[Tout pour la refaire](../bases/planning-equipe/README.md) |
| **Conventions et contrats**<br>Ne plus découvrir une tacite reconduction trop tard : préavis calculés, alertes et rendez-vous. | • Le chiffre « préavis à décider »<br>• « Voir un partenaire », puis cliquer sur une convention<br>• Tableau de bord : les échéances à venir | [**Essayer en ligne**](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=conventions-contrats)<br>[Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/conventions-contrats.grist)<br>[Tout pour la refaire](../bases/conventions-contrats/README.md) |
| **Prêt de matériel**<br>Barnums, tables, sonorisation : réservations, sorties, retours en retard et disponibilité réelle. | • « Enregistrer un prêt » de 50 tables alors qu’il y en a 40 : l’alerte s’affiche<br>• « Sortir et rendre » : les retards en premier | [**Essayer en ligne**](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=pret-materiel)<br>[Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/pret-materiel.grist)<br>[Tout pour la refaire](../bases/pret-materiel/README.md) |
| **Parc de véhicules**<br>Contrôles techniques, entretiens, coûts et problèmes signalés par les conducteurs. | • « Signaler un problème », puis « Régler les problèmes »<br>• « Voir un véhicule » : prochain contrôle technique calculé | [**Essayer en ligne**](https://sandrineanne.github.io/Construire-base-Grist-avec-un-LLM/essayer/?base=parc-vehicules)<br>[Télécharger la base](https://raw.githubusercontent.com/SandrineAnne/construire-base-grist-avec-un-llm/main/construire-base-grist/assets/bases-types/parc-vehicules.grist)<br>[Tout pour la refaire](../bases/parc-vehicules/README.md) |

Les dates sont calculées le jour de la fabrication : avec le temps, la démonstration affiche de plus en plus de retards. La refabriquer (voir plus bas) les remet au jour.

## Le budget d'une collectivité, de bout en bout
Le logiciel financier sait tout, mais seules les finances l'ouvrent. Ici, un directeur choisit sa direction et lit en une phrase où en est son budget : ce qui est voté, engagé, payé, et vers quoi l'année se dirige.

![Écran d'une direction fictive : 37,6 M€ de budget, 68 % engagés, 35 % payés à la moitié de l'année, une ligne en tension, et trois actions proposées pour commencer](images/base-budget-directions.png)

**D'où vient le budget, et est-il juste ?** Huit années de réalisé, ce qui a fait bouger le total, et les lignes où le prévu s'écarte de ce qui se dépense vraiment.

![Tendances d'une direction fictive : les dépenses de 2019 à 2026 en barres, les thématiques qui expliquent l'évolution, puis chaque ligne du budget comparée à ses trois dernières années](images/base-budget-tendances.png)

**De la demande au vote.** Une équipe note un besoin, la direction le valide, les finances arbitrent. La feuille pour les élus et les rapports en Word se mettent à jour à chaque étape, pour autant de décisions modificatives qu'il y en a dans l'année.

![Synthèse pour les élus d'une décision modificative fictive : 800 k€ de dépenses en plus, le passage du budget primitif au budget après décision, les mouvements par commission](images/base-budget-synthese.png)

**[Le cas complet : modèle, code source, et la skill pour la refaire avec vos chiffres →](cas-budget.md)**

## Un vrai CRM, un vrai petit ERP
### Relation avec les communes et partenaires (CRM)
Une fiche par organisation avec **tout ce qui s'y rattache** : contacts, demandes, projets, échanges. Chaque nom ouvre sa propre fiche. Les délais de réponse se calculent selon le thème, les relances remontent seules, une commune sans échange depuis six mois est signalée, les projets avancent par étape avec leur montant.

![Fiche d'une commune fictive : ses demandes, dont une en retard, ses projets, ses échanges et ses contacts, avec le bouton de l'action utile dans chaque rubrique](images/base-crm-fiche.png)

### Achats, stock et budget (ERP)
Une seule chaîne : **demande → validation → budget engagé → réception → stock → facture rapprochée**. Rien n'est saisi deux fois. Valider une commande diminue le disponible, la recevoir augmente le stock, une facture différente de sa commande est signalée.

![Fiche d'une ligne de budget fictive : voté 1 800 €, engagé 1 680 €, disponible 120 €, situation « Presque épuisé », et les commandes qui la composent](images/base-erp-budget.png)

### Aides aux étudiants et professionnels de santé
Bourses, aides à l'installation, forfaits kilométriques, projets : de la demande au dernier versement, avec l'engagement de service et l'enveloppe de chaque dispositif.

![Fiche d'une étudiante fictive : université, filière, total accordé, reste à verser, engagement de service, aides, versements et contacts](images/base-sante-fiche.png)

### Subventions
Demande, instruction, commission, décision, acomptes, bilan à réclamer. La situation du dossier se calcule seule ; les montants se lisent par commune, canton ou intercommunalité.

La première base refaite selon la règle « [des écrans, pas des tableaux](ecrans.md) ».

![« Suivre les dossiers » : six dossiers attendent un geste ; le chemin d'une demande en sept stations, un point par dossier](images/base-subventions-dossiers.png)

![Carte des dossiers de subvention par intercommunalité d'un territoire fictif, avec le classement](images/base-subventions-carte.png)

### Ce qu'il ne faut pas lui demander
Dit avant de commencer, pour éviter les déceptions :
- **pas de comptabilité, de paie ni de facture à valeur légale**, pas de signature électronique ni de télétransmission. La base prépare et suit ; le logiciel financier reste le logiciel financier ;
- **un statut n'est pas un visa** : qui peut le changer se règle par les droits d'accès de Grist, à poser et à tester ;
- **les courriels automatiques** demandent un outil à côté ou les automatisations de Grist, selon la version ;
- **le volume** : à l'aise jusqu'à quelques dizaines de milliers de lignes par base ; la formule gratuite de Grist en ligne s'arrête à 5 000 ;
- **les données sensibles** passent d'abord par le délégué à la protection des données.

## Toutes les possibilités, et où les voir
| Possibilité | Où la voir | Où cliquer |
|---|---|---|
| **Entrer** | | |
| Une seule page d'entrée, dans les mots du métier | toutes sauf le planning | « Guichet unique » |
| Accueil du nouvel arrivant, lexique, visite guidée | idem | « Nouveau dans l'équipe ? », « ? Prise en main » |
| Aide qui répond avec les mots de l'agent, sans IA ni connexion | idem | « Une question ? » |
| Recherche dans toutes les fiches à la fois | `relation-communes` | le champ sous le titre |
| Chiffres du jour qui mènent à l'action | toutes sauf le planning | les nombres en haut du guichet |
| **Consulter** | | |
| Fiche à 360°, d'un nom à l'autre | `relation-communes`, `sante-…` | « Voir une organisation », puis un contact |
| Fiche de préparation en une page | `batiments-maintenance` | « Préparer une commission de sécurité » |
| Imprimer ou enregistrer une fiche | toutes sauf le planning | « Imprimer » sur une fiche |
| **Saisir** | | |
| Court formulaire, valeurs proposées, nombres « 1 234,50 € » | `achats-stock-budget` | « Demander un achat » |
| Doublon refusé, même écrit autrement ou à deux en même temps | `sante-…` | la même bourse deux fois |
| Faire avancer un dossier, date posée toute seule | `subventions`, `sante-…` | « Suivre les dossiers », « Faire les versements » |
| Poser ses congés en trois temps, solde annoncé | `planning-equipe` | « Poser des jours » |
| Saisie de terrain, pièces jointes | `batiments-maintenance` | « Saisie de terrain » |
| **Calculer, alerter** | | |
| Fin d'année probable, dépassement annoncé avant décembre | `budget-collectivite` | « Points d'attention » |
| Situation, échéance et retard calculés, en couleur | toutes | colonnes « Situation », « Alerte » |
| Enveloppe suivie, dépassement signalé | `subventions`, `sante-…`, `achats-…` | « Commission », « Dispositifs et enveloppes », « Budget » |
| Stock et disponibilité réelle | `achats-stock-budget`, `pret-materiel` | « Stock », « Matériel » |
| Préavis avant tacite reconduction | `conventions-contrats` | « Décider des échéances » |
| Effectif minimum, en rouge | `planning-equipe` | la grille |
| **Piloter** | | |
| Prévu face au réalisé des trois dernières années | `budget-collectivite` | « Tendances » |
| Feuille pour les élus et rapport en Word, toujours à jour | `budget-collectivite` | « Synthèses et rapports » |
| Tableau de bord qui lit seul la structure de la table | neuf bases | « Tableau de bord », onglet « Réglages » |
| Cartes par commune, canton, intercommunalité | `subventions` | onglet « Cartes » |
| Zones blanches, bassin d'origine, PDF A4 pour les élus | `ateliers-permanences` | « Statistiques et cartes » |
| Carte de lieux, noms lisibles, couleur selon l'état | `batiments-maintenance` | « Carte des sites » |
| Carte filtrée par dates, thème, intervenant | `ateliers-permanences` | « Carte des séances » |
| Contrôles qui se refont seuls, gestes d'entretien, exemples effacés d'un clic | `subventions` | « Entretenir la base » |
| **Reprendre l'existant** | | |
| Importer un fichier Excel tel qu'il est | toutes sauf le planning | « Importer un fichier Excel » |
| Importer un dossier entier de tableurs | idem | « Importer un dossier entier » |
| Lire un rapport PDF et en tirer les anomalies | `batiments-maintenance` | « Lire un rapport PDF » (rapport fictif joint) |
| Préparer toutes les tables d'un coup, sans rien installer | hors de Grist | [`preparer-import-grist.html`](../construire-base-grist/assets/outils-navigateur/) |
| Nettoyer, alléger, découper, comparer des tableurs | hors de Grist | [`atelier-excel.html`](../construire-base-grist/assets/outils-navigateur/) |
| Compléter une table déjà remplie | hors de Grist | [`comparateur-grist-excel.html`](../construire-base-grist/assets/outils-navigateur/) |
| **Faire vivre** | | |
| Refondre une base existante sans perdre une fonction | méthode | [`refonte-base-existante.md`](../construire-base-grist/references/refonte-base-existante.md) |
| Reporter une évolution sans perdre une ligne | méthode et outil | [`maintenance-base-en-service.md`](../construire-base-grist/references/maintenance-base-en-service.md) |
| Fiche d'une page pour les utilisateurs | toutes | `fiche_utilisateur.py` |

![Carte de sites fictifs : la couleur dit si un contrôle est en retard, un rapport manquant, ou si tout est à jour](images/base-batiments-carte.png)

**La fiche remise aux agents** sort du même fichier que la base : ce qui arrive et où cliquer, ce que disent les couleurs, trois réflexes, qui appeler. Une page A4, modifiable dans le navigateur.

![Fiche d'une page pour les utilisateurs de la base santé](images/fiche-utilisateur.png)

## Le code complet
Chaque base tient dans un seul fichier `.json` lisible : tables, formules, couleurs, guichet, tableaux de bord, menu et données fictives. Un script le transforme en base.

```bash
cd construire-base-grist/scripts
python3 fabriquer_base.py ../assets/bases-types/subventions.json --controle          # vérifie le fichier, sans rien envoyer

export GRIST_API_KEY=…        # Windows : set GRIST_API_KEY=…      Grist > Profil > Clé d'API ; ne la donner à personne
python3 fabriquer_base.py ../assets/bases-types/subventions.json --serveur https://docs.getgrist.com --espace 12345
```

Pour en faire votre base : copier le `.json`, changer les tables et les mots, contrôler, fabriquer. Ou plus simplement, avec la skill, dire à l'assistant : *« Pars de la base subventions et adapte-la aux aides à la vie associative de ma commune. »*

Le format du fichier, sur un exemple de vingt lignes : [Technique](technique.md#une-base-dans-un-fichier). Mode d'emploi détaillé : [`references/bases-types.md`](../construire-base-grist/references/bases-types.md).
