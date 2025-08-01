#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
企业微信配置示例
请复制此文件内容到 wechat_enterprise_bot.py 中的 WECHAT_CONFIG
"""

# 企业微信配置示例
WECHAT_CONFIG_EXAMPLE = {
    # 企业ID - 在企业微信管理后台 "我的企业" 页面获取
    'corp_id': 'ww1234567890abcdef',
    
    # 应用ID - 在企业微信管理后台 "应用管理" -> "自建应用" 中获取
    'agent_id': '1000001',
    
    # 应用密钥 - 在企业微信管理后台 "应用管理" -> "自建应用" 中获取
    'secret': 'abc123def456ghi789jkl012mno345pqr',
    
    # 回调Token - 自定义随机字符串，用于验证回调
    'token': 'your_random_token_here_123456',
    
    # 回调加密密钥 - 43位Base64编码字符串，可在企业微信后台生成
    'encoding_aes_key': 'your_43_chars_base64_encoded_aes_key_here_abc'
}

# 获取企业微信配置的步骤：
"""
🔧 配置获取步骤:

1. 注册企业微信
   - 访问 https://work.weixin.qq.com/
   - 注册企业微信账号

2. 获取企业ID (corp_id)
   - 登录企业微信管理后台
   - 进入 "我的企业" 页面
   - 复制 "企业ID"

3. 创建自建应用
   - 进入 "应用管理" -> "自建"
   - 点击 "创建应用"
   - 填写应用信息：
     * 应用名称: 宝宝AI助手
     * 应用介绍: 拼多多店铺管理助手

4. 获取应用配置
   - 在创建的应用页面获取：
     * 应用ID (agent_id)
     * 应用密钥 (secret)

5. 设置回调配置
   - 在应用页面点击 "接收消息" -> "设置API接收"
   - 填写：
     * URL: https://your-domain.com/wechat
     * Token: 自定义随机字符串
     * EncodingAESKey: 可点击"随机生成"

6. 替换配置
   - 将获取的信息替换到 wechat_enterprise_bot.py 中的 WECHAT_CONFIG
"""

# 测试用的虚拟配置（仅供测试，无法实际使用）
TEST_CONFIG = {
    'corp_id': 'wwtest123456789',
    'agent_id': '999999',
    'secret': 'test_secret_for_development_only',
    'token': 'test_token_123',
    'encoding_aes_key': 'test_aes_key_43_chars_base64_encoded_string'
}

print("💡 配置说明:")
print("1. 请先注册企业微信并创建自建应用")
print("2. 获取企业ID、应用ID、应用密钥等信息")
print("3. 将配置信息替换到 wechat_enterprise_bot.py 中")
print("4. 运行 python start_wechat_bot.py 启动服务")
print("\n📖 详细步骤请参考 企业微信部署指南.md")
print("\n💕 配置完成后，主人就可以在企业微信中与我对话啦！") 