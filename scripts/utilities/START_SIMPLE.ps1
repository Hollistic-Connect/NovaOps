Write-Host "==============================================================="
Write-Host " MYSTICONNECT DISCORD BOT - SIMPLE START"
Write-Host "==============================================================="
Write-Host ""

$currentDir = Get-Location
Write-Host "Working directory: $currentDir"
Write-Host ""

# Create logs directory if it doesn't exist
if (-not (Test-Path "novaops-discord\logs")) {
    New-Item -ItemType Directory -Path "novaops-discord\logs" -Force | Out-Null
    Write-Host "Created logs directory"
}

# Try to run the Discord bot
Write-Host "Starting Discord bot..."
Write-Host ""
try {
    Set-Location -Path "novaops-discord"
    Start-Process "cmd.exe" -ArgumentList "/c python bot.py" -NoNewWindow
    Set-Location -Path $currentDir
    Write-Host "Discord bot started successfully!"
} catch {
    Write-Host "Error starting Discord bot: $_" -ForegroundColor Red
    Set-Location -Path $currentDir
}

Write-Host ""
Write-Host "==============================================================="
Write-Host " DISCORD BOT SHOULD BE ONLINE"
Write-Host "==============================================================="
Write-Host ""
Write-Host "If you don't see the bot come online in Discord,"
Write-Host "check your Discord token in novaops-discord/utils/settings.json"
Write-Host ""
Write-Host "Press any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown") 