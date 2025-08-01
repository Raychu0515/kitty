#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最终采购功能测试
"""

from beverage_ai_enhanced import EnhancedBeverageAI

def test_final_procurement():
    ai = EnhancedBeverageAI()
    
    print('=== 最终采购功能测试 ===\n')
    
    # 模拟你的实际采购需求
    procurement_data = {
        'materials': {
            '厚椰乳': '5L',
            '椰子水': '3L',
            '400ml PET杯': '100个'
        },
        'tracking_number': '464499663516841'
    }
    
    print('📦 采购数据:')
    for material, quantity in procurement_data['materials'].items():
        print(f'  - {material}: {quantity}')
    print(f'📮 物流单号: {procurement_data["tracking_number"]}')
    print()
    
    print('📊 采购处理结果:')
    result = ai.handle_procurement_action(procurement_data)
    print(result)
    
    print('\n' + '='*60 + '\n')
    
    # 测试第二个物流单号
    procurement_data2 = {
        'materials': {
            '400ml PET杯': '100个'
        },
        'tracking_number': '464467052876669'
    }
    
    print('📦 第二批采购数据:')
    for material, quantity in procurement_data2['materials'].items():
        print(f'  - {material}: {quantity}')
    print(f'📮 物流单号: {procurement_data2["tracking_number"]}')
    print()
    
    print('📊 第二批采购处理结果:')
    result2 = ai.handle_procurement_action(procurement_data2)
    print(result2)

if __name__ == "__main__":
    test_final_procurement() 