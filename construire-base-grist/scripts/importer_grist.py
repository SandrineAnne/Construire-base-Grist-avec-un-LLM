# SPDX-License-Identifier: EUPL-1.2
"""Importe des fichiers CSV dans des tables EXISTANTES d'un document Grist, par l'API REST.

Pour quoi faire : alimenter une base Grist déjà construite (modèle installé) avec les données
réelles, sans retouche à la main, avec des contrôles avant toute écriture.

Fonctionne avec toute instance Grist (en ligne, auto-hébergée, instance mutualisée) dès lors
qu'une CLÉ D'API personnelle est disponible (Profil > Clé d'API). Sans clé : import manuel par
l'interface (voir references/reprise-donnees.md).

Usage :
  export GRIST_API_KEY=...          (Windows : set GRIST_API_KEY=...)
  python3 importer_grist.py --serveur https://grist.exemple.fr --doc ID_DOCUMENT \\
          --import Agents.csv=Agents --import Planning.csv=Planning [--vider] [--simulation]

  --import FICHIER=TABLE  : à répéter, dans l'ordre (tables référencées d'abord : Agents avant Planning).
  --vider                 : supprime d'abord les lignes existantes de ces tables (ordre inverse) ;
                            demande confirmation, sauf avec --oui.
  --simulation            : lit le document et contrôle tout, sans rien écrire (à faire d'abord).
  --correspondance "En-tête CSV=Colonne"  : si un en-tête ne correspond à aucune colonne (à répéter).
  --cafile certificat.pem : certificat de l'autorité interne, si l'instance n'est pas reconnue.
  --details               : affiche les valeurs non reconnues (peuvent contenir des noms : ne pas
                            les transmettre à un assistant en ligne).

Contrôles, AVANT toute écriture :
  - chaque en-tête du CSV correspond à une colonne de données de la table (ni formule ni inconnue) ;
  - chaque valeur d'une colonne de référence existe dans la table visée (Agent, Pôle, Code…) ;
  - dates lisibles (AAAA-MM-JJ ou JJ/MM/AAAA), nombres, cases à cocher (vrai/faux, oui/non, 1/0, x) ;
  - valeurs hors liste pour les colonnes à choix (avertissement seulement).
En cas d'erreur, rien n'est écrit et le script dit quoi corriger. Après l'écriture, il compare le
nombre de lignes avec celui du fichier.

Bibliothèque standard Python uniquement (3.9+). Les données ne transitent qu'entre ce poste et
l'instance Grist indiquée.
"""
import argparse
import csv
import datetime as dt
import json
import os
import pathlib
import ssl
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

LOT = 500


def norm(v):
    s = unicodedata.normalize("NFD", str(v if v is not None else ""))
    return "".join(c for c in s if unicodedata.category(c) != "Mn").strip().lower().replace("_", " ")


