@echo off
call venv\Scripts\activate
set CLOUD_PROVIDER=Azure
python cloud_instances/instance_app.py