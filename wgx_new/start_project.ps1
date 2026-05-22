<#
.SYNOPSIS
Community Renovation Management System — One-Click Start Script (Backend + Frontend)

.DESCRIPTION
Silently launches FastAPI backend and Vue frontend dev servers in the background.
The main window only displays startup logs and access URLs.
Backend: http://localhost:8000
Frontend: http://localhost:5173

Usage:
  - VS Code Terminal: Run .\start_project.ps1 directly
  - File Explorer: Double-click start_project.ps1

.NOTES
Dependencies: Python venv with packages installed, Node.js with npm packages installed
#>

# ========== UTF-8 Encoding Fix ==========
$OutputEncoding = [System.Text.Encoding]::UTF8
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
[Console]::InputEncoding = [System.Text.Encoding]::UTF8
chcp 65001 >$null 2>&1

# ========== Execution Policy ==========
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned -Force

# ========== Auto-Locate Script Directory ==========
$ScriptDir = $PSScriptRoot
Set-Location $ScriptDir

$BackendDir = Join-Path $ScriptDir "backend"
$FrontendDir = Join-Path $ScriptDir "frontend"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Community Renovation Management System — Starting..." -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# ========== Check Backend venv ==========
$VenvPython = Join-Path $BackendDir ".venv\Scripts\python.exe"
if (-not (Test-Path $VenvPython)) {
    Write-Host "[ERROR] Backend venv not found: $VenvPython" -ForegroundColor Red
    Write-Host "Please run in backend/: python -m venv .venv && .venv\Scripts\python.exe -m pip install -r requirements.txt"
    Write-Host ""
    Read-Host "Press any key to exit..."
    exit 1
}

# ========== Check Frontend node_modules ==========
$NodeModules = Join-Path $FrontendDir "node_modules"
if (-not (Test-Path $NodeModules)) {
    Write-Host "[WARN] Frontend dependencies not found, running npm install..." -ForegroundColor Yellow
    Push-Location $FrontendDir
    npm install
    Pop-Location
}

# ========== Start Backend (PowerShell, hidden window) ==========
Write-Host "[INFO] Starting Backend (FastAPI) -> http://localhost:8000" -ForegroundColor Green
Write-Host "[INFO] API Docs -> http://localhost:8000/docs" -ForegroundColor Green
$BackendArgs = "-NoExit", "-Command", "`$Host.UI.RawUI.WindowTitle='wgx_new — Backend :8000'; chcp 65001 >`$null 2>&1; cd '$BackendDir'; Write-Host 'FastAPI Backend Starting... (Port 8000)' -ForegroundColor Green; .venv\Scripts\python.exe -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload"
$BackendProc = Start-Process powershell -ArgumentList $BackendArgs -WindowStyle Hidden -PassThru

Start-Sleep -Seconds 2

# ========== Start Frontend (PowerShell, hidden window) ==========
Write-Host "[INFO] Starting Frontend (Vue3 + Vite) -> http://localhost:5173" -ForegroundColor Green
$FrontendArgs = "-NoExit", "-Command", "`$Host.UI.RawUI.WindowTitle='wgx_new — Frontend :5173'; chcp 65001 >`$null 2>&1; cd '$FrontendDir'; Write-Host 'Vue Frontend Starting... (Port 5173)' -ForegroundColor Green; npm run dev"
$FrontendProc = Start-Process powershell -ArgumentList $FrontendArgs -WindowStyle Hidden -PassThru

# ========== Main Window Summary ==========
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Backend:  http://localhost:8000" -ForegroundColor Yellow
Write-Host "  API Docs: http://localhost:8000/docs" -ForegroundColor Yellow
Write-Host "  Frontend: http://localhost:5173" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "All services started in background!" -ForegroundColor Green
Write-Host "Run stop_project.ps1 to stop all services." -ForegroundColor DarkGray
Write-Host ""

# Prevent window from closing immediately; closing this window does NOT affect running services
Read-Host "Press any key to close this window (backend/frontend will keep running)..."
