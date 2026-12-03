@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

if exist ".venv\Scripts\python.exe" goto :use_venv

where py >nul 2>nul
if not errorlevel 1 (
    set "PY_LAUNCHER=py -3"
) else (
    where python >nul 2>nul
    if not errorlevel 1 set "PY_LAUNCHER=python"
)

if defined PY_LAUNCHER (
    %PY_LAUNCHER% -c "import sys; raise SystemExit(0 if sys.version_info >= (3,10) else 1)" >nul 2>nul
    if errorlevel 1 set "PY_LAUNCHER="
)

if not defined PY_LAUNCHER (
    for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*") do (
        if exist "%%~D\python.exe" set "PY_LAUNCHER="%%~D\python.exe""
    )
)

if not defined PY_LAUNCHER (
    echo No se encontró Python 3.10 o posterior. Instala Python y vuelve a ejecutar este archivo.
    pause
    exit /b 1
)

%PY_LAUNCHER% -c "import sys; raise SystemExit(0 if sys.version_info >= (3,10) else 1)" >nul 2>nul
if errorlevel 1 (
    echo Se requiere Python 3.10 o posterior.
    pause
    exit /b 1
)

echo Preparando el entorno virtual...
%PY_LAUNCHER% -m venv .venv
if errorlevel 1 goto :error

:use_venv
set "PYTHON=%CD%\.venv\Scripts\python.exe"
"%PYTHON%" -c "import sys; raise SystemExit(0 if sys.version_info >= (3,10) else 1)" >nul 2>nul
if errorlevel 1 (
    echo El entorno virtual requiere Python 3.10 o posterior. Vuelve a crearlo con una versión compatible.
    pause
    exit /b 1
)

"%PYTHON%" -c "import flask" >nul 2>nul
if errorlevel 1 (
    echo Instalando las dependencias de HabitTrack...
    "%PYTHON%" -m pip install -r requirements.txt
    if errorlevel 1 goto :error
)

"%PYTHON%" run_web.py
if errorlevel 1 goto :error
exit /b 0

:error
echo HabitTrack no pudo iniciarse. Revisa el mensaje anterior.
pause
exit /b 1