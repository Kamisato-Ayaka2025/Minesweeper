@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo [1/2] 编译后端 DLL ...
g++ -O2 -shared -static-libgcc -static-libstdc++ -o backend\minesweeper.dll backend\minesweeper.cpp
if errorlevel 1 (
    echo *** 后端编译失败 ***
    pause
    exit /b 1
)

echo [2/2] 打包成单个 exe ...
python -m PyInstaller --noconfirm --onefile --windowed --name Minesweeper --add-data "backend/minesweeper.dll;backend" frontend\main.py
if errorlevel 1 (
    echo *** 打包失败 ***
    pause
    exit /b 1
)

echo.
echo 完成!成品: dist\Minesweeper.exe  
pause
