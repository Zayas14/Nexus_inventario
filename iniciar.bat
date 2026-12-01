@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe py -m venv .venv
if errorlevel 1 goto error
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto error
.venv\Scripts\python.exe manage.py makemigrations productos
if errorlevel 1 goto error
.venv\Scripts\python.exe manage.py migrate
if errorlevel 1 goto error
.venv\Scripts\python.exe manage.py preparar_nexus
if errorlevel 1 goto error
echo Si es la primera vez, crea tu administrador ahora.
choice /C SN /M "Crear administrador"
if errorlevel 2 goto servidor
.venv\Scripts\python.exe manage.py createsuperuser
if errorlevel 1 goto error
:servidor
echo Abre http://127.0.0.1:8000/
.venv\Scripts\python.exe manage.py runserver
pause
exit /b
:error
echo Error durante la instalacion. Revisa el mensaje anterior.
pause
