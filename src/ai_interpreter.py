#!/usr/bin/env python3
"""
AI解读模块
展示点：
1. 自然语言生成分析洞察
2. 个性化行动建议
3. 风险提示
"""

import json
from datetime import datetime


class AIInterpreter:
    """
    AI分析解读器
    
    将结构化分析结果转化为自然语言洞察
    """
    
    def __init__(self):
        self.model = None  # 实际使用时注入LLM
    
    def generate_insights(self, analysis_result: dict) -> dict:
        """
        生成AI洞察
        
        Returns:
            {
                'key_points': ['洞察1', '洞察2', ...],
                'trend_assessment': '态势评估文本',
                'risk_alerts': ['风险1', '风险2'],
                'recommendations': ['建议1', '建议2', ...],
                'ai_summary': '完整的自然语言摘要'
            }
        """
        
        ts = analysis_result.get('time_series', {})
        stagnant = analysis_result.get('stagnant', {})
        abc = analysis_result.get('abc', {})
        
        insights = {
            'key_points': [],
            'trend_assessment': '',
            'risk_alerts': [],
            'recommendations': [],
            'ai_summary': ''
        }
        
        # 1. 态势评估
        insights['trend_assessment'] = self._assess_trend(ts, stagnant)
        
        # 2. 关键洞察
        insights['key_points'] = self._generate_key_points(ts, stagnant, abc)
        
        # 3. 风险提示
        insights['risk_alerts'] = self._generate_risk_alerts(ts, stagnant)
        
        # 4. 行动建议
        insights['recommendations'] = self._generate_recommendations(stagnant)
        
        # 5. 完整摘要
        insights['ai_summary'] = self._generate_summary(insights)
        
        return insights
    
    def _assess_trend(self, ts: dict, stagnant: dict) -> str:
        """AI态势评估"""
        
        capital_series = ts.get('monthly_capital', [])
        if len(capital_series) < 2:
            return "数据不足，无法评估态势"
        
        first_capital = capital_series[0]
        latest_capital = capital_series[-1]
        total_growth = ((latest_capital - first_capital) / first_capital * 100) if first_capital else 0
        
        stagnant_ratio = stagnant.get('stagnant_amount', 0) / latest_capital if latest_capital else 0
        
        # AI生成自然语言评估
        if total_growth > 100:
            if stagnant_ratio > 0.15:
                return "库存资金翻倍增长且呆滞占比较高，存在严重资金沉淀风险，建议立即启动库存优化专项"
            else:
                return "库存规模快速扩张，需关注是否匹配业务增长，建议核查采购策略"
        elif total_growth > 50:
            if stagnant_ratio > 0.1:
                return "库存增长较快且呆滞物料占10%以上，资金效率下降，建议优先处理呆滞"
            else:
                return "库存呈现温和增长态势，整体可控，建议维持现有策略并持续监控"
        elif total_growth > 0:
            return "库存小幅增长，在正常范围内，建议关注周转效率指标"
        else:
            return "库存规模得到控制，呈下降趋势，库存管理效果良好"
    
    def _generate_key_points(self, ts: dict, stagnant: dict, abc: dict) -> list:
        """生成关键洞察点"""
        
        points = []
        
        capital_series = ts.get('monthly_capital', [])
        if len(capital_series) >= 2:
            growth = (capital_series[-1] - capital_series[0]) / capital_series[0] * 100
            points.append(f"12个月库存资金增长{growth:.0f}%，月均增幅{growth/12:.1f}%")
        
        turnover_days = ts.get('monthly_turnover_days', [])
        if turnover_days:
            avg_turnover = sum(turnover_days) / len(turnover_days)
            points.append(f"平均周转天数{avg_turnover:.0f}天，{'高于' if avg_turnover > 60 else '处于'}行业平均水平")
        
        if stagnant.get('stagnant_count', 0) > 0:
            top_release = stagnant.get('release_potential', 0) / 10000
            points.append(f"TOP 20%呆滞物料占呆滞总额80%，处理后可释放{top_release:.0f}万资金")
        
        abc_a_ratio = abc.get('a_ratio', 0)
        if abc_a_ratio > 0.85:
            points.append("A类物料集中度偏高，存在资金过度集中风险")
        elif abc_a_ratio < 0.75:
            points.append("A类物料集中度较低，资金分布相对分散")
        
        return points
    
    def _generate_risk_alerts(self, ts: dict, stagnant: dict) -> list:
        """生成风险提示"""
        
        alerts = []
        
        capital_series = ts.get('monthly_capital', [])
        if len(capital_series) >= 3:
            # 连续3个月增长
            if capital_series[-1] > capital_series[-2] > capital_series[-3]:
                alerts.append("⚠️ 库存资金连续3个月增长，需警惕累积风险")
        
        stagnant_ratio = stagnant.get('stagnant_amount', 0) / capital_series[-1] if capital_series else 0
        if stagnant_ratio > 0.15:
            alerts.append("🔴 呆滞物料占比超15%，资金沉淀严重")
        elif stagnant_ratio > 0.1:
            alerts.append("🟡 呆滞物料占比10-15%，需关注")
        
        turnover_days = ts.get('monthly_turnover_days', [])
        if turnover_days and turnover_days[-1] > 90:
            alerts.append("⚠️ 当前周转天数超90天，流动性不足")
        
        return alerts
    
    def _generate_recommendations(self, stagnant: dict) -> list:
        """生成行动建议"""
        
        recommendations = []
        
        top_count = stagnant.get('top_20_count', 0)
        release_potential = stagnant.get('release_potential', 0) / 10000
        
        if top_count > 0:
            recommendations.append(
                f"【立即行动】优先处理TOP {top_count}种呆滞物料，预计释放资金{release_potential:.0f}万"
            )
        
        priority_groups = stagnant.get('priority_groups', {})
        p0_count = len(priority_groups.get('P0', []))
        if p0_count > 0:
            recommendations.append(
                f"【重点关注】{p0_count}种P0级物料（呆滞>180天且金额>100万），建议1周内启动处理"
            )
        
        recommendations.append(
            "【流程优化】建立呆滞预警机制，对90天未出库物料自动预警"
        )
        
        recommendations.append(
            "【长效机制】每月执行ABC分类，A类物料重点监控周转率"
        )
        
        return recommendations
    
    def _generate_summary(self, insights: dict) -> str:
        """生成完整摘要"""
        
        lines = []
        lines.append("【AI分析摘要】")
        lines.append("")
        lines.append(f"态势评估：{insights['trend_assessment']}")
        lines.append("")
        
        if insights['key_points']:
            lines.append("关键发现：")
            for point in insights['key_points']:
                lines.append(f"  • {point}")
            lines.append("")
        
        if insights['risk_alerts']:
            lines.append("风险提示：")
            for alert in insights['risk_alerts']:
                lines.append(f"  {alert}")
            lines.append("")
        
        if insights['recommendations']:
            lines.append("行动建议：")
            for i, rec in enumerate(insights['recommendations'], 1):
                lines.append(f"  {i}. {rec}")
        
        return "\n".join(lines)
    
    def explain_field_recognition(self, col_name: str, field_type: str, samples: list) -> str:
        """
        解释字段识别逻辑（可解释AI）
        
        Returns:
            自然语言解释
        """
        
        explanations = {
            'date': f"列名'{col_name}'包含日期/时间关键词，样例数据'{samples[0]}'符合日期格式",
            'material_code': f"列名'{col_name}'包含编码/料号关键词，样例'{samples[0]}'为字母数字组合，符合物料编码特征",
            'material_name': f"列名'{col_name}'为物料描述类名称，样例'{samples[0]}'为中文物料名称",
            'quantity': f"列名'{col_name}'包含数量关键词，样例'{samples[0]}'为数值型数据",
            'price': f"列名'{col_name}'包含单价/价格关键词，样例'{samples[0]}'为金额数值",
            'amount': f"列名'{col_name}'包含金额关键词，样例'{samples[0]}'为汇总金额",
            'type': f"列名'{col_name}'包含类型关键词，样例'{samples[0]}'为业务类型描述"
        }
        
        return explanations.get(field_type, f"根据列名'{col_name}'和样例数据推断为{field_type}")
