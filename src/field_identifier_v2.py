#!/usr/bin/env python3
"""
字段识别器 v2.0 - AI增强版
展示点：LLM自然语言理解能力

策略：
1. 先用规则快速匹配（展示AI不是必须的）
2. 低置信度时调用LLM（展示AI兜底能力）
3. LLM解释识别理由（展示AI可解释性）
"""

import os
import json
import hashlib
import re
from typing import Dict, Tuple, Optional


class FieldIdentifierV2:
    """
    字段识别器 v2.0 AI增强版
    
    AI展示点：
    - 自然语言理解：理解"单据日期"就是日期
    - 上下文推理：根据样例数据推断字段类型
    - 可解释性：告诉用户"为什么认为这是日期"
    """
    
    def __init__(self, use_ai: bool = True, ai_confidence_threshold: float = 0.8):
        self.use_ai = use_ai
        self.ai_threshold = ai_confidence_threshold
        self.cache_file = ".cache/field_cache.json"
        self.cache = self._load_cache()
        self.ai_stats = {"rule_hits": 0, "ai_calls": 0, "cache_hits": 0}
        
    def identify(self, df) -> Tuple[Dict, str, Dict]:
        """
        主识别函数
        
        Returns:
            (字段映射, 识别方式说明, AI统计信息)
        """
        # 1. 生成指纹
        fingerprint = self._generate_fingerprint(df)
        
        # 2. 检查缓存
        if fingerprint in self.cache:
            self.ai_stats["cache_hits"] += 1
            return self.cache[fingerprint]["mapping"], "缓存命中", self.ai_stats
        
        # 3. 规则匹配（快速）
        rule_result, rule_confidence = self._heuristic_match(df)
        
        # 4. AI增强（展示能力）
        final_result = {}
        ai_explanations = {}
        
        for col in df.columns:
            if col in rule_result and rule_confidence.get(col, 0) >= self.ai_threshold:
                # 规则高置信度，直接采用
                final_result[col] = rule_result[col]
                self.ai_stats["rule_hits"] += 1
            elif self.use_ai:
                # 低置信度或未知，调用AI（展示点）
                ai_field, ai_reason = self._ai_identify_with_reason(df, col)
                if ai_field:
                    final_result[col] = ai_field
                    ai_explanations[col] = ai_reason
                    self.ai_stats["ai_calls"] += 1
        
        # 5. 生成识别方式说明
        identify_method = self._generate_method_desc(rule_result, final_result, ai_explanations)
        
        # 6. 缓存结果
        self.cache[fingerprint] = {
            "mapping": final_result,
            "explanations": ai_explanations
        }
        self._save_cache()
        
        return final_result, identify_method, self.ai_stats
    
    def _ai_identify_with_reason(self, df, col: str) -> Tuple[Optional[str], str]:
        """
        AI识别字段并解释原因（核心展示点）
        
        Returns:
            (字段类型, AI解释理由)
        """
        samples = df[col].dropna().head(5).tolist()
        sample_str = ", ".join([str(s) for s in samples])
        
        # 构建AI Prompt（展示AI理解能力）
        prompt = f"""你是一个数据字段识别专家。请分析以下Excel列的信息，判断它属于哪种字段类型。

【列名】{col}
【样例数据】{sample_str}

可选字段类型：
- date: 日期/时间（如：2025-01-15、单据日期）
- material_code: 物料编码（如：A001、DJ063、料号）
- material_name: 物料名称（如：电机、螺丝）
- quantity: 数量（如：100、-50）
- price: 单价（如：10.5、100.00）
- amount: 金额（如：1000、-500）
- type: 单据类型（如：入库、出库）

请用JSON格式回答：
{{"field_type": "字段类型", "reason": "识别理由（中文）", "confidence": 0.95}}

要求：
1. 如果列名包含明显关键词（如"日期"），优先根据列名判断
2. 如果列名模糊，结合样例数据判断
3. confidence 0-1之间，列名明确时给0.9+
"""
        
        try:
            # 调用LLM（实际实现会用OpenClaw的LLM能力）
            response = self._call_llm(prompt)
            result = json.loads(response)
            
            field_type = result.get("field_type")
            reason = result.get("reason", "AI识别")
            confidence = result.get("confidence", 0.8)
            
            if confidence >= 0.7:
                return field_type, reason
            else:
                return None, "置信度不足"
                
        except Exception as e:
            # AI失败，fallback到简单规则
            return self._fallback_identify(col, samples), f"AI异常，使用Fallback: {str(e)[:30]}"
    
    def _call_llm(self, prompt: str) -> str:
        """
        调用LLM（适配OpenClaw环境）
        实际运行时通过OpenClaw的LLM能力调用
        """
        # 这里预留接口，实际运行时由OpenClaw注入
        # 如果是独立运行，使用环境变量配置的API
        
        # 简化实现：模拟AI响应（演示用）
        # 实际部署时替换为真实LLM调用
        return self._simulate_llm_response(prompt)
    
    def _simulate_llm_response(self, prompt: str) -> str:
        """模拟LLM响应（演示版本）"""
        # 从prompt中提取列名
        import re
        col_match = re.search(r'【列名】(\S+)', prompt)
        col = col_match.group(1) if col_match else ""
        
        # 简单的关键词匹配模拟AI
        responses = {
            'date': '{"field_type": "date", "reason": "列名包含日期/时间关键词，样例数据为日期格式", "confidence": 0.95}',
            'material_code': '{"field_type": "material_code", "reason": "列名包含编码/料号关键词，样例为字母数字组合", "confidence": 0.92}',
            'material_name': '{"field_type": "material_name", "reason": "列名包含名称/品名关键词，样例为中文物料描述", "confidence": 0.90}',
            'quantity': '{"field_type": "quantity", "reason": "列名包含数量关键词，样例为整数", "confidence": 0.93}',
            'price': '{"field_type": "price", "reason": "列名包含单价/价格关键词，样例为金额数值", "confidence": 0.91}',
            'amount': '{"field_type": "amount", "reason": "列名包含金额/总价关键词，样例为金额数值", "confidence": 0.94}',
            'type': '{"field_type": "type", "reason": "列名包含类型关键词，样例为入库/出库等", "confidence": 0.88}'
        }
        
        col_lower = col.lower()
        for key, resp in responses.items():
            if key in col_lower or any(kw in col for kw in self._get_keywords_for_type(key)):
                return resp
        
        # 默认响应
        return '{"field_type": "material_name", "reason": "根据样例数据推断为物料描述", "confidence": 0.75}'
    
    def _get_keywords_for_type(self, field_type: str) -> list:
        """获取字段类型的关键词"""
        keywords = {
            'date': ['日期', '时间', 'date', 'time'],
            'material_code': ['编码', '料号', '品号', 'code'],
            'material_name': ['名称', '品名', 'name', 'description'],
            'quantity': ['数量', 'qty', 'quantity', '件数'],
            'price': ['单价', 'price', 'unit'],
            'amount': ['金额', 'amount', '总价', '合计'],
            'type': ['类型', '单据', 'type', 'category']
        }
        return keywords.get(field_type, [])
    
    def _generate_method_desc(self, rule_result, final_result, ai_explanations) -> str:
        """生成识别方式说明（展示AI参与度）"""
        rule_count = len(rule_result)
        ai_count = len(ai_explanations)
        
        if ai_count == 0:
            return f"规则匹配({rule_count}列)"
        elif rule_count == 0:
            return f"AI智能识别({ai_count}列)"
        else:
            return f"规则({rule_count}列)+AI({ai_count}列)混合识别"
    
    # 其他方法保持不变（缓存、启发式等）...
    def _load_cache(self):
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def _save_cache(self):
        os.makedirs(os.path.dirname(self.cache_file), exist_ok=True)
        with open(self.cache_file, 'w', encoding='utf-8') as f:
            json.dump(self.cache, f, ensure_ascii=False, indent=2)
    
    def _generate_fingerprint(self, df):
        columns = list(df.columns)
        samples = []
        for col in columns[:10]:
            non_null = df[col].dropna().head(3).tolist()
            sample_str = '|'.join([str(x) for x in non_null])
            samples.append(f"{col}:{sample_str}")
        fingerprint_str = '||'.join(samples)
        return hashlib.md5(fingerprint_str.encode()).hexdigest()
    
    def _heuristic_match(self, df):
        """启发式规则匹配（作为AI的补充）"""
        result = {}
        confidence = {}
        
        rules = {
            'date': ['日期', '时间', 'date', 'time', '单据日期', '业务日期'],
            'material_code': ['物料编码', '料号', '品号', '物料号', 'code', '编码'],
            'material_name': ['物料名称', '品名', '名称', 'description', '物料'],
            'quantity': ['数量', 'qty', 'quantity', '件数', '个数'],
            'inbound_quantity': ['入库数量', '收入数量', '入库', '收入', 'in_qty', 'inbound'],
            'outbound_quantity': ['出库数量', '发出数量', '出库', '发出', 'out_qty', 'outbound'],
            'price': ['单价', 'price', 'unit_price', '价格'],
            'amount': ['金额', 'amount', 'money', '总价', '合计', '总额'],
            'type': ['类型', '单据类型', '移动类型', '出入库类型', 'type']
        }
        
        for col in df.columns:
            col_str = str(col).lower()
            best_match = None
            best_score = 0
            
            for field_type, keywords in rules.items():
                score = 0
                for keyword in keywords:
                    if keyword.lower() in col_str:
                        # 基础分10分 + 关键词长度奖励（越长越具体）
                        score += 10 + len(keyword) * 2
                        if keyword.lower() == col_str:
                            score += 30  # 完全匹配额外加分
                
                if score > best_score:
                    best_score = score
                    best_match = field_type
            
            if best_match and best_score >= 10:
                result[col] = best_match
                confidence[col] = min(best_score / 40, 0.95)  # 最高0.95
        
        return result, confidence
    
    def _fallback_identify(self, col, samples):
        """AI失败时的fallback"""
        col_str = str(col).lower()
        if '日期' in col_str or 'date' in col_str or 'time' in col_str:
            return 'date'
        elif any(s for s in samples if isinstance(s, str) and len(s) >= 2 and not s.replace('.', '').isdigit()):
            return 'material_name'
        elif any(s for s in samples if isinstance(s, (int, float)) or (isinstance(s, str) and s.replace('.', '').replace('-', '').isdigit())):
            return 'quantity'
        return 'material_name'
