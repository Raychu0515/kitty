import re
import json
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass

@dataclass
class ParsedCommand:
    """解析后的指令结构"""
    command_type: str  # 'sale', 'purchase', 'query', 'unknown'
    product_name: str = ""
    part_name: str = ""
    quantity: int = 0
    specification: str = ""  # 产品规格（如颜色、版本等）
    tracking_number: str = ""
    courier_company: str = ""
    confidence: float = 0.0
    raw_message: str = ""

class NLPParser:
    """自然语言解析器 - 理解女朋友的微信消息"""
    
    def __init__(self):
        # 销售关键词模式
        self.sale_patterns = [
            r'(?:今天|刚才|刚刚)?(?:卖了|卖掉|销售|出售)(?:了)?(\d+)(?:个|件|台|只)?(?:的)?(.+?)(?:给|了|。|$)',
            r'(?:出货|发货)(?:了)?(\d+)(?:个|件|台|只)?(.+?)(?:给|了|。|$)',
            r'(.+?)(?:卖了|卖出|销售)(\d+)(?:个|件|台|只)?(?:。|$)',
            r'(\d+)(?:个|件|台|只)(.+?)(?:卖了|卖掉|售出)(?:。|$)'
        ]
        
        # 采购关键词模式
        self.purchase_patterns = [
            r'(?:今天|刚才|刚刚)?(?:买了|采购|进货|补货)(?:了)?(\d+)(?:个|件|台|只)?(?:的)?(.+?)(?:，|,)?(?:单号|物流|快递)?(?:：|:)?([A-Za-z0-9]+)?',
            r'(?:补充|增加)(?:了)?(\d+)(?:个|件|台|只)?(.+?)(?:，|,)?(?:单号|物流|快递)?(?:：|:)?([A-Za-z0-9]+)?',
            r'(.+?)(?:买了|采购|进货)(\d+)(?:个|件|台|只)?(?:，|,)?(?:单号|物流|快递)?(?:：|:)?([A-Za-z0-9]+)?'
        ]
        
        # 查询关键词模式
        self.query_patterns = [
            r'(?:现在|目前|还)(?:有|剩)(?:多少|几个)?(.+?)(?:库存|了|？|\?|。|$)',
            r'(.+?)(?:库存|剩余|还有)(?:多少|几个)?(?:？|\?|。|$)',
            r'(?:查看|查询|看看)(.+?)(?:库存|情况)(?:？|\?|。|$)',
            r'库存(?:情况|状态|查询)(?:？|\?|。|$)'
        ]
        
        # 快递公司识别
        self.courier_companies = {
            'sf': '顺丰', 'shunfeng': '顺丰', '顺丰': '顺丰',
            'yt': '圆通', 'yuantong': '圆通', '圆通': '圆通',
            'sto': '申通', 'shentong': '申通', '申通': '申通',
            'ems': 'EMS', 'EMS': 'EMS',
            'zt': '中通', 'zhongtong': '中通', '中通': '中通',
            'yunda': '韵达', '韵达': '韵达',
            'jd': '京东', '京东': '京东',
            'zjs': '宅急送', '宅急送': '宅急送'
        }
        
        # 产品名称标准化（支持模糊匹配）
        self.product_mapping = {
            '手机壳': ['手机壳', '壳子', '保护壳', '手机套', '壳'],
            '手机支架': ['手机支架', '支架', '手机架', '架子'],
            '手机套装': ['手机套装', '套装', '套餐'],
            '数据线': ['数据线', '充电线', '线'],
            '充电器': ['充电器', '充电头', '电源'],
            '耳机': ['耳机', '耳麦', '头戴式耳机']
        }
        
        # 规格识别模式
        self.specification_mapping = {
            '黑色': ['黑色', '黑', '黑的'],
            '白色': ['白色', '白', '白的'],
            '透明': ['透明', '透明的', '透明色'],
            '标准版': ['标准版', '标准', '普通版', '基础版'],
            '升级版': ['升级版', '高级版', '专业版'],
            '基础套装': ['基础套装', '基础', '标准套装'],
            '豪华套装': ['豪华套装', '豪华', '高级套装', '完整套装']
        }
        
        # 配件名称标准化
        self.part_mapping = {
            '外壳': ['外壳', '壳体', '塑料壳', '机壳'],
            '螺丝': ['螺丝', '螺钉', '螺栓', '钉子'],
            '包装盒': ['包装盒', '盒子', '包装', '纸盒', '外包装'],
            '说明书': ['说明书', '使用说明', '操作手册', '手册']
        }
    
    def normalize_product_name(self, raw_name: str) -> str:
        """标准化产品名称"""
        raw_name = raw_name.strip()
        for standard_name, aliases in self.product_mapping.items():
            for alias in aliases:
                if alias in raw_name:
                    return standard_name
        return raw_name
    
    def extract_specification(self, raw_message: str) -> str:
        """提取产品规格"""
        raw_message = raw_message.lower()
        for standard_spec, aliases in self.specification_mapping.items():
            for alias in aliases:
                if alias in raw_message:
                    return standard_spec
        return ""
    
    def normalize_part_name(self, raw_name: str) -> str:
        """标准化配件名称"""
        raw_name = raw_name.strip()
        for standard_name, aliases in self.part_mapping.items():
            for alias in aliases:
                if alias in raw_name:
                    return standard_name
        return raw_name
    
    def extract_tracking_info(self, message: str) -> Tuple[str, str]:
        """提取物流单号和快递公司"""
        tracking_number = ""
        courier_company = ""
        
        # 提取物流单号（字母+数字组合，长度6-20位）
        tracking_patterns = [
            r'(?:单号|物流|快递|运单)(?:：|:|\s*)([A-Za-z0-9]{6,20})',
            r'([A-Za-z]{2,4}\d{8,15})',  # 标准快递单号格式
            r'(\d{10,15})',  # 纯数字单号
        ]
        
        for pattern in tracking_patterns:
            match = re.search(pattern, message)
            if match:
                tracking_number = match.group(1)
                break
        
        # 识别快递公司
        message_lower = message.lower()
        for key, company in self.courier_companies.items():
            if key in message_lower or company in message:
                courier_company = company
                break
        
        # 根据单号前缀自动识别快递公司
        if tracking_number and not courier_company:
            prefix = tracking_number[:2].upper()
            if prefix in ['SF', 'S0']:
                courier_company = '顺丰'
            elif prefix in ['YT', 'YU']:
                courier_company = '圆通'
            elif prefix in ['ST', 'SH']:
                courier_company = '申通'
            elif prefix in ['ZT', 'ZH']:
                courier_company = '中通'
            elif prefix.startswith('E'):
                courier_company = 'EMS'
        
        return tracking_number, courier_company
    
    def parse_sale_message(self, message: str) -> ParsedCommand:
        """解析销售消息"""
        for pattern in self.sale_patterns:
            match = re.search(pattern, message, re.IGNORECASE)
            if match:
                groups = match.groups()
                
                # 尝试不同的分组顺序
                if len(groups) >= 2:
                    # 模式1: 数量 + 产品名称
                    try:
                        quantity = int(groups[0])
                        product_name = self.normalize_product_name(groups[1])
                        
                        specification = self.extract_specification(message)
                        return ParsedCommand(
                            command_type='sale',
                            product_name=product_name,
                            quantity=quantity,
                            specification=specification,
                            confidence=0.9,
                            raw_message=message
                        )
                    except (ValueError, IndexError):
                        # 模式2: 产品名称 + 数量
                        try:
                            product_name = self.normalize_product_name(groups[0])
                            quantity = int(groups[1])
                            
                            specification = self.extract_specification(message)
                            return ParsedCommand(
                                command_type='sale',
                                product_name=product_name,
                                quantity=quantity,
                                specification=specification,
                                confidence=0.8,
                                raw_message=message
                            )
                        except (ValueError, IndexError):
                            continue
        
        return ParsedCommand(command_type='unknown', raw_message=message)
    
    def parse_purchase_message(self, message: str) -> ParsedCommand:
        """解析采购消息"""
        tracking_number, courier_company = self.extract_tracking_info(message)
        
        for pattern in self.purchase_patterns:
            match = re.search(pattern, message, re.IGNORECASE)
            if match:
                groups = match.groups()
                
                try:
                    # 尝试解析数量和配件名称
                    if len(groups) >= 2:
                        quantity = int(groups[0])
                        part_name = self.normalize_part_name(groups[1])
                        
                        # 如果模式中没有捕获到单号，使用之前提取的
                        if len(groups) >= 3 and groups[2]:
                            tracking_number = groups[2]
                        
                        return ParsedCommand(
                            command_type='purchase',
                            part_name=part_name,
                            quantity=quantity,
                            tracking_number=tracking_number,
                            courier_company=courier_company,
                            confidence=0.9 if tracking_number else 0.7,
                            raw_message=message
                        )
                except (ValueError, IndexError):
                    continue
        
        return ParsedCommand(command_type='unknown', raw_message=message)
    
    def parse_query_message(self, message: str) -> ParsedCommand:
        """解析查询消息"""
        for pattern in self.query_patterns:
            match = re.search(pattern, message, re.IGNORECASE)
            if match:
                groups = match.groups()
                
                if groups and groups[0]:
                    # 查询特定配件或产品
                    item_name = groups[0].strip()
                    
                    # 判断是配件还是产品
                    normalized_part = self.normalize_part_name(item_name)
                    normalized_product = self.normalize_product_name(item_name)
                    
                    if normalized_part in self.part_mapping:
                        return ParsedCommand(
                            command_type='query',
                            part_name=normalized_part,
                            confidence=0.9,
                            raw_message=message
                        )
                    elif normalized_product in self.product_mapping:
                        return ParsedCommand(
                            command_type='query',
                            product_name=normalized_product,
                            confidence=0.8,
                            raw_message=message
                        )
                else:
                    # 查询所有库存
                    return ParsedCommand(
                        command_type='query',
                        confidence=0.8,
                        raw_message=message
                    )
        
        return ParsedCommand(command_type='unknown', raw_message=message)
    
    def parse_message(self, message: str) -> ParsedCommand:
        """解析微信消息的主入口"""
        if not message or not message.strip():
            return ParsedCommand(command_type='unknown', raw_message=message)
        
        message = message.strip()
        
        # 按优先级尝试解析不同类型的消息
        
        # 1. 销售消息（卖了、销售、出货等）
        sale_keywords = ['卖了', '卖掉', '销售', '出售', '出货', '发货']
        if any(keyword in message for keyword in sale_keywords):
            result = self.parse_sale_message(message)
            if result.command_type != 'unknown':
                return result
        
        # 2. 采购消息（买了、采购、进货、补货等）
        purchase_keywords = ['买了', '采购', '进货', '补货', '补充', '增加']
        if any(keyword in message for keyword in purchase_keywords):
            result = self.parse_purchase_message(message)
            if result.command_type != 'unknown':
                return result
        
        # 3. 查询消息（库存、还有、剩余等）
        query_keywords = ['库存', '还有', '剩余', '多少', '查看', '查询']
        if any(keyword in message for keyword in query_keywords):
            result = self.parse_query_message(message)
            if result.command_type != 'unknown':
                return result
        
        # 4. 如果都不匹配，返回未知指令
        return ParsedCommand(command_type='unknown', raw_message=message, confidence=0.0)


