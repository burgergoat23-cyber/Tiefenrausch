@echo off
REM Baut dist\argus.exe (Doppelklick). Vorher einmal start.bat ausfuehren.
cd /d "%~dp0"
chcp 65001 >nul
if not exist ".venv\Scripts\python.exe" (
    echo Bitte zuerst start.bat einmal ausfuehren.
    pause
    exit /b 1
)
".venv\Scripts\python.exe" -m pip install pyinstaller
".venv\Scripts\python.exe" tools\modulliste.py
".venv\Scripts\python.exe" -m PyInstaller --noconfirm --clean --onefile --console --name argus ^
    --collect-submodules argus ^
    --collect-data textual ^
    --collect-submodules phonenumbers ^
    --collect-binaries zxingcpp ^
    --exclude-module scipy --exclude-module pytest --exclude-module tkinter ^
    exe_start.py
if errorlevel 1 (
    echo Bau fehlgeschlagen.
    pause
    exit /b 1
)
if exist keys\secret.txt (
    if not exist dist\keys mkdir dist\keys
    copy /y keys\secret.txt dist\keys\secret.txt >nul
)
echo.
echo Selbsttest der fertigen .exe:
dist\argus.exe --selbsttest
echo.
echo Fertig: dist\argus.exe   (Ordner "keys" neben der .exe lassen, sonst kein VIP)
pause
