# 🚀 手动部署步骤指南

## 📋 服务器信息
- **IP**: 39.96.210.134
- **系统**: CentOS 8.2
- **回调URL**: http://39.96.210.134/wechat

## 🎯 手动部署步骤

### 第一步: 连接服务器
```bash
ssh root@39.96.210.134
```

### 第二步: 手动安装环境
在服务器上依次执行以下命令：

```bash
# 1. 更新系统
dnf update -y

# 2. 安装Python和基础工具
dnf install -y python3 python3-pip python3-devel gcc gcc-c++ make

# 3. 安装Nginx
dnf install -y nginx

# 4. 配置防火墙
systemctl start firewalld
systemctl enable firewalld
firewall-cmd --permanent --add-port=80/tcp
firewall-cmd --permanent --add-port=5000/tcp
firewall-cmd --reload

# 5. 创建项目目录
mkdir -p /opt/wechat-bot
cd /opt/wechat-bot

# 6. 创建Python虚拟环境
python3 -m venv venv
source venv/bin/activate

# 7. 安装Python依赖
pip install --upgrade pip
pip install flask requests gunicorn schedule
```

### 第三步: 配置Nginx
创建Nginx配置文件：

```bash
# 创建配置文件
cat > /etc/nginx/conf.d/wechat-bot.conf << 'EOF'
server {
    listen 80;
    server_name 39.96.210.134;
    
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
}
EOF

# 启动Nginx
systemctl enable nginx
systemctl start nginx
```

### 第四步: 创建系统服务
```bash
# 创建systemd服务文件
cat > /etc/systemd/system/wechat-bot.service << 'EOF'
[Unit]
Description=宝宝AI助手企业微信机器人
After=network.target

[Service]
Type=exec
User=root
Group=root
WorkingDirectory=/opt/wechat-bot
Environment=PATH=/opt/wechat-bot/venv/bin
ExecStart=/opt/wechat-bot/venv/bin/gunicorn -w 4 -b 127.0.0.1:5000 wechat_enterprise_bot:app
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF

# 重载systemd
systemctl daemon-reload
systemctl enable wechat-bot
```

## 📁 上传项目文件

现在您需要将本地的Python文件上传到服务器。

### 方法1: 使用SCP上传（推荐）
在您的本地电脑上执行：

```bash
# 上传所有必要文件
scp beverage_ai_enhanced.py root@39.96.210.134:/opt/wechat-bot/
scp beverage_inventory.py root@39.96.210.134:/opt/wechat-bot/
scp logistics_monitor.py root@39.96.210.134:/opt/wechat-bot/
scp logistics_tracker.py root@39.96.210.134:/opt/wechat-bot/
scp wechat_enterprise_bot_production.py root@39.96.210.134:/opt/wechat-bot/wechat_enterprise_bot.py
scp nlp_parser.py root@39.96.210.134:/opt/wechat-bot/
```

### 方法2: 直接在服务器创建文件
如果您无法使用SCP，可以在服务器上直接创建文件。

## 🚀 启动服务

```bash
# 在服务器上执行
cd /opt/wechat-bot

# 启动服务
systemctl start wechat-bot

# 检查服务状态
systemctl status wechat-bot

# 查看日志
journalctl -u wechat-bot -f
```

## 🧪 测试部署

```bash
# 1. 测试健康检查
curl http://39.96.210.134/health

# 2. 测试回调接口
curl "http://39.96.210.134/wechat?msg_signature=test&timestamp=1234567890&nonce=123&echostr=hello"
```

## 📱 企业微信配置

在企业微信管理后台设置：
- **URL**: `http://39.96.210.134/wechat`
- **Token**: `NbBRXlPkvpM8vkr9NI`
- **EncodingAESKey**: `f99u8ZtnR9fXaTDZxzG7riT7d987HSswgJ2uosCwqTF`

## 🔧 故障排除

### 检查服务状态
```bash
# 检查Nginx
systemctl status nginx

# 检查Python服务
systemctl status wechat-bot

# 查看日志
journalctl -u wechat-bot --no-pager -n 50
```

### 检查端口
```bash
# 检查端口占用
netstat -tlnp | grep :80
netstat -tlnp | grep :5000
```

### 重启服务
```bash
# 重启所有服务
systemctl restart nginx
systemctl restart wechat-bot
```

💕 **主人，这样就不需要GitHub了，直接在服务器上手动操作！** 