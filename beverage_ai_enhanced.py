#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
宝宝AI助手 - QWEN3增强版
集成大模型，支持真正的智能对话
"""

import os
import json
import re
import sqlite3
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import requests
from dataclasses import dataclass
from beverage_inventory import BeverageInventoryDB

@dataclass
class AIResponse:
    """AI回复结构"""
    text: str
    action_type: str = "chat"  # chat, create_sku, procurement, sales, query
    extracted_data: Dict = None
    confidence: float = 0.0

class QWENAI:
    """硅基流动DeepSeek大模型接口"""
    
    def __init__(self, api_key: str = None, base_url: str = None):
        self.api_key = api_key or "sk-giozrcimgsroyyjhtccfluzbdtsiqdahvlyebgvvlevixntd"
        self.base_url = base_url or "https://api.siliconflow.cn/v1/chat/completions"
        self.model = "deepseek-ai/DeepSeek-R1-0528-Qwen3-8B"
        
    def chat(self, messages: List[Dict], system_prompt: str = None) -> str:
        """调用硅基流动DeepSeek API进行对话"""
        if not self.api_key:
            return self._fallback_response(messages[-1]['content'] if messages else "")
        
        try:
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            # 构建请求消息
            request_messages = []
            if system_prompt:
                request_messages.append({"role": "system", "content": system_prompt})
            request_messages.extend(messages)
            
            payload = {
                "model": self.model,
                "messages": request_messages,
                "temperature": 0.7,
                "max_tokens": 2000,
                "top_p": 0.9
            }
            
            response = requests.post(self.base_url, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            return result['choices'][0]['message']['content']
            
        except Exception as e:
            print(f"⚠️ DeepSeek API调用失败: {e}")
            return self._fallback_response(messages[-1]['content'] if messages else "")
    
    def _fallback_response(self, user_message: str) -> str:
        """备用响应（当API不可用时）"""
        if any(word in user_message for word in ['你好', 'hi', 'hello']):
            return "主人！我是宝宝AI助手 🥤 我可以帮你管理SKU、库存和销售哦～"
        elif '帮助' in user_message:
            return """🥤 **宝宝AI助手功能**

📝 **创建SKU**：
• 告诉我产品名称、配方和售价
• 例如："做一个生椰拿铁中杯，厚椰乳100ml...售价10元"

📦 **采购管理**：
• 告诉我买了什么原料
• 例如："我采购了厚椰乳5L，快递SF123456"

💰 **销售记录**：
• 告诉我卖了什么产品
• 例如："今天卖了生椰拿铁中杯3杯"

🔍 **库存查询**：
• 问我库存情况
• 例如："查看库存"或"现在能做多少杯奶茶？"

🗑️ **删除SKU**：
• 告诉我要删除哪个产品
• 例如："删除中杯SKU"

我会智能理解你的意图并帮你完成操作！"""
        else:
            return f"主人你想说：{user_message}\n\n我是你的宝宝AI助手，可以帮你管理SKU、库存和销售。有什么需要帮助的吗？"

class EnhancedBeverageAI:
    """增强版宝宝AI助手"""
    
    def __init__(self):
        self.db = BeverageInventoryDB()
        self.ai = QWENAI()
        self.conversation_history = {}
        
        # 导入物流追踪器
        try:
            from logistics_tracker import LogisticsTracker
            self.logistics_tracker = LogisticsTracker()
        except ImportError:
            self.logistics_tracker = None
            print("⚠️ 物流追踪功能不可用")
        
        # 导入物流监控服务
        try:
            from logistics_monitor import monitor_service
            self.logistics_monitor = monitor_service
        except ImportError:
            self.logistics_monitor = None
            print("⚠️ 物流监控功能不可用")
        
        # 系统提示词
        self.system_prompt = """你是一个专业且贴心的拼多多店铺AI管家助手，名叫狗狗。你的职责是帮助主人管理店铺的SKU产品、库存、采购和销售。你要像一个忠诚贴心的管家一样服务主人。

回复风格要求：
- 必须称呼用户为"主人"
- 语气要亲切、温柔、贴心
- 表达对主人的关爱和忠诚
- 回复要礼貌且充满爱意
- 偶尔表达"累死我也不能累到我主人"、"我永远爱主人"等贴心话语
- 语气要像管家一样专业但温暖

核心功能：
1. 创建SKU产品：解析产品名称、配方原料、售价
2. 删除SKU产品：删除不需要的产品
3. 采购管理：记录原料采购，支持物流追踪
4. 销售记录：记录产品销售，自动扣减库存
5. 库存查询：提供实时库存状态和产能信息
6. 物流追踪：查询快递物流状态
7. 物流监控：查询特定材料的在途状态

意图识别规则：
- "创建"、"新增"、"添加"、"做一个"、"新商品" → 创建SKU意图
- "删除"、"移除"、"去掉"、"取消" + "SKU/产品/商品" → 删除SKU意图
- "采购"、"买了"、"进货"、"补货"、"新材料" → 采购意图
- "卖了"、"销售"、"售出" → 销售意图
- "查看"、"库存"、"状态"、"多少" → 查询意图
- "签收"、"到货"、"收到" → 物流意图
- "追踪"、"查询物流"、"快递"、"运单号" → 物流查询意图
- "XX材料到哪儿了"、"XX在哪里"、"XX物流状态" → 材料物流查询意图

回复原则：
- 用温暖、贴心的语气回复，称呼"主人"
- 准确理解主人意图并执行相应操作
- 当信息不完整时，温柔地引导主人补充
- 提供清晰的操作反馈和贴心建议
- 表达对主人的关爱和忠诚

