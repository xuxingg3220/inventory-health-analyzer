"""
呆滞分析器 v2.0 - 增强版
增强点：
1. 二八原则排序（TOP 20%占80%金额）
2. 释放资金计算
3. 行动优先级分级
"""

import pandas as pd
from datetime import datetime, timedelta


class StagnantAnalyzerV2:
    """
    呆滞分析器 v2.0
    
    核心算法：
    1. 识别呆滞物料（>N天无出库）
    2. 按呆滞金额降序排序
    3. 计算累计占比（二八原则）
    4. 识别TOP 20%（占80%金额）
    5. 计算释放资金潜力
    6. 行动优先级分级
    """
    
    def __init__(self, stagnant_days: int = 180, severe_days: int = 365):
        self.stagnant_days = stagnant_days
        self.severe_days = severe_days
    
    def analyze(self, df: pd.DataFrame, field_mapping: dict, time_series_data: dict) -> dict:
        """
        主分析函数
        
        Returns:
            {
                'stagnant_count': 呆滞物料总数,
                'stagnant_amount': 呆滞总金额,
                'top_20_count': TOP 20%物料数,
                'top_20_amount': TOP 20%金额,
                'release_potential': 可释放资金,
                'top_stagnant': TOP 20物料清单,
                'all_stagnant': 全部呆滞物料清单,
                'priority_groups': 优先级分组
            }
        """
        # 获取字段映射
        date_col = self._get_field(field_mapping, 'date')
        code_col = self._get_field(field_mapping, 'material_code')
        name_col = self._get_field(field_mapping, 'material_name')
        qty_col = self._get_field(field_mapping, 'quantity')
        price_col = self._get_field(field_mapping, 'price')
        amount_col = self._get_field(field_mapping, 'amount')
        type_col = self._get_field(field_mapping, 'type')
        
        # 支持分开的入库/出库列
        inbound_qty_col = self._get_field(field_mapping, 'inbound_quantity')
        outbound_qty_col = self._get_field(field_mapping, 'outbound_quantity')
        
        if not all([date_col, code_col]):
            return {'error': '缺少必要字段'}
        
        # 获取分析截止日期
        end_date = pd.to_datetime(time_series_data.get('end_month', datetime.now())) + pd.offsets.MonthEnd(0)
        
        # 1. 数据预处理
        df = df.copy()
        df[date_col] = pd.to_datetime(df[date_col], errors='coerce')
        
        # 2. 按物料分组，计算关键指标
        material_stats = []
        
        for code, group in df.groupby(code_col):
            # 最后出库日期
            if outbound_qty_col and outbound_qty_col in group.columns:
                # 使用分开的出库数量列
                out_records = group[group[outbound_qty_col] > 0]
                in_qty = group[inbound_qty_col].sum() if inbound_qty_col else 0
                out_qty = group[outbound_qty_col].sum()
            elif type_col:
                # 根据类型字段判断
                out_records = group[group[type_col].str.contains('出库|out|sales', case=False, na=False)]
                in_qty = group[group[qty_col] > 0][qty_col].sum()
                out_qty = abs(group[group[qty_col] < 0][qty_col].sum())
            else:
                # 根据数量正负判断
                out_records = group[group[qty_col] < 0]
                in_qty = group[group[qty_col] > 0][qty_col].sum()
                out_qty = abs(group[group[qty_col] < 0][qty_col].sum())
            
            last_out_date = out_records[date_col].max() if len(out_records) > 0 else None
            
            # 当前库存数量（累计入库 - 累计出库）
            current_qty = in_qty - out_qty
            
            if current_qty <= 0:
                continue  # 无库存，不分析
            
            # 当前库存金额
            if amount_col:
                current_amount = group[amount_col].sum()
            elif price_col:
                avg_price = group[group[price_col] > 0][price_col].mean()
                current_amount = current_qty * avg_price
            else:
                current_amount = 0
            
            # 呆滞天数
            if last_out_date:
                stagnant_days = (end_date - pd.to_datetime(last_out_date)).days
            else:
                # 从未出库，使用最早入库日期
                if inbound_qty_col and inbound_qty_col in group.columns:
                    first_in_date = group[group[inbound_qty_col] > 0][date_col].min()
                else:
                    first_in_date = group[group[qty_col] > 0][date_col].min() if qty_col else group[date_col].min()
                stagnant_days = (end_date - pd.to_datetime(first_in_date)).days if pd.notna(first_in_date) else 0
            
            # 物料名称
            material_name = group[name_col].iloc[0] if name_col and len(group) > 0 else code
            
            material_stats.append({
                'material_code': code,
                'material_name': material_name,
                'current_qty': current_qty,
                'current_amount': current_amount,
                'last_out_date': last_out_date,
                'stagnant_days': stagnant_days,
                'is_stagnant': stagnant_days >= self.stagnant_days,
                'is_severe': stagnant_days >= self.severe_days
            })
        
        # 3. 筛选呆滞物料
        stagnant_items = [m for m in material_stats if m['is_stagnant']]
        
        if not stagnant_items:
            return {
                'stagnant_count': 0,
                'stagnant_amount': 0,
                'top_20_count': 0,
                'top_20_amount': 0,
                'release_potential': 0,
                'top_stagnant': [],
                'all_stagnant': [],
                'priority_groups': {'P0': [], 'P1': [], 'P2': []}
            }
        
        # 4. 转换为DataFrame，便于排序和计算
        stagnant_df = pd.DataFrame(stagnant_items)
        
        # 5. 按呆滞金额降序排序（关键：二八原则）
        stagnant_df = stagnant_df.sort_values('current_amount', ascending=False)
        
        # 6. 计算累计占比
        stagnant_df['cumulative_amount'] = stagnant_df['current_amount'].cumsum()
        stagnant_df['cumulative_ratio'] = stagnant_df['cumulative_amount'] / stagnant_df['current_amount'].sum()
        
        # 7. 识别TOP 20%（占呆滞金额80%）
        top_20_mask = stagnant_df['cumulative_ratio'] <= 0.8
        top_20_df = stagnant_df[top_20_mask].copy()
        
        # 如果80%阈值太严格，至少取TOP 20个
        if len(top_20_df) < 20 and len(stagnant_df) >= 20:
            top_20_df = stagnant_df.head(20).copy()
        
        # 8. 计算释放资金潜力
        total_stagnant_amount = stagnant_df['current_amount'].sum()
        top_20_amount = top_20_df['current_amount'].sum()
        release_potential = top_20_amount  # 处理TOP物料可释放的资金
        
        # 9. 行动优先级分级
        stagnant_df['priority'] = stagnant_df.apply(self._classify_priority, axis=1)
        
        priority_groups = {
            'P0': stagnant_df[stagnant_df['priority'] == 'P0'].to_dict('records'),
            'P1': stagnant_df[stagnant_df['priority'] == 'P1'].to_dict('records'),
            'P2': stagnant_df[stagnant_df['priority'] == 'P2'].to_dict('records')
        }
        
        # 10. 格式化输出
        def format_item(row):
            return {
                'material_code': row['material_code'],
                'material_name': row['material_name'],
                'current_qty': int(row['current_qty']),
                'current_amount': round(row['current_amount'], 2),
                'current_amount_wan': round(row['current_amount'] / 10000, 2),  # 万元
                'stagnant_days': int(row['stagnant_days']),
                'is_severe': row['is_severe'],
                'priority': row.get('priority', 'P2'),
                'cumulative_ratio': round(row['cumulative_ratio'], 2) if 'cumulative_ratio' in row.index else None
            }
        
        return {
            'stagnant_count': len(stagnant_df),
            'stagnant_amount': total_stagnant_amount,
            'top_20_count': len(top_20_df),
            'top_20_amount': top_20_amount,
            'release_potential': release_potential,
            'release_potential_wan': round(release_potential / 10000, 2),  # 万元
            'top_stagnant': [format_item(row) for _, row in top_20_df.head(20).iterrows()],
            'all_stagnant': [format_item(row) for _, row in stagnant_df.iterrows()],
            'priority_groups': priority_groups,
            'summary_text': self._generate_summary_text(len(stagnant_df), total_stagnant_amount, 
                                                       len(top_20_df), release_potential)
        }
    
    def _get_field(self, mapping: dict, field_type: str) -> str:
        """获取字段名"""
        for col, ftype in mapping.items():
            if ftype == field_type:
                return col
        return None
    
    def _classify_priority(self, row) -> str:
        """
        行动优先级分级
        P0: 严重呆滞（>180天）且金额大（>100万）
        P1: 一般呆滞（>90天）或金额中等（>50万）
        P2: 其他呆滞物料
        """
        amount = row['current_amount']
        days = row['stagnant_days']
        is_severe = row['is_severe']
        
        if is_severe and amount >= 1000000:  # >180天且>100万
            return 'P0'
        elif days >= 90 and amount >= 500000:  # >90天且>50万
            return 'P1'
        else:
            return 'P2'
    
    def _generate_summary_text(self, total_count: int, total_amount: float, 
                              top_count: int, release_potential: float) -> str:
        """生成综述文本"""
        total_amount_wan = total_amount / 10000
        release_wan = release_potential / 10000
        
        if total_count == 0:
            return "未发现呆滞物料，库存管理良好。"
        
        text = f"呆滞物料共{total_count}种，总金额¥{total_amount_wan:.1f}万。"
        text += f"按二八原则，处理TOP {top_count}种物料（占呆滞金额80%），"
        text += f"可释放资金¥{release_wan:.1f}万。"
        
        return text


# 兼容旧版本
StagnantAnalyzer = StagnantAnalyzerV2
