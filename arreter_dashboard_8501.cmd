@echo off
setlocal
cd /d "%~dp0"

echo.
echo [UTI] Arret du dashboard sur le port 8501...
set "FOUND=0"
for /f "tokens=5" %%P in ('netstat -ano ^| findstr ":8501" ^| findstr "LISTENING"') do (
    set "FOUND=1"
    echo [UTI] Arret PID %%P
    taskkill /PID %%P /F
)

if "%FOUND%"=="0" echo [UTI] Aucun dashboard actif sur 8501.
echo.
