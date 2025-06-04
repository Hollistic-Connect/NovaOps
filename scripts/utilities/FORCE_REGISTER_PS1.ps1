Write-Host "=============================================================" -ForegroundColor Green
Write-Host " MYSTICONNECT DISCORD BOT - FORCE COMMAND REGISTRATION" -ForegroundColor Green
Write-Host "=============================================================" -ForegroundColor Green
Write-Host ""

# Get current directory
$currentDir = $PSScriptRoot
Write-Host "Working directory: $currentDir"
Write-Host ""

# Kill existing Node.js processes
Write-Host "Killing existing Node.js processes..."
Get-Process | Where-Object { $_.MainWindowTitle -like "*NOVAOPS NODE*" } | ForEach-Object { 
    Write-Host "Closing $($_.ProcessName) (PID: $($_.Id))..."
    $_ | Stop-Process -Force -ErrorAction SilentlyContinue 
}
Write-Host ""

# Start Node.js bot with force command register flag
Write-Host "Starting Node.js bot with force command register flag..."
Set-Location "$currentDir\novaops-discord"
Start-Process -FilePath "cmd.exe" -ArgumentList "/k", "node", "node_audio_bot.js", "--force-command-register" -WindowStyle Normal
Set-Location $currentDir
Write-Host ""

Write-Host "=============================================================" -ForegroundColor Green
Write-Host " COMMAND REGISTRATION STARTED" -ForegroundColor Green  
Write-Host "=============================================================" -ForegroundColor Green
Write-Host ""
Write-Host "The bot will register commands with Discord."
Write-Host "This process takes a few seconds to complete."
Write-Host ""
Write-Host "After registration completes, restart the bot normally with:"
Write-Host "  - ./RUN_NODE_PS1.ps1"
Write-Host "  - ./RUN_PYTHON_AUDIO_PS1.ps1"
Write-Host "  - ./RUN_DISCORD_BOT_PS1.ps1"
Write-Host ""
Write-Host "Press any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown") 