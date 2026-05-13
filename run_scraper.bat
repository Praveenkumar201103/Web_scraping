@echo off
echo Killing existing Chrome...
taskkill /F /IM chrome.exe /T >nul 2>&1
timeout /t 3 /nobreak >nul

echo Launching Chrome with debug port...
start "" "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --user-data-dir="C:\chrome-debug"

echo Waiting for Chrome to initialize...
timeout /t 6 /nobreak >nul

echo Running scraper...
cd /d "P:\Versuni Case Study\webscraping"
C:\Users\prave\anaconda3\python.exe bol_scraper.py

echo.
echo Scraper finished. You can close this window.
cmd /k
