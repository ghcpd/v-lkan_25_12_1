@echo off
REM Setup environment for this repo
if "%1" == "" (
  set PY=python
) else (
  set PY=%~1
)
%PY% -m venv venv
call venv\Scripts\activate
%PY% -m pip install --upgrade pip
pip install -r requirements.txt
echo Setup complete (venv created under ./venv)