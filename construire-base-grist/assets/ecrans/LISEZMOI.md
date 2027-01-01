# Les écrans d'une base Grist

Un seul moteur, un court réglage par page. La règle et le choix des écrans : `references/ecrans.md`.

```
menu.json          le menu : les pages, leur ordre, l'écran de chacune
ecrans/            un réglage par page, neuf exemples (voir plus bas)
charte.css         les couleurs, une seule fois pour toute la base
moteur.js, .css    lit, cherche, affiche, enregistre, annule. Ne pas y toucher
maj.js             la mise à jour des écrans en un clic
reglages.json      la version, ce que change chacune (une phrase par ligne), et l'adresse où les écrans sont publiés (vide : pas de mise à jour en un clic)
assembler.py       fabrique sortie/<ecran>.html, à lancer d'abord
tester.py          essaie tous les écrans, sans base
exemple/           des données inventées
```

## Faire les écrans d'une base

1. Copier ce dossier dans le projet. Vider `ecrans/` et `menu.json`, garder `entretenir.js` et, dès qu'on est plusieurs, `gerer.js`. Pour ce dernier, y ajouter un dossier `scripts/` avec `poser_droits.py`, `fabriquer_base.py` et `creer_base_grist.py` : la page en tire ses règles.
2. Sortir la structure et les données **inventées** du prototype : `python3 scripts/exporter_donnees_test.py prototype.grist --dossier test`.
3. Écrire un réglage par page, en partant de l'exemple le plus proche (tableau ci-dessous).
4. `python3 assembler.py --types test/types.json`, puis `python3 tester.py --donnees test/donnees.json --types test/types.json --captures vues`.
5. Regarder les images. Corriger. Recommencer.
6. Dans Grist : une page, un widget « Widget Creator », **accès complet au document**, coller le fichier de `sortie/`. Rien d'autre sur la page.

Un écran pèse environ 45 Ko. La limite est de 64 Ko quand il passe par le connecteur d'un assistant ; une page collée à la main, ou livrée dans un `.grist`, peut être bien plus lourde (192 Ko au plus pour une base qui a son habit, et le guichet en pèse 240).

## Les exemples, et l'image de chacun

| Fichier | L'image | À reprendre pour |
|---|---|---|
| `equipements.js` | douze mois d'échéances, une jauge par carte | contrôles, contrats |
| `anomalies.js` | un chemin en étapes, un point par ligne | dossiers, demandes |
| `calendrier.js` | l'année, jour par jour ; un clic ajoute | réunions, permanences |
| `changements.js` | une ligne avec « aujourd'hui », relecture par une autre personne | règles, tarifs |
| `annonces.js` | ce que verra le destinataire, pendant la frappe | messages |
| `equipe.js` | un point par tâche ; un réglage qui dit ce qu'il change | équipe et délais |
| `entretenir.js` | contrôles et gestes d'entretien | **toutes les bases** |
| `gerer.js` | une carte par personne ; les droits posés en un clic ; les demandes d'évolution | **toutes les bases** utilisées à plusieurs |
| `listes.js` | les listes de référence et les fonctions ; `fabriquer_base.py` la remplit d'après les tables | **toutes les bases** qui ont des listes |

## Un réglage

```js
ECRAN({
  nom: 'Anomalies',                                  // comme dans le menu
  pour: '🔒 Réservé à l’équipe',                      // qui voit ces lignes
  role: 'Signaler un problème, le confier, puis confirmer qu’il est réparé.',
  chercher: 'Un mot, un équipement',                 // facultatif
  signe: { table: 'Equipe', colonne: 'Fonction' },   // facultatif : la fonction qui signe
  tables: { Anomalies: 'Description Statut …', Equipe: 'Fonction Ne_sert_plus' },   // tout ce que l'écran lit
  calculees: ['Prochain_controle'],                  // les colonnes de formule
  phrase: o => '3 anomalies ouvertes',               // le grand titre : où on en est
  sous: o => 'Une précision.',                       // facultatif
  haut: o => o.parcours(…),                          // l'image
  sections: [{ … }],
});
```

Une section est une liste de cartes et sa fiche :

