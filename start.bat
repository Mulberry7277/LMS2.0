@echo off
chcp 65001 >nul
setlocal

set "ROOT=%~dp0"
set "VENV=%ROOT%.venv"
set "BACKEND=%ROOT%backend"
set "FRONTEND=%ROOT%frontend"

echo.
echo  ============================================
echo     内存实验室管理系统 LMS -- 启动
echo  ============================================
echo.

:: 检查是否已部署
if not exist "%VENV%\Scripts\python.exe" (
    echo  [错误] 未检测到虚拟环境，请先运行 deploy.bat 完成首次部署
    pause & exit /b 1
)
if not exist "%FRONTEND%\node_modules" (
    echo  [错误] 未检测到前端依赖，请先运行 deploy.bat 完成首次部署
    pause & exit /b 1
)

echo  正在启动后端服务 ...
start "LMS-Backend" cmd /k "title LMS后端 && cd /d "%BACKEND%" && "%VENV%\Scripts\python" run.py"

echo  等待后端就绪 (3s) ...
timeout /t 3 /nobreak >nul

echo  正在启动前端服务 ...
start "LMS-Frontend" cmd /k "title LMS前端 && cd /d "%FRONTEND%" && npm run dev"

echo.
echo  ============================================
echo    系统已启动！
echo.
echo    前端地址:  http://localhost:3000
echo    后端接口:  http://localhost:8000
echo    API 文档:  http://localhost:8000/docs
echo.
echo    关闭方式: 直接关闭弹出的两个命令行窗口
echo  ============================================
echo.

:: 自动打开浏览器（等前端编译完毕约5秒）
timeout /t 5 /nobreak >nul
start "" "http://localhost:3000"

pause
