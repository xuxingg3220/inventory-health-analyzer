#!/usr/bin/env python3
"""
PAE库存健康度分析技能 v2.0 - 发布版

带用户登记功能：
- 15秒预览后自动跳转登记
- 收集姓名/公司/手机号（必填）/邮箱（选填）
- 发送邮件通知到管理员
- 本地存储用户数据

使用方法:
    用户在命令行运行：python skill.py <excel文件路径>
"""

import os
import sys
import json
import webbrowser
import time
from pathlib import Path

# 添加src到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# 导入分析模块
try:
    from data_reader import DataReader
    from data_cleaner import DataCleaner
    from time_series import TimeSeriesAnalyzer
    from abc_classifier import ABCClassifier
    from exception_detector import ExceptionDetector
    from field_identifier_v2 import FieldIdentifierV2
    from stagnant_analyzer_v2 import StagnantAnalyzerV2
    from report_generator_v2 import ReportGeneratorV2
    from ai_interpreter import AIInterpreter
    from user_registration import UserRegistration, EmailNotifier, create_preview_report
    MODULES_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ 模块加载警告: {e}")
    MODULES_AVAILABLE = False


# 配置 - 需要修改为你的163邮箱信息
EMAIL_CONFIG = {
    "smtp_server": "smtp.163.com",
    "smtp_port": 465,
    "sender_email": os.environ.get("PAE_EMAIL", ""),  # 你的163邮箱
    "sender_password": os.environ.get("PAE_EMAIL_PASSWORD", ""),  # 授权码（不是密码）
    "recipient_email": os.environ.get("PAE_RECIPIENT", "")  # 接收通知的邮箱
}


def analyze(file_path: str, **kwargs) -> dict:
    """
    技能主函数 - 分析库存数据（带用户登记）
    
    Args:
        file_path: Excel文件路径
        **kwargs:
            - stagnant_days: 呆滞天数阈值（默认180）
            - sheet_name: 指定工作表（默认自动识别）
            - ai_mode: 是否启用AI（默认True）
            - skip_registration: 是否跳过登记（调试用，默认False）
    
    Returns:
        {
            "summary": "对话摘要（markdown格式）",
            "report_path": "HTML报告路径",
            "data": {详细数据}
        }
    """
    
    if not MODULES_AVAILABLE:
        return {
            "error": "分析模块未加载，请检查依赖",
            "summary": "❌ 分析失败：模块加载错误"
        }
    
    if not os.path.exists(file_path):
        return {
            "error": f"文件不存在: {file_path}",
            "summary": "❌ 分析失败：文件不存在"
        }
    
    # 执行分析
    result = _run_analysis(file_path, **kwargs)
    
    if not result.get('success'):
        return {
            "error": result.get('error', '分析失败'),
            "summary": f"❌ 分析失败: {result.get('error', '未知错误')}"
        }
    
    # 是否跳过登记（调试用）
    skip_registration = kwargs.get('skip_registration', False)
    
    if not skip_registration:
        # 步骤1: 显示预览报告（15秒）
        _show_preview(result)
        
        # 步骤2: 用户登记
        user_info = _handle_registration(result, file_path)
        
        if user_info is None:
            return {
                "error": "用户取消登记",
                "summary": "❌ 已取消：需要登记才能查看完整报告"
            }
    
    # 步骤3: 生成完整报告（预览后或跳过时）
    report_path = _generate_full_report(result)
    result['report_path'] = report_path
    
    # 生成对话摘要
    summary = _generate_summary(result)
    
    return {
        "summary": summary,
        "report_path": result.get('report_path'),
        "data": result.get('data'),
        "success": result.get('success', False)
    }


