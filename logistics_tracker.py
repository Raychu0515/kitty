#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
物流追踪模块 - 集成快递鸟API
支持实时查询快递物流状态
"""

import urllib
import urllib3
import json
import re
from datetime import datetime
from typing import Dict, List, Optional, Tuple

class LogisticsTracker:
    """物流追踪器 - 快递鸟API版本"""
    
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
        
        # 快递公司编码映射
        self.courier_codes = {
            'SF': 'SF',      # 顺丰
            'STO': 'STO',    # 申通
            'YTO': 'YTO',    # 圆通
            'ZTO': 'ZTO',    # 中通
            'YD': 'YD',      # 韵达
            'HHTT': 'HHTT',  # 天天快递
            'JD': 'JD',      # 京东快递
            'EMS': 'EMS',    # 邮政EMS
            'HTKY': 'HTKY',  # 百世汇通
            'UC': 'UC',      # 优速快递
        }
        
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
            re.match(r'^(268|269|368|468|568|668|768|868|968)\d{9}$', tracking_number)):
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
            
            # 发送请求
            response = self.http.request('POST', self.url, body=post_data, headers=headers)
            content = response.data.decode('utf-8')
            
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
    
    def get_courier_name(self, courier_code: str) -> str:
        """获取快递公司中文名称"""
        name_map = {
            'SF': '顺丰速运',
            'STO': '申通快递',
            'YTO': '圆通速递',
            'ZTO': '中通快递',
            'YD': '韵达速递',
            'HHTT': '天天快递',
            'JD': '京东快递',
            'EMS': '中国邮政',
            'HTKY': '百世汇通',
            'UC': '优速快递'
        }
        return name_map.get(courier_code, courier_code)
    
    def format_tracking_info(self, tracking_result: Dict, auto_process_delivery: bool = True) -> str:
        """格式化物流信息为用户友好的文本"""
        if not tracking_result.get('success'):
            return f"❌ 查询失败: {tracking_result.get('error', '未知错误')}"
        
        # 基本信息
        tracking_number = tracking_result['tracking_number']
        courier_name = tracking_result['courier_name']
        status = tracking_result['status']
        is_delivered = tracking_result.get('is_delivered', False)
        
        # 最新信息
        latest = tracking_result['latest_info']
        
        result = f"📦 **物流查询结果**\n\n"
        result += f"🚚 快递公司: {courier_name}\n"
        result += f"📋 运单号码: {tracking_number}\n"
        result += f"📍 当前状态: {status}\n\n"
        
        if latest.get('time'):
            result += f"🕐 最新时间: {latest['time']}\n"
        if latest.get('location'):
            result += f"📍 最新位置: {latest['location']}\n"
        
        # 显示最近3条轨迹
        traces = tracking_result.get('traces', [])
        if traces:
            result += f"\n📋 **物流轨迹** (最近3条):\n\n"
            for i, trace in enumerate(traces[:3]):
                result += f"{i+1}. {trace.get('time', '')}\n"
                result += f"📍 {trace.get('location', '')}\n"
                result += f"📝 {trace.get('description', '')}\n"
                result += f"\n"
        
        # 如果已签收且启用自动处理，尝试触发入库处理
        if is_delivered and auto_process_delivery:
            delivery_info = self.process_delivery_if_needed(tracking_number)
            if delivery_info:
                result += delivery_info
        
        return result
    
    def process_delivery_if_needed(self, tracking_number: str) -> str:
        """检测并处理签收入库，返回处理结果信息"""
        try:
            # 尝试导入数据库模块处理入库
            from beverage_inventory import BeverageInventoryDB
            
            db = BeverageInventoryDB()
            success, updated_materials = db.process_delivery(tracking_number)
            
            if success and updated_materials:
                # 重新计算SKU产能
                capacities = db.calculate_sku_capacity()
                
                result = f"\n🎉 **自动入库处理**\n\n"
                result += f"📦 **入库原料**:\n"
                for material in updated_materials:
                    result += f"• {material}\n"
                
                result += f"\n🥤 **更新后的产能**:\n"
                for sku_name, capacity in list(capacities.items())[:5]:  # 只显示前5个SKU
                    result += f"• {sku_name}: {capacity}杯\n"
                
                result += f"\n💡 **提示**: 库存已自动更新，可制作产品的数量已重新计算"
                
                return result
            elif success and not updated_materials:
                # 已经处理过的订单
                return f"\n💾 **入库状态**: 该订单已完成入库处理"
            else:
                # 没有找到对应的采购记录，这是正常情况
                return ""
                
        except ImportError:
            # 如果没有beverage_inventory模块，尝试database模块
            try:
                from database import InventoryDatabase
                
                db = InventoryDatabase()
                success, message = db.complete_purchase(tracking_number)
                
                if success:
                    return f"\n{message}\n💡 **提示**: 库存已自动更新"
                else:
                    return ""
                    
            except ImportError:
                # 没有数据库模块，返回空字符串
                return ""
        except Exception as e:
            # 处理过程中出现错误，记录但不影响主要功能
            print(f"⚠️ 自动入库处理出错: {e}")
            return ""
    
    def batch_track_packages(self, tracking_list: List[Dict]) -> List[Dict]:
        """批量查询多个快递"""
        results = []
        for item in tracking_list:
            tracking_number = item.get('tracking_number')
            courier_code = item.get('courier_code')
            customer_info = item.get('customer_info')
            
            if tracking_number:
                result = self.track_package(tracking_number, courier_code, customer_info)
                results.append(result)
        
        return results
    
    def get_delivery_status_summary(self, tracking_list: List[str]) -> Dict:
        """获取多个快递的配送状态汇总"""
        summary = {
            'total': len(tracking_list),
            'delivered': 0,
            'in_transit': 0,
            'problem': 0,
            'unknown': 0,
            'details': []
        }
        
        for tracking_number in tracking_list:
            result = self.track_package(tracking_number)
            
            if result.get('success'):
                status_code = result.get('status_code', '0')
                if status_code == '3':
                    summary['delivered'] += 1
                elif status_code in ['1', '2']:
                    summary['in_transit'] += 1
                elif status_code in ['4', '5', '6']:
                    summary['problem'] += 1
                else:
                    summary['unknown'] += 1
            else:
                summary['unknown'] += 1
            
            summary['details'].append({
                'tracking_number': tracking_number,
                'status': result.get('status', '查询失败'),
                'success': result.get('success', False)
            })
        
        return summary

    def track_single_shipment(self, tracking_number: str, auto_process: bool = True) -> str:
        """查询单个快递并返回格式化的结果（供外部调用）"""
        # 查询物流信息
        tracking_result = self.track_package(tracking_number)
        
        # 格式化并返回结果
        return self.format_tracking_info(tracking_result, auto_process)
    
    def get_shipping_summary(self) -> str:
        """获取在途货物摘要"""
        return "📦 **在途货物摘要**\n\n" \
               "当前没有在途货物需要监控\n\n" \
               "💡 请提供具体的快递单号进行查询"

# 测试函数
def test_logistics_tracker():
    """测试物流追踪功能"""
    tracker = LogisticsTracker()
    
    print("=== 物流追踪测试 ===\n")
    
    # 测试单号查询
    test_tracking_number = "777185084295801"
    print(f"查询快递: {test_tracking_number}")
    
    result = tracker.track_package(test_tracking_number)
    formatted_result = tracker.format_tracking_info(result)
    print(formatted_result)
    
    print("\n" + "="*50)
    
    # 测试快递公司识别
    test_numbers = [
        "SF1234567890123",  # 顺丰
        "777185084295801",  # 申通
        "YT1234567890",     # 圆通
    ]
    
    print("\n快递公司识别测试:")
    for number in test_numbers:
        company = tracker.detect_courier_company(number)
        company_name = tracker.get_courier_name(company)
        print(f"{number} -> {company} ({company_name})")

if __name__ == "__main__":
    test_logistics_tracker() 