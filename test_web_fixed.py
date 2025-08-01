#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Web界面测试启动脚本 - 修复版
"""

from flask import Flask, render_template, request, jsonify
import sqlite3
import os

app = Flask(__name__)

# 简单的数据库类用于测试
class TestDB:
    def __init__(self):
        self.db_path = 'inventory.db'
    
    def get_inventory_status(self):
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT part_name, current_stock, safety_stock, unit
                    FROM inventory ORDER BY part_name
                ''')
                inventory = []
                for row in cursor.fetchall():
                    inventory.append({
                        'part_name': row[0],
                        'current_stock': row[1], 
                        'safety_stock': row[2],
                        'unit': row[3],
                        'status': '⚠️警告' if row[1] < row[2] else '✅正常'
                    })
                return inventory
        except Exception as e:
            print(f"数据库错误: {e}")
            return []
    
    def get_low_stock_alerts(self):
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT part_name, current_stock, safety_stock, unit
                    FROM inventory WHERE current_stock < safety_stock
                ''')
                return [{'part_name': row[0], 'current_stock': row[1], 
                        'safety_stock': row[2], 'unit': row[3]} for row in cursor.fetchall()]
        except Exception as e:
            print(f"数据库错误: {e}")
            return []

# 创建数据库实例
db = TestDB()

@app.route('/')
def index():
    """首页 - 可视化管理界面"""
    return render_template('index.html')

@app.route('/api/inventory')
def get_inventory():
    """获取库存状态API"""
    inventory = db.get_inventory_status()
    low_stock = db.get_low_stock_alerts()
    
    return jsonify({
        'success': True,
        'inventory': inventory,
        'low_stock_alerts': low_stock
    })

@app.route('/api/bom', methods=['GET', 'POST', 'DELETE'])
def bom_management():
    """BOM管理API"""
    if request.method == 'GET':
        try:
            # 获取BOM清单
            bom_list = []
            with sqlite3.connect(db.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT product_name, part_name, quantity FROM bom_list ORDER BY product_name')
                bom_list = [{'product_name': row[0], 'part_name': row[1], 'quantity': row[2]} 
                           for row in cursor.fetchall()]
                
                # 获取产品价格
                cursor.execute('''
                    SELECT product_name, specification, selling_price, cost_price, profit_margin 
                    FROM product_prices ORDER BY product_name
                ''')
                product_prices = [{'product_name': row[0], 'specification': row[1], 
                                 'selling_price': row[2], 'cost_price': row[3], 'profit_margin': row[4]}
                                for row in cursor.fetchall()]
            
            return jsonify({
                'success': True,
                'bom_list': bom_list,
                'product_prices': product_prices
            })
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)})
    
    elif request.method == 'POST':
        try:
            data = request.get_json()
            product_name = data.get('product_name')
            part_name = data.get('part_name')
            quantity = data.get('quantity')
            
            if not all([product_name, part_name, quantity]):
                return jsonify({'success': False, 'message': '请填写完整信息'})
            
            with sqlite3.connect(db.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO bom_list (product_name, part_name, quantity)
                    VALUES (?, ?, ?)
                ''', (product_name, part_name, quantity))
                conn.commit()
            
            return jsonify({'success': True, 'message': 'BOM项添加成功'})
            
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)})
    
    elif request.method == 'DELETE':
        try:
            data = request.get_json()
            product_name = data.get('product_name')
            part_name = data.get('part_name')
            
            if not all([product_name, part_name]):
                return jsonify({'success': False, 'message': '缺少产品名称或配件名称'})
            
            with sqlite3.connect(db.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    DELETE FROM bom_list 
                    WHERE product_name = ? AND part_name = ?
                ''', (product_name, part_name))
                
                if cursor.rowcount == 0:
                    return jsonify({'success': False, 'message': '未找到要删除的BOM项'})
                
                conn.commit()
            
            return jsonify({'success': True, 'message': 'BOM项删除成功'})
            
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)})

@app.route('/api/product-price', methods=['POST', 'DELETE'])
def product_price_management():
    """产品价格管理API"""
    if request.method == 'POST':
        try:
            data = request.get_json()
            product_name = data.get('product_name')
            specification = data.get('specification', '')
            selling_price = data.get('selling_price')
            
            if not all([product_name, selling_price]):
                return jsonify({'success': False, 'message': '请填写产品名称和售价'})
            
            # 简单的成本计算（实际项目中需要根据BOM计算）
            cost_price = selling_price * 0.6  # 假设成本是售价的60%
            profit_margin = ((selling_price - cost_price) / selling_price * 100)
            
            with sqlite3.connect(db.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT OR REPLACE INTO product_prices 
                    (product_name, specification, selling_price, cost_price, profit_margin)
                    VALUES (?, ?, ?, ?, ?)
                ''', (product_name, specification, selling_price, cost_price, profit_margin))
                conn.commit()
            
            return jsonify({'success': True, 'message': '产品价格设置成功'})
            
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)})
    
    elif request.method == 'DELETE':
        try:
            data = request.get_json()
            product_name = data.get('product_name')
            specification = data.get('specification', '')
            
            if not product_name:
                return jsonify({'success': False, 'message': '缺少产品名称'})
            
            with sqlite3.connect(db.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    DELETE FROM product_prices 
                    WHERE product_name = ? AND specification = ?
                ''', (product_name, specification))
                
                if cursor.rowcount == 0:
                    return jsonify({'success': False, 'message': '未找到要删除的价格配置'})
                
                conn.commit()
            
            return jsonify({'success': True, 'message': '价格配置删除成功'})
            
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)})

@app.route('/api/test', methods=['POST'])
def test_api():
    """测试API端点"""
    data = request.get_json()
    user_message = data.get('message', '')
    user_id = data.get('user_id', 'test_user')
    
    # 简单的测试回复
    response = f"收到消息: {user_message}"
    if "你好" in user_message:
        response = "你好！我是你的库存AI助手 🤖\n\n我可以帮你管理库存、记录销售、追踪物流哦～"
    elif "帮助" in user_message:
        response = """🤖 **库存AI助手使用指南**

📝 **销售记录**：
• "今天卖了5个手机壳"
• "刚刚出货3个支架"

📦 **采购记录**：
• "买了100个螺丝，顺丰SF123456"
• "补货50个外壳"

🔍 **库存查询**：
• "螺丝还有多少？"
• "查看库存情况"

💡 我会自动：
• 根据销售扣减配件库存
• 追踪物流并自动入库
• 发送库存预警提醒"""
    
    return jsonify({
        'success': True,
        'user_message': user_message,
        'bot_response': response
    })

if __name__ == '__main__':
    print("🚀 启动Web界面测试服务...")
    print("📱 访问地址: http://localhost:5002")
    print("💡 这是修复版本，支持完整BOM管理")
    
    app.run(host='0.0.0.0', port=5002, debug=True) 