| Réglage | Ce qu'il fait |
|---|---|
| `table`, `titre`, `aide`, `vide` | la table, un titre, une phrase, ce qui s'affiche quand il n'y a rien |
| `ajouter`, `nouveau`, `fixes`, `dit` | le bouton, les valeurs proposées, les valeurs imposées, le message |
| `filtres`, `defaut`, `calme` | `[{ nom, si(x, o), cache }]`. `cache` : ouvert seulement depuis l'image. `calme` : la phrase quand le filtre de départ est vide |
| `trier`, `groupe`, `grille`, `texte` | l'ordre, les titres de groupe, les cartes en grille, les mots où chercher |
| `carte(x, o)` | `{ titre, texte, sous, puces: [[mot, couleur]], marge, ton, jauge: { part, ton, dit }, nb }` |
| `champs` | la fiche. `{ c, nom, type, oblig, max, aide, exemple, choix, ref, sansNom, fige }` |
| `verifier(v, x, o, n)` | rend une phrase si quelque chose ne va pas. `x` vide : on ajoute. `n` : ce qui part, à compléter |
| `gestes` | `[{ nom, si, faire(x, o) → actions Grist, dit, copie, signe, plein }]`. `ouvre: (x, o) => [n, { … }]` : ouvre la saisie de la section n, déjà remplie. `sur: x => '…'` : demande un second clic |
| `outils` | `[{ nom, si(o), copie(o), dit }]` : un bouton pour toute la section, par exemple « Copier l'ordre du jour » |
| `garder` | `(x, o)` : ne montrer que certaines lignes de la table |
| `lecture` | `(o)` : vrai, la section se lit sans se modifier ; ni bouton, ni geste, ni fiche |
| `relecture` | `{ par, le, auteur, champs, si, perime }` : une personne écrit, une autre signe. Corriger efface la signature |
| `supprimer` | `true`, ou une fonction |
| `rapide` | un nombre qui se change sur la carte, `{ c, min, max, unite }` |
| `apercu`, `dessus`, `dessous`, `replie` | un aperçu pendant la frappe, ce qui s'affiche autour du formulaire, le formulaire replié |

Types de champ : `long`, `date`, `nombre`, `choix`, `liste` (on tape, elle propose), `case`, `puces`, `refs`, `lien`, `tel`, `couleur`, ou rien pour un texte court.

`sansNom: true` refuse « M. » ou « Mme » suivi d'un nom. C'est une aide, pas une garantie.

L'objet `o` : `B` (les tables lues), `par(table, id)`, `nom(table, id, colonne)`, `dit(date)`, `dans(date)`, `auj()`, `ouvres(n)` (n jours ouvrés, sans les jours fériés), `pl(n, 'jour', 'jours')`, `esc(texte)` **obligatoire pour tout texte de la base écrit en HTML**, `regle(cle, defaut)` (table `Reglages`), `enService(table, id)`, `eur(montant)`, et les images : `rond`, `colonnes`, `parcours`, `barres`, `cases`, `ligne`, `legende`.

Une section sans `champs` n'a pas de fiche : un clic sur un point mène à sa carte, encadrée.

Hors de `o` : `ECRAN.mois` (`suite(de, n)` la liste des mois, `colonnes(M, lignes, date, point)`, `filtres(M, date)`, `nom(m)`), `ECRAN.abc(a, b)` (tri alphabétique, même avec une case vide), `ECRAN.bas(t)` (première lettre en minuscule).

Couleurs des points et des étiquettes : `r` à traiter, `j` bientôt ou à relire, `v` fait, `b` en attente d'un autre, `n` rien à faire.

## Les deux tables de « Entretenir la base »

**Controles_base** : `Cle` (texte), `Controle` (ce qui doit être vrai), `Que_faire` (la page où corriger), `Gravite` (« À corriger » ou « À suivre »), puis quatre formules :

```python
# Constat (tout type) : la liste de ce qui cloche. Une branche par clé.
k = $Cle
if k == "sans_date":
  return [e.Repere for e in Equipements.all if not e.Dernier_controle]
if k == "doublons":
  vus, r = set(), []
  for e in Equipements.all:
    n = (e.Site.id, " ".join((e.Repere or "").lower().split()))
    if n in vus: r.append(e.Repere)
    vus.add(n)
  return r
return []
# Nombre (entier)
len($Constat or [])
# Detail (texte)
"\n".join(str(x) for x in ($Constat or [])[:8]) + ("\n… et %d autres" % (len($Constat) - 8) if len($Constat or []) > 8 else "")
# Etat (choix)
$Gravite if $Nombre else "Tout va bien"
```

