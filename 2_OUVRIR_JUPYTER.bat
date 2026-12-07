@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
title Projet 5 - Detection de fraude bancaire

if exist ".venv\Scripts\python.exe" goto venv_ok
set "PY="
for %%V in (3.13 3.12 3.11) do (
  if not defined PY (
    py -%%V -c "import sys" >nul 2>nul && set "PY=py -%%V"
  )
)
if not defined PY (
  python -c "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)" >nul 2>nul && set "PY=python"
)
if not defined PY (
  echo.
  echo  Python 3.11 ou plus recent est introuvable.
  echo  Installe Python 3.12 depuis https://www.python.org/downloads/
  echo  en cochant "Add python.exe to PATH", puis relance ce fichier.
  echo.
  pause
  exit /b 1
)
echo Creation de l'environnement Python du projet (.venv), une seule fois...
%PY% -m venv .venv || goto erreur
:venv_ok
echo Installation / verification des bibliotheques (la premiere fois : 2 a 5 minutes)...
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q --upgrade pip
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r requirements.txt || goto erreur

".venv\Scripts\python.exe" -m ipykernel install --sys-prefix --name projet5-fraude --display-name "Python (Projet 5)" >nul
echo Ouverture de Jupyter dans le navigateur (fermer cette fenetre pour l'arreter)...
".venv\Scripts\python.exe" -m notebook --notebook-dir="%~dp0."
exit /b 0
:erreur
echo.
echo  Une erreur s'est produite (voir le message ci-dessus).
pause
exit /b 1
