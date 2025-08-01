# Hello Kitty Baby App 启动脚本

Write-Host "🌸 启动 Hello Kitty Baby App 🌸" -ForegroundColor Magenta

# 检查Go是否安装
if (!(Get-Command go -ErrorAction SilentlyContinue)) {
    Write-Host "❌ 错误: 未安装 Go。请先安装 Go 1.21+" -ForegroundColor Red
    exit 1
}

# 检查Node.js是否安装
if (!(Get-Command node -ErrorAction SilentlyContinue)) {
    Write-Host "❌ 错误: 未安装 Node.js。请先安装 Node.js" -ForegroundColor Red
    exit 1
}

Write-Host "📦 安装依赖..." -ForegroundColor Yellow
go mod tidy

Write-Host "🚀 启动后端服务 (Go)..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoProfile", "-Command", "go run main.go" -WorkingDirectory $PWD

Write-Host "⏳ 等待后端服务启动..." -ForegroundColor Yellow
Start-Sleep -Seconds 3

Write-Host "🎯 测试后端服务..." -ForegroundColor Cyan
try {
    $response = Invoke-RestMethod -Uri "http://localhost:8080/health" -Method GET -TimeoutSec 5
    if ($response.success) {
        Write-Host "✅ 后端服务启动成功！" -ForegroundColor Green
    }
} catch {
    Write-Host "⚠️ 后端服务可能还在启动中..." -ForegroundColor Yellow
}

Write-Host "🌐 启动前端服务 (Vue3)..." -ForegroundColor Blue
Start-Process powershell -ArgumentList "-NoProfile", "-Command", "npm run dev" -WorkingDirectory $PWD

Write-Host "" 
Write-Host "🎉 服务启动完成！" -ForegroundColor Green
Write-Host "📍 后端服务: http://localhost:8080" -ForegroundColor Cyan
Write-Host "📍 前端服务: http://localhost:3000" -ForegroundColor Cyan
Write-Host "🔍 测试页面: ./test.html" -ForegroundColor Cyan
Write-Host ""
Write-Host "💡 提示: 按 Ctrl+C 停止此脚本，但不会停止已启动的服务" -ForegroundColor Yellow
Write-Host "🛑 要停止服务，请关闭对应的PowerShell窗口" -ForegroundColor Yellow

# 保持脚本运行
try {
    while ($true) {
        Start-Sleep -Seconds 30
        # 检查服务状态
        try {
            $healthCheck = Invoke-RestMethod -Uri "http://localhost:8080/health" -Method GET -TimeoutSec 2
            Write-Host "💓 服务运行正常 - $(Get-Date -Format 'HH:mm:ss')" -ForegroundColor Green
        } catch {
            Write-Host "⚠️ 后端服务异常 - $(Get-Date -Format 'HH:mm:ss')" -ForegroundColor Yellow
        }
    }
} catch [System.Management.Automation.PipelineStoppedException] {
    Write-Host "🛑 脚本已停止" -ForegroundColor Red
} 