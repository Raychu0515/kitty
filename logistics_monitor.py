#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
物流监控服务
支持定时查询、状态推送、自动入库
"""

import schedule
import time
import threading
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from beverage_inventory import BeverageInventoryDB
from logistics_tracker import LogisticsTracker

class LogisticsMonitorService:
    """物流监控服务"""
    
    def __init__(self):
        self.db = BeverageInventoryDB()
        self.logistics_tracker = LogisticsTracker()
        self.is_running = False
        self.monitor_thread = None
        
        print("✅ 物流监控服务初始化完成")
    
    def start_monitoring(self):
        """启动物流监控服务"""
        if self.is_running:
            print("⚠️ 物流监控服务已经在运行")
            return
        
        self.is_running = True
        
        # 设置定时任务
        schedule.clear()
        
        # 每天早上8点推送在途材料报告
        schedule.every().day.at("08:00").do(self.send_daily_logistics_report)
        
        # 每小时检查一次物流状态更新
        schedule.every().hour.do(self.check_logistics_updates)
        
        # 每30分钟检查已签收但未处理的物流
        schedule.every(30).minutes.do(self.check_delivered_logistics)
        
        # 启动监控线程
        self.monitor_thread = threading.Thread(target=self._run_scheduler, daemon=True)
        self.monitor_thread.start()
        
        print("🚀 物流监控服务已启动")
        print("📅 定时任务:")
        print("  - 每天08:00推送在途材料报告")
        print("  - 每小时检查物流状态更新")
        print("  - 每30分钟检查已签收物流")
    
    def stop_monitoring(self):
        """停止物流监控服务"""
        self.is_running = False
        schedule.clear()
        print("🛑 物流监控服务已停止")
    
    def _run_scheduler(self):
        """运行定时任务调度器"""
        while self.is_running:
            try:
                schedule.run_pending()
                time.sleep(60)  # 每分钟检查一次
            except Exception as e:
                print(f"❌ 定时任务执行异常: {e}")
                time.sleep(60)
    
    def send_daily_logistics_report(self):
        """发送每日在途材料报告"""
        try:
            print("📊 生成每日物流报告...")
            
            # 获取在途物流
            in_transit_logistics = self.db.get_in_transit_logistics()
            
            if not in_transit_logistics:
                message = "📦 **每日物流报告**\n\n✅ 当前没有在途材料\n\n所有采购材料都已到货入库！"
            else:
                message = self.format_daily_logistics_report(in_transit_logistics)
            
            # 创建推送通知
            self.db.create_logistics_notification("daily_report", "daily_report", message)
            
            # 这里可以集成微信推送或其他通知方式
            print("📱 每日物流报告已生成")
            print(message)
            
        except Exception as e:
            print(f"❌ 生成每日物流报告失败: {e}")
    
    def format_daily_logistics_report(self, logistics_list: List[Dict]) -> str:
        """格式化每日物流报告"""
        report = "📦 **每日物流报告**\n\n"
        report += f"📅 报告时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
        report += f"📋 在途材料: {len(logistics_list)}项\n\n"
        
        # 按状态分组
        by_status = {}
        for item in logistics_list:
            status = item['current_status'] or '待查询'
            if status not in by_status:
                by_status[status] = []
            by_status[status].append(item)
        
        for status, items in by_status.items():
            report += f"🔸 **{status}** ({len(items)}项):\n"
            
            for item in items:
                report += f"• {item['material_name']} {item['quantity']}{item['unit']}\n"
                report += f"  📦 {item['tracking_number']} ({item['courier_company']})\n"
                if item['last_location']:
                    report += f"  📍 {item['last_location']}\n"
                report += "\n"
        
        report += "💡 **提醒**: 有材料到货请及时告诉我，我会自动更新库存！"
        
        return report
    
    def check_logistics_updates(self):
        """检查物流状态更新"""
        try:
            print("🔄 检查物流状态更新...")
            
            # 获取所有在途物流
            in_transit_logistics = self.db.get_in_transit_logistics()
            
            for item in in_transit_logistics:
                tracking_number = item['tracking_number']
                
                # 查询最新物流状态
                result = self.logistics_tracker.track_package(tracking_number)
                
                if result.get('success'):
                    current_status = result.get('status', '')
                    location = result.get('latest_info', {}).get('location', '')
                    traces = result.get('traces', [])
                    
                    # 检查状态是否有变化
                    if current_status != item['current_status']:
                        # 更新数据库状态
                        self.db.update_logistics_status(tracking_number, current_status, location, traces)
                        
                        # 创建状态变化通知
                        message = self.format_status_change_notification(item, current_status, location)
                        self.db.create_logistics_notification(tracking_number, "status_change", message)
                        
                        print(f"📱 物流状态变化: {tracking_number} -> {current_status}")
                
                # 避免API请求过于频繁
                time.sleep(1)
                
        except Exception as e:
            print(f"❌ 检查物流状态更新失败: {e}")
    
    def format_status_change_notification(self, item: Dict, new_status: str, location: str) -> str:
        """格式化状态变化通知"""
        message = f"📦 **物流状态更新**\n\n"
        message += f"🧪 材料: {item['material_name']} {item['quantity']}{item['unit']}\n"
        message += f"📋 单号: {item['tracking_number']}\n"
        message += f"🚚 快递: {item['courier_company']}\n"
        message += f"📍 状态: {item['current_status']} → {new_status}\n"
        
        if location:
            message += f"📍 位置: {location}\n"
        
        # 如果是签收状态，添加特别提醒
        if new_status in ['已签收', '已投递', '已收货']:
            message += f"\n🎉 **材料已到货！**\n"
            message += f"💡 请确认收货，我会自动更新库存"
        
        return message
    
    def check_delivered_logistics(self):
        """检查已签收但未处理的物流"""
        try:
            print("📦 检查已签收物流...")
            
            # 获取已签收但未处理的物流
            in_transit_logistics = self.db.get_in_transit_logistics()
            delivered_logistics = [item for item in in_transit_logistics 
                                 if item['is_delivered'] and not item['is_processed']]
            
            for item in delivered_logistics:
                tracking_number = item['tracking_number']
                
                # 自动处理入库
                success, msg = self.db.process_delivered_logistics(tracking_number)
                
                if success:
                    # 创建入库通知
                    message = self.format_delivery_notification(item, msg)
                    self.db.create_logistics_notification(tracking_number, "delivery_alert", message)
                    
                    print(f"✅ 自动入库: {tracking_number}")
                    print(message)
                
        except Exception as e:
            print(f"❌ 检查已签收物流失败: {e}")
    
    def format_delivery_notification(self, item: Dict, result_msg: str) -> str:
        """格式化到货入库通知"""
        message = f"🎉 **材料自动入库**\n\n"
        message += f"📦 {result_msg}\n"
        message += f"📋 单号: {item['tracking_number']}\n"
        message += f"🚚 快递: {item['courier_company']}\n\n"
        
        # 计算更新后的产能
        capacities = self.db.calculate_sku_capacity()
        if capacities:
            message += f"🥤 **更新后产能**:\n"
            for sku_name, capacity in list(capacities.items())[:5]:
                message += f"• {sku_name}: {capacity}杯\n"
        
        message += f"\n💡 库存已自动更新，可以继续制作产品啦！"
        
        return message
    
    def query_material_logistics(self, material_name: str) -> str:
        """查询特定材料的物流状态"""
        try:
            logistics_list = self.db.get_material_logistics(material_name)
            
            if not logistics_list:
                return f"📦 **{material_name}物流查询**\n\n暂无在途的{material_name}物流信息"
            
            return self.format_material_logistics_report(material_name, logistics_list)
            
        except Exception as e:
            return f"❌ 查询{material_name}物流失败: {str(e)}"
    
    def format_material_logistics_report(self, material_name: str, logistics_list: List[Dict]) -> str:
        """格式化材料物流报告"""
        report = f"📦 **{material_name}物流查询**\n\n"
        report += f"📋 在途数量: {len(logistics_list)}批次\n\n"
        
        for i, item in enumerate(logistics_list, 1):
            report += f"**批次{i}**: {item['quantity']}{item['unit']}\n"
            report += f"📋 单号: {item['tracking_number']}\n"
            report += f"🚚 快递: {item['courier_company']}\n"
            report += f"📍 状态: {item['current_status']}\n"
            
            if item['last_location']:
                report += f"📍 位置: {item['last_location']}\n"
            
            if item['traces']:
                report += f"📋 **最近轨迹** (最近3条):\n"
                for j, trace in enumerate(item['traces'], 1):
                    report += f"{j}. {trace['time']}\n"
                    report += f"   📍 {trace['location']}\n"
                    if len(trace['description']) < 100:  # 避免描述过长
                        report += f"   📝 {trace['description']}\n"
                    report += "\n"
            
            if item['is_delivered']:
                report += f"🎉 **已到货**，即将自动入库\n"
            
            report += "\n" + "-"*30 + "\n\n"
        
        return report
    
    def add_logistics_monitoring(self, tracking_number: str, courier_company: str, 
                               material_name: str, quantity: float, unit: str) -> Tuple[bool, str]:
        """添加物流监控"""
        # 记录到监控表
        success, msg = self.db.record_logistics_monitoring(
            tracking_number, courier_company, material_name, quantity, unit
        )
        
        if success:
            # 立即查询一次状态
            try:
                result = self.logistics_tracker.track_package(tracking_number)
                if result.get('success'):
                    status = result.get('status', '待查询')
                    location = result.get('latest_info', {}).get('location', '')
                    traces = result.get('traces', [])
                    
                    self.db.update_logistics_status(tracking_number, status, location, traces)
                    
                    return True, f"✅ 物流监控已启动: {tracking_number}\n📍 当前状态: {status}"
                else:
                    return True, f"✅ 物流监控已启动: {tracking_number}\n⏳ 等待物流信息更新"
            except:
                return True, f"✅ 物流监控已启动: {tracking_number}\n⏳ 等待物流信息更新"
        
        return success, msg

# 全局监控服务实例
monitor_service = LogisticsMonitorService()

def start_logistics_monitoring():
    """启动物流监控服务"""
    monitor_service.start_monitoring()

def stop_logistics_monitoring():
    """停止物流监控服务"""
    monitor_service.stop_monitoring()

def query_material_logistics(material_name: str) -> str:
    """查询材料物流状态"""
    return monitor_service.query_material_logistics(material_name)

def add_logistics_monitoring(tracking_number: str, courier_company: str, 
                           material_name: str, quantity: float, unit: str) -> Tuple[bool, str]:
    """添加物流监控"""
    return monitor_service.add_logistics_monitoring(tracking_number, courier_company, material_name, quantity, unit)

if __name__ == "__main__":
    # 测试模式
    print("🧪 物流监控服务测试模式")
    
    # 启动监控
    start_logistics_monitoring()
    
    try:
        # 保持运行
        while True:
            time.sleep(10)
    except KeyboardInterrupt:
        print("\n🛑 停止物流监控服务")
        stop_logistics_monitoring() 