# Starts the backend and frontend, each in its own window. Run: .\start.ps1
$ErrorActionPreference = "Stop"

# Use port 8000, or the next free one if another program already has it.
$port = 8000
while (Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue) { $port++ }
$env:MEETRIX_PORT = $port
$env:VITE_API_URL = "http://localhost:$port"

foreach ($script in "backend\run_backend.ps1", "react_frontend\run_react_frontend.ps1") {
    Start-Process powershell -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-File", "`"$PSScriptRoot\$script`""
}

Write-Host "App:      http://localhost:5173"
Write-Host "API docs: http://127.0.0.1:$port/docs"
