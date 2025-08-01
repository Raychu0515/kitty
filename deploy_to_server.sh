#!/bin/bash
# 宝宝AI助手服务器部署脚本
# 适用于 CentOS 8.2

echo "🚀 开始部署宝宝AI助手到阿里云服务器"
echo "服务器IP: 39.96.210.134"
echo "系统: CentOS 8.2"
echo "==============================================="

# 1. 更新系统
echo "📦 更新系统包..."
sudo dnf update -y

# 2. 安装Python 3.8+
echo "🐍 安装Python 3.8..."
sudo dnf install -y python3 python3-pip python3-devel

# 3. 安装必要的系统包
echo "🔧 安装系统依赖..."
sudo dnf install -y gcc gcc-c++ make openssl-devel libffi-devel

# 4. 安装Nginx
echo "🌐 安装Nginx..."
sudo dnf install -y nginx

# 5. 安装防火墙工具
echo "🛡️ 配置防火墙..."
sudo dnf install -y firewalld
sudo systemctl start firewalld
sudo systemctl enable firewalld

# 开放必要端口
sudo firewall-cmd --permanent --add-port=80/tcp
sudo firewall-cmd --permanent --add-port=443/tcp
sudo firewall-cmd --permanent --add-port=5000/tcp
sudo firewall-cmd --reload

# 6. 创建项目目录
echo "📁 创建项目目录..."
sudo mkdir -p /opt/wechat-bot
sudo chown $USER:$USER /opt/wechat-bot
cd /opt/wechat-bot

# 7. 创建Python虚拟环境
echo "🐍 创建Python虚拟环境..."
python3 -m venv venv
source venv/bin/activate

# 8. 安装Python依赖
echo "📦 安装Python依赖..."
pip install --upgrade pip
pip install flask requests gunicorn schedule

# 9. 创建项目文件（这些文件需要从本地上传）
echo "📝 准备项目文件..."
echo "请将以下文件上传到 /opt/wechat-bot/ 目录："
echo "  - beverage_ai_enhanced.py"
echo "  - beverage_inventory.py"
echo "  - logistics_monitor.py"
echo "  - logistics_tracker.py"
echo "  - wechat_enterprise_bot.py"
echo "  - nlp_parser.py"

# 10. 配置Nginx
echo "🌐 配置Nginx..."
sudo tee /etc/nginx/conf.d/wechat-bot.conf > /dev/null <<EOF
server {
    listen 80;
    server_name wechat.antato.xyz;
    
    # 重定向到HTTPS（如果有SSL证书）
    # return 301 https://\$server_name\$request_uri;
    
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        
        # 增加超时时间
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
}
EOF

# 11. 创建systemd服务
echo "⚙️ 创建系统服务..."
sudo tee /etc/systemd/system/wechat-bot.service > /dev/null <<EOF
[Unit]
Description=宝宝AI助手企业微信机器人
After=network.target

[Service]
Type=exec
User=$USER
Group=$USER
WorkingDirectory=/opt/wechat-bot
Environment=PATH=/opt/wechat-bot/venv/bin
ExecStart=/opt/wechat-bot/venv/bin/gunicorn -w 4 -b 127.0.0.1:5000 wechat_enterprise_bot:app
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF

# 12. 启动服务
echo "🚀 启动服务..."
sudo systemctl daemon-reload
sudo systemctl enable nginx
sudo systemctl start nginx
sudo systemctl enable wechat-bot

echo "✅ 部署脚本执行完成！"
echo ""
echo "📋 接下来的手动步骤："
echo "1. 上传项目文件到 /opt/wechat-bot/"
echo "2. 修改 wechat_enterprise_bot.py 中的配置"
echo "3. 启动服务: sudo systemctl start wechat-bot"
echo "4. 检查状态: sudo systemctl status wechat-bot"
echo ""
echo "💕 主人，部署准备完成！" 