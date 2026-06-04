@echo off
setlocal EnableExtensions
chcp 65001 >nul
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
cd /d "%~dp0"

set "LOG=run_windows.log"
echo [%date% %time%] start > "%LOG%"
echo Working directory: %CD% >> "%LOG%"

echo Traffic card parser
echo Working directory: %CD%
echo Log file: %CD%\%LOG%
echo.

if exist ".venv\Scripts\python.exe" (
    set "PY=.venv\Scripts\python.exe"
) else (
    call :find_python
    if not defined PYBASE goto no_python
    echo Creating virtual environment...
    echo Creating virtual environment... >> "%LOG%"
    %PYBASE% -m venv .venv >> "%LOG%" 2>&1
    if errorlevel 1 goto failed
    set "PY=.venv\Scripts\python.exe"
)

echo Installing/checking dependencies. This may take a minute...
echo Installing/checking dependencies... >> "%LOG%"
"%PY%" -m pip install -r requirements.txt >> "%LOG%" 2>&1
if errorlevel 1 goto failed

echo.
echo Paste the shop URL, then press Enter.
echo Example: https://haokawx.lot-ml.com/ProductEn/Index/6193264caacec90b
echo.
"%PY%" -m traffic_card_parser.cli
if errorlevel 1 goto failed

echo.
echo Done.
pause
exit /b 0

:find_python
set "PYBASE="
py -3 --version >nul 2>&1
if not errorlevel 1 (
    set "PYBASE=py -3"
    exit /b 0
)
python --version >nul 2>&1
if not errorlevel 1 (
    set "PYBASE=python"
    exit /b 0
)
exit /b 0

:no_python
echo Python was not found. Install Python 3.10 or newer, then run this file again.
echo Python was not found. >> "%LOG%"
pause
exit /b 1

:failed
echo.
echo Run failed. Please send me this log file:
echo %CD%\%LOG%
echo.
echo Last log lines:
powershell -NoProfile -Command "if (Test-Path '%LOG%') { Get-Content '%LOG%' -Tail 30 }"
pause
exit /b 1
