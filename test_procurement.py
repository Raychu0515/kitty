#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试采购功能修复
"""

from beverage_ai_enhanced import EnhancedBeverageAI

def test_procurement():
    ai = EnhancedBeverageAI()
    
    print('=== 测试修复后的采购功能 ===\n')
    
    # 1. 创建测试SKU
    print('1. 创建测试SKU:')
    response = ai.process_message('生椰拿铁中杯：厚椰乳100ml、椰子水30ml，售价10元')
    print('✅ SKU创建完成\n')
    
    # 2. 查看初始库存
    print('2. 查看初始库存:')
    response = ai.process_message('查看库存情况')
    print(response[:400] + '...\n' if len(response) > 400 else response + '\n')
    
    # 3. 测试采购（带物流单号）
    print('3. 测试采购（带物流单号）:')
    response = ai.process_message('我采购了厚椰乳5L、椰子水3L，快递单号464499663516841')
    print(response)
    print('\n' + '='*60 + '\n')
    
    # 4. 测试采购（无物流单号，直接入库）
    print('4. 测试采购（无物流单号，直接入库）:')
    response = ai.process_message('我采购了厚椰乳2L、椰子水1L')
    print(response)

if __name__ == "__main__":
    test_procurement() 