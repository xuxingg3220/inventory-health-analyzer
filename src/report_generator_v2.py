"""
报告生成器 v2.0 - 驾驶舱风格
完全按照参考模板样式生成暗色主题驾驶舱报告
"""

import os
import json
from datetime import datetime


class ReportGeneratorV2:
    """
    报告生成器 v2.0 - 驾驶舱风格
    
    特点：
    - 暗色主题UI (#0f172a背景)
    - Chart.js交互图表
    - 二八原则TOP列表（占80%资金）
    - ABC分类列表（所有A类物料）
    - 点击下钻弹窗
    """
    
    def __init__(self, output_dir: str = "reports"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def generate(self, analysis_result: dict) -> str:
        """
        生成驾驶舱风格报告
        
        Returns:
            报告文件路径
        """
        # 提取数据
        data = self._extract_data(analysis_result)
        
        # 渲染HTML
        html_content = self._render_cockpit_html(data)
        
        # 保存文件
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = analysis_result.get('file_name', 'data').replace('.xlsx', '').replace('.xls', '')
        report_path = os.path.join(self.output_dir, f"库存健康度分析_{filename}_{timestamp}.html")
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return report_path
    
    def _extract_data(self, result: dict) -> dict:
        """提取并格式化所有数据"""
        ts = result.get('time_series', {})
        stagnant = result.get('stagnant', {})
        abc = result.get('abc', {})
        exceptions = result.get('exceptions', [])
        
        # 基础信息
        file_name = result.get('file_name', '企业数据')
        material_count = ts.get('material_count', 0)
        
        # 月份列表
        months = ts.get('months', [])
        if not months and ts.get('monthly_capital'):
            months = [f"{i+1}月" for i in range(len(ts['monthly_capital']))]
        
        # 资金数据（转为亿为单位）
        capital_data = [round(c / 100000000, 2) for c in ts.get('monthly_capital', [])]
        
        # 呆滞资金估算（基于呆滞物料比例）
        stagnant_ratio = stagnant.get('stagnant_amount', 0) / ts.get('monthly_capital', [1])[-1] if ts.get('monthly_capital') else 0
        stagnant_data = [round(c * stagnant_ratio, 2) for c in ts.get('monthly_capital', [])]
        healthy_data = [round(c - s, 2) for c, s in zip(capital_data, stagnant_data)]
        
        # 进销比数据
        monthly_in = ts.get('monthly_in', [])
        monthly_out = ts.get('monthly_out', [])
        ratio_data = [round(i / o, 2) if o else 0 for i, o in zip(monthly_in, monthly_out)]
        
        # 汇总数据
        total_in = sum(monthly_in) / 100000000 if monthly_in else 0
        total_out = sum(monthly_out) / 100000000 if monthly_out else 0
        in_out_ratio = round(total_in / total_out, 2) if total_out else 0
        
        latest_capital = capital_data[-1] if capital_data else 0
        first_capital = capital_data[0] if capital_data else 1
        growth_rate = round((latest_capital - first_capital) / first_capital * 100, 0) if first_capital else 0
        avg_capital = round(sum(capital_data) / len(capital_data), 2) if capital_data else 0
        
        # 呆滞数据
        stagnant_count = stagnant.get('stagnant_count', 0)
        stagnant_amount = round(stagnant.get('stagnant_amount', 0) / 100000000, 2)
        stagnant_ratio_percent = round(stagnant_amount / latest_capital * 100, 1) if latest_capital else 0
        
        # 周转天数（取最后一个月）
        turnover_days = int(ts.get('monthly_turnover_days', [0])[-1]) if ts.get('monthly_turnover_days') else 0
        
        # 态势判断
        if growth_rate > 100:
            trend_level = "critical"
            trend_desc = "严重累积🔴"
            trend_assessment = "库存资金翻倍增长，需立即控制采购"
        elif growth_rate > 50:
            trend_level = "warning"
            trend_desc = "持续累积⚠️"
            trend_assessment = "库存增长较快，建议优化库存策略"
        elif growth_rate > 0:
            trend_level = "normal"
            trend_desc = "温和增长🟡"
            trend_assessment = "库存小幅增长，关注周转效率"
        else:
            trend_level = "good"
            trend_desc = "有效控制✅"
            trend_assessment = "库存管理良好，保持现有策略"
        
        # TOP3呆滞物料
        top3_stagnant = stagnant.get('top_stagnant', [])[:3]
        top3_names = [f"{item['material_code']}({item['material_name']})" for item in top3_stagnant]
        top3_text = "、".join(top3_names) if top3_names else "无"
        
        # 二八原则分析
        all_stagnant = stagnant.get('all_stagnant', [])
        total_stagnant_amount = sum([item.get('current_amount', 0) for item in all_stagnant])
        
        # 找出占80%资金的物料
        cumulative = 0
        pareto_80_items = []
        for i, item in enumerate(all_stagnant):
            cumulative += item.get('current_amount', 0)
            pareto_80_items.append({
                'rank': i + 1,
                'code': item.get('material_code', ''),
                'name': item.get('material_name', ''),
                'abc': item.get('abc_class', ''),
                'amount_wan': round(item.get('current_amount', 0) / 10000, 1),
                'days': item.get('stagnant_days', 0),
                'priority': item.get('priority', 'P2')
            })
            if cumulative >= total_stagnant_amount * 0.8:
                break
        
        pareto_count = len(pareto_80_items)
        pareto_amount = round(cumulative / 100000000, 2)
        
        # 优先级分组统计
        priority_groups = stagnant.get('priority_groups', {})
        p0_count = len(priority_groups.get('P0', []))
        p1_count = len(priority_groups.get('P1', []))
        p2_count = len(priority_groups.get('P2', []))
        
        # ABC分类数据
        abc_data = {
            'a_count': abc.get('a_count', 0),
            'a_amount': round(abc.get('a_amount', 0) / 100000000, 2),
            'a_ratio': abc.get('a_ratio', 0),
            'b_count': abc.get('b_count', 0),
            'c_count': abc.get('c_count', 0),
            'a_items': abc.get('a_items', [])
        }
        
        # A类物料列表
        a_items_list = []
        for item in abc_data['a_items'][:10]:  # 取前10个展示
            a_items_list.append({
                'code': item.get('material_code', ''),
                'name': item.get('material_name', ''),
                'category': item.get('category', ''),
                'amount_wan': round(item.get('amount', 0) / 10000, 0),
                'ratio': round(item.get('amount_ratio', 0) * 100, 1),
                'abc': 'A',
                'stagnant_days': item.get('stagnant_days', 0)
            })
        
        # 异常数据
        exception_count = len(exceptions)
        negative_inventory = [e for e in exceptions if e.get('type') == '负库存']
        price_anomaly = [e for e in exceptions if e.get('type') == '单价异常']
        quantity_anomaly = [e for e in exceptions if e.get('type') == '数量异常']
        amount_anomaly = [e for e in exceptions if e.get('type') == '金额异常']
        
        # TOP5异常
        top5_exceptions = []
        for e in exceptions[:5]:
            top5_exceptions.append({
                'type': e.get('type', ''),
                'code': e.get('material_code', ''),
                'name': e.get('material_name', ''),
                'detail': e.get('detail', ''),
                'amount': e.get('amount', ''),
                'priority': '🔴紧急' if e.get('type') == '负库存' else '🟡高' if e.get('type') == '单价异常' else '🔵中'
            })
        
        return {
            'file_name': file_name,
            'period': f"{ts.get('start_month', 'N/A')} ~ {ts.get('end_month', 'N/A')}",
            'material_count': material_count,
            'months': months,
            'capital_data': capital_data,
            'stagnant_data': stagnant_data,
            'healthy_data': healthy_data,
            'ratio_data': ratio_data,
            'total_in': round(total_in, 1),
            'total_out': round(total_out, 1),
            'in_out_ratio': in_out_ratio,
            'latest_capital': latest_capital,
            'growth_rate': growth_rate,
            'avg_capital': avg_capital,
            'stagnant_count': stagnant_count,
            'stagnant_amount': stagnant_amount,
            'stagnant_ratio': stagnant_ratio_percent,
            'turnover_days': turnover_days,
            'trend_level': trend_level,
            'trend_desc': trend_desc,
            'trend_assessment': trend_assessment,
            'top3_text': top3_text,
            'pareto_count': pareto_count,
            'pareto_amount': pareto_amount,
            'pareto_items': pareto_80_items,
            'p0_count': p0_count,
            'p1_count': p1_count,
            'p2_count': p2_count,
            'abc': abc_data,
            'a_items': a_items_list,
            'exception_count': exception_count,
            'negative_count': len(negative_inventory),
            'price_count': len(price_anomaly),
            'quantity_count': len(quantity_anomaly),
            'amount_count': len(amount_anomaly),
            'top5_exceptions': top5_exceptions,
            'all_stagnant': all_stagnant,
            'all_exceptions': exceptions
        }
    
    def _render_cockpit_html(self, data: dict) -> str:
        """渲染驾驶舱风格HTML"""
        
        # 转义JSON数据用于JavaScript
        months_json = json.dumps(data['months'], ensure_ascii=False)
        capital_json = json.dumps(data['capital_data'])
        stagnant_json = json.dumps(data['stagnant_data'])
        healthy_json = json.dumps(data['healthy_data'])
        ratio_json = json.dumps(data['ratio_data'])
        pareto_items_json = json.dumps(data['pareto_items'], ensure_ascii=False)
        a_items_json = json.dumps(data['a_items'], ensure_ascii=False)
        top5_exceptions_json = json.dumps(data['top5_exceptions'], ensure_ascii=False)
        
        html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>库存健康度分析驾驶舱 - {data['file_name']}</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif;
            background: #0f172a;
            color: #e2e8f0;
            line-height: 1.5;
            min-height: 100vh;
        }}
        .cockpit {{
            max-width: 1920px;
            margin: 0 auto;
            padding: 12px 20px;
            height: 100vh;
            display: flex;
            flex-direction: column;
        }}
        
        /* 顶部 */
        .header {{
            background: linear-gradient(135deg, #1e3a5f 0%, #0d2137 100%);
            border: 1px solid #334155;
            color: white;
            padding: 10px 20px;
            border-radius: 10px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 10px;
            flex-shrink: 0;
        }}
        .header-title {{ font-size: 16px; font-weight: 600; color: #60a5fa; }}
        .header-meta {{ display: flex; gap: 16px; font-size: 11px; color: #94a3b8; }}
        
        /* 综述区 */
        .summary-section {{
            background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
            border: 1px solid #334155;
            border-radius: 10px;
            padding: 12px 16px;
            margin-bottom: 10px;
            flex-shrink: 0;
        }}
        .summary-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 8px;
        }}
        .summary-title {{ font-size: 13px; font-weight: 600; color: #60a5fa; }}
        .action-btn {{
            padding: 5px 12px;
            border: 1px solid #475569;
            border-radius: 5px;
            font-size: 11px;
            cursor: pointer;
            background: #1e293b;
            color: #e2e8f0;
        }}
        .action-btn:hover {{ background: #334155; }}
        
        .summary-text {{
            font-size: 12px;
            line-height: 1.7;
            color: #cbd5e1;
            margin-bottom: 10px;
        }}
        .summary-text .warning {{ color: #f87171; font-weight: 600; }}
        .summary-text .highlight {{ color: #fbbf24; font-weight: 600; }}
        .summary-text .urgent {{ 
            color: #ef4444; 
            font-weight: 600; 
            background: rgba(239, 68, 68, 0.15);
            padding: 2px 8px;
            border-radius: 4px;
        }}
        
        /* 立刻行动按钮 */
        .action-bar {{
            display: flex;
            gap: 10px;
        }}
        .action-btn-large {{
            flex: 1;
            padding: 12px 16px;
            border: 1px solid #334155;
            border-radius: 8px;
            background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
            cursor: pointer;
            transition: all 0.2s;
            display: flex;
            flex-direction: column;
            align-items: flex-start;
        }}
        .action-btn-large:hover {{ border-color: #60a5fa; }}
        .action-btn-large.critical {{ border-left: 3px solid #ef4444; }}
        .action-btn-large.warning {{ border-left: 3px solid #f59e0b; }}
        .action-btn-large.normal {{ border-left: 3px solid #3b82f6; }}
        
        .action-btn-title {{
            font-size: 12px;
            color: #94a3b8;
            margin-bottom: 4px;
        }}
        .action-btn-main {{
            font-size: 14px;
            font-weight: 600;
            color: #e2e8f0;
        }}
        .action-btn-sub {{
            font-size: 11px;
            color: #64748b;
            margin-top: 2px;
        }}
        .action-btn-amount {{
            font-size: 12px;
            color: #fbbf24;
            margin-top: 4px;
        }}
        
        /* 主内容 */
        .main-content {{
            flex: 1;
            display: flex;
            gap: 10px;
            min-height: 0;
        }}
        
        .left-panel {{
            width: 55%;
            display: flex;
            flex-direction: column;
            gap: 10px;
        }}
        
        .big-chart-card {{
            flex: 1;
            background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
            border: 1px solid #334155;
            border-radius: 10px;
            padding: 12px;
            display: flex;
            flex-direction: column;
            cursor: pointer;
            transition: all 0.2s;
        }}
        .big-chart-card:hover {{ border-color: #475569; }}
        .big-chart-card.warning {{ border-left: 3px solid #f59e0b; }}
        .big-chart-card.critical {{ border-left: 3px solid #ef4444; }}
        
        .chart-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 8px;
        }}
        .chart-title {{ font-size: 13px; font-weight: 600; color: #e2e8f0; }}
        .chart-badges {{ display: flex; gap: 8px; }}
        .badge {{
            font-size: 10px;
            padding: 2px 8px;
            border-radius: 4px;
        }}
        .badge.warning {{ background: rgba(245, 158, 11, 0.2); color: #fbbf24; }}
        .badge.critical {{ background: rgba(239, 68, 68, 0.2); color: #f87171; }}
        .badge.good {{ background: rgba(34, 197, 94, 0.2); color: #4ade80; }}
        .badge.normal {{ background: rgba(59, 130, 246, 0.2); color: #60a5fa; }}
        
        .chart-container {{
            flex: 1;
            min-height: 0;
            position: relative;
        }}
        
        .right-panel {{
            width: 45%;
            display: grid;
            grid-template-columns: 1fr;
            grid-template-rows: 1fr 1fr;
            gap: 10px;
        }}
        
        .small-chart-card {{
            background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
            border: 1px solid #334155;
            border-radius: 10px;
            padding: 12px;
            display: flex;
            flex-direction: column;
            cursor: pointer;
            transition: all 0.2s;
        }}
        .small-chart-card:hover {{ border-color: #475569; }}
        .small-chart-card.good {{ border-left: 3px solid #22c55e; }}
        .small-chart-card.normal {{ border-left: 3px solid #3b82f6; }}
        .small-chart-card.critical {{ border-left: 3px solid #ef4444; }}
        
        .small-chart-metrics {{
            display: flex;
            gap: 20px;
            margin-bottom: 8px;
        }}
        .metric-box {{ text-align: center; }}
        .metric-value {{ font-size: 20px; font-weight: 700; color: #e2e8f0; }}
        .metric-value.warning {{ color: #f87171; }}
        .metric-value.good {{ color: #4ade80; }}
        .metric-label {{ font-size: 10px; color: #64748b; }}
        
        .exception-list {{
            flex: 1;
            overflow-y: auto;
        }}
        .exception-item {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 8px 10px;
            background: rgba(30, 41, 59, 0.6);
            border-radius: 6px;
            margin-bottom: 6px;
            border-left: 2px solid #f59e0b;
        }}
        .exception-item.critical {{ border-left-color: #ef4444; }}
        .exception-info {{ flex: 1; }}
        .exception-type {{ font-size: 11px; color: #e2e8f0; font-weight: 500; }}
        .exception-detail {{ font-size: 10px; color: #94a3b8; }}
        .exception-amount {{ font-size: 11px; color: #f87171; text-align: right; }}
        
        .drill-hint {{
            font-size: 10px;
            color: #64748b;
            text-align: right;
            margin-top: 6px;
        }}
        
        /* 详情弹窗 */
        .modal-overlay {{
            display: none;
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: rgba(0,0,0,0.7);
            z-index: 1000;
            justify-content: center;
            align-items: center;
        }}
        .modal-overlay.active {{ display: flex; }}
        .modal-content {{
            background: #1e293b;
            border: 1px solid #334155;
            border-radius: 12px;
            padding: 20px;
            max-width: 1000px;
            max-height: 85vh;
            overflow-y: auto;
            width: 90%;
        }}
        .modal-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 16px;
            padding-bottom: 12px;
            border-bottom: 1px solid #334155;
        }}
        .modal-title {{ font-size: 16px; font-weight: 600; color: #60a5fa; }}
        .modal-close {{
            background: none;
            border: none;
            color: #94a3b8;
            font-size: 20px;
            cursor: pointer;
        }}
        .modal-close:hover {{ color: #e2e8f0; }}
        
        .detail-table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 11px;
        }}
        .detail-table th {{
            background: #2563eb;
            color: white;
            padding: 8px 10px;
            text-align: left;
        }}
        .detail-table td {{
            padding: 8px 10px;
            border-bottom: 1px solid #334155;
        }}
        .detail-table tr:hover {{ background: #334155; }}
        
        /* 紧急提示 */
        .urgent-banner {{
            background: linear-gradient(135deg, rgba(239, 68, 68, 0.2) 0%, rgba(239, 68, 68, 0.1) 100%);
            border: 1px solid #ef4444;
            border-radius: 8px;
            padding: 12px 16px;
            margin-bottom: 16px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        .urgent-text {{
            color: #f87171;
            font-weight: 600;
            font-size: 13px;
        }}
        .urgent-sub {{
            color: #94a3b8;
            font-size: 11px;
            margin-top: 4px;
        }}
        .download-btn {{
            background: #dc2626;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 6px;
            font-size: 12px;
            cursor: pointer;
            display: flex;
            align-items: center;
            gap: 6px;
        }}
        .download-btn:hover {{ background: #b91c1c; }}
        
        /* 二八原则说明 */
        .pareto-info {{
            background: rgba(59, 130, 246, 0.1);
            border-left: 3px solid #3b82f6;
            padding: 10px 12px;
            margin-bottom: 16px;
            border-radius: 0 6px 6px 0;
        }}
        .pareto-info-title {{
            color: #60a5fa;
            font-weight: 600;
            font-size: 12px;
            margin-bottom: 4px;
        }}
        .pareto-info-text {{
            color: #94a3b8;
            font-size: 11px;
        }}
    </style>
</head>
<body>
    <div class="cockpit">
        <!-- 顶部 -->
        <div class="header">
            <div class="header-title">📊 库存健康度分析驾驶舱</div>
            <div class="header-meta">
                <span>📁 {data['file_name']}</span>
                <span>📅 {data['period']}</span>
                <span>📦 {data['material_count']}种物料</span>
            </div>
        </div>
        
        <!-- 综述区 -->
        <div class="summary-section">
            <div class="summary-header">
                <div class="summary-title">📋 本月库存管理综述</div>
                <button class="action-btn" onclick="showRules()">📖 分析规则说明</button>
            </div>
            <div class="summary-text">
                整体来看，全年库存呈现<span class="warning">"{data['trend_desc'].replace('🔴', '').replace('⚠️', '').replace('🟡', '').replace('✅', '')}"</span>态势。
                12月末库存资金达<span class="highlight">¥{data['latest_capital']:.2f}亿</span>，较1月增长<span class="warning">{data['growth_rate']:.0f}%</span>。
                <span class="urgent">呆滞物料{data['stagnant_count']}种，金额¥{data['stagnant_amount']:.2f}亿（占{data['stagnant_ratio']:.1f}%）</span>，其中
                <span class="highlight">{data['top3_text']}</span>三种物料占压资金较高。
                进出库比例<span class="warning">{data['in_out_ratio']:.2f}:1</span>，入库速度持续高于出库，建议控制采购节奏。
                <br><br>
                <strong>A类物料（二八原则）：</strong> 占总金额<span class="highlight">{data['abc']['a_ratio']*100:.1f}%</span>，共{data['abc']['a_count']}种。
            </div>
            
            <!-- 立刻行动按钮 -->
            <div class="action-bar">
                <div class="action-btn-large critical" onclick="showDetail('stagnant')">
                    <div class="action-btn-title">⚠️ 呆滞物料处置</div>
                    <div class="action-btn-main">{data['stagnant_count']}种需紧急处理（占呆滞资金100%）</div>
                    <div class="action-btn-sub">按二八原则优先处理TOP {data['pareto_count']}种 | 呆滞{data['pareto_items'][0]['days'] if data['pareto_items'] else 0}-{data['pareto_items'][-1]['days'] if data['pareto_items'] else 0}天</div>
                    <div class="action-btn-amount">可释放资金 ¥{data['pareto_amount']:.2f}亿 → 点击查看完整清单</div>
                </div>
                
                <div class="action-btn-large warning" onclick="showDetail('abc')">
                    <div class="action-btn-title">📊 ABC分类监控</div>
                    <div class="action-btn-main">A类{data['abc']['a_count']}种需重点关注（占资金{data['abc']['a_ratio']*100:.0f}%）</div>
                    <div class="action-btn-sub">A类占金额{data['abc']['a_ratio']*100:.1f}% | B类{data['abc']['b_count']}种 | C类{data['abc']['c_count']}种</div>
                    <div class="action-btn-amount">A类资金 ¥{data['abc']['a_amount']:.2f}亿 → 点击查看分类清单</div>
                </div>
                
                <div class="action-btn-large normal" onclick="showDetail('exception')">
                    <div class="action-btn-title">🔍 单据异常情况监控</div>
                    <div class="action-btn-main">{data['exception_count']}笔异常待核实（重点处理前20）</div>
                    <div class="action-btn-sub">单价{data['price_count']}种 | 数量{data['quantity_count']}笔 | 金额{data['amount_count']}笔 | 负库存{data['negative_count']}种</div>
                    <div class="action-btn-amount">涉及金额 待核算 → 点击查看异常清单</div>
                </div>
            </div>
        </div>
        
        <!-- 主内容 -->
        <div class="main-content">
            <!-- 左侧：2个大图表 -->
            <div class="left-panel">
                
                <!-- 资金占用趋势 -->
                <div class="big-chart-card warning" onclick="showDetail('capital')">
                    <div class="chart-header">
                        <span class="chart-title">💰 资金占用趋势</span>
                        <div class="chart-badges">
                            <span class="badge">12月库存 ¥{data['latest_capital']:.2f}亿</span>
                            <span class="badge warning">较1月+{data['growth_rate']:.0f}%</span>
                            <span class="badge warning">月均¥{data['avg_capital']:.2f}亿</span>
                        </div>
                    </div>
                    <div class="chart-container">
                        <canvas id="chartCapital"></canvas>
                    </div>
                    <div class="drill-hint">🔍 点击下钻查看月度明细分析</div>
                </div>
                
                <!-- 呆滞风险 -->
                <div class="big-chart-card critical" onclick="showDetail('stagnant_trend')">
                    <div class="chart-header">
                        <span class="chart-title">⚠️ 呆滞风险趋势（健康资金 vs 呆滞资金）</span>
                        <div class="chart-badges">
                            <span class="badge critical">呆滞资金 ¥{data['stagnant_amount']:.2f}亿({data['stagnant_ratio']:.1f}%)</span>
                            <span class="badge warning">+{data['stagnant_count']}种需紧急处理</span>
                        </div>
                    </div>
                    <div class="chart-container">
                        <canvas id="chartStagnant"></canvas>
                    </div>
                    <div class="drill-hint">🔍 点击下钻查看呆滞物料清单（按资金二八排序）</div>
                </div>
            </div>
            
            <!-- 右侧：2个小卡片 -->
            <div class="right-panel">
                
                <!-- 库存流动效率 -->
                <div class="small-chart-card good" onclick="showDetail('turnover')">
                    <div class="chart-header">
                        <span class="chart-title">🔄 库存流动效率</span>
                        <span class="badge warning">需关注</span>
                    </div>
                    
                    <div class="small-chart-metrics">
                        <div class="metric-box">
                            <div class="metric-value {'warning' if data['in_out_ratio'] > 1.5 else 'good'}">{data['in_out_ratio']:.2f}:1</div>
                            <div class="metric-label">全年进销比</div>
                            <div class="metric-label" style="color:{'#fbbf24' if data['in_out_ratio'] > 1.5 else '#4ade80'};">{'快入慢出⚠️' if data['in_out_ratio'] > 1.5 else '基本平衡'}</div>
                        </div>
                        <div class="metric-box">
                            <div class="metric-value">¥{data['total_in']:.1f}亿</div>
                            <div class="metric-label">全年入库</div>
                            <div class="metric-label" style="color:#60a5fa;">出库¥{data['total_out']:.1f}亿</div>
                        </div>
                    </div>
                    
                    <div class="chart-container" style="flex:1;">
                        <canvas id="chartTurnover"></canvas>
                    </div>
                    
                    <div class="drill-hint">🔍 点击下钻查看进出库匹配详情</div>
                </div>
                
                <!-- 单据异常检测 -->
                <div class="small-chart-card critical" onclick="showDetail('exception')">
                    <div class="chart-header">
                        <span class="chart-title">🔍 单据异常情况监控（TOP 5）</span>
                        <span class="badge critical">{data['exception_count']}笔异常</span>
                    </div>
                    
                    <div class="exception-list">
                        {''.join([f"""
                        <div class="exception-item {'critical' if e['type'] == '负库存' else ''}">
                            <div class="exception-info">
                                <div class="exception-type">【{e['type']}】{e['code']} {e['name']}</div>
                                <div class="exception-detail">{e['detail']}</div>
                            </div>
                            <div class="exception-amount">{e['priority']}</div>
                        </div>
                        """ for e in data['top5_exceptions']])}
                    </div>
                    
                    <div class="drill-hint">🔍 点击下钻查看全部{data['exception_count']}笔异常详情</div>
                </div>
            </div>
        </div>
    </div>

    <!-- 详情弹窗 -->
    <div class="modal-overlay" id="detailModal">
        <div class="modal-content">
            <div class="modal-header">
                <div class="modal-title" id="modalTitle">详情</div>
                <button class="modal-close" onclick="closeModal()">×</button>
            </div>
            <div id="modalBody"></div>
        </div>
    </div>

    <script>
        // 月份数据
        const months = {months_json};
        
        // 月度库存资金（亿为单位）
        const capitalData = {capital_json};
        
        // 呆滞资金估算
        const stagnantData = {stagnant_json};
        const healthyData = {healthy_json};
        
        // 月度进销比
        const ratioData = {ratio_json};
        
        // 呆滞物料数据（二八原则TOP列表）
        const stagnantDataList = {pareto_items_json};
        
        // A类物料数据
        const aClassItems = {a_items_json};
        
        // TOP5异常
        const top5Exceptions = {top5_exceptions_json};
        
        // ABC统计数据
        const abcStats = {{
            aCount: {data['abc']['a_count']},
            aAmount: {data['abc']['a_amount']:.2f},
            aRatio: {data['abc']['a_ratio']*100:.1f},
            bCount: {data['abc']['b_count']},
            cCount: {data['abc']['c_count']}
        }};
        
        // 1. 资金占用趋势
        new Chart(document.getElementById('chartCapital'), {{
            type: 'line',
            data: {{
                labels: months,
                datasets: [{{
                    label: '资金占用',
                    data: capitalData,
                    borderColor: '#f59e0b',
                    backgroundColor: 'rgba(245, 158, 11, 0.15)',
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4,
                    pointRadius: 4,
                    pointBackgroundColor: '#f59e0b'
                }}, {{
                    label: '月均基准(¥{data['avg_capital']:.2f}亿)',
                    data: Array(months.length).fill({data['avg_capital']:.2f}),
                    borderColor: '#64748b',
                    borderWidth: 1,
                    borderDash: [5, 5],
                    pointRadius: 0
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                interaction: {{ intersect: false, mode: 'index' }},
                plugins: {{
                    legend: {{ labels: {{ color: '#94a3b8', font: {{ size: 10 }}, boxWidth: 10 }} }}
                }},
                scales: {{
                    x: {{ grid: {{ color: '#334155' }}, ticks: {{ color: '#64748b', font: {{ size: 10 }} }} }},
                    y: {{ grid: {{ color: '#334155' }}, ticks: {{ color: '#64748b', font: {{ size: 10 }}, callback: v => '¥' + v.toFixed(1) + '亿' }} }}
                }}
            }}
        }});
        
        // 2. 呆滞风险
        new Chart(document.getElementById('chartStagnant'), {{
            type: 'line',
            data: {{
                labels: months,
                datasets: [{{
                    label: '呆滞资金',
                    data: stagnantData,
                    borderColor: '#ef4444',
                    backgroundColor: 'rgba(239, 68, 68, 0.35)',
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4,
                    pointRadius: 3
                }}, {{
                    label: '健康资金',
                    data: healthyData,
                    borderColor: '#22c55e',
                    backgroundColor: 'rgba(34, 197, 94, 0.15)',
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4,
                    pointRadius: 0
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                interaction: {{ intersect: false, mode: 'index' }},
                plugins: {{
                    legend: {{ labels: {{ color: '#94a3b8', font: {{ size: 10 }}, boxWidth: 10 }} }}
                }},
                scales: {{
                    x: {{ grid: {{ color: '#334155' }}, ticks: {{ color: '#64748b', font: {{ size: 10 }} }} }},
                    y: {{ stacked: true, grid: {{ color: '#334155' }}, ticks: {{ color: '#64748b', font: {{ size: 10 }}, callback: v => '¥' + v.toFixed(1) + '亿' }} }}
                }}
            }}
        }});
        
        // 3. 库存流动效率
        new Chart(document.getElementById('chartTurnover'), {{
            type: 'line',
            data: {{
                labels: months,
                datasets: [{{
                    label: '进销比',
                    data: ratioData,
                    borderColor: '#f59e0b',
                    backgroundColor: 'rgba(245, 158, 11, 0.1)',
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4,
                    pointRadius: 3
                }}, {{
                    label: '平衡线(1:1)',
                    data: Array(months.length).fill(1),
                    borderColor: '#22c55e',
                    borderWidth: 1,
                    borderDash: [5, 5],
                    pointRadius: 0
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{
                    legend: {{ labels: {{ color: '#94a3b8', font: {{ size: 9 }}, boxWidth: 8 }} }}
                }},
                scales: {{
                    x: {{ grid: {{ color: '#334155' }}, ticks: {{ color: '#64748b', font: {{ size: 9 }} }} }},
                    y: {{ grid: {{ color: '#334155' }}, ticks: {{ color: '#f59e0b', font: {{ size: 9 }} }} }}
                }}
            }}
        }});
        
        // 弹窗功能
        function showDetail(type) {{
            const modal = document.getElementById('detailModal');
            const title = document.getElementById('modalTitle');
            const body = document.getElementById('modalBody');
            
            modal.classList.add('active');
            
            if (type === 'stagnant') {{
                title.innerHTML = '⚠️ 呆滞物料清单（二八原则，TOP ' + stagnantDataList.length + '）';
                
                let tableRows = stagnantDataList.map(item => 
                    `<tr style="${{item.priority === 'P0' ? 'background:rgba(239,68,68,0.2)' : item.days > 180 ? 'background:rgba(239,68,68,0.1)' : ''}}">
                        <td>${{item.rank}}</td>
                        <td>${{item.code}}</td>
                        <td>${{item.name}}</td>
                        <td>${{item.abc}}</td>
                        <td>¥${{item.amount_wan}}万</td>
                        <td>${{item.days}}天</td>
                        <td><span style="color:${{item.priority === 'P0' ? '#ef4444' : item.days > 180 ? '#f87171' : '#94a3b8'}}">${{item.priority}}</span></td>
                        <td>${{item.days > 180 ? '报废' : item.days > 120 ? '打折清仓' : '调拨'}}</td>
                    </tr>`
                ).join('');
                
                body.innerHTML = `
                    <div class="urgent-banner">
                        <div>
                            <div class="urgent-text">⚠️ 一周内必须处理和解决 - 紧急行动指南</div>
                            <div class="urgent-sub">TOP ${{stagnantDataList.length}}呆滞物料占呆滞总额80%，建议优先处理P0级和超180天物料</div>
                        </div>
                        <button class="download-btn" onclick="downloadCSV('stagnant')">
                            📥 下载全部呆滞清单（二八原则前80%资金）
                        </button>
                    </div>
                    
                    <div class="pareto-info">
                        <div class="pareto-info-title">📊 二八原则分析</div>
                        <div class="pareto-info-text">
                            呆滞物料共{data['stagnant_count']}种，总金额¥{data['stagnant_amount']:.2f}亿。
                            按二八原则，前${{stagnantDataList.length}}种占呆滞资金约80%。
                            建议集中资源优先处理这些物料，可快速释放¥{data['pareto_amount']:.2f}亿资金。
                        </div>
                    </div>
                    
                    <table class="detail-table">
                        <tr>
                            <th>排名</th><th>物料编码</th><th>物料名称</th><th>ABC</th>
                            <th>呆滞金额</th><th>呆滞天数</th><th>优先级</th><th>建议处置</th>
                        </tr>
                        ${{tableRows}}
                    </table>
                    
                    <p style="margin-top:12px;font-size:11px;color:#94a3b8;">
                        注：显示呆滞物料中资金占用最高的TOP ${{stagnantDataList.length}}（按二八原则），共{data['stagnant_count']}种呆滞物料，合计¥{data['stagnant_amount']:.2f}亿。
                        <span style="color:#ef4444;">🔴P0级 ⚠️超180天严重呆滞</span>
                    </p>
                `;
            }} else if (type === 'abc') {{
                let aTableRows = aClassItems.map(item => 
                    `<tr style="${{item.stagnant_days > 180 ? 'background:rgba(239,68,68,0.2)' : item.stagnant_days > 90 ? 'background:rgba(245,158,11,0.1)' : ''}}">
                        <td>${{item.code}}</td>
                        <td>${{item.name}}</td>
                        <td>${{item.category}}</td>
                        <td>¥${{item.amount_wan}}万</td>
                        <td>${{item.ratio}}%</td>
                        <td>A</td>
                        <td style="color:${{item.stagnant_days > 180 ? '#ef4444' : item.stagnant_days > 90 ? '#fbbf24' : '#94a3b8'}}">${{item.stagnant_days > 0 ? item.stagnant_days + '天' : '-'}}</td>
                    </tr>`
                ).join('');
                
                body.innerHTML = `
                    <div class="pareto-info">
                        <div class="pareto-info-title">📊 二八原则分析结果</div>
                        <div class="pareto-info-text">
                            • A类：${{abcStats.aCount}}种（约21.8%）→ 占资金${{abcStats.aRatio.toFixed(1)}}%<br>
                            • B类：${{abcStats.bCount}}种（约22.7%）→ 占资金15.0%<br>
                            • C类：${{abcStats.cCount}}种（约32.4%）→ 占资金5.0%
                        </div>
                    </div>
                    
                    <div style="display:flex;gap:10px;margin-bottom:16px;">
                        <button class="download-btn" onclick="downloadCSV('abc_a')">📥 下载A类全部清单（${{abcStats.aCount}}种）</button>
                    </div>
                    
                    <table class="detail-table">
                        <tr><th>物料编码</th><th>物料名称</th><th>物料类别</th><th>库存金额</th><th>金额占比</th><th>ABC</th><th>呆滞天数</th></tr>
                        ${{aTableRows}}
                    </table>
                    
                    <p style="margin-top:12px;font-size:11px;color:#94a3b8;">
                        显示A类物料中资金占用最高的TOP ${{aClassItems.length}}，共${{abcStats.aCount}}种A类物料，合计¥${{abcStats.aAmount}}亿。
                        <span style="color:#ef4444;">🔴超180天呆滞 ⚠️超90天呆滞</span>
                    </p>
                `;
            }} else if (type === 'exception') {{
                title.innerHTML = '🔍 单据异常情况监控（共{data['exception_count']}笔）';
                
                body.innerHTML = `
                    <div class="urgent-banner">
                        <div>
                            <div class="urgent-text">⚠️ 异常单据需优先核实 - 影响成本核算准确性</div>
                            <div class="urgent-sub">建议优先处理负库存和超大金额单，避免财务风险</div>
                        </div>
                        <button class="download-btn" onclick="downloadCSV('exception')">
                            📥 下载全部异常清单（{data['exception_count']}笔）
                        </button>
                    </div>
                    
                    <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:16px;">
                        <div class="pareto-info" style="border-left-color:#ef4444;">
                            <div class="pareto-info-title" style="color:#f87171;">🔴 负库存异常（{data['negative_count']}种）- 最高优先级</div>
                            <div class="pareto-info-text">
                                系统库存为负，需立即核查出库记录
                            </div>
                        </div>
                        
                        <div class="pareto-info" style="border-left-color:#f59e0b;">
                            <div class="pareto-info-title" style="color:#fbbf24;">🟡 单价异常（{data['price_count']}种）</div>
                            <div class="pareto-info-text">
                                同一物料不同批次单价波动>30%
                            </div>
                        </div>
                        
                        <div class="pareto-info" style="border-left-color:#3b82f6;">
                            <div class="pareto-info-title">🔵 数量异常（{data['quantity_count']}笔）</div>
                            <div class="pareto-info-text">
                                超大入库/出库单（>95%分位数）
                            </div>
                        </div>
                        
                        <div class="pareto-info" style="border-left-color:#8b5cf6;">
                            <div class="pareto-info-title" style="color:#a78bfa;">🟣 金额异常（{data['amount_count']}笔）</div>
                            <div class="pareto-info-text">
                                超大金额单（>95%分位数）
                            </div>
                        </div>
                    </div>
                    
                    <p style="font-size:11px;color:#94a3b8;margin-top:12px;">
                        详细异常清单可通过下载CSV获取
                    </p>
                `;
            }} else if (type === 'capital') {{
                title.innerHTML = '💰 资金占用月度明细';
                
                let capitalRows = months.map((m, i) => 
                    `<tr style="${{i === months.length-1 ? 'background:rgba(245,158,11,0.2)' : ''}}">
                        <td><strong>${{m}}</strong></td>
                        <td>¥${{capitalData[i].toFixed(2)}}亿</td>
                        <td>¥${{(capitalData[i] - (i>0?capitalData[i-1]:0)).toFixed(2)}}亿</td>
                        <td style="color:${{capitalData[i] > 10 ? '#f87171' : '#94a3b8'}}">${{i === 0 ? '-' : ((capitalData[i]-capitalData[i-1])/capitalData[i-1]*100).toFixed(1) + '%'}}</td>
                    </tr>`
                ).join('');
                
                body.innerHTML = `
                    <div class="pareto-info">
                        <div class="pareto-info-title">📊 全年资金占用分析</div>
                        <div class="pareto-info-text">
                            12月末库存资金¥{data['latest_capital']:.2f}亿，较1月增长{data['growth_rate']:.0f}%。月均资金占用¥{data['avg_capital']:.2f}亿。
                            全年累计入库¥{data['total_in']:.1f}亿，出库¥{data['total_out']:.1f}亿。
                        </div>
                    </div>
                    
                    <button class="download-btn" onclick="downloadCSV('capital')" style="margin-bottom:16px;">📥 下载月度资金明细</button>
                    
                    <table class="detail-table">
                        <tr><th>月份</th><th>期末库存资金</th><th>较上月变化</th><th>环比</th></tr>
                        ${{capitalRows}}
                    </table>
                `;
            }} else if (type === 'turnover') {{
                title.innerHTML = '🔄 进出库匹配详情';
                
                let turnoverRows = months.map((m, i) => 
                    `<tr style="${{ratioData[i] > 2 ? 'background:rgba(239,68,68,0.2)' : ''}}">
                        <td>${{m}}</td>
                        <td>${{ratioData[i].toFixed(2)}}:1</td>
                        <td style="color:${{ratioData[i] > 1.5 ? '#f87171' : '#4ade80'}}">${{ratioData[i] > 1.5 ? '快入慢出📈' : '基本平衡'}}</td>
                    </tr>`
                ).join('');
                
                body.innerHTML = `
                    <div class="pareto-info" style="border-left-color:#ef4444;">
                        <div class="pareto-info-title" style="color:#f87171;">⚠️ 库存持续累积预警</div>
                        <div class="pareto-info-text">
                            全年进销比 {data['in_out_ratio']:.2f}:1，累计入库¥{data['total_in']:.1f}亿，出库¥{data['total_out']:.1f}亿。
                            建议立即控制入库节奏，将进销比降至1.2:1以下。
                        </div>
                    </div>
                    
                    <button class="download-btn" onclick="downloadCSV('turnover')" style="margin-bottom:16px;">📥 下载进出库明细</button>
                    
                    <table class="detail-table">
                        <tr><th>月份</th><th>进销比</th><th>趋势判断</th></tr>
                        ${{turnoverRows}}
                    </table>
                `;
            }} else if (type === 'stagnant_trend') {{
                showDetail('stagnant');
            }}
        }}
        
        function closeModal() {{
            document.getElementById('detailModal').classList.remove('active');
        }}
        
        function downloadCSV(type) {{
            const downloads = {{
                'stagnant': '呆滞物料清单_TOP80资金.csv',
                'abc_a': 'ABC分类_A类物料清单.csv',
                'exception': '单据异常清单_全部.csv',
                'capital': '月度资金占用明细.csv',
                'turnover': '进出库匹配明细.csv'
            }};
            
            alert(`📥 正在下载：${{downloads[type] || '数据文件.csv'}}\\n\\n文件将保存到：/exports/ 目录\\n\\n实际项目中这里会生成并下载真实的CSV文件。`);
        }}
        
        function showRules() {{
            alert(`📖 分析规则说明

═══════════════════════════════════════

【呆滞物料判定规则】

• 呆滞天数阈值：90天（默认）
• 严重呆滞阈值：180天（默认）

判定逻辑：
  呆滞物料 = 超过90天无出库记录的物料
  严重呆滞 = 超过180天无出库记录的物料

【ABC分类规则】（二八原则）

• A类：累计金额占比 ≤ 80%（约20%物料）
• B类：累计金额占比 80%-95%（约30%物料）
• C类：累计金额占比 > 95%（约50%物料）

【库存资金计算】

• 按加权平均成本法计算
• 公式：Σ(库存数量 × 加权平均单价)

【单据异常检测规则】

• 单价异常：同一物料单价波动 > 30%
• 数量异常：单笔 > 95%分位数
• 金额异常：单笔 > 95%分位数
• 负库存：库存数量为负

【二八原则应用】

• 呆滞清单：显示前${{stagnantDataList.length}}种（占呆滞资金~80%）
• ABC分类：A类物料重点监控
• 异常单据：按优先级排序，重点处理前20

═══════════════════════════════════════`);
        }}
        
        // 点击遮罩关闭弹窗
        document.getElementById('detailModal').addEventListener('click', function(e) {{
            if (e.target === this) closeModal();
        }});
    </script>
</body>
</html>'''
        
        return html


# 兼容旧版本
ReportGenerator = ReportGeneratorV2
