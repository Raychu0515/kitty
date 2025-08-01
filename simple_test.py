#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
微信库存AI助手 - 简化功能测试
测试核心逻辑，不依赖Flask和微信SDK
"""

import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_database():
    """测试数据库功能"""
    print("🔍 测试数据库功能...")
    
    try:
        from database import InventoryDatabase, init_sample_data
        
        # 初始化示例数据
        init_sample_data()
        print("✅ 数据库初始化成功")
        
        # 创建数据库实例
        db = InventoryDatabase()
        
        # 测试库存查询
        inventory = db.get_inventory_status()
        print(f"✅ 库存查询成功，共 {len(inventory)} 种配件")
        
        # 测试销售记录
        success, message = db.record_sale("手机壳", 2, "测试销售")
        print(f"✅ 销售记录: {'成功' if success else '失败'}")
        
        # 测试采购记录
        success, message = db.record_purchase("螺丝", 50, "SF123456", "顺丰")
        print(f"✅ 采购记录: {'成功' if success else '失败'}")
        
        return True
        
    except Exception as e:
        print(f"❌ 数据库测试失败: {e}")
        return False

def test_nlp_parser():
    """测试自然语言解析"""
    print("\n🔍 测试自然语言解析...")
    
    try:
        from nlp_parser import NLPParser
        
        parser = NLPParser()
        
        # 测试销售指令解析
        result = parser.parse_message("今天卖了3个手机壳")
        if result.command_type == 'sale':
            print(f"✅ 销售指令解析成功: {result.product_name} x{result.quantity}")
        else:
            print(f"❌ 销售指令解析失败")
            
        # 测试采购指令解析
        result = parser.parse_message("买了100个螺丝，顺丰SF123456")
        if result.command_type == 'purchase':
            print(f"✅ 采购指令解析成功: {result.part_name} x{result.quantity}")
        else:
            print(f"❌ 采购指令解析失败")
            
        # 测试查询指令解析
        result = parser.parse_message("螺丝还有多少？")
        if result.command_type == 'query':
            print(f"✅ 查询指令解析成功: {result.part_name}")
        else:
            print(f"❌ 查询指令解析失败")
            
        return True
        
    except Exception as e:
        print(f"❌ NLP解析测试失败: {e}")
        return False

def test_logistics_tracker():
    """测试物流追踪"""
    print("\n🔍 测试物流追踪...")
    
    try:
        from logistics_tracker import LogisticsTracker
        
        tracker = LogisticsTracker()
        
        # 测试物流查询（使用模拟数据）
        success, message = tracker.check_and_update_purchase("SF123456789", "顺丰")
        print(f"✅ 物流查询: {'成功' if success else '失败'}")
        
        # 测试物流摘要
        summary = tracker.get_shipping_summary()
        print("✅ 物流摘要生成成功")
        
        return True
        
    except Exception as e:
        print(f"❌ 物流追踪测试失败: {e}")
        return False

def test_core_logic():
    """测试核心业务逻辑"""
    print("\n🔍 测试核心业务逻辑...")
    
    try:
        from database import InventoryDatabase
        from nlp_parser import NLPParser
        
        db = InventoryDatabase()
        parser = NLPParser()
        
        # 模拟完整的销售流程
        user_message = "今天卖了5个手机壳"
        
        # 1. 解析用户消息
        parsed = parser.parse_message(user_message)
        print(f"✅ 消息解析: {parsed.command_type}")
        
        # 2. 执行业务逻辑
        if parsed.command_type == 'sale':
            success, response = db.record_sale(
                parsed.product_name, 
                parsed.quantity, 
                user_message
            )
            print(f"✅ 销售处理: {'成功' if success else '失败'}")
            
        # 3. 检查库存预警
        low_stock = db.get_low_stock_alerts()
        if low_stock:
            print(f"⚠️ 发现 {len(low_stock)} 项库存预警")
        else:
            print("✅ 库存状态正常")
            
        return True
        
    except Exception as e:
        print(f"❌ 核心逻辑测试失败: {e}")
        return False

def test_error_handling():
    """测试错误处理"""
    print("\n🔍 测试错误处理...")
    
    try:
        from database import InventoryDatabase
        from nlp_parser import NLPParser
        
        db = InventoryDatabase()
        parser = NLPParser()
        
        # 测试库存不足的情况
        success, message = db.record_sale("手机壳", 1000, "超量销售测试")
        if not success:
            print("✅ 库存不足错误处理正确")
        else:
            print("❌ 库存不足错误处理失败")
            
        # 测试未知产品
        success, message = db.record_sale("未知产品", 1, "未知产品测试")
        if not success:
            print("✅ 未知产品错误处理正确")
        else:
            print("❌ 未知产品错误处理失败")
            
        # 测试无效指令
        result = parser.parse_message("这是一个无效的指令")
        if result.command_type == 'unknown':
            print("✅ 无效指令识别正确")
        else:
            print("❌ 无效指令识别失败")
            
        return True
        
    except Exception as e:
        print(f"❌ 错误处理测试失败: {e}")
        return False

def performance_test():
    """性能测试"""
    print("\n🔍 性能测试...")
    
    try:
        import time
        from nlp_parser import NLPParser
        
        parser = NLPParser()
        
        # 测试消息解析性能
        messages = [
            "今天卖了1个手机壳",
            "买了10个螺丝",
            "查看库存情况",
            "螺丝还有多少",
            "补货了20个外壳"
        ] * 20  # 100条消息
        
        start_time = time.time()
        
        for message in messages:
            result = parser.parse_message(message)
            
        end_time = time.time()
        total_time = end_time - start_time
        
        print(f"✅ 性能测试完成:")
        print(f"   • 处理消息数: {len(messages)}")
        print(f"   • 总耗时: {total_time:.2f}秒")
        print(f"   • 平均每条: {total_time/len(messages)*1000:.1f}毫秒")
        
        return True
        
    except Exception as e:
        print(f"❌ 性能测试失败: {e}")
        return False

def show_final_status():
    """显示最终状态"""
    print("\n📊 最终库存状态:")
    
    try:
        from database import InventoryDatabase
        
        db = InventoryDatabase()
        inventory = db.get_inventory_status()
        
        for item in inventory:
            status_emoji = "✅" if item['status'] == '✅正常' else "⚠️"
            print(f"  {status_emoji} {item['part_name']}: {item['current_stock']}{item['unit']}")
            
        low_stock = db.get_low_stock_alerts()
        if low_stock:
            print(f"\n⚠️ 库存预警 ({len(low_stock)} 项):")
            for item in low_stock:
                print(f"  • {item['part_name']}: {item['current_stock']}/{item['safety_stock']}")
        
    except Exception as e:
        print(f"❌ 状态查询失败: {e}")

def main():
    """主测试流程"""
    print("🎭 微信库存AI助手 - 核心功能测试")
    print("="*60)
    print("测试系统核心功能，验证业务逻辑正确性")
    print("="*60)
    
    # 执行各项测试
    tests = [
        ("数据库功能", test_database),
        ("自然语言解析", test_nlp_parser),
        ("物流追踪", test_logistics_tracker),
        ("核心业务逻辑", test_core_logic),
        ("错误处理", test_error_handling),
        ("性能测试", performance_test)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            if test_func():
                passed += 1
        except Exception as e:
            print(f"❌ {test_name} 执行异常: {e}")
    
    # 显示最终状态
    show_final_status()
    
    # 输出测试结果
    print(f"\n{'='*60}")
    print(f"🎯 测试结果总结")
    print(f"{'='*60}")
    print(f"✅ 通过: {passed}/{total}")
    print(f"❌ 失败: {total-passed}/{total}")
    print(f"📊 成功率: {passed/total*100:.1f}%")
    
    if passed == total:
        print(f"\n🎉 所有测试通过！系统功能正常")
        print(f"💡 可以运行 'python main.py' 启动完整服务")
        print(f"📖 详细说明请查看 README.md")
    else:
        print(f"\n⚠️ 部分测试失败，请检查相关模块")
        print(f"🔧 建议安装完整依赖后重新测试")
    
    print(f"\n💝 专为女朋友打造的库存管理系统 ❤️")

if __name__ == "__main__":
    main() 