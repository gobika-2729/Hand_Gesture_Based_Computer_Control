@echo off
title Hand Gesture Controller Server
echo ==================================================
echo Starting Touchless Computer Controller...
echo ==================================================

:: Navigate to the exact folder where this batch file is located
cd /d "%~dp0"

:: Activate the virtual environment
call venv\Scripts\activate

:: Open the default web browser to the localhost address
start http://localhost:5000

:: Run the Flask application
python app.py

:: Keep the window open if the server crashes
pause