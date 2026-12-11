@echo off
chcp 65001 >nul
echo ========================================
echo    圆明园·时光之旅 打包脚本
echo ========================================
echo.

REM 检查Python和pip
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 Python，请先安装 Python
    pause
    exit /b 1
)

REM 检查是否安装了pygame
python -c "import pygame" >nul 2>&1
if errorlevel 1 (
    echo [提示] 正在安装 pygame...
    pip install pygame
)

REM 检查是否安装了pyinstaller
python -c "import PyInstaller" >nul 2>&1
if errorlevel 1 (
    echo [提示] 正在安装 PyInstaller...
    pip install pyinstaller
)

echo.
echo [1/3] 清理旧的打包文件...
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"

echo [2/3] 开始打包...
pyinstaller yuanmingyuan_game.spec

if errorlevel 1 (
    echo.
    echo [错误] 打包失败！
    pause
    exit /b 1
)

echo.
echo [3/3] 打包完成！
echo.
echo 可执行文件位置: dist\圆明园时光之旅.exe
echo.
pause
