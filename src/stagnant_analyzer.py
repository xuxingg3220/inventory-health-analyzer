"""
呆滞物料分析模块
"""

import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List


class StagnantAnalyzer:
    """呆滞物料分析器"""
    
    def __init__(self, stagnant_days: int = 180, severe_stagnant_days: int = 365):
        self.stagnant_days = stagnant_days
        self.severe_stagnant_days = severe_stagnant_days
    
    def analyze(self, df: pd.DataFrame, field_mapping: Dict[str, str], 
                time_series_data: Dict) -> Dict:
        """
        分析呆滞物料
        
        Returns:
            {
                'stagnant_count': 53,
                'stagnant_amount': 850000,
                'severe_count': 3,
                'top_stagnant': [
                    {
                        'material_code': 'MAT001',
                        'material_name': '...',
                        'stagnant_days': 415,
                        'stagnant_amount': 32000,
                        'last_out_date': '2024-01-15',
                        'abc_class': 'A'
                    }
                ],
                'monthly_stagnant_trend': [45, 48, 52, ...]
            }
        """
        
        date_col = None
        code_col = None
        name_col = None
        amount_col = None
        price_col = None
        qty_col = None
        inbound_qty_col = None
        outbound_qty_col = None
        
        # 反向查找：字段类型 -> 实际列名
        for col, ftype in field_mapping.items():
            if ftype == 'date':
                date_col = col
            elif ftype == 'material_code':
                code_col = col
            elif ftype == 'material_name':
                name_col = col
            elif ftype == 'amount':
                amount_col = col
            elif ftype == 'price':
                price_col = col
            elif ftype == 'quantity':
                qty_col = col
            elif ftype == 'inbound_quantity':
                inbound_qty_col = col
            elif ftype == 'outbound_quantity':
                outbound_qty_col = col
        
        # 分析截止日期（最后一个月末）
        end_date = pd.to_datetime(time_series_data.get('end_month', datetime.now()))
        end_date = end_date + pd.offsets.MonthEnd(0)
        
        stagnant_threshold = end_date - timedelta(days=self.stagnant_days)
        severe_threshold = end_date - timedelta(days=self.severe_stagnant_days)
        
        # 按物料统计最后出库日期和当前库存
        material_activity = []
        
        for code in df[code_col].unique():
            material_df = df[df[code_col] == code]
            
            # 获取物料名称
            name = material_df[name_col].iloc[0] if name_col and name_col in material_df.columns else code
            
            # 找出最后出库日期
            # 支持两种格式：1) 数量为负表示出库 2) 有单独的出库数量列
            if outbound_qty_col and outbound_qty_col in material_df.columns:
                # 有单独的出库数量列（正数表示出库）
                out_records = material_df[material_df[outbound_qty_col] > 0]
            else:
                # 使用数量列（负数表示出库）
                out_records = material_df[
                    (material_df[qty_col] < 0) | 
                    (material_df.get(field_mapping.get('type'), '').astype(str).str.contains('出|销售|领用', na=False, case=False))
                ]
            
            if len(out_records) > 0:
                last_out_date = out_records[date_col].max()
            else:
                last_out_date = None
            
            # 计算当前库存金额（期末）
            if inbound_qty_col and inbound_qty_col in material_df.columns and outbound_qty_col and outbound_qty_col in material_df.columns:
                # 有分开的入库/出库列
                total_in = material_df[inbound_qty_col].sum()
                total_out = material_df[outbound_qty_col].sum()
                current_qty = total_in - total_out
                avg_price = material_df[price_col].mean() if price_col and price_col in material_df.columns else 0
                current_amount = current_qty * avg_price
            elif amount_col and amount_col in material_df.columns:
                # 用最后一条记录的金额作为当前库存
                current_amount = material_df[material_df[date_col] == material_df[date_col].max()][amount_col].sum()
            else:
                # 估算：累计入库 - 累计出库
                total_in = material_df[material_df[qty_col] > 0][qty_col].sum()
                total_out = abs(material_df[material_df[qty_col] < 0][qty_col].sum())
                current_qty = total_in - total_out
                
                # 用平均单价估算金额
                avg_price = material_df[price_col].mean() if price_col and price_col in material_df.columns else 0
                current_amount = current_qty * avg_price
            
            # 计算呆滞天数
            if last_out_date:
                stagnant_days = (end_date - pd.to_datetime(last_out_date)).days
            else:
                # 从未出库，从第一条入库记录算
                first_in_date = material_df[material_df[qty_col] > 0][date_col].min()
                stagnant_days = (end_date - pd.to_datetime(first_in_date)).days if pd.notna(first_in_date) else 0
            
            material_activity.append({
                'material_code': code,
                'material_name': name,
                'last_out_date': pd.to_datetime(last_out_date).strftime('%Y-%m-%d') if pd.notna(last_out_date) else None,
                'stagnant_days': int(stagnant_days),
                'stagnant_amount': float(max(0, current_amount))
            })
        
        # 筛选呆滞物料
        stagnant_list = [m for m in material_activity if m['stagnant_days'] >= self.stagnant_days and m['stagnant_amount'] > 0]
        
        # 按呆滞金额排序
        stagnant_list.sort(key=lambda x: x['stagnant_amount'], reverse=True)
        
        # 严重呆滞
        severe_list = [m for m in stagnant_list if m['stagnant_days'] >= self.severe_stagnant_days]
        
        # 计算月度呆滞趋势
        monthly_stagnant = self._calc_monthly_stagnant_trend(df, field_mapping, time_series_data)
        
        # 前10名添加ABC分类占位（实际ABC分类由另一个模块处理）
        for item in stagnant_list[:10]:
            item['abc_class'] = 'TBD'  # To Be Determined
        
        return {
            'stagnant_count': len(stagnant_list),
            'stagnant_amount': sum(s['stagnant_amount'] for s in stagnant_list),
            'severe_count': len(severe_list),
            'severe_amount': sum(s['stagnant_amount'] for s in severe_list),
            'top_stagnant': stagnant_list[:15],  # 前15名
            'monthly_stagnant_trend': monthly_stagnant
        }
    
    def _calc_monthly_stagnant_trend(self, df: pd.DataFrame, field_mapping: Dict[str, str], 
                                     time_series_data: Dict) -> List[float]:
        """计算每月呆滞金额趋势"""
        
        # 反向查找字段
        date_col = None
        code_col = None
        amount_col = None
        qty_col = None
        inbound_qty_col = None
        outbound_qty_col = None
        
        for col, ftype in field_mapping.items():
            if ftype == 'date':
                date_col = col
            elif ftype == 'material_code':
                code_col = col
            elif ftype == 'amount':
                amount_col = col
            elif ftype == 'quantity':
                qty_col = col
            elif ftype == 'inbound_quantity':
                inbound_qty_col = col
            elif ftype == 'outbound_quantity':
                outbound_qty_col = col
        
        months = time_series_data.get('months', [])
        monthly_stagnant = []
        
        # 转换日期列为datetime
        df[date_col] = pd.to_datetime(df[date_col], errors='coerce')
        
        for i, month_str in enumerate(months):
            month_end = pd.to_datetime(month_str) + pd.offsets.MonthEnd(0)
            stagnant_threshold = month_end - timedelta(days=self.stagnant_days)
            
            month_stagnant_amount = 0
            
            for code in df[code_col].unique():
                material_df = df[df[code_col] == code]
                
                # 筛选截止到本月的记录
                material_up_to_month = material_df[material_df[date_col] <= month_end]
                
                if len(material_up_to_month) == 0:
                    continue
                
                # 查找最后出库日期
                if outbound_qty_col and outbound_qty_col in material_up_to_month.columns:
                    out_records = material_up_to_month[material_up_to_month[outbound_qty_col] > 0]
                else:
                    out_records = material_up_to_month[material_up_to_month[qty_col] < 0]
                    
                if len(out_records) > 0:
                    last_out = out_records[date_col].max()
                else:
                    # 无出库记录，视为呆滞
                    last_out = material_up_to_month[date_col].min()
                
                # 判断是否呆滞
                if pd.to_datetime(last_out) <= stagnant_threshold:
                    # 计算呆滞金额（当前库存）
                    if amount_col and amount_col in material_up_to_month.columns:
                        amount = material_up_to_month[amount_col].sum()
                    else:
                        qty = material_up_to_month[qty_col].sum()
                        amount = qty * 100  # 简化估算
                    
                    month_stagnant_amount += max(0, amount)
            
            monthly_stagnant.append(float(month_stagnant_amount))
        
        return monthly_stagnant