def test_nlp_parser():
    """测试自然语言解析器"""
    parser = NLPParser()
    
    test_messages = [
        # 销售测试
        "今天卖了5个手机壳",
        "刚刚卖掉3个壳子给客户",
        "出货了10台手机支架",
        "手机壳销售2个",
        
        # 采购测试
        "买了100个螺丝，顺丰SF123456789",
        "刚采购50个外壳，单号：YT9876543210",
        "补货了200个包装盒",
        "螺丝进货30个 中通ZT555666777",
        
        # 查询测试
        "现在还有多少螺丝？",
        "外壳库存情况",
        "查看包装盒剩余",
        "库存查询",
        
        # 模糊测试
        "壳子不够了",
        "今天收到了螺丝",
        "手机支架卖完了"
    ]
    
    print("=== 自然语言解析测试 ===")
    for message in test_messages:
        result = parser.parse_message(message)
        print(f"\n原文: {message}")
        print(f"解析: {result.command_type}")
        if result.command_type == 'sale':
            print(f"  产品: {result.product_name}, 数量: {result.quantity}")
        elif result.command_type == 'purchase':
            print(f"  配件: {result.part_name}, 数量: {result.quantity}")
            if result.tracking_number:
                print(f"  单号: {result.tracking_number} ({result.courier_company})")
        elif result.command_type == 'query':
            if result.part_name:
                print(f"  查询配件: {result.part_name}")
            elif result.product_name:
                print(f"  查询产品: {result.product_name}")
            else:
                print(f"  查询所有库存")
        print(f"  置信度: {result.confidence:.1f}")


if __name__ == "__main__":
    test_nlp_parser() 