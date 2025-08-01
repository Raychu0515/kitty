#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
企业微信机器人接入
为主人的拼多多店铺提供企业微信支持
"""

import json
import hashlib
import time
from flask import Flask, request, jsonify
from beverage_ai_enhanced import EnhancedBeverageAI
from logistics_monitor import start_logistics_monitoring

app = Flask(__name__)

# 企业微信配置
WECHAT_CONFIG = {
    'corp_id': 'YOUR_CORP_ID',           # 企业ID
    'agent_id': 'YOUR_AGENT_ID',         # 应用ID
    'secret': 'YOUR_SECRET',             # 应用密钥
    'token': 'YOUR_TOKEN',               # 回调Token
    'encoding_aes_key': 'YOUR_AES_KEY'   # 回调加密密钥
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
            
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            if data.get('errcode') == 0:
                self.access_token = data['access_token']
                self.token_expires = time.time() + data['expires_in'] - 300  # 提前5分钟过期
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
    
    def send_markdown_message(self, user_id, message):
        """发送Markdown格式消息"""
        import requests
        
        access_token = self.get_access_token()
        if not access_token:
            return False
        
        try:
            url = f"https://qyapi.weixin.qq.com/cgi-bin/message/send?access_token={access_token}"
            
            data = {
                "touser": user_id,
                "msgtype": "markdown",
                "agentid": self.agent_id,
                "markdown": {
                    "content": message
                }
            }
            
            response = requests.post(url, json=data, timeout=10)
            result = response.json()
            
            return result.get('errcode') == 0
                
        except Exception as e:
            print(f"❌ 发送Markdown消息异常: {e}")
            return False

    def decrypt_echo_str(self, echo_str):
        """解密企业微信验证用的 echo_str 并返回明文"""
        try:
            # EncodingAESKey 是 43 字符 Base64，需要补齐 '=' 以便解码
            import base64
            from Crypto.Cipher import AES
            aes_key = base64.b64decode(self.encoding_aes_key + '=')
            iv = aes_key[:16]
            cipher = AES.new(aes_key, AES.MODE_CBC, iv)
            encrypted_data = base64.b64decode(echo_str)
            decrypted = cipher.decrypt(encrypted_data)

            # 去除 PKCS#7 Padding
            pad_len = decrypted[-1]
            decrypted = decrypted[:-pad_len]

            # 去除16字节随机数与4字节消息长度
            content = decrypted[16:]
            msg_len = int.from_bytes(content[:4], byteorder='big')
            plain_text = content[4:4 + msg_len]
            return plain_text.decode('utf-8')
        except Exception as e:
            print(f"❌ echostr 解密失败: {e}")
            return None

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
        
        if wechat_bot.verify_signature(signature, timestamp, nonce, echostr):
            plain = wechat_bot.decrypt_echo_str(echostr)  # 解密明文
            if plain is not None:
                print("✅ 企业微信回调URL验证成功")
                return plain
            else:
                return "解密失败", 500
        else:
            print("❌ 企业微信回调URL验证失败")
            return "验证失败", 403
    
    elif request.method == 'POST':
        # 处理消息
        try:
            # 这里需要解密消息，简化处理
            data = request.get_json()
            
            if not data:
                return jsonify({"errcode": 0})
            
            # 提取用户消息信息
            user_id = data.get('FromUserName', '')
            message_content = data.get('Content', '')
            msg_type = data.get('MsgType', '')
            
            if msg_type == 'text' and message_content:
                print(f"📱 收到主人消息: {user_id} -> {message_content}")
                
                # 使用AI助手处理消息
                ai_response = ai_assistant.process_message(message_content, user_id)
                
                # 发送回复
                success = wechat_bot.send_message(user_id, ai_response)
                
                if success:
                    print(f"✅ 回复发送成功")
                else:
                    print(f"❌ 回复发送失败")
            
            return jsonify({"errcode": 0})
            
        except Exception as e:
            print(f"❌ 处理企业微信消息异常: {e}")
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
        return jsonify({"error": str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({
        "status": "healthy",
        "service": "宝宝AI助手企业微信机器人",
        "timestamp": time.time()
    })

@app.route('/config', methods=['GET', 'POST'])
def config_management():
    """配置管理"""
    if request.method == 'GET':
        # 返回配置信息（隐藏敏感信息）
        safe_config = {
            "corp_id": WECHAT_CONFIG['corp_id'][:8] + "****",
            "agent_id": WECHAT_CONFIG['agent_id'],
            "has_secret": bool(WECHAT_CONFIG['secret']),
            "has_token": bool(WECHAT_CONFIG['token']),
            "has_aes_key": bool(WECHAT_CONFIG['encoding_aes_key'])
        }
        return jsonify(safe_config)
    
    elif request.method == 'POST':
        # 更新配置
        try:
            data = request.get_json()
            
            for key in ['corp_id', 'agent_id', 'secret', 'token', 'encoding_aes_key']:
                if key in data:
                    WECHAT_CONFIG[key] = data[key]
            
            # 重新初始化机器人
            global wechat_bot
            wechat_bot = WeChatEnterprise(WECHAT_CONFIG)
            
            return jsonify({"message": "配置更新成功"})
            
        except Exception as e:
            return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print("🚀 启动宝宝AI助手企业微信机器人")
    print("=" * 50)
    print("📱 企业微信回调地址: http://your-domain.com/wechat")
    print("🧪 测试接口: http://localhost:5000/test_message")
    print("❤️ 健康检查: http://localhost:5000/health")
    print("⚙️ 配置管理: http://localhost:5000/config")
    print("=" * 50)
    print("💕 我永远为主人服务！")
    
    # 启动Flask应用
    app.run(host='0.0.0.0', port=5000, debug=False) 