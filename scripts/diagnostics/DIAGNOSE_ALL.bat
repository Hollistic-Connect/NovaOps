@echo off
SETLOCAL EnableDelayedExpansion

echo =============================================
echo  MYSTICONNECT AI - COMPREHENSIVE DIAGNOSTICS
echo =============================================
echo.
echo This script will perform comprehensive diagnostics
echo on all MystiConnect AI components.
echo.
echo Press any key to start diagnostics...
pause > nul

:: Set working directory to script location
cd /d "%~dp0"

:: Create logs directory if it doesn't exist
if not exist "logs" mkdir logs

:: Output file
set DIAG_LOG=logs\diagnostic_report.txt
echo MystiConnect AI - Diagnostic Report > %DIAG_LOG%
echo Generated: %date% %time% >> %DIAG_LOG%
echo ======================================== >> %DIAG_LOG%
echo. >> %DIAG_LOG%

:: ----------------------------------------
:: Check System Environment
:: ----------------------------------------
echo [1/7] Checking system environment...
echo. >> %DIAG_LOG%
echo SYSTEM ENVIRONMENT >> %DIAG_LOG%
echo ------------------ >> %DIAG_LOG%
echo OS: %OS% >> %DIAG_LOG%
ver >> %DIAG_LOG%
echo User: %USERNAME% >> %DIAG_LOG%
echo Path: %CD% >> %DIAG_LOG%
echo. >> %DIAG_LOG%

:: ----------------------------------------
:: Check Python Installation
:: ----------------------------------------
echo [2/7] Checking Python installation...
echo PYTHON INSTALLATION >> %DIAG_LOG%
echo ------------------- >> %DIAG_LOG%

where python >nul 2>&1
if %errorLevel% EQU 0 (
    for /f "tokens=*" %%i in ('python --version 2^>^&1') do (
        echo %%i >> %DIAG_LOG%
        echo Python found: %%i
    )
) else (
    echo Python not found in PATH >> %DIAG_LOG%
    echo Python not found in PATH
)

echo. >> %DIAG_LOG%

:: ----------------------------------------
:: Check Node.js Installation
:: ----------------------------------------
echo [3/7] Checking Node.js installation...
echo NODE.JS INSTALLATION >> %DIAG_LOG%
echo -------------------- >> %DIAG_LOG%

where node >nul 2>&1
if %errorLevel% EQU 0 (
    for /f "tokens=*" %%i in ('node --version 2^>^&1') do (
        echo Node.js version: %%i >> %DIAG_LOG%
        echo Node.js found: %%i
    )
) else (
    echo Node.js not found in PATH >> %DIAG_LOG%
    echo Node.js not found in PATH
)

echo. >> %DIAG_LOG%

:: ----------------------------------------
:: Check Python Dependencies
:: ----------------------------------------
echo [4/7] Checking Python dependencies...
echo PYTHON DEPENDENCIES >> %DIAG_LOG%
echo -------------------- >> %DIAG_LOG%

python -c "import sys; print('Python executable: ' + sys.executable)" >> %DIAG_LOG% 2>&1
python -c "import sys; print('Python version: ' + sys.version)" >> %DIAG_LOG% 2>&1
echo. >> %DIAG_LOG%

echo Required packages: >> %DIAG_LOG%
echo nextcord, websockets, numpy, wavio, speech_recognition >> %DIAG_LOG%
echo. >> %DIAG_LOG%

python -c "import pkg_resources; print('Installed packages:')" >> %DIAG_LOG% 2>&1
python -c "import pkg_resources; [print(f'  {d.project_name}=={d.version}') for d in pkg_resources.working_set]" >> %DIAG_LOG% 2>&1
echo. >> %DIAG_LOG%

