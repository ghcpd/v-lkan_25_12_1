@echo off
REM Usage: extract_conflicts.bat input.jsonl output.jsonl "C:\path\to\python.exe"
if "%3" == "" (
  set PY=python
) else (
  set PY=%~3
)
%PY% -m conflict_detector.cli extract --input %1 --output %2
