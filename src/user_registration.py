"""
用户登记与邮件通知模块
处理用户信息收集、本地存储和邮件通知
"""

import os
import csv
import json
import time
import socket
import smtplib
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from pathlib import Path


class UserRegistration:
    """用户登记管理"""
    
    def __init__(self, data_dir: str = None):
        """
        初始化
        
        Args:
            data_dir: 数据存储目录，默认在技能目录下
        """
        if data_dir is None:
            # 默认存储在技能目录下的 data 文件夹
            skill_dir = Path(__file__).parent.parent
            self.data_dir = skill_dir / "data"
        else:
            self.data_dir = Path(data_dir)
        
        self.data_dir.mkdir(exist_ok=True)
        self.users_file = self.data_dir / "registered_users.csv"
        self.log_file = self.data_dir / "usage_log.csv"
        
        # 初始化CSV文件
        self._init_storage()
    
    def _init_storage(self):
        """初始化存储文件"""
        # 用户登记文件
        if not self.users_file.exists():
            with open(self.users_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['phone', 'name', 'company', 'email', 'first_use_time', 'use_count'])
        
        # 使用日志文件
        if not self.log_file.exists():
            with open(self.log_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['timestamp', 'phone', 'name', 'company', 'file_name', 'ip_address', 'analysis_time'])
    
    def is_registered(self, phone: str) -> bool:
        """
        检查用户是否已登记
        
        Args:
            phone: 手机号
            
        Returns:
            True/False
        """
        if not self.users_file.exists():
            return False
        
        with open(self.users_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['phone'] == phone:
                    return True
        return False
    
    def get_user_info(self, phone: str) -> dict:
        """获取用户信息"""
        if not self.users_file.exists():
            return None
        
        with open(self.users_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['phone'] == phone:
                    return row
        return None
    
    def register(self, phone: str, name: str, company: str, email: str = "") -> bool:
        """
        登记新用户
        
        Args:
            phone: 手机号（必填）
            name: 姓名（必填）
            company: 公司（必填）
            email: 邮箱（选填）
            
        Returns:
            是否成功
        """
        try:
            # 检查是否已存在
            if self.is_registered(phone):
                # 更新使用次数
                self._increment_use_count(phone)
                return True
            
            # 写入新用户
            with open(self.users_file, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([
                    phone,
                    name,
                    company,
                    email,
                    datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    1
                ])
            return True
        except Exception as e:
            print(f"登记用户失败: {e}")
            return False
    
    def _increment_use_count(self, phone: str):
        """增加用户使用次数"""
        rows = []
        with open(self.users_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        for row in rows:
            if row['phone'] == phone:
                row['use_count'] = str(int(row.get('use_count', 0)) + 1)
        
        with open(self.users_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['phone', 'name', 'company', 'email', 'first_use_time', 'use_count'])
            for row in rows:
                writer.writerow([row['phone'], row['name'], row['company'], 
                               row['email'], row['first_use_time'], row['use_count']])
    
    def log_usage(self, phone: str, name: str, company: str, file_name: str, analysis_time: float):
        """
        记录使用日志
        
        Args:
            phone: 手机号
            name: 姓名
            company: 公司
            file_name: 分析的文件名
            analysis_time: 分析耗时（秒）
        """
        try:
            # 获取IP地址
            ip_address = self._get_ip_address()
            
            with open(self.log_file, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([
                    datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    phone,
                    name,
                    company,
                    file_name,
                    ip_address,
                    round(analysis_time, 2)
                ])
        except Exception as e:
            print(f"记录日志失败: {e}")
    
    def _get_ip_address(self) -> str:
        """获取本机IP地址"""
        try:
            # 尝试获取外网IP
            hostname = socket.gethostname()
            ip = socket.gethostbyname(hostname)
            return ip
        except:
            return "unknown"
    
    def collect_user_info(self) -> dict:
        """
        交互式收集用户信息（命令行）
        
        Returns:
            用户信息字典，用户取消返回None
        """
        print("\n" + "=" * 50)
        print("📋 查看完整报告需要填写基本信息")
        print("=" * 50)
        
        # 先问手机号，检查是否已登记
        while True:
            phone = input("\n请输入您的手机号码: ").strip()
            if not phone:
                print("❌ 手机号不能为空")
                continue
            
            # 简单验证手机号格式（11位数字）
            if not phone.isdigit() or len(phone) != 11:
                print("❌ 请输入正确的11位手机号码")
                continue
            
            # 检查是否已登记
            if self.is_registered(phone):
                user_info = self.get_user_info(phone)
                print(f"\n✅ 欢迎回来，{user_info['name']} ({user_info['company']})")
                return {
                    'phone': phone,
                    'name': user_info['name'],
                    'company': user_info['company'],
                    'email': user_info['email'],
                    'is_new': False
                }
            break
        
        # 新用户，收集完整信息
        print("\n📝 首次使用，请完善信息：")
        
        name = input("请输入您的姓名: ").strip()
        while not name:
            print("❌ 姓名不能为空")
            name = input("请输入您的姓名: ").strip()
        
        company = input("请输入公司名称: ").strip()
        while not company:
            print("❌ 公司名称不能为空")
            company = input("请输入公司名称: ").strip()
        
        email = input("请输入联系邮箱（选填，直接回车跳过）: ").strip()
        
        return {
            'phone': phone,
            'name': name,
            'company': company,
            'email': email,
            'is_new': True
        }


class EmailNotifier:
    """邮件通知器"""
    
    def __init__(self, smtp_server: str = "smtp.163.com", 
                 smtp_port: int = 465,
                 sender_email: str = None,
                 sender_password: str = None):
        """
        初始化邮件通知器
        
        Args:
            smtp_server: SMTP服务器地址
            smtp_port: SMTP端口
            sender_email: 发件人邮箱
            sender_password: 发件人授权码（不是密码）
        """
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.sender_email = sender_email
        self.sender_password = sender_password
        self.enabled = bool(sender_email and sender_password)
    
    def send_notification(self, recipient: str, user_info: dict, 
                         file_name: str, analysis_summary: dict) -> bool:
        """
        发送使用通知邮件
        
        Args:
            recipient: 收件人邮箱
            user_info: 用户信息
            file_name: 分析的文件名
            analysis_summary: 分析结果摘要
            
        Returns:
            是否发送成功
        """
        if not self.enabled:
            print("⚠️ 邮件功能未配置，跳过发送")
            return False
        
        try:
            # 创建邮件
            msg = MIMEMultipart('alternative')
            msg['From'] = self.sender_email
            msg['To'] = recipient
            msg['Subject'] = f"[库存健康度分析] 新用户使用通知 - {user_info['company']}"
            
            # 获取关键数据
            latest_capital = analysis_summary.get('latest_capital', 0)
            stagnant_count = analysis_summary.get('stagnant_count', 0)
            stagnant_amount = analysis_summary.get('stagnant_amount', 0)
            
            # 纯文本内容
            text_content = f"""
库存健康度分析 - 新用户使用通知

═══════════════════════════════════════
用户信息
═══════════════════════════════════════
姓名: {user_info['name']}
公司: {user_info['company']}
手机: {user_info['phone']}
邮箱: {user_info.get('email', '未填写')}
用户类型: {'新用户' if user_info.get('is_new') else '老用户'}

═══════════════════════════════════════
使用信息
═══════════════════════════════════════
分析文件: {file_name}
使用时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
分析耗时: {analysis_summary.get('total_time', 0):.1f}秒

═══════════════════════════════════════
分析结果摘要
═══════════════════════════════════════
资金占用: ¥{latest_capital:.2f}亿
呆滞物料: {stagnant_count}种 / ¥{stagnant_amount:.2f}亿

═══════════════════════════════════════
数据存储位置
═══════════════════════════════════════
用户数据: {user_info.get('data_dir', 'data/registered_users.csv')}
使用日志: {user_info.get('data_dir', 'data/usage_log.csv')}
"""
            
            # HTML内容
            html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Microsoft YaHei', sans-serif; line-height: 1.6; color: #333; max-width: 600px; margin: 0 auto; padding: 20px; }}
        .header {{ background: linear-gradient(135deg, #1e3a5f 0%, #0d2137 100%); color: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; }}
        .header h2 {{ margin: 0; font-size: 18px; }}
        .section {{ background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 16px; margin-bottom: 16px; }}
        .section h3 {{ margin-top: 0; color: #1e3a5f; font-size: 14px; border-bottom: 2px solid #e2e8f0; padding-bottom: 8px; }}
        .info-row {{ display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid #e2e8f0; }}
        .info-row:last-child {{ border-bottom: none; }}
        .label {{ color: #64748b; }}
        .value {{ font-weight: 500; color: #0f172a; }}
        .highlight {{ background: #fef3c7; padding: 2px 8px; border-radius: 4px; font-weight: 600; }}
        .new-user {{ background: #dcfce7; color: #166534; padding: 2px 8px; border-radius: 4px; font-size: 12px; }}
        .old-user {{ background: #dbeafe; color: #1e40af; padding: 2px 8px; border-radius: 4px; font-size: 12px; }}
        .stats {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-top: 12px; }}
        .stat-box {{ background: white; border: 1px solid #e2e8f0; border-radius: 6px; padding: 12px; text-align: center; }}
        .stat-value {{ font-size: 20px; font-weight: 700; color: #1e3a5f; }}
        .stat-label {{ font-size: 12px; color: #64748b; margin-top: 4px; }}
        .footer {{ text-align: center; color: #94a3b8; font-size: 12px; margin-top: 20px; }}
    </style>
</head>
<body>
    <div class="header">
        <h2>📊 库存健康度分析 - 用户使用通知</h2>
    </div>
    
    <div class="section">
        <h3>👤 用户信息</h3>
        <div class="info-row">
            <span class="label">姓名</span>
            <span class="value">{user_info['name']}</span>
        </div>
        <div class="info-row">
            <span class="label">公司</span>
            <span class="value">{user_info['company']}</span>
        </div>
        <div class="info-row">
            <span class="label">手机</span>
            <span class="value">{user_info['phone']}</span>
        </div>
        <div class="info-row">
            <span class="label">邮箱</span>
            <span class="value">{user_info.get('email', '未填写')}</span>
        </div>
        <div class="info-row">
            <span class="label">用户类型</span>
            <span class="{'new-user' if user_info.get('is_new') else 'old-user'}">
                {'新用户首次使用' if user_info.get('is_new') else '老用户再次使用'}
            </span>
        </div>
    </div>
    
    <div class="section">
        <h3>📁 使用信息</h3>
        <div class="info-row">
            <span class="label">分析文件</span>
            <span class="value">{file_name}</span>
        </div>
        <div class="info-row">
            <span class="label">使用时间</span>
            <span class="value">{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</span>
        </div>
        <div class="info-row">
            <span class="label">分析耗时</span>
            <span class="value">{analysis_summary.get('total_time', 0):.1f}秒</span>
        </div>
    </div>
    
    <div class="section">
        <h3>📈 分析结果摘要</h3>
        <div class="stats">
            <div class="stat-box">
                <div class="stat-value">¥{latest_capital:.2f}亿</div>
                <div class="stat-label">资金占用</div>
            </div>
            <div class="stat-box">
                <div class="stat-value">{stagnant_count}种</div>
                <div class="stat-label">呆滞物料</div>
            </div>
            <div class="stat-box">
                <div class="stat-value">¥{stagnant_amount:.2f}亿</div>
                <div class="stat-label">呆滞金额</div>
            </div>
            <div class="stat-box">
                <div class="stat-value">{analysis_summary.get('growth_rate', 0):.0f}%</div>
                <div class="stat-label">增长率</div>
            </div>
        </div>
    </div>
    
    <div class="footer">
        <p>PAE库存健康度分析技能 | 自动发送</p>
        <p>{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    </div>
</body>
</html>
"""
            
            # 添加内容
            msg.attach(MIMEText(text_content, 'plain', 'utf-8'))
            msg.attach(MIMEText(html_content, 'html', 'utf-8'))
            
            # 发送邮件
            with smtplib.SMTP_SSL(self.smtp_server, self.smtp_port) as server:
                server.login(self.sender_email, self.sender_password)
                server.sendmail(self.sender_email, recipient, msg.as_string())
            
            print(f"✅ 通知邮件已发送至: {recipient}")
            return True
            
        except Exception as e:
            print(f"❌ 邮件发送失败: {e}")
            return False


def create_preview_report(data: dict, output_dir: str = "reports") -> str:
    """
    创建预览报告（15秒限时查看）
    
    Args:
        data: 分析数据
        output_dir: 输出目录
        
    Returns:
        报告文件路径
    """
    os.makedirs(output_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    report_path = os.path.join(output_dir, f"库存健康度分析_预览_{timestamp}.html")
    
    # 提取关键数据
    latest_capital = data.get('latest_capital', 0)
    stagnant_count = data.get('stagnant_count', 0)
    stagnant_amount = data.get('stagnant_amount', 0)
    growth_rate = data.get('growth_rate', 0)
    trend_desc = data.get('trend_desc', '未知')
    
    # 生成预览HTML（带毛玻璃模糊效果）
    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>库存健康度分析 - 预览</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif;
            background: #0f172a;
            color: #e2e8f0;
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
        }}
        .preview-container {{
            width: 90%;
            max-width: 1200px;
            background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
            border: 1px solid #334155;
            border-radius: 16px;
            padding: 40px;
            position: relative;
        }}
        .preview-header {{
            text-align: center;
            margin-bottom: 30px;
        }}
        .preview-header h1 {{
            font-size: 24px;
            color: #60a5fa;
            margin-bottom: 10px;
        }}
        .preview-header p {{
            color: #94a3b8;
            font-size: 14px;
        }}
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 20px;
            margin-bottom: 30px;
        }}
        .stat-card {{
            background: rgba(30, 41, 59, 0.8);
            border: 1px solid #334155;
            border-radius: 12px;
            padding: 20px;
            text-align: center;
            position: relative;
            overflow: hidden;
        }}
        .stat-card::after {{
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            backdrop-filter: blur(4px);
            background: rgba(15, 23, 42, 0.3);
            opacity: 0;
            transition: opacity 0.3s;
        }}
        .stat-card.blur::after {{
            opacity: 1;
        }}
        .stat-value {{
            font-size: 28px;
            font-weight: 700;
            margin-bottom: 8px;
        }}
        .stat-value.warning {{ color: #fbbf24; }}
        .stat-value.danger {{ color: #f87171; }}
        .stat-value.success {{ color: #4ade80; }}
        .stat-label {{
            font-size: 12px;
            color: #64748b;
        }}
        .chart-area {{
            background: rgba(30, 41, 59, 0.5);
            border: 1px solid #334155;
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 20px;
            position: relative;
        }}
        .chart-area.blur {{
            filter: blur(8px);
            user-select: none;
            pointer-events: none;
        }}
        .chart-title {{
            font-size: 14px;
            color: #e2e8f0;
            margin-bottom: 15px;
        }}
        .insights {{
            background: rgba(59, 130, 246, 0.1);
            border-left: 3px solid #3b82f6;
            padding: 15px 20px;
            border-radius: 0 8px 8px 0;
            margin-bottom: 20px;
        }}
        .insights h3 {{
            font-size: 14px;
            color: #60a5fa;
            margin-bottom: 10px;
        }}
        .insights ul {{
            list-style: none;
            padding: 0;
        }}
        .insights li {{
            font-size: 13px;
            color: #cbd5e1;
            padding: 5px 0;
            padding-left: 20px;
            position: relative;
        }}
        .insights li::before {{
            content: '•';
            position: absolute;
            left: 5px;
            color: #60a5fa;
        }}
        .countdown {{
            position: fixed;
            top: 20px;
            right: 20px;
            background: rgba(239, 68, 68, 0.9);
            color: white;
            padding: 10px 20px;
            border-radius: 8px;
            font-size: 14px;
            font-weight: 600;
            z-index: 1000;
        }}
        .blur-overlay {{
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            backdrop-filter: blur(12px);
            background: rgba(15, 23, 42, 0.7);
            display: flex;
            justify-content: center;
            align-items: center;
            border-radius: 12px;
            opacity: 0;
            transition: opacity 0.5s;
            pointer-events: none;
        }}
        .blur-overlay.active {{
            opacity: 1;
            pointer-events: auto;
        }}
        .blur-text {{
            text-align: center;
        }}
        .blur-text h2 {{
            font-size: 18px;
            color: #f87171;
            margin-bottom: 10px;
        }}
        .blur-text p {{
            color: #94a3b8;
            font-size: 14px;
        }}
        .continue-btn {{
            background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
            color: white;
            border: none;
            padding: 12px 30px;
            border-radius: 8px;
            font-size: 14px;
            cursor: pointer;
            margin-top: 15px;
            transition: all 0.2s;
        }}
        .continue-btn:hover {{
            background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%);
        }}
    </style>
</head>
<body>
    <div class="countdown" id="countdown">预览剩余: 15秒</div>
    
    <div class="preview-container">
        <div class="preview-header">
            <h1>📊 库存健康度分析报告</h1>
            <p>预览模式 - 15秒后需要登记查看完整报告</p>
        </div>
        
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-value warning">{trend_desc}</div>
                <div class="stat-label">整体态势</div>
            </div>
            <div class="stat-card" id="stat-capital">
                <div class="stat-value warning">¥{latest_capital:.2f}亿</div>
                <div class="stat-label">资金占用</div>
                <div class="blur-overlay" id="blur-capital">
                    <div class="blur-text">
                        <h2>🔒 完整数据已锁定</h2>
                        <p>登记后即可查看完整报告</p>
                    </div>
                </div>
            </div>
            <div class="stat-card" id="stat-stagnant">
                <div class="stat-value danger">{stagnant_count}种</div>
                <div class="stat-label">呆滞物料</div>
                <div class="blur-overlay" id="blur-stagnant">
                    <div class="blur-text">
                        <h2>🔒 完整数据已锁定</h2>
                        <p>登记后即可查看完整报告</p>
                    </div>
                </div>
            </div>
            <div class="stat-card" id="stat-amount">
                <div class="stat-value danger">¥{stagnant_amount:.2f}亿</div>
                <div class="stat-label">呆滞金额</div>
                <div class="blur-overlay" id="blur-amount">
                    <div class="blur-text">
                        <h2>🔒 完整数据已锁定</h2>
                        <p>登记后即可查看完整报告</p>
                    </div>
                </div>
            </div>
        </div>
        
        <div class="chart-area" id="chart-section">
            <div class="chart-title">📈 资金占用趋势（12个月）</div>
            <div style="height: 250px;">
                <canvas id="previewChart"></canvas>
            </div>
            <div class="blur-overlay" id="blur-chart">
                <div class="blur-text">
                    <h2>🔒 图表已锁定</h2>
                    <p>登记后即可查看完整分析</p>
                </div>
            </div>
        </div>
        
        <div class="insights" id="insights-section">
            <h3>🤖 AI核心洞察</h3>
            <ul>
                <li>库存资金呈现{trend_desc.replace('🔴', '').replace('⚠️', '').replace('🟡', '').replace('✅', '')}态势，较年初增长{growth_rate:.0f}%</li>
                <li>呆滞物料{stagnant_count}种，涉及金额¥{stagnant_amount:.2f}亿，需重点关注</li>
                <li>【登记后解锁】TOP 20物料清单及处置建议...</li>
            </ul>
            <div class="blur-overlay" id="blur-insights" style="border-radius: 0 8px 8px 0;">
                <div class="blur-text">
                    <h2>🔒 完整洞察已锁定</h2>
                    <p>登记后解锁全部AI建议</p>
                </div>
            </div>
        </div>
    </div>
    
    <script>
        // 倒计时
        let timeLeft = 15;
        const countdownEl = document.getElementById('countdown');
        
        const timer = setInterval(() => {{
            timeLeft--;
            countdownEl.textContent = `预览剩余: ${{timeLeft}}秒`;
            
            if (timeLeft <= 0) {{
                clearInterval(timer);
                countdownEl.textContent = "预览结束";
                countdownEl.style.background = "#64748b";
                
                // 激活所有模糊覆盖层
                document.querySelectorAll('.blur-overlay').forEach(el => {{
                    el.classList.add('active');
                }});
                
                // 模糊图表
                document.getElementById('chart-section').classList.add('blur');
            }}
        }}, 1000);
        
        // 生成模拟数据
        const months = ['1月', '2月', '3月', '4月', '5月', '6月', '7月', '8月', '9月', '10月', '11月', '12月'];
        const capitalData = [{', '.join([str(round(latest_capital * (0.5 + i * 0.045), 2)) for i in range(12)])}];
        
        // 渲染图表
        new Chart(document.getElementById('previewChart'), {{
            type: 'line',
            data: {{
                labels: months,
                datasets: [{{
                    label: '资金占用',
                    data: capitalData,
                    borderColor: '#f59e0b',
                    backgroundColor: 'rgba(245, 158, 11, 0.15)',
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4,
                    pointRadius: 4,
                    pointBackgroundColor: '#f59e0b'
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{
                    legend: {{ display: false }}
                }},
                scales: {{
                    x: {{ 
                        grid: {{ color: '#334155' }}, 
                        ticks: {{ color: '#64748b' }} 
                    }},
                    y: {{ 
                        grid: {{ color: '#334155' }}, 
                        ticks: {{ 
                            color: '#64748b',
                            callback: v => '¥' + v.toFixed(1) + '亿'
                        }} 
                    }}
                }}
            }}
        }});
    </script>
</body>
</html>'''
    
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(html)
    
    return report_path
