Write-Host "==============================================================="
Write-Host " MYSTICONNECT DISCORD BOT - VOICE RECOGNITION INSTALLER"
Write-Host "==============================================================="
Write-Host ""

$CurrentLocation = Get-Location
Write-Host "Working directory: $CurrentLocation"
Write-Host ""

Write-Host "Checking for Python..."
try {
    $PythonVersion = (python --version 2>&1)
    Write-Host "[SUCCESS] Python found: $PythonVersion"
} 
catch {
    Write-Host "[ERROR] Python not found."
    Write-Host "Please install Python from https://www.python.org/downloads/"
    Write-Host "and make sure it's added to your PATH."
    Exit 1
}

Write-Host ""
Write-Host "Installing voice recognition packages..."
python -m pip install --upgrade pip
python -m pip install pvporcupine
python -m pip install openai-whisper
python -m pip install elevenlabs
python -m pip install langchain langchain-openai

Write-Host ""
Write-Host "==============================================================="
Write-Host " VOICE RECOGNITION PACKAGES INSTALLED SUCCESSFULLY"
Write-Host "==============================================================="
Write-Host ""
Write-Host "You can now run the bot components:"
Write-Host "1. RUN_NODE_BOT.ps1"
Write-Host "2. RUN_PYTHON_AUDIO.ps1" 
Write-Host "3. RUN_DISCORD_BOT.ps1"
Write-Host ""
Write-Host "Or run all at once with CORE_START_ALL.ps1"
Write-Host ""

Write-Host "Press any key to continue..."
$Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown") | Out-Null 