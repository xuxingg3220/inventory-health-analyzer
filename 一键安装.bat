@echo off
chcp 65001 >nul
title 库存健康度分析 - 环境安装
echo ========================================
echo  库存健康度分析 v2.0 - 环境安装
echo ========================================
echo.

echo 正在检查Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python，请先安装Python 3.8+
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [OK] Python已安装
python --version
echo.

echo 正在安装依赖（pandas, openpyxl）...
echo 这可能需要2-3分钟...
pip install pandas openpyxl -i https://pypi.tuna.tsinghua.edu.cn/simple

if errorlevel 1 (
    echo [错误] 依赖安装失败
    pause
    exit /b 1
)

echo.
echo [OK] 依赖安装完成！
echo.
echo ========================================
echo  安装完成！可以开始使用
echo ========================================
echo.
echo 使用方法:
echo   1. 双击"开始分析.bat"
echo   2. 选择您的Excel文件
echo   3. 等待分析完成
echo.
pause
