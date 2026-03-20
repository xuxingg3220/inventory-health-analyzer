"""
数据清洗模块 - 三层透明清洗
"""

import pandas as pd
from datetime import datetime
from typing import Dict, List, Tuple


class DataCleaner:
    """数据清洗器"""
    
    def __init__(self):
        self.clean_log = []
    
    def _get_column(self, field_mapping: Dict[str, str], field_type: str) -> str:
        """从字段映射中获取实际列名"""
        for col, ftype in field_mapping.items():
            if ftype == field_type:
                return col
        return None
    
    def clean(self, df: pd.DataFrame, field_mapping: Dict[str, str]) -> Tuple[pd.DataFrame, List[Dict]]:
        """
        执行三层透明清洗
        
        Returns:
            (清洗后的DataFrame, 清洗日志)
        """
        self.clean_log = []
        original_count = len(df)
        
        print(f"   原始数据: {original_count} 行")
        
        # L1: 关键缺失处理（阻断性错误）
        df = self._l1_critical_missing(df, field_mapping)
        
        # L2: 格式异常自动修复
        df = self._l2_format_fix(df, field_mapping)
        
        # L3: 次要异常记录（不影响主流程）
        df = self._l3_minor_anomalies(df, field_mapping)
        
        final_count = len(df)
        print(f"   清洗后: {final_count} 行 (删除 {original_count - final_count} 行)")
        
        return df, self.clean_log
    
    def _l1_critical_missing(self, df: pd.DataFrame, field_mapping: Dict[str, str]) -> pd.DataFrame:
        """L1: 关键字段缺失处理"""
        
        critical_fields = ['date', 'material_code', 'quantity']
        
        for field in critical_fields:
            col = self._get_column(field_mapping, field)
            if not col or col not in df.columns:
                continue
            
            # 记录缺失
            missing_count = df[col].isna().sum()
            if missing_count > 0:
                self.clean_log.append({
                    'level': 'L1',
                    'type': '关键字段缺失',
                    'field': field,
                    'count': int(missing_count),
                    'action': '删除对应行'
                })
                # 删除缺失行
                df = df.dropna(subset=[col])
        
        return df
    
    def _l2_format_fix(self, df: pd.DataFrame, field_mapping: Dict[str, str]) -> pd.DataFrame:
        """L2: 格式异常自动修复"""
        
        # 日期格式统一
        date_col = self._get_column(field_mapping, 'date')
        if date_col and date_col in df.columns:
            df[date_col] = self._fix_dates(df[date_col])
        
        # 数值格式统一
        qty_col = self._get_column(field_mapping, 'quantity')
        if qty_col and qty_col in df.columns:
            df[qty_col] = self._fix_numeric(df[qty_col], '数量')
        
        amount_col = self._get_column(field_mapping, 'amount')
        if amount_col and amount_col in df.columns:
            df[amount_col] = self._fix_numeric(df[amount_col], '金额')
        
        price_col = self._get_column(field_mapping, 'price')
        if price_col and price_col in df.columns:
            df[price_col] = self._fix_numeric(df[price_col], '单价')
        
        # 去除文本字段的前后空格
        text_fields = ['material_code', 'material_name', 'type']
        for field in text_fields:
            col = self._get_column(field_mapping, field)
            if col and col in df.columns:
                df[col] = df[col].astype(str).str.strip()
        
        return df
    
    def _l3_minor_anomalies(self, df: pd.DataFrame, field_mapping: Dict[str, str]) -> pd.DataFrame:
        """L3: 次要异常记录"""
        
        # 检测异常值（数量为负）
        if 'quantity' in field_mapping:
            col = field_mapping['quantity']
            if col in df.columns:
                negative = df[df[col] < 0]
                if len(negative) > 0:
                    self.clean_log.append({
                        'level': 'L3',
                        'type': '数量为负',
                        'count': len(negative),
                        'action': '保留但标记'
                    })
        
        # 检测异常值（金额为负）
        if 'amount' in field_mapping:
            col = field_mapping['amount']
            if col in df.columns:
                negative = df[df[col] < 0]
                if len(negative) > 0:
                    self.clean_log.append({
                        'level': 'L3',
                        'type': '金额为负',
                        'count': len(negative),
                        'action': '保留但标记'
                    })
        
        # 检测未来日期
        if 'date' in field_mapping:
            col = field_mapping['date']
            if col in df.columns:
                future_dates = df[df[col] > datetime.now()]
                if len(future_dates) > 0:
                    self.clean_log.append({
                        'level': 'L3',
                        'type': '未来日期',
                        'count': len(future_dates),
                        'action': '保留但标记'
                    })
        
        return df
    
    def _fix_dates(self, series: pd.Series) -> pd.Series:
        """修复日期格式"""
        
        def parse_date(val):
            if pd.isna(val):
                return None
            
            # 已经是日期类型
            if isinstance(val, datetime):
                return val
            
            # 字符串解析
            try:
                # 尝试标准格式
                return pd.to_datetime(val, errors='raise')
            except:
                # 尝试常见中文格式
                try:
                    val_str = str(val).strip()
                    # 处理 2024/1/15 或 2024.1.15
                    val_str = val_str.replace('/', '-').replace('.', '-')
                    return pd.to_datetime(val_str, errors='raise')
                except:
                    return None
        
        parsed = series.apply(parse_date)
        
        success_count = parsed.notna().sum()
        fail_count = parsed.isna().sum()
        
        if fail_count > 0:
            self.clean_log.append({
                'level': 'L2',
                'type': '日期格式修复',
                'count': fail_count,
                'action': '设为NULL'
            })
        
        return parsed
    
    def _fix_numeric(self, series: pd.Series, field_name: str) -> pd.Series:
        """修复数值格式"""
        
        def parse_numeric(val):
            if pd.isna(val):
                return None
            
            if isinstance(val, (int, float)):
                return float(val)
            
            # 字符串处理
            val_str = str(val).strip()
            
            # 移除千位分隔符和货币符号
            val_str = val_str.replace(',', '').replace('，', '')
            val_str = val_str.replace('¥', '').replace('$', '').replace('￥', '')
            
            try:
                return float(val_str)
            except:
                return None
        
        parsed = series.apply(parse_numeric)
        
        fail_count = parsed.isna().sum() - series.isna().sum()
        if fail_count > 0:
            self.clean_log.append({
                'level': 'L2',
                'type': f'{field_name}格式修复',
                'count': int(fail_count),
                'action': '设为NULL'
            })
        
        return parsed