import re
import json

MAJOR_CATEGORY_MAP = {
    '01': '业绩信息',
    '02': '分红送配',
    '03': '股份变动',
    '04': '融资公告',
    '05': '重大事项',
    '06': '关联交易',
    '07': '股权激励',
    '08': '回购公告',
    '09': '风险提示',
    '10': '其他公告'
}

TITLE_KEYWORDS = [
    (['回购', '股份回购'], '08', '股份回购公告'),
    (['募集资金', '募投项目'], '04', '融资公告'),
    (['减持', '减持计划'], '03', '减持公告'),
    (['重组', '重大资产重组'], '05', '重大资产重组公告'),
    (['股权激励', '限制性股票', '股票期权'], '07', '股权激励公告'),
    (['业绩预告', '业绩快报'], '01', '业绩预告公告'),
    (['分红', '送股', '转增'], '02', '分红送配公告'),
    (['风险提示', '警示'], '09', '风险提示公告')
]

SENTIMENT_RULES = {
    'positive': ['02', '07', '08'],
    'negative': ['03', '09'],
    'neutral': ['01', '04', '05', '06', '10']
}

SUB_CATEGORY_MAP = {
    '01': {
        '01': '业绩预告',
        '02': '业绩快报',
        '03': '业绩报告',
        '99': '其他'
    },
    '02': {
        '01': '分红方案',
        '02': '送股转增',
        '99': '其他'
    },
    '03': {
        '01': '减持公告',
        '02': '增持公告',
        '03': '股份变动',
        '99': '其他'
    },
    '04': {
        '01': '募集资金',
        '02': '募投项目',
        '99': '其他'
    },
    '05': {
        '01': '重大重组',
        '02': '重大合同',
        '99': '其他'
    },
    '06': {
        '01': '关联交易',
        '99': '其他'
    },
    '07': {
        '01': '股权激励',
        '02': '限制性股票',
        '03': '股票期权',
        '99': '其他'
    },
    '08': {
        '01': '股份回购',
        '99': '其他'
    },
    '09': {
        '01': '风险提示',
        '02': '异常波动',
        '99': '其他'
    },
    '10': {
        '99': '其他'
    }
}

MINOR_CATEGORY_MAP = {
    '01': {
        '01': {
            '01': '年度业绩预告',
            '02': '半年度业绩预告',
            '03': '季度业绩预告',
            '05': '业绩预告修正',
            '12': '业绩快报',
            '15': '业绩报告',
            '99': '其他'
        }
    },
    '08': {
        '01': {
            '01': '回购进展',
            '99': '其他'
        }
    }
}

def get_sub_category(major_code, sub_code):
    if major_code in SUB_CATEGORY_MAP:
        if sub_code in SUB_CATEGORY_MAP[major_code]:
            return SUB_CATEGORY_MAP[major_code][sub_code]
    return ""

def get_minor_category(major_code, sub_code, minor_code):
    if major_code in MINOR_CATEGORY_MAP:
        if sub_code in MINOR_CATEGORY_MAP[major_code]:
            if minor_code in MINOR_CATEGORY_MAP[major_code][sub_code]:
                return MINOR_CATEGORY_MAP[major_code][sub_code][minor_code]
    return ""

def parse_announcement(announcement_type, title):
    if not announcement_type or not title:
        return {
            "majorCategory": "",
            "majorCode": "",
            "subCategory": "",
            "subCode": "",
            "minorCategory": "",
            "minorCode": "",
            "description": "缺少输入参数announcementType或title，无法解析公告类型",
            "sentiment": "neutral",
            "confidence": 0
        }
    
    major_code = None
    description = ""
    confidence = 80
    
    for keywords, code, desc in TITLE_KEYWORDS:
        for keyword in keywords:
            if keyword in title:
                major_code = code
                description = desc
                confidence = 95
                break
        if major_code:
            break
    
    codes = announcement_type.split('||')
    longest_code = max(codes, key=len) if codes else ''
    
    if not major_code and longest_code:
        major_code = longest_code[:2]
    
    if not major_code:
        major_code = '10'
    
    major_category = MAJOR_CATEGORY_MAP.get(major_code, '其他公告')
    
    sub_code = longest_code[2:4] if len(longest_code) >= 4 else ''
    minor_code = longest_code[4:6] if len(longest_code) >= 6 else ''
    
    sub_category = get_sub_category(major_code, sub_code)
    minor_category = get_minor_category(major_code, sub_code, minor_code)
    
    sentiment = 'neutral'
    if major_code in SENTIMENT_RULES['positive']:
        sentiment = 'positive'
    elif major_code in SENTIMENT_RULES['negative']:
        sentiment = 'negative'
    
    if '预增' in title:
        sentiment = 'positive'
    elif '预减' in title:
        sentiment = 'negative'
    
    if not description:
        description = major_category + "公告"
    
    return {
        "majorCategory": major_category,
        "majorCode": major_code,
        "subCategory": sub_category,
        "subCode": sub_code,
        "minorCategory": minor_category,
        "minorCode": minor_code,
        "description": description,
        "sentiment": sentiment,
        "confidence": confidence
    }

def parse_input(input_text):
    code_match = re.search(r'编码\s*[：:]\s*([^\n标题]+)', input_text)
    title_match = re.search(r'标题\s*[：:]\s*([^\n]+)', input_text)
    
    if not code_match or not title_match:
        json_match = re.search(r'\{.*\}', input_text, re.DOTALL)
        if json_match:
            try:
                data = json.loads(json_match.group())
                if 'announcementType' in data and 'title' in data:
                    return parse_announcement(data['announcementType'], data['title'])
            except:
                pass
        
        return {
            "majorCategory": "",
            "majorCode": "",
            "subCategory": "",
            "subCode": "",
            "minorCategory": "",
            "minorCode": "",
            "description": "输入格式不正确，请按照指定格式输入：编码：xxx||xxx 标题：xxx公告标题",
            "sentiment": "neutral",
            "confidence": 0
        }
    
    announcement_type = code_match.group(1).strip()
    title = title_match.group(1).strip()
    
    return parse_announcement(announcement_type, title)

if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1:
        input_text = sys.argv[1]
        result = parse_input(input_text)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(json.dumps({
            "majorCategory": "",
            "majorCode": "",
            "subCategory": "",
            "subCode": "",
            "minorCategory": "",
            "minorCode": "",
            "description": "缺少输入参数",
            "sentiment": "neutral",
            "confidence": 0
        }, ensure_ascii=False, indent=2))