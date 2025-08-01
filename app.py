#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hello Kitty Baby App - Python FastAPI后端
基于现有的logistics_tracker.py，集成快递识别和物流查询功能
"""

import re
import json
import urllib.parse
import urllib3
from datetime import datetime
from typing import Dict, List, Optional, Any, Union
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# 请求模型
class IdentifyRequest(BaseModel):
    trackingNumber: str

class TrackRequest(BaseModel):
    trackingNumber: str
    expressCode: Optional[str] = None
    customerName: Optional[str] = None

# 响应模型
class ApiResponse(BaseModel):
    success: bool
    data: Optional[Union[Dict, List]] = None
    error: Optional[str] = None
    message: Optional[str] = None

class LogisticsTracker:
    """物流追踪器 - 快递鸟API版本（来自logistics_tracker.py）"""
    
    def __init__(self):
        # 快递鸟API配置
        self.app_key = "204920629"
        self.app_secret = "FqzPdRel7FHDva6lCp8b9DUSXmqJSWRZ"
        self.app_code = "94822bb4398a414d80fab99ad6203515"
        
        # API配置 - 阿里云市场版本
        self.host = 'http://www.cha.kdniao.com'
        self.path = '/getTracking'
        self.url = self.host + self.path
        
        # HTTP连接池
        self.http = urllib3.PoolManager()
        
        print("✅ 物流追踪器初始化完成（快递鸟API）")
    
    def detect_courier_company(self, tracking_number: str) -> str:
        """根据快递单号自动识别快递公司"""
        tracking_number = tracking_number.strip().upper()
        
        # 顺丰：SF开头 + 12位数字
        if re.match(r'^SF\d{12}$', tracking_number):
            return 'SF'
        
        # 韵达：优先检查韵达规则（避免被其他规则误判）
        # YD开头或多种数字格式
        if (re.match(r'^YD\d+$', tracking_number) or 
            re.match(r'^43\d{11,12}$', tracking_number) or  # 43开头的12-13位
            re.match(r'^44\d{11,12}$', tracking_number) or  # 44开头的12-13位
            re.match(r'^45\d{11,12}$', tracking_number) or  # 45开头的12-13位
            re.match(r'^46\d{11,12}$', tracking_number) or  # 46开头的12-13位（匹配你的单号）
            re.match(r'^47\d{11,12}$', tracking_number) or  # 47开头的12-13位
            re.match(r'^4644\d{11}$', tracking_number) or   # 专门匹配4644开头的15位
            re.match(r'^4649\d{11}$', tracking_number) or   # 专门匹配4649开头的15位
            (len(tracking_number) == 15 and tracking_number.startswith('46'))):  # 46开头的15位
            return 'YD'
        
        # 申通：STO开头或268、269、368等开头的12位数字
        if (re.match(r'^STO\d+$', tracking_number) or 
            re.match(r'^(268|269|368|568|668|768|868|968)\d{9}$', tracking_number)):
            return 'STO'
        
        # 圆通：YT开头或10-12位数字（1、2、6、8、D开头）
        if (re.match(r'^YT\d+$', tracking_number) or 
            re.match(r'^[1268D]\d{9,11}$', tracking_number)):
            return 'YTO'
        
        # 中通：ZTO开头或75开头的12位数字
        if (re.match(r'^ZTO\d+$', tracking_number) or 
            re.match(r'^75\d{10}$', tracking_number)):
            return 'ZTO'
        
        # 京东：JD开头或360、361开头的15位数字
        if (re.match(r'^JD\d+$', tracking_number) or 
            re.match(r'^(360|361)\d{12}$', tracking_number)):
            return 'JD'
        
        # EMS：EA、EB、EC等开头+9位数字+CN结尾
        if re.match(r'^[A-Z]{2}\d{9}[A-Z]{2}$', tracking_number):
            return 'EMS'
        
        # 如果都不匹配，根据长度和特征进行推测
        if len(tracking_number) == 15 and tracking_number.startswith('4'):
            return 'YD'  # 15位4开头很可能是韵达
        elif len(tracking_number) == 13 and tracking_number.startswith('4'):
            return 'YD'  # 13位4开头很可能是韵达
        elif len(tracking_number) == 12 and tracking_number.startswith(('2', '3', '6', '7', '8', '9')):
            return 'STO'  # 12位特定开头可能是申通
        
        # 默认返回申通
        return 'STO'
    
    def get_courier_name(self, courier_code: str) -> str:
        """获取快递公司中文名称"""
        name_map = {
            'SF': '顺丰速运',
            'STO': '申通快递',
            'YTO': '圆通速递',
            'ZTO': '中通快递',
            'YD': '韵达快递',
            'HHTT': '天天快递',
            'JD': '京东快递',
            'EMS': '中国邮政',
            'HTKY': '百世汇通',
            'UC': '优速快递'
        }
        return name_map.get(courier_code, courier_code)
    
    def track_package(self, tracking_number: str, courier_code: str = None, 
                     customer_info: str = None) -> Dict:
        """查询快递物流信息"""
        try:
            # 自动识别快递公司
            if not courier_code:
                courier_code = self.detect_courier_company(tracking_number)
            
            # 构建阿里云市场请求参数
            headers = {
                'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
                'Authorization': 'APPCODE ' + self.app_code
            }
            
            body_data = {
                'ShipperCode': courier_code,
                'LogisticCode': tracking_number,
            }
            
            # 添加客户信息（顺丰、京东等需要）
            if customer_info:
                body_data['CustInfo'] = customer_info
            
            # 编码请求体
            post_data = urllib.parse.urlencode(body_data).encode('utf-8')
            
            print(f"📦 请求数据: {body_data}")
            print(f"🔑 APPCODE: {self.app_code}")
            print(f"🌐 请求URL: {self.url}")
            print(f"📋 请求头: {headers}")
            print(f"📤 POST数据: {post_data.decode('utf-8')}")
            
            # 发送请求
            response = self.http.request('POST', self.url, body=post_data, headers=headers)
            content = response.data.decode('utf-8')
            
            print(f"📊 响应状态码: {response.status}")
            print(f"📋 API响应: {content}")
            
            if content:
                # 解析响应
                result = json.loads(content)
                return self.parse_logistics_response(result, tracking_number, courier_code)
            else:
                return {
                    'success': False,
                    'error': '接口返回空响应',
                    'tracking_number': tracking_number
                }
                
        except Exception as e:
            print(f"❌ 查询异常: {str(e)}")
            return {
                'success': False,
                'error': f'查询失败: {str(e)}',
                'tracking_number': tracking_number
            }
    
    def parse_logistics_response(self, response: Dict, tracking_number: str, 
                               courier_code: str) -> Dict:
        """解析物流查询响应"""
        try:
            # 检查响应状态
            if not response.get('Success', False):
                return {
                    'success': False,
                    'error': response.get('Reason', '查询失败'),
                    'tracking_number': tracking_number
                }
            
            # 获取物流轨迹
            traces = response.get('Traces', [])
            if not traces:
                return {
                    'success': False,
                    'error': '暂无物流信息',
                    'tracking_number': tracking_number
                }
            
            # 解析物流状态
            state = response.get('State', '0')
            status_map = {
                '0': '暂无轨迹信息',
                '1': '已揽收',
                '2': '在途中',
                '3': '已签收',
                '4': '问题件',
                '5': '疑难件',
                '6': '退件签收'
            }
            
            current_status = status_map.get(state, '未知状态')
            
            # 获取最新轨迹（Traces数组是按时间升序排列，最后一个是最新的）
            latest_trace = traces[-1] if traces else {}
            
            # 构建返回结果
            result = {
                'success': True,
                'tracking_number': tracking_number,
                'courier_code': courier_code,
                'courier_name': self.get_courier_name(courier_code),
                'status': current_status,
                'status_code': state,
                'is_delivered': state == '3',
                'latest_info': {
                    'time': latest_trace.get('AcceptTime', ''),
                    'location': latest_trace.get('AcceptStation', ''),
                    'description': latest_trace.get('Remark', '')
                },
                'traces': []
            }
            
            # 解析所有轨迹（按时间倒序显示，最新的在前面）
            for trace in reversed(traces):
                result['traces'].append({
                    'time': trace.get('AcceptTime', ''),
                    'location': trace.get('AcceptStation', ''),
                    'description': trace.get('Remark', '')
                })
            
            return result
            
        except Exception as e:
            return {
                'success': False,
                'error': f'解析响应失败: {str(e)}',
                'tracking_number': tracking_number
            }

# 创建FastAPI应用
app = FastAPI(
    title="Hello Kitty Baby Express API",
    description="快递识别和物流查询API - Python版本",
    version="1.0.0"
)

# 配置CORS - 支持前端跨域
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 在生产环境中应该指定具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化物流追踪器
tracker = LogisticsTracker()

@app.get("/health")
async def health_check():
    """健康检查"""
    return ApiResponse(
        success=True,
        message="快递API服务运行正常 (Python版本)"
    )

@app.post("/express/identify")
async def identify_express_company(request: IdentifyRequest):
    """快递公司识别"""
    try:
        tracking_number = request.trackingNumber.strip()
        print(f"🔍 识别快递单号: {tracking_number} (长度: {len(tracking_number)})")
        
        # 使用logistics_tracker的识别逻辑
        courier_code = tracker.detect_courier_company(tracking_number)
        courier_name = tracker.get_courier_name(courier_code)
        
        # 转换为前端期望的格式
        company_name_map = {
            'SF': 'shunfeng',
            'STO': 'shentong', 
            'YTO': 'yuantong',
            'ZTO': 'zhongtong',
            'YD': 'yunda',
            'JD': 'jingdong',
            'EMS': 'ems'
        }
        
        result = {
            'code': courier_code,
            'name': company_name_map.get(courier_code, courier_code.lower()),
            'displayName': courier_name,
            'pattern': f'识别为{courier_name}'
        }
        
        print(f"✅ 识别结果: {tracking_number} -> {courier_name} ({courier_code})")
        
        return ApiResponse(
            success=True,
            data=result
        )
        
    except Exception as e:
        print(f"❌ 识别失败: {str(e)}")
        return ApiResponse(
            success=False,
            error=f"识别失败: {str(e)}"
        )

@app.post("/express/track")
async def track_express_package(request: TrackRequest):
    """快递轨迹查询"""
    try:
        tracking_number = request.trackingNumber.strip()
        express_code = request.expressCode
        customer_name = request.customerName
        
        print(f"🚚 查询快递: {express_code} - {tracking_number}")
        
        # 直接调用快递鸟API，不经过额外处理
        try:
            # 构建阿里云市场请求参数
            headers = {
                'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
                'Authorization': 'APPCODE ' + tracker.app_code
            }
            
            body_data = {
                'ShipperCode': express_code,
                'LogisticCode': tracking_number,
            }
            
            # 添加客户信息（顺丰、京东等需要）
            if customer_name:
                body_data['CustInfo'] = customer_name
            
            # 编码请求体
            post_data = urllib.parse.urlencode(body_data).encode('utf-8')
            
            # 发送请求
            import urllib3
            http = urllib3.PoolManager()
            response = http.request('POST', tracker.url, body=post_data, headers=headers)
            content = response.data.decode('utf-8')
            
            if content:
                # 直接返回快递鸟API的原始响应
                result = json.loads(content)
                return ApiResponse(
                    success=True,
                    data=result
                )
            else:
                return ApiResponse(
                    success=False,
                    error='接口返回空响应'
                )
        
        except Exception as api_error:
            print(f"❌ 直接API调用失败: {str(api_error)}")
            # 如果直接API调用失败，回退到原来的逻辑
            result = tracker.track_package(tracking_number, express_code, customer_name)
            
            if result.get('success'):
                # 转换为快递鸟API格式以兼容前端
                kdniao_format = {
                    'EBusinessID': tracker.app_key,
                    'ShipperCode': express_code or result.get('courier_code'),
                    'LogisticCode': tracking_number,
                    'Success': True,
                    'State': result.get('status_code', '2'),
                    'Location': result.get('latest_info', {}).get('location', ''),
                    'Traces': []
                }
                
                # 转换轨迹格式
                for trace in result.get('traces', []):
                    kdniao_format['Traces'].append({
                        'AcceptTime': trace.get('time', ''),
                        'AcceptStation': trace.get('location', ''),
                        'Remark': trace.get('description', '')
                    })
                
                return ApiResponse(
                    success=True,
                    data=kdniao_format
                )
        else:
            # 返回错误，但保持快递鸟API格式
            kdniao_format = {
                'EBusinessID': tracker.app_key,
                'ShipperCode': express_code,
                'LogisticCode': tracking_number,
                'Success': False,
                'Reason': result.get('error', '查询失败')
            }
            
            return ApiResponse(
                success=True,
                data=kdniao_format
            )
            
    except Exception as e:
        print(f"❌ 查询异常: {str(e)}")
        return ApiResponse(
            success=False,
            error=f"查询失败: {str(e)}"
        )

@app.post("/express/test")
async def test_express_identification():
    """批量测试快递识别"""
    test_numbers = [
        "464499663516841",  # 您的韵达单号
        "777185084295801",  # 另一个韵达单号
        "SF1234567890123",  # 顺丰
        "YT5555666677",     # 圆通
    ]
    
    results = []
    for number in test_numbers:
        courier_code = tracker.detect_courier_company(number)
        courier_name = tracker.get_courier_name(courier_code)
        
        results.append({
            'trackingNumber': number,
            'length': len(number),
            'identified': {
                'code': courier_code,
                'name': courier_name.replace('快递', '').replace('速运', '').replace('速递', ''),
                'displayName': courier_name
            }
        })
    
    return ApiResponse(
        success=True,
        data=results
    )

# =========================== 新增 RESTful 接口 ===========================
from database import InventoryDatabase
from pydantic import BaseModel

# 初始化数据库实例
inventory_db = InventoryDatabase()

# ---------- Inventory ----------
class InventoryItemCreate(BaseModel):
    part_name: str
    current_stock: int = 0
    safety_stock: int = 50
    unit: str = "个"
    cost_price: float = 0.0

class InventoryAdjust(BaseModel):
    part_name: str
    quantity_change: int  # 正数入库，负数出库
    description: str = ""

@app.get("/api/inventory")
async def api_get_inventory():
    """获取库存列表(仅返回库存>0)"""
    return [item for item in inventory_db.get_inventory_status() if item['current_stock']>0]

@app.post("/api/inventory")
async def api_add_inventory(item: InventoryItemCreate):
    created = inventory_db.add_inventory_item(
        item.part_name,
        item.current_stock,
        item.safety_stock,
        item.unit,
        item.cost_price,
    )
    return {"success": created}

@app.put("/api/inventory")
async def api_adjust_inventory(adj: InventoryAdjust):
    success, message = inventory_db.update_stock(
        adj.part_name,
        adj.quantity_change,
        "adjustment",
        description=adj.description,
    )
    return {"success": success, "message": message}

# ---------- Products ----------
class ProductPriceCreate(BaseModel):
    product_name: str
    selling_price: float
    specification: str = ""

class BOMItemCreate(BaseModel):
    product_name: str
    part_name: str
    quantity: int

@app.get("/api/products")
async def api_get_products():
    """返回产品产能列表（含材料信息与可生产数量）"""
    import sqlite3, math
    products = []
    with sqlite3.connect(inventory_db.db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("SELECT DISTINCT product_name FROM bom_list")
        pnames = [row[0] for row in cursor.fetchall()]

        for idx, pname in enumerate(pnames, start=1):
            bom = inventory_db.get_bom_for_product(pname)
            # 计算可生产数量
            available = math.inf
            for item in bom:
                cursor.execute("SELECT current_stock FROM inventory WHERE part_name=?", (item['part_name'],))
                row = cursor.fetchone()
                stock = row[0] if row else 0
                if item['quantity']>0:
                    available = min(available, stock//item['quantity'])
            if available is math.inf:
                available = 0

            if available > 0:
                products.append({
                    'id': idx,
                    'name': pname,
                    'materials': bom,
                    'available': available
                })
    return products

@app.post("/api/products/price")
async def api_add_product_price(price: ProductPriceCreate):
    created = inventory_db.add_product_price(price.product_name, price.selling_price, price.specification)
    return {"success": created}

@app.post("/api/products/bom")
async def api_add_bom_item(item: BOMItemCreate):
    inventory_db.add_bom_item(item.product_name, item.part_name, item.quantity)
    return {"success": True}

# ---------- Purchase ----------
class PurchaseCreate(BaseModel):
    part_name: str
    quantity: int
    tracking_number: str = ""
    courier_company: str = ""
    cost_total: float = 0.0

@app.get("/api/purchase")
async def api_get_purchases():
    import sqlite3, json as json_module
    with sqlite3.connect(inventory_db.db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM purchase_records ORDER BY id DESC")
        rows = [dict(row) for row in cursor.fetchall()]
    return rows

@app.post("/api/purchase")
async def api_create_purchase(pur: PurchaseCreate):
    success, message = inventory_db.record_purchase(
        pur.part_name,
        pur.quantity,
        pur.tracking_number,
        pur.courier_company,
        pur.cost_total,
    )
    return {"success": success, "message": message}

# ---------- Sales ----------
class SaleCreate(BaseModel):
    product_name: str
    quantity: int
    specification: str = ""
    user_message: str = ""

@app.get("/api/sales")
async def api_get_sales():
    import sqlite3
    with sqlite3.connect(inventory_db.db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM sales_records ORDER BY id DESC")
        rows = [dict(row) for row in cursor.fetchall()]
    return rows

@app.post("/api/sales")
async def api_create_sale(sale: SaleCreate):
    success, message = inventory_db.record_sale(
        sale.product_name,
        sale.quantity,
        sale.user_message,
        sale.specification,
    )
    return {"success": success, "message": message}

# ---------- Login ----------
class LoginRequest(BaseModel):
    username: str
    password: str

@app.post("/api/login")
async def api_login(req: LoginRequest):
    if req.username == "gougou" and req.password == "2000312515":
        return {"success": True}
    return {"success": False, "error": "用户名或密码错误"}

if __name__ == "__main__":
    import uvicorn
    print("🌸 启动 Hello Kitty Baby Express API (Python版本) 🌸")
    print("📍 服务地址: http://localhost:8080")
    print("📦 识别接口: POST /express/identify")
    print("🚚 查询接口: POST /express/track")
    print("🔍 测试接口: POST /express/test")
    
    uvicorn.run(app, host="0.0.0.0", port=8080) 