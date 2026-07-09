# Aegis AI Setup Environment Script
# Checks system pre-requisites, builds python venv, and installs frontend node modules.

$ErrorActionPreference = "Continue"

Write-Host "=========================================" -ForegroundColor Magenta
Write-Host "   Bootstrapping Aegis AI Environment    " -ForegroundColor Magenta
Write-Host "=========================================" -ForegroundColor Magenta

# Check Python version
Write-Host "[1/4] Checking Python 3.12 availability..." -ForegroundColor Yellow
$PythonVersion = & python --version 2>&1
if ($PythonVersion -match "Python 3.12") {
    Write-Host "Found compatible Python runtime: $PythonVersion" -ForegroundColor Green
} else {
    Write-Warning "Python 3.12 is recommended. Active version: $PythonVersion"
}

# Setup Python Virtual Environment
Write-Host "[2/4] Initializing Python Virtual Environment..." -ForegroundColor Yellow
if (-not (Test-Path "backend\venv")) {
    & python -m venv backend\venv
    Write-Host "Virtual environment created under backend\venv." -ForegroundColor Green
} else {
    Write-Host "Existing virtual environment backend\venv detected." -ForegroundColor Green
}

# Install Python requirements
Write-Host "[3/4] Installing Python dependencies..." -ForegroundColor Yellow
& backend\venv\Scripts\pip install --upgrade pip
& backend\venv\Scripts\pip install -r backend\requirements.txt
Write-Host "Python dependencies installed successfully." -ForegroundColor Green

# Setup Frontend
Write-Host "[4/4] Setting up frontend Node packages..." -ForegroundColor Yellow
if (Test-Path "frontend") {
    cd frontend
    & npm install
    cd ..
    Write-Host "Node modules installed successfully." -ForegroundColor Green
} else {
    Write-Warning "Frontend directory not detected."
}

Write-Host "=========================================" -ForegroundColor Magenta
Write-Host " Aegis AI Environment Setup Completed. " -ForegroundColor Green
Write-Host " Run .\scripts\run-dev.ps1 to start the system. " -ForegroundColor Green
Write-Host "=========================================" -ForegroundColor Magenta
