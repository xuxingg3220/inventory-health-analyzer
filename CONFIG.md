# PAE库存健康度分析技能 v2.0 - 发布版配置说明

## 快速开始

### 1. 安装

```bash
pip install pandas openpyxl
```

### 2. 配置邮箱（必须）

本技能需要配置163邮箱才能发送使用通知。

#### 步骤1：获取163邮箱授权码

1. 登录 [mail.163.com](https://mail.163.com)
2. 点击顶部 **设置** → **POP3/SMTP/IMAP**
3. 开启 **SMTP服务**（需要手机发送短信验证）
4. 验证后，复制显示的**授权码**（16位字母数字，如 `ABCD1234EFGH5678`）

⚠️ **注意**：授权码不是邮箱密码，是单独的一串！

#### 步骤2：设置环境变量

**Linux/Mac:**
```bash
export PAE_EMAIL="你的163邮箱@163.com"
export PAE_EMAIL_PASSWORD="你的授权码"
export PAE_RECIPIENT="接收通知的邮箱（可以是你的其他邮箱）"
```

**Windows CMD:**
```cmd
set PAE_EMAIL=你的163邮箱@163.com
set PAE_EMAIL_PASSWORD=你的授权码
set PAE_RECIPIENT=接收通知的邮箱
```

**Windows PowerShell:**
```powershell
$env:PAE_EMAIL="你的163邮箱@163.com"
$env:PAE_EMAIL_PASSWORD="你的授权码"
$env:PAE_RECIPIENT="接收通知的邮箱"
```

### 3. 使用技能

```bash
python skill.py 你的库存数据.xlsx
```

## 使用流程

```
1. 运行分析命令
        ↓
2. 自动分析数据（约10秒）
        ↓
3. 打开预览报告（15秒限时查看）
   - 能看到：整体态势、资金占用趋势、AI洞察
   - 15秒后：自动锁定，显示模糊效果
        ↓
4. 弹出登记提示
   - 输入手机号 → 检查是否已登记
   - 新用户：填写姓名、公司、邮箱（选填）
   - 老用户：自动识别，无需重复填写
        ↓
5. 自动发送邮件通知到管理员
        ↓
6. 解锁完整报告（含TOP清单、明细、下载功能）
```

## 数据存储

用户数据存储在技能目录下的 `data/` 文件夹：

```
inventory-analyzer/
├── data/
│   ├── registered_users.csv    # 登记用户列表
│   └── usage_log.csv           # 使用日志（时间、用户、文件名等）
```

**注意**：用户数据仅存储在本地，不上传到云端。

## 调试模式

跳过用户登记，直接查看完整报告：

```bash
python skill.py 你的库存数据.xlsx --skip-registration
```

## 常见问题

### Q1: 邮件发送失败怎么办？

检查以下几点：
1. 授权码是否正确（不是邮箱密码）
2. 环境变量是否设置成功（`echo $PAE_EMAIL` 查看）
3. 163邮箱的SMTP服务是否已开启

### Q2: 如何查看已登记的用户？

```bash
cat data/registered_users.csv
```

### Q3: 如何查看使用日志？

```bash
cat data/usage_log.csv
```

### Q4: 预览时间可以调整吗？

修改 `skill.py` 中的倒计时时间（默认15秒）：
```python
for i in range(15, 0, -1):  # 改为其他秒数
```

## 发布到GitHub/Gitee

### 发布前检查清单

- [ ] 代码测试通过
- [ ] SKILL.md 文档完整
- [ ] README.md 使用说明清晰
- [ ] 移除敏感信息（测试用的邮箱密码等）
- [ ] 添加 LICENSE 文件

### 发布步骤

1. 创建GitHub/Gitee仓库
2. 推送代码
3. 创建Release标签（如 v2.0.0）
4. 写Release说明（功能亮点、使用方式）

### 分享给朋友

直接发送仓库链接：
```
https://github.com/你的用户名/inventory-health-analyzer
```

或Gitee链接（国内访问更快）：
```
https://gitee.com/你的用户名/inventory-health-analyzer
```

## 联系支持

PAE智能体工厂 - 库存健康度分析项目组
