# SPDX-License-Identifier: EUPL-1.2
"""Prépare, à partir du modèle Grist (fichier .grist), les MODÈLES D'IMPORT des données réelles.

C'est le trait d'union entre la fabrication du modèle (données fictives) et l'alimentation avec les
données réelles : pour chaque table à remplir, un fichier CSV vide avec les en-têtes exacts, et un
document qui dit, colonne par colonne, ce qu'il faut y mettre.

Usage :
  python3 modeles_import.py modele.grist [dossier_sortie]        (défaut : modeles_import/)

Produit :
  - un CSV vide par table de données (en-têtes = libellés des colonnes à saisir, sans les formules) ;
  - LISEZMOI-import.md : l'ordre d'import (tables référencées d'abord), et pour chaque colonne son
    type, le format attendu, la liste des choix, et pour une référence la table et la colonne dont
    la valeur doit être reprise à l'identique.
Usages : remplir les CSV par copier-coller depuis Excel (petits volumes, aucun script), ou servir de
cible à un convertisseur (convertir_grille.py) ou au script d'import (importer_grist.py).

Lecture seule : le document n'est jamais modifié. Aucune donnée des tables n'est copiée, sauf, pour
les tables de référence courtes (200 lignes au plus), la liste de leurs valeurs, signalée comme
« à vérifier » (elle peut contenir des données de démonstration).
Bibliothèque standard Python uniquement.
"""
import csv
import json
import pathlib
import sqlite3
import sys

FORMATS = {"Text": "texte libre", "Numeric": "nombre (virgule ou point)", "Int": "nombre entier",
           "Bool": "vrai / faux (ou oui / non, 1 / 0, x)", "Date": "date AAAA-MM-JJ ou JJ/MM/AAAA",
           "DateTime": "date et heure AAAA-MM-JJ HH:MM", "Choice": "une valeur de la liste",
           "ChoiceList": "une ou plusieurs valeurs de la liste", "Attachments": "pièce jointe : à ajouter dans Grist après l'import",
           "Any": "valeur libre"}


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    src = pathlib.Path(sys.argv[1])
    if not src.exists() or src.read_bytes()[:15] != b"SQLite format 3":
        print("Ce fichier n'est pas un document Grist (.grist). Téléchargez-le depuis Grist : menu de partage > Télécharger.")
        return 2
    out = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else "modeles_import")
    out.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(f"file:{src}?mode=ro", uri=True)
    tables = {tid: ref for ref, tid in c.execute("select id, tableId from _grist_Tables where summarySourceTable = 0 and tableId not like 'GristHidden%'")}
    cols = {}
    for ref, parent, cid, label, typ, is_f, formula, wo, vis in c.execute(
            "select id, parentId, colId, label, type, isFormula, formula, widgetOptions, visibleCol from _grist_Tables_column order by parentPos"):
        cols.setdefault(parent, []).append(dict(ref=ref, id=cid, label=label or cid, type=typ or "Any", formule=bool(is_f and formula), wo=wo, vis=vis))
    par_ref = {col["ref"]: col for lst in cols.values() for col in lst}

    def saisies(tid):
        return [x for x in cols.get(tables[tid], []) if not x["formule"] and x["id"] != "manualSort"
                and not x["id"].startswith("gristHelper") and x["type"] != "ManualSortPos"]

    # ordre : tables référencées d'abord
    deps = {t: {x["type"].split(":", 1)[1] for x in saisies(t) if x["type"].startswith(("Ref:", "RefList:"))} - {t} for t in tables}
    ordre, fait = [], set()

    def visiter(t, pile=()):
        if t in fait or t in pile:
            return
        for d in sorted(deps.get(t, ())):
            if d in tables:
                visiter(d, pile + (t,))
        fait.add(t)
        ordre.append(t)

    for t in tables:
        visiter(t)

    doc = ["# Modèles d'import des données réelles", "",
           f"Modèle : `{src.name}`. Un fichier CSV vide par table, avec les en-têtes exacts à garder tels quels.", "",
           "**Ordre d'import** (une table après celles auxquelles elle fait référence) : " + " → ".join(ordre), "",
           "Règles communes : une ligne par enregistrement ; pas de cellules fusionnées ni de lignes de titre ; "
           "les colonnes calculées (formules) ne s'importent pas ; une référence se remplit avec la valeur exacte "
           "de la colonne indiquée dans la table visée (même orthographe, mêmes accents).", ""]
    for t in ordre:
        cs = saisies(t)
        if not cs:
            continue
        with open(out / f"modele_{t}.csv", "w", newline="", encoding="utf-8-sig") as f:
            csv.writer(f).writerow([x["label"] for x in cs])
        nb = c.execute(f'select count(*) from "{t}"').fetchone()[0]
        doc += [f"## {t}  (`modele_{t}.csv`)", f"Lignes actuellement dans le modèle : {nb} (données de démonstration à effacer avant l'import, sauf pour un référentiel déjà juste).", "",
                "| Colonne (en-tête) | Format | Valeurs acceptées |", "|---|---|---|"]
        for x in cs:
            typ = x["type"].split(":")[0]
            fmt, val = FORMATS.get(typ, x["type"]), ""
            try:
                wo = json.loads(x["wo"] or "{}")
            except ValueError:
                wo = {}
            if typ in ("Choice", "ChoiceList") and wo.get("choices"):
                val = ", ".join(wo["choices"])
            if typ in ("Ref", "RefList"):
                cible = x["type"].split(":", 1)[1]
                vc = par_ref.get(x["vis"])
                fmt = f"référence à {cible}" + (f" : valeur de la colonne « {vc['label']} »" if vc else " : numéro de ligne")
                if vc and cible in tables:
                    n = c.execute(f'select count(*) from "{cible}"').fetchone()[0]
                    if 0 < n <= 200:
                        try:
                            vals = [str(v[0]) for v in c.execute(f'select "{vc["id"]}" from "{cible}"') if v[0] not in (None, "")]
                            val = "à vérifier : " + ", ".join(vals[:40]) + (" …" if len(vals) > 40 else "")
                        except sqlite3.OperationalError:
                            val = f"voir la table {cible}"
                    else:
                        val = f"voir la table {cible}"
            doc.append(f"| {x['label']} | {fmt} | {val} |")
        doc.append("")
    (out / "LISEZMOI-import.md").write_text("\n".join(doc), encoding="utf-8")
    print(f"Modèles d'import écrits dans {out.resolve()} : " + ", ".join(f"modele_{t}.csv" for t in ordre if saisies(t)))
    print("Ordre d'import : " + " → ".join(ordre))
    return 0


if __name__ == "__main__":
    sys.exit(main())
