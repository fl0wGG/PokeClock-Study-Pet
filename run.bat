@echo off
chcp 65001 >nul
title 神奇宝贝桌面时钟（源码运行）
python main.py
if errorlevel 1 (
  echo.
  echo 启动失败，请先执行：pip install -r requirements.txt
  pause
)
