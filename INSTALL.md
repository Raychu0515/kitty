# 🚀 微信库存AI助手 - 安装和启动指南

## 📋 系统要求

- **Python版本**: 3.7 或更高
- **操作系统**: Windows / macOS / Linux
- **内存**: 最少 512MB
- **磁盘空间**: 100MB

## 🛠️ 快速安装

### 1. 下载项目文件

确保你已经有了所有项目文件：

```
wechat-inventory-ai/
├── database.py          # 数据库模块
├── nlp_parser.py        # 自然语言解析
├── logistics_tracker.py # 物流追踪
├── wechat_bot.py        # 微信机器人
├── scheduler.py         # 定时任务
├── main.py              # 主应用程序
├── simple_test.py       # 简化测试
├── requirements.txt     # 依赖包列表
├── env_example.txt      # 配置模板
├── README.md            # 详细文档
└── INSTALL.md           # 本安装指南
```

### 2. 安装Python依赖

```bash
# 安装基础依赖（必需）
pip install pandas python-dotenv

# 安装完整依赖（如需完整功能）
pip install -r requirements.txt
```

如果遇到安装问题，可以逐个安装：

```bash
pip install flask
pip install requests  
pip install wechatpy
pip install apscheduler
pip install pandas
pip install python-dotenv
pip install schedule
```

### 3. 配置环境变量

复制配置模板：

```bash
# Windows
copy env_example.txt .env

# macOS/Linux  
cp env_example.txt .env
```

编辑 `.env` 文件（新手可以先使用默认值）：

```bash
# 测试模式（所有配置都可以留空）
WECHAT_CORP_ID=
WECHAT_CORP_SECRET=
WECHAT_AGENT_ID=
KUAIDI100_KEY=
KUAIDI100_CUSTOMER=
ADMIN_USER_ID=test_admin
FLASK_PORT=5000
DEBUG_MODE=True
```

## ⚡ 快速启动

### 方式1: 核心功能测试（推荐新手）

```bash
python simple_test.py
```

这会测试所有核心功能，不需要安装额外依赖。

### 方式2: 完整服务启动

```bash
python main.py
```

启动后访问: http://localhost:5000

### 方式3: 单独测试各模块

```bash
# 测试数据库
python database.py

# 测试自然语言解析
python nlp_parser.py

# 测试物流追踪
python logistics_tracker.py
```

## 🎯 功能验证

### 测试核心功能

运行测试后，你应该看到类似输出：

```
🎭 微信库存AI助手 - 核心功能测试
============================================================
✅ 数据库功能测试通过
✅ 自然语言解析测试通过  
✅ 物流追踪测试通过
✅ 核心业务逻辑测试通过
✅ 错误处理测试通过
✅ 性能测试通过

🎉 所有测试通过！系统功能正常
```

### 测试对话功能

如果启动了完整服务，可以通过API测试：

```bash
# Windows PowerShell
$body = @{
    message = "今天卖了3个手机壳"
    user_id = "test_user"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:5000/api/test" -Method POST -Body $body -ContentType "application/json"

# Linux/macOS
curl -X POST http://localhost:5000/api/test \
  -H "Content-Type: application/json" \
  -d '{"message": "今天卖了3个手机壳", "user_id": "test_user"}'
```

## 🎮 使用演示

### 销售记录演示

```
输入: "今天卖了5个手机壳"
输出: 
✅ 销售记录成功：手机壳 x5
📦 配件消耗：
  • 外壳 -5个
  • 螺丝 -10个
  • 包装盒 -5个
  • 说明书 -5个

⚠️ 库存预警：
  • 螺丝: 90/50 (需补货)
```

### 采购记录演示

```
输入: "买了100个螺丝，顺丰SF123456"
输出:
✅ 采购记录成功：螺丝 x100
📦 物流单号：SF123456 (顺丰)
🚚 将自动追踪物流状态，到货后自动入库
```

### 库存查询演示