def _run_analysis(file_path: str, **kwargs) -> dict:
    """执行完整分析流程"""
    
    import time as time_module
    from datetime import datetime
    
    start_time = time_module.time()
    ai_mode = kwargs.get('ai_mode', True)
    
    try:
        # 1. 读取数据
        print("📊 正在读取数据...")
        reader = DataReader()
        raw_data = reader.read(file_path)
        
        if raw_data is None:
            return {"error": "读取数据失败", "success": False}
        
        # 2. AI字段识别
        print("🔍 正在识别字段...")
        identifier = FieldIdentifierV2(use_ai=ai_mode)
        field_mapping, identify_method, ai_stats = identifier.identify(raw_data)
        
        # 3. 数据清洗
        print("🧹 正在清洗数据...")
        cleaner = DataCleaner()
        clean_data, clean_log = cleaner.clean(raw_data, field_mapping)
        
        # 4. 时间序列分析
        print("📈 正在分析时间序列...")
        ts_analyzer = TimeSeriesAnalyzer()
        time_series_data = ts_analyzer.analyze(clean_data, field_mapping)
        
        # 5. 呆滞分析
        print("⚠️ 正在分析呆滞物料...")
        stagnant_days = kwargs.get('stagnant_days', 180)
        stagnant_analyzer = StagnantAnalyzerV2(stagnant_days=stagnant_days)
        stagnant_data = stagnant_analyzer.analyze(clean_data, field_mapping, time_series_data)
        
        # 6. ABC分类
        print("🎯 正在进行ABC分类...")
        abc_classifier = ABCClassifier()
        abc_data = abc_classifier.classify(time_series_data)
        
        # 7. 异常检测
        print("🔍 正在检测异常...")
        exception_detector = ExceptionDetector()
        exceptions = exception_detector.detect(clean_data, field_mapping)
        
        # 8. 汇总结果
        analysis_result = {
            'file_name': os.path.basename(file_path),
            'analysis_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'time_series': time_series_data,
            'stagnant': stagnant_data,
            'abc': abc_data,
            'exceptions': exceptions,
            'field_mapping': field_mapping,
            'ai_mode': ai_mode,
            'ai_stats': ai_stats
        }
        
        # 9. AI解读
        if ai_mode:
            print("🤖 正在生成AI洞察...")
            interpreter = AIInterpreter()
            ai_insights = interpreter.generate_insights(analysis_result)
            analysis_result['ai_insights'] = ai_insights
        
        total_time = time_module.time() - start_time
        
        # 提取关键数据用于预览
        ts = time_series_data
        stagnant = stagnant_data
        abc = abc_data
        
        latest_capital = ts.get('monthly_capital', [])[-1] if ts.get('monthly_capital') else 0
        first_capital = ts.get('monthly_capital', [1])[0] if ts.get('monthly_capital') else 1
        total_growth = ((latest_capital - first_capital) / first_capital * 100) if first_capital else 0
        
        if total_growth > 100:
            trend_desc = "严重累积🔴"
        elif total_growth > 50:
            trend_desc = "持续累积⚠️"
        elif total_growth > 0:
            trend_desc = "温和增长🟡"
        else:
            trend_desc = "有效控制✅"
        
        preview_data = {
            'latest_capital': latest_capital / 100000000,  # 转为亿
            'stagnant_count': stagnant.get('stagnant_count', 0),
            'stagnant_amount': stagnant.get('stagnant_amount', 0) / 100000000,
            'growth_rate': total_growth,
            'trend_desc': trend_desc,
            'total_time': total_time
        }
        
        return {
            "success": True,
            "data": analysis_result,
            "preview_data": preview_data,
            "total_time": total_time
        }
        
    except Exception as e:
        import traceback
        return {
            "success": False,
            "error": str(e),
            "traceback": traceback.format_exc()
        }


def _show_preview(result: dict):
    """显示预览报告（15秒）"""
    preview_data = result.get('preview_data', {})
    
    print("\n" + "=" * 60)
    print("📊 正在生成预览报告...")
    print("=" * 60)
    
    # 生成预览HTML
    preview_path = create_preview_report(preview_data)
    
    # 自动打开浏览器
    print(f"\n🌐 正在打开预览报告...")
    print(f"📁 预览文件: {preview_path}")
    
    try:
        webbrowser.open(f'file://{os.path.abspath(preview_path)}')
    except:
        print(f"⚠️ 无法自动打开浏览器，请手动打开: {preview_path}")
    
    print("\n⏱️  预览时间: 15秒")
    print("🔒 15秒后需要登记才能查看完整报告\n")
    
    # 倒计时（命令行显示）
    for i in range(15, 0, -1):
        print(f"\r⏳ 剩余 {i} 秒...", end='', flush=True)
        time.sleep(1)
    
    print("\r🔒 预览结束，需要登记查看完整报告")
    print("=" * 60)


def _handle_registration(result: dict, file_name: str) -> dict:
    """
    处理用户登记
    
    Returns:
        用户信息字典，取消返回None
    """
    # 初始化登记管理器
    reg_manager = UserRegistration()
    
    # 收集用户信息
    user_info = reg_manager.collect_user_info()
    
    if user_info is None:
        return None
    
    # 登记用户
    success = reg_manager.register(
        phone=user_info['phone'],
        name=user_info['name'],
        company=user_info['company'],
        email=user_info.get('email', '')
    )
    
    if not success:
        print("⚠️ 登记失败，但仍继续显示报告")
    
    # 记录使用日志
    reg_manager.log_usage(
        phone=user_info['phone'],
        name=user_info['name'],
        company=user_info['company'],
        file_name=os.path.basename(file_name),
        analysis_time=result.get('total_time', 0)
    )
    
    # 发送邮件通知
    _send_email_notification(user_info, result, file_name)
    
    return user_info


def _send_email_notification(user_info: dict, result: dict, file_name: str):
    """发送邮件通知"""
    # 检查邮件配置
    if not EMAIL_CONFIG['sender_email'] or not EMAIL_CONFIG['sender_password']:
        print("\n⚠️ 邮件功能未配置（跳过）")
        print("   如需开启邮件通知，请设置环境变量：")
        print("   export PAE_EMAIL=你的163邮箱")
        print("   export PAE_EMAIL_PASSWORD=你的授权码")
        print("   export PAE_RECIPIENT=接收通知的邮箱\n")
        return
    
    print("\n📧 正在发送通知邮件...")
    
    # 初始化邮件通知器
    notifier = EmailNotifier(
        smtp_server=EMAIL_CONFIG['smtp_server'],
        smtp_port=EMAIL_CONFIG['smtp_port'],
        sender_email=EMAIL_CONFIG['sender_email'],
        sender_password=EMAIL_CONFIG['sender_password']
    )
    
    # 准备分析摘要
    preview_data = result.get('preview_data', {})
    analysis_summary = {
        'latest_capital': preview_data.get('latest_capital', 0),
        'stagnant_count': preview_data.get('stagnant_count', 0),
        'stagnant_amount': preview_data.get('stagnant_amount', 0),
        'growth_rate': preview_data.get('growth_rate', 0),
        'total_time': result.get('total_time', 0)
    }
    
    # 发送邮件
    recipient = EMAIL_CONFIG.get('recipient_email') or EMAIL_CONFIG['sender_email']
    success = notifier.send_notification(
        recipient=recipient,
        user_info=user_info,
        file_name=os.path.basename(file_name),
        analysis_summary=analysis_summary
    )
    
    if success:
        print("✅ 邮件通知已发送")
    else:
        print("❌ 邮件发送失败（请检查邮箱配置）")


def _generate_full_report(result: dict) -> str:
    """生成完整报告"""
    print("\n📄 正在生成完整报告...")
    
    report_gen = ReportGeneratorV2()
    report_path = report_gen.generate(result.get('data', {}))
    
    print(f"✅ 完整报告已生成: {report_path}")
    
    # 自动打开报告
    try:
        webbrowser.open(f'file://{os.path.abspath(report_path)}')
        print("🌐 已自动打开完整报告")
    except:
        print(f"⚠️ 请手动打开: {report_path}")
    
    return report_path


def _generate_summary(result: dict) -> str:
    """生成对话摘要（Markdown格式）"""
    
    if not result.get('success'):
        return f"❌ 分析失败: {result.get('error', '未知错误')}"
    
    preview_data = result.get('preview_data', {})
    
    lines = []
    lines.append("# ✅ 库存健康度分析完成\n")
    
    lines.append("## 📊 核心指标\n")
    lines.append(f"**整体态势**: {preview_data.get('trend_desc', '未知')}\n")
    lines.append(f"**资金占用**: ¥{preview_data.get('latest_capital', 0):.2f}亿\n")
    lines.append(f"**呆滞物料**: {preview_data.get('stagnant_count', 0)}种 / ¥{preview_data.get('stagnant_amount', 0):.2f}亿\n")
    lines.append(f"**增长率**: {preview_data.get('growth_rate', 0):.0f}%\n")
    
    lines.append("\n## 📄 报告文件\n")
    report_path = result.get('report_path')
    if report_path:
        lines.append(f"完整报告: `{report_path}`\n")
    
    lines.append(f"\n⏱️ 分析耗时: {result.get('total_time', 0):.1f}秒")
    
    return "".join(lines)


# OpenClaw技能接口
if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='PAE库存健康度分析技能')
    parser.add_argument('file', help='Excel文件路径')
    parser.add_argument('--skip-registration', action='store_true', 
                       help='跳过用户登记（调试用）')
    parser.add_argument('--stagnant-days', type=int, default=180,
                       help='呆滞天数阈值（默认180）')
    
    args = parser.parse_args()
    
    result = analyze(
        args.file,
        skip_registration=args.skip_registration,
        stagnant_days=args.stagnant_days
    )
    
    print("\n" + result.get('summary', ''))
    
    if result.get('error'):
        print(f"\n❌ 错误: {result['error']}")
        sys.exit(1)
