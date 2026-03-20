"""
AI字段识别模块 - 使用LLM智能识别表头含义
"""

import json
import re
from typing import Dict, List
import pandas as pd


class FieldIdentifier:
    """AI字段识别器"""
    
    # 标准字段类型
    STANDARD_FIELDS = {
        'date': ['日期', '时间', '单据日期', '业务日期', '出库日期', '入库日期'],
        'material_code': ['物料编码', '物料代码', '料号', '品号', '商品编码', '物料号', '物料ID'],
        'material_name': ['物料名称', '物料描述', '品名', '商品名称', '物料'],
        'type': ['类型', '单据类型', '业务类型', '出入库类型', '进出类型', '方向'],
        'quantity': ['数量', '出入库数量', '单据数量', '数量(主单位)'],
        'amount': ['金额', '出入库金额', '单据金额', '含税金额', '金额(本币)'],
        'price': ['单价', '不含税单价', '单价(本币)', '平均单价'],
        'warehouse': ['仓库', '库房', '仓库编码', '仓库名称']
    }
    
    def __init__(self):
        self.confidence_threshold = 0.7
    
    def identify(self, df: pd.DataFrame) -> Dict[str, str]:
        """
        识别DataFrame的字段类型
        
        Args:
            df: 输入数据
            
        Returns:
            {标准字段名: 实际列名}
        """
        columns = list(df.columns)
        mapping = {}
        
        print(f"   原始列名: {columns}")
        
        # 第一步：基于规则匹配
        for standard_field, keywords in self.STANDARD_FIELDS.items():
            matched_col = self._match_by_keywords(columns, keywords)
            if matched_col:
                mapping[standard_field] = matched_col
                print(f"   ✓ {standard_field} -> {matched_col}")
        
        # 第二步：基于数据内容推断（对未匹配的字段）
        unmatched = [c for c in columns if c not in mapping.values()]
        if unmatched:
            content_mapping = self._infer_by_content(df, unmatched)
            mapping.update(content_mapping)
        
        # 验证必要字段
        required = ['date', 'material_code', 'quantity']
        missing = [f for f in required if f not in mapping]
        
        if missing:
            print(f"   ⚠ 缺少必要字段: {missing}")
            # 尝试从AI获取建议
            ai_mapping = self._ai_assist_identify(df, missing)
            mapping.update(ai_mapping)
        
        return mapping
    
    def _match_by_keywords(self, columns: List[str], keywords: List[str]) -> str:
        """基于关键词匹配列名"""
        
        for col in columns:
            col_clean = str(col).strip().lower()
            
            for keyword in keywords:
                # 精确匹配
                if keyword.lower() == col_clean:
                    return col
                # 包含匹配
                if keyword.lower() in col_clean:
                    return col
                # 反向包含
                if col_clean in keyword.lower():
                    return col
        
        return None
    
    def _infer_by_content(self, df: pd.DataFrame, columns: List[str]) -> Dict[str, str]:
        """基于数据内容推断字段类型"""
        
        mapping = {}
        
        for col in columns:
            if col not in df.columns:
                continue
                
            sample = df[col].dropna().head(100)
            
            if len(sample) == 0:
                continue
            
            # 推断日期字段
            if self._is_date_column(sample):
                if 'date' not in mapping:
                    mapping['date'] = col
                    print(f"   ✓ date -> {col} (通过内容推断)")
                    continue
            
            # 推断物料编码
            if self._is_material_code(sample):
                if 'material_code' not in mapping:
                    mapping['material_code'] = col
                    print(f"   ✓ material_code -> {col} (通过内容推断)")
                    continue
            
            # 推断数量
            if self._is_quantity(sample):
                if 'quantity' not in mapping:
                    mapping['quantity'] = col
                    print(f"   ✓ quantity -> {col} (通过内容推断)")
                    continue
            
            # 推断金额
            if self._is_amount(sample):
                if 'amount' not in mapping:
                    mapping['amount'] = col
                    print(f"   ✓ amount -> {col} (通过内容推断)")
                    continue
        
        return mapping
    
    def _is_date_column(self, series) -> bool:
        """判断是否为日期列"""
        try:
            pd.to_datetime(series, errors='raise')
            return True
        except:
            return False
    
    def _is_material_code(self, series) -> bool:
        """判断是否为物料编码列"""
        # 物料编码通常是字符串，有一定格式
        samples = series.astype(str).head(20)
        
        # 检查是否包含数字和字母组合
        has_pattern = samples.str.match(r'^[A-Za-z0-9_-]+$').mean() > 0.8
        # 长度通常在4-20之间
        length_ok = samples.str.len().mean() between 4, 20
        
        return has_pattern and length_ok
    
    def _is_quantity(self, series) -> bool:
        """判断是否为数量列"""
        try:
            numeric = pd.to_numeric(series, errors='coerce')
            # 数量通常是整数或小数，范围较广
            return numeric.notna().mean() > 0.9
        except:
            return False
    
    def _is_amount(self, series) -> bool:
        """判断是否为金额列"""
        try:
            numeric = pd.to_numeric(series, errors='coerce')
            # 金额通常较大
            mean_val = numeric.mean()
            return numeric.notna().mean() > 0.9 and mean_val > 100
        except:
            return False
    
    def _ai_assist_identify(self, df: pd.DataFrame, missing_fields: List[str]) -> Dict[str, str]:
        """
        当规则匹配失败时，使用AI辅助识别
        
        注意：这里使用简单的启发式规则，实际可接入LLM
        """
        mapping = {}
        columns = list(df.columns)
        
        # 简单的启发式规则
        for field in missing_fields:
            for col in columns:
                if col in mapping.values():
                    continue
                    
                col_lower = str(col).lower()
                
                if field == 'date' and any(k in col_lower for k in ['date', 'time', '日期', '时间']):
                    mapping[field] = col
                    print(f"   ✓ {field} -> {col} (AI辅助)")
                    break
                    
                elif field == 'material_code' and any(k in col_lower for k in ['code', 'id', 'no', '编码', '号', 'id']):
                    mapping[field] = col
                    print(f"   ✓ {field} -> {col} (AI辅助)")
                    break
                    
                elif field == 'quantity' and any(k in col_lower for k in ['qty', 'quantity', 'num', 'count', '数量']):
                    mapping[field] = col
                    print(f"   ✓ {field} -> {col} (AI辅助)")
                    break
        
        return mapping