from flask import Flask, request, jsonify
import os
import json
from datetime import datetime
from typing import Dict, Any
import hashlib
import xml.etree.ElementTree as ET
from wechatpy.enterprises import WeChatEnterprise
from wechatpy.enterprises.crypto import WeChatCrypto
from wechatpy.exceptions import InvalidSignatureException
from dotenv import load_dotenv

# 导入自定义模块
from database import InventoryDatabase, init_sample_data
from nlp_parser import NLPParser
from logistics_tracker import LogisticsTracker

# 加载环境变量
load_dotenv()

app = Flask(__name__)

class WeChatInventoryBot:
    """微信库存管理机器人"""
    
    def __init__(self):
        # 微信企业号配置
        self.corp_id = os.getenv('WECHAT_CORP_ID')
        self.corp_secret = os.getenv('WECHAT_CORP_SECRET') 
        self.agent_id = int(os.getenv('WECHAT_AGENT_ID', 0))
        
        # 初始化微信客户端
        if self.corp_id and self.corp_secret:
            self.wechat = WeChatEnterprise(self.corp_id, self.corp_secret)
        else:
            self.wechat = None
            print("⚠️ 微信配置未完成，使用测试模式")
        
        # 初始化核心模块
        self.db = InventoryDatabase()
        self.nlp_parser = NLPParser()
        self.logistics_tracker = LogisticsTracker()
        
        print("✅ 微信库存AI助手初始化完成")
    
    def verify_signature(self, signature: str, timestamp: str, nonce: str, echostr: str) -> str:
        """验证微信签名"""
        if not self.wechat:
            return echostr  # 测试模式直接返回
        
        token = "your_token_here"  # 在微信后台配置的Token
        tmp_list = [token, timestamp, nonce]
        tmp_list.sort()
        tmp_str = "".join(tmp_list)
        tmp_str = hashlib.sha1(tmp_str.encode('utf-8')).hexdigest()
        
        if tmp_str == signature:
            return echostr
        else:
            return ""
    
    def parse_wechat_message(self, xml_data: str) -> Dict[str, Any]:
        """解析微信XML消息"""
        try:
            root = ET.fromstring(xml_data)
            message = {
                'from_user': root.find('FromUserName').text,
                'to_user': root.find('ToUserName').text,
                'msg_type': root.find('MsgType').text,
                'content': root.find('Content').text if root.find('Content') is not None else '',
                'msg_id': root.find('MsgId').text if root.find('MsgId') is not None else '',
                'create_time': root.find('CreateTime').text
            }
            return message
        except Exception as e:
            print(f"解析微信消息失败: {e}")
            return {}
    
    def send_text_message(self, user_id: str, content: str) -> bool:
        """发送文本消息给用户"""
        if not self.wechat:
            # 测试模式：打印消息内容
            print(f"\n📱 发送给 {user_id}:")
            print(f"📝 {content}")
            return True
        
        try:
            client = self.wechat.client
            client.message.send_text(
                agent_id=self.agent_id,
                user_ids=[user_id],
                content=content
            )
            return True
        except Exception as e:
            print(f"发送微信消息失败: {e}")
            return False
    
    def process_inventory_command(self, user_message: str, user_id: str) -> str:
        """处理库存相关指令"""
        # 使用NLP解析用户消息
        parsed_command = self.nlp_parser.parse_message(user_message)
        
        if parsed_command.command_type == 'sale':
            # 处理销售指令
            success, message = self.db.record_sale(
                parsed_command.product_name, 
                parsed_command.quantity, 
                user_message
            )
            
            if success:
                # 添加友好的回复
                response = f"好的！已记录销售 😊\n\n{message}"
                
                # 检查是否有库存预警需要特别提醒
                if "⚠️" in message:
                    response += "\n\n💡 建议尽快补货哦～"
                
                return response
            else:
                return f"❌ 销售记录失败：\n{message}\n\n请检查产品配置是否正确"
        
        elif parsed_command.command_type == 'purchase':
            # 处理采购指令
            success, message = self.db.record_purchase(
                parsed_command.part_name,
                parsed_command.quantity,
                parsed_command.tracking_number,
                parsed_command.courier_company
            )
            
            if success:
                response = f"收到！采购记录已保存 📝\n\n{message}"
                
                # 如果有物流单号，立即查询一次状态
                if parsed_command.tracking_number:
                    logistics_success, logistics_message = self.logistics_tracker.check_and_update_purchase(
                        parsed_command.tracking_number, 
                        parsed_command.courier_company
                    )
                    if logistics_success:
                        response += f"\n\n🔍 物流状态查询：\n{logistics_message}"
                
                return response
            else:
                return f"❌ 采购记录失败：\n{message}"
        
        elif parsed_command.command_type == 'query':
            # 处理查询指令
            if parsed_command.part_name:
                # 查询特定配件库存
                inventory = self.db.get_inventory_status()
                for item in inventory:
                    if item['part_name'] == parsed_command.part_name:
                        status_emoji = "✅" if item['status'] == '✅正常' else "⚠️"
                        return f"📦 {item['part_name']} 库存查询：\n\n" \
                               f"• 当前库存：{item['current_stock']}{item['unit']}\n" \
                               f"• 安全库存：{item['safety_stock']}{item['unit']}\n" \
                               f"• 状态：{status_emoji} {item['status']}"
                
                return f"❓ 没有找到配件 '{parsed_command.part_name}' 的库存信息"
            
            else:
                # 查询所有库存
                inventory = self.db.get_inventory_status()
                if not inventory:
                    return "📦 库存为空，请先添加配件信息"
                
                response = "📊 **当前库存状态**\n\n"
                normal_count = 0
                warning_count = 0
                
                for item in inventory:
                    status_emoji = "✅" if item['status'] == '✅正常' else "⚠️"
                    response += f"{status_emoji} {item['part_name']}: {item['current_stock']}{item['unit']}"
                    
                    if item['status'] == '⚠️警告':
                        response += f" (低于安全值{item['safety_stock']})"
                        warning_count += 1
                    else:
                        normal_count += 1
                    
                    response += "\n"
                
                response += f"\n📈 统计：正常 {normal_count} 项，预警 {warning_count} 项"
                
                if warning_count > 0:
                    response += "\n\n💡 建议及时补充库存不足的配件"
                
                return response
        
        else:
            # 未识别的指令，提供帮助信息
            return self.get_help_message()
    
    def get_help_message(self) -> str:
        """获取帮助信息"""
        help_text = """🤖 **库存AI助手使用指南**

📝 **销售记录**：
• "今天卖了5个手机壳"
• "刚刚出货3个支架"

📦 **采购记录**：
• "买了100个螺丝，顺丰SF123456"
• "补货50个外壳"

🔍 **库存查询**：
• "螺丝还有多少？"
• "查看库存情况"

🚚 **物流追踪**：
• "查询SF123456物流"
• "在途货物"

💡 我会自动：
• 根据销售扣减配件库存
• 追踪物流并自动入库
• 发送库存预警提醒

有任何问题随时问我哦～ 😊"""
        
        return help_text
    
    def handle_special_commands(self, user_message: str) -> str:
        """处理特殊指令"""
        message_lower = user_message.lower().strip()
        
        # 物流查询指令
        if any(keyword in message_lower for keyword in ['物流', '快递', '追踪', '单号']):
            # 尝试提取单号进行查询
            import re
            tracking_patterns = [
                r'([A-Za-z]{2,4}\d{8,15})',  # 标准快递单号
                r'(\d{10,15})',  # 纯数字单号
            ]
            
            for pattern in tracking_patterns:
                match = re.search(pattern, user_message)
                if match:
                    tracking_number = match.group(1)
                    # 使用增强的物流查询功能，自动处理签收入库
                    return self.logistics_tracker.track_single_shipment(tracking_number, auto_process=True)
            
            # 如果没有具体单号，返回在途货物摘要
            return self.logistics_tracker.get_shipping_summary()
        
        # 帮助指令
        if any(keyword in message_lower for keyword in ['帮助', 'help', '使用', '指南', '怎么']):
            return self.get_help_message()
        
        # 问候语
        if any(keyword in message_lower for keyword in ['你好', 'hi', 'hello', '在吗']):
            return "你好！我是你的库存AI助手 🤖\n\n" \
                   "我可以帮你管理库存、记录销售、追踪物流哦～\n" \
                   "发送\"帮助\"查看使用指南 📖"
        
        return None
    
    def process_message(self, user_message: str, user_id: str) -> str:
        """处理用户消息的主入口"""
        if not user_message or not user_message.strip():
            return "请输入有效的消息内容 😊"
        
        user_message = user_message.strip()
        
        # 记录用户消息（可选）
        print(f"📨 收到来自 {user_id} 的消息: {user_message}")
        
        # 1. 先检查特殊指令
        special_response = self.handle_special_commands(user_message)
        if special_response:
            return special_response
        
        # 2. 处理库存相关指令
        return self.process_inventory_command(user_message, user_id)


