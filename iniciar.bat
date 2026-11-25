@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Criando ambiente virtual...
  py -m venv .venv
  if errorlevel 1 goto erro
)
call ".venv\Scripts\activate.bat"
echo Instalando ou conferindo dependencias...
py -m pip install -r requirements.txt
if errorlevel 1 goto erro
echo.
echo Abrindo Estoque Facil em http://127.0.0.1:8000
py run.py
goto fim
:erro
echo Ocorreu um erro. Confira se o Python esta instalado e tente novamente.
pause
:fim
