@echo off
chcp 65001 >nul
echo ========================================
echo   📱 科技数码 AI 内容生产工作流
echo ========================================
echo.

echo 🔍 检查 Python 环境...
where python >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ❌ 未找到 Python，请安装 Python 3.10+
    pause
    exit /b 1
)

python --version

echo.
echo 🚀 启动工作流...
python workflow/main.py

pause
