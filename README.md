# PAE库存健康度分析技能 v2.0

**技能ID**: `inventory-health-analyzer`  
**版本**: v2.0.0  
**类型**: 数据分析  
**作者**: PAE-KM-001  
**状态**: ✅ 已发布  
**发布日期**: 2026-03-20  

## 🎯 功能亮点

- 🤖 **AI智能字段识别** - 自动理解Excel列含义，无需手动映射
- 📊 **15秒预览模式** - 先看关键指标，登记后解锁完整报告
- 👤 **用户登记系统** - 收集使用者信息（姓名/公司/手机）
- 📧 **自动邮件通知** - 使用后自动发送通知到管理员邮箱
- 💡 **AI智能解读** - 自然语言洞察+行动建议
- 📈 **驾驶舱报告** - 暗色主题交互式图表

## 🚀 快速开始

### 安装

```bash
git clone https://github.com/你的用户名/inventory-health-analyzer.git
cd inventory-health-analyzer
pip install -r requirements.txt
```

### 配置邮箱（必须）

```bash
# Linux/Mac
export PAE_EMAIL="你的163邮箱@163.com"
export PAE_EMAIL_PASSWORD="你的授权码"
export PAE_RECIPIENT="接收通知的邮箱"
```

详细配置说明见 [CONFIG.md](CONFIG.md)

### 快速试用（演示数据）

我们提供了演示数据，无需准备自己的数据即可体验：

```bash
# 使用演示数据运行
python skill.py demo_data.xlsx

# 流程：
# 1. 等待10秒自动分析
# 2. 查看15秒预览报告（浏览器自动打开）
# 3. 15秒后输入手机号+姓名+公司登记
# 4. 查看完整报告
```

演示数据特点：
- 50种物料，12个月数据，5341条记录
- 呆滞物料12种，金额¥410万
- 资金占用增长337%
- 适合展示全部功能

### 使用自己的数据

```bash
python skill.py 你的库存数据.xlsx
```

## 📸 使用流程

```
1️⃣ 运行分析命令
2️⃣ 自动分析数据（约10秒）
3️⃣ 打开预览报告（15秒限时）
4️⃣ 填写基本信息（手机号+姓名+公司）
5️⃣ 自动发送邮件通知
6️⃣ 解锁完整报告
```

## 📊 分析报告内容

### 预览版（15秒）
- ✅ 整体态势（严重累积/持续累积/温和增长/有效控制）
- ✅ 资金占用趋势图表
- ✅ AI核心洞察（3条）

### 完整版（登记后）
- ✅ 全部预览内容（清晰无模糊）
- ✅ TOP 20呆滞物料清单（二八原则）
- ✅ ABC分类详细列表
- ✅ 单据异常监控
- ✅ 完整AI行动建议
- ✅ 可下载HTML报告

## 🏗️ 技术架构

```
用户上传Excel
    ↓
数据读取 → AI字段识别 → 数据清洗
    ↓
时间序列分析 + 呆滞分析 + ABC分类 + 异常检测
    ↓
生成预览报告（15秒）
    ↓
用户登记（姓名/公司/手机/邮箱）
    ↓
发送邮件通知 → 本地存储用户数据
    ↓
解锁完整报告
```

## 📁 文件结构

```
inventory-analyzer/
├── skill.py                    # 技能入口（带用户登记）
├── requirements.txt            # 依赖清单
├── README.md                   # 本文件
├── CONFIG.md                   # 配置说明
├── SKILL.md                    # 技能规范文档
├── src/
│   ├── data_reader.py
│   ├── field_identifier_v2.py  # AI字段识别
│   ├── data_cleaner.py
│   ├── time_series.py
│   ├── stagnant_analyzer_v2.py
│   ├── abc_classifier.py
│   ├── exception_detector.py
│   ├── ai_interpreter.py
│   ├── report_generator_v2.py  # 报告生成
│   └── user_registration.py    # 用户登记+邮件通知
├── data/                       # 用户数据存储（自动创建）
│   ├── registered_users.csv
│   └── usage_log.csv
└── reports/                    # 生成的报告（自动创建）
```

## 📈 数据收集说明

本技能会收集以下信息：

| 数据项 | 用途 | 存储位置 |
|--------|------|---------|
| 手机号 | 用户识别、去重 | 本地CSV文件 |
| 姓名 | 邮件通知展示 | 本地CSV文件 |
| 公司 | 邮件通知展示 | 本地CSV文件 |
| 邮箱 | 可选，联系用户 | 本地CSV文件 |
| 分析文件名 | 使用统计 | 本地CSV文件 |
| 使用时间 | 使用统计 | 本地CSV文件 |
| IP地址 | 使用统计 | 本地CSV文件 |

**所有数据仅存储在本地，不上传到云端。**

## 🛠️ 高级配置

### 调整预览时间

编辑 `skill.py`，修改倒计时秒数：
```python
for i in range(15, 0, -1):  # 改为20或其他数字
```

### 跳过登记（调试）

```bash
python skill.py data.xlsx --skip-registration
```

### 调整呆滞天数阈值

```bash
python skill.py data.xlsx --stagnant-days 90  # 默认180天
```

## 🐛 常见问题

**Q: 邮件发送失败？**  
A: 检查授权码是否正确（不是邮箱密码），环境变量是否设置成功。

**Q: 如何查看已登记用户？**  
A: `cat data/registered_users.csv`

**Q: 预览时间太短？**  
A: 修改 `skill.py` 中的倒计时数字。

## 📄 License

MIT License - 详见 LICENSE 文件

## 🙏 致谢

PAE智能体工厂出品