# 创建全局机器人实例
bot = WeChatInventoryBot()

@app.route('/wechat', methods=['GET', 'POST'])
def wechat_handler():
    """微信消息处理端点"""
    if request.method == 'GET':
        # 微信验证
        signature = request.args.get('msg_signature', '')
        timestamp = request.args.get('timestamp', '')
        nonce = request.args.get('nonce', '')
        echostr = request.args.get('echostr', '')
        
        result = bot.verify_signature(signature, timestamp, nonce, echostr)
        return result
    
    elif request.method == 'POST':
        # 处理用户消息
        xml_data = request.get_data(as_text=True)
        
        # 解析消息
        message = bot.parse_wechat_message(xml_data)
        if not message:
            return 'error'
        
        # 处理文本消息
        if message.get('msg_type') == 'text':
            user_id = message.get('from_user', '')
            user_message = message.get('content', '')
            
            # 生成回复
            response = bot.process_message(user_message, user_id)
            
            # 发送回复
            success = bot.send_text_message(user_id, response)
            
            return 'success' if success else 'error'
        
        return 'success'

@app.route('/api/test', methods=['POST'])
def test_api():
    """测试API端点"""
    data = request.get_json()
    user_message = data.get('message', '')
    user_id = data.get('user_id', 'test_user')
    
    response = bot.process_message(user_message, user_id)
    
    return jsonify({
        'success': True,
        'user_message': user_message,
        'bot_response': response
    })

