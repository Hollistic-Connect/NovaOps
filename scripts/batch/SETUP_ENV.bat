@echo off
REM NovaOps Environment Setup Script
REM This script sets up the Python virtual environment for NovaOps

echo.
echo ===== NovaOps Environment Setup =====
echo.

REM Check Python installation
python --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ and try again
    pause
    exit /b 1
)

REM Create virtual environment
if exist novaops_env (
    echo Virtual environment already exists
    echo Delete it to create a fresh one? (Y/N)
    choice /c YN /m "Delete existing environment"
    if %ERRORLEVEL% EQU 1 (
        echo Removing existing environment...
        rmdir /s /q novaops_env
    ) else (
        echo Using existing environment
        goto :activate
    )
)

echo Creating virtual environment...
python -m venv novaops_env
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Failed to create virtual environment
    pause
    exit /b 1
)

echo Virtual environment created successfully

:activate
REM Activate the environment
echo Activating environment...
call novaops_env\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: Some dependencies could not be installed
    echo You may need to install them manually
) else (
    echo Dependencies installed successfully
)

echo.
echo ===== Environment Setup Complete =====
echo.
echo To activate the environment in a new terminal, run:
echo   call novaops_env\Scripts\activate.bat
echo.
echo To run NovaOps:
echo   START_NOVAOPS.bat
echo.
echo To run tests:
echo   RUN_TESTS.bat
echo.

REM Keep the environment active
cmd /k 