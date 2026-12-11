@echo off
chcp 65001 >nul
echo ========================================
echo    圆明园时光之旅 安装程序生成器
echo ========================================
echo.

REM 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 Python，请先安装 Python
    pause
    exit /b 1
)

REM 检查依赖
echo [提示] 检查依赖...
python -c "import tkinter" >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 tkinter
    pause
    exit /b 1
)

REM 安装 pywin32（用于创建快捷方式）
python -c "import win32com.client" >nul 2>&1
if errorlevel 1 (
    echo [提示] 正在安装 pywin32...
    pip install pywin32
)

REM 检查是否已经打包游戏
if not exist "dist\圆明园时光之旅.exe" (
    echo [错误] 未找到游戏可执行文件
    echo [提示] 请先运行"打包.bat"打包游戏
    pause
    exit /b 1
)

echo.
echo [1/2] 清理旧的安装程序...
if exist "installer_dist" rmdir /s /q "installer_dist"

echo [2/2] 创建安装程序...
pyinstaller installer.spec --noconfirm

if errorlevel 1 (
    echo.
    echo [错误] 安装程序创建失败！
    pause
    exit /b 1
)

echo.
echo ========================================
echo    安装程序创建成功！
echo ========================================
echo.
echo 安装程序位置: dist\圆明园时光之旅安装程序.exe
echo.
pause