```
输入: "螺丝还有多少？"
输出:
📦 螺丝 库存查询：
• 当前库存：90个
• 安全库存：50个
• 状态：⚠️ ⚠️警告
```

## 🔧 常见问题解决

### 问题1: 导入模块失败

**错误**: `ModuleNotFoundError: No module named 'xxx'`

**解决**:
```bash
# 安装缺失的模块
pip install 模块名

# 或安装全部依赖
pip install -r requirements.txt
```

### 问题2: 数据库锁定

**错误**: `database is locked`

**解决**:
```bash
# 删除数据库文件重新创建
del inventory.db       # Windows
rm inventory.db        # Linux/macOS

# 重新运行程序
python simple_test.py
```

### 问题3: 端口被占用

**错误**: `Address already in use`

**解决**:
```bash
# 修改 .env 文件中的端口
FLASK_PORT=5001

# 或者关闭占用端口的程序
# Windows: netstat -ano | findstr :5000
# Linux: lsof -i :5000
```

### 问题4: 权限问题

**错误**: `Permission denied`

**解决**:
```bash
# 确保有写入权限
chmod 755 .            # Linux/macOS

# 或以管理员身份运行
# Windows: 右键 -> 以管理员身份运行
```

## 📱 微信集成配置（可选）

如果需要真正的微信集成：

### 1. 注册企业微信

1. 访问 https://work.weixin.qq.com
2. 注册企业账号（个人也可以注册）
3. 创建自建应用

### 2. 获取配置信息

在企业微信管理后台获取：
- `CORP_ID`: 企业ID
- `CORP_SECRET`: 应用Secret  
- `AGENT_ID`: 应用ID

### 3. 配置回调地址

1. 将服务部署到公网服务器
2. 在企业微信后台配置回调URL：`https://your-domain.com/wechat`
3. 设置服务器IP白名单

### 4. 更新配置文件

```bash
WECHAT_CORP_ID=your_corp_id
WECHAT_CORP_SECRET=your_corp_secret
WECHAT_AGENT_ID=1000002
```

## 🚢 生产环境部署

### Docker部署

```bash
# 构建镜像
docker build -t wechat-inventory-ai .

# 运行容器
docker run -d \
  --name inventory-bot \
  -p 5000:5000 \
  -v $(pwd)/.env:/app/.env \
  -v $(pwd)/inventory.db:/app/inventory.db \
  wechat-inventory-ai
```

### 服务器部署

```bash
# 1. 上传文件到服务器
scp -r . user@server:/path/to/app

# 2. 安装依赖
pip install -r requirements.txt

# 3. 后台运行
nohup python main.py > app.log 2>&1 &

# 4. 查看日志
tail -f app.log
```

### 域名和HTTPS

```bash
# 使用 nginx 代理
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}

# 使用 Let's Encrypt 申请SSL证书
certbot --nginx -d your-domain.com
```

## 📊 监控和维护

### 日志查看

```bash
# 查看实时日志
tail -f app.log

# 查看错误日志
grep ERROR app.log
```

### 数据备份

```bash
# 备份数据库
cp inventory.db inventory_backup_$(date +%Y%m%d).db

# 定期备份脚本
crontab -e
0 2 * * * cp /path/to/inventory.db /backup/inventory_$(date +\%Y\%m\%d).db
```

### 性能优化

```bash
# 查看系统资源使用
top | grep python

# 查看数据库大小
ls -lh inventory.db

# 清理老日志
find . -name "*.log" -mtime +30 -delete
```

## 🎉 恭喜！

现在你已经成功搭建了微信库存AI助手！

### 下一步

1. 📖 阅读 [README.md](README.md) 了解详细功能
2. 🎮 尝试各种对话指令
3. 📱 配置微信企业号（可选）
4. 🚀 部署到生产环境（可选）

### 获取帮助

- 🐛 遇到问题：检查日志文件
- 💡 功能建议：查看源代码注释
- 🔧 自定义配置：修改相应模块

**💝 专为女朋友打造的贴心库存管理系统，祝使用愉快！❤️** 