@app.route('/api/inventory', methods=['GET'])
def get_inventory():
    """获取库存状态API"""
    inventory = bot.db.get_inventory_status()
    low_stock = bot.db.get_low_stock_alerts()
    
    return jsonify({
        'success': True,
        'inventory': inventory,
        'low_stock_alerts': low_stock
    })

@app.route('/api/logistics', methods=['GET'])
def get_logistics():
    """获取物流状态API"""
    summary = bot.logistics_tracker.get_shipping_summary()
    
    return jsonify({
        'success': True,
        'logistics_summary': summary
    })

@app.route('/', methods=['GET'])
def index():
    """首页"""
    return """
    <h1>🤖 微信库存AI助手</h1>
    <p>✅ 服务正在运行中...</p>
    <h3>测试接口：</h3>
    <ul>
        <li><a href="/api/inventory">库存状态</a></li>
        <li><a href="/api/logistics">物流状态</a></li>
    </ul>
    <h3>功能特性：</h3>
    <ul>
        <li>🗣️ 自然语言理解销售和采购指令</li>
        <li>📦 自动计算BOM配件消耗</li>
        <li>🚚 物流追踪和自动入库</li>
        <li>⚠️ 库存预警提醒</li>
        <li>💬 微信企业号集成</li>
    </ul>
    """

if __name__ == '__main__':
    # 初始化示例数据（首次运行）
    try:
        init_sample_data()
        print("✅ 示例数据初始化完成")
    except Exception as e:
        print(f"⚠️ 示例数据初始化跳过: {e}")
    
    # 启动Flask应用
    port = int(os.getenv('FLASK_PORT', 5000))
    debug = os.getenv('DEBUG_MODE', 'True').lower() == 'true'
    
    print(f"🚀 启动微信库存AI助手服务...")
    print(f"📱 微信回调地址: http://your-domain.com/wechat")
    print(f"🌐 测试地址: http://localhost:{port}/api/test")
    
    app.run(host='0.0.0.0', port=port, debug=debug) 