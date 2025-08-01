import schedule
import time
import datetime
from typing import List, Dict
import os
from database import InventoryDatabase
from logistics_tracker import LogisticsTracker
from wechat_bot import WeChatInventoryBot

class InventoryScheduler:
    """库存管理定时任务调度器"""
    
    def __init__(self):
        self.db = InventoryDatabase()
        self.logistics_tracker = LogisticsTracker()
        # 使用已有的机器人实例进行消息推送
        self.bot = WeChatInventoryBot()
        
        print("✅ 定时任务调度器初始化完成")
    
    def send_daily_sales_report(self):
        """发送每日销售报表"""
        try:
            today = datetime.datetime.now().date()
            yesterday = today - datetime.timedelta(days=1)
            
            # 获取昨日销售数据
            report = self.db.get_daily_sales_report(str(yesterday))
            
            if report['total_orders'] > 0:
                message = f"📊 **{yesterday.strftime('%Y-%m-%d')} 销售日报**\n\n"
                message += f"💰 总销售额：¥{report['total_revenue']:.2f}\n"
                message += f"📦 总成本：¥{report['total_cost']:.2f}\n"
                message += f"💎 总利润：¥{report['total_profit']:.2f}\n"
                message += f"📈 利润率：{report['profit_margin']:.1f}%\n"
                message += f"🛒 订单数量：{report['total_orders']}单\n"
                message += f"📊 单均利润：¥{report['total_profit']/report['total_orders']:.2f}\n\n"
                
                # 添加库存预警
                low_stock = self.db.get_low_stock_alerts()
                if low_stock:
                    message += "⚠️ **库存预警**\n"
                    for item in low_stock:
                        message += f"  🔴 {item['part_name']}: {item['current_stock']}/{item['safety_stock']} {item['unit']}\n"
                    message += "\n💡 建议及时补货\n"
                else:
                    message += "✅ 所有配件库存充足\n"
                
                message += f"\n🕐 报表时间：{datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}"
                
            else:
                message = f"📊 **{yesterday.strftime('%Y-%m-%d')} 销售日报**\n\n"
                message += "📭 昨日无销售记录\n"
                message += "💡 今天加油哦！\n\n"
                message += f"🕐 报表时间：{datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}"
            
            # 发送给管理员（可配置多个用户ID）
            admin_users = os.getenv('ADMIN_USERS', 'admin').split(',')
            for user_id in admin_users:
                self.bot.send_text_message(user_id.strip(), message)
            
            print(f"✅ 每日销售报表已发送 ({yesterday})")
            
        except Exception as e:
            print(f"❌ 发送每日销售报表失败: {e}")
    
    def send_weekly_summary(self):
        """发送周销售汇总"""
        try:
            today = datetime.datetime.now().date()
            week_start = today - datetime.timedelta(days=7)
            
            # 计算一周内的总销售数据
            total_revenue = 0.0
            total_cost = 0.0
            total_profit = 0.0
            total_orders = 0
            
            for i in range(7):
                date = week_start + datetime.timedelta(days=i)
                daily_report = self.db.get_daily_sales_report(str(date))
                total_revenue += daily_report['total_revenue']
                total_cost += daily_report['total_cost']
                total_profit += daily_report['total_profit']
                total_orders += daily_report['total_orders']
            
            if total_orders > 0:
                profit_margin = (total_profit / total_revenue * 100) if total_revenue > 0 else 0
                avg_daily_revenue = total_revenue / 7
                
                message = f"📈 **周销售汇总** ({week_start} ~ {today - datetime.timedelta(days=1)})\n\n"
                message += f"💰 总销售额：¥{total_revenue:.2f}\n"
                message += f"💎 总利润：¥{total_profit:.2f}\n"
                message += f"📈 利润率：{profit_margin:.1f}%\n"
                message += f"🛒 总订单：{total_orders}单\n"
                message += f"📊 日均销售：¥{avg_daily_revenue:.2f}\n"
                message += f"💎 单均利润：¥{total_profit/total_orders:.2f}\n\n"
                message += "🎯 继续保持！"
                
            else:
                message = f"📈 **周销售汇总** ({week_start} ~ {today - datetime.timedelta(days=1)})\n\n"
                message += "📭 本周暂无销售记录\n"
                message += "💪 下周加油！"
            
            # 发送给管理员
            admin_users = os.getenv('ADMIN_USERS', 'admin').split(',')
            for user_id in admin_users:
                self.bot.send_text_message(user_id.strip(), message)
            
            print(f"✅ 周销售汇总已发送")
            
        except Exception as e:
            print(f"❌ 发送周销售汇总失败: {e}")
    
    def check_low_stock_alerts(self):
        """检查库存预警"""
        try:
            print(f"🔍 [{datetime.datetime.now().strftime('%H:%M:%S')}] 执行库存预警检查...")
            
            # 获取低库存配件
            low_stock_items = self.db.get_low_stock_alerts()
            
            if low_stock_items:
                # 构建预警消息
                alert_message = "⚠️ **库存预警提醒**\n\n"
                alert_message += f"🕐 检查时间：{datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
                
                urgent_count = 0  # 紧急补货（库存<安全值的50%）
                warning_count = 0  # 一般预警
                
                for item in low_stock_items:
                    current = item['current_stock']
                    safety = item['safety_stock']
                    
                    if current < safety * 0.5:  # 紧急预警
                        urgent_count += 1
                        alert_message += f"🚨 **{item['part_name']}**：{current}{item['unit']} (安全值:{safety})\n"
                        alert_message += f"   ⚡ 紧急补货！库存严重不足\n\n"
                    else:  # 一般预警
                        warning_count += 1
                        alert_message += f"⚠️ {item['part_name']}：{current}{item['unit']} (安全值:{safety})\n"
                        alert_message += f"   💡 建议及时补货\n\n"
                
                # 添加统计信息
                alert_message += f"📊 **统计**：紧急 {urgent_count} 项，预警 {warning_count} 项\n"
                
                if urgent_count > 0:
                    alert_message += "\n🔔 有紧急缺货项目，建议立即处理！"
                
                # 发送预警消息给管理员
                success = self.bot.send_text_message(os.getenv('ADMIN_USER_ID', 'test_admin'), alert_message)
                if success:
                    print(f"✅ 库存预警消息已发送 (紧急:{urgent_count}, 预警:{warning_count})")
                else:
                    print(f"❌ 库存预警消息发送失败")
            else:
                print("✅ 库存状态正常，无需预警")
                
        except Exception as e:
            print(f"❌ 库存预警检查失败: {e}")
    
    def check_logistics_updates(self):
        """检查物流更新"""
        try:
            print(f"🚚 [{datetime.datetime.now().strftime('%H:%M:%S')}] 执行物流状态检查...")
            
            # 监控所有在途货物
            monitoring_results = self.logistics_tracker.monitor_all_pending_shipments()
            
            if not monitoring_results:
                print("📦 当前没有在途货物需要监控")
                return
            
            # 统计结果
            delivered_items = []
            problem_items = []
            delayed_items = []
            
            for result in monitoring_results:
                message = result['message']
                tracking_number = result['tracking_number']
                part_name = result['part_name']
                quantity = result['quantity']
                
                # 检查是否有新到货
                if "🎉" in message and "入库完成" in message:
                    delivered_items.append({
                        'part_name': part_name,
                        'quantity': quantity,
                        'tracking_number': tracking_number
                    })
                
                # 检查问题件
                elif "⚠️" in message or "异常" in message:
                    problem_items.append({
                        'part_name': part_name,
                        'quantity': quantity,
                        'tracking_number': tracking_number,
                        'issue': message
                    })
                
                # 检查延迟件（超过预期时间仍未到货）
                # 这里可以根据快递公司和距离设置不同的预期时间
                # 暂时简化处理
            
            # 发送物流更新通知
            if delivered_items or problem_items:
                notification = self._build_logistics_notification(delivered_items, problem_items)
                success = self.bot.send_text_message(os.getenv('ADMIN_USER_ID', 'test_admin'), notification)
                if success:
                    print(f"✅ 物流更新通知已发送")
                else:
                    print(f"❌ 物流更新通知发送失败")
            else:
                print("📦 物流状态无变化")
                
        except Exception as e:
            print(f"❌ 物流状态检查失败: {e}")
    
    def _build_logistics_notification(self, delivered_items: List[Dict], problem_items: List[Dict]) -> str:
        """构建物流通知消息"""
        notification = "🚚 **物流状态更新**\n\n"
        notification += f"🕐 检查时间：{datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
        
        # 新到货物品
        if delivered_items:
            notification += "🎉 **新到货物品**：\n"
            for item in delivered_items:
                notification += f"✅ {item['part_name']} x{item['quantity']}个\n"
                notification += f"   📦 单号：{item['tracking_number']}\n"
                notification += f"   💾 已自动入库\n\n"
        
        # 问题件
        if problem_items:
            notification += "⚠️ **异常物流**：\n"
            for item in problem_items:
                notification += f"❌ {item['part_name']} x{item['quantity']}个\n"
                notification += f"   📦 单号：{item['tracking_number']}\n"
                notification += f"   🚨 建议联系快递公司处理\n\n"
        
        # 添加操作建议
        if delivered_items:
            notification += "💡 新货已入库，库存已自动更新\n"
        
        if problem_items:
            notification += "⚡ 请及时处理异常物流，避免影响库存补充\n"
        
        return notification
    
    def setup_schedules(self):
        """设置定时任务"""
        # 每日早上9点发送销售日报
        schedule.every().day.at("09:00").do(self.send_daily_sales_report)
        
        # 每周一早上9点发送周汇总
        schedule.every().monday.at("09:00").do(self.send_weekly_summary)
        
        # 每小时检查物流状态更新
        schedule.every().hour.do(self.check_logistics_updates)
        
        # 每天中午12点和下午6点检查库存预警
        schedule.every().day.at("12:00").do(self.check_low_stock_alerts)
        schedule.every().day.at("18:00").do(self.check_low_stock_alerts)
        
        print("⏰ 定时任务已设置:")
        print("  📊 每日9:00 - 销售日报")
        print("  📈 每周一9:00 - 周销售汇总")
        print("  🚚 每小时 - 物流状态更新")
        print("  ⚠️ 每日12:00&18:00 - 库存预警检查")
    
    def run(self):
        """运行调度器"""
        self.setup_schedules()
        
        print("🚀 定时任务调度器启动中...")
        print("按 Ctrl+C 停止")
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # 每分钟检查一次
        except KeyboardInterrupt:
            print("\n⏹️ 定时任务调度器已停止")

if __name__ == "__main__":
    scheduler = InventoryScheduler()
    scheduler.run() 