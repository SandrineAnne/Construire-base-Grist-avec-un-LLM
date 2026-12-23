@echo off
rem SPDX-License-Identifier: EUPL-1.2
rem Assistant de reprise des donnees - Windows. Double-cliquer.
rem Tout se passe sur ce poste : aucune donnee n'est envoyee ailleurs (sauf les options 6 et 8, vers VOTRE instance Grist).
chcp 65001 >nul
cd /d "%~dp0..\scripts"
set PY=py
where py >nul 2>nul || set PY=python
%PY% --version >nul 2>nul || (echo Python 3 est introuvable. Demandez son installation au service informatique. & pause & exit /b 1)
set VIDES=0
:menu
echo.
echo === Assistant de reprise des donnees (Grist) ===
echo 1. Analyser la structure de tableurs (sans afficher leurs donnees)
echo 2. Verifier la lecture d'une grille calendrier (diagnostic, rien n'est ecrit)
echo 3. Convertir une grille calendrier en fichiers a importer
echo 4. Preparer les fichiers d'import vides a partir du modele Grist (.grist)
echo 5. Verifier un fichier .grist avant de le partager
echo 6. Importer des fichiers CSV dans Grist (cle d'API necessaire)
echo 7. Controler et remettre en forme les fichiers CSV avant l'import (sans cle d'API)
echo 8. Reporter dans la base en service les evolutions faites sur une copie
echo 9. Preparer le fond de carte d'un departement (widgets indicateurs, statistiques et carte des seances)
echo 0. Quitter
set C=
set /p C=Votre choix : 
if not defined C (set /a VIDES+=1) else (set VIDES=0)
if %VIDES% geq 5 exit /b 0
if "%C%"=="0" exit /b 0
if "%C%"=="1" goto un
if "%C%"=="2" goto deux
if "%C%"=="3" goto trois
if "%C%"=="4" goto quatre
if "%C%"=="5" goto cinq
if "%C%"=="6" goto six
if "%C%"=="7" goto sept
if "%C%"=="8" goto huit
if "%C%"=="9" goto neuf
echo Choix inconnu.
goto menu
:excel
%PY% -c "import openpyxl" 2>nul || %PY% -m pip install --user openpyxl
exit /b 0
:un
call :excel
set /p F=Glissez ici le fichier ou le dossier, puis Entree : 
%PY% analyser_tableurs.py %F% --sans-exemples
goto menu
:deux
call :excel
set /p F=Glissez ici la grille (.xlsx), puis Entree : 
set /p AN=Annee du premier mois de la feuille (ex. 2026) : 
%PY% convertir_grille.py %F% --annee %AN% --diagnostic
goto menu
:trois
call :excel
set /p F=Glissez ici la grille (.xlsx), puis Entree : 
set /p AN=Annee du premier mois (ex. 2026) : 
set K=
set /p K=Liste des codes (export CSV de la table des codes, ou Entree pour aucune) : 
if defined K (%PY% convertir_grille.py %F% --annee %AN% --codes %K% --sortie sortie) else (%PY% convertir_grille.py %F% --annee %AN% --sortie sortie)
echo Les fichiers sont dans le dossier scripts\sortie
goto menu
:quatre
set /p F=Glissez ici le modele .grist, puis Entree : 
%PY% modeles_import.py %F% modeles_import
echo Les fichiers sont dans le dossier scripts\modeles_import
goto menu
:cinq
set /p F=Glissez ici le fichier .grist, puis Entree : 
%PY% inspecter_grist.py %F%
goto menu
:six
set /p S=Adresse de Grist (ex. https://grist.exemple.fr) : 
set /p D=Identifiant du document : 
set /p GRIST_API_KEY=Cle d'API : 
set /p F=Glissez ici le fichier CSV, puis Entree : 
set /p T=Table de destination (ex. Agents) : 
%PY% importer_grist.py --serveur %S% --doc %D% --import %F%=%T% --simulation || goto finsix
set O=
set /p O=Simulation reussie. Ecrire pour de bon ? (oui/non) 
if /i "%O%"=="oui" %PY% importer_grist.py --serveur %S% --doc %D% --import %F%=%T%
:finsix
set GRIST_API_KEY=
goto menu
:sept
set /p G=Glissez ici le modele .grist, puis Entree : 
set /p D=Glissez ici le dossier des fichiers CSV a importer, puis Entree : 
set D=%D:"=%
if exist "%D%\import_pret\correspondances.csv" (
  copy /y "%D%\import_pret\correspondances.csv" "%D%\import_pret\correspondances-precedentes.csv" >nul
  %PY% preparer_import.py %G% "%D%" --sortie "%D%\import_pret" --correspondances "%D%\import_pret\correspondances-precedentes.csv"
) else (
  %PY% preparer_import.py %G% "%D%" --sortie "%D%\import_pret"
)
echo Rapport : "%D%\import_pret\rapport.md" (sans donnees). Decisions a prendre : correspondances.csv, puis relancez le choix 7.
goto menu
:huit
set /p G=Glissez ici la copie modifiee (.grist), puis Entree : 
set M=
set /p M=Comparer avec un fichier de la base (f) ou travailler sur la base en service (s) ? 
if /i "%M%"=="f" (
  set /p B=Glissez ici la base telechargee (.grist), puis Entree : 
  goto huitf
)
set /p S=Adresse de Grist (ex. https://grist.exemple.fr) : 
set /p D=Identifiant du document : 
set /p GRIST_API_KEY=Cle d'API : 
%PY% reporter_evolutions.py %G% --serveur %S% --doc %D% --sortie evolutions || goto finhuit
set O=
set /p O=Simulation faite. Appliquer pour de bon ? (oui/non) 
if /i "%O%"=="oui" %PY% reporter_evolutions.py %G% --serveur %S% --doc %D% --sortie evolutions --appliquer
:finhuit
set GRIST_API_KEY=
echo Plan : scripts\evolutions\plan-evolutions.md (sans donnees).
goto menu
:huitf
%PY% reporter_evolutions.py %G% --base %B% --sortie evolutions
echo Plan : scripts\evolutions\plan-evolutions.md (sans donnees).
goto menu
:neuf
set /p D=Code du departement (ex. 45, 2A, 974) : 
set /p W=Glissez ici le widget a equiper (indicateurs.html, statistiques.html ou carte-seances.html), puis Entree : 
%PY% preparer_territoire.py --dep %D% --widget %W%
goto menu