class Grist:
    def __init__(self, serveur, doc, cle, cafile=None):
        self.base = serveur.rstrip("/") + "/api/docs/" + urllib.parse.quote(doc)
        self.cle = cle
        self.ctx = ssl.create_default_context(cafile=cafile) if cafile else None

    def appel(self, methode, chemin, corps=None):
        donnees = json.dumps(corps).encode("utf-8") if corps is not None else None
        req = urllib.request.Request(self.base + chemin, data=donnees, method=methode,
                                     headers={"Authorization": f"Bearer {self.cle}", "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=120, context=self.ctx) as r:
                t = r.read().decode("utf-8")
                return json.loads(t) if t else {}
        except urllib.error.HTTPError as e:
            corps_err = e.read().decode("utf-8", "replace")[:400]
            aide = {401: "clé d'API absente ou invalide", 403: "droits insuffisants sur ce document (il faut être éditeur ou propriétaire)",
                    404: "document ou table introuvable : vérifiez --doc et le nom de la table"}.get(e.code, "")
            sys.exit(f"Erreur Grist {e.code} {('(' + aide + ')') if aide else ''} sur {methode} {chemin}\n{corps_err}")
        except urllib.error.URLError as e:
            raison = str(e.reason)
            if "CERTIFICATE" in raison.upper():
                sys.exit(f"Certificat du serveur non reconnu ({raison}). Demandez au service informatique le certificat de l'autorité interne et relancez avec --cafile fichier.pem")
            sys.exit(f"Serveur injoignable ({raison}). Vérifiez l'adresse --serveur et le réseau (VPN, proxy).")

    def colonnes(self, table):
        return self.appel("GET", f"/tables/{urllib.parse.quote(table)}/columns?hidden=true").get("columns", [])

    def lignes(self, table):
        return self.appel("GET", f"/tables/{urllib.parse.quote(table)}/records").get("records", [])


def lire_csv(chemin):
    brut = pathlib.Path(chemin).read_bytes()
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            texte = brut.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    premiere = texte.splitlines()[0] if texte else ""
    sep = max([";", ",", "\t"], key=premiere.count)
    rows = list(csv.reader(texte.splitlines(), delimiter=sep))
    return rows[0], [r for r in rows[1:] if any(x.strip() for x in r)]


def convertir(valeur, typ, nom_col):
    v = valeur.strip()
    if v == "":
        return None, None
    base = typ.split(":")[0]
    try:
        if base == "Date":
            if "/" in v:
                j, m, a = v.split("/")[:3]
                d = dt.date(int(a) if len(a) == 4 else 2000 + int(a), int(m), int(j))
            else:
                d = dt.date.fromisoformat(v[:10])
            return int(dt.datetime(d.year, d.month, d.day, tzinfo=dt.timezone.utc).timestamp()), None
        if base == "DateTime":
            return int(dt.datetime.fromisoformat(v).replace(tzinfo=dt.datetime.fromisoformat(v).tzinfo or dt.timezone.utc).timestamp()), None
        if base == "Int":
            return int(float(v.replace(",", ".").replace(" ", ""))), None
        if base == "Numeric":
            return float(v.replace(",", ".").replace(" ", "").replace("\u202f", "")), None
        if base == "Bool":
            n = norm(v)
            if n in ("true", "vrai", "oui", "1", "x", "yes", "o"):
                return True, None
            if n in ("false", "faux", "non", "0", "no", "n"):
                return False, None
            return None, f"case à cocher illisible « {v} »"
    except (ValueError, TypeError):
        return None, f"valeur illisible pour le type {base}"
    return v, None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--serveur", required=True, help="adresse de Grist, ex. https://grist.exemple.fr ou https://docs.getgrist.com")
    ap.add_argument("--doc", required=True, help="identifiant du document (dans l'adresse du document, ou Paramètres du document > ID)")
    ap.add_argument("--import", dest="imports", action="append", required=True, metavar="FICHIER=TABLE")
    ap.add_argument("--vider", action="store_true")
    ap.add_argument("--oui", action="store_true", help="ne pas demander de confirmation pour --vider")
    ap.add_argument("--simulation", action="store_true")
    ap.add_argument("--correspondance", action="append", default=[], metavar="EN-TETE=COLONNE")
    ap.add_argument("--cafile")
    ap.add_argument("--details", action="store_true")
    a = ap.parse_args()
    cle = os.environ.get("GRIST_API_KEY", "")
    if not cle:
        sys.exit("Définissez la variable GRIST_API_KEY avec votre clé d'API Grist (Profil > Clé d'API).\n  Mac/Linux : export GRIST_API_KEY=...   Windows : set GRIST_API_KEY=...")
    g = Grist(a.serveur, a.doc, cle, a.cafile)
    manuel = {norm(x.split("=", 1)[0]): x.split("=", 1)[1].strip() for x in a.correspondance if "=" in x}
    plan = []
    for spec in a.imports:
        if "=" not in spec:
            sys.exit(f"« {spec} » : écrire FICHIER=TABLE, par exemple Agents.csv=Agents")
        f, t = spec.rsplit("=", 1)
        if not pathlib.Path(f).exists():
            sys.exit(f"Fichier introuvable : {f}")
        plan.append((f, t.strip()))

    tables_doc = {x["id"] for x in g.appel("GET", "/tables").get("tables", [])}
    for _, t in plan:
        if t not in tables_doc:
            sys.exit(f"La table « {t} » n'existe pas dans ce document. Tables présentes : {', '.join(sorted(tables_doc))}")

    if a.vider:
        noms = ", ".join(t for _, t in plan)
        if not a.simulation and not a.oui:
            rep = input(f"Supprimer TOUTES les lignes existantes de : {noms} ? Tapez OUI pour confirmer : ")
            if rep.strip().upper() != "OUI":
                sys.exit("Abandon : rien n'a été supprimé.")
        for _, t in reversed(plan):
            ids = [r["id"] for r in g.lignes(t)]
            print(f"Vider {t} : {len(ids)} ligne(s){' (simulation : rien supprimé)' if a.simulation else ''}")
            if not a.simulation:
                for i in range(0, len(ids), LOT):
                    g.appel("POST", "/apply", [["BulkRemoveRecord", t, ids[i:i + LOT]]])

    ajoutes = {}  # table -> {colonne: {valeur affichée: id}} des lignes ajoutées pendant ce lancement (pour les références)
    prevues = {}  # simulation : table -> {colonne: {valeurs du CSV}}, pour contrôler les tables importées ensuite
    total_err = 0
    for fichier, table in plan:
        print(f"\n== {fichier} → {table}")
        entete, rows = lire_csv(fichier)
        cols = g.colonnes(table)
        donnees = {c["id"]: c["fields"] for c in cols if not (c["fields"].get("isFormula") and c["fields"].get("formula")) and c["id"] != "manualSort" and not c["id"].startswith("gristHelper")}
        formules = {c["id"] for c in cols if c["fields"].get("isFormula") and c["fields"].get("formula")}
        par_nom = {}
        for cid, f in donnees.items():
            par_nom.setdefault(norm(cid), cid)
            par_nom.setdefault(norm(f.get("label") or cid), cid)
        assoc, erreurs = [], []
        for h in entete:
            cible = manuel.get(norm(h)) or par_nom.get(norm(h))
            if not cible:
                lab_form = next((c["id"] for c in cols if c["id"] in formules and norm(c["fields"].get("label") or c["id"]) == norm(h)), None)
                erreurs.append(f"en-tête « {h} » : " + (f"la colonne {lab_form} est une formule, elle ne s'importe pas : supprimez cette colonne du CSV" if lab_form else "aucune colonne correspondante (utilisez --correspondance \"" + h + "=IdColonne\")"))
            assoc.append(cible)
        if erreurs:
            print("\n".join("  ERREUR " + e for e in erreurs))
            sys.exit("Rien n'a été écrit. Corrigez les en-têtes puis relancez.")

        # références : valeur affichée -> id
        refs = {}
        for cid in [c for c in assoc if c]:
            typ = donnees[cid].get("type", "")
            if typ.startswith("RefList:"):
                sys.exit(f"Colonne {cid} : les listes de références (RefList) ne sont pas prises en charge par ce script. Importez-la par l'interface.")
            if typ.startswith("Ref:"):
                cible_t = typ.split(":", 1)[1]
                vis = donnees[cid].get("visibleCol") or 0
                vis_id = next((c["id"] for c in g.colonnes(cible_t) if c["fields"].get("colRef") == vis), None) if vis else None
                m = {}
                for r in g.lignes(cible_t):
                    cle_v = r["fields"].get(vis_id) if vis_id else r["id"]
                    if cle_v not in (None, ""):
                        m.setdefault(str(cle_v).strip(), r["id"])
                for k, v in ajoutes.get(cible_t, {}).get(vis_id, {}).items():
                    m.setdefault(k, v)
                refs[cid] = (cible_t, vis_id, m)

        enregistrements, manquants, illisibles, hors_liste, rapproches = [], {}, {}, {}, {}
        for n, r in enumerate(rows, start=2):
            f = {}
            for h, cid, v in zip(entete, assoc, r + [""] * (len(entete) - len(r))):
                typ = donnees[cid].get("type", "Text")
                if cid in refs:
                    v = v.strip()
                    if not v:
                        continue
                    cible_t, vis_id, m = refs[cid]
                    rid = m.get(v)
                    if rid is None:
                        # même valeur aux majuscules, accents ou espaces près, et sans ambiguïté
                        cand = {i for k, i in m.items() if norm(k) == norm(v)}
                        if len(cand) == 1:
                            rid = cand.pop()
                            rapproches[cid] = rapproches.get(cid, 0) + 1
                    if rid is None and a.simulation and v in prevues.get(cible_t, {}).get(vis_id, set()):
                        f[cid] = 0
                        continue
                    if rid is None:
                        manquants.setdefault(cid, {}).setdefault(v, []).append(n)
                        continue
                    f[cid] = rid
                    continue
                val, err = convertir(v, typ, cid)
                if err:
                    illisibles.setdefault(cid, []).append((n, v))
                    continue
                if val is None:
                    continue
                if typ in ("Choice", "ChoiceList"):
                    try:
                        choix = json.loads(donnees[cid].get("widgetOptions") or "{}").get("choices", [])
                    except (ValueError, TypeError):
                        choix = []
                    if choix and val not in choix:
                        hors_liste.setdefault(cid, set()).add(val)
                f[cid] = val
            enregistrements.append({"fields": f})

        print(f"  {len(enregistrements)} ligne(s) lues · colonnes : " + ", ".join(f"{h}→{c}" for h, c in zip(entete, assoc)))
        prevues[table] = {cid: {(r[i] if i < len(r) else "").strip() for r in rows} for i, cid in enumerate(assoc) if cid}
        for cid, nb in rapproches.items():
            print(f"  À VOIR {cid} : {nb} valeur(s) rapprochée(s) malgré une différence de majuscules, d'accents ou d'espaces")
        for cid, vals in manquants.items():
            nb = sum(len(v) for v in vals.values())
            print(f"  ERREUR {cid} : {nb} ligne(s) avec une valeur absente de la table {refs[cid][0]} ({len(vals)} valeur(s) différente(s)).")
            if a.details:
                for v, lignes in list(vals.items())[:15]:
                    print(f"         « {v} » (lignes {', '.join(map(str, lignes[:5]))}{'…' if len(lignes) > 5 else ''})")
        for cid, l in illisibles.items():
            print(f"  ERREUR {cid} : {len(l)} valeur(s) illisible(s) (type {donnees[cid].get('type')}), ex. ligne {l[0][0]}")
        for cid, vals in hors_liste.items():
            print(f"  À VOIR {cid} : {len(vals)} valeur(s) hors de la liste de choix (importées quand même, signalées en rouge dans Grist)" + (f" : {', '.join(sorted(vals)[:10])}" if a.details else ""))
        if manquants or illisibles:
            total_err += 1
            print("  → Rien n'est écrit pour cette table. Corrigez la source (orthographe, accents, espaces) ou complétez la table visée, puis relancez." + ("" if a.details else " Ajoutez --details pour voir les valeurs, sur ce poste uniquement."))
            if not a.simulation:
                sys.exit(1)
            continue
        if a.simulation:
            print("  Simulation : contrôles réussis, rien n'est écrit.")
            continue
        avant = len(g.lignes(table))
        ids = []
        for i in range(0, len(enregistrements), LOT):
            rep = g.appel("POST", f"/tables/{urllib.parse.quote(table)}/records", {"records": enregistrements[i:i + LOT]})
            ids += [x["id"] for x in rep.get("records", [])]
        apres = len(g.lignes(table))
        ok = apres - avant == len(enregistrements)
        print(f"  Écrit : {len(ids)} ligne(s). Lignes dans la table : {avant} → {apres} {'(contrôle OK)' if ok else '(ÉCART : à vérifier)'}")
        # mémoriser les valeurs affichées des lignes ajoutées, pour les tables importées ensuite
        recs = {r["id"]: r["fields"] for r in g.lignes(table)}
        ajoutes[table] = {}
        for cid in {c["id"] for c in cols}:
            ajoutes[table][cid] = {str(recs[i].get(cid)).strip(): i for i in ids if i in recs and recs[i].get(cid) not in (None, "")}
    print("\nTerminé." + (" Des erreurs sont à corriger (voir ci-dessus)." if total_err else " Vérifiez maintenant les pages de la base (comptes, quelques lignes au hasard)."))
    return 1 if total_err else 0


if __name__ == "__main__":
    sys.exit(main())
