"""
报告生成模块 - 生成HTML报告
"""

import json
import base64
from datetime import datetime
from pathlib import Path
from typing import Dict


class ReportGenerator:
    """报告生成器"""
    
    def __init__(self):
        self.template_dir = Path(__file__).parent.parent / 'templates'
    
    def generate(self, analysis_result: Dict) -> str:
        """
        生成HTML报告
        
        Args:
            analysis_result: 分析结果数据
            
        Returns:
            报告文件路径
        """
        
        # 准备数据
        report_data = self._prepare_data(analysis_result)
        
        # 生成HTML
        html_content = self._generate_html(report_data)
        
        # 保存文件
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        report_path = f"/tmp/inventory_report_{timestamp}.html"
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return report_path
    
    def _prepare_data(self, result: Dict) -> Dict:
        """准备报告数据"""
        
        ts = result.get('time_series', {})
        stagnant = result.get('stagnant', {})
        abc = result.get('abc', {})
        exceptions = result.get('exceptions', [])
        
        # 最新月份数据
        latest_capital = ts.get('monthly_capital', [])[-1] if ts.get('monthly_capital') else 0
        prev_capital = ts.get('monthly_capital', [])[-2] if len(ts.get('monthly_capital', [])) > 1 else latest_capital
        capital_change = latest_capital - prev_capital
        capital_change_pct = (capital_change / prev_capital * 100) if prev_capital > 0 else 0
        
        latest_turnover = ts.get('monthly_turnover_days', [])[-1] if ts.get('monthly_turnover_days') else 0
        prev_turnover = ts.get('monthly_turnover_days', [])[-2] if len(ts.get('monthly_turnover_days', [])) > 1 else latest_turnover
        
        in_out_ratio = ts.get('in_out_ratio', [])[-1] if ts.get('in_out_ratio') else 0
        
        return {
            'file_name': result.get('file_name', 'Unknown'),
            'analysis_time': result.get('analysis_time', datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
            'time_range': f"{ts.get('start_month', 'N/A')} ~ {ts.get('end_month', 'N/A')}",
            'material_count': ts.get('material_count', 0),
            'transaction_count': ts.get('transaction_count', 0),
            
            # 资金占用
            'current_capital': latest_capital,
            'capital_change': capital_change,
            'capital_change_pct': capital_change_pct,
            'monthly_capital': ts.get('monthly_capital', []),
            'months': ts.get('months', []),
            
            # 呆滞
            'stagnant_count': stagnant.get('stagnant_count', 0),
            'stagnant_amount': stagnant.get('stagnant_amount', 0),
            'severe_count': stagnant.get('severe_count', 0),
            'top_stagnant': stagnant.get('top_stagnant', [])[:10],
            'monthly_stagnant': stagnant.get('monthly_stagnant_trend', []),
            
            # 周转
            'turnover_days': latest_turnover,
            'turnover_change': latest_turnover - prev_turnover,
            'in_out_ratio': in_out_ratio,
            'monthly_turnover': ts.get('monthly_turnover_days', []),
            'monthly_in': ts.get('monthly_in', []),
            'monthly_out': ts.get('monthly_out', []),
            
            # ABC
            'abc_a_count': abc.get('a_count', 0),
            'abc_a_ratio': abc.get('a_ratio', 0),
            
            # 异常
            'exception_count': len(exceptions),
            'exceptions': exceptions[:10],  # 前10个
            'exception_total_impact': sum(e.get('amount_impact', 0) for e in exceptions)
        }
    
    def _generate_html(self, data: Dict) -> str:
        """生成HTML内容"""
        
        # 将数据转为JSON嵌入
        chart_data = json.dumps({
            'months': data['months'],
            'capital': data['monthly_capital'],
            'stagnant': data['monthly_stagnant'],
            'turnover': data['monthly_turnover'],
            'in': data['monthly_in'],
            'out': data['monthly_out'],
            'in_out_ratio': data['in_out_ratio']
        })
        
        # 构建呆滞物料表格
        stagnant_rows = ""
        for item in data['top_stagnant']:
            stagnant_rows += f"""
                <tr>
                    <td>{item['material_code']}</td>
                    <td>{item.get('material_name', item['material_code'])}</td>
                    <td>¥{item['stagnant_amount']/10000:.2f}万</td>
                    <td>{item['stagnant_days']}天</td>
                    <td>{item['last_out_date'] or '从未出库'}</td>
                </tr>
            """
        
        # 构建异常列表
        exception_rows = ""
        for ex in data['exceptions']:
            color = "#f87171" if ex.get('severity') == 'high' else "#fbbf24"
            exception_rows += f"""
                <div style="border-left:3px solid {color};padding:10px;margin:8px 0;background:#1e293b;border-radius:5px;">
                    <div style="font-weight:600;color:#e2e8f0;">{ex['type_name']} - {ex['material_code']}</div>
                    <div style="font-size:12px;color:#94a3b8;margin:4px 0;">{ex['description']}</div>
                    <div style="display:flex;justify-content:space-between;">
                        <span style="font-size:11px;color:#64748b;">涉及金额: ¥{ex['amount_impact']/10000:.1f}万</span>
                        <span style="font-size:11px;color:#60a5fa;">建议: {ex['suggestion']}</span>
                    </div>
                </div>
            """
        
        html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>库存健康度分析报告 - {data['file_name']}</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', sans-serif; 
               background: #0f172a; color: #e2e8f0; margin: 0; padding: 20px; }}
        .container {{ max-width: 1400px; margin: 0 auto; }}
        .header {{ background: linear-gradient(135deg, #1e3a5f 0%, #0d2137 100%); 
                   padding: 20px; border-radius: 12px; margin-bottom: 20px; }}
        .header h1 {{ margin: 0; color: #60a5fa; font-size: 24px; }}
        .header-meta {{ color: #94a3b8; font-size: 14px; margin-top: 10px; }}
        
        .summary {{ background: #1e293b; padding: 20px; border-radius: 12px; margin-bottom: 20px;
                    border: 1px solid #334155; }}
        .summary h2 {{ color: #60a5fa; margin-top: 0; }}
        
        .metrics {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 15px; margin: 20px 0; }}
        .metric-card {{ background: #1e293b; padding: 15px; border-radius: 10px; 
                       border-left: 3px solid #3b82f6; }}
        .metric-card.warning {{ border-left-color: #f59e0b; }}
        .metric-card.critical {{ border-left-color: #ef4444; }}
        .metric-card.good {{ border-left-color: #22c55e; }}
        .metric-value {{ font-size: 24px; font-weight: 700; }}
        .metric-label {{ font-size: 12px; color: #94a3b8; }}
        .metric-change {{ font-size: 12px; margin-top: 4px; }}
        
        .chart-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 20px; }}
        .chart-card {{ background: #1e293b; padding: 20px; border-radius: 12px; 
                      border: 1px solid #334155; }}
        .chart-card h3 {{ margin-top: 0; color: #e2e8f0; }}
        .chart-container {{ height: 250px; }}
        
        table {{ width: 100%; border-collapse: collapse; margin-top: 15px; }}
        th {{ background: #2563eb; color: white; padding: 10px; text-align: left; }}
        td {{ padding: 10px; border-bottom: 1px solid #334155; }}
        tr:hover {{ background: #334155; }}
        
        .section {{ background: #1e293b; padding: 20px; border-radius: 12px; 
                   margin: 20px 0; border: 1px solid #334155; }}
        .section h2 {{ color: #60a5fa; margin-top: 0; }}
        
        .print-btn {{ background: #2563eb; color: white; border: none; padding: 10px 20px; 
                     border-radius: 6px; cursor: pointer; font-size: 14px; }}
        .print-btn:hover {{ background: #3b82f6; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 库存健康度分析报告</h1>
            <div class="header-meta">
                分析文件: {data['file_name']} | 
                分析时间: {data['analysis_time']} | 
                数据期间: {data['time_range']} | 
                物料种类: {data['material_count']}种 | 
                交易笔数: {data['transaction_count']}笔
            </div>
        </div>
        
        <div class="summary">
            <h2>📋 分析摘要</h2>
            <div class="metrics">
                <div class="metric-card {'warning' if data['capital_change'] > 0 else 'good'}">
                    <div class="metric-value">¥{data['current_capital']/10000:.0f}万</div>
                    <div class="metric-label">当月占用资金</div>
                    <div class="metric-change" style="color:{'#f87171' if data['capital_change']>0 else '#4ade80'}">
                        {'↗' if data['capital_change']>0 else '↘'} {data['capital_change']/10000:+.0f}万 ({data['capital_change_pct']:+.1f}%)
                    </div>
                </div>
                
                <div class="metric-card {'critical' if data['stagnant_count']>50 else 'warning'}">
                    <div class="metric-value">¥{data['stagnant_amount']/10000:.1f}万</div>
                    <div class="metric-label">呆滞资金 ({data['stagnant_count']}种)</div>
                    <div class="metric-change" style="color:#fbbf24;">严重呆滞 {data['severe_count']} 种</div>
                </div>
                
                <div class="metric-card {'good' if data['turnover_change']<0 else 'warning'}">
                    <div class="metric-value">{data['turnover_days']:.0f}天</div>
                    <div class="metric-label">周转天数</div>
                    <div class="metric-change" style="color:{'#4ade80' if data['turnover_change']<0 else '#f87171'}">
                        {'↘' if data['turnover_change']<0 else '↗'} {abs(data['turnover_change']):.0f}天
                    </div>
                </div>
                
                <div class="metric-card">
                    <div class="metric-value">{data['abc_a_count']}</div>
                    <div class="metric-label">A类物料 (占资金{data['abc_a_ratio']*100:.0f}%)</div>
                    <div class="metric-change" style="color:#60a5fa;">重点监控对象</div>
                </div>
            </div>
        </div>
        
        <div class="chart-grid">
            <div class="chart-card">
                <h3>💰 资金占用趋势</h3>
                <div class="chart-container">
                    <canvas id="capitalChart"></canvas>
                </div>
            </div>
            
            <div class="chart-card">
                <h3>⚠️ 呆滞风险趋势</h3>
                <div class="chart-container">
                    <canvas id="stagnantChart"></canvas>
                </div>
            </div>
        </div>
        
        <div class="section">
            <h2>⚠️ 呆滞物料TOP10（按资金排序）</h2>
            <table>
                <thead>
                    <tr>
                        <th>物料编码</th>
                        <th>物料名称</th>
                        <th>呆滞金额</th>
                        <th>呆滞天数</th>
                        <th>最后出库日期</th>
                    </tr>
                </thead>
                <tbody>
                    {stagnant_rows}
                </tbody>
            </table>
        </div>
        
        <div class="section">
            <h2>🔍 数据异常检测 ({data['exception_count']}笔，涉及¥{data['exception_total_impact']/10000:.1f}万)</h2>
            {exception_rows}
        </div>
        
        <div style="text-align:center;margin-top:30px;">
            <button class="print-btn" onclick="window.print()">🖨️ 打印报告 / 另存为PDF</button>
        </div>
    </div>
    
    <script>
        const data = {chart_data};
        
        // 资金占用趋势图
        new Chart(document.getElementById('capitalChart'), {{
            type: 'line',
            data: {{
                labels: data.months,
                datasets: [{{
                    label: '资金占用',
                    data: data.capital,
                    borderColor: '#f59e0b',
                    backgroundColor: 'rgba(245, 158, 11, 0.1)',
                    fill: true,
                    tension: 0.4
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{ legend: {{ display: false }} }},
                scales: {{
                    y: {{ ticks: {{ callback: v => '¥' + (v/10000).toFixed(0) + '万' }} }}
                }}
            }}
        }});
        
        // 呆滞风险趋势图
        new Chart(document.getElementById('stagnantChart'), {{
            type: 'line',
            data: {{
                labels: data.months,
                datasets: [{{
                    label: '呆滞资金',
                    data: data.stagnant,
                    borderColor: '#ef4444',
                    backgroundColor: 'rgba(239, 68, 68, 0.3)',
                    fill: true,
                    tension: 0.4
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{ legend: {{ display: false }} }},
                scales: {{
                    y: {{ ticks: {{ callback: v => '¥' + (v/10000).toFixed(0) + '万' }} }}
                }}
            }}
        }});
    </script>
</body>
</html>
"""
        
        return html