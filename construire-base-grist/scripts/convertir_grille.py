# SPDX-License-Identifier: EUPL-1.2
"""Convertit une GRILLE CALENDRIER Excel (personnes en lignes, jours en colonnes) en fichiers CSV
prêts à importer dans une base Grist : une ligne par personne et par jour saisi.

Cas visés : toute grille « personnes × jours » — plannings de présence, d'absences, de permanences,
d'astreintes, de tournées, de réservations… où chaque cellule contient un code éventuellement
suivi d'une précision (« A2 16h »), avec ou sans découpage matin / après-midi.

100 % LOCAL : aucune connexion réseau. Les fichiers produits contiennent des données de personnes
(parfois des absences pour raison de santé) : dossier protégé, suppression après l'import.
Ne transmettez à un assistant IA que les messages affichés (ils ne contiennent aucun nom).

Étapes :
  1. python3 convertir_grille.py planning.xlsx --annee 2026 --diagnostic   (rien n'est écrit)
  2. python3 convertir_grille.py planning.xlsx --annee 2026 --essai 5      (5 premières personnes)
  3. python3 convertir_grille.py planning.xlsx --annee 2026                (conversion complète)

Disposition reconnue automatiquement :
  - une ligne avec les noms de mois (JANVIER, FÉVRIER…), au-dessus du 1er jour de chaque mois ;
  - une ligne avec les numéros de jours (1 à 31) ;
  - facultatif : une ligne « m » / « a » (matin / après-midi) sous les jours ;
  - une colonne des noms (en-tête contenant « nom » ou « agent ») et, facultatif, une colonne
    de regroupement (en-tête contenant « service », « pôle », « équipe »…).
Si la détection échoue, le diagnostic affiche les en-têtes et les options à donner.

Sorties (dossier --sortie, défaut « sortie ») :
  Personnes.csv, Evenements.csv, rapport.txt (sans noms), anomalies.csv (avec noms : local).
Les en-têtes des CSV se règlent pour correspondre aux colonnes de votre base Grist
(--col-personne, --col-groupe, --col-matin…).

Nécessite : Python 3.9+ et openpyxl (pip install openpyxl).
"""
import argparse
import csv
import datetime as dt
import pathlib
import sys
import unicodedata
from collections import Counter

try:
    from openpyxl import load_workbook
except ImportError:
    sys.exit("La bibliothèque openpyxl est absente. Installez-la avec :  python3 -m pip install openpyxl")

MOIS = ["janvier", "fevrier", "mars", "avril", "mai", "juin", "juillet", "aout", "septembre", "octobre",
        "novembre", "decembre"]
MOIS_COURTS = {"janv": 1, "fev": 2, "fevr": 2, "avr": 4, "juil": 7, "sept": 9, "oct": 10, "nov": 11, "dec": 12}
MOTS_NOM = ("nom", "agent", "personne", "salarie", "collaborateur", "intervenant")
MOTS_GROUPE = ("service", "pole", "equipe", "unite", "direction", "secteur", "site", "rattach")


def norm(v):
    s = unicodedata.normalize("NFD", str(v if v is not None else ""))
    return "".join(c for c in s if unicodedata.category(c) != "Mn").strip().lower().rstrip(".")


def txt(v):
    if v is None:
        return ""
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return str(v).strip()


def mois_de(v):
    n = norm(v)
    if n in MOIS:
        return MOIS.index(n) + 1
    return MOIS_COURTS.get(n)


def paques(annee):
    """Date de Pâques (algorithme de Meeus / Jones / Butcher)."""
    a, b, c = annee % 19, annee // 100, annee % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l_ = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l_) // 451
    mois = (h + l_ - 7 * m + 114) // 31
    jour = (h + l_ - 7 * m + 114) % 31 + 1
    return dt.date(annee, mois, jour)


def feries_france(annee):
    """Jours fériés nationaux en métropole (hors Alsace-Moselle : utiliser --fermetures)."""
    p = paques(annee)
    fixes = [(1, 1), (5, 1), (5, 8), (7, 14), (8, 15), (11, 1), (11, 11), (12, 25)]
    return {dt.date(annee, m, j) for m, j in fixes} | {p + dt.timedelta(days=1), p + dt.timedelta(days=39), p + dt.timedelta(days=50)}


def col_num(lettre):
    n = 0
    for ch in lettre.strip().upper():
        n = n * 26 + ord(ch) - 64
    return n


