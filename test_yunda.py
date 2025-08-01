#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试韵达快递单号识别和查询
"""

from logistics_tracker import LogisticsTracker

def test_yunda_tracking():
    """测试韵达快递追踪"""
    tracker = LogisticsTracker()
    
    # 测试你提供的韵达快递单号
    test_numbers = [
        '464499663516841',
        '464467052876669'
    ]
    
    print('=== 韵达快递单号识别测试 ===')
    for number in test_numbers:
        company = tracker.detect_courier_company(number)
        company_name = tracker.get_courier_name(company)
        print(f'{number} -> {company} ({company_name})')
    
    print('\n=== 实际查询测试 ===')
    for number in test_numbers:
        print(f'\n查询快递: {number}')
        result = tracker.track_package(number)
        print(f'成功: {result.get("success", False)}')
        if not result.get('success'):
            print(f'错误: {result.get("error", "未知错误")}')
        else:
            print(f'状态: {result.get("status", "未知")}')
            print(f'快递公司: {result.get("courier_name", "未知")}')
            if result.get("latest_info"):
                latest = result["latest_info"]
                if latest.get("time"):
                    print(f'最新时间: {latest["time"]}')
                if latest.get("location"):
                    print(f'最新位置: {latest["location"]}')
                if latest.get("description"):
                    print(f'最新描述: {latest["description"]}')

if __name__ == "__main__":
    test_yunda_tracking() 