**Entretien** : `Geste`, `Pourquoi`, `Comment`, `Tous_les` (jours), `Fonction` et `Suppleant` (références à l'équipe), `Fait_le` (date), puis deux formules :

```python
# Prochaine_fois (date)
$Fait_le + datetime.timedelta(days=$Tous_les) if $Fait_le and $Tous_les else None
# Etat (choix)
if not $Tous_les: return "À la demande"
if not $Fait_le: return "Première fois"
j = ($Prochaine_fois - TODAY()).days
return "En retard" if j < 0 else "Bientôt" if j <= 10 else "À jour"
```

**Effacer les exemples d'un clic** : une colonne `Exemple` (oui ou non) dans chaque table qui porte des lignes inventées, les noms de ces tables dans `reglages.json` (`exemples`, les plus dépendantes d'abord), et un contrôle dont la `Cle` est `exemples`. Le bouton apparaît sur sa carte. Deux clics, et « Annuler » remet tout. **Aucun lien ne casse** : un exemple dont une vraie ligne se sert reste, et l'écran le dit (`o.libres(tables, si)`, à reprendre pour tout effacement groupé).

**Une base décrite dans un `.json`** n'a rien à faire de tout cela à la main : `scripts/fabriquer_base.py` fabrique ces tables, ces formules et cette colonne (`references/bases-types.md`, « Des écrans à la place des tableaux »).

## Les deux tables de « Gérer la base »

**Acces** : `Courriel`, `Profil` (Gestionnaire, Responsable, Contributeur, Lecteur), `Fonction` (référence à l'équipe), `Invite_le` (date), et une formule, `Situation` : `"Sans profil" if not $Profil else "À jour" if $Invite_le else "À inviter"`.
**Evolutions** : `Demande`, `Precision`, `Fonction`, `Demandee_le`, `Etat` (À étudier, Retenue, Faite, Écartée), `Suite`.
Les règles posées par la page viennent de `scripts/poser_droits.py`. Pour une base sans description `.json`, écrire dans `reglages.json` les tables où l'on saisit : `"saisies": ["Anomalies", …]`.

## Ce qu'un écran fait d'une information cachée

Grist retire une colonne cachée, et remplace une cellule cachée par `['C']`. Le moteur en fait un vide, écrit « 🔒 réservé » dans la fiche et prévient en haut de page. Il ne l'envoie jamais à l'enregistrement. `tester.py` l'essaie sur chaque écran.

## Publier, pour la mise à jour en un clic

1. Dans `reglages.json` : augmenter `version`, et dire ce qui change dans `nouveautes`.
2. `python3 assembler.py --types types.json --publier <dossier du site>` écrit `ecrans/` et `versions.json`.
3. Mettre ce dossier en ligne. Le serveur doit permettre la lecture depuis une autre adresse (en-tête `Access-Control-Allow-Origin`). GitHub Pages le fait. GitLab Pages aussi, sauf si l'administrateur l'a coupé. Ailleurs, le vérifier d'abord.
   - **GitHub** : *Settings > Pages*, branche `main`.
   - **GitLab** : ce fichier `.gitlab-ci.yml` à la racine (écrit d'après la documentation, pas encore essayé sur une vraie instance) :
     ```yaml
     pages:
       script: [mkdir -p public, cp -r ecrans public/]
       artifacts: { paths: [public] }
       rules: [{ if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH }]
     ```
4. Écrire cette adresse dans `reglages.json` avant d'assembler. Elle se change aussi dans la page « Entretenir la base ».

La page compare des empreintes (SHA-256). Elles prouvent qu'un fichier est arrivé entier, pas que son auteur est honnête : l'adresse doit être de confiance.

## Ce qu'un écran ne peut pas faire, dans Grist

- Savoir qui est connecté (« Gérer la base » le déduit des lignes que Grist lui laisse voir), retenir quelque chose d'une fois sur l'autre, ouvrir un onglet, aller à une autre page du menu.
- Protéger une donnée : seules les règles d'accès le font.
