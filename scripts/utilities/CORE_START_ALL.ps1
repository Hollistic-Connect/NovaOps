Write-Host "==============================================================="
Write-Host " MYSTICONNECT DISCORD BOT - LAUNCHING ALL COMPONENTS"
Write-Host "==============================================================="
Write-Host ""

# Define colors for better visibility
$infoColor = "Cyan"
$successColor = "Green"
$errorColor = "Red"
$highlightColor = "Yellow"

# Function to check if a port is in use
function Test-PortInUse {
    param($port)
    $connections = netstat -ano | findstr ":$port"
    return $connections.Length -gt 0
}

# Change to the correct directory
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptPath
Write-Host "Working directory: $scriptPath" -ForegroundColor $infoColor

# Check if port 6789 is in use and kill if needed
if (Test-PortInUse 6789) {
    Write-Host "Port 6789 is in use. Attempting to clear..." -ForegroundColor $errorColor
    $connections = netstat -ano | findstr ":6789"
    foreach($line in $connections) {
        $parts = $line -split '\s+', 5
        if ($parts.Count -ge 5) {
            $pid = $parts[4]
            Write-Host "Killing process with PID: $pid" -ForegroundColor $highlightColor
            taskkill /PID $pid /F
        }
    }
}

# Check for settings.json
$settingsPath = "novaops-discord\utils\settings.json"
if (-not (Test-Path $settingsPath)) {
    Write-Host "WARNING: settings.json not found!" -ForegroundColor $errorColor
    Write-Host "Please ensure you have configured your Discord token in $settingsPath" -ForegroundColor $errorColor
}

# Start the Python audio server
Write-Host "`nStarting Python Audio Server..." -ForegroundColor $highlightColor
$audioServerProcess = Start-Process powershell -ArgumentList "-Command cd novaops-discord; python listener/audio_server.py" -PassThru -WindowStyle Normal

Start-Sleep -Seconds 3

# Start the Node.js Audio Bot
Write-Host "`nStarting Node.js Audio Bot..." -ForegroundColor $highlightColor
$nodeProcess = Start-Process powershell -ArgumentList "-Command cd novaops-discord; node node_audio_bot.js" -PassThru -WindowStyle Normal

Start-Sleep -Seconds 3

# Start the main Discord bot
Write-Host "`nStarting Main Discord Bot..." -ForegroundColor $highlightColor 
$botProcess = Start-Process powershell -ArgumentList "-Command cd novaops-discord; python bot.py" -PassThru -WindowStyle Normal

Write-Host "`n===============================================================" -ForegroundColor $successColor
Write-Host " ALL COMPONENTS STARTED SUCCESSFULLY" -ForegroundColor $successColor
Write-Host "===============================================================" -ForegroundColor $successColor
Write-Host "`nNode.js Audio Bot: Process ID $($nodeProcess.Id)" -ForegroundColor $infoColor
Write-Host "Python Audio Server: Process ID $($audioServerProcess.Id)" -ForegroundColor $infoColor
Write-Host "Main Discord Bot: Process ID $($botProcess.Id)" -ForegroundColor $infoColor
Write-Host "`nIMPORTANT: Keep all PowerShell windows open!" -ForegroundColor $errorColor
Write-Host "`nTo stop all components, close all PowerShell windows or press Ctrl+C in each window." -ForegroundColor $infoColor

# Keep the script running
try {
    Write-Host "`nPress Ctrl+C to exit master control window..." -ForegroundColor $highlightColor
    while ($true) {
        Start-Sleep -Seconds 10
        
        # Check if the processes are still running
        if ($nodeProcess.HasExited) {
            Write-Host "WARNING: Node.js Audio Bot has stopped!" -ForegroundColor $errorColor
        }
        if ($audioServerProcess.HasExited) {
            Write-Host "WARNING: Python Audio Server has stopped!" -ForegroundColor $errorColor
        }
        if ($botProcess.HasExited) {
            Write-Host "WARNING: Main Discord Bot has stopped!" -ForegroundColor $errorColor
        }
    }
} finally {
    # Clean up on exit
    if (-not $nodeProcess.HasExited) { $nodeProcess.Kill() }
    if (-not $audioServerProcess.HasExited) { $audioServerProcess.Kill() }
    if (-not $botProcess.HasExited) { $botProcess.Kill() }
} 