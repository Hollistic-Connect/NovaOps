Write-Host "=============================================================" -ForegroundColor Green
Write-Host " MYSTICONNECT DISCORD BOT - NODE.JS COMPONENT" -ForegroundColor Green
Write-Host "=============================================================" -ForegroundColor Green
Write-Host ""

# Get current directory
$currentDir = $PSScriptRoot
Write-Host "Working directory: $currentDir"
Write-Host ""

# Kill any processes using port 6789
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

# Start the Node.js bot
Write-Host "Starting Node.js audio bot..."
Set-Location "$currentDir\novaops-discord"
Start-Process -FilePath "cmd.exe" -ArgumentList "/k", "node", "node_audio_bot.js" -WindowStyle Normal

Write-Host "Node.js bot started in a separate window."
Write-Host ""
Write-Host "Press any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown") 