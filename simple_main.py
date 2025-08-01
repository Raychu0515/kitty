#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
微信库存AI助手 - 简化版主程序
支持基础的Web API和核心库存管理功能
"""

from flask import Flask, request, jsonify, render_template_string
import os
import sys
import json
from datetime import datetime
from dotenv import load_dotenv

# 导入核心模块
from database import InventoryDatabase, init_sample_data
from nlp_parser import NLPParser

# 加载环境变量
load_dotenv()

app = Flask(__name__)

class SimpleInventoryBot:
    """简化版库存AI助手"""
    
    def __init__(self):
        self.db = InventoryDatabase()
        self.nlp_parser = NLPParser()
        print("✅ 简化版库存AI助手初始化完成")
    
    def process_message(self, user_message: str, user_id: str = "user") -> str:
        """处理用户消息"""
        if not user_message or not user_message.strip():
            return "请输入有效的消息内容 😊"
        
        user_message = user_message.strip()
        print(f"📨 收到消息: {user_message}")
        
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
                response = f"好的！已记录销售 😊\n\n{message}"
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
        
        # 特殊指令处理
        message_lower = user_message.lower().strip()
        
        if any(keyword in message_lower for keyword in ['帮助', 'help', '使用', '指南']):
            return self.get_help_message()
        
        if any(keyword in message_lower for keyword in ['你好', 'hi', 'hello', '在吗']):
            return "你好！我是你的库存AI助手 🤖\n\n" \
                   "我可以帮你管理库存、记录销售、追踪配件哦～\n" \
                   "发送\"帮助\"查看使用指南 📖"
        
        # 未识别的指令
        return self.get_help_message()
    
    def get_help_message(self) -> str:
        """获取帮助信息"""
        return """🤖 **库存AI助手使用指南**

📝 **销售记录**：
• "今天卖了5个手机壳"
• "刚刚出货3个支架"

📦 **采购记录**：
• "买了100个螺丝"
• "补货50个外壳"

🔍 **库存查询**：
• "螺丝还有多少？"
• "查看库存情况"

💡 我会自动：
• 根据销售扣减配件库存
• 记录采购信息
• 发送库存预警提醒

