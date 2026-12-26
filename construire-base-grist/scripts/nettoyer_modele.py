#!/usr/bin/env python3
"""Prépare la base Grist à installer ailleurs : un fichier .grist propre.

    python3 scripts/nettoyer_modele.py base-telechargee.grist modele.grist [Table:Colonne …]

La base téléchargée garde tout son historique et l'adresse de la personne qui l'a modifiée.
Ce programme travaille sur une copie : il retire l'historique, compacte le fichier, puis contrôle.
Il refuse de livrer le fichier s'il reste une adresse de courriel si une question
n'est pas marquée « exemple », ou si un lien entre deux tables est cassé. L'original n'est jamais modifié.
"""
import json
import re
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

COURRIEL = re.compile(rb"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z0-9.-]+")


def nettoyer(source: Path, sortie: Path) -> None:
    shutil.copyfile(source, sortie)
    c = sqlite3.connect(sortie)
    c.execute("PRAGMA secure_delete = ON")
    c.execute("DELETE FROM _gristsys_ActionHistory")
    c.execute("UPDATE _gristsys_ActionHistoryBranch SET actionRef = NULL")
    brut = c.execute("SELECT documentSettings FROM _grist_DocInfo").fetchone()[0]
    reglages = json.loads(brut or "{}")
    reglages.pop("baseAction", None)     # repère vers l'ancien historique
    c.execute("UPDATE _grist_DocInfo SET documentSettings = ?",
              (json.dumps(reglages, ensure_ascii=False, separators=(",", ":")),))
    c.commit()
    c.execute("VACUUM")
    c.close()


def controler(sortie: Path, exemples: list[str]) -> list[str]:
    defauts = []
    adresses = {a for a in COURRIEL.findall(sortie.read_bytes()) if not a.endswith((b".js", b".css"))}
    if adresses:
        defauts.append(f"{len(adresses)} adresse(s) de courriel dans le fichier")
    c = sqlite3.connect(f"file:{sortie}?mode=ro", uri=True)
    if c.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
        defauts.append("le fichier est abîmé")
    if c.execute("SELECT count(*) FROM _gristsys_ActionHistory").fetchone()[0]:
        defauts.append("il reste de l'historique")
    for t, k in (x.split(":", 1) for x in exemples):
        n = c.execute(f'SELECT count(*) FROM "{t}" WHERE coalesce("{k}", 0) <> 1').fetchone()[0]
        if n:
            defauts.append(f"{t} : {n} ligne(s) qui ne sont pas des exemples")
    liens = subprocess.run([sys.executable, "-I", str(Path(__file__).with_name("verifier_liens.py")), str(sortie)], capture_output=True, text=True)
    if liens.returncode:
        defauts.append("des liens entre les tables sont à corriger :" + liens.stdout.rsplit("défaut(s) :", 1)[-1])
    version = c.execute("SELECT schemaVersion FROM _grist_DocInfo").fetchone()[0]
    pages = c.execute("SELECT count(*) FROM _grist_Pages").fetchone()[0]
    ecrans = c.execute("SELECT count(*) FROM _grist_Views_section WHERE parentKey = 'creator'").fetchone()[0]
    c.close()
    print(f"{sortie.name} : {sortie.stat().st_size / 1e6:.1f} Mo, structure {version}, "
          f"{pages} pages, {ecrans} écrans")
    return defauts


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    source, sortie = Path(sys.argv[1]), Path(sys.argv[2])
    if source.resolve() == sortie.resolve():
        print("Choisir un autre nom pour le fichier propre : l'original n'est jamais modifié.")
        return 2
    if source.read_bytes()[:15] != b"SQLite format 3":
        print("Ce fichier n'est pas une base Grist : télécharger de nouveau la base.")
        return 2
    nettoyer(source, sortie)
    defauts = controler(sortie, sys.argv[3:])
    for d in defauts:
        print("REFUSÉ :", d)
    if defauts:
        sortie.unlink()
        return 1
    print("Fichier propre : aucun historique, aucune adresse, aucun lien cassé.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
