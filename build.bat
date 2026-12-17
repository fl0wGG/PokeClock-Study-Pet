@echo off
chcp 65001 >nul
title 打包 神奇宝贝桌面时钟
echo ============================================
echo   正在使用 PyInstaller 打包 Windows 程序...
echo ============================================
python -m PyInstaller build.spec --clean --noconfirm
if errorlevel 1 goto FAIL
echo.
echo 打包完成：dist\PokeClock.exe
echo 可运行 install.bat 安装到本机并创建桌面快捷方式。
pause
exit /b 0
:FAIL
echo.
echo 打包失败，请确认已执行 pip install -r requirements.txt
pause
exit /b 1
