@echo off
REM Usage: run_tests.bat "C:\path\to\python.exe"
if "%1" == "" (
  set PY=python
) else (
  set PY=%~1
)
%PY% -m pip install -r requirements.txt
%PY% -m pytest -q --maxfail=1 --junitxml=test-results.xml || (echo Tests failed && exit /b 1)
echo Tests passed
exit /b 0
