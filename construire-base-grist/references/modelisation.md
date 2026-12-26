# Modéliser la base : du besoin aux tables

> Une base proche existe peut-être déjà : subventions, aides, relation avec les communes, achats et stock, contrôles, ateliers, conventions, prêts, véhicules, planning (`bases-types.md`). L'adapter est plus sûr que partir de zéro.

## Les cinq rôles de table
| Rôle | Ce que c'est | Exemples | Particularités |
|---|---|---|---|
| **référentiel** | listes fermées qui ont leurs propres informations | familles d'équipements (avec périodicité), prestataires, types de dossiers | peu de lignes, créées en premier, sans page dédiée au besoin |
| **objet** | ce qu'on suit dans la durée | sites, équipements, contrats, dossiers | une colonne « clé » lisible (nom, repère, numéro) |
| **événement** | ce qui arrive aux objets, daté | contrôles, visites, demandes, paiements | références vers les objets, date, résultat, pièce jointe |
| **suivi** | une ligne par objet × catégorie, entièrement calculée | échéancier par site et par famille | formules : dernier événement, prochaine échéance, statut, jours de retard |
| **alerte** | ce qui reste à traiter | anomalies, réserves, relances | gravité, statut (ouverte → levée), lien vers l'événement d'origine |

Une base de suivi typique : 2 ou 3 référentiels, 1 ou 2 objets, 1 événement, 1 suivi, 1 alerte. Exemple complet : `assets/exemples/schema-exemple.json`.

## Conventions
- Identifiants de tables : majuscule au début, sans accent ni espace (`Controles`, `Suivi`) ; identifiants de colonnes : lettres, chiffres, `_` (`Date_visite`). Les libellés, eux, sont en clair et accentués.
- Une colonne « clé » par table (celle qui s'affiche dans les références).
- Une donnée n'est saisie qu'à un seul endroit : ailleurs, on y fait référence.
- Les statuts sont **calculés** (formule) et colorés (colonne `Choice` avec styles), jamais saisis à la main quand ils découlent de dates.
- Une échéance « imposée » (réglementaire, contractuelle) saisie à la main remplace l'échéance calculée quand elle existe.
- Valeurs métier encore incertaines (périodicités, taux de pénalité) : colonne de valeur + case « validée », et le dire.

## Transformer les habitudes du tableur
| Dans les tableurs | Dans la base |
|---|---|
| un fichier par année, par site, par prestataire | une table, avec une colonne Année / Site / Prestataire |
| une colonne par année ou par passage (« Contrôle 2024 », « Contrôle 2025 ») | une table d'événements, une ligne par passage |
| la même adresse recopiée dans plusieurs fichiers | une table Sites, des références |
| des cellules colorées à la main | un statut calculé, coloré automatiquement |
| des commentaires libres qui contiennent des dates ou des statuts | des colonnes Date et Statut, le commentaire reste libre |
| des cellules fusionnées, des titres au milieu des données | une ligne = un enregistrement, les titres disparaissent |
| des onglets récapitulatifs recopiés | des tableaux de synthèse ou un tableau de bord calculé |

`scripts/analyser_tableurs.py` détecte automatiquement les trois premières situations.

## Transformer des documents (fiches, formulaires, mails, dossiers)
| Dans les documents | Dans la base |
|---|---|
| un type de document (fiche d'intervention, demande) | une table, souvent d'événements, avec une colonne pièce jointe pour le document lui-même |
| les rubriques « Libellé : … » | des colonnes |
| des cases à cocher | une liste de choix (plusieurs cases) ou une case oui / non (une seule) |
| un tableau interne à lignes répétées (équipements, constats) | une table liée, une ligne par élément, avec une référence vers le document |
| « Site », « Agent », « Prestataire » écrits en clair | des références vers les tables Sites, Personnes, Prestataires |
| un dossier par site, par année | des colonnes Site, Année ; les fichiers en pièces jointes |
| signature, visa | une case « validé » et la date, ou le nom du valideur |

`scripts/analyser_documents.py` fait ces rapprochements sur des modèles Word, des PDF, des mails et des arborescences.

## Formules Grist utiles (Python)
```python
# dernier événement d'un objet pour une catégorie
max([c.Date_visite for c in Controles.lookupRecords(Site=$Site, Famille=$Famille) if c.Date_visite], default=None)
# prochaine échéance
DATEADD($Dernier_controle, months=$Famille.Periodicite_mois) if $Dernier_controle and $Famille.Periodicite_mois else None
# statut
reste = ($Echeance - TODAY()).days
"En retard" if reste < 0 else ("Échéance sous 60 jours" if reste <= 60 else "À jour")
# compteur sur un objet
len([s for s in Suivi.lookupRecords(Site=$id) if s.Statut == "En retard"])
# pièce jointe présente ?
"Reçu" if len($Rapport) > 0 else "Manquant"
```
Une formule qui lit une table créée plus tard s'ajoute en second passage : `scripts/valider_schema.py --plan` les sépare (`colonnes_second_passage`).

## Pages
- Une page par table (consultation, corrections), plus les pages métier : retards ou échéances dépassées, tableau de bord, carte, saisie, fiche de préparation, outil intégré.
- **Un seul affichage par page** : si une sélection est nécessaire, elle est intégrée au widget (liste déroulante) plutôt que dans un tableau lié.
- **Ordre du menu** : une page d'entrée « Guichet » en tête (ou juste après l'accueil) quand la base a plus de six pages ; les pages métier du quotidien au premier niveau ; tables complètes, référentiels, imports et historique rangés en sous-pages de « Pour aller plus loin » (`guichet.md`).
- **Une page de suivi** dès qu'une table a un statut et deux dates (arrivée, fin) : modèle `suivi.html` (`widgets.md`), juste après le guichet, le tableau complet rangé dessous. Prévoir au schéma : date d'arrivée, date limite, statut à trois valeurs, texte de la suite donnée, date de fin.
- **Une clé métier par table saisie** : les colonnes qui, ensemble, désignent la même chose (site + repère, site + date…). Grist n'impose pas l'unicité : ce sont les widgets et les imports qui la font respecter, en comparant une forme simplifiée (sans accents, majuscules, espaces ni ponctuation).

## Avant de valider le modèle
Relire chaque colonne de texte : désigne-t-elle une ligne d'une autre table, ou de la même ? Alors c'est une Référence. Prévoir pour chaque lien ce qui arrive si la ligne visée est supprimée ou ne sert plus : `clarte-et-liens.md`, C.
