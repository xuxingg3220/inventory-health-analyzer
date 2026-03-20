#!/usr/bin/env python3
"""
PAE库存健康度分析技能 - 快速测试
"""

import sys
import os

# 添加技能目录到路径
sys.path.insert(0, '/root/.openclaw/workspace/memory/pae_factory/skills/inventory-analyzer')

from skill import analyze

def test_with_file(file_path: str):
    """测试技能"""
    print("=" * 60)
    print("🚀 PAE库存健康度分析技能 - 测试")
    print("=" * 60)
    print()
    
    if not os.path.exists(file_path):
        print(f"❌ 文件不存在: {file_path}")
        return
    
    print(f"📁 测试文件: {file_path}")
    print(f"📊 文件大小: {os.path.getsize(file_path) / 1024:.1f} KB")
    print()
    
    # 执行分析
    print("🤖 开始分析（AI增强模式）...")
    print("-" * 60)
    print()
    
    result = analyze(file_path, ai_mode=True, stagnant_days=180)
    
    # 输出结果
    print(result.get('summary'))
    
    print()
    print("=" * 60)
    if result.get('success'):
        print("✅ 分析完成！")
        if result.get('report_path'):
            print(f"📄 报告位置: {result.get('report_path')}")
    else:
        print(f"❌ 分析失败: {result.get('error')}")
    print("=" * 60)

if __name__ == '__main__':
    if len(sys.argv) > 1:
        test_with_file(sys.argv[1])
    else:
        # 默认测试文件
        test_file = "/root/openclaw/kimi/downloads/19d09dbe-6ff2-8f4e-8000-00009118816f_机械装备企业ERP报表_4亿产值.xlsx"
        if os.path.exists(test_file):
            test_with_file(test_file)
        else:
            print("用法: python test_skill.py <excel文件路径>")
