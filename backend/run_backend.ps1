$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

if (-not (Test-Path ".\.venv\Scripts\python.exe")) {
    throw "Backend virtual environment not found at backend/.venv"
}

$port = if ($env:MEETRIX_PORT) { $env:MEETRIX_PORT } else { 8000 }
& ".\.venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port $port
