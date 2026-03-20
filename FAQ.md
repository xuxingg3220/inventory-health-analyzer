# 常见问题解答 (FAQ)

## 安装使用类

### Q1: 安装依赖时报错怎么办？

**A:** 
```bash
# 先升级pip
python -m pip install --upgrade pip

# 再安装依赖
pip install pandas openpyxl -i https://pypi.tuna.tsinghua.edu.cn/simple
```

如果还报错，检查Python版本：
```bash
python --version  # 需要3.8+
```

---

### Q2: 运行时报"模块未找到"错误？

**A:** 确保你在正确的目录运行：
```bash
cd inventory-analyzer  # 进入技能目录
python skill.py data.xlsx  # 运行
```

不要在 `src/` 目录内运行。

---

### Q3: 支持哪些Excel格式？

**A:** 
- ✅ .xlsx (Excel 2007+)
- ✅ .xls (Excel 97-2003)
- ❌ .csv (暂不支持，先用Excel打开另存为.xlsx)

---

### Q4: 我的ERP导出的字段名很奇怪，能识别吗？

**A:** 支持。AI会自动识别以下变体：

| 标准字段 | 可识别的变体 |
|---------|-------------|
| 物料编码 | 料号、Item No、Material Code、零件号 |
| 物料名称 | 品名、Description、物料描述 |
| 日期 | 单据日期、Date、时间、业务日期 |
| 入库数量 | 收入、In Qty、入库 |
| 出库数量 | 发出、Out Qty、出库 |

如果识别失败，可以在Excel里把列名改成标准名称。

---

## 功能类

### Q5: 15秒预览时间太短，能调长吗？

**A:** 可以。编辑 `skill.py`，找到：
```python
for i in range(15, 0, -1):  # 把15改成20或其他数字
```

---

### Q6: 呆滞天数阈值能改吗？

**A:** 可以。运行命令时添加参数：
```bash
python skill.py data.xlsx --stagnant-days 90  # 改成90天
```

---

### Q7: 为什么识别不出我的Excel字段？

**A:** 检查以下几点：
1. 第一行是否是列名（不是数据）
2. 是否有合并单元格（取消合并）
3. 是否有空行（删除空行）
4. 文件是否损坏（用Excel重新保存一次）

---

### Q8: 报告里的"二八原则"是什么意思？

**A:** 帕累托法则：
- 呆滞物料中，**20%的种类占80%的资金**
- 优先处理这20%，可快速释放大部分资金
- 例如：125种呆滞物料中，TOP 23种占1.45亿（总1.82亿的80%）

---

## 数据与隐私类

### Q9: 我的库存数据会上传到云端吗？

**A:** **绝对不会。**
- 所有分析在本地电脑完成
- 数据不离开你的机器
- 报告生成在本地
- 仅发送使用统计（时间、用户、文件名），不包含原始数据

---

### Q10: 用户信息存储在哪里？

**A:** 本地CSV文件：
```
inventory-analyzer/
└── data/
    ├── registered_users.csv    # 登记用户
    └── usage_log.csv           # 使用日志
```

可以用Excel打开查看。

---

### Q11: 如何删除我的使用记录？

**A:** 直接删除文件：
```bash
rm data/registered_users.csv  # 删除用户数据
rm data/usage_log.csv         # 删除使用日志
```

---

## 邮件通知类

### Q12: 邮件发送失败怎么办？

**A:** 检查以下几点：

1. **授权码是否正确**
   - 不是邮箱密码，是SMTP授权码
   - 163邮箱获取方式：设置 → POP3/SMTP/IMAP → 开启SMTP → 复制授权码

2. **环境变量是否设置成功**
   ```bash
   echo $PAE_EMAIL  # 应该显示你的邮箱
   ```

3. **网络是否通畅**
   - 163 SMTP需要连接外网
   - 检查防火墙设置

---

### Q13: 可以用其他邮箱吗（QQ/企业邮箱）？

**A:** 可以，需要修改配置：

```python
# 在 skill.py 中修改 EMAIL_CONFIG
EMAIL_CONFIG = {
    "smtp_server": "smtp.qq.com",  # QQ邮箱
    "smtp_port": 465,
    "sender_email": "你的QQ@qq.com",
    "sender_password": "QQ邮箱授权码",
    ...
}
```

常见邮箱SMTP设置：
| 邮箱 | SMTP服务器 | 端口 |
|------|-----------|------|
| 163 | smtp.163.com | 465 |
| QQ | smtp.qq.com | 465 |
| Gmail | smtp.gmail.com | 587 |
| Outlook | smtp.office365.com | 587 |

---

### Q14: 不想发邮件，怎么关闭？

**A:** 不设置环境变量即可：
```bash
# 不设置这些变量
export PAE_EMAIL=""
export PAE_EMAIL_PASSWORD=""
```

运行时会提示"邮件功能未配置（跳过）"，其他功能正常。

---

## 性能类

### Q15: 能处理多大的数据量？

**A:** 实测数据：
| 数据量 | 分析时间 | 内存占用 |
|--------|---------|---------|
| 1,000行 | 5秒 | 100MB |
| 10,000行 | 10秒 | 200MB |
| 50,000行 | 30秒 | 500MB |
| 100,000行 | 60秒 | 1GB |

建议分批处理超大数据。

---

### Q16: 分析速度太慢怎么办？

**A:** 优化建议：
1. 只分析需要的Sheet（如果有多个）
2. 删除不必要的列（只保留：物料编码、名称、日期、入库、出库、单价）
3. 缩短时间范围（分析6个月而非12个月）

---

## 输出类

### Q17: 报告能导出PDF吗？

**A:** 当前版本只支持HTML。导出PDF的方法：
1. 用浏览器打开HTML报告
2. 按 Ctrl+P（打印）
3. 选择"另存为PDF"
4. 保存

---

### Q18: 能导出Excel吗？

**A:** 当前版本只支持HTML报告。后续版本会添加Excel导出功能。

---

### Q19: 报告里的图表能单独保存吗？

**A:** 可以：
1. 右键点击图表
2. 选择"图片另存为"
3. 保存为PNG

---

## 调试类

### Q20: 如何跳过登记直接看完整报告？

**A:** 调试模式：
```bash
python skill.py data.xlsx --skip-registration
```

---

### Q21: 报错信息看不懂怎么办？

**A:** 开启详细日志：
```python
# 在 skill.py 开头添加
import logging
logging.basicConfig(level=logging.DEBUG)
```

然后重新运行，把报错信息复制给我。

---

### Q22: 如何反馈Bug或建议？

**A:** 
1. GitHub/Gitee 提交 Issue
2. 发送邮件到：你的邮箱
3. 直接联系我

反馈时请提供：
- 错误截图
- 数据样本（脱敏）
- Python版本 (`python --version`)

---

## 其他

### Q23: 这个工具收费吗？

**A:** **完全免费，开源使用。**
- 代码开源（MIT License）
- 可自由修改、分发
- 可商用（遵守MIT协议）

---

### Q24: 能定制开发吗？

**A:** 可以。基于MIT License，你可以：
- 自己修改代码
- 雇佣开发者修改
- 联系我定制（如果有档期）

---

### Q25: 有交流群吗？

**A:** 暂无。有问题直接：
- GitHub/Gitee 提 Issue
- 发邮件

后续可能会建群。
