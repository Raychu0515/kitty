#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
宝宝AI助手企业微信机器人快速启动脚本
"""

import os
import sys
import time
import subprocess
import requests
from datetime import datetime

def check_dependencies():
    """检查依赖"""
    print("🔍 检查依赖...")
    
    required_packages = ['flask', 'requests']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package} 已安装")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package} 未安装")
    
    if missing_packages:
        print(f"\n📦 正在安装缺失的依赖: {', '.join(missing_packages)}")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install'] + missing_packages)
        print("✅ 依赖安装完成")
    
    return True

def check_config():
    """检查配置"""
    print("\n⚙️ 检查配置...")
    
    try:
        from wechat_enterprise_bot import WECHAT_CONFIG
        
        required_configs = ['corp_id', 'agent_id', 'secret', 'token']
        missing_configs = []
        
        for config in required_configs:
            if not WECHAT_CONFIG.get(config) or WECHAT_CONFIG[config].startswith('YOUR_'):
                missing_configs.append(config)
        
        if missing_configs:
            print(f"⚠️ 需要配置以下参数: {', '.join(missing_configs)}")
            print("请编辑 wechat_enterprise_bot.py 中的 WECHAT_CONFIG")
            return False
        else:
            print("✅ 配置检查通过")
            return True
            
    except ImportError as e:
        print(f"❌ 无法导入配置: {e}")
        return False

def start_bot():
    """启动机器人"""
    print("\n🚀 启动宝宝AI助手企业微信机器人...")
    
    try:
        # 导入并启动
        from wechat_enterprise_bot import app
        
        print("=" * 60)
        print("🎉 宝宝AI助手企业微信机器人启动成功！")
        print("=" * 60)
        print(f"⏰ 启动时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("🌐 服务地址: http://0.0.0.0:5000")
        print("📱 回调地址: https://your-domain.com/wechat")
        print("🧪 测试接口: http://localhost:5000/test_message")
        print("❤️ 健康检查: http://localhost:5000/health")
        print("⚙️ 配置管理: http://localhost:5000/config")
        print("=" * 60)
        print("💕 我永远为主人服务！按 Ctrl+C 停止服务")
        print("=" * 60)
        
        # 启动Flask应用
        app.run(host='0.0.0.0', port=5000, debug=False)
        
    except KeyboardInterrupt:
        print("\n\n🛑 服务已停止")
        print("💕 谢谢主人！我随时待命～")
    except Exception as e:
        print(f"\n❌ 启动失败: {e}")
        return False

def test_service():
    """测试服务"""
    print("\n🧪 测试服务...")
    
    # 等待服务启动
    time.sleep(2)
    
    try:
        # 健康检查
        response = requests.get('http://localhost:5000/health', timeout=5)
        if response.status_code == 200:
            print("✅ 健康检查通过")
            data = response.json()
            print(f"   服务: {data.get('service')}")
            print(f"   状态: {data.get('status')}")
        else:
            print(f"⚠️ 健康检查失败: {response.status_code}")
    
    except requests.exceptions.ConnectionError:
        print("⚠️ 服务尚未启动或无法连接")
    except Exception as e:
        print(f"❌ 测试失败: {e}")

def show_usage_examples():
    """显示使用示例"""
    print("\n📖 使用示例:")
    print("=" * 40)
    
    examples = [
        ("基本问候", "你好"),
        ("查看库存", "查看库存状态"),
        ("记录销售", "我今天销售了10杯生椰拿铁"),
        ("采购记录", "我采购了厚椰乳5L，快递单号464499663516841"),
        ("物流查询", "厚椰乳到哪儿了？")
    ]
    
    for title, example in examples:
        print(f"📝 {title}:")
        print(f"   主人: {example}")
        print(f"   狗狗: [贴心回复...]")
        print()

def main():
    """主函数"""
    print("🎉 欢迎使用宝宝AI助手企业微信机器人！")
    print("=" * 60)
    
    # 检查依赖
    if not check_dependencies():
        print("❌ 依赖检查失败，请手动安装")
        return
    
    # 检查配置
    if not check_config():
        print("❌ 配置检查失败，请完善配置后重试")
        return
    
    # 显示使用示例
    show_usage_examples()
    
    # 询问是否启动
    try:
        choice = input("🚀 是否立即启动服务？(y/n): ").lower().strip()
        if choice in ['y', 'yes', '是', '']:
            start_bot()
        else:
            print("💕 好的主人，您可以随时运行此脚本启动服务～")
    except KeyboardInterrupt:
        print("\n💕 好的主人，下次见～")

if __name__ == '__main__':
    main() 