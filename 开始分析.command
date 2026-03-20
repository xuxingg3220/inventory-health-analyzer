#!/bin/bash
# 库存健康度分析 - Mac启动脚本
cd "$(dirname "$0")"

echo "========================================"
echo "  库存健康度分析 v2.0 - AI增强版"
echo "========================================"
echo ""

echo "请把Excel文件拖放到终端窗口，或输入文件路径:"
read -r file

echo ""
echo "开始分析: $file"
echo "这可能需要1-3分钟..."
echo ""

python3 main.py "$file"

echo ""
echo "========================================"
read -p "按回车键退出..."