有任何问题随时问我哦～ 😊"""

# 创建全局机器人实例
bot = SimpleInventoryBot()

@app.route('/')
def index():
    """首页"""
    return render_template_string("""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🤖 微信库存AI助手</title>
    <style>
        body { 
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            max-width: 800px; margin: 0 auto; padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white; min-height: 100vh;
        }
        .container { 
            background: rgba(255,255,255,0.1); 
            backdrop-filter: blur(10px);
            border-radius: 20px; padding: 30px; 
            box-shadow: 0 8px 32px rgba(0,0,0,0.1);
        }
        h1 { text-align: center; margin-bottom: 30px; font-size: 2.5em; }
        .status { 
            background: rgba(76, 175, 80, 0.2); 
            border-left: 4px solid #4CAF50;
            padding: 15px; margin: 20px 0; border-radius: 5px;
        }
        .feature-grid { 
            display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px; margin: 30px 0;
        }
        .feature-card {
            background: rgba(255,255,255,0.1);
            padding: 20px; border-radius: 15px;
            border: 1px solid rgba(255,255,255,0.2);
        }
        .test-section {
            background: rgba(255,255,255,0.1);
            padding: 20px; border-radius: 15px; margin: 20px 0;
        }
        .test-input { 
            width: 100%; padding: 12px; border: none; 
            border-radius: 8px; margin: 10px 0;
            background: rgba(255,255,255,0.9); color: #333;
        }
        .test-button {
            background: #4CAF50; color: white; border: none;
            padding: 12px 24px; border-radius: 8px; cursor: pointer;
            font-size: 16px; margin: 10px 5px 0 0;
        }
        .test-button:hover { background: #45a049; }
        .result { 
            background: rgba(0,0,0,0.2); padding: 15px; 
            border-radius: 8px; margin: 10px 0; white-space: pre-line;
            min-height: 100px; max-height: 300px; overflow-y: auto;
        }
        .api-section { margin: 20px 0; }
        .api-item { 
            background: rgba(255,255,255,0.05); 
            padding: 15px; margin: 10px 0; border-radius: 10px;
        }
        .footer { text-align: center; margin-top: 40px; opacity: 0.8; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🤖 微信库存AI助手</h1>
        
        <div class="status">
            <h3>✅ 服务状态：正常运行</h3>
            <p>🕐 启动时间：{{ datetime.now().strftime('%Y-%m-%d %H:%M:%S') }}</p>
            <p>🌐 访问地址：http://localhost:{{ port }}</p>
        </div>

        <div class="feature-grid">
            <div class="feature-card">
                <h3>🗣️ 自然语言交互</h3>
                <p>支持中文口语化指令，像聊天一样管理库存</p>
                <p><strong>示例：</strong>"今天卖了5个手机壳"</p>
            </div>
            <div class="feature-card">
                <h3>📦 智能库存管理</h3>
                <p>BOM配件清单自动计算，实时库存跟踪</p>
                <p><strong>示例：</strong>"螺丝还有多少？"</p>
            </div>
            <div class="feature-card">
                <h3>🚚 采购记录</h3>
                <p>记录采购信息，支持物流单号追踪</p>
                <p><strong>示例：</strong>"买了100个螺丝"</p>
            </div>
            <div class="feature-card">
                <h3>⚠️ 智能预警</h3>
                <p>自动检测库存不足，及时提醒补货</p>
                <p><strong>功能：</strong>低库存自动预警</p>
            </div>
        </div>

        <div class="test-section">
            <h3>🧪 在线测试</h3>
            <p>在下方输入框中输入指令，体验AI助手功能：</p>
            
            <input type="text" id="messageInput" class="test-input" 
                   placeholder="输入指令，如：今天卖了3个手机壳" 
                   onkeypress="if(event.key==='Enter') testMessage()">
            
            <div>
                <button class="test-button" onclick="testMessage()">发送消息</button>
                <button class="test-button" onclick="testSample('今天卖了3个手机壳')">测试销售</button>
                <button class="test-button" onclick="testSample('买了50个螺丝')">测试采购</button>
                <button class="test-button" onclick="testSample('库存查询')">查看库存</button>
            </div>
            
            <div id="testResult" class="result">在这里显示AI助手的回复...</div>
        </div>

        <div class="api-section">
            <h3>🔗 API接口</h3>
            <div class="api-item">
                <strong>POST /api/test</strong> - 测试消息处理
                <p>发送JSON: {"message": "今天卖了5个手机壳", "user_id": "test_user"}</p>
            </div>
            <div class="api-item">
                <strong>GET /api/inventory</strong> - 获取库存状态
                <p>返回当前所有配件的库存信息和预警状态</p>
            </div>
            <div class="api-item">
                <strong>GET /api/help</strong> - 获取使用帮助
                <p>返回详细的使用指南和示例指令</p>
            </div>
        </div>

        <div class="footer">
            <p>💝 专为女朋友打造的库存管理系统</p>
            <p>❤️ 让爱意在每一次库存更新中传递～</p>
        </div>
    </div>

    <script>
        function testMessage() {
            const input = document.getElementById('messageInput');
            const result = document.getElementById('testResult');
            const message = input.value.trim();
            
            if (!message) {
                result.textContent = '请输入测试消息';
                return;
            }
            
            result.textContent = '正在处理...';
            
            fetch('/api/test', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({message: message, user_id: 'web_user'})
            })
            .then(response => response.json())
            .then(data => {
                result.textContent = `用户: ${data.user_message}\\n\\nAI助手: ${data.bot_response}`;
            })
            .catch(error => {
                result.textContent = `请求失败: ${error}`;
            });
        }
        
        function testSample(message) {
            document.getElementById('messageInput').value = message;
            testMessage();
        }
    </script>
</body>
</html>
    """, datetime=datetime, port=os.getenv('FLASK_PORT', 5000))

@app.route('/api/test', methods=['POST'])
def test_api():
    """测试API端点"""
    try:
        data = request.get_json()
        user_message = data.get('message', '')
        user_id = data.get('user_id', 'test_user')
        
        response = bot.process_message(user_message, user_id)
        
        return jsonify({
            'success': True,
            'user_message': user_message,
            'bot_response': response,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/inventory', methods=['GET'])
def get_inventory():
    """获取库存状态API"""
    try:
        inventory = bot.db.get_inventory_status()
        low_stock = bot.db.get_low_stock_alerts()
        
        return jsonify({
            'success': True,
            'inventory': inventory,
            'low_stock_alerts': low_stock,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/help', methods=['GET'])
def get_help():
    """获取帮助信息API"""
    return jsonify({
        'success': True,
        'help_message': bot.get_help_message(),
        'examples': [
            "今天卖了5个手机壳",
            "买了100个螺丝，顺丰SF123456",
            "螺丝还有多少？",
            "查看库存情况"
        ]
    })

def main():
    """主函数"""
    print("🚀 启动简化版微信库存AI助手...")
    
    # 初始化示例数据
    try:
        init_sample_data()
        print("✅ 示例数据初始化完成")
    except Exception as e:
        print(f"⚠️ 示例数据初始化跳过: {e}")
    
    # 启动参数
    port = int(os.getenv('FLASK_PORT', 5000))
    debug = os.getenv('DEBUG_MODE', 'True').lower() == 'true'
    
    print(f"🌐 服务地址: http://localhost:{port}")
    print(f"🧪 测试页面: http://localhost:{port}")
    print(f"📡 API接口: http://localhost:{port}/api/test")
    print("="*60)
    print("💡 使用示例:")
    print('  curl -X POST http://localhost:5000/api/test \\')
    print('    -H "Content-Type: application/json" \\')
    print('    -d \'{"message": "今天卖了3个手机壳", "user_id": "test"}\'')
    print("="*60)
    
    app.run(host='0.0.0.0', port=port, debug=debug)

if __name__ == '__main__':
    main() 