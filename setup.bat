@echo off
chcp 65001 >nul

echo ========================================
echo   📱 科技数码 AI 内容生产工作流 — 设置
echo ========================================
echo.
echo 此脚本将引导你完成首次配置
echo.

:: 检查 Python
echo [1/3] 🔍 检查 Python 环境...
where python >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ❌ 未找到 Python！
    echo 请先安装 Python 3.10 或更高版本：https://www.python.org/downloads/
    echo 安装时记得勾选 "Add Python to PATH"
    pause
    exit /b 1
)

python --version
echo ✅ Python 就绪
echo.

:: API 密钥配置
echo [2/3] 🔑 配置 API 密钥
echo.
echo 需要 DeepSeek API 密钥才能生成内容。
echo 申请地址：https://platform.deepseek.com/api_keys
echo.
set /p DEEPSEEK_KEY="请输入 DeepSeek API 密钥 (sk-...): "

if "%DEEPSEEK_KEY%"=="" (
    echo ⚠️ 未输入密钥，后续可以手动设置
) else (
    echo ✅ DeepSeek 密钥已保存
)

echo.
echo OpenAI API 密钥用于 DALL-E 配图（可选）。
echo 申请地址：https://platform.openai.com/api-keys
echo.
set /p OPENAI_KEY="请输入 OpenAI API 密钥 (sk-...，跳过直接回车): "

echo.
echo [3/3] 📝 写入配置...
if not "%DEEPSEEK_KEY%"=="" (
    echo $env:DEEPSEEK_API_KEY="%DEEPSEEK_KEY%" > config_env.ps1
    echo $env:OPENAI_API_KEY="%OPENAI_KEY%" >> config_env.ps1
    echo.
    echo ✅ 配置已保存到 config_env.ps1
    echo ✅ 启动前运行：powershell -ExecutionPolicy Bypass .\config_env.ps1
    echo.
    echo 💡 或者直接设置系统环境变量（永久生效）：
    echo   设置 DEEPSEEK_API_KEY = %DEEPSEEK_KEY%
)

echo.
echo ========================================
echo   🎉 配置完成！
echo ========================================
echo.
echo 使用方法：
echo   1. 启动工作流：双击 start.bat
echo   2. 查看文档：打开 README.md
echo   3. 可视化页面：打开 dashboard\index.html
echo.

if not "%DEEPSEEK_KEY%"=="" (
    echo 首次启动需要先运行：
    echo   powershell -ExecutionPolicy Bypass .\config_env.ps1
    echo.
)

pause
