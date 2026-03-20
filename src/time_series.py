"""
时间序列分析模块 - 计算月度汇总和趋势
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List


class TimeSeriesAnalyzer:
    """时间序列分析器"""
    
    def __init__(self):
        pass
    
    def _get_column(self, field_mapping: Dict[str, str], field_type: str) -> str:
        """
        从字段映射中获取实际列名
        field_mapping: {实际列名: 标准字段名}
        返回: 实际列名
        """
        for col, ftype in field_mapping.items():
            if ftype == field_type:
                return col
        return None
    
    def analyze(self, df: pd.DataFrame, field_mapping: Dict[str, str]) -> Dict:
        """
        执行时间序列分析
        
        Returns:
            {
                'months': ['2025-01', '2025-02', ...],
                'material_count': 820,
                'transaction_count': 12794,
                'monthly_capital': [5200, 5350, ...],  # 月末资金占用
                'monthly_in': [800, 850, ...],  # 月度入库金额
                'monthly_out': [600, 620, ...],  # 月度出库金额
                'monthly_turnover_days': [55, 54, ...],  # 周转天数
                'in_out_ratio': [1.3, 1.4, ...],  # 进出比
                'start_month': '2025-01',
                'end_month': '2025-12'
            }
        """
        
        # 提取字段（反向查找：标准字段名 -> 实际列名）
        date_col = self._get_column(field_mapping, 'date')
        code_col = self._get_column(field_mapping, 'material_code')
        qty_col = self._get_column(field_mapping, 'quantity')
        amount_col = self._get_column(field_mapping, 'amount')
        type_col = self._get_column(field_mapping, 'type')
        price_col = self._get_column(field_mapping, 'price')
        
        # 支持分开的入库/出库列
        inbound_qty_col = self._get_column(field_mapping, 'inbound_quantity')
        outbound_qty_col = self._get_column(field_mapping, 'outbound_quantity')
        
        # 确保日期字段有效
        df[date_col] = pd.to_datetime(df[date_col], errors='coerce')
        df = df.dropna(subset=[date_col])
        
        # 提取年月
        df['year_month'] = df[date_col].dt.to_period('M')
        
        # 获取月份列表
        months = sorted(df['year_month'].unique())
        month_strs = [str(m) for m in months]
        
        # 基础统计
        material_count = df[code_col].nunique()
        transaction_count = len(df)
        
        # 计算每月汇总
        monthly_stats = []
        
        for month in months:
            month_data = df[df['year_month'] == month]
            
            # 区分入库和出库
            if inbound_qty_col and outbound_qty_col and inbound_qty_col in month_data.columns:
                # 有分开的入库/出库数量列
                month_in = month_data[month_data[inbound_qty_col] > 0]
                month_out = month_data[month_data[outbound_qty_col] > 0]
            elif type_col and type_col in month_data.columns:
                # 根据类型字段判断
                in_mask = month_data[type_col].astype(str).str.contains('入库|进|入|采购', na=False, case=False)
                out_mask = month_data[type_col].astype(str).str.contains('出库|出|销售|领用', na=False, case=False)
                
                month_in = month_data[in_mask]
                month_out = month_data[out_mask]
            else:
                # 根据数量正负判断（正=入库，负=出库）
                month_in = month_data[month_data[qty_col] > 0]
                month_out = month_data[month_data[qty_col] < 0]
            
            # 计算金额
            if amount_col and amount_col in month_data.columns:
                in_amount = month_in[amount_col].sum() if len(month_in) > 0 else 0
                out_amount = abs(month_out[amount_col].sum()) if len(month_out) > 0 else 0
            else:
                # 用单价*数量估算
                in_amount = (month_in[qty_col] * month_in.get(price_col, 0)).sum() if len(month_in) > 0 else 0
                out_amount = abs((month_out[qty_col] * month_out.get(price_col, 0)).sum()) if len(month_out) > 0 else 0
            
            monthly_stats.append({
                'month': str(month),
                'in_amount': float(in_amount),
                'out_amount': float(out_amount),
                'in_qty': float(month_in[inbound_qty_col].sum()) if (inbound_qty_col and inbound_qty_col in month_in.columns) else float(month_in[qty_col].sum()) if len(month_in) > 0 else 0,
                'out_qty': abs(float(month_out[outbound_qty_col].sum())) if (outbound_qty_col and outbound_qty_col in month_out.columns) else abs(float(month_out[qty_col].sum())) if len(month_out) > 0 else 0
            })
        
        # 计算月末资金占用（累积）
        monthly_capital = []
        cumulative = 0
        
        for stat in monthly_stats:
            cumulative = cumulative + stat['in_amount'] - stat['out_amount']
            monthly_capital.append(max(0, cumulative))  # 不能为负
        
        # 计算周转天数
        monthly_turnover_days = []
        for i, stat in enumerate(monthly_stats):
            if stat['out_amount'] > 0 and monthly_capital[i] > 0:
                # 周转天数 = 平均库存 / 日均出库成本 * 30
                avg_inventory = monthly_capital[i] / 2 if i == 0 else (monthly_capital[i] + monthly_capital[i-1]) / 2
                daily_out = stat['out_amount'] / 30
                turnover = avg_inventory / daily_out if daily_out > 0 else 0
                monthly_turnover_days.append(min(90, max(0, turnover)))  # 限制在0-90天
            else:
                # 用默认估算
                monthly_turnover_days.append(45)
        
        # 计算进出比
        in_out_ratio = []
        for stat in monthly_stats:
            if stat['out_amount'] > 0:
                ratio = stat['in_amount'] / stat['out_amount']
                in_out_ratio.append(round(ratio, 1))
            else:
                in_out_ratio.append(0)
        
        # 按物料统计（用于ABC分类）
        material_stats = df.groupby(code_col).agg({
            amount_col: 'sum' if amount_col and amount_col in df.columns else qty_col
        }).reset_index()
        material_stats.columns = ['material_code', 'total_amount']
        
        return {
            'months': month_strs,
            'material_count': int(material_count),
            'transaction_count': int(transaction_count),
            'monthly_capital': [float(c) for c in monthly_capital],
            'monthly_in': [s['in_amount'] for s in monthly_stats],
            'monthly_out': [s['out_amount'] for s in monthly_stats],
            'monthly_turnover_days': [float(t) for t in monthly_turnover_days],
            'in_out_ratio': in_out_ratio,
            'start_month': month_strs[0] if month_strs else None,
            'end_month': month_strs[-1] if month_strs else None,
            'material_stats': material_stats.to_dict('records'),
            'monthly_stats': monthly_stats
        }