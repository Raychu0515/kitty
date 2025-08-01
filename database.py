import sqlite3
import datetime
from typing import Dict, List, Optional, Tuple

class InventoryDatabase:
    """库存管理数据库类"""
    
    def __init__(self, db_path: str = 'inventory.db'):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """初始化数据库表结构"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # 配件库存表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS inventory (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    part_name TEXT UNIQUE NOT NULL,  -- 配件名称
                    current_stock INTEGER NOT NULL DEFAULT 0,  -- 当前库存
                    safety_stock INTEGER NOT NULL DEFAULT 50,  -- 安全库存
                    unit TEXT DEFAULT '个',  -- 单位
                    cost_price REAL DEFAULT 0.0,  -- 成本价
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 产品BOM表 (配件清单)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS bom_list (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_name TEXT NOT NULL,  -- 产品名称
                    part_name TEXT NOT NULL,     -- 配件名称
                    quantity INTEGER NOT NULL,    -- 每个产品需要的配件数量
                    FOREIGN KEY (part_name) REFERENCES inventory(part_name)
                )
            ''')
            
            # 销售记录表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sales_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_name TEXT NOT NULL,
                    quantity INTEGER NOT NULL,
                    sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    user_message TEXT,  -- 原始微信消息
                    parts_consumed TEXT  -- JSON格式的配件消耗记录
                )
            ''')
            
            # 采购记录表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS purchase_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    part_name TEXT NOT NULL,
                    quantity INTEGER NOT NULL,
                    tracking_number TEXT,  -- 物流单号
                    courier_company TEXT,  -- 快递公司
                    status TEXT DEFAULT 'pending',  -- pending/shipped/delivered
                    purchase_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    delivered_date TIMESTAMP NULL,
                    cost_total REAL DEFAULT 0.0
                )
            ''')
            
            # 库存变动日志表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS inventory_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    part_name TEXT NOT NULL,
                    change_type TEXT NOT NULL,  -- sale/purchase/adjustment
                    quantity_change INTEGER NOT NULL,  -- 正数为入库，负数为出库
                    before_stock INTEGER NOT NULL,
                    after_stock INTEGER NOT NULL,
                    reference_id INTEGER,  -- 关联的销售或采购记录ID
                    log_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    description TEXT
                )
            ''')
            
            # 产品售价表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS product_prices (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_name TEXT NOT NULL,
                    specification TEXT DEFAULT '',  -- 规格（如颜色、尺寸等）
                    selling_price REAL NOT NULL,  -- 售价
                    cost_price REAL DEFAULT 0.0,  -- 成本价（自动计算）
                    profit_margin REAL DEFAULT 0.0,  -- 利润率
                    is_active BOOLEAN DEFAULT 1,  -- 是否启用
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(product_name, specification)
                )
            ''')
            
            # 每日销售统计表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS daily_sales_stats (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    stat_date DATE UNIQUE,
                    total_revenue REAL DEFAULT 0.0,  -- 总收入
                    total_cost REAL DEFAULT 0.0,     -- 总成本
                    total_profit REAL DEFAULT 0.0,   -- 总利润
                    total_orders INTEGER DEFAULT 0,   -- 订单数
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.commit()
            print("✅ 数据库初始化完成")
    
    def add_inventory_item(self, part_name: str, current_stock: int = 0, 
                          safety_stock: int = 50, unit: str = '个', cost_price: float = 0.0):
        """添加库存配件"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            try:
                cursor.execute('''
                    INSERT INTO inventory (part_name, current_stock, safety_stock, unit, cost_price)
                    VALUES (?, ?, ?, ?, ?)
                ''', (part_name, current_stock, safety_stock, unit, cost_price))
                conn.commit()
                return True
            except sqlite3.IntegrityError:
                return False  # 配件已存在
    
    def add_bom_item(self, product_name: str, part_name: str, quantity: int):
        """添加产品配件清单（BOM）"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO bom_list (product_name, part_name, quantity)
                VALUES (?, ?, ?)
            ''', (product_name, part_name, quantity))
            conn.commit()
    
    def add_product_price(self, product_name: str, selling_price: float, specification: str = ""):
        """添加产品售价"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # 计算成本价
            cost_price = self.calculate_product_cost(product_name)
            profit_margin = ((selling_price - cost_price) / selling_price * 100) if selling_price > 0 else 0
            
            try:
                cursor.execute('''
                    INSERT OR REPLACE INTO product_prices 
                    (product_name, specification, selling_price, cost_price, profit_margin)
                    VALUES (?, ?, ?, ?, ?)
                ''', (product_name, specification, selling_price, cost_price, profit_margin))
                conn.commit()
                return True
            except Exception as e:
                print(f"添加产品售价失败: {e}")
                return False
    
    def calculate_product_cost(self, product_name: str) -> float:
        """计算产品成本价（基于BOM配件成本）"""
        bom_list = self.get_bom_for_product(product_name)
        total_cost = 0.0
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            for bom_item in bom_list:
                part_name = bom_item['part_name']
                quantity = bom_item['quantity']
                
                cursor.execute('SELECT cost_price FROM inventory WHERE part_name = ?', (part_name,))
                result = cursor.fetchone()
                if result:
                    part_cost = result[0] * quantity
                    total_cost += part_cost
        
        return round(total_cost, 2)
    
    def get_product_info(self, product_name: str, specification: str = "") -> Dict:
        """获取产品信息（含价格和成本）"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT selling_price, cost_price, profit_margin 
                FROM product_prices 
                WHERE product_name = ? AND specification = ?
            ''', (product_name, specification))
            result = cursor.fetchone()
            
            if result:
                return {
                    'product_name': product_name,
                    'specification': specification,
                    'selling_price': result[0],
                    'cost_price': result[1],
                    'profit_margin': result[2]
                }
            else:
                # 如果没有价格信息，返回基本成本
                cost_price = self.calculate_product_cost(product_name)
                return {
                    'product_name': product_name,
                    'specification': specification,
                    'selling_price': 0.0,
                    'cost_price': cost_price,
                    'profit_margin': 0.0
                }
    
    def get_bom_for_product(self, product_name: str) -> List[Dict]:
        """获取产品的配件清单"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT part_name, quantity FROM bom_list 
                WHERE product_name = ?
            ''', (product_name,))
            return [{'part_name': row[0], 'quantity': row[1]} for row in cursor.fetchall()]
    
    def update_stock(self, part_name: str, quantity_change: int, 
                    change_type: str, reference_id: int = None, description: str = ""):
        """更新库存并记录日志"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # 获取当前库存
            cursor.execute('SELECT current_stock FROM inventory WHERE part_name = ?', (part_name,))
            result = cursor.fetchone()
            if not result:
                return False, f"配件 '{part_name}' 不存在"
            
            before_stock = result[0]
            after_stock = before_stock + quantity_change
            
            if after_stock < 0:
                return False, f"库存不足！当前库存: {before_stock}, 需要: {abs(quantity_change)}"
            
            # 更新库存
            cursor.execute('''
                UPDATE inventory SET current_stock = ?, updated_at = CURRENT_TIMESTAMP
                WHERE part_name = ?
            ''', (after_stock, part_name))
            
            # 记录日志
            cursor.execute('''
                INSERT INTO inventory_logs 
                (part_name, change_type, quantity_change, before_stock, after_stock, reference_id, description)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (part_name, change_type, quantity_change, before_stock, after_stock, reference_id, description))
            
            conn.commit()
            return True, f"库存更新成功: {part_name} {before_stock}→{after_stock}"
    
    def get_inventory_status(self) -> List[Dict]:
        """获取所有库存状态"""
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
    
    def get_low_stock_alerts(self) -> List[Dict]:
        """获取低库存预警"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT part_name, current_stock, safety_stock, unit
                FROM inventory WHERE current_stock < safety_stock
            ''')
            return [{'part_name': row[0], 'current_stock': row[1], 
                    'safety_stock': row[2], 'unit': row[3]} for row in cursor.fetchall()]
    
    def record_sale(self, product_name: str, quantity: int, user_message: str, specification: str = "") -> Tuple[bool, str]:
        """记录销售并自动扣减配件库存"""
        bom_list = self.get_bom_for_product(product_name)
        if not bom_list:
            return False, f"产品 '{product_name}' 的配件清单未配置"
        
        # 获取产品价格信息
        product_info = self.get_product_info(product_name, specification)
        
        parts_consumed = []
        error_messages = []
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # 先检查所有配件库存是否足够
            for bom_item in bom_list:
                part_name = bom_item['part_name']
                needed_quantity = bom_item['quantity'] * quantity
                
                cursor.execute('SELECT current_stock FROM inventory WHERE part_name = ?', (part_name,))
                result = cursor.fetchone()
                if not result:
                    error_messages.append(f"配件 '{part_name}' 不存在")
                elif result[0] < needed_quantity:
                    error_messages.append(f"配件 '{part_name}' 库存不足！需要: {needed_quantity}, 现有: {result[0]}")
            
            if error_messages:
                return False, "\n".join(error_messages)
            
            # 记录销售（含价格和利润信息）
            total_revenue = product_info['selling_price'] * quantity
            total_cost = product_info['cost_price'] * quantity
            total_profit = total_revenue - total_cost
            
            cursor.execute('''
                INSERT INTO sales_records (product_name, quantity, user_message, parts_consumed)
                VALUES (?, ?, ?, ?)
            ''', (product_name, quantity, user_message, str(parts_consumed)))
            sale_id = cursor.lastrowid
            
            # 更新每日销售统计
            self.update_daily_stats(total_revenue, total_cost, total_profit, 1)
            
            # 扣减配件库存
            for bom_item in bom_list:
                part_name = bom_item['part_name']
                needed_quantity = bom_item['quantity'] * quantity
                
                success, message = self.update_stock(
                    part_name, -needed_quantity, 'sale', sale_id,
                    f"销售 {product_name} x{quantity}"
                )
                parts_consumed.append({
                    'part_name': part_name,
                    'quantity': needed_quantity
                })
            
            conn.commit()
            
        # 生成销售总结
        summary = f"✅ 销售记录成功：{product_name} x{quantity}\n"
        if product_info['selling_price'] > 0:
            summary += f"💰 销售额：¥{total_revenue:.2f} | 成本：¥{total_cost:.2f} | 利润：¥{total_profit:.2f}\n"
        summary += "📦 配件消耗：\n"
        for item in parts_consumed:
            summary += f"  • {item['part_name']} -{item['quantity']}个\n"
        
        # 检查低库存预警
        low_stock = self.get_low_stock_alerts()
        if low_stock:
            summary += "\n⚠️ 库存预警：\n"
            for item in low_stock:
                summary += f"  • {item['part_name']}: {item['current_stock']}/{item['safety_stock']} (需补货)\n"
        
        return True, summary
    
    def record_purchase(self, part_name: str, quantity: int, tracking_number: str = "", 
                       courier_company: str = "", cost_total: float = 0.0) -> Tuple[bool, str]:
        """记录采购订单"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO purchase_records 
                (part_name, quantity, tracking_number, courier_company, cost_total)
                VALUES (?, ?, ?, ?, ?)
            ''', (part_name, quantity, tracking_number, courier_company, cost_total))
            purchase_id = cursor.lastrowid
            conn.commit()
            
        message = f"✅ 采购记录成功：{part_name} x{quantity}"
        if tracking_number:
            message += f"\n📦 物流单号：{tracking_number}"
            if courier_company:
                message += f" ({courier_company})"
            message += "\n🚚 将自动追踪物流状态，到货后自动入库"
        
        return True, message
    
    def complete_purchase(self, tracking_number: str) -> Tuple[bool, str]:
        """完成采购入库（物流签收时调用）"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # 查找采购记录
            cursor.execute('''
                SELECT id, part_name, quantity FROM purchase_records 
                WHERE tracking_number = ? AND status = 'pending'
            ''', (tracking_number,))
            result = cursor.fetchone()
            
            if not result:
                return False, f"未找到单号 {tracking_number} 的待入库采购记录"
            
            purchase_id, part_name, quantity = result
            
            # 更新采购状态
            cursor.execute('''
                UPDATE purchase_records 
                SET status = 'delivered', delivered_date = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (purchase_id,))
            
            # 增加库存
            success, message = self.update_stock(
                part_name, quantity, 'purchase', purchase_id,
                f"采购入库 {tracking_number}"
            )
            
            conn.commit()
            
        if success:
            return True, f"🎉 采购入库完成：{part_name} +{quantity}个\n📦 单号：{tracking_number}"
        else:
            return False, message
    
    def update_daily_stats(self, revenue: float, cost: float, profit: float, orders: int):
        """更新每日销售统计"""
        today = datetime.datetime.now().date()
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO daily_sales_stats (stat_date, total_revenue, total_cost, total_profit, total_orders)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(stat_date) DO UPDATE SET
                total_revenue = total_revenue + ?,
                total_cost = total_cost + ?,
                total_profit = total_profit + ?,
                total_orders = total_orders + ?,
                updated_at = CURRENT_TIMESTAMP
            ''', (today, revenue, cost, profit, orders, revenue, cost, profit, orders))
            conn.commit()
    
    def get_daily_sales_report(self, date: str = None) -> Dict:
        """获取每日销售报表"""
        if not date:
            date = datetime.datetime.now().date()
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT total_revenue, total_cost, total_profit, total_orders
                FROM daily_sales_stats WHERE stat_date = ?
            ''', (date,))
            result = cursor.fetchone()
            
            if result:
                return {
                    'date': str(date),
                    'total_revenue': result[0],
                    'total_cost': result[1],
                    'total_profit': result[2],
                    'total_orders': result[3],
                    'profit_margin': (result[2] / result[0] * 100) if result[0] > 0 else 0
                }
            else:
                return {
                    'date': str(date),
                    'total_revenue': 0.0,
                    'total_cost': 0.0,
                    'total_profit': 0.0,
                    'total_orders': 0,
                    'profit_margin': 0.0
                }


