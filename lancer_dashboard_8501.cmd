@echo off
setlocal
cd /d "%~dp0"

set "DASH_REFRESH_MS=1000"
set "LIVE_WINDOW_MINUTES=5"

REM --- UTI dashboard: realtime PostgreSQL data on port 8501 ---
set "FORCE_LIGHT_THEME=1"

echo.
echo [UTI] Dashboard Streamlit sur http://localhost:8501
echo [UTI] Verification du port 8501...
echo.

for /f "tokens=5" %%P in ('netstat -ano ^| findstr ":8501" ^| findstr "LISTENING"') do (
    echo [UTI] Ancien dashboard detecte sur 8501, arret PID %%P...
    taskkill /PID %%P /F > nul 2> nul
)

timeout /t 1 /nobreak > nul

echo [UTI] Ouverture sur http://localhost:8501
".\.venv\Scripts\streamlit.exe" run traffic_system\dashboard\app.py --server.port 8501 --server.headless true
