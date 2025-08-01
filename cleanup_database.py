#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据库清理工具
解决SKU数据不一致问题
"""

import sqlite3
import os

def cleanup_database(db_path='beverage_inventory.db'):
    """清理数据库，解决数据不一致问题"""
    
    if not os.path.exists(db_path):
        print(f"❌ 数据库文件不存在: {db_path}")
        return
    
    try:
        with sqlite3.connect(db_path) as conn:
            cursor = conn.cursor()
            
            print("🔧 开始清理数据库...")
            
            # 1. 检查当前SKU状态
            cursor.execute('SELECT sku_name, price FROM skus')
            current_skus = cursor.fetchall()
            print(f"📋 当前SKU数量: {len(current_skus)}")
            for sku in current_skus:
                print(f"   • {sku[0]} - ¥{sku[1]}")
            
            # 2. 检查孤立的配方记录
            cursor.execute('''
                SELECT DISTINCT sr.sku_name 
                FROM sku_recipes sr 
                LEFT JOIN skus s ON sr.sku_name = s.sku_name 
                WHERE s.sku_name IS NULL
            ''')
            orphaned_recipes = cursor.fetchall()
            
            if orphaned_recipes:
                print(f"\n🧹 发现 {len(orphaned_recipes)} 个孤立的配方记录:")
                for recipe in orphaned_recipes:
                    print(f"   • {recipe[0]}")
                
                # 删除孤立的配方记录
                cursor.execute('''
                    DELETE FROM sku_recipes 
                    WHERE sku_name NOT IN (SELECT sku_name FROM skus)
                ''')
                print("✅ 已清理孤立的配方记录")
            
            # 3. 检查孤立的库存记录
            cursor.execute('''
                SELECT DISTINCT si.sku_name 
                FROM sku_inventory si 
                LEFT JOIN skus s ON si.sku_name = s.sku_name 
                WHERE s.sku_name IS NULL
            ''')
            orphaned_inventory = cursor.fetchall()
            
            if orphaned_inventory:
                print(f"\n🧹 发现 {len(orphaned_inventory)} 个孤立的库存记录:")
                for inv in orphaned_inventory:
                    print(f"   • {inv[0]}")
                
                # 删除孤立的库存记录
                cursor.execute('''
                    DELETE FROM sku_inventory 
                    WHERE sku_name NOT IN (SELECT sku_name FROM skus)
                ''')
                print("✅ 已清理孤立的库存记录")
            
            # 4. 检查重复的原料记录
            cursor.execute('''
                SELECT material_name, COUNT(*) as count 
                FROM materials 
                GROUP BY material_name 
                HAVING COUNT(*) > 1
            ''')
            duplicate_materials = cursor.fetchall()
            
            if duplicate_materials:
                print(f"\n🧹 发现 {len(duplicate_materials)} 个重复的原料记录:")
                for material in duplicate_materials:
                    print(f"   • {material[0]} (重复 {material[1]} 次)")
                
                # 保留第一个，删除重复的
                for material_name, _ in duplicate_materials:
                    cursor.execute('''
                        DELETE FROM materials 
                        WHERE material_name = ? AND id NOT IN (
                            SELECT MIN(id) FROM materials WHERE material_name = ?
                        )
                    ''', (material_name, material_name))
                print("✅ 已清理重复的原料记录")
            
            # 5. 清理无效的原料记录（库存为0且没有在配方中使用的）
            cursor.execute('''
                SELECT m.material_name 
                FROM materials m 
                LEFT JOIN sku_recipes sr ON m.material_name = sr.material_name 
                WHERE m.current_stock = 0 AND sr.material_name IS NULL
                AND m.material_name LIKE '%:%' OR m.material_name = '4'
            ''')
            invalid_materials = cursor.fetchall()
            
            if invalid_materials:
                print(f"\n🧹 发现 {len(invalid_materials)} 个无效的原料记录:")
                for material in invalid_materials:
                    print(f"   • {material[0]}")
                
                # 删除无效原料
                for material_name, in invalid_materials:
                    cursor.execute('DELETE FROM materials WHERE material_name = ?', (material_name,))
                print("✅ 已清理无效的原料记录")
            
            conn.commit()
            
            print("\n✅ 数据库清理完成!")
            
            # 6. 显示清理后的状态
            cursor.execute('SELECT COUNT(*) FROM skus')
            sku_count = cursor.fetchone()[0]
            
            cursor.execute('SELECT COUNT(*) FROM sku_recipes')
            recipe_count = cursor.fetchone()[0]
            
            cursor.execute('SELECT COUNT(*) FROM materials')
            material_count = cursor.fetchone()[0]
            
            print(f"\n📊 清理后统计:")
            print(f"   • SKU数量: {sku_count}")
            print(f"   • 配方记录: {recipe_count}")
            print(f"   • 原料数量: {material_count}")
            
    except Exception as e:
        print(f"❌ 清理失败: {e}")

def reset_database(db_path='beverage_inventory.db'):
    """重置数据库（慎用！）"""
    
    if not os.path.exists(db_path):
        print(f"❌ 数据库文件不存在: {db_path}")
        return
    
    confirm = input("⚠️ 警告：这将删除所有数据！确认重置数据库吗？(输入 'YES' 确认): ")
    if confirm != 'YES':
        print("❌ 操作已取消")
        return
    
    try:
        with sqlite3.connect(db_path) as conn:
            cursor = conn.cursor()
            
            print("🔥 重置数据库...")
            
            # 删除所有数据
            tables = ['sales_records', 'sku_inventory', 'sku_recipes', 'skus', 
                     'procurement_records', 'materials', 'daily_sales_stats']
            
            for table in tables:
                cursor.execute(f'DELETE FROM {table}')
                print(f"   • 清空表 {table}")
            
            conn.commit()
            
            print("✅ 数据库重置完成！")
            
    except Exception as e:
        print(f"❌ 重置失败: {e}")

if __name__ == "__main__":
    print("🛠️ 数据库清理工具")
    print("1. 清理数据库")
    print("2. 重置数据库")
    
    choice = input("请选择操作 (1/2): ").strip()
    
    if choice == '1':
        cleanup_database()
    elif choice == '2':
        reset_database()
    else:
        print("❌ 无效选择") 