def init_sample_data():
    """初始化示例数据"""
    db = InventoryDatabase()
    
    # 添加配件库存（含成本价）
    db.add_inventory_item("外壳", 200, 30, "个", 15.0)
    db.add_inventory_item("螺丝", 100, 50, "个", 0.5)
    db.add_inventory_item("包装盒", 150, 20, "个", 2.0)
    db.add_inventory_item("说明书", 80, 10, "份", 0.3)
    db.add_inventory_item("贴膜", 50, 10, "张", 3.0)
    
    # 添加产品BOM配件清单
    # 手机壳产品需要的配件
    db.add_bom_item("手机壳", "外壳", 1)
    db.add_bom_item("手机壳", "螺丝", 2)
    db.add_bom_item("手机壳", "包装盒", 1)
    db.add_bom_item("手机壳", "说明书", 1)
    
    # 手机支架产品
    db.add_bom_item("手机支架", "外壳", 1)
    db.add_bom_item("手机支架", "螺丝", 4)
    db.add_bom_item("手机支架", "包装盒", 1)
    
    # 手机套装（含贴膜）
    db.add_bom_item("手机套装", "外壳", 1)
    db.add_bom_item("手机套装", "螺丝", 2)
    db.add_bom_item("手机套装", "包装盒", 1)
    db.add_bom_item("手机套装", "说明书", 1)
    db.add_bom_item("手机套装", "贴膜", 1)
    
    # 添加产品售价（多规格支持）
    # 手机壳不同颜色规格
    db.add_product_price("手机壳", 39.9, "黑色")
    db.add_product_price("手机壳", 39.9, "白色") 
    db.add_product_price("手机壳", 45.9, "透明")
    
    # 手机支架
    db.add_product_price("手机支架", 29.9, "标准版")
    db.add_product_price("手机支架", 39.9, "升级版")
    
    # 手机套装
    db.add_product_price("手机套装", 59.9, "基础套装")
    db.add_product_price("手机套装", 69.9, "豪华套装")
    
    print("✅ 示例数据初始化完成")


if __name__ == "__main__":
    # 测试数据库功能
    init_sample_data()
    
    db = InventoryDatabase()
    
    # 测试销售
    print("\n=== 测试销售功能 ===")
    success, message = db.record_sale("手机壳", 3, "今天卖了3个手机壳")
    print(message)
    
    # 查看库存状态
    print("\n=== 当前库存状态 ===")
    inventory = db.get_inventory_status()
    for item in inventory:
        print(f"{item['part_name']}: {item['current_stock']}{item['unit']} {item['status']}")
    
    # 测试采购
    print("\n=== 测试采购功能 ===")
    success, message = db.record_purchase("螺丝", 50, "SF123456789", "顺丰")
    print(message) 