def col_lettre(n):
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def lire_liste(chemin, mots_entete=("code",)):
    """Lit une liste de valeurs : un fichier texte (une par ligne) ou un CSV (colonne dont l'en-tête
    contient l'un des mots donnés, sinon la première colonne). Accepte un export CSV de Grist."""
    brut = pathlib.Path(chemin).read_bytes()
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            texte = brut.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    lignes = [l for l in texte.splitlines() if l.strip()]
    if not lignes:
        return []
    sep = max([";", ",", "\t"], key=lignes[0].count)
    if lignes[0].count(sep) == 0:
        return [l.strip() for l in lignes]
    rows = list(csv.reader(lignes, delimiter=sep))
    entete = [norm(x) for x in rows[0]]
    idx = next((i for i, h in enumerate(entete) if any(m in h for m in mots_entete)), None)
    if idx is None:
        return [r[0].strip() for r in rows if r and r[0].strip()]
    return [r[idx].strip() for r in rows[1:] if len(r) > idx and r[idx].strip()]


def args_():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("classeur", help="fichier .xlsx ou .xlsm (fermé dans Excel)")
    ap.add_argument("--annee", type=int, required=True, help="année du PREMIER nom de mois de la feuille")
    ap.add_argument("--feuille", help="nom de la feuille (défaut : la première)")
    ap.add_argument("--sortie", default="sortie")
    ap.add_argument("--diagnostic", action="store_true", help="affiche la structure lue puis s'arrête (rien n'est écrit)")
    ap.add_argument("--essai", type=int, help="ne convertit que les N premières personnes")
    ap.add_argument("--toutes-annees", action="store_true", help="garde aussi les jours hors de --annee")
    g = ap.add_argument_group("codes et calendrier")
    g.add_argument("--codes", help="liste des codes reconnus (fichier texte ou CSV, ex. export de la table Codes de Grist)")
    g.add_argument("--codes-extra", default="", help="codes supplémentaires, séparés par des virgules")
    g.add_argument("--groupes", help="liste des groupes valides (fichier texte ou CSV, ex. export de la table des pôles)")
    g.add_argument("--fermetures", default="", help="jours non travaillés en plus, AAAA-MM-JJ séparés par des virgules")
    g.add_argument("--sans-feries", action="store_true", help="ne pas ignorer les jours fériés français")
    g.add_argument("--garder-week-ends", action="store_true", help="convertir aussi les samedis et dimanches")
    s = ap.add_argument_group("statut (facultatif : si la base suit l'avancement de chaque événement)")
    s.add_argument("--col-statut", help="ajoute une colonne de statut avec cet en-tête, ex. « Statut »")
    s.add_argument("--statut-passe", help="statut donné aux jours passés et aux autres jours, ex. « Validé »")
    s.add_argument("--statut-futur", help="statut donné aux jours à venir portant un des --codes-a-traiter, ex. « À traiter »")
    s.add_argument("--codes-a-traiter", default="", help="codes des jours à venir qui demandent une suite, séparés par des virgules")
    c = ap.add_argument_group("en-têtes des fichiers produits (pour correspondre à la base Grist)")
    c.add_argument("--col-personne", default="Personne")
    c.add_argument("--col-nom", default="Nom", help="en-tête du nom dans Personnes.csv")
    c.add_argument("--col-groupe", default="Groupe")
    c.add_argument("--col-date", default="Date")
    c.add_argument("--col-matin", default="Matin")
    c.add_argument("--col-apres-midi", default="Après-midi")
    c.add_argument("--col-code", default="Code", help="en-tête du code quand la grille n'a pas de matin / après-midi")
    c.add_argument("--col-precision", default="Précision")
    d = ap.add_argument_group("si la détection automatique échoue")
    d.add_argument("--ligne-mois", type=int)
    d.add_argument("--ligne-jours", type=int)
    d.add_argument("--ligne-ma", type=int, help="ligne des « m / a » (0 = pas de demi-journées)")
    d.add_argument("--colonne-nom")
    d.add_argument("--colonne-groupe")
    d.add_argument("--premiere-ligne", type=int, help="première ligne de personnes")
    return ap.parse_args()


