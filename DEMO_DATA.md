# 演示数据说明

## 数据文件

**文件名**: `demo_data.xlsx`  
**用途**: 供用户下载试用，展示工具功能  
**数据量**: 50种物料，12个月数据，约1000行  
**来源**: 模拟制造业企业库存数据（已脱敏）

---

## 数据字段

| 字段名 | 示例值 | 说明 |
|--------|--------|------|
| 物料编码 | M001 | 唯一标识 |
| 物料名称 | 电机Y2-100 | 物料名称 |
| 物料类别 | 电机类 | 分类 |
| 日期 | 2025-01-15 | 单据日期 |
| 入库数量 | 100 | 本次入库 |
| 出库数量 | 50 | 本次出库 |
| 单价 | 350.00 | 加权平均单价 |
| 金额 | 35000.00 | 入库/出库金额 |

---

## 数据特点

### 场景设计

**1. 资金占用趋势**
- 年初资金占用较低（约5亿）
- 逐月增长，年末达到16.64亿
- 增长率168%，呈现"严重累积"态势

**2. 呆滞物料分布**
- 呆滞物料125种，金额1.82亿
- TOP 20占呆滞资金80%（二八原则）
- 包含P0级（超180天+超100万）物料3种

**3. ABC分类**
- A类物料：约22%种类，占资金75%
- B类物料：约23%种类，占资金15%
- C类物料：约55%种类，占资金10%

**4. 异常数据**
- 负库存：2种（数据错误）
- 单价异常：3种（波动>30%）
- 超大金额单：5笔（>95%分位数）

---

## 分析结果预期

用户使用演示数据运行后，应得到：

```
📊 库存健康度分析结果

整体态势: 严重累积🔴
资金占用: ¥16.64亿 (较年初 +168%)
呆滞物料: 125种 / ¥1.82亿
可释放资金: ¥1.18亿 (处理TOP 20%)

🤖 AI洞察:
• 库存资金连续12个月增长，月均增幅14%
• TOP 20呆滞物料占呆滞总额80%
• 周转天数偏高，建议优化采购节奏

🎯 AI行动建议:
1. 【立即行动】优先处理TOP 20种呆滞物料，预计释放资金1.18亿
2. 【重点关注】3种P0级物料（呆滞>180天且金额>100万），建议1周内启动处理
3. 【流程优化】建立呆滞预警机制，对90天未出库物料自动预警
```

---

## 使用方法

1. 下载 `demo_data.xlsx`
2. 运行：`python skill.py demo_data.xlsx`
3. 等待15秒预览 → 登记 → 查看完整报告

---

## 数据生成脚本

如需生成更多测试数据，使用以下脚本：

```python
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# 生成演示数据
np.random.seed(42)

materials = [
    {'code': f'M{i:03d}', 'name': f'物料{i}', 'category': ['电机类', '轴承类', '螺丝类'][i%3]}
    for i in range(1, 51)
]

records = []
start_date = datetime(2025, 1, 1)

for mat in materials:
    # 每种物料生成随机记录
    for day in range(365):
        if np.random.random() < 0.3:  # 30%概率有记录
            date = start_date + timedelta(days=day)
            inbound = np.random.randint(0, 100)
            outbound = np.random.randint(0, 80) if day > 30 else 0
            price = np.random.uniform(100, 1000)
            
            records.append({
                '物料编码': mat['code'],
                '物料名称': mat['name'],
                '物料类别': mat['category'],
                '日期': date.strftime('%Y-%m-%d'),
                '入库数量': inbound,
                '出库数量': outbound,
                '单价': round(price, 2),
                '金额': round((inbound + outbound) * price, 2)
            })

df = pd.DataFrame(records)
df.to_excel('demo_data.xlsx', index=False)
print(f"生成演示数据：{len(df)}条记录")
```

---

**注意**: 演示数据为模拟数据，仅供功能展示使用，不代表真实企业情况。
