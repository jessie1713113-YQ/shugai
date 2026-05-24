<#
.SYNOPSIS
小区改造管理系统 — 一键启动脚本（后端 + 前端）

.DESCRIPTION
后台静默启动 FastAPI 后端和 Vue 前端开发服务器。
主窗口仅显示启动日志和访问地址。
后端地址：http://localhost:8000
前端地址：http://localhost:5173

用法:
  - VS Code 终端：直接运行 .\start_project.ps1
  - 文件资源管理器：双击 start_project.ps1

.NOTES
依赖：Python venv 已安装依赖，Node.js 已安装 npm 依赖
#>

# ========== UTF-8 编码修复 ==========
$OutputEncoding = [System.Text.Encoding]::UTF8
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
[Console]::InputEncoding = [System.Text.Encoding]::UTF8
chcp 65001 >$null 2>&1

# ========== 执行策略 ==========
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned -Force

# ========== 自动定位脚本目录 ==========
$ScriptDir = $PSScriptRoot
Set-Location $ScriptDir

$BackendDir = Join-Path $ScriptDir "backend"
$FrontendDir = Join-Path $ScriptDir "frontend"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  小区改造管理系统 — 启动中..." -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# ========== 检查后端虚拟环境 ==========
$VenvPython = Join-Path $BackendDir ".venv\Scripts\python.exe"
if (-not (Test-Path $VenvPython)) {
    Write-Host "[ERROR] 后端虚拟环境未找到：$VenvPython" -ForegroundColor Red
    Write-Host "请先在 backend/ 下执行：python -m venv .venv && .venv\Scripts\python.exe -m pip install -r requirements.txt"
    Write-Host ""
    Read-Host "按任意键退出..."
    exit 1
}

# ========== 检查前端依赖 ==========
$NodeModules = Join-Path $FrontendDir "node_modules"
if (-not (Test-Path $NodeModules)) {
    Write-Host "[WARN] 前端依赖未安装，正在执行 npm install..." -ForegroundColor Yellow
    Push-Location $FrontendDir
    npm install
    Pop-Location
}

# ========== 启动后端（PowerShell 隐藏窗口）==========
Write-Host "[INFO] 启动后端 (FastAPI) -> http://localhost:8000" -ForegroundColor Green
Write-Host "[INFO] API 文档 -> http://localhost:8000/docs" -ForegroundColor Green
$BackendArgs = "-NoExit", "-Command", "`$Host.UI.RawUI.WindowTitle='wgx_new — 后端 :8000'; chcp 65001 >`$null 2>&1; cd '$BackendDir'; Write-Host 'FastAPI 后端启动中... (端口 8000)' -ForegroundColor Green; .venv\Scripts\python.exe -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload"
$BackendProc = Start-Process powershell -ArgumentList $BackendArgs -WindowStyle Hidden -PassThru

Start-Sleep -Seconds 2

# ========== 启动前端（PowerShell 隐藏窗口）==========
Write-Host "[INFO] 启动前端 (Vue3 + Vite) -> http://localhost:5173" -ForegroundColor Green
$FrontendArgs = "-NoExit", "-Command", "`$Host.UI.RawUI.WindowTitle='wgx_new — 前端 :5173'; chcp 65001 >`$null 2>&1; cd '$FrontendDir'; Write-Host 'Vue 前端启动中... (端口 5173)' -ForegroundColor Green; npm run dev"
$FrontendProc = Start-Process powershell -ArgumentList $FrontendArgs -WindowStyle Hidden -PassThru

# ========== 主窗口汇总信息 ==========
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  后端：http://localhost:8000" -ForegroundColor Yellow
Write-Host "  API 文档：http://localhost:8000/docs" -ForegroundColor Yellow
Write-Host "  前端：http://localhost:5173" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "全部服务已在后台启动！" -ForegroundColor Green
Write-Host "运行 stop_project.ps1 可停止所有服务。" -ForegroundColor DarkGray
Write-Host ""

# 防止窗口秒关；关闭此窗口不影响后台服务运行
Read-Host "按任意键关闭此窗口（后端/前端将继续运行）..."