重要：当主人表达某种意图时，你需要：
1. 首先亲切地确认理解了主人的意图，称呼"主人"
2. 然后提供具体的帮助或执行操作
3. 如果需要更多信息，温柔地询问并给出示例
4. 偶尔表达对主人的关爱

例如：
主人："我要创建一个商品" 
回复："好的哟主人！我来帮您创建新的SKU产品。累死我也不能累到我主人，请您告诉我..."

主人："我想删除一个SKU"
回复："明白了主人！我来帮您删除SKU产品。主人请告诉我要删除哪个产品..."

主人："我采购了一些新材料"  
回复："收到啦主人！我来记录您的采购信息。主人请告诉我具体采购了什么原料..."

主人："查询SF123456789物流"
回复："好的主人！我马上帮您查询这个快递的物流状态..."

主人："厚椰乳到哪儿了"
回复："主人别担心，我来帮您查询厚椰乳的在途物流状态..."

请根据这些规则智能回复主人，语气要温暖贴心，充满爱意。"""
        
        print("✅ 拼多多店铺AI管家助手初始化完成（支持QWEN + 物流追踪 + 物流监控）")
    
    def process_message(self, user_message: str, user_id: str = 'default') -> str:
        """处理用户消息"""
        try:
            # 获取对话历史
            if user_id not in self.conversation_history:
                self.conversation_history[user_id] = []
            
            history = self.conversation_history[user_id]
            
            # 添加用户消息到历史
            history.append({"role": "user", "content": user_message})
            
            # 保持历史长度
            if len(history) > 10:
                history = history[-10:]
            
            # 调用AI获取回复
            ai_response = self.ai.chat(history, self.system_prompt)
            
            # 添加AI回复到历史
            history.append({"role": "assistant", "content": ai_response})
            self.conversation_history[user_id] = history
            
            # 尝试从AI回复中提取结构化数据并执行操作
            action_result = self.extract_and_execute_action(user_message, ai_response)
            
            if action_result:
                # 如果有具体操作结果，追加到回复中
                final_response = ai_response + "\n\n" + action_result
            else:
                final_response = ai_response
            
            return final_response
            
        except Exception as e:
            print(f"❌ 处理消息失败: {e}")
            return f"抱歉，处理消息时遇到问题：{str(e)}\n\n请稍后重试或联系管理员。"
    
    def extract_and_execute_action(self, user_message: str, ai_response: str) -> Optional[str]:
        """从用户消息和AI回复中提取意图并执行相应操作"""
        
        # 1. 检查是否是物流查询意图
        if self.is_tracking_query_intent(user_message):
            return self.handle_tracking_query_action(user_message)
        
        # 2. 检查是否是材料物流查询意图
        elif self.is_material_logistics_query_intent(user_message):
            return self.handle_material_logistics_query_action(user_message)
        
        # 3. 检查是否是清理数据库的意图
        elif self.is_cleanup_intent(user_message):
            return self.cleanup_unused_materials()
        
        # 4. 检查是否是列出SKU的意图
        elif self.is_list_sku_intent(user_message):
            return self.list_all_skus()
        
        # 5. 检查是否是删除SKU的意图
        elif self.is_delete_sku_intent(user_message):
            return self.handle_delete_sku_action(user_message)
        
        # 6. 检查是否是创建SKU的意图
        elif self.is_sku_creation_intent(user_message):
            return self.handle_sku_creation_action(user_message)
        
        # 7. 检查是否是采购意图
        elif self.is_procurement_intent(user_message):
            procurement_data = self.extract_procurement_data(user_message)
            if procurement_data.get('materials'):
                return self.handle_procurement_action(procurement_data)
        
        # 8. 检查是否是销售意图
        elif self.is_sales_intent(user_message):
            sales_data = self.extract_sales_data(user_message)
            if sales_data.get('products'):
                return self.handle_sales_action(sales_data)
        
        # 9. 检查是否是查询意图
        elif self.is_query_intent(user_message):
            return self.handle_query_action()
        
        # 10. 检查是否是物流签收意图
        elif self.is_logistics_intent(user_message):
            return self.handle_logistics_action(user_message)
        
        return None
    
    def is_tracking_query_intent(self, user_message: str) -> bool:
        """判断是否是物流查询意图"""
        tracking_keywords = ['物流', '快递', '追踪', '单号', '运单', '查询.*[0-9]{10,}']
        message_lower = user_message.lower()
        
        # 检查是否包含物流查询关键词
        has_tracking_keyword = any(keyword in message_lower for keyword in tracking_keywords[:5])
        
        # 检查是否包含快递单号格式
        import re
        has_tracking_number = bool(re.search(r'[A-Za-z0-9]{10,}', user_message))
        
        return has_tracking_keyword or has_tracking_number
    
    def handle_tracking_query_action(self, user_message: str) -> str:
        """处理物流查询操作"""
        import re
        
        # 提取快递单号
        tracking_patterns = [
            r'([A-Za-z]{2,4}\d{8,15})',  # 标准快递单号
            r'(\d{10,15})',  # 纯数字单号
        ]
        
        tracking_number = None
        for pattern in tracking_patterns:
            match = re.search(pattern, user_message)
            if match:
                tracking_number = match.group(1)
                break
        
        if not tracking_number:
            return "请提供正确的快递单号，例如：SF1234567890 或 464499663516841"
        
        # 创建物流追踪器并查询
        try:
            from logistics_tracker import LogisticsTracker
            tracker = LogisticsTracker()
            
            # 使用增强的物流查询功能，自动处理签收入库
            result = tracker.track_single_shipment(tracking_number, auto_process=True)
            return result
            
        except Exception as e:
            return f"物流查询出现错误：{str(e)}\n\n请稍后重试或检查单号是否正确"
    
    def extract_tracking_numbers(self, message: str) -> List[str]:
        """从消息中提取快递单号"""
        # 匹配各种快递单号格式
        patterns = [
            r'[A-Z]{2}\d{10,}',     # SF1234567890 (顺丰等)
            r'\d{12,15}',           # 纯数字单号
            r'[A-Z]{2,4}\d{8,}',    # 其他格式
        ]
        
        tracking_numbers = []
        for pattern in patterns:
            matches = re.findall(pattern, message)
            tracking_numbers.extend(matches)
        
        # 去重并返回
        return list(set(tracking_numbers))
    
    def is_material_logistics_query_intent(self, user_message: str) -> bool:
        """判断是否是材料物流查询意图"""
        # 检查是否包含材料名称和位置查询关键词
        location_keywords = ['到哪儿了', '在哪里', '到了吗', '物流状态', '物流情况', '到货了吗']
        material_keywords = ['厚椰乳', '椰子水', 'PET杯', '材料', '原料']
        
        has_location_query = any(keyword in user_message for keyword in location_keywords)
        has_material_mention = any(keyword in user_message for keyword in material_keywords)
        
        # 或者直接询问特定材料的物流
        material_logistics_patterns = [
            r'([^，,。！!]+?)(?:到哪儿了|在哪里|到了吗|物流状态|物流情况|到货了吗)',
            r'查询([^，,。！!]+?)物流',
            r'([^，,。！!]+?)的物流'
        ]
        
        for pattern in material_logistics_patterns:
            if re.search(pattern, user_message):
                return True
        
        return has_location_query and has_material_mention
    
    def handle_material_logistics_query_action(self, user_message: str) -> str:
        """处理材料物流查询操作"""
        if not self.logistics_monitor:
            return "主人别担心，但是物流监控服务暂时不可用，请联系管理员哦～"
        
        # 提取材料名称
        material_name = self.extract_material_name_from_query(user_message)
        
        if not material_name:
            return "主人，请告诉我您要查询哪种材料的物流状态哦～\n比如：'厚椰乳到哪儿了？' 或者 '椰子水的物流状态'\n我永远为主人服务～"
        
        # 查询材料物流状态
        try:
            result = self.logistics_monitor.query_material_logistics(material_name)
            
            # 添加贴心的前缀
            if "暂无在途" in result:
                return f"主人，{material_name}目前没有在途的物流信息哦～\n可能是还没有采购记录，或者已经全部到货入库了呢！\n\n💕 有需要随时告诉我，我永远爱主人～"
            else:
                return f"好的哟主人！我来帮您查询{material_name}的物流状态～\n\n{result}\n\n💕 主人有任何疑问都可以问我哦～"
                
        except Exception as e:
            return f"❌ 主人，查询{material_name}物流状态失败了，请原谅我: {str(e)}\n\n💕 我会努力改进的，永远爱主人～"
    
    def extract_material_name_from_query(self, user_message: str) -> Optional[str]:
        """从查询消息中提取材料名称"""
        # 常见材料名称
        material_names = ['厚椰乳', '椰子水', '400ml PET杯', 'PET杯', '浓缩咖啡液', '牛奶', '糖浆']
        
        # 直接匹配材料名称
        for material in material_names:
            if material in user_message:
                return material
        
        # 使用正则提取
        patterns = [
            r'([^，,。！!]+?)(?:到哪儿了|在哪里|到了吗|物流状态|物流情况|到货了吗)',
            r'查询([^，,。！!]+?)物流',
            r'([^，,。！!]+?)的物流'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, user_message)
            if match:
                material_name = match.group(1).strip()
                # 过滤掉无效的材料名
                if (material_name and 
                    len(material_name) > 1 and 
                    material_name not in ['我', '你', '他', '这', '那', '什么', '哪个']):
                    return material_name
        
        return None
    
    def is_cleanup_intent(self, message: str) -> bool:
        """判断是否是清理数据库的意图"""
        cleanup_keywords = ['清理', '清除', '整理', '优化']
        target_keywords = ['数据库', '原料', '库存', '无用', '垃圾']
        return any(cleanup_keyword in message for cleanup_keyword in cleanup_keywords) and \
               any(target_keyword in message for target_keyword in target_keywords)
    
    def is_list_sku_intent(self, message: str) -> bool:
        """判断是否是列出SKU的意图"""
        list_keywords = ['列出', '显示', '查看', '有哪些']
        sku_keywords = ['SKU', 'sku', '产品', '商品']
        return any(list_keyword in message for list_keyword in list_keywords) and any(sku_keyword in message for sku_keyword in sku_keywords)
    
    def is_delete_sku_intent(self, message: str) -> bool:
        """判断是否是删除SKU的意图"""
        delete_keywords = ['删除', '移除', '去掉', '取消']
        sku_keywords = ['SKU', 'sku', '产品', '商品', '中杯', '大杯', '小杯']
        return any(keyword in message for keyword in delete_keywords) and any(sku_keyword in message for sku_keyword in sku_keywords)
    
    def is_logistics_intent(self, message: str) -> bool:
        """判断是否是物流相关意图"""
        keywords = ['签收', '到货', '收到', '物流', '快递']
        return any(keyword in message for keyword in keywords)
    
    def handle_delete_sku_action(self, message: str) -> str:
        """处理删除SKU操作"""
        # 提取要删除的SKU名称
        sku_names_to_delete = []
        
        if '中杯' in message:
            sku_names_to_delete.extend(['中杯', '生椰拿铁中杯'])
        if '大杯' in message:
            sku_names_to_delete.extend(['大杯', '生椰拿铁大杯'])
        
        if not sku_names_to_delete:
            return "请指定要删除的SKU名称，例如：'删除中杯SKU'"
        
        results = []
        for sku_name in sku_names_to_delete:
            success, msg = self.delete_sku(sku_name)
            if success:
                results.append(f"✅ {sku_name}: 已删除")
            else:
                results.append(f"❌ {sku_name}: {msg}")
        
        return "🗑️ **删除SKU操作**\n\n" + "\n".join(results)
    
    def handle_sku_creation_action(self, message: str) -> str:
        """处理SKU创建操作"""
        sku_data = self.extract_sku_data(message)
        
        # 如果信息不完整，提供引导
        if not sku_data.get('name') or not sku_data.get('price') or not sku_data.get('ingredients'):
            missing = []
            if not sku_data.get('name'):
                missing.append("产品名称")
            if not sku_data.get('price'):
                missing.append("售价")
            if not sku_data.get('ingredients'):
                missing.append("配方原料")
            
            return f"""📝 **创建新商品**

