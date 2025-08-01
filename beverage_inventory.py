#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
奶茶店SKU库存管理系统
支持通过AI对话管理产品配方、库存、销售
"""

import sqlite3
import json
import re
from datetime import datetime, time
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass

@dataclass
class SKURecipe:
    """SKU配方结构"""
    sku_name: str
    price: float
    ingredients: Dict[str, float]  # 原料名: 用量
    unit: str = "杯"
    description: str = ""

@dataclass
class InventoryItem:
    """库存项目结构"""
    material_name: str
    current_stock: float
    unit: str
    safety_threshold: float
    cost_per_unit: float = 0.0

class BeverageInventoryDB:
    """奶茶店库存数据库管理"""
    
    def __init__(self, db_path: str = 'beverage_inventory.db'):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """初始化数据库表结构"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # SKU产品表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS skus (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sku_name TEXT UNIQUE NOT NULL,
                    price REAL NOT NULL,
                    unit TEXT DEFAULT '杯',
                    description TEXT DEFAULT '',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # SKU配方表（原料清单）
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sku_recipes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sku_name TEXT NOT NULL,
                    material_name TEXT NOT NULL,
                    quantity REAL NOT NULL,  -- 用量
                    unit TEXT NOT NULL,      -- 单位
                    FOREIGN KEY (sku_name) REFERENCES skus(sku_name),
                    UNIQUE(sku_name, material_name)
                )
            ''')
            
            # 原料库存表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS materials (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    material_name TEXT UNIQUE NOT NULL,
                    current_stock REAL DEFAULT 0.0,
                    unit TEXT NOT NULL,
                    safety_threshold REAL DEFAULT 10.0,
                    cost_per_unit REAL DEFAULT 0.0,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 采购记录表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS procurement_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    material_name TEXT NOT NULL,
                    quantity REAL NOT NULL,
                    unit_cost REAL DEFAULT 0.0,
                    tracking_number TEXT,
                    courier_company TEXT,
                    status TEXT DEFAULT 'pending',  -- pending/delivered
                    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    delivery_date TIMESTAMP NULL
                )
            ''')
            
            # 物流监控表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS logistics_monitoring (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tracking_number TEXT UNIQUE NOT NULL,
                    courier_company TEXT,
                    material_name TEXT NOT NULL,
                    quantity REAL NOT NULL,
                    unit TEXT NOT NULL,
                    current_status TEXT DEFAULT 'pending',  -- pending/in_transit/delivered/signed
                    last_location TEXT,
                    last_update_time TIMESTAMP,
                    is_delivered BOOLEAN DEFAULT 0,
                    is_processed BOOLEAN DEFAULT 0,  -- 是否已处理入库
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 物流轨迹记录表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS logistics_traces (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tracking_number TEXT NOT NULL,
                    trace_time TEXT NOT NULL,
                    location TEXT NOT NULL,
                    description TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(tracking_number, trace_time, location)
                )
            ''')
            
            # 物流推送记录表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS logistics_notifications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tracking_number TEXT NOT NULL,
                    notification_type TEXT NOT NULL,  -- daily_report/status_change/delivery_alert
                    message TEXT NOT NULL,
                    is_sent BOOLEAN DEFAULT 0,
                    sent_at TIMESTAMP NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 销售记录表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sales_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sku_name TEXT NOT NULL,
                    quantity INTEGER NOT NULL,
                    unit_price REAL NOT NULL,
                    total_amount REAL NOT NULL,
                    sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    materials_consumed TEXT  -- JSON格式的原料消耗
                )
            ''')
            
            # SKU库存表（可制作数量）
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sku_inventory (
                    sku_name TEXT PRIMARY KEY,
                    available_quantity INTEGER DEFAULT 0,
                    last_calculated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 库存预警设置表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS alert_settings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    material_name TEXT UNIQUE NOT NULL,
                    threshold REAL NOT NULL,
                    alert_time TEXT DEFAULT '09:00',  -- HH:MM格式
                    enabled BOOLEAN DEFAULT 1
                )
            ''')
            
            conn.commit()
            print("✅ 奶茶店库存数据库初始化完成")
    
    def create_sku(self, sku_name: str, price: float, ingredients: Dict[str, float], 
                   unit: str = "杯", description: str = "") -> Tuple[bool, str]:
        """创建SKU产品"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # 插入SKU基本信息
                cursor.execute('''
                    INSERT OR REPLACE INTO skus (sku_name, price, unit, description)
                    VALUES (?, ?, ?, ?)
                ''', (sku_name, price, unit, description))
                
                # 删除旧的配方
                cursor.execute('DELETE FROM sku_recipes WHERE sku_name = ?', (sku_name,))
                
                # 插入新配方
                for material, quantity_with_unit in ingredients.items():
                    # 解析数量和单位
                    quantity, material_unit = self.parse_quantity_unit(quantity_with_unit)
                    
                    cursor.execute('''
                        INSERT INTO sku_recipes (sku_name, material_name, quantity, unit)
                        VALUES (?, ?, ?, ?)
                    ''', (sku_name, material, quantity, material_unit))
                    
                    # 确保原料存在于materials表中
                    cursor.execute('''
                        INSERT OR IGNORE INTO materials (material_name, unit)
                        VALUES (?, ?)
                    ''', (material, material_unit))
                
                conn.commit()
                
            return True, f"✅ SKU '{sku_name}' 创建成功！售价: ¥{price:.2f}"
            
        except Exception as e:
            return False, f"❌ 创建SKU失败: {str(e)}"
    
    def parse_quantity_unit(self, quantity_str) -> Tuple[float, str]:
        """解析数量和单位字符串"""
        if isinstance(quantity_str, (int, float)):
            return float(quantity_str), "个"
        
        # 匹配数字和单位
        match = re.match(r'([0-9.]+)\s*([a-zA-Z\u4e00-\u9fff]*)', str(quantity_str))
        if match:
            quantity = float(match.group(1))
            unit = match.group(2) or "个"
            
            # 单位标准化和转换
            unit_conversions = {
                'L': ('ml', 1000),      # 升转毫升
                'l': ('ml', 1000),      # 升转毫升
                '升': ('ml', 1000),     # 升转毫升
                'kg': ('g', 1000),      # 千克转克
                'KG': ('g', 1000),      # 千克转克
                '千克': ('g', 1000),    # 千克转克
                '公斤': ('g', 1000),    # 公斤转克
            }
            
            if unit in unit_conversions:
                target_unit, multiplier = unit_conversions[unit]
                quantity *= multiplier
                unit = target_unit
            
            return quantity, unit
        
        return float(quantity_str), "个"
    
    def get_sku_info(self, sku_name: str) -> Optional[Dict]:
        """获取SKU详细信息"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # 获取SKU基本信息
            cursor.execute('SELECT * FROM skus WHERE sku_name = ?', (sku_name,))
            sku_row = cursor.fetchone()
            if not sku_row:
                return None
            
            # 获取配方
            cursor.execute('''
                SELECT material_name, quantity, unit 
                FROM sku_recipes WHERE sku_name = ?
            ''', (sku_name,))
            ingredients = {}
            for row in cursor.fetchall():
                ingredients[row[0]] = f"{row[1]}{row[2]}"
            
            return {
                'sku_name': sku_row[1],
                'price': sku_row[2],
                'unit': sku_row[3],
                'description': sku_row[4],
                'ingredients': ingredients
            }
    
    def list_all_skus(self) -> List[Dict]:
        """获取所有SKU列表"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT sku_name, price, unit, description FROM skus ORDER BY sku_name')
            return [{'sku_name': row[0], 'price': row[1], 'unit': row[2], 'description': row[3]} 
                   for row in cursor.fetchall()]
    
    def update_material_stock(self, material_name: str, quantity: float, 
                            operation: str = 'add') -> Tuple[bool, str]:
        """更新原料库存"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # 获取当前库存
                cursor.execute('SELECT current_stock FROM materials WHERE material_name = ?', 
                             (material_name,))
                result = cursor.fetchone()
                
                if not result:
                    return False, f"原料 '{material_name}' 不存在"
                
                current_stock = result[0]
                
                if operation == 'add':
                    new_stock = current_stock + quantity
                elif operation == 'subtract':
                    if current_stock < quantity:
                        return False, f"库存不足！当前: {current_stock}, 需要: {quantity}"
                    new_stock = current_stock - quantity
                else:
                    new_stock = quantity  # set操作
                
                cursor.execute('''
                    UPDATE materials SET current_stock = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE material_name = ?
                ''', (new_stock, material_name))
                
                conn.commit()
                
            return True, f"✅ {material_name} 库存更新: {current_stock} → {new_stock}"
            
        except Exception as e:
            return False, f"❌ 库存更新失败: {str(e)}"
    
    def calculate_sku_capacity(self) -> Dict[str, int]:
        """计算每个SKU的可制作数量"""
        capacities = {}
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # 获取所有SKU
            cursor.execute('SELECT sku_name FROM skus')
            skus = [row[0] for row in cursor.fetchall()]
            
            for sku_name in skus:
                # 获取SKU配方
                cursor.execute('''
                    SELECT r.material_name, r.quantity, m.current_stock
                    FROM sku_recipes r
                    JOIN materials m ON r.material_name = m.material_name
                    WHERE r.sku_name = ?
                ''', (sku_name,))
                
                min_capacity = float('inf')
                
                for material, needed, available in cursor.fetchall():
                    if needed > 0:
                        possible = int(available / needed)
                        min_capacity = min(min_capacity, possible)
                
                capacities[sku_name] = int(min_capacity) if min_capacity != float('inf') else 0
        
        return capacities
    
    def record_sale(self, sku_name: str, quantity: int) -> Tuple[bool, str]:
        """记录销售并扣减原料库存"""
        try:
            sku_info = self.get_sku_info(sku_name)
            if not sku_info:
                return False, f"SKU '{sku_name}' 不存在"
            
            materials_consumed = {}
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # 检查是否有足够的原料
                cursor.execute('''
                    SELECT r.material_name, r.quantity, m.current_stock
                    FROM sku_recipes r
                    JOIN materials m ON r.material_name = m.material_name
                    WHERE r.sku_name = ?
                ''', (sku_name,))
                
                recipe_data = cursor.fetchall()
                insufficient_materials = []
                
                for material, needed_per_unit, available in recipe_data:
                    total_needed = needed_per_unit * quantity
                    if available < total_needed:
                        insufficient_materials.append(f"{material}: 需要{total_needed:.1f}, 现有{available:.1f}")
                
                if insufficient_materials:
                    return False, f"❌ 原料不足:\n" + "\n".join(insufficient_materials)
                
                # 扣减原料库存
                for material, needed_per_unit, available in recipe_data:
                    total_needed = needed_per_unit * quantity
                    new_stock = available - total_needed
                    
                    cursor.execute('''
                        UPDATE materials SET current_stock = ?, updated_at = CURRENT_TIMESTAMP
                        WHERE material_name = ?
                    ''', (new_stock, material))
                    
                    materials_consumed[material] = total_needed
                
                # 记录销售
                total_amount = sku_info['price'] * quantity
                cursor.execute('''
                    INSERT INTO sales_records (sku_name, quantity, unit_price, total_amount, materials_consumed)
                    VALUES (?, ?, ?, ?, ?)
                ''', (sku_name, quantity, sku_info['price'], total_amount, json.dumps(materials_consumed)))
                
                conn.commit()
            
            # 生成详细的销售报告
            return True, self._generate_sale_report(sku_name, quantity, total_amount, materials_consumed)
            
        except Exception as e:
            return False, f"❌ 销售记录失败: {str(e)}"
    
    def _generate_sale_report(self, sku_name: str, quantity: int, total_amount: float, materials_consumed: Dict[str, float]) -> str:
        """生成销售报告"""
        # 获取更新后的库存状态
        capacities = self.calculate_sku_capacity()
        
        # 获取SKU累计销售统计
        sku_stats = self.get_sku_sales_stats(sku_name)
        
        # 获取店铺总销售额
        total_revenue = self.get_total_revenue()
        
        report = f"🎉 **销售成功**\n\n"
        report += f"📦 **本次销售**:\n"
        report += f"• 产品: {sku_name}\n"
        report += f"• 数量: {quantity}杯\n"
        report += f"• 金额: ¥{total_amount:.2f}\n\n"
        
        report += f"🧪 **原料消耗**:\n"
        for material, consumed in materials_consumed.items():
            # 获取剩余库存
            remaining = self.get_material_stock(material)
            report += f"• {material}: -{consumed:.1f} (剩余: {remaining:.1f})\n"
        
        report += f"\n🥤 **更新后产能**:\n"
        for sku, capacity in list(capacities.items())[:5]:
            if capacity > 0:
                report += f"• {sku}: {capacity}杯\n"
            else:
                report += f"• {sku}: ⚠️ 原料不足\n"
        
        report += f"\n📊 **{sku_name} 累计销售**:\n"
        report += f"• 总销量: {sku_stats['total_quantity']}杯\n"
        report += f"• 总销售额: ¥{sku_stats['total_revenue']:.2f}\n"
        
        report += f"\n💰 **店铺总销售额**: ¥{total_revenue:.2f}\n"
        
        return report
    
    def get_material_stock(self, material_name: str) -> float:
        """获取原料当前库存"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT current_stock FROM materials WHERE material_name = ?', (material_name,))
            result = cursor.fetchone()
            return result[0] if result else 0.0
    
    def get_sku_sales_stats(self, sku_name: str) -> Dict:
        """获取SKU销售统计"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT 
                    COALESCE(SUM(quantity), 0) as total_quantity,
                    COALESCE(SUM(total_amount), 0) as total_revenue,
                    COUNT(*) as total_orders
                FROM sales_records 
                WHERE sku_name = ?
            ''', (sku_name,))
            
            result = cursor.fetchone()
            return {
                'total_quantity': result[0],
                'total_revenue': result[1],
                'total_orders': result[2]
            }
    
    def get_total_revenue(self) -> float:
        """获取店铺总销售额"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT COALESCE(SUM(total_amount), 0) FROM sales_records')
            result = cursor.fetchone()
            return result[0] if result else 0.0
    
    def get_sales_summary(self) -> Dict:
        """获取销售汇总统计"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # 总销售统计
            cursor.execute('''
                SELECT 
                    COUNT(*) as total_orders,
                    COALESCE(SUM(quantity), 0) as total_quantity,
                    COALESCE(SUM(total_amount), 0) as total_revenue
                FROM sales_records
            ''')
            
            total_stats = cursor.fetchone()
            
            # 各SKU销售排行
            cursor.execute('''
                SELECT 
                    sku_name,
                    SUM(quantity) as total_quantity,
                    SUM(total_amount) as total_revenue,
                    COUNT(*) as orders_count
                FROM sales_records 
                GROUP BY sku_name 
                ORDER BY total_revenue DESC
            ''')
            
            sku_rankings = []
            for row in cursor.fetchall():
                sku_rankings.append({
                    'sku_name': row[0],
                    'total_quantity': row[1],
                    'total_revenue': row[2],
                    'orders_count': row[3]
                })
            
            # 今日销售统计
            cursor.execute('''
                SELECT 
                    COUNT(*) as today_orders,
                    COALESCE(SUM(quantity), 0) as today_quantity,
                    COALESCE(SUM(total_amount), 0) as today_revenue
                FROM sales_records 
                WHERE DATE(sale_date) = DATE('now')
            ''')
            
            today_stats = cursor.fetchone()
            
            return {
                'total_stats': {
                    'orders': total_stats[0],
                    'quantity': total_stats[1],
                    'revenue': total_stats[2]
                },
                'today_stats': {
                    'orders': today_stats[0],
                    'quantity': today_stats[1],
                    'revenue': today_stats[2]
                },
                'sku_rankings': sku_rankings
            }
    
    def get_inventory_status(self) -> Dict:
        """获取完整库存状态"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # 原料库存
            cursor.execute('''
                SELECT material_name, current_stock, unit, safety_threshold
                FROM materials ORDER BY material_name
            ''')
            materials = []
            low_stock_materials = []
            
            for row in cursor.fetchall():
                material = {
                    'name': row[0],
                    'stock': row[1],
                    'unit': row[2],
                    'threshold': row[3],
                    'status': '⚠️警告' if row[1] <= row[3] else '✅正常'
                }
                materials.append(material)
                
                if row[1] <= row[3]:
                    low_stock_materials.append(material)
            
            # SKU产能
            sku_capacities = self.calculate_sku_capacity()
            
            return {
                'materials': materials,
                'low_stock_materials': low_stock_materials,
                'sku_capacities': sku_capacities,
                'total_materials': len(materials),
                'low_stock_count': len(low_stock_materials)
            }

    def record_procurement(self, material_name: str, quantity: float, unit_cost: float = 0.0, 
                          tracking_number: str = None, status: str = 'pending') -> Tuple[bool, str]:
        """记录采购订单"""
        try:
            quantity, unit = self.parse_quantity_unit(quantity) if isinstance(quantity, str) else (quantity, "个")
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO procurement_records 
                    (material_name, quantity, unit_cost, tracking_number, status)
                    VALUES (?, ?, ?, ?, ?)
                ''', (material_name, quantity, unit_cost, tracking_number, status))
                
                # 如果有物流单号，自动添加到物流监控
                if tracking_number:
                    # 推断快递公司
                    courier_company = self.infer_courier_company(tracking_number)
                    
                    # 添加到物流监控
                    try:
                        success, msg = self.record_logistics_monitoring(
                            tracking_number, courier_company, material_name, quantity, unit
                        )
                        if success:
                            print(f"✅ 已添加到物流监控: {tracking_number}")
                    except Exception as e:
                        print(f"⚠️ 添加物流监控失败: {e}")
                
                conn.commit()
                
            if tracking_number:
                return True, f"✅ 采购记录成功: {material_name} {quantity}{unit} (物流: {tracking_number})"
            else:
                return True, f"✅ 采购记录成功: {material_name} {quantity}{unit}"
                
        except Exception as e:
            return False, f"❌ 采购记录失败: {str(e)}"
    
    def infer_courier_company(self, tracking_number: str) -> str:
        """根据单号推断快递公司"""
        tracking_number = tracking_number.upper()
        
        if tracking_number.startswith('SF'):
            return '顺丰速递'
        elif tracking_number.startswith('YT'):
            return '圆通速递'
        elif tracking_number.startswith('ZTO'):
            return '中通快递'
        elif tracking_number.startswith('STO'):
            return '申通快递'
        elif tracking_number.startswith('YD'):
            return '韵达速递'
        elif tracking_number.startswith('JD'):
            return '京东物流'
        elif len(tracking_number) >= 12 and tracking_number.isdigit():
            return '韵达速递'  # 纯数字通常是韵达
        else:
            return '未知快递'
    
    def process_delivery(self, tracking_number: str) -> Tuple[bool, List[str]]:
        """处理物流签收，将采购订单转为库存"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # 查找待收货的采购记录
                cursor.execute('''
                    SELECT material_name, quantity FROM procurement_records
                    WHERE tracking_number = ? AND status = 'pending'
                ''', (tracking_number,))
                
                pending_records = cursor.fetchall()
                
                if not pending_records:
                    return False, []
                
                updated_materials = []
                
                # 更新库存并标记为已签收
                for material_name, quantity in pending_records:
                    # 更新库存
                    cursor.execute('''
                        UPDATE materials 
                        SET current_stock = current_stock + ?, updated_at = CURRENT_TIMESTAMP
                        WHERE material_name = ?
                    ''', (quantity, material_name))
                    
                    # 获取更新后的库存
                    cursor.execute('SELECT current_stock FROM materials WHERE material_name = ?', (material_name,))
                    new_stock = cursor.fetchone()[0]
                    
                    updated_materials.append(f"{material_name}: +{quantity} (总计: {new_stock})")
                
                # 标记采购记录为已签收
                cursor.execute('''
                    UPDATE procurement_records 
                    SET status = 'delivered', delivery_date = CURRENT_TIMESTAMP
                    WHERE tracking_number = ? AND status = 'pending'
                ''', (tracking_number,))
                
                conn.commit()
                
            return True, updated_materials
            
        except Exception as e:
            return False, []

    def record_logistics_monitoring(self, tracking_number: str, courier_company: str, 
                                   material_name: str, quantity: float, unit: str) -> Tuple[bool, str]:
        """记录物流监控信息"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT OR REPLACE INTO logistics_monitoring 
                    (tracking_number, courier_company, material_name, quantity, unit, updated_at)
                    VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ''', (tracking_number, courier_company, material_name, quantity, unit))
                
                conn.commit()
                
            return True, f"✅ 物流监控记录成功: {tracking_number}"
            
        except Exception as e:
            return False, f"❌ 物流监控记录失败: {str(e)}"
    
    def update_logistics_status(self, tracking_number: str, status: str, location: str, 
                               traces: List[Dict] = None) -> Tuple[bool, str]:
        """更新物流状态和轨迹"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # 更新物流监控状态
                is_delivered = 1 if status in ['已签收', '已投递', '已收货'] else 0
                
                cursor.execute('''
                    UPDATE logistics_monitoring 
                    SET current_status = ?, last_location = ?, last_update_time = CURRENT_TIMESTAMP,
                        is_delivered = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE tracking_number = ?
                ''', (status, location, is_delivered, tracking_number))
                
                # 保存轨迹记录
                if traces:
                    for trace in traces:
                        cursor.execute('''
                            INSERT OR IGNORE INTO logistics_traces
                            (tracking_number, trace_time, location, description)
                            VALUES (?, ?, ?, ?)
                        ''', (tracking_number, trace['time'], trace['location'], trace['description']))
                
                conn.commit()
                
            return True, f"✅ 物流状态更新成功: {tracking_number}"
            
        except Exception as e:
            return False, f"❌ 物流状态更新失败: {str(e)}"
    
    def get_in_transit_logistics(self) -> List[Dict]:
        """获取所有在途物流信息"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT tracking_number, courier_company, material_name, quantity, unit,
                       current_status, last_location, last_update_time, is_delivered, is_processed
                FROM logistics_monitoring 
                WHERE is_delivered = 0 OR (is_delivered = 1 AND is_processed = 0)
                ORDER BY created_at DESC
            ''')
            
            logistics_list = []
            for row in cursor.fetchall():
                logistics_list.append({
                    'tracking_number': row[0],
                    'courier_company': row[1],
                    'material_name': row[2],
                    'quantity': row[3],
                    'unit': row[4],
                    'current_status': row[5],
                    'last_location': row[6],
                    'last_update_time': row[7],
                    'is_delivered': bool(row[8]),
                    'is_processed': bool(row[9])
                })
            
            return logistics_list
    
    def get_material_logistics(self, material_name: str) -> List[Dict]:
        """获取特定材料的物流信息"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT lm.tracking_number, lm.courier_company, lm.quantity, lm.unit,
                       lm.current_status, lm.last_location, lm.last_update_time, lm.is_delivered
                FROM logistics_monitoring lm
                WHERE lm.material_name = ? AND (lm.is_delivered = 0 OR lm.is_processed = 0)
                ORDER BY lm.created_at DESC
            ''', (material_name,))
            
            logistics_list = []
            for row in cursor.fetchall():
                # 获取最近3条轨迹记录
                cursor.execute('''
                    SELECT trace_time, location, description
                    FROM logistics_traces
                    WHERE tracking_number = ?
                    ORDER BY trace_time DESC
                    LIMIT 3
                ''', (row[0],))
                
                traces = [{'time': t[0], 'location': t[1], 'description': t[2]} 
                         for t in cursor.fetchall()]
                
                logistics_list.append({
                    'tracking_number': row[0],
                    'courier_company': row[1],
                    'quantity': row[2],
                    'unit': row[3],
                    'current_status': row[4],
                    'last_location': row[5],
                    'last_update_time': row[6],
                    'is_delivered': bool(row[7]),
                    'traces': traces
                })
            
            return logistics_list
    
    def process_delivered_logistics(self, tracking_number: str) -> Tuple[bool, str]:
        """处理已签收的物流，自动入库"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # 获取物流信息
                cursor.execute('''
                    SELECT material_name, quantity, unit, is_processed
                    FROM logistics_monitoring
                    WHERE tracking_number = ? AND is_delivered = 1
                ''', (tracking_number,))
                
                result = cursor.fetchone()
                if not result:
                    return False, f"未找到已签收的物流记录: {tracking_number}"
                
                material_name, quantity, unit, is_processed = result
                
                if is_processed:
                    return False, f"物流 {tracking_number} 已经处理过入库"
                
                # 更新库存
                success, msg = self.update_material_stock(material_name, quantity, "add")
                
                if success:
                    # 标记为已处理
                    cursor.execute('''
                        UPDATE logistics_monitoring
                        SET is_processed = 1, updated_at = CURRENT_TIMESTAMP
                        WHERE tracking_number = ?
                    ''', (tracking_number,))
                    
                    conn.commit()
                    
                    return True, f"✅ 物流入库成功: {material_name} +{quantity}{unit}"
                else:
                    return False, f"❌ 入库失败: {msg}"
                    
        except Exception as e:
            return False, f"❌ 处理物流入库失败: {str(e)}"
    
    def create_logistics_notification(self, tracking_number: str, notification_type: str, 
                                    message: str) -> bool:
        """创建物流推送通知"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO logistics_notifications
                    (tracking_number, notification_type, message)
                    VALUES (?, ?, ?)
                ''', (tracking_number, notification_type, message))
                
                conn.commit()
                
            return True
            
        except Exception as e:
            print(f"❌ 创建物流通知失败: {str(e)}")
            return False

