Write-Host "=============================================================" -ForegroundColor Green
Write-Host " MYSTICONNECT DISCORD BOT - ALL COMPONENTS STARTER" -ForegroundColor Green
Write-Host "=============================================================" -ForegroundColor Green
Write-Host ""

# Get current directory
$currentDir = $PSScriptRoot
Write-Host "Working directory: $currentDir"
Write-Host ""

# Create required directories
Write-Host "Creating required directories..."
if (-not (Test-Path "$currentDir\novaops-discord\logs")) {
    New-Item -ItemType Directory -Path "$currentDir\novaops-discord\logs" -Force | Out-Null
}
if (-not (Test-Path "$currentDir\novaops-discord\temp\audio")) {
    New-Item -ItemType Directory -Path "$currentDir\novaops-discord\temp\audio" -Force | Out-Null
}
Write-Host ""

# Kill existing processes
Write-Host "Killing existing bot processes..."
Get-Process | Where-Object { $_.MainWindowTitle -like "*NOVAOPS*" } | ForEach-Object { 
    Write-Host "Closing $($_.ProcessName) (PID: $($_.Id))..."
    $_ | Stop-Process -Force -ErrorAction SilentlyContinue 
}

# Kill processes using port 6789
Write-Host "Checking if port 6789 is in use..."
$processes = Get-NetTCPConnection -LocalPort 6789 -ErrorAction SilentlyContinue
if ($processes) {
    foreach ($process in $processes) {
        $processId = $process.OwningProcess
        Write-Host "Closing process on port 6789 (PID: $processId)..."
        Stop-Process -Id $processId -Force -ErrorAction SilentlyContinue
    }
}
Write-Host "Port cleared."
Write-Host ""

# Start Node.js audio bot
Write-Host "1) Starting Node.js audio bot..."
Set-Location "$currentDir\novaops-discord"
Start-Process -FilePath "cmd.exe" -ArgumentList "/k", "node", "node_audio_bot.js" -WindowStyle Normal
Set-Location $currentDir
Write-Host "Done."
Write-Host ""

# Wait for initialization
Write-Host "2) Waiting 10 seconds for initialization..."
Start-Sleep -Seconds 10
Write-Host ""

# Start Python audio server
Write-Host "3) Starting Python audio server..."
Set-Location "$currentDir\novaops-discord"
Start-Process -FilePath "cmd.exe" -ArgumentList "/k", "py", "listener/audio_server.py" -WindowStyle Normal
Set-Location $currentDir
Write-Host "Done."
Write-Host ""

# Wait for initialization
Write-Host "4) Waiting 10 seconds for initialization..."
Start-Sleep -Seconds 10
Write-Host ""

# Start main Discord bot
Write-Host "5) Starting main Discord bot..."
Set-Location "$currentDir\novaops-discord"
Start-Process -FilePath "cmd.exe" -ArgumentList "/k", "py", "bot.py" -WindowStyle Normal
Set-Location $currentDir
Write-Host "Done."
Write-Host ""

Write-Host "=============================================================" -ForegroundColor Green
Write-Host " ALL COMPONENTS STARTED" -ForegroundColor Green  
Write-Host "=============================================================" -ForegroundColor Green
Write-Host ""
Write-Host "If any window closed immediately, there was an error."
Write-Host "To see what's happening, run the components one by one:"
Write-Host "- ./RUN_NODE_PS1.ps1"
Write-Host "- ./RUN_PYTHON_AUDIO_PS1.ps1"
Write-Host "- ./RUN_DISCORD_BOT_PS1.ps1"
Write-Host ""
Write-Host "Press any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown") 