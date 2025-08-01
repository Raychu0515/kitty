#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI库存聊天助手 - 完整测试脚本
演示所有功能的使用方法
"""

import requests
import json
import time
from datetime import datetime

class InventoryTestClient:
    """库存AI助手测试客户端"""
    
    def __init__(self, base_url="http://localhost:5000"):
        self.base_url = base_url
        self.user_id = "test_user"
    
    def send_message(self, message: str) -> dict:
        """发送消息给AI助手"""
        url = f"{self.base_url}/api/test"
        payload = {
            "user_id": self.user_id,
            "message": message
        }
        
        try:
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"❌ 请求失败: {e}")
            return {"success": False, "error": str(e)}
    
    def get_inventory(self) -> dict:
        """获取库存状态"""
        url = f"{self.base_url}/api/inventory"
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"❌ 获取库存失败: {e}")
            return {"success": False, "error": str(e)}
    
    def print_response(self, message: str, response: dict):
        """打印AI回复"""
        print(f"\n👤 用户: {message}")
        if response.get("success"):
            bot_response = response.get("bot_response", "")
            print(f"🤖 AI助手: {bot_response}")
        else:
            print(f"❌ 错误: {response.get('error', '未知错误')}")
        print("-" * 50)

def main():
    """主测试流程"""
    print("🚀 启动AI库存聊天助手完整测试")
    print("=" * 60)
    
    client = InventoryTestClient()
    
    # 1. 问候和帮助
    print("\n📖 1. 基础交互测试")
    test_messages = [
        "你好",
        "帮助",
        "怎么用"
    ]
    
    for message in test_messages:
        response = client.send_message(message)
        client.print_response(message, response)
        time.sleep(1)
    
    # 2. 查看初始库存
    print("\n📦 2. 查看初始库存状态")
    response = client.send_message("查看库存情况")
    client.print_response("查看库存情况", response)
    
    # 3. 测试采购功能
    print("\n🛒 3. 测试采购功能")
    purchase_messages = [
        "买了50个外壳，顺丰SF123456789",
        "采购了100个螺丝，圆通YT987654321",
        "补货30个包装盒",
        "进货20张贴膜，京东JD555666777"
    ]
    
    for message in purchase_messages:
        response = client.send_message(message)
        client.print_response(message, response)
        time.sleep(1)
    
    # 4. 测试销售功能（多规格商品）
    print("\n💰 4. 测试销售功能")
    sales_messages = [
        "今天卖了3个黑色手机壳",
        "刚刚出货2个标准版手机支架", 
        "销售1个基础套装手机套装",
        "卖了5个透明手机壳",
        "出货3个升级版手机支架"
    ]
    
    for message in sales_messages:
        response = client.send_message(message)
        client.print_response(message, response)
        time.sleep(1)
    
    # 5. 查看销售后库存
    print("\n📊 5. 查看销售后库存状态")
    response = client.send_message("查看库存情况")
    client.print_response("查看库存情况", response)
    
    # 6. 查询特定配件
    print("\n🔍 6. 查询特定配件库存")
    query_messages = [
        "螺丝还有多少？",
        "外壳库存情况",
        "贴膜剩余多少张"
    ]
    
    for message in query_messages:
        response = client.send_message(message)
        client.print_response(message, response)
        time.sleep(1)
    
    # 7. 物流追踪测试
    print("\n🚚 7. 物流追踪测试")
    logistics_messages = [
        "查询SF123456789物流",
        "YT987654321快递状态",
        "在途货物情况"
    ]
    
    for message in logistics_messages:
        response = client.send_message(message)
        client.print_response(message, response)
        time.sleep(1)
    
    # 8. 获取详细库存报表
    print("\n📋 8. 详细库存报表")
    inventory_data = client.get_inventory()
    if inventory_data.get("success"):
        print("当前库存详情:")
        for item in inventory_data.get("inventory", []):
            status = item["status"]
            print(f"  {status} {item['part_name']}: {item['current_stock']}{item['unit']} (安全库存: {item['safety_stock']})")
        
        low_stock = inventory_data.get("low_stock_alerts", [])
        if low_stock:
            print("\n⚠️ 低库存预警:")
            for item in low_stock:
                print(f"  🔴 {item['part_name']}: {item['current_stock']}/{item['safety_stock']} {item['unit']}")
        else:
            print("\n✅ 所有配件库存充足")
    
    # 9. 测试错误情况
    print("\n❌ 9. 错误情况测试")
    error_messages = [
        "卖了100个不存在的产品",
        "买了abc个螺丝",
        "查询不存在配件"
    ]
    
    for message in error_messages:
        response = client.send_message(message)
        client.print_response(message, response)
        time.sleep(1)
    
    print("\n🎉 测试完成！")
    print("=" * 60)
    print("💡 接下来你可以:")
    print("1. 在企业微信中配置回调URL，实现真实对话")
    print("2. 配置定时任务，每日推送销售报表")
    print("3. 集成更多快递公司的物流API")
    print("4. 添加更多产品和规格")

if __name__ == "__main__":
    main() 