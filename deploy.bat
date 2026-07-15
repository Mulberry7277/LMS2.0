@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion

set "ROOT=%~dp0"
set "VENV=%ROOT%.venv"
set "BACKEND=%ROOT%backend"
set "FRONTEND=%ROOT%frontend"
set "DATA=%ROOT%data"
set "DB=%DATA%\lms.db"
set "MIRROR=https://mirrors.aliyun.com/pypi/simple/"
set "MIRROR_HOST=mirrors.aliyun.com"

echo.
echo  ============================================
echo     内存实验室管理系统 LMS -- 首次部署
echo  ============================================
echo.

:: ── 1. 检查 Python ──────────────────────────────────────────────────────────
echo [1/6] 检查 Python ...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo  [错误] 未检测到 Python
    echo.
    echo  修复方法：
    echo    请安装 Python 3.10+，下载地址：
    echo    https://www.python.org/downloads/
    echo    安装时勾选 "Add Python to PATH"
    goto :FAIL
)
for /f "tokens=*" %%v in ('python --version') do echo  [OK] %%v
echo.

:: ── 2. 检查 Node.js ──────────────────────────────────────────────────────────
echo [2/6] 检查 Node.js ...
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo  [错误] 未检测到 Node.js
    echo.
    echo  修复方法：
    echo    请安装 Node.js 18+，下载地址：
    echo    https://nodejs.org/
    goto :FAIL
)
for /f "tokens=*" %%v in ('node --version') do echo  [OK] Node.js %%v
echo.

:: ── 3. 创建虚拟环境 + 安装后端依赖 ─────────────────────────────────────────
echo [3/6] 准备 Python 虚拟环境 ...
if not exist "%VENV%\Scripts\python.exe" (
    echo  创建虚拟环境 .venv ...
    python -m venv "%VENV%"
    if %errorlevel% neq 0 (
        echo.
        echo  [错误] 虚拟环境创建失败
        echo.
        echo  修复方法：
        echo    确认 Python 安装完整，然后手动运行：
        echo    python -m venv .venv
        goto :FAIL
    )
    echo  [OK] 虚拟环境创建完成
) else (
    echo  [OK] 虚拟环境已存在
)

echo  安装后端依赖（阿里云镜像）...
"%VENV%\Scripts\pip" install -r "%BACKEND%\requirements.txt" -i %MIRROR% --trusted-host %MIRROR_HOST% -q
if %errorlevel% neq 0 (
    echo  [警告] 阿里云镜像失败，切换官方源...
    "%VENV%\Scripts\pip" install -r "%BACKEND%\requirements.txt"
    if %errorlevel% neq 0 (
        echo.
        echo  [错误] 后端依赖安装失败
        echo.
        echo  修复方法：
        echo    1. 检查网络连接
        echo    2. 查看上方 pip 错误信息，确认包版本兼容性
        echo    3. 手动运行：
        echo       .venv\Scripts\pip install -r backend\requirements.txt
        goto :FAIL
    )
)
echo  [OK] 后端依赖安装完成
echo.

:: ── 4. 初始化数据库 ──────────────────────────────────────────────────────────
echo [4/6] 初始化数据库 ...
if not exist "%DATA%" mkdir "%DATA%"
if exist "%DB%" (
    echo  [OK] 数据库已存在，跳过
) else (
    cd /d "%BACKEND%"
    "%VENV%\Scripts\python" init_db.py
    if %errorlevel% neq 0 (
        echo.
        echo  [错误] 数据库初始化失败
        echo.
        echo  修复方法：
        echo    1. 查看上方错误信息
        echo    2. 确认模型字段与 init_db.py 一致
        echo    3. 手动运行：
        echo       cd backend
        echo       .venv\Scripts\python init_db.py
        goto :FAIL
    )
    echo  [OK] 数据库初始化完成
)
echo.

:: ── 5. 安装前端依赖 ──────────────────────────────────────────────────────────
echo [5/6] 安装前端依赖（淘宝镜像）...
cd /d "%FRONTEND%"
if not exist "node_modules" (
    call npm install --registry https://registry.npmmirror.com
    if %errorlevel% neq 0 (
        echo  [警告] 淘宝镜像失败，切换官方源...
        call npm install
        if %errorlevel% neq 0 (
            echo.
            echo  [错误] 前端依赖安装失败
            echo.
            echo  修复方法：
            echo    1. 检查网络连接
            echo    2. 查看上方 npm 错误信息
            echo    3. 手动运行：
            echo       cd frontend
            echo       npm install
            goto :FAIL
        )
    )
    echo  [OK] 前端依赖安装完成
) else (
    echo  [OK] node_modules 已存在，跳过
)
echo.

:: ── 6. 完成 ──────────────────────────────────────────────────────────────────
echo [6/6] 部署完成
echo.
echo  ============================================
echo    部署成功！下一步：双击 start.bat 启动系统
echo.
echo    默认登录账号：
echo      admin / admin123          系统管理员
echo      labadmin / labadmin123    实验室管理员
echo      tester / tester123        测试员
echo      projectowner / po123      项目负责人
echo  ============================================
echo.
pause
exit /b 0

:FAIL
echo.
echo  ============================================
echo    [!] 部署失败，请按上方提示修复后重新运行
echo        deploy.bat
echo  ============================================
echo.
pause
exit /b 1
