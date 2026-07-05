@echo off
cd /d "%~dp0"

echo Installiere fehlende Abhaengigkeiten, falls noetig...
py -3 -m pip install -r requirements.txt

echo.
echo Starte moderne Wetter-AI-App...
py -3 gui_app.py
