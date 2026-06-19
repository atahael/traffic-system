@echo off
setlocal
cd /d "%~dp0"

set "SIM_VEHICLE_COUNT=10000"
set "SIM_INITIAL_VEHICLES=2"
set "SIM_VEHICLE_GROWTH_PER_SECOND=3"
set "SIM_EVENTS_PER_SECOND=30"
set "SIM_BATCH_SIZE=2000"
set "SIM_TICK_MS=100"
set "DASH_REFRESH_MS=1000"

echo.
echo [UTI] Simulateur temps reel
echo [UTI] Depart: %SIM_INITIAL_VEHICLES% voitures, +%SIM_VEHICLE_GROWTH_PER_SECOND% voiture(s)/s, max %SIM_VEHICLE_COUNT%.
echo [UTI] Laisse cette fenetre ouverte pendant la demo.
echo [UTI] Les graphes du dashboard se mettent a jour toutes les %DASH_REFRESH_MS% ms.
echo.

".\.venv\Scripts\python.exe" -m traffic_system.simulator.simulate
