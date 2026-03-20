"""
ABC分类模块 - 按金额二八原则分类
"""

import pandas as pd
from typing import Dict, List


class ABCClassifier:
    """ABC分类器"""
    
    def __init__(self, abc_a_ratio: float = 0.8):
        """
        Args:
            abc_a_ratio: A类物料累计金额占比（默认80%）
        """
        self.abc_a_ratio = abc_a_ratio
    
    def classify(self, time_series_data: Dict) -> Dict:
        """
        执行ABC分类
        
        Returns:
            {
                'a_count': 164,
                'a_ratio': 0.65,  # A类金额占比
                'b_count': 246,
                'b_ratio': 0.20,  # B类金额占比
                'c_count': 410,
                'c_ratio': 0.15,  # C类金额占比
                'a_materials': [...],  # A类物料列表
                'classification': [
                    {'material_code': 'MAT001', 'total_amount': 50000, 'class': 'A', 'cumulative_ratio': 0.15}
                ]
            }
        """
        
        material_stats = time_series_data.get('material_stats', [])
        
        if not material_stats:
            return {
                'a_count': 0, 'a_ratio': 0,
                'b_count': 0, 'b_ratio': 0,
                'c_count': 0, 'c_ratio': 0,
                'classification': []
            }
        
        # 转换为DataFrame
        df = pd.DataFrame(material_stats)
        df = df.sort_values('total_amount', ascending=False).reset_index(drop=True)
        
        # 计算累计金额和占比
        total_amount = df['total_amount'].sum()
        df['cumulative_amount'] = df['total_amount'].cumsum()
        df['cumulative_ratio'] = df['cumulative_amount'] / total_amount
        
        # ABC分类
        def get_class(ratio):
            if ratio <= self.abc_a_ratio:
                return 'A'
            elif ratio <= 0.95:  # A+B占95%
                return 'B'
            else:
                return 'C'
        
        df['class'] = df['cumulative_ratio'].apply(get_class)
        
        # 统计
        a_df = df[df['class'] == 'A']
        b_df = df[df['class'] == 'B']
        c_df = df[df['class'] == 'C']
        
        return {
            'a_count': len(a_df),
            'a_ratio': float(a_df['total_amount'].sum() / total_amount) if len(a_df) > 0 else 0,
            'b_count': len(b_df),
            'b_ratio': float(b_df['total_amount'].sum() / total_amount) if len(b_df) > 0 else 0,
            'c_count': len(c_df),
            'c_ratio': float(c_df['total_amount'].sum() / total_amount) if len(c_df) > 0 else 0,
            'a_materials': a_df.head(20)['material_code'].tolist(),
            'classification': df[['material_code', 'total_amount', 'class', 'cumulative_ratio']].to_dict('records')
        }