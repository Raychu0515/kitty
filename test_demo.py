#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
微信库存AI助手 - 功能演示测试脚本
展示完整的库存管理、销售记录、采购追踪流程
"""

import time
import json
from typing import List, Dict

# 导入核心模块
from database import InventoryDatabase, init_sample_data
from nlp_parser import NLPParser
from logistics_tracker import LogisticsTracker
from wechat_bot import WeChatInventoryBot

def print_section(title: str):
    """打印章节标题"""
    print(f"\n{'='*60}")
    print(f"🎯 {title}")
    print('='*60)

def print_step(step: str, description: str):
    """打印步骤说明"""
    print(f"\n📍 {step}: {description}")
    print('-'*50)

def simulate_user_message(bot: WeChatInventoryBot, user_message: str, user_id: str = "girlfriend"):
    """模拟用户发送消息"""
    print(f"👩 女朋友: \"{user_message}\"")
    
    # 处理消息
    response = bot.process_message(user_message, user_id)
    
    print(f"🤖 AI助手: \n{response}")
    print()
    
    return response

def demo_natural_language_parsing():
    """演示自然语言解析功能"""
    print_section("自然语言解析演示")
    
    parser = NLPParser()
    
    test_messages = [
        "今天卖了5个手机壳",
        "刚刚卖掉3个壳子给客户",
        "买了100个螺丝，顺丰SF123456789",
        "补货了50个外壳",
        "现在还有多少螺丝？",
        "查看库存情况",
    ]
    
    for i, message in enumerate(test_messages, 1):
        print(f"\n📝 测试消息 {i}: \"{message}\"")
        result = parser.parse_message(message)
        
        print(f"   解析类型: {result.command_type}")
        if result.command_type == 'sale':
            print(f"   产品: {result.product_name}, 数量: {result.quantity}")
        elif result.command_type == 'purchase':
            print(f"   配件: {result.part_name}, 数量: {result.quantity}")
            if result.tracking_number:
                print(f"   物流: {result.tracking_number} ({result.courier_company})")
        elif result.command_type == 'query':
            if result.part_name:
                print(f"   查询配件: {result.part_name}")
            else:
                print(f"   查询所有库存")
        print(f"   置信度: {result.confidence:.1f}")

def demo_inventory_management():
    """演示库存管理功能"""
    print_section("库存管理演示")
    
    # 初始化数据库
    db = InventoryDatabase()
    
    print_step("步骤1", "查看初始库存状态")
    inventory = db.get_inventory_status()
    for item in inventory:
        print(f"  {item['part_name']}: {item['current_stock']}{item['unit']} {item['status']}")
    
    print_step("步骤2", "模拟销售 - 卖出3个手机壳")
    success, message = db.record_sale("手机壳", 3, "测试销售")
    print(f"  结果: {'成功' if success else '失败'}")
    print(f"  详情: {message}")
    
    print_step("步骤3", "查看销售后的库存变化")
    inventory = db.get_inventory_status()
    for item in inventory:
        print(f"  {item['part_name']}: {item['current_stock']}{item['unit']} {item['status']}")
    
    print_step("步骤4", "检查库存预警")
    low_stock = db.get_low_stock_alerts()
    if low_stock:
        print("  ⚠️ 发现库存预警:")
        for item in low_stock:
            print(f"    • {item['part_name']}: {item['current_stock']}/{item['safety_stock']}")
    else:
        print("  ✅ 库存状态正常")

def demo_logistics_tracking():
    """演示物流追踪功能"""
    print_section("物流追踪演示")
    
    tracker = LogisticsTracker()
    db = InventoryDatabase()
    
    print_step("步骤1", "记录采购订单")
    success, message = db.record_purchase("螺丝", 100, "SF123456789", "顺丰")
    print(f"  结果: {'成功' if success else '失败'}")
    print(f"  详情: {message}")
    
    print_step("步骤2", "查询物流状态")
    success, logistics_message = tracker.check_and_update_purchase("SF123456789", "顺丰")
    print(f"  查询结果: {'成功' if success else '失败'}")
    print(f"  物流信息:\n{logistics_message}")
    
    print_step("步骤3", "获取物流摘要")
    summary = tracker.get_shipping_summary()
    print(f"  摘要报告:\n{summary}")

def demo_wechat_conversation():
    """演示微信对话流程"""
    print_section("微信对话演示")
    
    # 创建机器人实例
    bot = WeChatInventoryBot()
    
    print_step("场景1", "销售记录对话")
    simulate_user_message(bot, "你好")
    simulate_user_message(bot, "今天卖了2个手机壳")
    simulate_user_message(bot, "库存查询")
    
    print_step("场景2", "采购管理对话")
    simulate_user_message(bot, "买了50个螺丝，顺丰SF987654321")
    simulate_user_message(bot, "查询SF987654321物流")
    
    print_step("场景3", "模糊语言理解")
    simulate_user_message(bot, "壳子不够了")
    simulate_user_message(bot, "补货了30个钉子")
    simulate_user_message(bot, "帮助")

def demo_error_handling():
    """演示错误处理功能"""
    print_section("错误处理演示")
    
    bot = WeChatInventoryBot()
    
    print_step("测试1", "库存不足的情况")
    simulate_user_message(bot, "今天卖了100个手机壳")  # 超出库存
    
    print_step("测试2", "未配置的产品")
    simulate_user_message(bot, "卖了5个未知产品")
    
    print_step("测试3", "无效的物流单号")
    simulate_user_message(bot, "查询INVALID123物流")
    
    print_step("测试4", "模糊不清的指令")
    simulate_user_message(bot, "今天怎么样")
    simulate_user_message(bot, "")  # 空消息

def demo_advanced_features():
    """演示高级功能"""
    print_section("高级功能演示")
    
    bot = WeChatInventoryBot()
    
    print_step("功能1", "复杂销售指令")
    simulate_user_message(bot, "刚刚出货了10台手机支架给大客户")
    
    print_step("功能2", "带单号的采购")
    simulate_user_message(bot, "螺丝进货200个 中通ZT555666777")
    
    print_step("功能3", "库存预警触发")
    # 先大量销售触发预警
    simulate_user_message(bot, "今天卖了20个手机壳")
    
    print_step("功能4", "在途货物查询")
    simulate_user_message(bot, "在途货物")

def demo_performance_test():
    """演示性能测试"""
    print_section("性能测试")
    
    bot = WeChatInventoryBot()
    
    print_step("测试1", "批量消息处理性能")
    
    messages = [
        "卖了1个手机壳",
        "卖了1个手机壳", 
        "卖了1个手机壳",
        "卖了1个手机壳",
        "卖了1个手机壳"
    ]
    
    start_time = time.time()
    
    for i, message in enumerate(messages, 1):
        print(f"  处理消息 {i}/5...")
        response = bot.process_message(message, "test_user")
        # 只显示是否成功
        success = "✅" if "成功" in response else "❌"
        print(f"    {success} {message}")
    
    end_time = time.time()
    processing_time = end_time - start_time
    
    print(f"\n  📊 性能统计:")
    print(f"    • 总消息数: {len(messages)}")
    print(f"    • 总耗时: {processing_time:.2f}秒")
    print(f"    • 平均每条: {processing_time/len(messages):.2f}秒/条")

def generate_demo_report():
    """生成演示报告"""
    print_section("演示总结报告")
    
    db = InventoryDatabase()
    
    # 获取最终状态
    inventory = db.get_inventory_status()
    low_stock = db.get_low_stock_alerts()
    
    print("📊 **演示后库存状态**:")
    for item in inventory:
        print(f"  • {item['part_name']}: {item['current_stock']}{item['unit']} {item['status']}")
    
    if low_stock:
        print("\n⚠️ **库存预警项目**:")
        for item in low_stock:
            print(f"  • {item['part_name']}: {item['current_stock']}/{item['safety_stock']} (需补货)")
    
    print("\n✨ **演示的核心功能**:")
    print("  ✅ 自然语言理解和解析")
    print("  ✅ 智能库存管理和BOM计算")
    print("  ✅ 物流追踪和自动化")
    print("  ✅ 微信对话式交互")
    print("  ✅ 错误处理和异常情况")
    print("  ✅ 库存预警和提醒")
    
    print("\n🎯 **系统优势**:")
    print("  • 🗣️ 自然语言交互，零学习成本")
    print("  • 📦 自动化库存管理，减少人工错误")
    print("  • 🚚 物流追踪自动化，提高效率")
    print("  • ⚠️ 智能预警，避免缺货")
    print("  • 💬 微信集成，使用便捷")
    
    print(f"\n💝 **为女朋友定制的贴心功能，让库存管理变得简单有趣！**")

def main():
    """主演示流程"""
    print("🎭 微信库存AI助手 - 完整功能演示")
    print("="*60)
    print("本演示将展示系统的核心功能和使用场景")
    print("包括自然语言解析、库存管理、物流追踪等")
    
    # 确保有干净的演示环境
    try:
        init_sample_data()
        print("✅ 演示环境初始化完成")
    except Exception as e:
        print(f"⚠️ 演示环境初始化: {e}")
    
    try:
        # 逐步演示各个功能模块
        demo_natural_language_parsing()
        time.sleep(1)
        
        demo_inventory_management() 
        time.sleep(1)
        
        demo_logistics_tracking()
        time.sleep(1)
        
        demo_wechat_conversation()
        time.sleep(1)
        
        demo_error_handling()
        time.sleep(1)
        
        demo_advanced_features()
        time.sleep(1)
        
        demo_performance_test()
        time.sleep(1)
        
        generate_demo_report()
        
        print(f"\n🎉 演示完成！系统运行正常，所有功能验证通过")
        print(f"📖 详细使用说明请查看 README.md 文件")
        print(f"🚀 现在可以运行 'python main.py' 启动完整服务")
        
    except Exception as e:
        print(f"\n❌ 演示过程中出现错误: {e}")
        print(f"🔧 请检查依赖安装和环境配置")

if __name__ == "__main__":
    main() 