@echo off
title CloudEcho - Demo
call venv\Scripts\activate

REM Start Azure simulator in background on port 5003
start "Azure Sim" /min cmd /c "set CLOUD_PROVIDER=Azure && python cloud_instances/instance_app.py --port 5003"

REM Wait for sim to start
echo Starting Azure simulator...
timeout /t 3 /nobreak >nul

REM Run terminal load balancer
python terminal.py