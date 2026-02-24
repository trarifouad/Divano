@echo off
REM Development environment setup script for Divano (Windows)

echo Setting up development environment for Divano...

REM Configure git to handle divergent branches
echo Configuring git settings...
git config pull.rebase false

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
) else (
    echo Virtual environment already exists.
)

REM Activate virtual environment and install dependencies
echo Installing dependencies...
if exist "requirements.txt" (
    call venv\Scripts\activate.bat
    pip install -r requirements.txt
) else (
    echo Warning: requirements.txt not found. Skipping dependency installation.
)

REM Check for .env file
if not exist ".env" (
    if exist ".env.example" (
        echo Copying .env.example to .env...
        copy .env.example .env
        echo Please edit .env with your configuration.
    ) else (
        echo Warning: No .env.example file found.
    )
) else (
    echo .env file already exists.
)

echo Setup complete! To activate the virtual environment, run:
echo   venv\Scripts\activate
echo Then run the application with:
echo   python main.py
pause
