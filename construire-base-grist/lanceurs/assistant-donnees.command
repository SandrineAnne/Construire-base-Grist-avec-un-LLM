#!/bin/bash
# SPDX-License-Identifier: EUPL-1.2
# Assistant de reprise des données — Mac et Linux. Double-cliquer (ou, dans un terminal : bash assistant-donnees.command).
# Tout se passe sur ce poste : aucune donnée n'est envoyée ailleurs (sauf les options 6 et 8, vers VOTRE instance Grist).
cd "$(dirname "$0")/../scripts" || exit 1
PY=python3
command -v $PY >/dev/null 2>&1 || { echo "Python 3 est introuvable. Demandez son installation au service informatique."; read -r -p "Entrée pour fermer"; exit 1; }

chemin() {  # lit un chemin de fichier (on peut glisser le fichier dans la fenêtre)
  local f; read -r -p "$1 " f
  f="${f%"${f##*[![:space:]]}"}"; f="${f#\'}"; f="${f%\'}"; f="${f#\"}"; f="${f%\"}"; f="${f//\\ / }"
  echo "$f"
}
openpyxl() { $PY -c "import openpyxl" 2>/dev/null || { echo "Installation de la bibliothèque de lecture Excel (une seule fois)…"; $PY -m pip install --user openpyxl || return 1; }; }

while true; do
  echo
  echo "=== Assistant de reprise des données (Grist) ==="
  echo "1. Analyser la structure de tableurs (sans afficher leurs données)"
  echo "2. Vérifier la lecture d'une grille calendrier (diagnostic, rien n'est écrit)"
  echo "3. Convertir une grille calendrier en fichiers à importer"
  echo "4. Préparer les fichiers d'import vides à partir du modèle Grist (.grist)"
  echo "5. Vérifier un fichier .grist avant de le partager"
  echo "6. Importer des fichiers CSV dans Grist (clé d'API nécessaire)"
  echo "7. Contrôler et remettre en forme les fichiers CSV avant l'import (sans clé d'API)"
  echo "8. Reporter dans la base en service les évolutions faites sur une copie"
  echo "9. Préparer le fond de carte d'un département (widgets indicateurs, statistiques et carte des séances)"
  echo "0. Quitter"
  read -r -p "Votre choix : " c
  case "$c" in
    1) openpyxl && f=$(chemin "Glissez ici le fichier ou le dossier, puis Entrée :") && $PY analyser_tableurs.py "$f" --sans-exemples ;;
    2) openpyxl && f=$(chemin "Glissez ici la grille (.xlsx), puis Entrée :") && read -r -p "Année du premier mois de la feuille (ex. 2026) : " an && $PY convertir_grille.py "$f" --annee "$an" --diagnostic ;;
    3) openpyxl && f=$(chemin "Glissez ici la grille (.xlsx), puis Entrée :") && read -r -p "Année du premier mois (ex. 2026) : " an \
       && k=$(chemin "Liste des codes (export CSV de la table des codes, ou Entrée pour aucune) :") \
       && d="$(dirname "$f")/sortie" && if [ -n "$k" ]; then $PY convertir_grille.py "$f" --annee "$an" --codes "$k" --sortie "$d"; else $PY convertir_grille.py "$f" --annee "$an" --sortie "$d"; fi ;;
    4) f=$(chemin "Glissez ici le modèle .grist, puis Entrée :") && $PY modeles_import.py "$f" "$(dirname "$f")/modeles_import" ;;
    5) f=$(chemin "Glissez ici le fichier .grist, puis Entrée :") && $PY inspecter_grist.py "$f" ;;
    6) read -r -p "Adresse de Grist (ex. https://grist.exemple.fr) : " s && read -r -p "Identifiant du document : " d \
       && read -r -s -p "Clé d'API (rien ne s'affiche, c'est normal) : " k && echo && export GRIST_API_KEY="$k" \
       && f=$(chemin "Glissez ici le fichier CSV, puis Entrée :") && read -r -p "Table de destination (ex. Agents) : " t \
       && $PY importer_grist.py --serveur "$s" --doc "$d" --import "$f=$t" --simulation \
       && read -r -p "Simulation réussie. Écrire pour de bon ? (oui/non) " o && [ "$o" = "oui" ] && $PY importer_grist.py --serveur "$s" --doc "$d" --import "$f=$t"
       unset GRIST_API_KEY ;;
    7) g=$(chemin "Glissez ici le modèle .grist, puis Entrée :") && d=$(chemin "Glissez ici le dossier des fichiers CSV à importer, puis Entrée :") \
       && if [ -f "$d/import_pret/correspondances.csv" ]; then cp "$d/import_pret/correspondances.csv" "$d/import_pret/correspondances-precedentes.csv"; \
            $PY preparer_import.py "$g" "$d" --sortie "$d/import_pret" --correspondances "$d/import_pret/correspondances-precedentes.csv"; \
          else $PY preparer_import.py "$g" "$d" --sortie "$d/import_pret"; fi
       echo "Rapport : $d/import_pret/rapport.md (sans données). Décisions à prendre : $d/import_pret/correspondances.csv, puis relancez l'option 7." ;;
    8) g=$(chemin "Glissez ici la copie modifiée (.grist), puis Entrée :") && e="$(dirname "$g")/evolutions" \
       && read -r -p "Comparer avec un fichier de la base (f) ou travailler sur la base en service (s) ? " m \
       && if [ "$m" = "f" ]; then b=$(chemin "Glissez ici la base téléchargée (.grist), puis Entrée :") && $PY reporter_evolutions.py "$g" --base "$b" --sortie "$e"; \
          else read -r -p "Adresse de Grist (ex. https://grist.exemple.fr) : " s && read -r -p "Identifiant du document : " d \
            && read -r -s -p "Clé d'API (rien ne s'affiche, c'est normal) : " k && echo && export GRIST_API_KEY="$k" \
            && $PY reporter_evolutions.py "$g" --serveur "$s" --doc "$d" --sortie "$e" \
            && read -r -p "Simulation faite. Appliquer pour de bon ? (oui/non) " o && [ "$o" = "oui" ] && $PY reporter_evolutions.py "$g" --serveur "$s" --doc "$d" --sortie "$e" --appliquer; \
            unset GRIST_API_KEY; fi
       echo "Plan : $e/plan-evolutions.md (sans données)." ;;
    9) read -r -p "Code du département (ex. 45, 2A, 974) : " d \
       && w=$(chemin "Glissez ici le widget à équiper (indicateurs.html, statistiques.html ou carte-seances.html), puis Entrée :") \
       && $PY preparer_territoire.py --dep "$d" --widget "$w" ;;
    0) exit 0 ;;
    *) echo "Choix inconnu." ;;
  esac
done
