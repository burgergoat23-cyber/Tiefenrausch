@echo off
REM ARGUS starten (Doppelklick). Beim ersten Mal werden die Bibliotheken installiert.
cd /d "%~dp0"
chcp 65001 >nul
if not exist ".venv\Scripts\python.exe" (
    echo Erster Start: richte ARGUS ein ...
    py -3.12 -m venv .venv 2>nul || python -m venv .venv
    if errorlevel 1 (
        echo Python 3.12 wurde nicht gefunden. Bitte von https://www.python.org installieren.
        pause
        exit /b 1
    )
    ".venv\Scripts\python.exe" -m pip install --upgrade pip >nul
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
)
title ARGUS
".venv\Scripts\python.exe" -m argus %*
if errorlevel 1 pause
