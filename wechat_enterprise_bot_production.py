#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
企业微信机器人接入 - 生产环境配置
为主人的拼多多店铺提供企业微信支持
"""

import json
import hashlib
import time
from flask import Flask, request, jsonify
from beverage_ai_enhanced import EnhancedBeverageAI
from logistics_monitor import start_logistics_monitoring

app = Flask(__name__)

# 企业微信配置 - 生产环境
WECHAT_CONFIG = {
    'corp_id': 'wwbfd5a1f4d6ce606f',           # 主人的企业ID
    'agent_id': '1000002',                     # 主人的应用ID
    'secret': 'WDBzJEWbKoSEl4RCeP8oEMl7PpWbAKEpDXWXSSTygGk',  # 主人的应用密钥
    'token': 'NbBRXlPkvpM8vkr9NI',            # 主人的回调Token
    'encoding_aes_key': 'f99u8ZtnR9fXaTDZxzG7riT7d987HSswgJ2uosCwqTF'  # 主人的回调加密密钥
}

# 初始化AI助手
ai_assistant = EnhancedBeverageAI()

# 启动物流监控服务
try:
    start_logistics_monitoring()
    print("✅ 物流监控服务已启动")
except Exception as e:
    print(f"⚠️ 物流监控服务启动失败: {e}")

class WeChatEnterprise:
    """企业微信机器人"""
    
    def __init__(self, config):
        self.corp_id = config['corp_id']
        self.agent_id = config['agent_id']
        self.secret = config['secret']
        self.token = config['token']
        self.encoding_aes_key = config['encoding_aes_key']
        self.access_token = None
        self.token_expires = 0
    
    def verify_signature(self, signature, timestamp, nonce, echo_str=None):
        """验证企业微信回调签名"""
        try:
            tmp_list = [self.token, timestamp, nonce]
            if echo_str:
                tmp_list.append(echo_str)
            tmp_list.sort()
            tmp_str = ''.join(tmp_list)
            hash_str = hashlib.sha1(tmp_str.encode('utf-8')).hexdigest()
            print(f"🔐 验证签名: 计算={hash_str}, 接收={signature}")
            return hash_str == signature
        except Exception as e:
            print(f"❌ 签名验证失败: {e}")
            return False
    
    def get_access_token(self):
        """获取访问令牌"""
        import requests
        
        # 检查token是否过期
        if self.access_token and time.time() < self.token_expires:
            return self.access_token
        
        try:
            url = f"https://qyapi.weixin.qq.com/cgi-bin/gettoken"
            params = {
                'corpid': self.corp_id,
                'corpsecret': self.secret
            }
            
            print(f"🔑 获取access_token: {url}")
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            if data.get('errcode') == 0:
                self.access_token = data['access_token']
                self.token_expires = time.time() + data['expires_in'] - 300  # 提前5分钟过期
                print(f"✅ access_token获取成功")
                return self.access_token
            else:
                print(f"❌ 获取access_token失败: {data}")
                return None
                
        except Exception as e:
            print(f"❌ 获取access_token异常: {e}")
            return None
    
    def send_message(self, user_id, message):
        """发送消息给用户"""
        import requests
        
        access_token = self.get_access_token()
        if not access_token:
            return False
        
        try:
            url = f"https://qyapi.weixin.qq.com/cgi-bin/message/send?access_token={access_token}"
            
            data = {
                "touser": user_id,
                "msgtype": "text",
                "agentid": self.agent_id,
                "text": {
                    "content": message
                }
            }
            
            print(f"📤 发送消息到: {user_id}")
            response = requests.post(url, json=data, timeout=10)
            result = response.json()
            
            if result.get('errcode') == 0:
                print(f"✅ 消息发送成功: {user_id}")
                return True
            else:
                print(f"❌ 消息发送失败: {result}")
                return False
                
        except Exception as e:
            print(f"❌ 发送消息异常: {e}")
            return False

# 初始化企业微信机器人
wechat_bot = WeChatEnterprise(WECHAT_CONFIG)

@app.route('/wechat', methods=['GET', 'POST'])
def wechat_callback():
    """企业微信回调处理"""
    
    if request.method == 'GET':
        # 验证回调URL
        signature = request.args.get('msg_signature', '')
        timestamp = request.args.get('timestamp', '')
        nonce = request.args.get('nonce', '')
        echostr = request.args.get('echostr', '')
        
        print(f"📥 收到URL验证请求:")
        print(f"   signature: {signature}")
        print(f"   timestamp: {timestamp}")
        print(f"   nonce: {nonce}")
        print(f"   echostr: {echostr}")
        
        if wechat_bot.verify_signature(signature, timestamp, nonce, echostr):
            print("✅ 企业微信回调URL验证成功")
            return echostr
        else:
            print("❌ 企业微信回调URL验证失败")
            return "验证失败", 403
    
    elif request.method == 'POST':
        # 处理消息
        try:
            print(f"📱 收到POST消息")
            
            # 获取原始数据
            raw_data = request.get_data()
            print(f"📦 原始数据: {raw_data}")
            
            # 尝试解析JSON
            try:
                data = request.get_json()
                print(f"📋 解析数据: {data}")
            except:
                print("⚠️ 无法解析JSON，可能需要解密")
                return jsonify({"errcode": 0})
            
            if not data:
                print("⚠️ 数据为空")
                return jsonify({"errcode": 0})
            
            # 提取用户消息信息
            user_id = data.get('FromUserName', '')
            message_content = data.get('Content', '')
            msg_type = data.get('MsgType', '')
            
            print(f"👤 用户ID: {user_id}")
            print(f"💬 消息类型: {msg_type}")
            print(f"📝 消息内容: {message_content}")
            
            if msg_type == 'text' and message_content:
                print(f"📱 收到主人消息: {user_id} -> {message_content}")
                
                # 使用AI助手处理消息
                ai_response = ai_assistant.process_message(message_content, user_id)
                print(f"🤖 AI回复: {ai_response}")
                
                # 发送回复
                success = wechat_bot.send_message(user_id, ai_response)
                
                if success:
                    print(f"✅ 回复发送成功")
                else:
                    print(f"❌ 回复发送失败")
            
            return jsonify({"errcode": 0})
            
        except Exception as e:
            print(f"❌ 处理企业微信消息异常: {e}")
            import traceback
            traceback.print_exc()
            return jsonify({"errcode": -1, "errmsg": str(e)})

@app.route('/test_message', methods=['POST'])
def test_message():
    """测试消息发送"""
    try:
        data = request.get_json()
        user_id = data.get('user_id', '')
        message = data.get('message', '')
        
        if not user_id or not message:
            return jsonify({"error": "缺少user_id或message参数"}), 400
        
        print(f"🧪 测试消息: {user_id} -> {message}")
        
        # 处理消息
        ai_response = ai_assistant.process_message(message, user_id)
        
        # 发送回复
        success = wechat_bot.send_message(user_id, ai_response)
        
        return jsonify({
            "success": success,
            "user_message": message,
            "ai_response": ai_response
        })
        
    except Exception as e:
        print(f"❌ 测试消息失败: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({
        "status": "healthy",
        "service": "宝宝AI助手企业微信机器人",
        "timestamp": time.time(),
        "config": {
            "corp_id": WECHAT_CONFIG['corp_id'][:8] + "****",
            "agent_id": WECHAT_CONFIG['agent_id'],
            "domain": "wechat.antato.xyz"
        }
    })

@app.route('/debug', methods=['GET'])
def debug_info():
    """调试信息"""
    return jsonify({
        "server_ip": "39.96.210.134",
        "domain": "wechat.antato.xyz", 
        "callback_url": "http://wechat.antato.xyz/wechat",
        "config": {
            "corp_id": WECHAT_CONFIG['corp_id'],
            "agent_id": WECHAT_CONFIG['agent_id'],
            "token": WECHAT_CONFIG['token'],
            "aes_key": WECHAT_CONFIG['encoding_aes_key'][:10] + "****"
        }
    })

if __name__ == '__main__':
    print("🚀 启动宝宝AI助手企业微信机器人 - 生产环境")
    print("=" * 60)
    print(f"🌐 服务器IP: 39.96.210.134")
    print(f"🔗 域名: wechat.antato.xyz")
    print(f"📱 企业微信回调地址: http://wechat.antato.xyz/wechat")
    print(f"🧪 测试接口: http://wechat.antato.xyz/test_message")
    print(f"❤️ 健康检查: http://wechat.antato.xyz/health")
    print(f"🐛 调试信息: http://wechat.antato.xyz/debug")
    print("=" * 60)
    print("💕 我永远为主人服务！")
    
    # 启动Flask应用
    app.run(host='0.0.0.0', port=5000, debug=True) 