@echo off
rem Double-click this file to start StudyMate AI.
rem The first run sets everything up. Later runs start the app straight away.
setlocal
title StudyMate AI
cd /d "%~dp0"
set "VENV_PY=.venv\Scripts\python.exe"
set "VERSION_CHECK=import sys; sys.exit(sys.version_info < (3, 11))"

echo.
echo  StudyMate AI
echo  ------------
echo.

rem ----- 1. Is the private Python folder (.venv) ready? -----
if not exist "%VENV_PY%" goto find_python
"%VENV_PY%" -c "%VERSION_CHECK%" >nul 2>nul
if errorlevel 1 goto find_python
goto check_packages

:find_python
set "PY=py -3"
%PY% -c "%VERSION_CHECK%" >nul 2>nul
if not errorlevel 1 goto make_venv
set "PY=python"
%PY% -c "%VERSION_CHECK%" >nul 2>nul
if not errorlevel 1 goto make_venv
echo  Python 3.11 or newer was not found on this computer.
echo.
echo  1. Download it from https://www.python.org/downloads/
echo  2. In the installer, tick "Add python.exe to PATH", then click Install Now.
echo  3. Double-click start.bat again.
goto failed

:make_venv
echo  First-time setup, step 1 of 2: preparing Python...
%PY% -m venv --clear .venv
if errorlevel 1 (
  echo.
  echo  Python could not create the .venv folder. Read the message above.
  goto failed
)

rem ----- 2. Are the packages installed? -----
:check_packages
"%VENV_PY%" -c "import flask, dotenv, google.genai, pypdf" >nul 2>nul
if not errorlevel 1 goto check_env
echo  First-time setup, step 2 of 2: installing packages.
echo  This needs internet and can take a few minutes. Please wait...
echo.
"%VENV_PY%" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 (
  echo.
  echo  The packages could not be installed. Check your internet connection,
  echo  then double-click start.bat again.
  goto failed
)

rem ----- 3. Is there a .env file with a key in it? -----
:check_env
if not exist ".env" copy ".env.example" ".env" >nul
if not exist ".env" (
  echo  The .env file could not be created. Check that .env.example is in this folder.
  goto failed
)

:check_key
"%VENV_PY%" -c "import app, sys; sys.exit(0 if app.ai_service.is_configured() else 3)"
if errorlevel 4 goto app_error
if errorlevel 3 goto ask_key
if errorlevel 1 goto app_error
goto run

:ask_key
echo.
echo  Your Gemini API key is needed. Two windows are opening:
echo.
echo  1. In the browser, sign in to Google AI Studio, create a key and copy it.
echo  2. In Notepad, replace  replace_with_your_key  with your key.
echo     Press Ctrl + S to save, then close Notepad.
echo.
start "" "https://aistudio.google.com/apikey"
start "" notepad.exe ".env"
echo  When you have saved the file, come back to this window.
pause
goto check_key

rem ----- 4. Start the app. Open the browser when the app answers. -----
:run
"%VENV_PY%" open_browser.py --if-running
if not errorlevel 1 (
  echo  StudyMate AI is already running. It has been opened in your browser.
  echo  To restart it, close the other StudyMate AI window first.
  echo.
  pause
  exit /b 0
)
echo.
echo  Starting. Your browser will open http://127.0.0.1:5000 in a few seconds.
echo  Keep this window open while you use the app. Close it to stop the app.
echo.
start "" /b "%VENV_PY%" open_browser.py
"%VENV_PY%" app.py

:app_error
echo.
echo  StudyMate AI has stopped. If you see an error above, take a screenshot of it.

:failed
echo.
pause
exit /b 1
