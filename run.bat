@echo off
echo ============================================
echo   智臻管理平台 - Windows 启动脚本
echo ============================================
echo.
echo [1/2] 检查并安装依赖...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
echo.
echo [2/2] 启动 Flask Web 服务...
echo.
echo 系统将在 http://127.0.0.1:5000 启动...
echo 默认账号: admin / emp001  密码: 123456
echo 按 Ctrl+C 可停止服务。
echo.
set FLASK_APP=app.py
set FLASK_ENV=development
python app.py
pause
