# Launch ENVICOTE FastAPI backend and Vite React frontend
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$BackendDir = Join-Path $Root "backend"
$FrontendDir = Join-Path $Root "frontend"
$VenvPython = Join-Path $BackendDir ".venv\Scripts\python.exe"

# Ensure Node.js is on PATH even in existing shells
$NodeDir = "C:\Program Files\nodejs"
if (Test-Path $NodeDir) {
    $env:PATH = "$NodeDir;$env:PATH"
}

if (-not (Test-Path $VenvPython)) {
    throw "Backend Python venv not found at $VenvPython. Create it with: python -m venv backend\.venv"
}

$NpmCmd = Join-Path $NodeDir "npm.cmd"
if (-not (Test-Path $NpmCmd)) {
    $NpmCmd = "npm.cmd"
}

Write-Host "[ENVICOTE] Starting FastAPI backend on http://127.0.0.1:8000 ..." -ForegroundColor Cyan
Start-Process -FilePath $VenvPython -ArgumentList "-m","uvicorn","app.main:app","--host","127.0.0.1","--port","8000" -WorkingDirectory $BackendDir

Start-Sleep -Seconds 2

Write-Host "[ENVICOTE] Starting React frontend on http://localhost:5173 ..." -ForegroundColor Cyan
Start-Process -FilePath $NpmCmd -ArgumentList "run","dev" -WorkingDirectory $FrontendDir

Write-Host "[ENVICOTE] Ready! Open http://localhost:5173 in your browser." -ForegroundColor Green
