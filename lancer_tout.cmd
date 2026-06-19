@echo off
setlocal
cd /d "%~dp0"

echo.
echo [UTI] Lancement du simulateur et du dashboard.
echo [UTI] Dashboard: http://localhost:8501
echo.

start "UTI Simulateur" cmd /k "%~dp0lancer_simulateur.cmd"
timeout /t 2 /nobreak > nul
start "UTI Dashboard 8501" cmd /k "%~dp0lancer_dashboard_8501.cmd"
