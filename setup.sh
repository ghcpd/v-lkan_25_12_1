@echo off
REM Setup virtualenv on Windows and install requirements
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt

echo Setup complete. Use .venv\Scripts\activate to activate the virtual environment.
