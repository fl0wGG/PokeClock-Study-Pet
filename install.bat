@echo off
chcp 65001 >nul
title 安装 神奇宝贝桌面时钟
set "DEST=%LOCALAPPDATA%\PokeClock"
if not exist "%DEST%" mkdir "%DEST%"
if not exist "%~dp0dist\PokeClock.exe" (
  echo 未找到 dist\PokeClock.exe，请先运行 build.bat
  pause
  exit /b 1
)
copy /Y "%~dp0dist\PokeClock.exe" "%DEST%\PokeClock.exe" >nul
powershell -NoProfile -Command "$w = New-Object -ComObject WScript.Shell; $p = [Environment]::GetFolderPath('Desktop') + '\神奇宝贝桌面时钟.lnk'; $s = $w.CreateShortcut($p); $s.TargetPath = '%DEST%\PokeClock.exe'; $s.IconLocation = '%DEST%\PokeClock.exe,0'; $s.Description = '神奇宝贝主题桌面时钟挂件'; $s.Save()"
echo.
echo 安装完成！
echo 程序位置：%DEST%\PokeClock.exe
echo 桌面快捷方式已创建。
echo 存档位置：%%APPDATA%%\PokeClockWidget\save.json
pause
