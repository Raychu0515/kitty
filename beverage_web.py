#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
宝宝AI助手 - Web版本
支持通过网页对话管理SKU、库存、销售
"""

from flask import Flask, render_template_string, request, jsonify
from beverage_ai_enhanced import EnhancedBeverageAI  # 使用增强版AI
import json

app = Flask(__name__)

# 创建增强版AI助手实例
assistant = EnhancedBeverageAI()

# HTML模板
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🥤 宝宝AI助手</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 50%, #fecfef 100%);
            min-height: 100vh;
            display: flex;
            flex-direction: column;
        }

        .header {
            background: rgba(255, 255, 255, 0.9);
            backdrop-filter: blur(10px);
            padding: 20px;
            text-align: center;
            box-shadow: 0 2px 20px rgba(0,0,0,0.1);
        }

        .header h1 {
            color: #333;
            font-size: 2rem;
            margin-bottom: 10px;
        }

        .header p {
            color: #666;
            font-size: 1.1rem;
        }

        .container {
            flex: 1;
            max-width: 800px;
            margin: 20px auto;
            padding: 0 20px;
            display: flex;
            flex-direction: column;
        }

        .chat-container {
            flex: 1;
            background: white;
            border-radius: 20px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.1);
            display: flex;
            flex-direction: column;
            overflow: hidden;
        }

        .chat-messages {
            flex: 1;
            padding: 20px;
            overflow-y: auto;
            max-height: 500px;
        }

        .message {
            margin-bottom: 20px;
            padding: 15px 20px;
            border-radius: 15px;
            max-width: 80%;
            line-height: 1.5;
        }

        .message.user {
            background: linear-gradient(135deg, #ff9a9e, #fecfef);
            color: white;
            margin-left: auto;
            border-bottom-right-radius: 5px;
        }

        .message.assistant {
            background: #f8f9fa;
            color: #333;
            border: 1px solid #e9ecef;
            border-bottom-left-radius: 5px;
        }

        .message-time {
            font-size: 0.8rem;
            opacity: 0.7;
            margin-top: 8px;
        }

        .input-container {
            padding: 20px;
            border-top: 1px solid #e9ecef;
            background: #f8f9fa;
        }

        .input-group {
            display: flex;
            gap: 10px;
        }

        .message-input {
            flex: 1;
            padding: 15px 20px;
            border: 2px solid #e9ecef;
            border-radius: 25px;
            font-size: 16px;
            outline: none;
            transition: border-color 0.3s;
        }

        .message-input:focus {
            border-color: #ff9a9e;
        }

        .send-button {
            padding: 15px 30px;
            background: linear-gradient(135deg, #ff9a9e, #fecfef);
            color: white;
            border: none;
            border-radius: 25px;
            font-size: 16px;
            cursor: pointer;
            transition: transform 0.2s;
        }

        .send-button:hover {
            transform: translateY(-2px);
        }

        .send-button:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            transform: none;
        }

        .quick-actions {
            display: flex;
            gap: 10px;
            margin-bottom: 15px;
            flex-wrap: wrap;
        }

        .quick-btn {
            padding: 8px 16px;
            background: rgba(255, 154, 158, 0.1);
            border: 1px solid rgba(255, 154, 158, 0.3);
            border-radius: 20px;
            font-size: 14px;
            cursor: pointer;
            transition: all 0.3s;
        }

        .quick-btn:hover {
            background: rgba(255, 154, 158, 0.2);
            border-color: rgba(255, 154, 158, 0.5);
        }

        .loading {
            display: none;
            text-align: center;
            padding: 20px;
            color: #666;
        }

        .loading.show {
            display: block;
        }

        @media (max-width: 768px) {
            .container {
                margin: 10px auto;
                padding: 0 10px;
            }

            .message {
                max-width: 90%;
            }

            .quick-actions {
                justify-content: center;
            }
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>🥤 宝宝AI助手</h1>
        <p>智能SKU管理 · 库存控制 · 销售记录</p>
    </div>

    <div class="container">
        <div class="chat-container">
            <div class="chat-messages" id="chatMessages">
                <div class="message assistant">
                    <div>汪汪汪~主人！我是你的宝宝AI助手 🤖</div>
                    <div>我可以帮你：</div>
                    <div>• 📝 创建SKU产品和配方</div>
                    <div>• 📦 管理原料采购入库</div>
                    <div>• 💰 记录销售和自动扣库存</div>
                    <div>• 📊 查询库存状态和产能</div>
                    <div>• ⚠️ 库存预警提醒</div>
                    <div class="message-time">系统消息</div>
                </div>
            </div>

            <div class="input-container">
                <div class="quick-actions">
                    <button class="quick-btn" onclick="sendQuickMessage('帮助')">📖 使用帮助</button>
                    <button class="quick-btn" onclick="sendQuickMessage('查看库存情况')">📊 查看库存</button>
                    <button class="quick-btn" onclick="sendQuickMessage('做一个美式咖啡，浓缩咖啡液60ml，热水180ml，纸杯1个，杯盖1个，售价8元')">☕ 创建SKU示例</button>
                </div>
                
                <div class="input-group">
                    <input type="text" 
                           id="messageInput" 
                           class="message-input" 
                           placeholder="主人告诉我你想对我做点什么呢..." 
                           onkeypress="if(event.key==='Enter' && !event.shiftKey) {event.preventDefault(); sendMessage();}">
                    <button id="sendButton" class="send-button" onclick="sendMessage()">发送</button>
                </div>
            </div>

            <div class="loading" id="loading">
                <div>AI正在思考中... 🤔</div>
            </div>
        </div>
    </div>

    <script>
        // 发送消息
        async function sendMessage() {
            const input = document.getElementById('messageInput');
            const message = input.value.trim();
            
            if (!message) return;

            // 显示用户消息
            addMessage(message, 'user');
            input.value = '';

            // 显示加载状态
            showLoading(true);
            
            try {
                const response = await fetch('/chat', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        message: message,
                        user_id: 'web_user'
                    })
                });

                const data = await response.json();
                
                if (data.success) {
                    addMessage(data.response, 'assistant');
                } else {
                    addMessage('抱歉，处理消息时出现错误：' + (data.error || '未知错误'), 'assistant');
                }
            } catch (error) {
                addMessage('网络连接失败，请检查服务器状态', 'assistant');
                console.error('Error:', error);
            } finally {
                showLoading(false);
            }
        }

        // 发送快捷消息
        function sendQuickMessage(message) {
            document.getElementById('messageInput').value = message;
            sendMessage();
        }

        // 添加消息到聊天界面
        function addMessage(text, type) {
            const messagesContainer = document.getElementById('chatMessages');
            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${type}`;
            
            const now = new Date().toLocaleTimeString();
            messageDiv.innerHTML = `
                <div>${text.replace(/\\n/g, '<br>')}</div>
                <div class="message-time">${now}</div>
            `;
            
            messagesContainer.appendChild(messageDiv);
            messagesContainer.scrollTop = messagesContainer.scrollHeight;
        }

        // 显示/隐藏加载状态
        function showLoading(show) {
            const loading = document.getElementById('loading');
            const sendButton = document.getElementById('sendButton');
            const messageInput = document.getElementById('messageInput');
            
            if (show) {
                loading.classList.add('show');
                sendButton.disabled = true;
                messageInput.disabled = true;
                sendButton.textContent = '思考中...';
            } else {
                loading.classList.remove('show');
                sendButton.disabled = false;
                messageInput.disabled = false;
                sendButton.textContent = '发送';
            }
        }

        // 页面加载完成后聚焦输入框
        document.addEventListener('DOMContentLoaded', function() {
            document.getElementById('messageInput').focus();
        });
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    """首页"""
    return render_template_string(HTML_TEMPLATE)

@app.route('/chat', methods=['POST'])
def chat():
    """处理聊天消息"""
    try:
        data = request.get_json()
        user_message = data.get('message', '')
        user_id = data.get('user_id', 'web_user')
        
        if not user_message:
            return jsonify({'success': False, 'error': '消息不能为空'})
        
        # 处理消息
        response = assistant.process_message(user_message, user_id)
        
        return jsonify({
            'success': True,
            'response': response,
            'user_message': user_message
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/api/inventory')
def get_inventory():
    """获取库存状态API"""
    try:
        inventory_status = assistant.db.get_inventory_status()
        return jsonify({
            'success': True,
            'data': inventory_status
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/api/skus')
def get_skus():
    """获取所有SKU列表"""
    try:
        skus = assistant.db.list_all_skus()
        return jsonify({
            'success': True,
            'data': skus
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

if __name__ == '__main__':
    print("🚀 启动Web服务...")
    print("📱 访问地址: http://localhost:5003")
    print("💡 支持完整的SKU对话管理")
    
    app.run(host='0.0.0.0', port=5003, debug=True) 