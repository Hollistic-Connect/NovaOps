Write-Host "=============================================================" -ForegroundColor Green
Write-Host " MYSTICONNECT DISCORD BOT - PYTHON AUDIO SERVER" -ForegroundColor Green
Write-Host "=============================================================" -ForegroundColor Green
Write-Host ""

# Get current directory
$currentDir = $PSScriptRoot
Write-Host "Working directory: $currentDir"
Write-Host ""

# Start the Python audio server
Write-Host "Starting Python audio server..."
Set-Location "$currentDir\novaops-discord"
Start-Process -FilePath "cmd.exe" -ArgumentList "/k", "py", "listener/audio_server.py" -WindowStyle Normal

Write-Host "Python audio server started in a separate window."
Write-Host ""
Write-Host "Press any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown") 