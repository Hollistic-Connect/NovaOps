@echo off
SETLOCAL EnableDelayedExpansion

echo =============================================
echo  MYSTICONNECT AI - SETUP AND RUN
echo =============================================
echo.
echo This script will:
echo 1. Fix the directory structure
echo 2. Clear any conflicting processes
echo 3. Install dependencies
echo 4. Run the system
echo.
echo Press any key to begin the setup process...
pause > nul

:: Set full paths to avoid any path issues
set WORKSPACE_DIR=%~dp0
cd %WORKSPACE_DIR%

:: Step 1: Fix directory structure
echo.
echo STEP 1: Fixing directory structure
echo ---------------------------------------------
call FIX_STRUCTURE.bat
if %errorLevel% NEQ 0 (
    echo [ERROR] Failed to fix directory structure
    echo Press any key to exit...
    pause > nul
    exit /b 1
)

:: Step 2: Clear ports
echo.
echo STEP 2: Clearing any conflicting processes
echo ---------------------------------------------
call CLEAR_PORTS.bat
if %errorLevel% NEQ 0 (
    echo [WARN] Failed to clear ports, but continuing...
)

:: Step 3: Install dependencies
echo.
echo STEP 3: Installing dependencies
echo ---------------------------------------------
call INSTALL_CORE_DEPS.bat
if %errorLevel% NEQ 0 (
    echo [ERROR] Failed to install dependencies
    echo Press any key to exit...
    pause > nul
    exit /b 1
)

:: Step 4: Run diagnostics
echo.
echo STEP 4: Running diagnostics
echo ---------------------------------------------
call DIAGNOSE.bat
echo.
echo Diagnostics complete. Even if there are warnings, we'll try to run the system.
echo.

:: Step 5: Run the system
echo.
echo STEP 5: Starting the system
echo ---------------------------------------------
echo.
echo About to start the MystiConnect AI system.
echo This will open three terminal windows:
echo - WebSocket Server
echo - Python Audio Server
echo - Discord Bot
echo.
echo Press any key to start the system...
pause > nul

call RUN_STABLE.bat

echo.
echo =============================================
echo Setup and run process complete.
echo.
echo If you have any issues, try the following:
echo 1. Close all windows and run SETUP_AND_RUN.bat again
echo 2. Check the log files in the logs directory
echo 3. Run as administrator
echo =============================================

ENDLOCAL 