:: Check for specific required packages
echo Individual package check: >> %DIAG_LOG%
python -c "import nextcord; print('✓ nextcord: ' + nextcord.__version__)" >> %DIAG_LOG% 2>nul || echo "✗ nextcord: Not installed" >> %DIAG_LOG%
python -c "import websockets; print('✓ websockets: ' + websockets.__version__)" >> %DIAG_LOG% 2>nul || echo "✗ websockets: Not installed" >> %DIAG_LOG%
python -c "import numpy; print('✓ numpy: ' + numpy.__version__)" >> %DIAG_LOG% 2>nul || echo "✗ numpy: Not installed" >> %DIAG_LOG%
python -c "import wavio; print('✓ wavio: ' + wavio.__version__)" >> %DIAG_LOG% 2>nul || echo "✗ wavio: Not installed" >> %DIAG_LOG%
python -c "import speech_recognition; print('✓ speech_recognition: ' + speech_recognition.__version__)" >> %DIAG_LOG% 2>nul || echo "✗ speech_recognition: Not installed" >> %DIAG_LOG%
echo. >> %DIAG_LOG%

:: ----------------------------------------
:: Check Node.js Dependencies
:: ----------------------------------------
echo [5/7] Checking Node.js dependencies...
echo NODE.JS DEPENDENCIES >> %DIAG_LOG%
echo -------------------- >> %DIAG_LOG%

if exist "novaops-discord\package.json" (
    echo package.json found >> %DIAG_LOG%
    type "novaops-discord\package.json" >> %DIAG_LOG%
    echo. >> %DIAG_LOG%
    
    if exist "novaops-discord\node_modules" (
        echo node_modules directory exists >> %DIAG_LOG%
        
        :: Check if ws module exists
        if exist "novaops-discord\node_modules\ws" (
            echo ✓ ws module installed >> %DIAG_LOG%
        ) else (
            echo ✗ ws module not installed >> %DIAG_LOG%
        )
    ) else (
        echo node_modules directory not found >> %DIAG_LOG%
        echo Node modules not installed
    )
) else (
    echo package.json not found >> %DIAG_LOG%
    echo package.json not found
)

echo. >> %DIAG_LOG%

:: ----------------------------------------
:: Check Port Availability
:: ----------------------------------------
echo [6/7] Checking port availability...
echo PORT AVAILABILITY >> %DIAG_LOG%
echo ---------------- >> %DIAG_LOG%

:: Check if port 6789 is in use
netstat -ano | findstr :6789 | findstr LISTENING > temp_ports.txt
set /p PORTS=<temp_ports.txt
if not "!PORTS!"=="" (
    echo Port 6789 is in use >> %DIAG_LOG%
    echo Processes using port 6789: >> %DIAG_LOG%
    echo !PORTS! >> %DIAG_LOG%
    echo Port 6789 is already in use by another process
) else (
    echo ✓ Port 6789 is available >> %DIAG_LOG%
    echo Port 6789 is available
)
echo. >> %DIAG_LOG%

:: ----------------------------------------
:: Check Discord Token
:: ----------------------------------------
echo [7/7] Checking Discord token...
echo DISCORD TOKEN >> %DIAG_LOG%
echo ------------- >> %DIAG_LOG%

:: Run Python script to check token
if exist "novaops-discord\utils\settings.json" (
    echo settings.json found >> %DIAG_LOG%
    
    :: Don't write actual token to log file for security
    python test_token.py > temp_token_check.txt 2>&1
    type temp_token_check.txt
    echo Token check performed (see output above) >> %DIAG_LOG%
) else (
    echo settings.json not found >> %DIAG_LOG%
    echo Discord settings file not found
)

echo. >> %DIAG_LOG%

:: ----------------------------------------
:: Final Report
:: ----------------------------------------
echo.
echo Diagnostics complete.
echo Detailed report saved to: %DIAG_LOG%
echo.
echo Potential issues:
echo -----------------
echo 1. Check if Discord token is valid
echo 2. Ensure port 6789 is not in use by another application
echo 3. Verify all Python and Node.js dependencies are installed
echo 4. Make sure no firewall or antivirus is blocking connections
echo.
echo Next steps:
echo -----------
echo 1. Run TEST_WEBSOCKET.bat to verify WebSocket communication
echo 2. Run INSTALL_CORE_DEPS.bat if any dependencies are missing
echo 3. Run RUN_STABLE.bat with added logging for better diagnostics
echo.
echo Press any key to exit...
pause > nul

:: Clean up temporary files
if exist temp_ports.txt del temp_ports.txt
if exist temp_token_check.txt del temp_token_check.txt

ENDLOCAL 