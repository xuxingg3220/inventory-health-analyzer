#!/usr/bin/env python3
"""
PAE库存健康度分析 - OpenClaw适配层
让Kimi-Claw可以直接调用的入口

使用方法（由Kimi-Claw调用）:
    python inventory_skill_runner.py <上传的Excel路径>
    
输出格式（JSON，便于Kimi解析）:
    {
        "success": true,
        "summary": "markdown格式的摘要",
        "report_url": "生成的报告路径",
        "execution_time": 123.4
    }
"""

import json
import sys
import os

# 添加技能目录到路径
sys.path.insert(0, '/root/.openclaw/workspace/memory/pae_factory/skills/inventory-analyzer')

def main():
    if len(sys.argv) < 2:
        print(json.dumps({
            "success": False,
            "error": "缺少文件路径参数"
        }))
        sys.exit(1)
    
    file_path = sys.argv[1]
    
    if not os.path.exists(file_path):
        print(json.dumps({
            "success": False,
            "error": f"文件不存在: {file_path}"
        }))
        sys.exit(1)
    
    try:
        from skill import analyze
        
        # 执行分析
        result = analyze(file_path, ai_mode=True)
        
        # 输出JSON结果
        output = {
            "success": result.get("success", False),
            "summary": result.get("summary", ""),
            "report_path": result.get("report_path"),
            "execution_time": result.get("total_time", 0)
        }
        
        print(json.dumps(output, ensure_ascii=False, indent=2))
        
    except Exception as e:
        print(json.dumps({
            "success": False,
            "error": str(e)
        }))
        sys.exit(1)

if __name__ == '__main__':
    main()
