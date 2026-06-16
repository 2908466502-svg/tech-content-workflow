@echo off
chcp 65001 >nul
echo ========================================
echo   📱 科技数码 AI 内容生产 — 网页版
echo ========================================
echo.
echo 🔍 检查依赖...
where streamlit >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo 正在安装 Streamlit...
    pip install streamlit
)
echo.
echo 🚀 启动网页应用...
echo 浏览器打开后，在左侧边栏配置 API 密钥即可使用
echo.
streamlit run app.py --server.port 8501
pause
