#!/bin/bash
# 库存健康度分析 - Mac环境安装
cd "$(dirname "$0")"

echo "========================================"
echo "  库存健康度分析 v2.0 - 环境安装"
echo "========================================"
echo ""

echo "正在检查Python..."
if ! command -v python3 &> /dev/null; then
    echo "[错误] 未找到Python3"
    echo "请安装Python 3.8+: https://www.python.org/downloads/"
    exit 1
fi

echo "[OK] Python已安装"
python3 --version
echo ""

echo "正在安装依赖（pandas, openpyxl）..."
echo "这可能需要2-3分钟..."
pip3 install pandas openpyxl

if [ $? -ne 0 ]; then
    echo "[错误] 依赖安装失败"
    exit 1
fi

echo ""
echo "[OK] 依赖安装完成！"
echo ""
echo "========================================"
echo "  安装完成！可以开始使用"
echo "========================================"
echo ""
echo "使用方法:"
echo "  1. 双击\"开始分析.command\""
echo "  2. 选择您的Excel文件"
echo "  3. 等待分析完成"
echo ""
read -p "按回车键继续..."
