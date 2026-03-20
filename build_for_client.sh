#!/bin/bash
# PAE库存健康度分析 - 客户试用包制作脚本
# 输出: 库存健康度分析_v2.0_试用版.zip

set -e

echo "========================================"
echo "📦 制作客户试用包"
echo "========================================"
echo ""

# 工作目录
WORK_DIR="$(pwd)"
DIST_DIR="$WORK_DIR/发布包/库存健康度分析_v2.0_试用版"

echo "📁 准备工作目录..."
rm -rf "$DIST_DIR"
mkdir -p "$DIST_DIR"

# 检查PyInstaller
if ! python3 -c "import PyInstaller" 2>/dev/null; then
    echo "📥 安装PyInstaller..."
    pip3 install pyinstaller -q
fi

# 复制技能文件
echo "📂 复制技能文件..."
cp -r /root/.openclaw/workspace/memory/pae_factory/skills/inventory-analyzer/src "$DIST_DIR/"
cp /root/.openclaw/workspace/memory/pae_factory/skills/inventory-analyzer/skill_runner.py "$DIST_DIR/main.py"

# 创建简单的GUI入口
cat > "$DIST_DIR/gui.py" << 'GUIEOF'
#!/usr/bin/env python3
"""
简单的GUI界面 - 客户试用版
"""

import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import subprocess
import json
import os
import sys

class InventoryAnalyzerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("库存健康度分析 v2.0 - AI增强版")
        self.root.geometry("700x500")
        
        # 标题
        tk.Label(root, text="📊 库存健康度分析智能体", font=("Arial", 18, "bold")).pack(pady=10)
        tk.Label(root, text="AI自动识别字段 · 3分钟出报告 · 释放资金计算", font=("Arial", 10)).pack()
        
        # 文件选择
        frame = tk.Frame(root)
        frame.pack(pady=20)
        
        self.file_path = tk.StringVar()
        tk.Entry(frame, textvariable=self.file_path, width=50).pack(side=tk.LEFT, padx=5)
        tk.Button(frame, text="选择Excel文件", command=self.select_file).pack(side=tk.LEFT)
        
        # 拖放提示
        tk.Label(root, text="💡 提示：可以直接把Excel文件拖放到窗口", fg="gray").pack()
        
        # 分析按钮
        tk.Button(root, text="🚀 开始分析", command=self.analyze, bg="#4CAF50", fg="white", 
                 font=("Arial", 12, "bold"), padx=20, pady=10).pack(pady=20)
        
        # 进度显示
        self.status = tk.Label(root, text="等待选择文件...", fg="blue")
        self.status.pack()
        
        # 结果显示
        tk.Label(root, text="分析结果：").pack(anchor=tk.W, padx=20)
        self.result_text = scrolledtext.ScrolledText(root, width=80, height=15)
        self.result_text.pack(padx=20, pady=5)
        
    def select_file(self):
        file = filedialog.askopenfilename(
            filetypes=[("Excel文件", "*.xlsx *.xls"), ("所有文件", "*.*")]
        )
        if file:
            self.file_path.set(file)
            self.status.config(text=f"已选择: {os.path.basename(file)}")
    
    def analyze(self):
        file_path = self.file_path.get()
        if not file_path:
            messagebox.showerror("错误", "请先选择Excel文件")
            return
        
        if not os.path.exists(file_path):
            messagebox.showerror("错误", "文件不存在")
            return
        
        self.status.config(text="正在分析，请稍候...")
        self.root.update()
        
        try:
            # 调用分析脚本
            result = subprocess.run(
                [sys.executable, "main.py", file_path],
                capture_output=True,
                text=True,
                timeout=300
            )
            
            # 解析结果
            output = json.loads(result.stdout)
            
            if output.get("success"):
                self.result_text.delete(1.0, tk.END)
                self.result_text.insert(tk.END, output.get("summary", ""))
                
                report_path = output.get("report_path")
                if report_path:
                    messagebox.showinfo("完成", f"分析完成！\n\n详细报告：{report_path}")
            else:
                messagebox.showerror("错误", output.get("error", "分析失败"))
                
        except Exception as e:
            messagebox.showerror("错误", f"执行出错: {str(e)}")
        
        self.status.config(text="分析完成")

if __name__ == '__main__':
    root = tk.Tk()
    app = InventoryAnalyzerGUI(root)
    root.mainloop()
GUIEOF

# 创建使用说明
cat > "$DIST_DIR/使用说明.txt" << 'READMEEOF'
========================================
库存健康度分析 v2.0 - 试用版
========================================

🎯 功能简介
AI驱动的库存健康度分析工具，自动识别Excel字段，
3分钟生成分析报告，帮您找到可释放的呆滞资金。

📋 使用方法

方式1：双击运行（GUI界面）
1. 双击 "库存健康度分析.exe"
2. 点击"选择Excel文件"按钮
3. 选择您的库存数据Excel
4. 点击"开始分析"
5. 等待分析完成，查看结果

方式2：命令行运行
库存健康度分析.exe 数据文件.xlsx

📊 支持的数据格式
- Excel文件 (.xlsx, .xls)
- 多个Sheet自动识别（优先选择"物料"相关Sheet）

🤖 AI能力展示
1. 智能字段识别：理解"单据日期"=日期字段
2. 自动呆滞分析：识别180天无出库的物料
3. 二八原则分析：TOP 20%占呆滞金额80%
4. 释放资金计算：明确"处理XX种释放XX万"
5. 自然语言洞察：AI生成分析建议

⚠️ 注意事项
- 首次运行可能需要10-20秒初始化
- 分析过程中请勿关闭窗口
- 大型Excel（10万行+）可能需要更长时间

📞 技术支持
如有问题，请联系技术支持人员

========================================
PAE工厂 · 库存健康度分析项目组
========================================
READMEEOF

# 创建spec文件用于PyInstaller
cat > "$WORK_DIR/inventory_analyzer.spec" << 'SPECEOF'
# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['gui.py'],
    pathex=['.'],
    binaries=[],
    datas=[('src', 'src')],
    hiddenimports=['pandas', 'openpyxl', 'numpy', 'tkinter'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='库存健康度分析',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # GUI模式
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
SPECEOF

echo ""
echo "🔨 开始打包（这可能需要5-10分钟）..."
cd "$DIST_DIR"

# 打包命令
pyinstaller --onefile --windowed \
    --name "库存健康度分析" \
    --add-data "src:src" \
    --hidden-import pandas \
    --hidden-import openpyxl \
    gui.py 2>&1 | tee build.log

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ 打包成功！"
    
    # 移动exe到根目录
    mv "$DIST_DIR/dist/库存健康度分析"* "$DIST_DIR/库存健康度分析.exe" 2>/dev/null || true
    rm -rf "$DIST_DIR/dist" "$DIST_DIR/build"
    rm -f "$DIST_DIR/gui.py" "$DIST_DIR/main.py"
    
    # 清理
    rm -rf "$DIST_DIR/__pycache__"
    
    echo ""
    echo "📁 试用包内容："
    ls -lh "$DIST_DIR"
    
    echo ""
    echo "========================================"
    echo "🎉 试用包制作完成！"
    echo "========================================"
    echo ""
    echo "位置: $DIST_DIR"
    echo ""
    echo "发送给客户前："
    echo "  1. 把整个文件夹压缩成zip"
    echo "  2. 告诉客户解压后双击exe运行"
    echo ""
else
    echo ""
    echo "❌ 打包失败，请检查错误日志"
    echo "日志: $DIST_DIR/build.log"
fi
