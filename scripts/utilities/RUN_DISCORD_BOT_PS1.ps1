Write-Host "=============================================================" -ForegroundColor Green
Write-Host " MYSTICONNECT DISCORD BOT - MAIN DISCORD BOT" -ForegroundColor Green
Write-Host "=============================================================" -ForegroundColor Green
Write-Host ""

# Get current directory
$currentDir = $PSScriptRoot
Write-Host "Working directory: $currentDir"
Write-Host ""

# Start the main Discord bot
Write-Host "Starting main Discord bot..."
Set-Location "$currentDir\novaops-discord"
Start-Process -FilePath "cmd.exe" -ArgumentList "/k", "py", "bot.py" -WindowStyle Normal

Write-Host "Main Discord bot started in a separate window."
Write-Host ""
Write-Host "Press any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown") 