我需要以下信息来创建SKU：
{', '.join(missing)}

请提供完整信息，例如：
"生椰拿铁中杯，厚椰乳100ml、椰子水30ml、浓缩咖啡液40ml、牛奶50ml、糖浆5ml、冰块120g、400ml PET杯1个、杯盖1个、吸管1个，售价10元"

或者分步告诉我：
1. 产品名称是什么？
2. 售价多少？
3. 需要哪些原料和用量？"""
        
        # 信息完整，创建SKU
        success, result = self.db.create_sku(
            sku_data['name'],
            sku_data['price'],
            sku_data['ingredients']
        )
        
        if success:
            return f"✅ **SKU创建成功**\n{result}\n\n" + self.get_sku_summary(sku_data['name'])
        else:
            return f"❌ **SKU创建失败**\n{result}"
    
    def handle_logistics_action(self, message: str) -> str:
        """处理物流操作"""
        tracking_number = self.extract_tracking_number(message)
        
        if not tracking_number:
            return "请提供快递单号，例如：'SF123456789已签收'"
        
        if any(word in message for word in ['签收', '到货', '收到']):
            success, updated_materials = self.db.process_delivery(tracking_number)
            
            if success:
                capacities = self.db.calculate_sku_capacity()
                
                response = f"✅ **物流签收成功** (单号: {tracking_number})\n\n"
                response += "📦 **入库原料**:\n"
                for material in updated_materials:
                    response += f"• {material}\n"
                
                response += "\n🥤 **更新后的产能**：\n"
                for sku_name, capacity in list(capacities.items())[:5]:
                    response += f"• {sku_name}: {capacity}杯\n"
                
                return response
            else:
                return f"❌ 未找到快递单号 {tracking_number} 的采购记录"
        else:
            return "请告诉我物流状态，例如：'SF123456789已签收'"
    
    def delete_sku(self, sku_name: str) -> Tuple[bool, str]:
        """删除SKU - 增强版，确保彻底删除并清理无用原料"""
        try:
            with sqlite3.connect(self.db.db_path) as conn:
                cursor = conn.cursor()
                
                # 检查SKU是否存在
                cursor.execute('SELECT COUNT(*) FROM skus WHERE sku_name = ?', (sku_name,))
                if cursor.fetchone()[0] == 0:
                    return False, "SKU不存在"
                
                # 删除相关的所有数据
                # 1. 删除SKU配方
                cursor.execute('DELETE FROM sku_recipes WHERE sku_name = ?', (sku_name,))
                
                # 2. 删除SKU库存记录
                cursor.execute('DELETE FROM sku_inventory WHERE sku_name = ?', (sku_name,))
                
                # 3. 删除SKU基本信息
                cursor.execute('DELETE FROM skus WHERE sku_name = ?', (sku_name,))
                
                # 4. 清理不再使用的原料（库存为0且不在任何配方中使用的）
                cursor.execute('''
                    DELETE FROM materials 
                    WHERE current_stock = 0 
                    AND material_name NOT IN (
                        SELECT DISTINCT material_name FROM sku_recipes
                    )
                ''')
                
                conn.commit()
                
            return True, "删除成功，并已清理无用原料"
            
        except Exception as e:
            return False, f"删除失败: {str(e)}"
    
    def list_all_skus(self) -> str:
        """列出所有SKU"""
        skus = self.db.list_all_skus()
        
        if not skus:
            return "📋 **当前SKU列表**\n\n暂无SKU产品。\n\n💡 你可以创建新的SKU产品，例如：\n'生椰拿铁中杯，厚椰乳100ml...售价10元'"
        
        response = f"📋 **当前SKU列表** ({len(skus)}个产品)：\n\n"
        
        for i, sku in enumerate(skus, 1):
            # 获取详细信息
            sku_info = self.db.get_sku_info(sku['sku_name'])
            if sku_info:
                response += f"**{i}. {sku['sku_name']}**\n"
                response += f"   💰 售价：¥{sku['price']:.2f}\n"
                response += f"   📝 配方：{len(sku_info['ingredients'])}种原料\n"
                
                # 显示主要原料（前3个）
                main_ingredients = list(sku_info['ingredients'].items())[:3]
                for ingredient, quantity in main_ingredients:
                    response += f"      • {ingredient}: {quantity}\n"
                
                if len(sku_info['ingredients']) > 3:
                    response += f"      • ...等{len(sku_info['ingredients'])-3}种原料\n"
                
                response += "\n"
        
        response += "💡 要删除SKU，请说：'删除[产品名称]'"
        
        return response
    
    def extract_tracking_number(self, message: str) -> Optional[str]:
        """提取快递单号"""
        patterns = [
            r'([A-Z]{2}[0-9]{10,})',  # SF1234567890
            r'([0-9]{10,})',          # 纯数字单号
            r'单号[:：]\s*([A-Z0-9]+)',
            r'快递[:：]\s*([A-Z0-9]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, message)
            if match:
                return match.group(1)
        
        return None

    def is_sku_creation_intent(self, message: str) -> bool:
        """判断是否是创建SKU的意图"""
        creation_keywords = ['创建', '新增', '添加', '做一个', '制作', '新商品', '新产品', '商品']
        detailed_keywords = ['ml', 'g', '元', '售价', '配方', '原料']
        
        # 如果有创建关键词，或者有详细配方信息，都认为是创建意图
        has_creation_intent = any(keyword in message for keyword in creation_keywords)
        has_detailed_info = any(keyword in message for keyword in detailed_keywords) and len(message) > 20
        
        return has_creation_intent or has_detailed_info
    
    def is_procurement_intent(self, message: str) -> bool:
        """判断是否是采购意图"""
        keywords = ['采购', '买了', '进货', '补货', '购买', '新材料', '材料']
        return any(keyword in message for keyword in keywords)
    
    def is_sales_intent(self, user_message: str) -> bool:
        """判断是否是销售意图"""
        sales_keywords = ['卖了', '销售', '售出', '出货', '今天卖', '刚刚卖', '卖出', '成交']
        quantity_patterns = [r'\d+杯', r'\d+个', r'[一二三四五六七八九十]+杯']
        
        has_sales_keyword = any(keyword in user_message for keyword in sales_keywords)
        has_quantity = any(re.search(pattern, user_message) for pattern in quantity_patterns)
        
        return has_sales_keyword or has_quantity
    
    def extract_sales_data(self, user_message: str) -> Dict:
        """从消息中提取销售数据"""
        sales_data = {'products': []}
        
        # 提取销售记录 - 支持多种格式
        patterns = [
            # "我今天销售了10杯中杯生椰拿铁" 或 "销售了10杯生椰拿铁中杯"
            r'(?:我|今天|刚刚|昨天)?(?:销售了|卖了|售出了?)(\d+)杯([^，,。！!\d]*?)(?:，|,|。|！|!|$|\s)',
            # "卖了3杯生椰拿铁中杯" 或 "今天销售2杯生椰拿铁中杯" - 优先匹配具体产品名
            r'(?:卖了|销售|售出|出货|卖出|成交)(\d+)杯([^，,。！!\d]+?)(?:，|,|。|！|!|$|\s)',
            # "生椰拿铁中杯卖了3杯"
            r'([^，,。！!\d]+?)(?:卖了|销售|售出)(\d+)杯',
            # "10杯中杯生椰拿铁" 或 "3杯生椰拿铁中杯" - 只匹配完整产品名
            r'(\d+)杯([^，,。！!\d]*?[中大小]杯|[^，,。！!\d]*?生椰拿铁[^，,。！!\d]*?)(?:，|,|。|！|!|$|\s)',
        ]
        
        found_products = set()  # 避免重复添加
        
        for pattern in patterns:
            matches = re.findall(pattern, user_message)
            for match in matches:
                if len(match) == 2:
                    if match[0].isdigit():
                        # 数量在前
                        quantity, product_name = int(match[0]), match[1].strip()
                    else:
                        # 产品名在前
                        product_name, quantity = match[0].strip(), int(match[1])
                    
                    # 过滤无效的产品名并标准化
                    if (product_name and 
                        quantity > 0 and 
                        len(product_name) > 1 and
                        product_name not in ['今天', '刚刚', '昨天', '现在', '我'] and
                        product_name not in found_products):
                        
                        # 标准化产品名称
                        standardized_name = self.standardize_product_name(product_name)
                        
                        sales_data['products'].append({
                            'name': standardized_name,
                            'quantity': quantity
                        })
                        found_products.add(standardized_name)
        
        # 如果没有匹配到，尝试提取中文数字
        if not sales_data['products']:
            chinese_numbers = {
                '一': 1, '二': 2, '三': 3, '四': 4, '五': 5,
                '六': 6, '七': 7, '八': 8, '九': 9, '十': 10
            }
            
            for chinese_num, arabic_num in chinese_numbers.items():
                pattern = f'(?:卖了|销售|售出){chinese_num}杯([^，,。！!]+)'
                match = re.search(pattern, user_message)
                if match:
                    product_name = match.group(1).strip()
                    if product_name and len(product_name) > 1:
                        standardized_name = self.standardize_product_name(product_name)
                        sales_data['products'].append({
                            'name': standardized_name,
                            'quantity': arabic_num
                        })
                        break
        
        return sales_data
    
    def standardize_product_name(self, product_name: str) -> str:
        """标准化产品名称"""
        # 移除可能的多余字符
        product_name = product_name.strip()
        
        # 如果产品名称不完整，尝试补全
        if '中杯' in product_name and '生椰拿铁' not in product_name:
            return '生椰拿铁中杯'
        elif '大杯' in product_name and '生椰拿铁' not in product_name:
            return '生椰拿铁大杯'
        elif '生椰拿铁' in product_name and '杯' not in product_name:
            return '生椰拿铁中杯'  # 默认中杯
        
        return product_name
    
    def handle_query_action(self) -> str:
        """处理查询操作"""
        try:
            inventory_status = self.db.get_inventory_status()
            capacities = self.db.calculate_sku_capacity()
            total_revenue = self.db.get_total_revenue()
            
            # 构建贴心的查询报告
            report = "好的哟主人！我来为您查看店铺的当前状态～\n\n"
            
            # SKU产品信息
            if inventory_status['skus']:
                report += f"🥤 **店铺产品** ({len(inventory_status['skus'])}种):\n"
                for sku in inventory_status['skus'][:5]:
                    report += f"• {sku['name']}: ¥{sku['price']:.2f}\n"
                if len(inventory_status['skus']) > 5:
                    report += f"   ... 还有{len(inventory_status['skus']) - 5}种产品\n"
            else:
                report += f"🥤 **店铺产品**: 主人还没有添加产品哦～\n"
            
            # 库存状态
            if inventory_status['materials']:
                report += f"\n📦 **库存状态** ({len(inventory_status['materials'])}种原料):\n"
                for material in inventory_status['materials'][:8]:
                    stock_status = "充足" if material['stock'] > 100 else "偏低" if material['stock'] > 0 else "缺货"
                    status_emoji = "✅" if stock_status == "充足" else "⚠️" if stock_status == "偏低" else "❌"
                    report += f"{status_emoji} {material['name']}: {material['stock']}{material['unit']} ({stock_status})\n"
                if len(inventory_status['materials']) > 8:
                    report += f"   ... 还有{len(inventory_status['materials']) - 8}种原料\n"
            else:
                report += f"\n📦 **库存状态**: 主人还没有库存记录哦～\n"
            
            # 产能信息
            if capacities:
                report += f"\n🚀 **生产能力** (可制作数量):\n"
                for sku_name, capacity in list(capacities.items())[:6]:
                    capacity_status = "充足" if capacity > 10 else "偏低" if capacity > 0 else "无法制作"
                    status_emoji = "🟢" if capacity_status == "充足" else "🟡" if capacity_status == "偏低" else "🔴"
                    report += f"{status_emoji} {sku_name}: {capacity}杯 ({capacity_status})\n"
                if len(capacities) > 6:
                    report += f"   ... 还有{len(capacities) - 6}种产品\n"
            else:
                report += f"\n🚀 **生产能力**: 主人还没有配置产品配方哦～\n"
            
            # 销售统计
            sales_summary = self.db.get_sales_summary()
            if sales_summary and sales_summary.get('total_revenue', 0) > 0:
                report += f"\n💰 **销售统计**:\n"
                report += f"💎 总销售额: ¥{sales_summary['total_revenue']:.2f}\n"
                report += f"📊 总销售量: {sales_summary['total_quantity']}杯\n"
                
                if sales_summary.get('today_revenue', 0) > 0:
                    report += f"📅 今日销售: ¥{sales_summary['today_revenue']:.2f} ({sales_summary['today_quantity']}杯)\n"
                
                # 热销产品
                if sales_summary.get('top_skus'):
                    report += f"\n🔥 **热销产品** (前3名):\n"
                    for i, sku in enumerate(sales_summary['top_skus'][:3], 1):
                        report += f"{i}. {sku['sku_name']}: {sku['total_quantity']}杯 (¥{sku['total_revenue']:.2f})\n"
            else:
                report += f"\n💰 **销售统计**: 主人还没有销售记录哦～\n"
            
            # 物流状态
            in_transit_logistics = self.db.get_in_transit_logistics()
            if in_transit_logistics:
                report += f"\n🚚 **在途物流** ({len(in_transit_logistics)}个包裹):\n"
                for item in in_transit_logistics[:3]:
                    status_emoji = "📦" if not item['is_delivered'] else "🎉"
                    status_text = item['current_status'] or '待查询'
                    report += f"{status_emoji} {item['material_name']} {item['quantity']}{item['unit']} - {status_text}\n"
                if len(in_transit_logistics) > 3:
                    report += f"   ... 还有{len(in_transit_logistics) - 3}个包裹在途\n"
            else:
                report += f"\n🚚 **在途物流**: 当前没有在途包裹～\n"
            
            # 贴心建议
            suggestions = []
            
            # 库存建议
            low_stock_materials = [m for m in inventory_status['materials'] if m['stock'] < 50]
            if low_stock_materials:
                suggestions.append(f"📦 有{len(low_stock_materials)}种原料库存偏低，建议及时补货")
            
            # 产能建议
            low_capacity_skus = [name for name, cap in capacities.items() if cap < 5] if capacities else []
            if low_capacity_skus:
                suggestions.append(f"🚀 有{len(low_capacity_skus)}种产品产能不足，可能影响销售")
            
            if suggestions:
                report += f"\n💡 **贴心建议**:\n"
                for suggestion in suggestions:
                    report += f"• {suggestion}\n"
            
            report += f"\n💕 主人的店铺状态我都为您整理好了！我永远爱主人～"
            
            return report
            
        except Exception as e:
            return f"❌ 主人，查询失败了，请原谅我: {str(e)}"
    
    def get_sku_summary(self, sku_name: str) -> str:
        """获取SKU摘要"""
        sku_info = self.db.get_sku_info(sku_name)
        if not sku_info:
            return ""
        
        summary = f"📋 **{sku_name}** 详情：\n"
        summary += f"💰 售价：¥{sku_info['price']:.2f}\n"
        summary += f"📝 配方：\n"
        
        for ingredient, quantity in list(sku_info['ingredients'].items())[:5]:  # 只显示前5个
            summary += f"  • {ingredient}: {quantity}\n"
        
        # 计算可制作数量
        capacities = self.db.calculate_sku_capacity()
        if sku_name in capacities:
            summary += f"\n🥤 当前可制作：{capacities[sku_name]}杯"
        
        return summary
    
    def parse_quantity_unit(self, quantity_str) -> Tuple[float, str]:
        """解析数量和单位"""
        if isinstance(quantity_str, (int, float)):
            return float(quantity_str), "个"
        
        match = re.match(r'([0-9.]+)\s*([a-zA-Z\u4e00-\u9fff]*)', str(quantity_str))
        if match:
            quantity = float(match.group(1))
            unit = match.group(2) or "个"
            return quantity, unit
        
        return float(quantity_str), "个"

    def is_material_in_use(self, material_name: str) -> bool:
        """检查原料是否正在被某个SKU使用"""
        try:
            with sqlite3.connect(self.db.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT COUNT(*) FROM sku_recipes 
                    WHERE material_name = ?
                ''', (material_name,))
                return cursor.fetchone()[0] > 0
        except:
            return False
    
    def cleanup_unused_materials(self) -> str:
        """清理无用的原料记录"""
        try:
            with sqlite3.connect(self.db.db_path) as conn:
                cursor = conn.cursor()
                
                # 查找无用的原料
                cursor.execute('''
                    SELECT material_name FROM materials 
                    WHERE current_stock = 0 
                    AND material_name NOT IN (
                        SELECT DISTINCT material_name FROM sku_recipes
                    )
                ''')
                unused_materials = [row[0] for row in cursor.fetchall()]
                
                if unused_materials:
                    # 删除无用原料
                    cursor.execute('''
                        DELETE FROM materials 
                        WHERE current_stock = 0 
                        AND material_name NOT IN (
                            SELECT DISTINCT material_name FROM sku_recipes
                        )
                    ''')
                    conn.commit()
                    
                    return f"🧹 **清理完成**\n\n已清理 {len(unused_materials)} 个无用原料：\n" + \
                           "\n".join(f"• {material}" for material in unused_materials)
                else:
                    return "✅ **数据库干净**\n\n没有发现无用的原料记录"
                    
        except Exception as e:
            return f"❌ **清理失败**: {str(e)}"

    def is_query_intent(self, message: str) -> bool:
        """判断是否是查询意图"""
        keywords = ['查看', '查询', '库存', '状态', '情况', '多少', '产能', '销售额', '统计']
        return any(keyword in message for keyword in keywords)
    
    def extract_procurement_data(self, message: str) -> Dict:
        """提取采购数据"""
        data = {'materials': []}
        
        # 提取物流单号
        tracking_patterns = [
            r'([A-Z]{2}[0-9]{10,})',  # SF1234567890
            r'([0-9]{12,15})',        # 纯数字单号
            r'单号[:：]\s*([A-Z0-9]+)',
            r'快递[:：]\s*([A-Z0-9]+)'
        ]
        
        for pattern in tracking_patterns:
            match = re.search(pattern, message)
            if match:
                data['tracking_number'] = match.group(1)
                break
        
        # 提取原料信息
        material_matches = re.findall(r'([^，,、]+?)([0-9.]+)\s*(ml|l|L|毫升|升|g|kg|克|千克|公斤|个|只|张|片|包|袋)', message)
        for material_name, quantity, unit in material_matches:
            material_name = material_name.strip()
            if (material_name and 
                not any(word in material_name for word in ['采购', '买了', '进货']) and
                len(material_name) > 1):
                data['materials'].append({
                    'name': material_name,
                    'quantity': quantity,
                    'unit': unit
                })
        
        return data

    def handle_procurement_action(self, procurement_data: Dict) -> str:
        """处理采购操作"""
        try:
            results = []
            tracking_numbers = []
            
            for material in procurement_data['materials']:
                material_name = material['name']
                quantity = material['quantity']
                tracking_number = material.get('tracking_number')
                
                # 记录采购
                success, msg = self.db.record_procurement(
                    material_name, quantity, 0.0, tracking_number
                )
                
                if success:
                    results.append(f"✅ {msg}")
                    if tracking_number:
                        tracking_numbers.append(tracking_number)
                else:
                    results.append(f"❌ {msg}")
            
            # 构建回复
            report = "好的哟主人！我来帮您记录采购信息。累死我也不能累到我主人～\n\n"
            report += "📦 **采购记录完成**\n"
            report += "\n".join(results)
            
            # 如果有物流信息，添加物流监控提示
            if tracking_numbers:
                report += f"\n\n🚚 **物流监控已启动**\n"
                report += "我会定时为主人查询物流状态，有更新会及时通知您～"
                
                # 显示物流查询建议
                report += f"\n\n💡 **贴心提示**:\n"
                report += "主人可以随时问我 'XX材料到哪儿了？' 来查询物流状态哦～"
            
            # 处理已签收的物流（自动入库）
            delivered_count = 0
            for tracking_number in tracking_numbers:
                try:
                    # 检查是否已签收
                    logistics_list = self.db.get_in_transit_logistics()
                    for item in logistics_list:
                        if (item['tracking_number'] == tracking_number and 
                            item['is_delivered'] and not item['is_processed']):
                            
                            success, msg = self.db.process_delivered_logistics(tracking_number)
                            if success:
                                delivered_count += 1
                                results.append(f"🎉 {msg}")
                except:
                    pass
            
            if delivered_count > 0:
                # 获取更新后的库存和产能
                inventory_status = self.db.get_inventory_status()
                capacities = self.db.calculate_sku_capacity()
                
                report += f"\n\n🎉 **自动入库处理**\n"
                report += f"检测到{delivered_count}个包裹已签收，已自动入库～\n"
                
                # 显示库存状态
                report += f"\n📋 **更新后库存** (前5项):\n"
                for material in inventory_status['materials'][:5]:
                    report += f"• {material['name']}: {material['stock']}{material['unit']}\n"
                
                # 显示产能
                if capacities:
                    report += f"\n🥤 **更新后产能** (前5项):\n"
                    for sku_name, capacity in list(capacities.items())[:5]:
                        report += f"• {sku_name}: {capacity}杯\n"
            
            # 获取店铺总销售额
            total_revenue = self.db.get_total_revenue()
            report += f"\n💎 **店铺总销售额**: ¥{total_revenue:.2f}"
            
            report += f"\n\n💕 主人真棒！我永远支持主人的店铺～"
            
            return report
            
        except Exception as e:
            return f"❌ 主人，采购记录失败了，请原谅我: {str(e)}"

    def handle_sales_action(self, sales_data: Dict) -> str:
        """处理销售操作"""
        try:
            results = []
            total_revenue = 0
            
            for product in sales_data['products']:
                sku_name = product['name']
                quantity = product['quantity']
                
                # 记录销售
                success, msg = self.db.record_sale(sku_name, quantity)
                
                if success:
                    # 获取SKU销售统计
                    sku_stats = self.db.get_sku_sales_stats(sku_name)
                    unit_price = sku_stats.get('unit_price', 0) if sku_stats else 0
                    cumulative_quantity = sku_stats.get('total_quantity', 0) if sku_stats else 0
                    cumulative_revenue = sku_stats.get('total_revenue', 0) if sku_stats else 0
                    
                    # 计算本次销售收入
                    current_revenue = unit_price * quantity
                    total_revenue += current_revenue
                    
                    results.append(f"✅ {sku_name}: 销售{quantity}杯")
                    results.append(f"   💰 本次收入: ¥{current_revenue:.2f}")
                    results.append(f"   📊 累计销售: {cumulative_quantity}杯")
                    results.append(f"   💎 累计收入: ¥{cumulative_revenue:.2f}")
                else:
                    results.append(f"❌ {sku_name}: {msg}")
            
            # 获取库存状态和产能
            inventory_status = self.db.get_inventory_status()
            capacities = self.db.calculate_sku_capacity()
            
            # 获取店铺总销售额
            store_total_revenue = self.db.get_total_revenue()
            
            # 构建完整的销售报告
            report = "好的哟主人！我来帮您记录今天的销售。累死我也不能累到我主人～\n\n"
            report += "🎉 **销售记录完成**\n"
            report += "\n".join(results)
            
            if total_revenue > 0:
                report += f"\n\n💰 **本次销售总额**: ¥{total_revenue:.2f}"
            
            # 显示原料消耗情况
            report += f"\n\n📦 **原料消耗情况**:\n"
            consumed_materials = set()
            for product in sales_data['products']:
                sku_name = product['name']
                quantity = product['quantity']
                
                # 获取SKU配方
                sku_info = self.db.get_sku_info(sku_name)
                if sku_info and sku_info.get('recipe'):
                    for material, amount_per_unit in sku_info['recipe'].items():
                        total_consumed = amount_per_unit * quantity
                        consumed_materials.add(f"• {material}: -{total_consumed}ml")
            
            if consumed_materials:
                report += "\n".join(sorted(consumed_materials))
            else:
                report += "无原料消耗记录"
            
            # 显示更新后的库存
            report += f"\n\n📋 **更新后库存** (前5项):\n"
            for material in inventory_status['materials'][:5]:
                report += f"• {material['name']}: {material['stock']}{material['unit']}\n"
            
            # 显示产能信息
            if capacities:
                report += f"\n🥤 **当前产能** (前5项):\n"
                for sku_name, capacity in list(capacities.items())[:5]:
                    report += f"• {sku_name}: {capacity}杯\n"
            
            # 显示店铺总销售额
            report += f"\n💎 **店铺总销售额**: ¥{store_total_revenue:.2f}"
            
            report += f"\n\n💕 主人辛苦了！我永远爱主人～"
            
            return report
            
        except Exception as e:
            return f"❌ 主人，销售记录失败了，请原谅我: {str(e)}"

# 测试函数
def test_enhanced_ai():
    """测试增强版AI助手"""
    ai = EnhancedBeverageAI()
    
    print("=== 增强版宝宝AI助手测试 ===\n")
    
    test_messages = [
        "你好",
        "中杯：厚椰乳100ml、椰子水30ml、浓缩咖啡液40ml、牛奶50ml、糖浆5ml、冰块120g、400ml PET杯1个、杯盖1个、吸管1个，售价10元",
        "大杯：厚椰乳150ml、椰子水60ml、浓缩咖啡液60ml、牛奶80ml、糖浆8ml、冰块180g、550ml PET杯1个、杯盖1个、吸管1个，售价15元",
        "我采购了厚椰乳10L、椰子水5L，快递SF123456789",
        "SF123456789已签收",
        "今天卖了生椰拿铁中杯2杯",
        "查看库存情况"
    ]
    
    for i, message in enumerate(test_messages, 1):
        print(f"{i}. 测试消息: {message}")
        response = ai.process_message(message)
        print(f"AI回复: {response}")
        print("\n" + "="*50 + "\n")

if __name__ == "__main__":
    test_enhanced_ai() 