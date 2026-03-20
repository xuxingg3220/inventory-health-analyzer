@echo off
chcp 65001 >nul
title 库存健康度分析 v2.0
cd /d "%~dp0"

echo ========================================
echo  库存健康度分析 v2.0 - AI增强版
echo ========================================
echo.

set /p file="请把Excel文件拖放到窗口，或输入文件路径: "

echo.
echo 开始分析: %file%
echo 这可能需要1-3分钟...
echo.

python main.py "%file%"

echo.
echo ========================================
pause