class BeverageAIAssistant:
    """宝宝AI助手"""
    
    def __init__(self):
        self.db = BeverageInventoryDB()
        self.conversation_state = {}
        print("✅ 宝宝AI助手初始化完成")
    
    def process_message(self, user_message: str, user_id: str = 'default') -> str:
        """处理用户消息"""
        message = user_message.strip()
        
        # 检查是否在创建SKU的对话状态中
        if user_id in self.conversation_state:
            return self.handle_sku_creation_conversation(message, user_id)
        
        # 解析不同类型的指令
        if self.is_sku_creation_command(message):
            return self.start_sku_creation(message, user_id)
        elif self.is_procurement_command(message):
            return self.handle_procurement(message)
        elif self.is_sales_command(message):
            return self.handle_sales(message)
        elif self.is_query_command(message):
            return self.handle_query(message)
        elif self.is_help_command(message):
            return self.get_help_message()
        else:
            return self.get_default_response(message)
    
    def is_sku_creation_command(self, message: str) -> bool:
        """判断是否是创建SKU的指令"""
        keywords = ['创建', '新增', '添加', '做一个', '制作', 'SKU', '产品', '奶茶', '饮品']
        return any(keyword in message for keyword in keywords)
    
    def start_sku_creation(self, message: str, user_id: str) -> str:
        """开始SKU创建流程"""
        # 尝试从消息中提取SKU信息
        sku_info = self.extract_sku_info_from_message(message)
        
        if sku_info and sku_info.get('name') and sku_info.get('price') and sku_info.get('ingredients'):
            # 信息完整，直接创建
            success, result = self.db.create_sku(
                sku_info['name'],
                sku_info['price'],
                sku_info['ingredients'],
                sku_info.get('unit', '杯'),
                sku_info.get('description', '')
            )
            
            if success:
                return result + "\n\n" + self.show_sku_summary(sku_info['name'])
            else:
                return result
        else:
            # 信息不完整，开始引导对话
            self.conversation_state[user_id] = {
                'type': 'sku_creation',
                'data': sku_info or {},
                'step': 'collecting'
            }
            
            missing_info = []
            if not sku_info or not sku_info.get('name'):
                missing_info.append("产品名称")
            if not sku_info or not sku_info.get('price'):
                missing_info.append("售价")
            if not sku_info or not sku_info.get('ingredients'):
                missing_info.append("配方原料")
            
            return f"好的！我来帮你创建新的SKU产品 🥤\n\n" \
                   f"还需要以下信息：{', '.join(missing_info)}\n\n" \
                   f"请告诉我完整的产品信息，例如：\n" \
                   f"'生椰拿铁中杯，售价10元，需要厚椰乳100ml、椰子水30ml、浓缩咖啡液40ml...'"
    
    def extract_sku_info_from_message(self, message: str) -> Optional[Dict]:
        """从消息中提取SKU信息"""
        sku_info = {}
        
        # 提取产品名称 - 改进版本
        name_patterns = [
            r'(?:做一个|创建|新增)(.+?)(?:，|,|需要|售价)',
            r'(.+?)(?:中杯|大杯|小杯)(?:：|:)',  # 匹配 "生椰拿铁中杯："
            r'^(.+?)(?:：|:)',  # 匹配开头的产品名
            r'(.+?)(?:售价|价格)'
        ]
        
        for pattern in name_patterns:
            match = re.search(pattern, message)
            if match:
                name = match.group(1).strip()
                # 如果包含规格，提取规格
                if any(spec in name for spec in ['中杯', '大杯', '小杯']):
                    if '中杯' in name:
                        sku_info['name'] = name.replace('中杯', '').strip() + '中杯'
                    elif '大杯' in name:
                        sku_info['name'] = name.replace('大杯', '').strip() + '大杯'
                    elif '小杯' in name:
                        sku_info['name'] = name.replace('小杯', '').strip() + '小杯'
                else:
                    sku_info['name'] = name
                break
        
        # 如果没有找到名称，尝试从消息开头提取
        if not sku_info.get('name'):
            # 匹配 "中杯：" 或 "大杯：" 开头
            match = re.match(r'(中杯|大杯|小杯)(?:：|:)', message)
            if match:
                sku_info['name'] = f"生椰拿铁{match.group(1)}"
        
        # 提取售价
        price_patterns = [
            r'售价\s*([0-9.]+)\s*元',
            r'价格\s*([0-9.]+)\s*元',
            r'([0-9.]+)\s*元'
        ]
        
        for pattern in price_patterns:
            match = re.search(pattern, message)
            if match:
                sku_info['price'] = float(match.group(1))
                break
        
        # 提取配方原料 - 改进版本
        ingredients = {}
        
        # 先处理特殊情况：带容量的杯子
        cup_pattern = r'([0-9]+ml\s*[^，,、]*?杯)\s*([0-9.]+)\s*个'
        cup_matches = re.findall(cup_pattern, message)
        for cup_name, quantity in cup_matches:
            ingredients[cup_name.strip()] = f"{quantity}个"
        
        # 移除已处理的杯子信息，避免重复解析
        temp_message = message
        for cup_name, _ in cup_matches:
            temp_message = temp_message.replace(f"{cup_name}1个", "").replace(f"{cup_name} 1个", "")
        
        # 处理其他原料
        ingredient_patterns = [
            r'([^，,、：:]+?)([0-9.]+)\s*(ml|g|克|毫升|个|只|张|片)',
            r'([^，,、：:]+?)\s*([0-9.]+)\s*(ml|g|克|毫升|个|只|张|片)'
        ]
        
        for pattern in ingredient_patterns:
            matches = re.findall(pattern, temp_message)
            for ingredient_name, quantity, unit in matches:
                ingredient_name = ingredient_name.strip()
                # 过滤掉不合理的原料名
                if (ingredient_name and 
                    len(ingredient_name) > 1 and
                    not any(word in ingredient_name for word in ['售价', '价格', '需要', '做一个']) and
                    not ingredient_name.isdigit()):
                    ingredients[ingredient_name] = f"{quantity}{unit}"
        
        if ingredients:
            sku_info['ingredients'] = ingredients
        
        return sku_info if sku_info else None
    
    def handle_sku_creation_conversation(self, message: str, user_id: str) -> str:
        """处理SKU创建对话状态"""
        state = self.conversation_state[user_id]
        
        if message.lower() in ['取消', 'cancel', '退出']:
            del self.conversation_state[user_id]
            return "已取消SKU创建 👋"
        
        # 尝试从当前消息中提取更多信息
        new_info = self.extract_sku_info_from_message(message)
        if new_info:
            state['data'].update(new_info)
        
        # 检查信息是否完整
        data = state['data']
        if data.get('name') and data.get('price') and data.get('ingredients'):
            # 信息完整，创建SKU
            success, result = self.db.create_sku(
                data['name'],
                data['price'],
                data['ingredients'],
                data.get('unit', '杯'),
                data.get('description', '')
            )
            
            del self.conversation_state[user_id]
            
            if success:
                return result + "\n\n" + self.show_sku_summary(data['name'])
            else:
                return result
        else:
            # 继续收集信息
            missing = []
            if not data.get('name'):
                missing.append("产品名称")
            if not data.get('price'):
                missing.append("售价")
            if not data.get('ingredients'):
                missing.append("配方原料")
            
            return f"收到！还需要：{', '.join(missing)}\n\n" \
                   f"当前信息：\n" \
                   f"• 产品名称: {data.get('name', '未设置')}\n" \
                   f"• 售价: {'¥' + str(data.get('price')) + '元' if data.get('price') else '未设置'}\n" \
                   f"• 配方: {len(data.get('ingredients', {}))}种原料\n\n" \
                   f"请继续补充缺失信息，或发送'取消'退出"
    
    def show_sku_summary(self, sku_name: str) -> str:
        """显示SKU摘要"""
        sku_info = self.db.get_sku_info(sku_name)
        if not sku_info:
            return ""
        
        summary = f"📋 **{sku_name}** 配方详情：\n\n"
        summary += f"💰 售价：¥{sku_info['price']:.2f}\n"
        summary += f"📝 配方：\n"
        
        for ingredient, quantity in sku_info['ingredients'].items():
            summary += f"  • {ingredient}: {quantity}\n"
        
        # 计算可制作数量
        capacities = self.db.calculate_sku_capacity()
        if sku_name in capacities:
            summary += f"\n🥤 当前可制作：{capacities[sku_name]}杯"
        
        return summary
    
    def is_procurement_command(self, message: str) -> bool:
        """判断是否是采购指令"""
        keywords = ['采购', '买了', '进货', '补货', '购买']
        return any(keyword in message for keyword in keywords)
    
    def handle_procurement(self, message: str) -> str:
        """处理采购指令 - 添加物流管理"""
        # 检查是否包含物流信息
        if '物流' in message or '快递' in message or '运单' in message or '签收' in message:
            return self.handle_logistics_update(message)
        
        # 提取采购信息
        materials = self.extract_procurement_info(message)
        
        if not materials:
            return "请告诉我具体采购了什么原料，例如：\n'我采购了厚椰乳5L、椰子水3L，快递单号SF1234567890'"
        
        # 记录采购订单（待收货状态）
        results = []
        tracking_number = self.extract_tracking_number(message)
        
        for material, quantity_unit in materials.items():
            quantity, unit = self.db.parse_quantity_unit(quantity_unit)
            success, msg = self.db.record_procurement(
                material, quantity, 0.0, tracking_number, '待收货'
            )
            results.append(f"• {material}: {msg}")
        
        response = "📦 **采购订单记录完成**\n\n" + "\n".join(results)
        
        if tracking_number:
            response += f"\n\n📮 **物流信息**: {tracking_number}"
            response += "\n💡 **提醒**: 原料将在物流签收后自动入库"
        else:
            response += "\n\n💡 **提醒**: 请提供快递单号以便跟踪物流状态"
        
        return response
    
    def extract_procurement_info(self, message: str) -> Dict[str, str]:
        """提取采购信息"""
        materials = {}
        
        # 匹配 "原料名XXXml/kg/L" 的模式
        patterns = [
            r'([^，,、]+?)([0-9.]+)\s*(ml|l|L|毫升|升|g|kg|克|千克|公斤|个|只|张|片|包|袋)',
            r'([^，,、]+?)\s*([0-9.]+)\s*(ml|l|L|毫升|升|g|kg|克|千克|公斤|个|只|张|片|包|袋)'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, message)
            for material_name, quantity, unit in matches:
                material_name = material_name.strip()
                if material_name and not any(word in material_name for word in ['采购', '买了', '进货']):
                    materials[material_name] = f"{quantity}{unit}"
        
        return materials
    
    def is_sales_command(self, message: str) -> bool:
        """判断是否是销售指令"""
        keywords = ['卖了', '销售', '售出', '出货']
        return any(keyword in message for keyword in keywords)
    
    def handle_sales(self, message: str) -> str:
        """处理销售指令"""
        # 提取销售信息
        sales_info = self.extract_sales_info(message)
        
        if not sales_info:
            return "请告诉我具体销售了什么产品，例如：\n'今天卖了生椰拿铁中杯3杯、大杯2杯'"
        
        results = []
        total_amount = 0
        
        for sku_name, quantity in sales_info.items():
            success, msg = self.db.record_sale(sku_name, quantity)
            if success:
                sku_info = self.db.get_sku_info(sku_name)
                if sku_info:
                    amount = sku_info['price'] * quantity
                    total_amount += amount
            results.append(f"• {sku_name}: {msg}")
        
        response = "💰 **销售记录完成**\n\n" + "\n".join(results)
        if total_amount > 0:
            response += f"\n\n💵 总销售额：¥{total_amount:.2f}"
        
        # 显示剩余产能
        capacities = self.db.calculate_sku_capacity()
        if capacities:
            response += "\n\n🥤 **剩余产能**：\n"
            for sku_name, capacity in capacities.items():
                response += f"• {sku_name}: {capacity}杯\n"
        
        return response
    
    def extract_sales_info(self, message: str) -> Dict[str, int]:
        """提取销售信息"""
        sales = {}
        
        # 获取所有SKU名称用于匹配
        skus = self.db.list_all_skus()
        sku_names = [sku['sku_name'] for sku in skus]
        
        # 匹配销售数量
        for sku_name in sku_names:
            patterns = [
                f'{re.escape(sku_name)}([0-9]+)杯',
                f'{re.escape(sku_name)}([0-9]+)个',
                f'([0-9]+)杯{re.escape(sku_name)}',
                f'([0-9]+)个{re.escape(sku_name)}'
            ]
            
            for pattern in patterns:
                match = re.search(pattern, message)
                if match:
                    sales[sku_name] = int(match.group(1))
                    break
        
        return sales
    
    def is_query_command(self, message: str) -> bool:
        """判断是否是查询指令"""
        keywords = ['查看', '查询', '库存', '状态', '情况', '多少', '产能']
        return any(keyword in message for keyword in keywords)
    
    def handle_query(self, message: str) -> str:
        """处理查询指令"""
        inventory_status = self.db.get_inventory_status()
        
        response = "📊 **库存状态总览**\n\n"
        
        # 原料库存
        response += "🧪 **原料库存**：\n"
        for material in inventory_status['materials']:
            status_icon = "⚠️" if material['status'] == '⚠️警告' else "✅"
            response += f"{status_icon} {material['name']}: {material['stock']}{material['unit']}\n"
        
        # 低库存预警
        if inventory_status['low_stock_materials']:
            response += "\n⚠️ **库存预警**：\n"
            for material in inventory_status['low_stock_materials']:
                response += f"🔴 {material['name']}: {material['stock']}{material['unit']} (低于{material['threshold']})\n"
        
        # SKU产能
        response += "\n🥤 **产品产能**：\n"
        for sku_name, capacity in inventory_status['sku_capacities'].items():
            capacity_icon = "🔴" if capacity == 0 else "✅" if capacity >= 10 else "⚠️"
            response += f"{capacity_icon} {sku_name}: {capacity}杯\n"
        
        return response
    
    def is_help_command(self, message: str) -> bool:
        """判断是否是帮助指令"""
        keywords = ['帮助', 'help', '使用', '指南', '怎么']
        return any(keyword in message.lower() for keyword in keywords)
    
    def get_help_message(self) -> str:
        """获取帮助信息"""
        return """🥤 **宝宝AI助手使用指南**

📝 **创建SKU产品**：
• "做一个生椰拿铁中杯，厚椰乳100ml、椰子水30ml、浓缩咖啡液40ml、牛奶50ml、糖浆5ml、冰块120g、400ml PET杯1个、杯盖1个、吸管1个，售价10元"

📦 **采购入库**：
• "我采购了厚椰乳5L、椰子水3L、咖啡豆2kg"
• "买了PET杯100个、杯盖200个"

💰 **销售出库**：
• "今天卖了生椰拿铁中杯3杯、大杯2杯"
• "销售了美式咖啡5杯"

🔍 **库存查询**：
• "查看库存情况"
• "现在能做多少杯奶茶？"

💡 **智能功能**：
• 自动计算每个SKU的可制作数量
• 原料库存预警提醒
• 销售自动扣减原料库存
• 每日销售盘点总结

随时问我任何问题！🤖✨"""
    
    def get_default_response(self, message: str) -> str:
        """默认回复"""
        return f"收到你的消息：{message}\n\n" \
               f"我可以帮你管理奶茶店的SKU和库存！\n" \
               f"发送'帮助'查看详细使用指南 📖"

    def handle_logistics_update(self, message: str) -> str:
        """处理物流更新"""
        tracking_number = self.extract_tracking_number(message)
        
        if not tracking_number:
            return "请提供快递单号，例如：'SF1234567890已签收'"
        
        if any(word in message for word in ['签收', '到货', '收到']):
            # 标记为已签收并入库
            success, updated_materials = self.db.process_delivery(tracking_number)
            
            if success:
                # 重新计算SKU产能
                capacities = self.db.calculate_sku_capacity()
                
                response = f"✅ **物流签收成功** (单号: {tracking_number})\n\n"
                response += "📦 **入库原料**:\n"
                for material in updated_materials:
                    response += f"• {material}\n"
                
                response += "\n🥤 **更新后的产能**：\n"
                for sku_name, capacity in capacities.items():
                    response += f"• {sku_name}: {capacity}杯\n"
                
                return response
            else:
                return f"❌ 未找到快递单号 {tracking_number} 的采购记录"
        else:
            return "请告诉我物流状态，例如：'SF1234567890已签收'"
    
    def extract_tracking_number(self, message: str) -> Optional[str]:
        """提取快递单号"""
        patterns = [
            r'([A-Z]{2}[0-9]{10,})',  # SF1234567890
            r'([0-9]{10,})',          # 纯数字单号
            r'单号[:：]\s*([A-Z0-9]+)',
            r'快递[:：]\s*([A-Z0-9]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, message)
            if match:
                return match.group(1)
        
        return None

# 测试函数
def test_beverage_system():
    """测试奶茶店系统"""
    assistant = BeverageAIAssistant()
    
    print("=== 宝宝AI助手测试 ===\n")
    
    # 测试创建SKU
    print("1. 创建生椰拿铁中杯")
    response = assistant.process_message(
        "做一个生椰拿铁中杯，厚椰乳100ml、椰子水30ml、浓缩咖啡液40ml、牛奶50ml、糖浆5ml、冰块120g、400ml PET杯1个、杯盖1个、吸管1个，售价10元"
    )
    print(response)
    print("\n" + "="*50 + "\n")
    
    # 测试采购
    print("2. 采购原料")
    response = assistant.process_message("我采购了厚椰乳5L、椰子水3L、浓缩咖啡液2L、牛奶10L、糖浆1L、冰块50kg、400ml PET杯100个、杯盖100个、吸管100个")
    print(response)
    print("\n" + "="*50 + "\n")
    
    # 测试销售
    print("3. 销售记录")
    response = assistant.process_message("今天卖了生椰拿铁中杯5杯")
    print(response)
    print("\n" + "="*50 + "\n")
    
    # 测试查询
    print("4. 查询库存")
    response = assistant.process_message("查看库存情况")
    print(response)

if __name__ == "__main__":
    test_beverage_system() 