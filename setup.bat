@echo off
REM Setup script for Label Conflict Detection System (Windows)

echo ==========================================
echo Label Conflict Detection System - Setup
echo ==========================================
echo.

REM Check Python installation
echo Checking Python installation...
where python >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo Error: Python is not installed. Please install Python 3.7 or higher.
    exit /b 1
)

REM Get Python version
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo Found Python version: %PYTHON_VERSION%

REM Verify Python version (basic check)
python -c "import sys; exit(0 if sys.version_info >= (3, 7) else 1)"
if %ERRORLEVEL% NEQ 0 (
    echo Error: Python 3.7 or higher is required.
    exit /b 1
)

echo [OK] Python version is compatible
echo.

REM Install dependencies
echo Installing dependencies...
if exist requirements.txt (
    python -m pip install --upgrade pip
    python -m pip install -r requirements.txt
    echo [OK] Dependencies installed
) else (
    echo [WARNING] requirements.txt not found, skipping dependency installation
)
echo.

REM Create output directories
echo Creating output directories...
if not exist output mkdir output
if not exist reports mkdir reports
echo [OK] Output directories created
echo.

REM Run tests
echo Running test suite...
python test_conflict_analyzer.py
if %ERRORLEVEL% EQU 0 (
    echo.
    echo [OK] All tests passed successfully!
) else (
    echo.
    echo [WARNING] Some tests failed. Please review the output above.
)
echo.

REM Create sample run script
echo Creating sample run script...
(
echo @echo off
echo REM Sample script to run conflict analysis
echo.
echo echo Running conflict analysis on tickets_label.jsonl...
echo python conflict_analyzer.py tickets_label.jsonl --output output\analyzed_results.jsonl --conflicts-only output\conflicts_only.jsonl --summary output\analysis_summary.json
echo.
echo echo.
echo echo Analysis complete! Check the output directory for results.
) > run_analysis.bat

echo [OK] Sample run script created: run_analysis.bat
echo.

echo ==========================================
echo Setup Complete!
echo ==========================================
echo.
echo Next steps:
echo 1. Place your input data in the current directory
echo 2. Run analysis: run_analysis.bat
echo    Or manually: python conflict_analyzer.py ^<input_file^>
echo 3. View results in the output directory
echo.
echo For Docker usage:
echo 1. Build image: docker build -t conflict-analyzer .
echo 2. Run analysis: docker run -v %cd%:/app/data conflict-analyzer python conflict_analyzer.py /app/data/tickets_label.jsonl
echo.

pause
