@echo off
setlocal
title Euler explicito - Streamlit
pushd "%~dp0" || goto :error_carpeta

if not exist ".venv\Scripts\python.exe" (
    echo Preparando el entorno de Python...
    python -m venv .venv
    if errorlevel 1 goto :error
)

".venv\Scripts\python.exe" -c "import streamlit, numpy, pandas, plotly" >nul 2>&1
if errorlevel 1 (
    echo Instalando las dependencias de la app...
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 goto :error
)

echo Iniciando la app de Euler explicito...
".venv\Scripts\python.exe" -m streamlit run app.py --server.address 127.0.0.1 --server.headless false --server.showEmailPrompt false
if errorlevel 1 goto :error

popd
exit /b 0

:error
popd
:error_carpeta
echo.
echo No se pudo iniciar la app. Revisa el mensaje anterior.
pause
exit /b 1