def main():
    a = args_()
    chemin = pathlib.Path(a.classeur)
    if not chemin.exists():
        sys.exit(f"Fichier introuvable : {chemin}\nVérifiez le nom et que vous êtes dans le bon dossier (commande « ls » sur Mac, « dir » sur Windows).")
    try:
        wb = load_workbook(chemin, data_only=True)
    except Exception as e:
        sys.exit(f"Lecture impossible ({e}). Le fichier est-il ouvert dans Excel, protégé par mot de passe, ou au format .xls ? (enregistrez-le en .xlsx)")
    ws = wb[a.feuille] if a.feuille else wb.worksheets[0]

    maxc = 1
    for ligne in ws.iter_rows(min_row=1, max_row=min(ws.max_row, 150), values_only=True):
        for i in range(len(ligne) - 1, -1, -1):
            if txt(ligne[i]):
                maxc = max(maxc, i + 1)
                break
    print(f"Feuille lue : « {ws.title} » ({ws.max_row} lignes, {maxc} colonnes utilisées). Autres feuilles : {', '.join(w.title for w in wb.worksheets if w is not ws) or 'aucune'}")

    fusion = {}
    for rg in ws.merged_cells.ranges:
        v = ws.cell(rg.min_row, rg.min_col).value
        for r in range(rg.min_row, rg.max_row + 1):
            for c in range(rg.min_col, rg.max_col + 1):
                fusion[(r, c)] = v

    def val(r, c):
        return fusion[(r, c)] if (r, c) in fusion else ws.cell(r, c).value

    haut = min(ws.max_row, 80)

    def compter(r, test):
        return sum(1 for c in range(1, maxc + 1) if test(val(r, c)))

    # --- lignes d'en-tête ---
    est_jour = lambda v: isinstance(v, (int, float)) and 1 <= v <= 31 and float(v).is_integer()
    ligne_jours = a.ligne_jours or max(range(1, haut + 1), key=lambda r: compter(r, est_jour))
    if compter(ligne_jours, est_jour) < 7:
        sys.exit("Ligne des numéros de jours (1 à 31) introuvable. Indiquez-la avec --ligne-jours N (numéro de ligne dans Excel).")
    if a.ligne_ma is not None:
        ligne_ma = a.ligne_ma or None
    else:
        cand = [r for r in range(ligne_jours + 1, min(ligne_jours + 5, ws.max_row) + 1) if compter(r, lambda v: norm(v) in ("m", "a", "am", "pm", "matin", "apres-midi", "apres midi")) >= 10]
        ligne_ma = cand[0] if cand else None
    ligne_mois = a.ligne_mois
    if not ligne_mois:
        for r in range(max(1, ligne_jours - 6), ligne_jours + 1):
            if any(mois_de(val(r, c)) for c in range(1, maxc + 1)):
                ligne_mois = r
                break
    if not ligne_mois:
        sys.exit("Ligne des noms de mois (JANVIER, FÉVRIER…) introuvable au-dessus des jours. Indiquez-la avec --ligne-mois N.")

    ligne_ref = ligne_ma or ligne_jours
    col_nom = col_num(a.colonne_nom) if a.colonne_nom else None
    col_grp = col_num(a.colonne_groupe) if a.colonne_groupe else None
    ligne_entete = ligne_ref
    for r in sorted(range(max(1, ligne_ref - 5), ligne_ref + 2), key=lambda x: abs(x - ligne_ref)):
        for c in range(1, maxc + 1):
            n = norm(val(r, c))
            if not n or len(n) > 30:
                continue
            if not col_nom and any(m in n for m in MOTS_NOM):
                col_nom, ligne_entete = c, r
            if not col_grp and any(m in n for m in MOTS_GROUPE):
                col_grp = c
    if not col_nom:
        print("Colonne des noms introuvable. Voici les premières colonnes (A à H) des lignes d'en-tête :")
        for r in range(max(1, ligne_ref - 5), ligne_ref + 1):
            print(f"  ligne {r} : " + " | ".join(txt(val(r, c))[:25] for c in range(1, 9)))
        sys.exit("Relancez en indiquant les colonnes, par exemple : --colonne-nom A --colonne-groupe B")
    premiere = a.premiere_ligne or max(ligne_entete, ligne_ref) + 1

    # --- colonnes de jours ---
    jours = []
    for c in range(1, maxc + 1):
        if ligne_ma:
            h = norm(val(ligne_ma, c))
            h = "m" if h in ("m", "am", "matin") else ("a" if h in ("a", "pm", "apres-midi", "apres midi") else None)
            if not h:
                continue
        else:
            h = "j"
        n = val(ligne_jours, c)
        if not est_jour(n):
            if h == "a" and jours and jours[-1]["a"] is None:
                n = jours[-1]["n"]
            else:
                continue
        n = int(n)
        if h == "j":
            if jours and jours[-1]["n"] == n and (ligne_jours, c) in fusion:
                continue
            jours.append({"n": n, "m": c, "a": None})
        elif h == "m" or not jours or jours[-1]["a"] is not None or jours[-1]["n"] != n:
            jours.append({"n": n, "m": c if h == "m" else None, "a": c if h == "a" else None})
        else:
            jours[-1]["a"] = c
    if not jours:
        sys.exit("Aucune colonne de jour reconnue.")

    # --- dates : premier nom de mois, puis +1 jour par colonne de jour ---
    lab = next(c for c in range(1, maxc + 1) if mois_de(val(ligne_mois, c)))
    mois0 = mois_de(val(ligne_mois, lab))
    idx0 = next((i for i, j in enumerate(jours) if (j["a"] or j["m"]) >= lab and j["n"] == 1), None)
    if idx0 is None:
        sys.exit("Impossible de situer le 1er jour du premier mois sous son nom.")
    date0 = dt.date(a.annee, mois0, 1)
    for i, j in enumerate(jours):
        j["date"] = date0 + dt.timedelta(days=i - idx0)
    ecarts = sum(1 for j in jours if j["date"].day != j["n"])

    lignes = [(r, txt(val(r, col_nom)), txt(val(r, col_grp)) if col_grp else "") for r in range(premiere, ws.max_row + 1)]
    personnes_l = [x for x in lignes if x[1]]
    cols_jours = [c for j in jours for c in (j["m"], j["a"]) if c]
    sans_nom = [r for r, nom, _ in lignes if not nom and any(txt(val(r, c)) for c in cols_jours)]
    noms = Counter(x[1] for x in personnes_l)
    doublons = sum(1 for n, k in noms.items() if k > 1)

    print(f"Ligne des mois : {ligne_mois} · des jours : {ligne_jours} · des matin/après-midi : {ligne_ma or 'aucune (un code par jour)'} · 1re ligne de personnes : {premiere}")
    print(f"Colonne des noms : {col_lettre(col_nom)} · colonne de regroupement : {col_lettre(col_grp) if col_grp else 'aucune'}")
    print(f"Jours lus : {len(jours)} (du {jours[0]['date']} au {jours[-1]['date']})")
    print(f"Personnes : {len(personnes_l)} · groupes : {len({x[2] for x in personnes_l if x[2]})} · lignes sans nom mais avec des jours : {len(sans_nom)} · noms en double : {doublons}")
    print(f"Écarts entre numéros de jours et dates calculées : {ecarts}" + (" — À VÉRIFIER : --annee ou le mois de départ est sans doute faux." if ecarts else " (lecture des dates cohérente)"))
    if a.diagnostic:
        print("\nDiagnostic terminé : aucun fichier écrit. Si tout est cohérent, relancez sans --diagnostic (ou avec --essai 5).")
        return

    # --- conversion ---
    codes = set(lire_liste(a.codes)) if a.codes else set()
    codes |= {x.strip() for x in a.codes_extra.split(",") if x.strip()}
    codes = sorted(codes, key=lambda s: -len(s))
    groupes = {norm(g): g for g in lire_liste(a.groupes, ("nom", "pole", "service", "groupe"))} if a.groupes else {}
    a_traiter = {x.strip() for x in a.codes_a_traiter.split(",") if x.strip()}
    if a.col_statut and not (a.statut_passe and (a.statut_futur or not a_traiter)):
        sys.exit("Avec --col-statut, indiquez au moins --statut-passe (et --statut-futur avec --codes-a-traiter si besoin).")
    nt = {dt.date.fromisoformat(x.strip()) for x in a.fermetures.split(",") if x.strip()}
    if not a.sans_feries:
        for y in {j["date"].year for j in jours}:
            nt |= feries_france(y)

    def decoder(t):
        s = txt(t)
        if not codes:
            return s, ""
        # 1) casse exacte d'abord (« TTEL » et « Ttel » sont deux codes différents), 2) puis sans tenir compte de la casse
        for exact in (True, False):
            for c in codes:
                debut = s[:len(c)]
                if (debut == c if exact else debut.casefold() == c.casefold()) and (len(s) == len(c) or not s[len(c)].isalpha()):
                    return c, s[len(c):].strip(" -:/")
        return "", s

    evts, anomalies, cpt, ignores, inconnus, gr_inconnus = [], [], Counter(), Counter(), Counter(), Counter()
    auj, vus, personnes = dt.date.today(), set(), []
    for r, nom, grp in (personnes_l[:a.essai] if a.essai else personnes_l):
        g_ok = groupes.get(norm(grp), grp) if groupes else grp
        if groupes and grp and norm(grp) not in groupes:
            gr_inconnus[grp] += 1
        if nom in vus:
            anomalies.append(("nom en double : jours fusionnés, à vérifier", r, nom, "", ""))
        else:
            vus.add(nom)
            personnes.append((nom, g_ok))
        for j in jours:
            d = j["date"]
            if d.year != a.annee and not a.toutes_annees:
                continue
            tm = val(r, j["m"]) if j["m"] else None
            ta = val(r, j["a"]) if j["a"] else None
            if not txt(tm) and not txt(ta):
                continue
            if any(txt(x).startswith("#") for x in (tm, ta)):
                continue
            if (d.weekday() >= 5 and not a.garder_week_ends) or d in nt:
                for x in (tm, ta):
                    if txt(x):
                        ignores[txt(x)] += 1
                continue
            cm, rm = decoder(tm) if txt(tm) else ("", "")
            ca, ra = decoder(ta) if txt(ta) else ("", "")
            for brut, code in ((tm, cm), (ta, ca)):
                if txt(brut) and not code:
                    inconnus[txt(brut)] += 1
                    anomalies.append(("texte non reconnu (gardé en précision)", r, nom, d.isoformat(), txt(brut)))
            if rm and ra and rm != ra:
                prec = f"matin {rm} / après-midi {ra}"
            else:
                prec = rm or ra
            ligne = [nom, d.isoformat(), cm] + ([ca] if ligne_ma else []) + [prec]
            if a.col_statut:
                ligne.append(a.statut_futur if (a_traiter and d >= auj and ({cm, ca} & a_traiter)) else a.statut_passe)
            evts.append(ligne)
            for code in (cm, ca):
                if code:
                    cpt[code] += 1
    for r in sans_nom:
        anomalies.append(("ligne sans nom : jours non convertis", r, "", "", ""))

    out = pathlib.Path(a.sortie)
    out.mkdir(parents=True, exist_ok=True)

    def ecrire(nom_f, entete, rows):
        with open(out / nom_f, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(entete)
            w.writerows(rows)

    ecrire("Personnes.csv", [a.col_nom] + ([a.col_groupe] if col_grp else []), [(n, g) if col_grp else (n,) for n, g in personnes])
    ent = [a.col_personne, a.col_date] + ([a.col_matin, a.col_apres_midi] if ligne_ma else [a.col_code]) + [a.col_precision] + ([a.col_statut] if a.col_statut else [])
    ecrire("Evenements.csv", ent, evts)
    ecrire("anomalies.csv", ["Type", "Ligne Excel", "Personne", "Date", "Texte"], anomalies)

    courts = [(t, n) for t, n in inconnus.most_common() if len(t) <= 6]
    rap = [f"Conversion du {dt.date.today().isoformat()} — feuille « {ws.title} », année {a.annee}" + (" (essai)" if a.essai else ""),
           f"Personnes : {len(personnes)} · lignes d'événements : {len(evts)}",
           "", "Codes reconnus (demi-journées ou jours) :" if codes else "Aucune liste de codes (--codes) : chaque cellule est reprise telle quelle comme code.",
           *[f"  {c} : {n}" for c, n in cpt.most_common(40)],
           "", f"Cellules ignorées (week-end, férié, fermeture) : {sum(ignores.values())}",
           f"Textes non reconnus : {sum(inconnus.values())} cellules, {len(inconnus)} textes différents, conservés en précision.",
           "  Textes courts (codes possibles, à ajouter à la liste) : " + (", ".join(f"« {t} » ×{n}" for t, n in courts[:20]) or "aucun"),
           f"  Textes plus longs (notes libres, non affichées ici car elles peuvent concerner des personnes) : {len(inconnus) - len(courts)}",
           f"Groupes non reconnus : {sum(gr_inconnus.values())} personnes" + (" (" + ", ".join(gr_inconnus) + ")" if gr_inconnus and groupes else ""),
           f"Lignes sans nom avec des jours : {len(sans_nom)} · noms en double : {doublons} · écarts de dates : {ecarts}",
           "", "Le détail (avec noms) est dans anomalies.csv : à lire sur le poste, à ne pas transmettre."]
    (out / "rapport.txt").write_text("\n".join(rap), encoding="utf-8")
    print("\n".join(rap))
    print(f"\nFichiers écrits dans : {out.resolve()}")
    print("RAPPEL : ces fichiers contiennent des données de personnes. Dossier protégé ; suppression après l'import.")


if __name__ == "__main__":
    main()
