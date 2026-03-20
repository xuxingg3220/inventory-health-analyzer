"""
异常检测模块 - 检测单价、数量、日期异常
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List


class ExceptionDetector:
    """异常检测器"""
    
    def __init__(self, price_threshold: float = 30, quantity_multiplier: float = 10):
        """
        Args:
            price_threshold: 单价异常阈值（波动百分比）
            quantity_multiplier: 数量异常倍数（对比月均）
        """
        self.price_threshold = price_threshold
        self.quantity_multiplier = quantity_multiplier
    
    def _get_column(self, field_mapping: Dict[str, str], field_type: str) -> str:
        """从字段映射中获取实际列名"""
        for col, ftype in field_mapping.items():
            if ftype == field_type:
                return col
        return None
    
    def detect(self, df: pd.DataFrame, field_mapping: Dict[str, str]) -> List[Dict]:
        """
        检测数据异常
        
        Returns:
            [
                {
                    'type': 'price_anomaly',
                    'material_code': 'MAT015',
                    'record_date': '2025-12-08',
                    'description': '单价从¥500涨到¥850(+70%)',
                    'amount_impact': 85000,
                    'suggestion': '核实成本'
                }
            ]
        """
        
        exceptions = []
        
        # 1. 单价异常检测
        price_exceptions = self._detect_price_anomaly(df, field_mapping)
        exceptions.extend(price_exceptions)
        
        # 2. 数量异常检测
        quantity_exceptions = self._detect_quantity_anomaly(df, field_mapping)
        exceptions.extend(quantity_exceptions)
        
        # 3. 日期异常检测
        date_exceptions = self._detect_date_anomaly(df, field_mapping)
        exceptions.extend(date_exceptions)
        
        # 按影响金额排序
        exceptions.sort(key=lambda x: x.get('amount_impact', 0), reverse=True)
        
        return exceptions
    
    def _detect_price_anomaly(self, df: pd.DataFrame, field_mapping: Dict[str, str]) -> List[Dict]:
        """检测单价异常"""
        
        price_col = self._get_column(field_mapping, 'price')
        code_col = self._get_column(field_mapping, 'material_code')
        date_col = self._get_column(field_mapping, 'date')
        qty_col = self._get_column(field_mapping, 'quantity')
        
        if not price_col or price_col not in df.columns:
            return []
        
        exceptions = []
        
        # 按物料计算历史平均单价（排除异常值）
        for code in df[code_col].unique():
            material_df = df[df[code_col] == code].sort_values(date_col)
            
            if len(material_df) < 2:
                continue
            
            prices = material_df[price_col].dropna()
            if len(prices) < 2:
                continue
            
            # 计算历史均价（排除最高最低）
            sorted_prices = sorted(prices)
            if len(sorted_prices) > 4:
                trimmed_prices = sorted_prices[1:-1]  # 去掉一个最高一个最低
            else:
                trimmed_prices = sorted_prices
            
            avg_price = np.mean(trimmed_prices)
            
            if avg_price == 0:
                continue
            
            # 检测每笔记录
            for idx, row in material_df.iterrows():
                current_price = row[price_col]
                if pd.isna(current_price) or current_price == 0:
                    continue
                
                change_pct = abs(current_price - avg_price) / avg_price * 100
                
                if change_pct > self.price_threshold:
                    qty = abs(row[qty_col]) if qty_col and qty_col in row else 1
                    amount_impact = abs(current_price - avg_price) * qty
                    
                    direction = "上涨" if current_price > avg_price else "下跌"
                    
                    exceptions.append({
                        'type': 'price_anomaly',
                        'type_name': '单价异常',
                        'material_code': code,
                        'record_date': row[date_col].strftime('%Y-%m-%d') if pd.notna(row[date_col]) else '未知',
                        'description': f"单价从¥{avg_price:.0f}{direction}到¥{current_price:.0f}({change_pct:+.0f}%)",
                        'amount_impact': float(amount_impact),
                        'suggestion': '核实成本',
                        'severity': 'high' if change_pct > 50 else 'medium'
                    })
        
        return exceptions
    
    def _detect_quantity_anomaly(self, df: pd.DataFrame, field_mapping: Dict[str, str]) -> List[Dict]:
        """检测数量异常"""
        
        qty_col = self._get_column(field_mapping, 'quantity')
        code_col = self._get_column(field_mapping, 'material_code')
        date_col = self._get_column(field_mapping, 'date')
        price_col = self._get_column(field_mapping, 'price')
        amount_col = self._get_column(field_mapping, 'amount')
        
        if not qty_col or qty_col not in df.columns:
            return []
        
        exceptions = []
        
        # 按物料计算月均交易量
        for code in df[code_col].unique():
            material_df = df[df[code_col] == code]
            
            # 计算月均数量
            monthly_avg_qty = material_df[qty_col].abs().mean()
            
            if monthly_avg_qty == 0:
                continue
            
            # 检测异常大数量
            threshold = monthly_avg_qty * self.quantity_multiplier
            
            anomaly_records = material_df[material_df[qty_col].abs() > threshold]
            
            for idx, row in anomaly_records.iterrows():
                qty = abs(row[qty_col])
                
                # 计算影响金额
                if amount_col and amount_col in row and pd.notna(row[amount_col]):
                    amount_impact = abs(row[amount_col])
                elif price_col and price_col in row and pd.notna(row[price_col]):
                    amount_impact = qty * row[price_col]
                else:
                    amount_impact = qty * 100  # 估算
                
                exceptions.append({
                    'type': 'quantity_anomaly',
                    'type_name': '数量异常',
                    'material_code': code,
                    'record_date': row[date_col].strftime('%Y-%m-%d') if pd.notna(row[date_col]) else '未知',
                    'description': f"单笔数量{qty:.0f}件，超出月均{self.quantity_multiplier}倍",
                    'amount_impact': float(amount_impact),
                    'suggestion': '核实录入',
                    'severity': 'high' if qty > threshold * 2 else 'medium'
                })
        
        return exceptions
    
    def _detect_date_anomaly(self, df: pd.DataFrame, field_mapping: Dict[str, str]) -> List[Dict]:
        """检测日期异常"""
        
        date_col = self._get_column(field_mapping, 'date')
        code_col = self._get_column(field_mapping, 'material_code')
        amount_col = self._get_column(field_mapping, 'amount')
        qty_col = self._get_column(field_mapping, 'quantity')
        price_col = self._get_column(field_mapping, 'price')
        
        if not date_col or date_col not in df.columns:
            return []
        
        exceptions = []
        now = datetime.now()
        
        # 未来日期
        future_records = df[df[date_col] > now]
        
        for idx, row in future_records.iterrows():
            # 计算影响金额
            if amount_col and amount_col in row and pd.notna(row[amount_col]):
                amount_impact = abs(row[amount_col])
            elif qty_col and price_col and qty_col in row and price_col in row:
                amount_impact = abs(row[qty_col] * row[price_col])
            else:
                amount_impact = 0
            
            exceptions.append({
                'type': 'date_anomaly',
                'type_name': '日期异常',
                'material_code': row[code_col],
                'record_date': str(row[date_col]),
                'description': f"日期为未来日期({row[date_col].strftime('%Y-%m-%d')})",
                'amount_impact': float(amount_impact),
                'suggestion': '核实日期',
                'severity': 'medium'
            })
        
        return exceptions