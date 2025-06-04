# MystiConnect AI - Reliable Startup Script
# This PowerShell script provides better error handling and diagnostics

# Set error action preference to stop on errors
$ErrorActionPreference = "Stop"

# Function to log messages
function Write-Log {
    param(
        [string]$Message,
        [string]$Type = "INFO"
    )
    
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    Write-Host "[$timestamp] [$Type] $Message"
    
    # Also log to file
    $logDir = Join-Path -Path $PSScriptRoot -ChildPath "logs"
    if (-not (Test-Path $logDir)) {
        New-Item -Path $logDir -ItemType Directory -Force | Out-Null
    }
    
    $logFile = Join-Path -Path $logDir -ChildPath "startup.log"
    "[$timestamp] [$Type] $Message" | Out-File -FilePath $logFile -Append
}

function Test-Port {
    param(
        [int]$Port = 6789
    )
    
    try {
        $listener = New-Object System.Net.Sockets.TcpListener([System.Net.IPAddress]::Loopback, $Port)
        $listener.Start()
        $listener.Stop()
        return $true
    }
    catch {
        return $false
    }
}

function Clear-Port {
    param(
        [int]$Port = 6789
    )
    
    try {
        # Find and kill processes using the port
        $portString = $Port.ToString()
        $processInfo = netstat -ano | findstr "LISTENING" | Where-Object { $_ -match ".*[^0-9]$portString[^0-9].*" }
        
        if ($processInfo) {
            $processId = ($processInfo -split '\s+')[-1]
            Write-Log "Process with ID $processId is using port $Port" "WARNING"
            Write-Log "Attempting to terminate process..." "WARNING"
            Stop-Process -Id $processId -Force
            Write-Log "Process terminated" "INFO"
        }
        else {
            Write-Log "No process found using port $Port" "INFO"
        }
    }
    catch {
        Write-Log "Failed to clear port $Port: $_" "ERROR"
    }
}

function Start-NodeServer {
    param(
        [string]$ServerPath
    )
    
    Write-Log "Starting WebSocket server..." "INFO"
    
    try {
        # Check if WebSocket server can be started
        if (-not (Test-Port 6789)) {
            Write-Log "Port 6789 is already in use" "WARNING"
            
            $clearPort = Read-Host "Do you want to attempt to clear port 6789? (y/n)"
            if ($clearPort -eq "y") {
                Clear-Port 6789
                Start-Sleep -Seconds 2
                
                if (-not (Test-Port 6789)) {
                    Write-Log "Failed to clear port 6789, server cannot start" "ERROR"
                    return $false
                }
            }
            else {
                return $false
            }
        }
        
        # Start the server in a new window
        $nodePath = "node"
        $serverProcess = Start-Process -FilePath $nodePath -ArgumentList $ServerPath -PassThru -NoNewWindow
        
        Start-Sleep -Seconds 2
        
        # Check if the process is still running
        if ($serverProcess.HasExited) {
            Write-Log "WebSocket server failed to start (process exited)" "ERROR"
            return $false
        }
        
        Write-Log "WebSocket server started with process ID: $($serverProcess.Id)" "INFO"
        return $true
    }
    catch {
        Write-Log "Failed to start WebSocket server: $_" "ERROR"
        return $false
    }
}

function Start-PythonComponent {
    param(
        [string]$ScriptPath,
        [string]$ComponentName
    )
    
    Write-Log "Starting $ComponentName..." "INFO"
    
    try {
        # Find Python executable
        $pythonPath = "py"
        
        # Start the Python component
        $process = Start-Process -FilePath $pythonPath -ArgumentList $ScriptPath -PassThru -NoNewWindow
        
        Start-Sleep -Seconds 2
        
        # Check if the process is still running
        if ($process.HasExited) {
            Write-Log "$ComponentName failed to start (process exited)" "ERROR"
            return $false
        }
        
        Write-Log "$ComponentName started with process ID: $($process.Id)" "INFO"
        return $true
    }
    catch {
        Write-Log "Failed to start $ComponentName: $_" "ERROR"
        return $false
    }
}

# Main execution
Write-Host "=============================================
 MYSTICONNECT AI - RELIABLE STARTUP
=============================================`n"

Write-Host "This script will start all components of MystiConnect AI
with enhanced error reporting and reliability.`n"

# Check for required directories
Write-Log "Checking required directories..." "INFO"

$novaopsDir = Join-Path -Path $PSScriptRoot -ChildPath "novaops-discord"
if (-not (Test-Path $novaopsDir)) {
    Write-Log "novaops-discord directory not found" "ERROR"
    exit 1
}

# Create necessary directories
$tempDir = Join-Path -Path $PSScriptRoot -ChildPath "temp"
$audioDir = Join-Path -Path $tempDir -ChildPath "audio"
$logsDir = Join-Path -Path $PSScriptRoot -ChildPath "logs"

if (-not (Test-Path $tempDir)) {
    New-Item -Path $tempDir -ItemType Directory -Force | Out-Null
}

if (-not (Test-Path $audioDir)) {
    New-Item -Path $audioDir -ItemType Directory -Force | Out-Null
}

if (-not (Test-Path $logsDir)) {
    New-Item -Path $logsDir -ItemType Directory -Force | Out-Null
}

# Clear port if already in use
Write-Log "Checking if port 6789 is available..." "INFO"
if (-not (Test-Port 6789)) {
    Write-Log "Port 6789 is already in use, attempting to clear..." "WARNING"
    Clear-Port 6789
    Start-Sleep -Seconds 2
}

# Start components
$serverPath = Join-Path -Path $novaopsDir -ChildPath "server.js"
$serverStarted = Start-NodeServer -ServerPath $serverPath

if (-not $serverStarted) {
    Write-Log "Failed to start WebSocket server, aborting startup" "ERROR"
    Read-Host "Press Enter to exit"
    exit 1
}

# Give the server time to fully initialize
Write-Log "Waiting for WebSocket server to initialize..." "INFO"
Start-Sleep -Seconds 3

# Start Audio Server
$audioServerPath = Join-Path -Path $novaopsDir -ChildPath "listener\audio_server.py"
$audioServerStarted = Start-PythonComponent -ScriptPath $audioServerPath -ComponentName "Audio Server"

if (-not $audioServerStarted) {
    Write-Log "Failed to start Audio Server, aborting startup" "ERROR"
    Read-Host "Press Enter to exit"
    exit 1
}

# Start Discord Bot
$botPath = Join-Path -Path $novaopsDir -ChildPath "bot.py"
$botStarted = Start-PythonComponent -ScriptPath $botPath -ComponentName "Discord Bot"

if (-not $botStarted) {
    Write-Log "Failed to start Discord Bot, but other components are running" "WARNING"
    
    $continueAnyway = Read-Host "Continue without Discord Bot? (y/n)"
    if ($continueAnyway -ne "y") {
        Write-Log "User chose to abort startup" "INFO"
        exit 1
    }
}

Write-Host "`n=============================================
MystiConnect AI components have been started:
- WebSocket Server (Node.js)
- Audio Server (Python)
- Discord Bot (Python)

Log files are being saved to the logs directory.
To stop all components, close this window or press Ctrl+C.
=============================================`n"

# Keep the script running
try {
    while ($true) {
        Start-Sleep -Seconds 10
    }
}
catch {
    Write-Log "Script interrupted, shutting down" "INFO"
}
finally {
    Write-Log "Shutting down MystiConnect AI components" "INFO"
} 