@echo off
title Smart Public Complaint Management
cd /d "%~dp0"

rem First time only: create the virtual environment and install Flask
if not exist "venv\Scripts\activate.bat" (
    echo First-time setup: installing, please wait...
    python -m venv venv
    call venv\Scripts\activate.bat
    pip install -r requirements.txt
) else (
    call venv\Scripts\activate.bat
)

rem Open the browser 3 seconds later, once the server is ready
start "" cmd /c "timeout /t 3 /nobreak >/dev/null & start http://127.0.0.1:5000"

echo.
echo  Keep this window open while you use the platform.
echo  Close it (or press Ctrl+C) to stop the website.
echo.
python app.py

rem If the server stops with an error, keep the window open so you can read it
pause
