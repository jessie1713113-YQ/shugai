# 强制设置控制台编码为UTF-8，解决中文乱码
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
chcp 65001 | Out-Null

<#
.SYNOPSIS
小区改造管理系统 — 一键停止脚本（后端 + 前端）

.DESCRIPTION
根据进程名匹配，终止 start_project.ps1 启动的 uvicorn 和 vite 进程。
#>

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  小区改造管理系统 — 停止中..." -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# 停止 uvicorn（后端）
$uvicorn = Get-Process -Name "python" -ErrorAction SilentlyContinue | Where-Object { $_.CommandLine -match "uvicorn" }
if ($uvicorn) {
    Write-Host "[INFO] 停止后端 (uvicorn)..." -ForegroundColor Yellow
    Stop-Process -Name "python" -Force -ErrorAction SilentlyContinue
    Write-Host "[OK] 后端已停止" -ForegroundColor Green
} else {
    Write-Host "[INFO] 后端进程未运行" -ForegroundColor DarkGray
}

# 停止 vite/node（前端）
$node = Get-Process -Name "node" -ErrorAction SilentlyContinue | Where-Object { $_.CommandLine -match "vite" }
if ($node) {
    Write-Host "[INFO] 停止前端 (vite)..." -ForegroundColor Yellow
    $node | Stop-Process -Force -ErrorAction SilentlyContinue
    Write-Host "[OK] 前端已停止" -ForegroundColor Green
} else {
    Write-Host "[INFO] 前端进程未运行" -ForegroundColor DarkGray
}

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  所有服务已停止" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan