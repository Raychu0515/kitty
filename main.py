#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
微信库存AI助手 - 主应用程序
支持微信对话式库存管理、自动物流追踪、智能预警提醒
"""

import os
import sys
import signal
import time
from dotenv import load_dotenv

# 导入自定义模块
from wechat_bot import app, WeChatInventoryBot
from scheduler import InventoryScheduler
from database import init_sample_data

def signal_handler(sig, frame):
    """处理系统信号，优雅关闭"""
    print('\n🔄 正在关闭微信库存AI助手...')
    
    # 停止定时任务调度器
    if 'scheduler' in globals() and scheduler:
        scheduler.stop()
    
    print('👋 微信库存AI助手已安全关闭')
    sys.exit(0)

def check_environment():
    """检查运行环境和配置"""
    print("🔍 检查运行环境...")
    
    # 检查Python版本
    if sys.version_info < (3, 7):
        print("❌ 需要Python 3.7或更高版本")
        return False
    
    # 检查必要的环境变量
    required_vars = []
    optional_vars = ['WECHAT_CORP_ID', 'WECHAT_CORP_SECRET', 'WECHAT_AGENT_ID']
    
    missing_required = [var for var in required_vars if not os.getenv(var)]
    missing_optional = [var for var in optional_vars if not os.getenv(var)]
    
    if missing_required:
        print(f"❌ 缺少必需的环境变量: {', '.join(missing_required)}")
        return False
    
    if missing_optional:
        print(f"⚠️ 未配置微信企业号，将使用测试模式: {', '.join(missing_optional)}")
    
    print("✅ 环境检查通过")
    return True

def init_application():
    """初始化应用程序"""
    print("🚀 初始化微信库存AI助手...")
    
    # 加载环境变量
    load_dotenv()
    
    # 检查环境
    if not check_environment():
        print("❌ 环境检查失败，程序退出")
        sys.exit(1)
    
    # 初始化示例数据（首次运行）
    try:
        init_sample_data()
        print("✅ 数据库初始化完成")
    except Exception as e:
        print(f"⚠️ 数据库初始化跳过: {e}")
    
    # 创建微信机器人实例
    global bot
    bot = WeChatInventoryBot()
    
    # 创建定时任务调度器
    global scheduler
    scheduler = InventoryScheduler()
    
    print("✅ 应用程序初始化完成")

def start_scheduler():
    """启动定时任务调度器"""
    print("⏰ 设置定时任务...")
    scheduler.setup_schedules()
    
    print("✅ 定时任务设置完成，将在后台运行")
    print("💡 如需单独运行调度器，请执行: python scheduler.py")

def print_startup_info():
    """打印启动信息"""
    port = int(os.getenv('FLASK_PORT', 5000))
    debug = os.getenv('DEBUG_MODE', 'True').lower() == 'true'
    
    print("\n" + "="*60)
    print("🤖 微信库存AI助手已启动")
    print("="*60)
    print(f"🌐 服务地址: http://localhost:{port}")
    print(f"📱 微信回调: http://your-domain.com/wechat")
    print(f"🧪 测试接口: http://localhost:{port}/api/test")
    print(f"📊 库存API: http://localhost:{port}/api/inventory")
    print(f"🚚 物流API: http://localhost:{port}/api/logistics")
    print(f"🔧 调试模式: {'开启' if debug else '关闭'}")
    print("="*60)
    print("\n✨ 功能特性:")
    print("  📝 自然语言理解销售和采购指令")
    print("  📦 自动计算BOM配件消耗")
    print("  🚚 物流追踪和自动入库")
    print("  ⚠️ 库存预警提醒")
    print("  💬 微信企业号集成")
    print("  ⏰ 定时任务自动化")
    print("\n💡 使用示例:")
    print('  "今天卖了5个手机壳"')
    print('  "买了100个螺丝，顺丰SF123456"')
    print('  "螺丝还有多少？"')
    print('  "查看库存情况"')
    print("\n按 Ctrl+C 安全关闭程序")
    print("="*60)

def run_flask_app():
    """运行Flask应用"""
    port = int(os.getenv('FLASK_PORT', 5000))
    debug = os.getenv('DEBUG_MODE', 'True').lower() == 'true'
    
    try:
        app.run(
            host='0.0.0.0', 
            port=port, 
            debug=debug,
            use_reloader=False  # 避免重启时重复初始化
        )
    except KeyboardInterrupt:
        print("\n🔄 接收到关闭信号...")
    except Exception as e:
        print(f"❌ Flask应用运行错误: {e}")
    finally:
        # 确保调度器被停止
        if 'scheduler' in globals() and scheduler:
            scheduler.stop()

def main():
    """主函数"""
    # 注册信号处理器
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # 初始化应用程序
    init_application()
    
    # 启动定时任务调度器
    start_scheduler()
    
    # 打印启动信息
    print_startup_info()
    
    # 运行Flask应用（阻塞）
    run_flask_app()

if __name__ == '__main__':
    main() 