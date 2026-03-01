@echo off
title Prompt Compressor — LLMLingua-2
echo.
echo  ⚡  Prompt Compressor — Starting...
echo.

cd /d "%~dp0"

:: Check if venv exists, create if not
if not exist "venv\Scripts\activate.bat" (
    echo [Setup] Creating virtual environment...
    python -m venv venv
    call venv\Scripts\activate.bat
    echo [Setup] Installing dependencies...
    pip install -r requirements.txt
) else (
    call venv\Scripts\activate.bat
)

echo.
echo  ✅  Server starting at http://localhost:8000
echo  📋  Ctrl+C to stop
echo.

:: Open browser after a short delay
start "" "http://localhost:8000"

:: Start the server
uvicorn server:app --host 127.0.0.1 --port 8000

pause
