# Aegis AI Development Environment Launcher
# Starts the FastAPI backend, builds Electron source files, and mounts the Vite React dev server

$ErrorActionPreference = "Stop"

Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "     Starting Aegis AI Developer Mode    " -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan

# 1. Start backend process
Write-Host "[1/3] Activating virtual environment and starting FastAPI..." -ForegroundColor Yellow
$BackendTask = Start-Process -FilePath "powershell.exe" -ArgumentList "-NoExit", "-Command", "cd backend; .\venv\Scripts\Activate.ps1; uvicorn app.main:app --reload --host 127.0.0.1 --port 8000" -PassThru -WindowStyle Normal

# 2. Start frontend process
Write-Host "[2/3] Installing dependencies and running Vite/Electron dev server..." -ForegroundColor Yellow
$FrontendTask = Start-Process -FilePath "powershell.exe" -ArgumentList "-NoExit", "-Command", "cd frontend; npm run dev" -PassThru -WindowStyle Normal

Write-Host "[3/3] Aegis AI development tasks spawned successfully." -ForegroundColor Green
Write-Host "FastAPI Server PID: $($BackendTask.Id)" -ForegroundColor Cyan
Write-Host "Electron UI Process PID: $($FrontendTask.Id)" -ForegroundColor Cyan
Write-Host "To terminate, stop both terminal sessions or run 'Stop-Process -Id <PID>'." -ForegroundColor Yellow
Write-Host "=========================================" -ForegroundColor Cyan
