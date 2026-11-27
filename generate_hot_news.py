#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成热点新闻数据文件
从9个事业部早报中提取"今日关注"新闻，随机抽取5条，生成hot_news_data.json

容错逻辑：
- 检查事业部JSON的"报告时间"字段
- 如果不是今天，则沿用昨天的hot_news_data.json（不覆盖）
- 如果是今天，则生成新数据

URL搜索逻辑：
- 对每条新闻，用Tavily API搜索相关链接（优先）
- 如果Tavily不可用，回退到Bing搜索
- 过滤付费墙网站，取第一个有效链接
- 写入 url 和 url_source 字段
"""

import json
import random
import os
import re
import urllib.request
import urllib.parse
from datetime import datetime, date, timedelta
from html import unescape

# 加载 .env 文件中的环境变量（如果存在）
# 【2026-11-06 P0 修复】python-dotenv 未安装时必须回退到内置解析器，
# 否则 os.environ['TAVILY_API_KEY'] 为空 → Tavily 主源被完全跳过
# → 仅剩 Bing/EastMoney（长期失效）→ 全部退化为 cls.cn 搜索页 URL → 前端跳转不对
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("[信息] 已加载 .env 文件（python-dotenv）")
except ImportError:
    print("[提示] python-dotenv 未安装，改用内置 .env 解析器")


def _load_env_fallback(env_path='.env'):
    """
    【2026-11-06 P0 新增】零依赖 .env 解析器（python-dotenv 缺失时的回退）。

    解析规则（兼容 dotenv 常见写法）：
      - 忽略空行与 # 开头的注释行
      - 支持 KEY=VALUE / KEY = VALUE / "KEY=VALUE"（值两端空格自动去除）
      - 支持单引号/双引号包裹的值（自动剥壳）
      - 不覆盖已存在的真实环境变量（真实环境变量优先级更高）
    """
    if not os.path.exists(env_path):
        return 0
    loaded = 0
    try:
        with open(env_path, 'r', encoding='utf-8') as f:
            for raw in f:
                line = raw.strip()
                if not line or line.startswith('#') or '=' not in line:
                    continue
                # 跳过 export KEY=VALUE 前缀
                if line.startswith('export '):
                    line = line[len('export '):].strip()
                key, _, val = line.partition('=')
                key = key.strip()
                if not key or not key.replace('_', '').isalnum():
                    continue
                val = val.strip()
                # 剥除成对引号
                if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
                    val = val[1:-1]
                if not val:
                    continue
                # 真实环境变量优先，不覆盖
                if os.environ.get(key):
                    continue
                os.environ[key] = val
                loaded += 1
    except Exception as e:
        print(f"[警告] 内置 .env 解析失败: {e}")
        return loaded
    if loaded:
        print(f"[信息] 内置解析器已加载 .env（{loaded} 个变量）")
    return loaded


_load_env_fallback()


def _safe_filename_slug(s, max_len=20):
    """
    把任意字符串转成 Windows/Unix 通用的安全文件名片段。
    替换 Windows 非法字符：\\/:*?"<>| 及控制字符
    折叠空白为下划线，截断长度
    用于动态文件名场景（debug_bing_*.html 等），避免 Errno 2 (P0 修复 2026-10-13)
    """
    if not s:
        return 'unnamed'
    # Windows 非法字符 + 控制字符
    s = re.sub(r'[\\/:\*\?"<>\|\x00-\x1f]', '_', str(s))
    # 中文标点也常见于标题，折叠为下划线
    s = re.sub(r'[，。！？、；：""''（）《》【】「」『』·…—]', '_', s)
    # 空白折叠
    s = re.sub(r'\s+', '_', s).strip('_')
    # 截断（按字符而非字节，安全处理中文）
    if len(s) > max_len:
        s = s[:max_len]
    # 兜底（避免空字符串）
    return s or 'unnamed'

# 配置
REPORTS_DIR = "D:/trae/AI Daily report/reports"
OUTPUT_FILE = "D:/trae/AI Daily report/hot_news_data.json"

# P0-2 URL 质量门禁阈值（2026-09-15 调整：0→1，允许 1 条 URL 可信即写入新数据）
# 原阈值 0：5 条 URL 全 None 时回滚保留上一版（运维铁律）
# 新阈值 1：5 条 URL 中只要 ≥1 条可信就写入新数据，其余 4 条允许 url=None
# 配合方案 A"多次重抽"：候选池翻倍 + 5 次重抽，最大化命中概率
#
# 【2026-11-06 P0 修复】阈值 1 → 4：
#   阈值 1 是在主源全面失效（Bing 反爬 / EastMoney SSL 失败 / Tavily 未加载）
#   时期的妥协值，代价是 5 条新闻里 4 条 URL 为空或指向搜索页（跳转不对）。
#   Tavily 主源恢复后，实测单轮可命中 5/5 真实文章直链，故提高门槛。
# 【2026-11-10 P0 修复】阈值 4 → 5：
#   tools/_validate_hot_news.py 的硬性校验要求 URL 5/5，而脚本门槛是 4/5
#   ⇒「脚本达标」≠「校验通行」，脚本会写出注定校验失败的 JSON。
#   两者对齐后，脚本只在能产出 5/5 时才落盘，否则保留上一版（宁留旧版，不发半成品）。
P0_THRESHOLD = 5
P0_MAX_REDRAW_ATTEMPTS = 5  # 方案 A：最多重抽 5 次，避免无意义消耗兜底链 API

# 【2026-11-24 P0 新增】EastMoney Top-N 候选缓存
# 用途：EastMoney 一次返回多条候选，但原实现只认 Top1 且粗排阈值(0.25)一刀切。
#   Tavily 配额长期耗尽(432)时 EastMoney 是唯一稳定产出真实财经直链的通道，
#   一刀切会误杀真源（如 rel=0.24 的真匹配被 0.25 阈值砍掉）。
#   ⇒ 缓存排序后的候选列表，Top1 被页面级收口校验否决时按序回退，
#      最终采用与否交由 _verify_final_url 权威裁决。
_EM_CANDIDATE_CACHE = {}
_EM_CANDIDATE_TOPN = 5   # 每个标题保留前 N 条候选

# Unsplash API配置（用于预绑定图片）
UNSPLASH_ACCESS_KEY = os.environ.get('UNSPLASH_ACCESS_KEY', '')
UNSPLASH_API_URL = "https://api.unsplash.com/search/photos"

# 事业部简称到文件名前缀的映射（用于动态查找文件）
# 格式：事业部简称 -> 文件名前缀
BU_PREFIX_MAP = {
    "润滑油事业部": "lubricant",
    "可兰素事业部": "kelan",
    "常州锂源事业部": "czly",
    "龙蟠时代事业部": "lpsd",
    "山东美多事业部": "sdmd",
    "三金锂电事业部": "sjl",
    "铂源催化事业部": "bych",
    "法恩莱特事业部": "felt",
    "迪克化学事业部": "dkhx"
}

# 事业部行业关键词映射（用于图片搜索优化）
# 当标题过于复杂时，用行业关键词搜索更精准的图片
BU_KEYWORDS = {
    "润滑油事业部": "oil lubricant industrial",
    "可兰素事业部": "urea fertilizer agriculture",
    "常州锂源事业部": "lithium battery LFP",
    "龙蟠时代事业部": "lithium carbonate battery",
    "山东美多事业部": "battery recycling EV",
    "三金锂电事业部": "lithium battery ternary",
    "铂源催化事业部": "hydrogen electrolysis catalyst",
    "法恩莱特事业部": "electrolyte battery lithium",
    "迪克化学事业部": "coolant brake fluid"
}

# 兼容旧格式文件名（备用）
BU_FILES_LEGACY = [
    "01-润滑油事业部.json",
    "02-可兰素事业部.json",
    "03-常州锂源事业部.json",
    "04-龙蟠时代事业部.json",
    "05-山东美多事业部.json",
    "06-三金锂电事业部.json",
    "07-铂源催化事业部.json",
    "08-法恩莱特事业部.json",
    "09-迪克化学事业部.json"
]

def find_bu_file(bu_name):
    """
    动态查找事业部文件
    优先查找新格式（2026-06-08-XXX.json），找不到则查找旧格式
    """
    today_str = date.today().strftime("%Y-%m-%d")
    
    # 尝试新格式：2026-06-08-XXX.json
    prefix = BU_PREFIX_MAP.get(bu_name)
    if prefix:
        new_format_path = os.path.join(REPORTS_DIR, f"{today_str}-{prefix}.json")
        if os.path.exists(new_format_path):
            return new_format_path
    
    # 尝试旧格式：01-润滑油事业部.json
    legacy_names = {
        "润滑油事业部": "01-润滑油事业部.json",
        "可兰素事业部": "02-可兰素事业部.json",
        "常州锂源事业部": "03-常州锂源事业部.json",
        "龙蟠时代事业部": "04-龙蟠时代事业部.json",
        "山东美多事业部": "05-山东美多事业部.json",
        "三金锂电事业部": "06-三金锂电事业部.json",
        "铂源催化事业部": "07-铂源催化事业部.json",
        "法恩莱特事业部": "08-法恩莱特事业部.json",
        "迪克化学事业部": "09-迪克化学事业部.json"
    }
    legacy_path = os.path.join(REPORTS_DIR, legacy_names.get(bu_name, ""))
    if os.path.exists(legacy_path):
        return legacy_path
    
    return None

def load_bu_data(file_path):
    """加载事业部JSON文件"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"[警告] 无法加载文件 {file_path}: {e}")
        return None

def check_bu_updated(bu_data):
    """
    检查事业部数据是否已更新（报告时间是否是今天）
    支持两种格式：
      - 旧格式：header.报告时间 = "2026-06-09"
      - 新格式（2026-06-09起）：顶层name + sections为list，无header.报告时间
        新格式的文件日期已由find_bu_file()的文件名校验保证
    返回：(is_updated, report_date_str)
    """
    if not bu_data or not isinstance(bu_data, dict):
        return False, None
    
    # 旧格式：header.报告时间
    report_time = bu_data.get("header", {}).get("报告时间", "")
    if report_time:
        try:
            report_date = datetime.strptime(report_time, "%Y-%m-%d").date()
            today = date.today()
            return report_date == today, report_time
        except:
            return False, report_time
    
    # 新格式：无header.报告时间，但有name和sections(list) → 认为已更新
    if "name" in bu_data and isinstance(bu_data.get("sections"), list):
        # 文件名已由find_bu_file()校验日期，此处返回True
        return True, date.today().strftime("%Y-%m-%d")
    
    return False, None

def extract_news_items(bu_data):
    """从事业部数据中提取今日关注新闻（兼容新旧两种JSON格式）"""
    if not bu_data or not isinstance(bu_data, dict):
        return []
    
    # 尝试旧格式：header.事业部、sections["今日关注"]
    bu_name = bu_data.get("header", {}).get("事业部", "")
    report_time = bu_data.get("header", {}).get("报告时间", "")
    
    # 如果旧格式没找到事业部名，尝试新格式：顶层 name
    if not bu_name:
        bu_name = bu_data.get("name", "未知BU")
    
    # 如果旧格式没找到报告时间，默认为今天
    if not report_time:
        report_time = date.today().strftime("%Y-%m-%d")
    
    # 尝试旧格式：sections["今日关注"]（dict形式）
    sections = bu_data.get("sections", {})
    if isinstance(sections, dict):
        today_focus = sections.get("今日关注", [])
    elif isinstance(sections, list):
        # 新格式：sections是list，找 dim="topnews" 的section
        today_focus = []
        for section in sections:
            if section.get("dim") == "topnews":
                today_focus = section.get("items", [])
                break
    else:
        today_focus = []
    
    items = []
    for idx, item in enumerate(today_focus):
        # 旧格式：标题/内容；新格式：title
        title = item.get("标题", item.get("title", item.get("内容", "")))
        if title:
            items.append({
                "bu": bu_name,
                "title": title,
                "date": report_time
            })
    
    return items

def is_market_price_news(title):
    """
    判断新闻是否是纯行情类新闻（价格波动、股价涨停等）
    这类新闻不适合在首页热点新闻展示，应该过滤掉
    
    返回True表示是行情类新闻，应该过滤
    返回False表示是有深度的行业新闻，应该保留
    """
    if not title:
        return False
    
    title_lower = title.lower()
    
    # 1. 包含涨跌百分比（如"涨2.87%"、"跌4%"、"涨超4%"、"跌超3%"、"单日跌近3%"、"下挫超4%"）
    if re.search(r'[涨跌大挫升降](超|近|逾|约)?[\d.]+%|[单双]日[涨跌][\d.]+%', title):
        return True
    
    # 2. 包含具体价格单位（这是行情数据的显著特征）
    price_units = [
        '美元/盎司', '美元/桶', '美元/吨',
        '万元/吨', '万元/吨',
        '元/吨', '元/克', '元/千克',
        '元/桶',
    ]
    for unit in price_units:
        if unit in title:
            return True
    
    # 3. 包含"涨停"、"首板"、"跌停"（股价行情）
    if '涨停' in title or '首板' in title or '跌停' in title:
        return True
    
    # 4. 包含"涨跌"关键词
    if '涨跌' in title:
        return True
    
    # 6. 突破/跌破/涨破 + 价位/关口（如"碳酸锂主力跌破15.2万关口"、"突破74美元"）
    if re.search(r'(突破|跌破|涨破|站上|失守|收复).{0,6}(美元|万元|万关口|关口|元/|元大关|元关口)', title):
        return True
    
    # 7. 价格趋势描述（如"基础油价格继续下行"、"报价走高"）
    if re.search(r'(价格|报价|价).{0,4}(继续|持续)?(下行|上行|走高|走低|走弱|走强|回落|松动|企稳|下跌|上涨|止跌|回暖|下挫|上扬|下滑|跳涨|走跌)', title):
        return True
    
    # 8. 期货主力/收盘行情（如"收涨"、"收跌"、"收报"）
    if re.search(r'收(涨|跌|报|平)', title):
        return True
    
    # 9. 价格被"推升/拉升/推高/抬升/提振"（如"霍尔木兹海峡封锁推升国际油价"、"地缘冲突拉升油价"）
    if re.search(r'(推升|拉升|推高|抬升|提振|带动|助推).{0,8}(油价|金价|价格|价|气价|煤价|铜价|锂价|镍价|钴价)', title):
        return True
    
    # 10. 油价/金价等 + 涨跌趋势（如"国际油价大涨"、"油价上行"）
    if re.search(r'(油价|金价|气价|煤价|铜价|锂价|镍价|钴价).{0,4}(大涨|大跌|上涨|下跌|上行|下行|飙升|飙涨|走高|走低|冲高|回落|大幅)', title):
        return True
    
    # 5. 明显的行情描述词汇
    market_keywords = ['重挫', '暴涨', '暴跌', '飙升', '跳水', '崩盘', '反弹']
    for kw in market_keywords:
        if kw in title:
            # 但要排除一些可能是行业新闻的情况
            # 如果只是价格数字+涨跌，没有其他实质内容，才是行情
            if re.search(r'[涨跌][\d.]+%', title) or re.search(r'\d+[\d.]*%', title):
                return True
    
    return False


# 【2026-10-13 P2 #10】主题标签集合，用于同日多 BU 抽签时软性分散
# 粗粒度分类（9 类），避免过度切分；新闻标题通常命中 1-2 个主题
_TOPIC_KEYWORDS = {
    '上游资源': r'锂矿|锂云母|锂辉石|锂盐|碳酸锂|氢氧化锂|镍|钴|磷矿|磷化工|锂资源|盐湖',
    '正极材料': r'磷酸铁锂|三元|高镍|锰铁锂|钴酸锂|正极|固态正极|正极材料|LFP|NCM',
    '电解液隔膜': r'电解液|隔膜|VC|FEC|LiFSI|添加剂|DMC|EMC|EC|六氟|碳酸酯',
    '电池储能':    r'动力电池|储能|Pack|电池厂|电芯|换电|快充|补能|超充|充换电|GWh|MWh|储能电站',
    '整车出行':    r'汽车|新车|SUV|纯电|增程|智驾|Robotaxi|猛士|尊界|问界|小米SU|比亚迪|蔚来|小鹏|理想|鸿蒙智行|东风|吉利|上市|销量|交付|零跑|极氪',
    '政策标准':    r'政策|法规|标准|规划|补贴|碳排放|碳足迹|发改委|工信部|商务部|国务院|十五五|十四五|新规|意见|指南|安全设施',
    '企业资本':    r'公司|公告|业绩|并购|上市|融资|扩产|产能|投资|套保|财报|加码|加投|注资|收购|战略合作|订单|签约',
    '行业市场':    r'排产|产量|价格|需求|订单|出口|进口|市场|环比|同比|集中度|市占率|龙头',
    '原料化工':    r'基础油|化工|添加剂|炼油|润滑油|柴油|汽油|工业油|润滑',
    '回收循环':    r'回收|拆解|再生|废料|循环|退役|报废|梯次',
}


def _classify_topic(title):
    """
    给新闻标题打主题标签（粗粒度，避免过度切分）
    返回 set of topic tags
    【2026-10-13 P2 #10】同日多 BU 抽签时软性分散，避免"茜坑锂矿"+"万华化学加码磷酸铁锂"全产业链
    """
    if not title:
        return set()
    tags = set()
    for tag, pat in _TOPIC_KEYWORDS.items():
        if re.search(pat, title):
            tags.add(tag)
    return tags


def select_news_evenly(all_items, target_count=5):
    """
    均匀抽取新闻，尽量避免从同一事业部抽取多条
    算法：
    1. 按事业部分组
    2. 每个事业部最多选1条（如果可能）
    3. 随机选择事业部，然后从该事业部随机选1条
    4. 如果选不出足够的条数，允许某些事业部选2条

    新增：过滤掉纯行情类新闻，只保留有深度的行业新闻
    """
    if not all_items:
        return []
    
    # 按事业部分组
    bu_groups = {}
    for item in all_items:
        bu = item["bu"]
        if bu not in bu_groups:
            bu_groups[bu] = []
        bu_groups[bu].append(item)
    
    # 【新增】过滤掉纯行情类新闻，只保留有深度的行业新闻
    filtered_bu_groups = {}
    market_filtered_count = 0
    for bu, items in bu_groups.items():
        filtered_items = []
        for item in items:
            title = item.get("title", "")
            if is_market_price_news(title):
                market_filtered_count += 1
                print(f"  [过滤] 行情类新闻: [{bu}] {title[:40]}...")
            else:
                filtered_items.append(item)
        if filtered_items:
            filtered_bu_groups[bu] = filtered_items
    
    if market_filtered_count > 0:
        print(f"[信息] 过滤掉 {market_filtered_count} 条行情类新闻，保留 {sum(len(v) for v in filtered_bu_groups.values())} 条行业新闻")
    
    # 如果过滤后没有足够的新闻，回退到使用未过滤的数据
    if not filtered_bu_groups:
        print(f"[警告] 过滤后没有剩余新闻，回退到未过滤数据")
        filtered_bu_groups = bu_groups
    
    selected = []
    used_bu_counts = {}  # 记录每个事业部已选的条数
    selected_topics = set()  # 【2026-10-13 P2 #10】已选主题集合，用于软性分散

    # 第一轮：每个事业部最多选1条（使用过滤后的filtered_bu_groups）
    available_bus = list(filtered_bu_groups.keys())
    random.shuffle(available_bus)

    for bu in available_bus:
        if len(selected) >= target_count:
            break
        if filtered_bu_groups[bu]:  # 该事业部有新闻
            items_pool = filtered_bu_groups[bu]
            # 【2026-10-13 P2 #10 软规则】优先选与已选主题不重叠的；无分散选项时回退
            if selected_topics:
                diverse = [i for i in items_pool if not (_classify_topic(i.get('title','')) & selected_topics)]
                item = random.choice(diverse) if diverse else random.choice(items_pool)
            else:
                item = random.choice(items_pool)
            selected.append(item)
            used_bu_counts[bu] = 1
            selected_topics.update(_classify_topic(item.get('title', '')))

    # 如果还不够，第二轮：允许某些事业部选2条（使用过滤后的filtered_bu_groups）
    if len(selected) < target_count:
        retry_count = 0
        while len(selected) < target_count and retry_count < 100:
            retry_count += 1
            random.shuffle(available_bus)
            for bu in available_bus:
                if len(selected) >= target_count:
                    break
                # 如果该事业部已选1条，且还有剩余新闻，可以选第2条
                if used_bu_counts.get(bu, 0) < 2 and len(filtered_bu_groups[bu]) > used_bu_counts.get(bu, 0):
                    # 选一个未选过的
                    selected_titles = [s["title"] for s in selected if s["bu"] == bu]
                    available_items = [i for i in filtered_bu_groups[bu] if i["title"] not in selected_titles]
                    if available_items:
                        # 【2026-10-13 P2 #10 软规则】第二轮也走主题分散
                        if selected_topics:
                            diverse = [i for i in available_items if not (_classify_topic(i.get('title','')) & selected_topics)]
                            item = random.choice(diverse) if diverse else random.choice(available_items)
                        else:
                            item = random.choice(available_items)
                        selected.append(item)
                        used_bu_counts[bu] = used_bu_counts.get(bu, 0) + 1
                        selected_topics.update(_classify_topic(item.get('title', '')))

    return selected

def load_existing_data():
    """加载已有的hot_news_data.json（用于容错）"""
    try:
        with open(OUTPUT_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return None

# 付费墙/需登录的域名列表（搜索结果出现这些域名时跳过）
PAYWALL_DOMAINS = [
    'caixin.com',
    'ft.com',
    'wsj.com',
    'bloomberg.com',
    'economist.com',
    'nytimes.com',
    'reuters.com',  # 部分内容付费
    'financialtimes.com',
    'sgx.com',  # 新交所需登录
]

def is_paywall_url(url):
    """判断URL是否属于付费墙网站"""
    try:
        from urllib.parse import urlparse
        parsed = urlparse(url)
        domain = parsed.netloc.lower().replace('www.', '')
        return any(pw in domain for pw in PAYWALL_DOMAINS)
    except:
        return False


# ============================================================
# URL 信任度校验（P0-1，2026-09-07 新增）
# 解决 Tavily→Bing fallback 抽取无关链接（cricketnews/skf/auto2000/weathernews 等）
# 双层校验：domain 黑/白名单 + 标题关键词路径匹配
# ============================================================
# 已知无关/低质量域名（这些站的搜索结果页或无关内容常被 Tavily/Bing 错误返回）
UNTRUSTED_DOMAINS = [
    # 搜索引擎结果聚合页
    'cricketnews.com', 'weathernews.jp', 'support.google.com', 'support.microsoft.com',
    'techcommunity.microsoft.com', 'accounts.google.com', 'accounts.microsoft.com',
    # 无关主题站（被 Bing 错误匹配）
    'skf.com', 'auto2000.co.id', 'courtcasefinder.com', 'ja.wikipedia.org', 'wikipedia.org',
    'zhihu.com', 'zhuanlan.zhihu.com', 'bilibili.com', 'youtube.com', 'youtu.be',
    'facebook.com', 'twitter.com', 'x.com', 'instagram.com', 'tiktok.com', 'reddit.com',
    'linkedin.com', 'pinterest.com', 'quora.com',
    # 纯首页（Bing 兜底常见）
    'google.com', 'google.com.hk', 'google.co.jp',
    'bing.com', 'baidu.com', 'sogou.com', '360.cn',
    # 通用 noise
    'dan-b.com', '5931bus.com', 'amazon.com', 'taobao.com', 'jd.com', 'tmall.com',
    # 【2026-09-15 P2-3】搜狐财经 URL 可信度低（已知命中 2019 年老文章 ID 355456174）
    'sohu.com',
]

# 锂电/财经/能源行业可信任的域名白名单
TRUSTED_DOMAINS = [
    # 主流财经媒体
    'cls.cn',                  # 财联社
    'yicai.com',               # 第一财经
    'caixin.com',              # 财新
    'stcn.com',                # 证券时报
    'cs.com.cn',               # 中国证券报
    'cnstock.com',             # 中国证券网
    'nbd.com.cn',              # 每日经济新闻
    'eeo.com.cn',              # 经济观察网
    'jiemian.com',             # 界面新闻
    'thepaper.cn',             # 澎湃新闻
    '21jingji.com',            # 21世纪经济报道
    '21cbh.com',               # 21世纪商业评论
    'xinhuanet.com',           # 新华网
    'people.com.cn',           # 人民网
    'qq.com',                  # 腾讯财经
    # 【2026-09-15 P2-3】sohu.com 已移到 UNTRUSTED_DOMAINS（搜狐财经文章 ID 太老，可信度低）
    'ifeng.com',               # 凤凰财经
    'sina.com.cn',             # 新浪财经
    'sina.cn',                 # 新浪财经（移动端域名 finance.sina.cn）
    '163.com',                 # 网易财经
    'hexun.com',               # 和讯网
    'cnfol.com',               # 中金在线
    'eastmoney.com',           # 东方财富
    '10jqka.com.cn',          # 同花顺
    'xueqiu.com',              # 雪球
    'futunn.com',              # 富途
    'tmtpost.com',             # 钛媒体
    '36kr.com',                # 36氪
    'huxiu.com',               # 虎嗅
    'lieyunwang.com',          # 猎云网
    'ithome.com',              # IT之家
    # 行业垂直站
    'mysteel.com',             # 上海钢联
    'mysteel.net',             # 我的钢铁网
    'smm.cn',                  # SMM 上海有色网
    'longzhong.com',           # 隆众资讯
    # 【2026-11-06 P0 修复】Tavily 恢复后实测命中但不在白名单、导致被 Gate 丢弃的域名
    'ccedia.com',              # 中国能源产业发展网（氢能/装备产业）
    'cnpc.com.cn',             # 中国石油（能源/润滑油上游）
    'enongzi.com',             # 农资导讯（化肥/尿素行业）
    # 【2026-11-06 P0 修复】行业协会/垂直权威媒体（Tavily 恢复后实测命中但被 Gate 丢弃）
    'ciceia.org.cn',           # 中国内燃机工业协会（车用尿素/内燃机）
    'sinolub.com',             # 润滑油信息网（润滑油行业）
    'sae-china.org',           # 中国汽车工程学会（汽车/电池技术）
    'zqrb.cn',                 # 证券日报网
    'cnenergynews.cn',         # 中国能源报
    'chinabga.com',            # 电池网
    'ofweek.com',              # OFweek 锂电网
    'oilchem.net',             # 隆众石化
    'chinapetroleum.com.cn',   # 中国石油
    'sinopec.com',             # 中国石化
    'ccin.com.cn',             # 中国煤炭工业网
    'chemall.com.cn',          # 化工热线
    'chemnet.com',             # 化工网
    'cngold.org',              # 金银岛
    'cnbm.net',                # 中国建材网
    'baiinfo.com',             # 百川盈孚
    'oilprice.com',            # 国际油价
    'oilp.com',                # 石油圈
    # 锂电/电池/新能源垂直
    'gg-lb.com',               # 高工锂电
    'cnevpost.com',            # 电动汽车观察家
    'battery.com.cn',          # 电池中国
    'bjsgq.com',               # 北京赛工网
    'qcsj.com.cn',             # 汽车商业网
    'autohome.com.cn',         # 汽车之家
    'bitauto.com',             # 易车
    'gasgoo.com',              # 盖世汽车
    # 政策/官方
    'miit.gov.cn',             # 工信部
    'ndrc.gov.cn',             # 发改委
    'nea.gov.cn',              # 国家能源局
    'stats.gov.cn',            # 国家统计局
    'gov.cn',                  # 国务院
    # 国际
    'reuters.com', 'bloomberg.com', 'ft.com', 'wsj.com', 'cnbc.com',
    'nikkei.com', 'asahi.com', 'yomiuri.co.jp', 'hankyung.com',
]


def _extract_title_keywords(title, min_len=2, max_kw=8):
    """从标题中提取关键词（中文 2 字以上 + 英文 3 字母以上）"""
    import re
    cn_kw = re.findall(r'[\u4e00-\u9fff]{%d,}' % min_len, title)
    en_kw = re.findall(r'[A-Za-z]{3,}', title)
    # 去重并保留顺序
    seen = set()
    out = []
    for k in cn_kw + en_kw:
        k_lower = k.lower()
        if k_lower not in seen:
            seen.add(k_lower)
            out.append(k)
        if len(out) >= max_kw:
            break
    return out


def is_trusted_url(url, title=''):
    """
    P0-1: URL 信任度校验（domain 白/黑名单 + 标题关键词路径匹配）
    返回 True 表示可信，False 表示应拒绝。
    任何无 URL 的情况返回 False。

    【2026-09-09 优化】白名单命中优先（第 4 关提前），跳过第 2/3 关
    因为白名单站点的站内搜索 URL 路径就是 /search/ 或 /index.html，需要直接通过

    【2026-09-10 P1-A 修订】白名单命中后仍要过 _is_article_url 强校验，
    站内搜索 URL（如 ?keyword=xxx、?s=xxx）即使域名在白名单也直接拒绝，
    防止 oilchem.net/mysteel.com 搜索页点开 403。
    """
    if not url:
        return False
    try:
        from urllib.parse import urlparse, unquote
        parsed = urlparse(url)
        domain = parsed.netloc.lower().replace('www.', '')

        # 第 1 关：黑名单（域名完全匹配或在黑名单内）
        for bad in UNTRUSTED_DOMAINS:
            if bad in domain:
                return False

        # 【2026-09-10 P1-A】第 4 关：白名单命中 → 仍需过文章直链校验
        for good in TRUSTED_DOMAINS:
            if good in domain:
                return _is_article_url(url, domain)

        # 第 2 关：搜索引擎/门户首页（路径为空或仅 /）
        path = parsed.path.strip('/')
        if not path or path in ('search', 'index.html', 'index.htm'):
            return False

        # 第 3 关：URL 本身是搜索结果聚合页（含 search?q= 之类查询参数）
        query = parsed.query.lower()
        if any(k in query for k in ('search?q=', 'q=', 'wd=', 'keyword=')) and 'google.com' in domain:
            return False
        if 'bing.com/search' in url.lower():
            return False

        # 第 5 关：标题关键词路径匹配（URL 路径或解码后路径含标题中 1 个关键词）
        if title:
            keywords = _extract_title_keywords(title)
            decoded_path = unquote(parsed.path).lower() + ' ' + unquote(parsed.query).lower()
            for kw in keywords:
                if kw.lower() in decoded_path:
                    return True

            # 【2026-11-06 P0 修复】非白名单域：若路径具备「文章直链」特征且非首页/推荐页，
            # 允许通过（Tavily 层已完成黑名单 + 7天旧闻 + 语义相关性三重把关）。
            # 原逻辑下 myzaker.com / ciceia.org.cn 等内容真实但未登记的媒体被直接丢弃。
            path_p = parsed.path.strip('/')
            if (path_p and len(path_p.split('/')) >= 1
                    and path_p not in ('search', 'index.html', 'index.htm', 'recommend', 'hot')
                    and not path_p.startswith(('search', 'tag', 'list'))):
                if _is_article_url(url, domain):
                    return True

        # 第 6 关：未命中白名单也未命中关键词，保守拒绝
        return False
    except Exception:
        return False


def _extract_relevance_terms(title, max_terms=10):
    """
    【2026-11-06 P0 新增】用于「标题相关性打分」的分词。

    背景：_extract_title_keywords() 用 [\u4e00-\u9fff]{2,} 匹配连续中文，
    会把整句中文当作一个关键词（如「山东润滑油产业以四化提质升级」为一词），
    导致与文章标题的命中率恒为 0，相关性判定失效。

    本函数改用「实体 + 数字 + 英文」抽取：
      1. 先按标点/助词切分中文片段
      2. 保留 2-6 字的语义片段
      3. 单独抽取连续的英文词与数字+单位（如 45万吨、30.1683%）
    """
    if not title:
        return []
    import re as _re
    terms = []

    # 1. 抽取英文词（3+ 字母）
    for w in _re.findall(r'[A-Za-z]{3,}', title):
        terms.append(w.lower())

    # 2. 抽取「数字+单位」组合（如 45万吨、30.1683%）
    for w in _re.findall(r'\d+(?:\.\d+)?\s*(?:%|万吨|吨|亿元|万元|亿|万|元|美元|台|家|条|个)', title):
        terms.append(w.replace(' ', '').lower())

    # 3. 中文片段切分：按标点与常见连接词断开
    chunks = _re.split(r'[\s,，。、；;：:！!？?（）()《》【】\[\]“”"\'\-—…·|/\\]+', title)
    for chunk in chunks:
        # 3a. 保留原始片段（可能是完整实体名，如「科力远赋能客户锂电池产品首发量产」）
        chunk_s = chunk.strip()
        if 2 <= len(chunk_s) <= 14:
            terms.append(chunk_s.lower())
        # 3b. 进一步按助词/动词切出子片段
        for part in _re.split(r'[的了与和及在于对于从被把将向到至为以并等]|(?<=[\u4e00-\u9fff])个', chunk):
            part = part.strip()
            if 2 <= len(part) <= 8:
                terms.append(part.lower())

    # 4. 中文实体补充：连续 3-5 字中文串（覆盖「科力远」「厦门钨业」这类专名）
    for w in _re.findall(r'[\u4e00-\u9fff]{3,5}', title):
        terms.append(w.lower())

    # 去重并保序
    seen = set()
    out = []
    for t in terms:
        if t and t not in seen:
            seen.add(t)
            out.append(t)
        if len(out) >= max_terms:
            break
    return out


def _bigrams(text):
    """
    【2026-11-06 P0 新增】提取字符二元组（bigram），用于语义相似度计算。

    早报标题是 LLM 改写的摘要标题，与原文用词常有出入
    （如「全球氢能装备产业转向规模化落地」→「氢能装备竞速：从示范验证迈向规模化制造」）。
    精确分词无法命中，但二元组能捕捉共现字对，语义鲁棒。
    """
    if not text:
        return set()
    import re as _re
    # 归一化：去标点，保留中文/字母/数字
    norm = _re.sub(r'[^\u4e00-\u9fffA-Za-z0-9]', '', text).lower()
    if len(norm) < 2:
        return {norm} if norm else set()
    return {norm[i:i + 2] for i in range(len(norm) - 1)}


def _title_relevance(query, candidate):
    """
    【2026-11-06 P0 新增】标题相关性相似度（0~1）。

    采用「字符二元组 Dice 系数 + 长片段精确命中 加权」：
      - Dice = 2|A∩B| / (|A|+|B|)，对标题长度差异不敏感
        （Jaccard 会因候选标题过长而惩罚，导致「统一股份…冷却液」明明匹配却只得 0.13）
      - 长片段命中：完整实体名命中时给强信号（如「科力远赋能客户锂电池产品首发量产」）
    """
    if not query or not candidate:
        return 0.0
    q_grams = _bigrams(query)
    c_grams = _bigrams(candidate)
    if not q_grams or not c_grams:
        return 0.0
    inter = len(q_grams & c_grams)
    dice = (2.0 * inter) / (len(q_grams) + len(c_grams))

    # 长片段精确命中加权
    bonus = 0.0
    for kw in _extract_relevance_terms(query):
        if len(kw) >= 5 and kw in candidate.lower():
            bonus += 0.20

    return min(1.0, dice * 2.2 + bonus)


def _is_url_reachable(url, timeout=8):
    """
    【2026-11-06 P0 新增】URL 可达性探测。

    不可达的链接对用户等同于坏链（如 hirohida.com SSL handshake timeout）。
    仅做 HEAD/GET 探测，不解析正文，代价可控。
    """
    if not url:
        return False
    try:
        import ssl as _ssl
        import urllib.request as _req
        _ctx = _ssl.create_default_context()
        _ctx.check_hostname = False
        _ctx.verify_mode = _ssl.CERT_NONE
        _r = _req.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120 Safari/537.36'})
        with _req.urlopen(_r, timeout=timeout, context=_ctx) as resp:
            return 200 <= getattr(resp, 'status', 200) < 400
    except Exception:
        return False


def _fetch_page_head(url, max_bytes=80000, tries=3):
    """
    【2026-11-06 P1 收口加固】拉取页面 HTML 前部（SEO meta 都在 <head> 前段，
    无需拉全文即可做内容相关性与最新性校验）。内置重试防站点瞬时抖动误杀。
    失败返回 None（=不可达/坏链）。
    """
    import ssl as _ssl
    import urllib.request as _req
    import time as _time
    _ctx = _ssl.create_default_context()
    _ctx.check_hostname = False
    _ctx.verify_mode = _ssl.CERT_NONE
    _ua = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120 Safari/537.36'
    for i in range(tries):
        try:
            _r = _req.Request(url, headers={'User-Agent': _ua, 'Accept': 'text/html,*/*'})
            with _req.urlopen(_r, timeout=15, context=_ctx) as resp:
                if not (200 <= getattr(resp, 'status', 200) < 400):
                    return None
                raw = resp.read(max_bytes)
                # 【2026-11-27 P0 修复】东方财富反爬限流会返回「HTTP 200 + 0 字节正文」。
                #   原实现不校验长度 ⇒ 空串被当成正常页面返回 ⇒ 后续签名提取必然落空
                #   ⇒ 走「无页面可提取标题(信息不足，按形态/待达放行)」的宽松分支
                #   ⇒ 坏链接被放行（11-27 第3条即因此被挂上标题完全不相干的页面）。
                #   ⇒ 现将 <512 字节响应判为抓取失败（重试后返回 None = 坏链/不可达）。
                if not raw or len(raw) < 512:
                    raise ValueError('空响应(%d bytes)：反爬限流' % len(raw))
                # 【2026-11-24 P0 修复】按页面声明的 charset 解码，不能硬编码 utf-8。
                #   实测：新浪财经研报页是 GB2312（meta charset=gb2312），
                #   按 utf-8 解码会得到「ڻܱ-URƫ ؼ۸̽」这类乱码，
                #   导致 <title>/og:title 签名全部失效 → 收口校验相关度算成 0 → 真源被误杀。
                #   ⇒ 优先读 HTTP 头 Content-Type，再读 meta charset，最后回退 utf-8。
                _enc = None
                try:
                    _ct = resp.headers.get('Content-Type', '') or ''
                    _m = re.search(r'charset=["\']?([\w\-]+)', _ct, re.I)
                    if _m:
                        _enc = _m.group(1)
                except Exception:
                    _enc = None
                if not _enc:
                    try:
                        _head = raw[:4096].decode('latin-1', 'ignore')
                        _m = re.search(r'<meta[^>]+charset=["\']?([\w\-]+)', _head, re.I)
                        if _m:
                            _enc = _m.group(1)
                    except Exception:
                        _enc = None
                _enc = (_enc or 'utf-8').lower().strip()
                if _enc in ('gb2312', 'gbk', 'gb-2312', 'x-gbk'):
                    _enc = 'gb18030'  # gb18030 是 gbk/gb2312 的超集，避免个别字解码失败
                try:
                    return raw.decode(_enc, 'ignore')
                except (LookupError, UnicodeDecodeError):
                    return raw.decode('utf-8', 'ignore')
        except Exception:
            if i == tries - 1:
                return None
            _time.sleep(1)
    return None


def _extract_page_signatures(html):
    """
    【2026-11-06 P1 收口加固】从页面提取「自述标题/摘要」与「发布时间」。
    - 自述标题/摘要: <title> / og:title / meta description / JSON-LD headline|name
      → 同一新闻的两版标题语义高度相关，用 bigram Dice 判断更稳（避免整页正文被
        导航/推荐位污染导致相关度失真的问题）。
    - 发布时间: meta article:published_time / JSON-LD datePublished|publishTime|pubDate
      → 用于"最新性"校验（URL 形态无日期时 is_old_url 失效的唯一补充手段）。
    返回 (signatures:list[str], publish_dt:date|None)
    """
    import re as _re
    if not html:
        return [], None
    sigs = []
    _t = _re.search(r'<title[^>]*>(.*?)</title>', html, _re.S)
    if _t:
        _s = _re.sub(r'\s+', ' ', _t.group(1)).strip()
        if _s:
            sigs.append(_s)
    for _pat in (r'content=["\']([^"\']{8,120})["\'][^>]*property=["\']og:title["\']',
                 r'property=["\']og:title["\'][^>]*content=["\']([^"\']{8,120})["\']',
                 r'name=["\']description["\'][^>]*content=["\']([^"\']{8,200})["\']'):
        _m = _re.search(_pat, html)
        if _m:
            _s = _re.sub(r'\s+', ' ', _m.group(1)).strip()
            if _s:
                sigs.append(_s)
    for _m in _re.findall(r'"?"(?:headline|name)"?\s*:\s*"([^"]{8,120})"', html):
        _s = _re.sub(r'\s+', ' ', _m).strip()
        if _s:
            sigs.append(_s)
    # 去重保序
    _seen = set()
    _out = []
    for _x in sigs:
        if _x and _x not in _seen:
            _seen.add(_x)
            _out.append(_x)
    # 发布时间
    _pub = None
    _pm = None
    for _pat in (r'property=["\']article:published_time["\'][^>]*content=["\']([^"\']+)["\']',
                 r'"(?:datePublished|dateModified|pubDate|publishTime)"\s*:\s*"([^"]+)"'):
        _pm = _re.search(_pat, html)
        if _pm:
            break
    if _pm:
        _dm = _re.search(r'(20\d{2})[-/](\d{1,2})[-/](\d{1,2})', _pm.group(1))
        if _dm:
            try:
                import datetime as _dt
                _pub = _dt.date(int(_dm.group(1)), int(_dm.group(2)), int(_dm.group(3)))
            except Exception:
                _pub = None
    return _out, _pub


def _verify_final_url(url, title, max_days=7, sim_threshold=0.30):
    """
    【2026-11-06 P1 收口加固】最终 URL 统一四重校验（任何来源写入 JSON 前必须通过）：
      1. 可达性: 页面能拉到（内置重试3次防抖动）
      2. 非404软页: 排除"页面不存在/404 Not Found"等结构化 404（不用裸数字 404，
         避免 ifeng 图片名 65404 被误判）
      3. 最新性: 优先取页面发布时间校验 ≤max_days；URL 含日期时代替不到由前置
         is_old_url 兜底
      4. 内容相关性: 页面自述标题/摘要 与 早报标题 的 bigram Dice ≥ sim_threshold
    - 任何一项确证失败 → False（丢弃该 URL，宁缺毋滥，不给错链接）
    - 页面无自述标题且发布日期缺失（信息不足，非确证不相干）→ 放行并打日志，
      避免误杀无法提取 meta 的正规站点；此时可达性+形态+前置日期已把关。
    返回 bool
    """
    import re as _re
    if not url or not title:
        return False
    _html = _fetch_page_head(url)
    if _html is None:
        print(f"    [收口校验] 页面拉取失败(坏链/不可达): {url[:70]}...")
        return False
    _low = _html[:15000].lower()
    if ('404 not found' in _low or '页面不存在' in _low or '无法找到该页面' in _low
            or '您访问的页面不存在' in _low or '页面找不到了' in _low):
        print(f"    [收口校验] 404软页: {url[:70]}...")
        return False
    _sigs, _pub = _extract_page_signatures(_html)
    # 最新性
    if _pub is not None:
        import datetime as _dt
        if (_dt.date.today() - _pub).days > max_days:
            print(f"    [收口校验] 旧闻(发布时间{_pub}): {url[:70]}...")
            return False
    # 内容相关性
    if _sigs:
        _sim = max((_title_relevance(title, s) for s in _sigs), default=0.0)
        if _sim < sim_threshold:
            print(f"    [收口校验] 内容不相干(相关度{_sim:.2f}<{sim_threshold}): {url[:70]}...")
            return False
    else:
        print(f"    [收口校验] ⚠️ 无页面可提取标题(信息不足，按形态/待达放行): {url[:70]}...")
    return True


def _is_article_url(url, domain=''):
    """
    【2026-09-10 P1-A 新增】文章直链强校验。
    拒绝所有站内搜索聚合页，即使域名在白名单内也要拒。
    用于解决 oilchem.net/mysteel.com 搜索页点开 403 的问题。

    【2026-09-30 方案3v2 修订】TRUSTED_DOMAINS 内的高质量媒体搜索聚合页是合法入口：
    - 现代搜索引擎 JS 渲染后，urllib 抓不到文章直链（HTML 是空壳）
    - 用户点击 TRUSTED_DOMAINS 内的搜索页（如财联社搜索）可以看到主题相关新闻流
    - 比 url=None / 按钮置灰更友好
    - UNTRUSTED_DOMAINS 内的站点仍按原规则拒绝（已知点开 403）

    判定为「文章直链」需满足以下任一条件：
      1. URL 路径深度 ≥ 2 段（如 /news/show-123.html、/article/2024/01/01/abc.html）
      2. URL 路径含日期（/2024/01/01/ 或 /20240101/）
      3. URL 路径含数字 ID（至少 4 位连续数字，如 /news/12345.html）
      4. URL 路径含文章 ID 关键字（/show-, /article/, /content/, /detail/, /post/, /view/, /id/）
      5. 【2026-09-30 新增】域名在 TRUSTED_DOMAINS 中 → 视为合法入口

    判定为「搜索聚合页/首页」（拒绝）的情况：
      - 路径为空 / index.html / search / news/ 单独存在
      - query 含 ?keyword= ?s= ?q= ?wd= ?query= ?search= ?keyword=
      - query 含 ?page= 分页参数但路径深度 < 2
    """
    if not url:
        return False
    try:
        import re as _re
        from urllib.parse import urlparse, unquote
        parsed = urlparse(url)
        # 【2026-09-30 方案3v2 修复】始终从 url 自己解析 domain，不依赖传入参数
        # 避免外部调用 _is_article_url(url) 时 domain='' 导致 TRUSTED 豁免失效
        if not domain:
            domain = parsed.netloc.lower().replace('www.', '')

        # 【2026-11-10 P1 修复】静态文档 ≠ 文章直链
        # PDF/Office/压缩包 是论文、研报、附件，点开不是新闻正文。
        # 实测 sciopen 的 2023 年期刊论文 PDF（.../10.13700/j.bh.1001-5965.2023.0210.pdf）
        # 曾被当作「电子机械制动新国标」新闻的链接放行 —— 语义与时效双错，
        # 且 .pdf 无法提取 meta 标题会走「信息不足放行」分支，绕过内容相关性校验。
        if _re.search(r'\.(pdf|docx?|xlsx?|pptx?|zip|rar|7z|txt|csv)(\?|#|$)',
                      parsed.path, _re.I):
            return False

        path = parsed.path.strip('/')
        path_segments = [p for p in path.split('/') if p]
        query = parsed.query.lower()
        article_keywords = ('show-', 'article', 'content', 'detail', 'post', 'view', 'item', 'id/')

        # 【2026-09-30 方案3v2 新增】TRUSTED_DOMAINS 内的高质量媒体搜索聚合页 → 直接通过
        # 例外：oilchem.net / mysteel.net / cnevpost.com / sohu.com 仍在 UNTRUSTED_DOMAINS，
        # 这些站点即便在 TRUSTED_DOMAINS 中也会先被第 1 关黑名单过滤
        #
        # 【2026-11-06 P0 修复】白名单域名的「搜索聚合页」不再无条件放行。
        # 原逻辑对 TRUSTED_DOMAINS 内任意 URL 直接 return True，导致
        #   https://www.cls.cn/searchPage?type=telegram&q=xxx
        # 这类搜索页（点击后跳到搜索结果而非新闻原文）被写入 JSON，
        # 是「跳转链接不对」的直接放行口。
        # 新规则：白名单域名 + 路径含文章特征 → 放行（文章直链）；
        #         白名单域名 + 路径无文章特征 → 仍作为兜底入口放行，
        #         但仅限首页/分类页，明确带搜索参数的聚合页一律拒绝。
        for good in TRUSTED_DOMAINS:
            if good in domain:
                # 路径含文章 ID 关键字 → 文章页（更优）
                if any(k in path.lower() for k in article_keywords):
                    return True
                # 【2026-11-06 P0 修复】搜索聚合页特征显式拒绝（与下方第 1 关同规则）
                search_query_keys = ('keyword=', '?keyword', '&keyword',
                                     'wd=', '?wd', '&wd',
                                     'query=', '?query', '&query',
                                     'search=', '?search', '&search',
                                     'q=', '?q', '&q', 'type=telegram')
                low_url = url.lower()
                for k in search_query_keys:
                    if k in low_url:
                        return False
                # 其他（首页/分类页/列表页） → 视为合法入口
                return True

        # 1. 搜索聚合页特征（query 含搜索参数）
        search_query_keys = ('keyword=', '?keyword', '&keyword',
                             'wd=', '?wd', '&wd',
                             'query=', '?query', '&query',
                             'search=', '?search', '&search')
        for k in search_query_keys:
            if k in url.lower():
                return False
        # ?s= 是 cnevpost.com 等的搜索参数，需单独判断（不能误伤 ?sid= 等）
        # 规则：?s= 或 &s= 单独存在，且等号后非空
        if _re.search(r'[?&]s=[^&]+', url):
            return False

        # 2. 首页 / 搜索页 / 通用聚合页（路径深度 ≤ 1 且 query 为空）
        if len(path_segments) <= 1:
            # 例外：路径含文章 ID 关键字 → 算文章页
            if any(k in path.lower() for k in article_keywords):
                return True
            return False

        # 3. 路径深度 ≥ 2 → 进一步判断是否真文章
        # 含日期（YYYY/MM/DD 或 YYYY-MM-DD）
        if _re.search(r'/\d{4}[/-]\d{1,2}[/-]\d{1,2}', path):
            return True
        # 含 4+ 位数字 ID（文章 ID、新闻 ID）
        if _re.search(r'/\d{4,}', '/' + path):
            return True
        # 含文章路径关键字（如 article/show-, article/content/, news/show-）
        if any(k in path.lower() for k in article_keywords):
            return True

        # 4. 默认：深度 ≥ 2 但无明显文章特征 → 保守拒绝（避免聚合列表页）
        # 例外：典型内容站详情路径 /news/xxx.html（html 结尾且非 search）
        if path.endswith('.html') or path.endswith('.htm') or path.endswith('.shtml'):
            # 进一步检查路径不包含 search/keyword/list
            if any(bad in path.lower() for bad in ('search', 'keyword', 'list', 'channel')):
                return False
            return True

        return False
    except Exception:
        return False


def search_news_url(title, max_results=5, bu_name=''):
    """
    用多种方法搜索新闻URL
    优先级：Tavily > Bing > 东方财富 > BU 感知白名单站点
    bu_name: 事业部名称，用于智能选择白名单站点
    返回：(url, source_name, image_url) 或 (None, None, None)
    """
    # 方法0.5：【2026-11-12 路线B】博查 Web Search —— 顶替 Tavily 作首选主源
    # 原因：Tavily 配额耗尽(432)、EastMoney 只覆盖财经。博查为国内语义搜索，
    # 财经+非财经通吃，支持 freshness 近一周过滤，接替 Tavily 作为首选主源。
    bocha_key = os.environ.get('BOCHA_API_KEY', '')
    if bocha_key:
        result, api_failed = search_with_bocha(title, bocha_key)
        if result and result[0]:
            return result
        if api_failed:
            # 博查整体故障(配额/限流) → 打日志后继续走 Tavily/其他源
            print("    [Bocha] API 故障，继续尝试其他源")
        # else：仅该标题无结果 → 不写缓存，继续尝试其他源（避免整批退化）

    # 方法1：尝试Tavily API（如果配置了）
    tavily_key = os.environ.get('TAVILY_API_KEY', '')
    if tavily_key:
        # 【2026-09-09 P1-1】Tavily 失败状态缓存（避免每日重复浪费 50s）
        # 【2026-11-06 P0 修复】失败缓存只在「API 整体不可用」时写入，
        # 而非「单条标题没搜到结果」。原逻辑下 1 条失败即写 24h 缓存，
        # 导致本批次剩余全部跳过 Tavily，整批退化为 cls.cn 搜索页 URL。
        should_skip, skip_reason = _read_tavily_quota_cache(ttl_hours=24)
        if should_skip:
            print(f"    [Tavily] 跳过: {skip_reason}")
        else:
            result, api_failed = search_with_tavily(title, tavily_key)
            if result and result[0]:
                _clear_tavily_quota_cache()  # 成功时清除缓存
                return result
            if api_failed:
                # 真正的 API 故障（401/429/503/网络异常）→ 写缓存，后续跳过
                _write_tavily_quota_cache(f'Tavily 调用失败：{title[:30]}')
            else:
                # 仅该标题无结果 → 不写缓存，继续尝试其他源（避免整批退化）
                print(f"    [Tavily] 该标题无结果，不写失败缓存（继续尝试其他源）")

    # 方法2.5：【2026-11-12 P0 新增】东方财富站内搜索 —— 提到 Bing 之前
    # 原因：Tavily 配额耗尽(432)时，EastMoney 是实测唯一稳定产出真实财经
    # 文章直链的通道（财经类命中率远高于 Bing 中文索引，后者长尾查询常 0 结果）。
    # 【2026-11-12 P0 修复】原实现 param 简化 + 键名错 + 无重试，已修正。
    em_result = search_with_eastmoney(title, max_results)
    if em_result and em_result[0]:
        # 【2026-09-10 P1-A】东方财富结果也需过文章直链校验
        from urllib.parse import urlparse
        domain = urlparse(em_result[0]).netloc.lower()
        if _is_article_url(em_result[0], domain):
            return em_result
        else:
            print(f"    [EastMoney] 结果非文章直链，跳过: {domain}")

    # 方法3：Bing搜索（修复后能解码真实 URL，但搜索结果质量差）
    bing_result = search_with_bing(title, max_results)
    if bing_result and bing_result[0]:
        # 只接受 score >= 50 的结果（白名单 +100 或 标题关键词 +50），低分视为不可信
        from urllib.parse import urlparse
        domain = urlparse(bing_result[0]).netloc.lower()
        is_blacklisted = any(bad in domain for bad in UNTRUSTED_DOMAINS)
        if not is_blacklisted:
            # 【2026-09-10 P1-A】Bing 返回站内搜 URL 也直接拒
            if _is_article_url(bing_result[0], domain):
                return bing_result
            else:
                print(f"    [Bing] 结果是搜索聚合页，跳过: {domain}")
        else:
            print(f"    [Bing] 结果在黑名单，跳过: {domain}")

    # 方法3.5：【2026-09-10 P1-C 新增】WebFetch Bing 兜底
    # 优先级在 EastMoney 之后、trusted_sites 之前
    # 工作环境有 WebFetch 工具时能拿到真实文章直链
    wfb_result = search_with_webfetch_bing(title)
    if wfb_result and wfb_result[0]:
        return wfb_result

    # 方法4：BU 感知的多站点站内搜索 URL（2026-09-09 P1-5，2026-09-10 P1-B 修订）
    # 仅返回通过 _is_article_url() 强校验的文章直链；找不到就返回 None（前端留空）
    ts_result = search_with_trusted_sites(title, bu_name=bu_name)
    if ts_result and ts_result[0]:
        return ts_result

    return None, None, None

import re

def extract_date_from_url(url):
    """
    从 URL 中提取日期，返回 date 对象或 None。
    支持格式（按匹配优先级）：
      - YYYY/MM/DD  或  YYYY/MM/DD/    （斜杠分隔）
      - YYYY-MM-DD                      （短横杠分隔）
      - YYYY-MM/DD  或  YYYY/MM-DD    （混合分隔，常见于国内新闻站）
      - YYYYMMDD（8位连续数字，如东方财富）
    """
    if not url:
        return None
    import re

    # 辅助：验证并构造 date 对象
    def try_date(y, mo, d):
        try:
            y, mo, d = int(y), int(mo), int(d)
            if 1 <= mo <= 12 and 1 <= d <= 31:
                return datetime(y, mo, d).date()
        except:
            pass
        return None

    # 格式1：YYYY/MM/DD 或 YYYY/MM/DD/（纯斜杠）
    m = re.search(r'/(\d{4})/(\d{1,2})/(\d{1,2})(?:/|$)', url)
    if m:
        d = try_date(m.group(1), m.group(2), m.group(3))
        if d:
            return d

    # 格式2：YYYY-MM-DD（纯短横杠）
    m = re.search(r'(\d{4})-(\d{2})-(\d{2})', url)
    if m:
        d = try_date(m.group(1), m.group(2), m.group(3))
        if d:
            return d

    # 格式3：YYYY-MM/DD 或 YYYY/MM-DD（混合分隔）
    m = re.search(r'/(\d{4})-(\d{2})/(\d{1,2})(?:/|$)', url)
    if m:
        d = try_date(m.group(1), m.group(2), m.group(3))
        if d:
            return d
    m = re.search(r'/(\d{4})/(\d{2})-(\d{1,2})(?:/|$)', url)
    if m:
        d = try_date(m.group(1), m.group(2), m.group(3))
        if d:
            return d

    # 格式4：YYYYMMDD（8位连续数字，如东方财富 URL）
    for m4 in re.finditer(r'\d{8}', url):
        s = m4.group(0)
        y, mo, d = s[:4], s[4:6], s[6:8]
        # 粗略过滤：年2000-2030，月1-12，日1-31
        try:
            y2, mo2, d2 = int(y), int(mo), int(d)
            if 2000 <= y2 <= 2030 and 1 <= mo2 <= 12 and 1 <= d2 <= 31:
                return datetime(y2, mo2, d2).date()
        except:
            pass

    return None


def is_old_url(url, max_days=7):
    """
    判断 URL 是否是旧闻（从 URL 中提取日期，早于当前日期-max_days 则认为是旧闻）。
    返回 True 表示是旧闻，应该过滤。
    """
    if not url:
        return False
    url_date = extract_date_from_url(url)
    if url_date is None:
        return False  # 无法提取日期，不过滤
    from datetime import date, timedelta
    cutoff = date.today() - timedelta(days=max_days)
    if url_date < cutoff:
        print(f"    [日期过滤] 旧闻URL（{url_date}）: {url[:60]}...")
        return True
    return False


def _read_tavily_quota_cache(ttl_hours=24):
    """
    读取 Tavily 失败状态缓存。
    如果上次失败时间在 ttl_hours 小时内，返回 True 表示应跳过 Tavily 调用。
    返回 (should_skip, reason)
    """
    cache_file = '.tavily_quota_cache.json'
    try:
        if not os.path.exists(cache_file):
            return False, ''
        with open(cache_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        failed_at = data.get('failed_at', '')
        if not failed_at:
            return False, ''
        from datetime import datetime as _dt, timedelta as _td
        try:
            failed_dt = _dt.fromisoformat(failed_at)
        except Exception:
            return False, ''
        cutoff = _dt.now() - _td(hours=ttl_hours)
        if failed_dt > cutoff:
            age_min = (_dt.now() - failed_dt).total_seconds() / 60
            return True, f'缓存命中（Tavily 上次失败距今 {age_min:.0f} 分钟）'
        return False, ''
    except Exception:
        return False, ''


def _write_tavily_quota_cache(reason):
    """写入 Tavily 失败状态缓存（24h TTL）"""
    cache_file = '.tavily_quota_cache.json'
    try:
        data = {
            'failed_at': datetime.now().isoformat(),
            'reason': reason[:200],
            'version': 1,
        }
        with open(cache_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass  # 缓存写入失败不影响主流程


def _clear_tavily_quota_cache():
    """Tavily 成功时清除缓存"""
    cache_file = '.tavily_quota_cache.json'
    try:
        if os.path.exists(cache_file):
            os.remove(cache_file)
    except Exception:
        pass


# 【2026-09-09 P1-5】BU 感知的搜索路由表
# 【2026-09-10 P1-B 修订】优先级调整为「反爬宽松 + 文章直链命中率高」的资讯站
# 优先 cls.cn / yicai.com / stcn.com（首页文章密度高、反爬松、对外部链接友好）
# 移除 oilchem.net / mysteel.com / cnevpost.com 站内搜（点开 403 / JS 渲染看不到内容）
BU_SEARCH_ROUTING = {
    # 锂电/电池/储能/正极材料 → 财联社 + 第一财经 + 证券时报优先
    '常州锂源': ['cls.cn', 'yicai.com', 'stcn.com', 'eastmoney.com', 'smm.cn'],
    '龙蟠时代': ['cls.cn', 'yicai.com', 'stcn.com', 'eastmoney.com', 'smm.cn'],
    '三金锂电': ['cls.cn', 'yicai.com', 'stcn.com', 'eastmoney.com', 'smm.cn'],
    '法恩莱特': ['cls.cn', 'yicai.com', 'stcn.com', 'eastmoney.com', 'smm.cn'],
    '山东美多': ['cls.cn', 'yicai.com', 'stcn.com', 'eastmoney.com', 'smm.cn'],
    # 汽车/出行 → 财联社 + 第一财经 + 证券时报（cnevpost.com 站内搜失效已移除）
    '迪克化学': ['cls.cn', 'yicai.com', 'stcn.com', 'eastmoney.com'],
    # 化肥/化工 → 财联社 + 第一财经 + 证券时报（oilchem 403 已移除）
    '可兰素': ['cls.cn', 'yicai.com', 'stcn.com', 'eastmoney.com'],
    '铂源催化': ['cls.cn', 'yicai.com', 'stcn.com', 'eastmoney.com'],
    # 润滑油/能源 → 财联社 + 第一财经 + 证券时报
    '润滑油': ['cls.cn', 'yicai.com', 'stcn.com', 'eastmoney.com'],
}


# 站内搜索 URL 模板
# 【2026-09-10 P1-B 修订】仅保留反爬宽松的财经资讯站
# oilchem.net / mysteel.com / cnevpost.com 因 403 / JS 渲染已移除
# 注意：这些 URL 必须经过 _is_article_url() 强校验才允许写入 JSON
SITE_SEARCH_TEMPLATES = {
    'cls.cn': 'https://www.cls.cn/searchPage?type=telegram&q={keyword}',       # 财联社电报搜索
    'yicai.com': 'https://www.yicai.com/search?keywords={keyword}',           # 第一财经搜索
    'stcn.com': 'https://www.stcn.com/search?keyword={keyword}',               # 证券时报搜索
    'eastmoney.com': 'https://so.eastmoney.com/web/s?keyword={keyword}',       # 东方财富站内搜索
    'smm.cn': 'https://www.smm.cn/search/?keyword={keyword}',                  # 上海有色搜索
}


def _normalize_bu_name(bu_name):
    """去掉 BU 名称的"事业部"后缀，用于匹配 BU_SEARCH_ROUTING"""
    if not bu_name:
        return ''
    name = bu_name.strip()
    if name.endswith('事业部'):
        name = name[:-3]
    return name


def search_with_trusted_sites(title, bu_name=''):
    """
    【2026-09-30 方案3 修订】BU 感知的多站点站内搜索 URL 兜底
    返回 TRUSTED_DOMAINS 内的高质量媒体搜索聚合页（如财联社搜索页）。

    改进历史：
    - 2026-09-10 P1-A：返回搜索聚合页 URL 被 _is_article_url 拒绝（_is_article_url 因 ?q= 拒所有搜索页）
    - 2026-09-30 方案3v2：_is_article_url 加入 TRUSTED_DOMAINS 豁免（白名单内搜索页视为合法入口），
      此函数恢复简单版本（直接返回搜索聚合页 URL）

    返回 (url, source_name, None) 或 (None, None, None)
    """
    import urllib.parse
    keyword = urllib.parse.quote(title)
    norm_bu = _normalize_bu_name(bu_name)

    # 根据 BU 选择优先级（兼容带"事业部"和不带两种格式）
    priority_sites = BU_SEARCH_ROUTING.get(norm_bu, BU_SEARCH_ROUTING.get(bu_name, ['cls.cn', 'yicai.com', 'stcn.com', 'eastmoney.com']))

    # 遍历优先级列表，构造 URL 并过文章直链强校验
    for site in priority_sites:
        template = SITE_SEARCH_TEMPLATES.get(site)
        if not template:
            continue
        url = template.replace('{keyword}', keyword)
        try:
            from urllib.parse import urlparse
            domain = urlparse(url).netloc.replace('www.', '')
        except Exception:
            continue

        # 【2026-09-30 方案3v2】_is_article_url 加入 TRUSTED_DOMAINS 豁免后，搜索聚合页可以通过
        if _is_article_url(url, domain):
            print(f"    [TrustedSites] 文章直链兜底: {domain} (BU={norm_bu or '默认'})")
            return url, domain, None
        else:
            print(f"    [TrustedSites] 拒掉非白名单搜索聚合页: {domain} (BU={norm_bu or '默认'})")
            continue

    print(f"    [TrustedSites] 全部拒绝，BU={norm_bu or '默认'} 无可用文章直链")
    return None, None, None


def search_with_eastmoney(title, max_results=5):
    """
    【2026-09-09 P1-3】使用东方财富站内搜索作为备用源
    优势：返回真实财经新闻，质量远高于 Bing
    URL 模板：https://search-api-web.eastmoney.com/search/jsonp

    【2026-11-12 P0 修复】原实现三处失效：
      1. param 用了简化结构（缺 type/client/clientVersion/嵌套 param）
         → 接口返回空壳，正则 `jQuery({...})` 匹配不到，报"响应格式不符"。
      2. 结果键名写死 `cmsArticle`/`data`，实际返回 `cmsArticleWebOld`。
      3. 无重试。该域名对当前出口 IP 存在间歇性 TLS 握手超时
         （_ssl.c:1015 handshake operation timed out），单次失败即放弃。
    现改为：完整 param + 正确键名 + 最多 3 次重试（指数退避）。
    """
    import json as _json
    import time as _time

    param_obj = {
        'uid': '',
        'keyword': title,
        'type': ['cmsArticleWebOld'],
        'client': 'web',
        'clientVersion': 'curr',
        'param': {
            'cmsArticleWebOld': {
                'searchScope': 'default',
                'sort': 'default',
                'pageIndex': 1,
                # 【2026-11-24 P0】取更多候选供 Top-N 回退（EastMoney 单页最多 10）
                'pageSize': max(max_results, 10),
            }
        },
    }
    api = (
        'https://search-api-web.eastmoney.com/search/jsonp?cb=jQuery&param='
        + urllib.parse.quote(_json.dumps(param_obj, ensure_ascii=False))
    )

    req = urllib.request.Request(
        api,
        headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Referer': 'https://so.eastmoney.com/',
            'Accept-Language': 'zh-CN,zh;q=0.9',
        }
    )

    raw = None
    last_err = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                raw = resp.read().decode('utf-8', errors='ignore')
            break
        except Exception as e:
            last_err = e
            if attempt < 2:
                _time.sleep(1.5 * (attempt + 1))

    if raw is None:
        print(f"    [EastMoney] 搜索失败(重试3次): {last_err}")
        return None, None, None

    # 去掉 jsonp 包裹（jQuery(...)
    m = re.search(r'jQuery\((\{.*\})\)', raw, re.DOTALL)
    if not m:
        print(f"    [EastMoney] 响应格式不符: {raw[:80]}...")
        return None, None, None

    data = _json.loads(m.group(1))
    result = data.get('result', {}) or {}
    items = (
        result.get('cmsArticleWebOld')
        or result.get('cmsArticle')
        or result.get('data')
        or []
    )
    if not items:
        print(f"    [EastMoney] 无结果: {title[:30]}...")
        return None, None, None

    first = items[0] if isinstance(items, list) else None
    if not first:
        return None, None, None

    # 【2026-11-12 P1 新增】不再盲取第一条，按「标题相关性」排序后择优。
    # 11-11 教训：跨省/跨主体同关键词误配隐蔽，取第一条极易配错源。
    def _clean(t):
        return re.sub(r'<[^>]+>', '', t) if isinstance(t, str) else ''

    scored = []
    for it in items:
        if not isinstance(it, dict):
            continue
        u = it.get('url', '')
        if not u:
            continue
        c_title = _clean(it.get('title', ''))
        c_body = _clean(it.get('content', ''))[:300]
        rel = _title_relevance(title, c_title + ' ' + c_body)
        scored.append((rel, c_title, u, it.get('date', '')))

    if not scored:
        return None, None, None

    scored.sort(key=lambda x: x[0], reverse=True)
    best_rel, best_title, url, best_date = scored[0]
    print(f"    [EastMoney] 找到链接(相关度 {best_rel:.2f}, {best_date}): {best_title[:44]}")

    # 【2026-11-24 P0 修复】Top-N 候选回退：不再只认 Top1。
    # 背景：Tavily 配额长期耗尽(432) ⇒ EastMoney 成为唯一稳定产出真实财经直链的通道。
    #   实测（11-24 探针）：EastMoney 一次返回 10 条候选，Top1 常因「相关度<0.25」被直接放弃，
    #   而 Top1/Top2 本身可能是完全匹配的真源（如「昆仑新材港股聆讯」rel=0.24 被 0.25 阈值差 0.01 砍掉，
    #   但页面级收口校验 _verify_final_url 判定通过）。
    #   ⇒ 把「搜索期粗排」与「页面级精算」职责分开：粗排只负责排序，
    #      最终是否采用交由权威的 _verify_final_url（页面自述标题 Dice + 可达性 + 新鲜度）裁决。
    #   本函数返回 Top1 作为首选，同时把完整候选列表写入全局 _EM_CANDIDATE_CACHE，
    #   由 enrich_news_with_urls 在 Top1 被收口校验否决时按序回退。
    global _EM_CANDIDATE_CACHE
    _EM_CANDIDATE_CACHE[title] = [
        {'url': u, 'title': ct, 'rel': rel, 'date': dt}
        for rel, ct, u, dt in scored[:_EM_CANDIDATE_TOPN]
    ]

    # 相关度过低（<0.25）视为不匹配（同 Tavily 阈值）
    if best_rel < 0.25:
        print(f"    [EastMoney] 相关度过低({best_rel:.2f})，放弃 Top1（保留候选供 Top-N 回退）: {best_title[:40]}")
        return None, None, None

    return url, 'eastmoney.com', None


# ============================================================
# 【2026-09-10 P1-C 新增】WebFetch Bing 兜底源
# 背景：
#   - 中文搜索引擎（百度/搜狗/神马）对 curl/Playwright 都 IP 风控
#   - Tavily 持续失败，Bing 中文搜索质量差
#   - workbuddy 自带的 WebFetch 工具走代理，可绕过 IP 风控拿到 Bing 真实 SERP
# 设计：
#   1. 通过 _webfetch_bing_serp(title) 调用 workbuddy 的 WebFetch
#   2. WebFetch 返回 markdown 格式的 SERP，AI 提取前 N 条真实文章直链
#   3. 缓存：同一 title 24h 内复用结果（避免重复 5-10 秒慢调用）
#   4. 开关：环境变量 ENABLE_WEBFETCH_BING 控制，默认 True
#   5. 兜底位置：search_news_url 主流程中 EastMoney 之后、trusted_sites 之前
# ============================================================

WEBFETCH_BING_CACHE_FILE = '.webfetch_bing_cache.json'
WEBFETCH_BING_CACHE_TTL_HOURS = 24
WEBFETCH_BING_MAX_CANDIDATES = 8


def _read_webfetch_bing_cache(title):
    """
    读取 WebFetch Bing 缓存。
    返回 (cached_result, cache_age_hours)。
    cached_result 为 dict {'url': ..., 'source': ...} 或 None。
    """
    try:
        if not os.path.exists(WEBFETCH_BING_CACHE_FILE):
            return None, -1
        with open(WEBFETCH_BING_CACHE_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        # 缓存结构: {title_hash: {result, saved_at}}
        import hashlib
        title_hash = hashlib.md5(title.encode('utf-8')).hexdigest()
        entry = data.get(title_hash)
        if not entry:
            return None, -1
        saved_at = entry.get('saved_at', '')
        result = entry.get('result')
        if not saved_at or not result:
            return None, -1
        from datetime import datetime as _dt, timedelta as _td
        try:
            saved_dt = _dt.fromisoformat(saved_at)
        except Exception:
            return None, -1
        age = _dt.now() - saved_dt
        if age > _td(hours=WEBFETCH_BING_CACHE_TTL_HOURS):
            return None, -1
        return result, age.total_seconds() / 3600
    except Exception:
        return None, -1


def _write_webfetch_bing_cache(title, result):
    """写入 WebFetch Bing 缓存"""
    try:
        import hashlib
        title_hash = hashlib.md5(title.encode('utf-8')).hexdigest()
        # 读取已有缓存
        existing = {}
        if os.path.exists(WEBFETCH_BING_CACHE_FILE):
            try:
                with open(WEBFETCH_BING_CACHE_FILE, 'r', encoding='utf-8') as f:
                    existing = json.load(f)
            except Exception:
                existing = {}
        # 只保留 200 条最近缓存，避免文件无限增长
        if len(existing) >= 200:
            # 按 saved_at 排序，删掉最旧的 50 条
            items = sorted(existing.items(), key=lambda kv: kv[1].get('saved_at', ''))
            for k, _ in items[:50]:
                del existing[k]
        existing[title_hash] = {
            'title': title[:100],
            'result': result,
            'saved_at': datetime.now().isoformat(),
        }
        with open(WEBFETCH_BING_CACHE_FILE, 'w', encoding='utf-8') as f:
            json.dump(existing, f, ensure_ascii=False, indent=2)
    except Exception:
        pass  # 缓存写入失败不影响主流程


def _is_webfetch_bing_enabled():
    """环境变量开关 ENABLE_WEBFETCH_BING；默认 True"""
    val = os.environ.get('ENABLE_WEBFETCH_BING', '1').strip().lower()
    return val in ('1', 'true', 'yes', 'on')


def _parse_bing_serp_markdown(md_text, title):
    """
    从 WebFetch 返回的 Bing SERP markdown 中提取真实文章直链。
    WebFetch 返回的格式类似：
        01. [腾讯网](https://news.qq.com/rain/a/20260512A09UPS00)
            标题：国六重型车排放...
        02. [新浪财经](https://finance.sina.com.cn/...)
            ...

    提取规则：
    - 抓所有形如 (https://...) 的外链
    - 排除搜索页/聚合页/搜索引擎自家
    - 过 _is_article_url 强校验
    - 【2026-09-15 P2-1】加日期过滤：URL 路径含日期且 7 天前 → 拒掉（防止命中 2019 年老文章）
    - 【2026-09-15 P2-3】排除搜狐财经（sohu.com 已知 ID 355456174 是 2019 年老文章，可信度低）
    """
    import re as _re
    hrefs = _re.findall(r'\((https?://[^\s\)]+)\)', md_text)
    skip_domains = (
        'bing.com', 'microsoft.com', 'msn.com', 'go.microsoft.com',
        'baidu.com', 'sogou.com', 'sm.cn', 'toutiao.com', 'youdao.com',
        'so.com', 'gtimg.com', 'bdstatic.com', 'bdimg.com', 'alicdn.com',
        'tencent.com', 'html5.qq.com', 'gov.cn', 'miit.gov.cn',
        'wikipedia.org', 'youtube.com', 'youTube.com', 'bilibili.com',
        'baike.baidu.com', 'zhihu.com', 'csdn.net', '163.com/dy',
        'sohu.com',  # 【P2-3】搜狐财经 URL 可信度低，命中后用户看到的可能是 2019 年老文章
    )
    out = []
    seen = set()
    for h in hrefs:
        h_clean = h.replace('&', '&')
        # 去掉 markdown 链接里的"显示文本"残留
        if ' ' in h_clean:
            h_clean = h_clean.split()[0]
        if not h_clean.startswith('http'):
            continue
        if any(d in h_clean for d in skip_domains):
            continue
        if h_clean in seen:
            continue
        seen.add(h_clean)
        # 【P2-1】日期过滤：URL 含日期且 7 天前 → 拒掉
        try:
            if is_old_url(h_clean, max_days=7):
                continue
        except Exception:
            pass
        # 过文章直链强校验
        try:
            from urllib.parse import urlparse
            domain = urlparse(h_clean).netloc.lower().replace('www.', '')
            if _is_article_url(h_clean, domain):
                out.append((h_clean, domain))
                if len(out) >= WEBFETCH_BING_MAX_CANDIDATES:
                    break
        except Exception:
            continue
    return out


def search_with_webfetch_bing(title, use_cache=True):
    """
    【2026-09-10 P1-C 新增】通过 WebFetch 工具调用 Bing 搜索。
    用于绕过中文搜索引擎 IP 风控，拿到真实文章直链。

    ⚠️ 该函数需要在 workbuddy/Cursor 等支持 WebFetch 工具的环境中运行。
    ⚠️ 当作为独立 Python 脚本执行时，WebFetch 工具不可用，会自动降级到 urllib 直连 Bing（仅供调试）。

    Args:
        title: 新闻标题
        use_cache: 是否使用 24h 缓存（默认 True）

    Returns:
        (url, source_name, None) 或 (None, None, None)
    """
    if not _is_webfetch_bing_enabled():
        return None, None, None

    # 缓存检查
    if use_cache:
        cached, age = _read_webfetch_bing_cache(title)
        if cached and cached.get('url'):
            print(f"    [WebFetchBing] 缓存命中（{age:.1f}h 前）: {cached.get('source', '?')} - {cached['url'][:60]}...")
            return cached['url'], cached['source'], None

    # 检测 WebFetch 工具是否可用
    webfetch_available = False
    try:
        import builtins
        # workbuddy 在运行时注入了 _workbuddy_webfetch 函数
        webfetch_available = callable(getattr(builtins, '_workbuddy_webfetch', None))
    except Exception:
        webfetch_available = False

    if not webfetch_available:
        # 非 workbuddy 环境：尝试 urllib 直连 Bing（仅供独立脚本测试）
        return _search_with_webfetch_bing_fallback(title, use_cache)

    try:
        # 调用 workbuddy 注入的 WebFetch 工具
        # query 模板：标题 + 2026（增加时效性）
        bing_url = 'https://www.bing.com/search?q=' + urllib.parse.quote(f'{title} 2026')
        prompt = (
            "从这个 Bing 搜索结果页面中提取前 5 条新闻的真实文章直链（URL），"
            "并附上对应的标题。只需要返回 JSON 数组，每条包含 url 和 title 字段。"
            "优先选择中国主流财经媒体（财联社、第一财经、证券时报、东方财富、"
            "新浪财经、和讯、网易财经、凤凰财经、搜狐财经、SMM、电池中国网等）"
            "的文章直链，忽略百度百科、知乎、微信、POSCO/公司官网、视频网站等无关结果。"
        )
        result_text = builtins._workbuddy_webfetch(bing_url, prompt)
        if not result_text:
            print(f"    [WebFetchBing] WebFetch 返回为空: {title[:30]}")
            return None, None, None

        candidates = _parse_bing_serp_markdown(result_text, title)
        if not candidates:
            print(f"    [WebFetchBing] 未提取到文章直链: {title[:30]}")
            return None, None, None

        url, source = candidates[0]
        print(f"    [WebFetchBing] 找到链接: {source} - {url[:60]}...")
        result = {'url': url, 'source': source}
        _write_webfetch_bing_cache(title, result)
        return url, source, None
    except Exception as e:
        print(f"    [WebFetchBing] 异常: {e}")
        return None, None, None


def _search_with_webfetch_bing_fallback(title, use_cache=True):
    """
    WebFetch 不可用时的降级方案：直接用 urllib 调用 Bing 国际版。
    注意：作为独立脚本运行时，中文搜索引擎可能 IP 风控，降级方案成功率较低。

    【2026-09-15 P2 修复】与 WebFetch 路径对齐：
    - 加日期过滤（is_old_url max_days=7）
    - 加搜狐财经排除（sohu.com）
    """
    try:
        import urllib.request, urllib.parse, ssl
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE

        bing_url = 'https://www.bing.com/search?q=' + urllib.parse.quote(f'{title} 2026')
        req = urllib.request.Request(bing_url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
            'Accept-Language': 'zh-CN,zh;q=0.9',
        })
        r = urllib.request.urlopen(req, timeout=15, context=ctx)
        body = r.read().decode('utf-8', errors='ignore')

        import re as _re
        # Bing PC 端搜索结果 a 链接
        hrefs = _re.findall(r'href="(https?://[^"#]+)"', body)
        skip = (
            'bing.com', 'microsoft.com', 'msn.com', 'go.microsoft.com',
            'baidu.com', 'sogou.com', 'sm.cn', 'toutiao.com', 'youdao.com',
            'so.com', 'gtimg.com', 'bdstatic.com', 'bdimg.com', 'alicdn.com',
            'tencent.com', 'html5.qq.com', 'gov.cn', 'miit.gov.cn',
            'wikipedia.org', 'youtube.com', 'bilibili.com',
            'baike.baidu.com', 'zhihu.com', 'csdn.net',
            'sohu.com',  # 【P2-3】搜狐财经 URL 可信度低
        )
        for h in hrefs:
            h_clean = h.replace('&', '&')
            if any(d in h_clean for d in skip):
                continue
            # 【P2-1】日期过滤：URL 含日期且 7 天前 → 拒掉
            try:
                if is_old_url(h_clean, max_days=7):
                    continue
            except Exception:
                pass
            from urllib.parse import urlparse
            domain = urlparse(h_clean).netloc.lower().replace('www.', '')
            if _is_article_url(h_clean, domain):
                print(f"    [WebFetchBing-Fallback] 找到链接: {domain} - {h_clean[:60]}...")
                result = {'url': h_clean, 'source': domain}
                if use_cache:
                    _write_webfetch_bing_cache(title, result)
                return h_clean, domain, None

        print(f"    [WebFetchBing-Fallback] 未找到: {title[:30]}")
        return None, None, None
    except Exception as e:
        print(f"    [WebFetchBing-Fallback] 异常: {type(e).__name__}: {e}")
        return None, None, None


def search_with_tavily(title, api_key):
    """
    使用Tavily API搜索新闻URL（只获取URL，不获取图片）

    ⚠️ 重要：Tavily返回的image_url全部是新闻文章的嵌入配图/截图/图表，
    这类图片质量差且不符合展示要求。因此本函数不再返回任何image_url。
    图片统一由 Unsplash 高质量图库提供。

    【2026-11-06 P0 修复】返回值扩展为 (result, api_failed)
      - result = (url, source, '') 或 (None, None, None)
      - api_failed = True 表示 Tavily API 本身故障（401/429/503/网络异常）
        → 调用方可写入失败缓存；False 表示仅该标题无结果 → 不应影响后续条目
    """
    try:
        import urllib.request
        import json

        # Tavily Search API endpoint
        url = "https://api.tavily.com/search"

        # 构建请求数据（新增 max_days 参数，只返回近期结果）
        data = {
            "api_key": api_key,
            "query": title,
            "max_results": 5,
            "search_depth": "basic",
            "include_answer": False,
            "include_raw_content": False,
            "include_images": False,
            "max_days": 7  # 🆕 只返回最近7天的结果
        }

        req = urllib.request.Request(
            url,
            data=json.dumps(data).encode('utf-8'),
            headers={
                'Content-Type': 'application/json'
            }
        )

        with urllib.request.urlopen(req, timeout=10) as resp:
            result = json.loads(resp.read().decode('utf-8'))

        # 提取结果，过滤付费墙和旧闻URL
        results = result.get('results', [])
        # 【2026-11-06 P0 修复】按「与早报标题的相关性」排序候选，
        # 原逻辑取第一个通过过滤的结果 → 语义不匹配的文章被当成正确链接
        # （例："山东润滑油产业四化升级" 命中 "2025年集团公司年报"）
        # 现改为：对每个候选计算标题关键词覆盖率，取覆盖率最高者；
        # 覆盖率过低（<0.25）视为不匹配，拒绝该候选并继续下一个。
        query_kw = _extract_relevance_terms(title)
        candidates = []
        for res in results:
            u = res.get('url', '')
            res_title = res.get('title', '') or ''
            s = res.get('source') or res_title or '未知来源'
            # 检查付费墙
            if is_paywall_url(u):
                print(f"    [Tavily] 跳过付费墙: {u[:60]}...")
                continue
            # 【2026-11-06 P0 修复】黑名单域名过滤（搜狐等低可信站点）
            # 缺失此关时 Tavily 会返回 sohu.com 等黑名单域，绕过可信度校验
            from urllib.parse import urlparse as _urlparse
            _dom = _urlparse(u).netloc.lower().replace('www.', '')
            if any(bad in _dom for bad in UNTRUSTED_DOMAINS):
                print(f"    [Tavily] 跳过黑名单域名: {_dom}")
                continue
            # 🆕 检查是否是旧闻URL
            if is_old_url(u, max_days=7):
                continue  # 已打印日志，直接跳过
            # 【2026-11-06 P0 修复】文章直链校验：Tavily 会返回搜索聚合页/APP 下载页，
            # 这些点击后跳转不对（与 cls.cn 搜索页同病），必须在写入 JSON 前拒掉
            if not _is_article_url(u, _dom):
                print(f"    [Tavily] 跳过非文章直链: {u[:60]}...")
                continue
            # 相关性打分：字符二元组 Dice 相似度（对 LLM 改写标题鲁棒）
            # 【2026-11-06 P0 修订】用 _title_relevance 取代纯分词命中率
            relevance = _title_relevance(title, res_title + ' ' + u)
            # 【2026-11-06 P0 新增】可达性探测：不可达链接对用户等同坏链
            # （实测 hirohida.com SSL handshake timeout，标题匹配但打不开）
            if not _is_url_reachable(u):
                print(f"    [Tavily] 跳过不可达URL: {u[:60]}...")
                continue
            candidates.append((relevance, int(relevance * 100), u, s, res_title))
            print(f"    [Tavily] 候选: 相关度 {relevance:.2f} - {res_title[:40]}")

        valid_result = None
        # 优先取相关度最高的；相关度过低的先留作兜底（仅当无高相关候选时使用）
        if candidates:
            candidates.sort(key=lambda x: (-x[0], -x[1]))
            best_rel, best_hit, best_url, best_src, best_title = candidates[0]
            if best_rel >= 0.25:
                valid_result = (best_url, best_src)
                print(f"    [Tavily] 选定最佳候选（相关度 {best_rel:.2f}）: {best_title[:50]}")
            else:
                print(f"    [Tavily] 全部候选相关度偏低（最高 {best_rel:.2f} < 0.25），不采用")

        if valid_result:
            url, source = valid_result
            print(f"    [Tavily] 找到链接: {source} - {url[:60]}... (图片由Unsplash提供)")
            return (url, source, ''), False
        else:
            # 所有结果都被过滤，回退：取第一个非付费墙且非黑名单的结果（不过日期过滤）
            # 【2026-11-06 P0 修复】回退分支同样应用黑名单过滤，
            # 否则搜狐等低可信站点仍会绕过校验写入 JSON
            # 【2026-11-06 P0 修复】回退也必须满足相关性下限，
            # 否则会写入语义无关的链接（跳转过去看不到对应新闻）
            for res in results:
                u = res.get('url', '')
                s = res.get('source', res.get('title', '未知来源'))
                if is_paywall_url(u):
                    continue
                _dom2 = _urlparse(u).netloc.lower().replace('www.', '')
                if any(bad in _dom2 for bad in UNTRUSTED_DOMAINS):
                    continue
                _rel = _title_relevance(title, res.get('title', '') + ' ' + u)
                if _rel < 0.25:
                    continue
                print(f"    [Tavily] ⚠️ 所有结果均为旧闻，回退使用: {s} - {u[:60]}...")
                return (u, s, ''), False

        print(f"    [Tavily] 未找到有效结果: {title[:30]}...")
        return (None, None, None), False

    except Exception as e:
        # 【2026-10-13 P1 #5 改进】区分错误类型便于排错
        # 优先用 HTTPError.code（401=key失效, 429=限流, 503=服务暂不可用）
        err_type = type(e).__name__
        http_code = getattr(e, 'code', None)
        reason = getattr(e, 'reason', None)
        diag = f"type={err_type}"
        if http_code is not None:
            diag += f", http_code={http_code}"
        if reason:
            diag += f", reason={reason}"
        print(f"    [Tavily] API调用失败: {diag}, msg={e}")
        # 【2026-11-06 P0 修复】API 故障标记 → 调用方写失败缓存
        return (None, None, None), True


def search_with_bocha(title, api_key):
    """
    【2026-11-12 路线B】使用博查 Web Search API 作为替代主源。

    背景：Tavily 配额耗尽(432)后，EastMoney 虽能兜底但只覆盖财经，
    对润滑油/化工/可兰素等非财经主题命中差。博查为国内语义搜索 API，
    中英文通吃、支持 freshness 时间筛选，接替 Tavily 作首选主源。

    返回与 search_with_tavily 同构：(result, api_failed)
      - result = (url, source, '') 或 (None, None, None)
      - api_failed = True 表示 API 本身故障(401/403/429/网络异常)
        → 调用方决定是否写失败缓存；False 表示仅该标题无结果 → 继续其他源

    API 规范（博查 Web Search，兼容 Bing 响应结构）：
      POST https://api.bochaai.com/v1/web-search
      Header: Authorization: Bearer <key>
      Body: {query, count, freshness, summary}
    """
    try:
        import urllib.request
        import json
        from urllib.parse import urlparse as _urlparse

        url = "https://api.bochaai.com/v1/web-search"
        payload = {
            "query": title,
            "count": 5,
            "summary": True,      # 返回摘要（投票时相关度打分辅助）
            "freshness": "oneWeek",  # 仅近一周结果
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode('utf-8'),
            headers={
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {api_key}',
            },
        )

        with urllib.request.urlopen(req, timeout=10) as resp:
            result = json.loads(resp.read().decode('utf-8'))

        # 防御性解析：兼容 Bing 兼容外壳 / data 包装 / 顶层 value 三种结构
        articles = None
        if isinstance(result, dict):
            root = result.get('data') if isinstance(result.get('data'), dict) else result
            for key in ('webPages', 'results'):
                node = root.get(key)
                if isinstance(node, dict):
                    inner = node.get('value')
                    if isinstance(inner, list):
                        articles = inner
                        break
            if articles is None:
                for key in ('value', 'articles'):
                    v = root.get(key)
                    if isinstance(v, list):
                        articles = v
                        break
        if not articles:
            print(f"    [Bocha] 无有效响应结构: {title[:30]}...")
            return (None, None, None), False

        candidates = []
        for art in articles:
            if not isinstance(art, dict):
                continue
            u = art.get('url') or ''
            if not u:
                continue
            res_title = art.get('name') or art.get('title') or ''
            s = art.get('siteName') or art.get('source') or res_title or '未知来源'
            # 付费墙
            if is_paywall_url(u):
                print(f"    [Bocha] 跳过付费墙: {u[:60]}...")
                continue
            # 黑名单域名
            _dom = _urlparse(u).netloc.lower().replace('www.', '')
            if any(bad in _dom for bad in UNTRUSTED_DOMAINS):
                print(f"    [Bocha] 跳过黑名单域名: {_dom}")
                continue
            # 旧闻
            if is_old_url(u, max_days=7):
                continue
            # 文章直链强校验（拒绝搜索聚合页/APP 下载页）
            if not _is_article_url(u, _dom):
                print(f"    [Bocha] 跳过非文章直链: {u[:60]}...")
                continue
            # 相关性打分（与 Tavily 同阈值 0.25）
            relevance = _title_relevance(title, res_title + ' ' + u)
            # 可达性探测
            if not _is_url_reachable(u):
                print(f"    [Bocha] 跳过不可达URL: {u[:60]}...")
                continue
            candidates.append((relevance, int(relevance * 100), u, s, res_title))
            print(f"    [Bocha] 候选: 相关度 {relevance:.2f} - {res_title[:40]}")

        if candidates:
            candidates.sort(key=lambda x: (-x[0], -x[1]))
            best_rel, _, best_url, best_src, best_title = candidates[0]
            if best_rel >= 0.25:
                print(f"    [Bocha] 选定最佳候选（相关度 {best_rel:.2f}）: {best_title[:50]}")
                return (best_url, best_src, ''), False
            print(f"    [Bocha] 全部候选相关度偏低（最高 {best_rel:.2f} < 0.25），不采用")

        print(f"    [Bocha] 未找到有效结果: {title[:30]}...")
        return (None, None, None), False

    except Exception as e:
        # 401=key失效 / 403=无权限 / 429=配额 / 503=服务不可用 / 网络异常
        http_code = getattr(e, 'code', None)
        diag = f"type={type(e).__name__}"
        if http_code is not None:
            diag += f", http_code={http_code}"
        reason = getattr(e, 'reason', None)
        if reason:
            diag += f", reason={reason}"
        print(f"    [Bocha] API调用失败: {diag}, msg={e}")
        return (None, None, None), True


def _decode_bing_ck_url(ck_url):
    """
    从 Bing ck/a 重定向链接中提取真实 URL
    真实 URL 被 base64 编码到 &u= 参数中（带 a1/a2 AES 标识前缀）
    返回原始 URL 或 None
    """
    import re as _re
    import base64
    m = _re.search(r'[?&]u=([^&]+)', ck_url)
    if not m:
        return None
    u = m.group(1)
    # 去掉 a1/a2 AES 前缀（AES-encrypted marker）
    if u.startswith(('a1', 'a2', 'a3')):
        u = u[2:]
    # base64 解码（可能含 URL-safe 字符 + padding）
    try:
        # 补齐 padding
        padded = u + '=' * (-len(u) % 4)
        decoded = base64.urlsafe_b64decode(padded).decode('utf-8', errors='ignore')
        # 过滤太短的结果（可能是 hash）
        if len(decoded) < 10:
            return None
        return decoded
    except Exception:
        return None


def _score_bing_candidate(url, title):
    """
    给 Bing 候选 URL 打分，返回 (score, reason)
    白名单命中 +100；黑名单命中 -1000（直接排除）；
    标题关键词在 URL 中 +50；财经/锂电相关域名 +20。
    【2026-09-09】新增：未命中任何加分项的中性候选得 -50（避免 china-airlines 之类的无关结果被接受）
    """
    from urllib.parse import urlparse, unquote
    try:
        parsed = urlparse(url)
        domain = parsed.netloc.lower().replace('www.', '')
    except Exception:
        return -1000, 'parse_failed'

    # 黑名单 → 直接否决
    for bad in UNTRUSTED_DOMAINS:
        if bad in domain:
            return -1000, f'blacklisted:{bad}'

    # 白名单 → 大幅加分
    # 【2026-11-06 P0 修复】白名单命中不再无条件 return 100：
    # 原逻辑下 shandong.gov.cn（政府站首页）与 qianqian.163.com（推荐页）
    # 也能拿满分并被选中，跳转后根本不是对应新闻。
    # 新逻辑：白名单只加分，仍需通过「文章直链 + 语义相关性」双重校验。
    for good in TRUSTED_DOMAINS:
        if good in domain:
            # 首页 / 推荐页 / 列表页直接降权
            _p = parsed.path.strip('/')
            if not _p or _p in ('search', 'index.html', 'index.htm', 'recommend', 'hot'):
                return -30, f'trusted_but_homepage:{good}'
            # 语义相关性不足 → 否决
            if title:
                _rel = _title_relevance(title, unquote(parsed.path) + ' ' + unquote(parsed.query))
                if _rel < 0.15:
                    return -60, f'trusted_but_irrelevant:{good}(rel={_rel:.2f})'
            return 100, f'trusted:{good}'

    score = 0
    reasons = []

    # 【2026-09-09】标题关键词在 URL 中（path + query 解码后）
    # 要求 ≥2 个关键词匹配，避免 "PEM" 等单字误判（SSL PEM 文件 vs 质子交换膜 PEM）
    if title:
        keywords = _extract_title_keywords(title)
        decoded = (unquote(parsed.path) + ' ' + unquote(parsed.query)).lower()
        hit = sum(1 for kw in keywords if kw.lower() in decoded)
        if hit >= 2:  # 至少 2 个关键词匹配
            score += 50 * hit
            reasons.append(f'kw:{hit}')
        elif hit == 1:
            # 单关键词匹配：减分（避免同名误判）
            score -= 30
            reasons.append('single_kw_risk')

    # 财经/锂电相关域名关键词加分
    fin_kw = ['finance', 'news', '财经', '证券', '锂', '电池', 'battery', 'energy',
              'oil', 'petroleum', 'steel', 'chem', 'futures', 'auto', 'car']
    if any(k in domain for k in fin_kw):
        score += 20
        reasons.append('fin_domain')

    # 短路径（首页/聚合页）减分
    path = parsed.path.strip('/')
    if not path or path in ('search', 'index.html', 'index.htm'):
        score -= 30
        reasons.append('homepage')

    # 【2026-09-09】中性候选（无任何加分项）默认 -50，避免不相关域名通过
    if not reasons:
        score -= 50
        reasons.append('unrelated')

    return score, ','.join(reasons) if reasons else 'no_match'


def search_with_bing(title, max_results=15):
    """使用Bing搜索（备用方法）

    2026-09-09 改进：
    1. 从 <a class="tilk" ... href="bing.com/ck/a?u=BASE64"> 解码真实 URL
    2. 提取 15 个候选（而不是 5 个）以提高命中率
    3. 按可信度分数排序：白名单 +100, 黑名单 -1000, 标题关键词 +50
    4. 取分数最高的，而非"第一个通过"
    """
    try:
        query = urllib.parse.quote_plus(title)
        search_url = f"https://www.bing.com/search?q={query}&setlang=zh-CN"

        req = urllib.request.Request(
            search_url,
            headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            }
        )

        with urllib.request.urlopen(req, timeout=10) as resp:
            html = resp.read().decode('utf-8', errors='ignore')

        # 【2026-09-09 改进】匹配 <a class="tilk" ... href="..."> 块（class 在 href 前面）
        # 同时解码 ck/a 链接的 &u= 参数拿到真实 URL
        tilk_pattern = r'<a\s+class="tilk"[^>]+href="([^"]+)"'
        ck_urls = re.findall(tilk_pattern, html)
        if not ck_urls:
            # 备选：h2>a 模式（部分 Bing 响应仍用此格式）
            ck_urls = re.findall(r'<h2><a[^>]+href="([^"]+)"', html)

        if not ck_urls:
            # 调试：保存HTML到文件
            # 【2026-10-13 P0 修复】标题含 / 等非法字符会导致 Errno 2，
            # 用 _safe_filename_slug 兜底（中文标点也折叠为下划线）
            slug = _safe_filename_slug(title, max_len=20)
            debug_file = f"D:/trae/AI Daily report/debug_bing_{slug}.html"
            with open(debug_file, 'w', encoding='utf-8') as f:
                f.write(html)
            # 【2026-10-13 P1 #5 改进】检测反爬/限流特征，区分"真无结果"vs"被拦截"
            anti_bot_signs = ['captcha', 'unusual traffic', 'verify you are human',
                              'access denied', 'rate limit', '请输入验证码', '访问受限']
            hit = next((s for s in anti_bot_signs if s.lower() in html.lower()), None)
            if hit:
                print(f"    [Bing] 未找到结果（疑似反爬：'{hit}'），HTML已保存到: {debug_file}")
            else:
                print(f"    [Bing] 未找到结果，HTML已保存到: {debug_file}")
            return None, None, None

        # 解码所有候选 URL
        decoded_urls = []
        for ck_url in ck_urls:
            # HTML 实体反转义
            ck_url_clean = ck_url.replace('&amp;', '&')
            real_url = _decode_bing_ck_url(ck_url_clean)
            if real_url and real_url.startswith(('http://', 'https://')):
                decoded_urls.append(real_url)

        if not decoded_urls:
            print(f"    [Bing] {len(ck_urls)} 个 ck/a 链接均解码失败")
            return None, None, None

        # 去重（保持顺序）
        seen = set()
        unique_urls = []
        for u in decoded_urls:
            if u not in seen:
                seen.add(u)
                unique_urls.append(u)

        # 过滤掉 bing.com/microsoft.com 自身的链接（ck/a 解码偶尔会失败回退到 bing）
        unique_urls = [u for u in unique_urls if 'bing.com' not in urllib.parse.urlparse(u).netloc
                       and 'microsoft.com' not in urllib.parse.urlparse(u).netloc]

        if not unique_urls:
            print(f"    [Bing] 全部候选均为 bing/microsoft 自身链接")
            return None, None, None

        # 过滤付费墙和旧闻URL
        filtered_urls = []
        for url in unique_urls[:max_results]:
            if is_paywall_url(url):
                print(f"    [Bing] 跳过付费墙: {url[:60]}...")
                continue
            if is_old_url(url, max_days=30):
                continue  # 已打印日志
            filtered_urls.append(url)

        if not filtered_urls:
            print(f"    [Bing] 所有候选均为付费墙或旧闻: {title[:30]}...")
            return None, None, None

        # 【2026-09-09 改进】按可信度分数排序，取分数最高的
        scored = []
        for url in filtered_urls:
            score, reason = _score_bing_candidate(url, title)
            if score > -1000:  # 排除黑名单
                scored.append((score, reason, url))

        if not scored:
            print(f"    [Bing] 所有候选均在黑名单内: {title[:30]}...")
            return None, None, None

        # 按分数降序排序，取 Top 1
        scored.sort(key=lambda x: -x[0])
        best_score, best_reason, best_url = scored[0]

        # 【2026-09-09】所有候选均为负分（无关），放弃 Bing（让后续继承或兜底生效）
        if best_score < 0:
            print(f"    [Bing] 最佳候选分数 {best_score}（{best_reason}），放弃（无关内容）")
            return None, None, None

        try:
            from urllib.parse import urlparse
            domain = urlparse(best_url).netloc.replace('www.', '')
        except Exception:
            domain = '未知来源'
        print(f"    [Bing] 找到链接: {domain} - {best_url[:60]}... (score={best_score}, {best_reason})")
        return best_url, domain, None

    except Exception as e:
        # 【2026-10-13 P1 #5 改进】区分网络/超时/HTTP/未知错误
        err_type = type(e).__name__
        http_code = getattr(e, 'code', None)
        reason = getattr(e, 'reason', None)
        diag = f"type={err_type}"
        if http_code is not None:
            diag += f", http_code={http_code}"
        if reason:
            diag += f", reason={reason}"
        print(f"    [Bing] 搜索失败: {diag}, msg={e}")
        return None, None, None

def load_existing_news_for_url_inheritance():
    """
    加载旧的hot_news_data.json，返回一个字典：title -> {url, url_source}
    用于在URL搜索失败时继承旧的URL
    优先读取当前文件，如果无URL记录则尝试从git历史加载
    """
    inheritance_map = {}
    
    def parse_and_build_map(json_str_or_data):
        """解析JSON并构建inheritance_map，返回记录数"""
        nonlocal inheritance_map
        inheritance_map = {}  # 重置
        try:
            if isinstance(json_str_or_data, str):
                old_data = json.loads(json_str_or_data)
            else:
                old_data = json_str_or_data
            old_news = old_data.get('news', [])
            for old_item in old_news:
                title = old_item.get('title', '')
                url = old_item.get('url')
                url_source = old_item.get('url_source')
                image_url = old_item.get('image_url')  # 也继承image_url
                if title and url:  # 只继承有URL的旧数据
                    inheritance_map[title] = {
                        'url': url,
                        'url_source': url_source,
                        'image_url': image_url
                    }
            return len(inheritance_map)
        except Exception as e:
            print(f"  [继承] 解析JSON失败: {e}")
            return 0
    
    # 方法1：读取当前文件
    try:
        if os.path.exists(OUTPUT_FILE):
            with open(OUTPUT_FILE, 'r', encoding='utf-8') as f:
                content = f.read()
            count = parse_and_build_map(content)
            if count > 0:
                print(f"  [继承] 从当前文件加载URL映射（{count}条有URL的记录）")
                return inheritance_map
            else:
                print(f"  [继承] 当前文件无URL记录（{count}条），尝试git历史...")
    except Exception as e:
        print(f"  [继承] 读取当前文件失败: {e}")
    
    # 方法2：从git历史加载（找到最近一个有URL记录的版本）
    try:
        import subprocess
        # 找到最近修改hot_news_data.json的commit（最多查10个）
        result = subprocess.run(
            ['git', 'log', '--oneline', '-10', '--', 'hot_news_data.json'],
            capture_output=True, text=True, cwd=os.path.dirname(OUTPUT_FILE)
        )
        if result.returncode == 0 and result.stdout.strip():
            commits = result.stdout.strip().split('\n')
            for commit_line in commits:
                commit_hash = commit_line.split()[0]
                # 读取该commit的hot_news_data.json
                show_result = subprocess.run(
                    ['git', 'show', f'{commit_hash}:hot_news_data.json'],
                    capture_output=True, text=True, cwd=os.path.dirname(OUTPUT_FILE)
                )
                if show_result.returncode == 0:
                    count = parse_and_build_map(show_result.stdout)
                    if count > 0:
                        print(f"  [继承] 从git历史 {commit_hash} 加载URL映射（{count}条有URL的记录）")
                        return inheritance_map
            print(f"  [继承] git历史中未找到有URL记录的版本")
    except Exception as e:
        print(f"  [继承] 读取git历史失败: {e}")
    
    return inheritance_map

def fuzzy_match_title(new_title, inheritance_map, min_prefix=15):
    """
    模糊匹配标题：如果新标题的前min_prefix个字符与旧标题的前min_prefix个字符相同，
    则认为匹配（返回旧标题的url信息）
    """
    if not new_title or not inheritance_map:
        return None
    
    new_prefix = new_title[:min_prefix]
    
    # 方法1：前缀匹配（最快）
    for old_title, old_data in inheritance_map.items():
        if old_title.startswith(new_prefix) or new_title.startswith(old_title[:min_prefix]):
            return old_data
    
    # 方法2：包含相同关键词（备用）
    # 提取关键词（简单方法：按空格/标点分割，取长度>3的词）
    import re
    new_keywords = set(re.findall(r'[\w\u4e00-\u9fff]{3,}', new_title))
    for old_title, old_data in inheritance_map.items():
        old_keywords = set(re.findall(r'[\w\u4e00-\u9fff]{3,}', old_title))
        # 如果有2个以上共同关键词，认为相关
        if len(new_keywords & old_keywords) >= 2:
            return old_data
    
    return None

def _select_final_five(candidates, target_count=5, similarity_threshold=0.45):
    """
    【2026-11-10 P0 新增】从累积成功池中选出最终 5 条。

    累积池里的条目来自多轮抽签，因此需要做两件在单轮场景下由
    select_news_evenly / deduplicate_news 负责的事：

      1. 跨轮次标题去重：两轮可能抽到同一事件的相似标题（相似度 > 0.45）。
         校验器要求「标题两两相似度 < 0.45」，跨轮次不检查会直接校验失败。
      2. 事业部多样性：优先每条来自不同事业部，保持早报「9 大事业部轮播」的观感。

    策略：先按事业部轮转取（同 BU 内取相似度最低的），不足 5 条再放宽 BU 限制补齐，
    最后做一次全局两两相似度校验，确保任何一对都 < threshold。
    """
    import difflib

    if not candidates:
        return []

    def sim(a, b):
        return difflib.SequenceMatcher(None, a, b).ratio()

    # 1) 事业部分组，保持累积顺序
    by_bu = {}
    for it in candidates:
        by_bu.setdefault(it.get('bu', ''), []).append(it)

    picked = []

    def try_pick(item):
        """若与已选标题不相似则加入"""
        for p in picked:
            if sim(item['title'], p['title']) > similarity_threshold:
                return False
        picked.append(item)
        return True

    # 2) 第一轮：每事业部取 1 条（BU 多样性优先）
    for bu in list(by_bu.keys()):
        if len(picked) >= target_count:
            break
        for item in by_bu[bu]:
            if try_pick(item):
                break

    # 3) 第二轮：不足 5 条则放宽 BU 限制补齐
    if len(picked) < target_count:
        for item in candidates:
            if len(picked) >= target_count:
                break
            if item not in picked:
                try_pick(item)

    return picked[:target_count]


def deduplicate_news(selected_items, all_items, target_count=5, similarity_threshold=0.45):
    """
    对已选择的新闻去重（基于标题相似度）。
    不同事业部可能选出同一事件的新闻，需要去重。

    算法（迭代收敛，防止补充候选后再次引入相似项）：
    1. 用 difflib.SequenceMatcher 计算标题相似度
    2. 相似度 > threshold 的配对，保留第一条，移除后续重复项
    3. 从 all_items 中补充新项（排除已选标题 + 已移除标题）
    4. 重复 2~3 直到「无超阈值配对」或「候选耗尽」，确保最终集合任意两两相似度 <= threshold
    """
    if not selected_items or len(selected_items) <= 1:
        return selected_items

    import difflib

    def find_over_pairs(items):
        """返回需移除的 index 集合（每个超阈值配对中靠后者）"""
        to_remove = set()
        for i in range(len(items)):
            if i in to_remove:
                continue
            for j in range(i + 1, len(items)):
                if j in to_remove:
                    continue
                ratio = difflib.SequenceMatcher(None, items[i]['title'], items[j]['title']).ratio()
                if ratio > similarity_threshold:
                    print(f"    [去重] 发现相似新闻（相似度{ratio:.2f}）：")
                    print(f"          保留: [{items[i]['bu']}] {items[i]['title'][:35]}...")
                    print(f"          移除: [{items[j]['bu']}] {items[j]['title'][:35]}...")
                    to_remove.add(j)
        return to_remove

    def has_over_pairs(items):
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                if difflib.SequenceMatcher(None, items[i]['title'], items[j]['title']).ratio() > similarity_threshold:
                    return True
        return False

    selected_titles = {it['title'] for it in selected_items}
    candidates = [it for it in all_items if it['title'] not in selected_titles]
    random.shuffle(candidates)

    result = list(selected_items)
    removed_count = 0
    added_count = 0
    safety = 0
    while safety < 50:
        safety += 1
        to_remove = find_over_pairs(result)
        if to_remove:
            removed_count += len(to_remove)
            result = [result[i] for i in range(len(result)) if i not in to_remove]
        # 补齐到 target_count（优先选用不同事业部，保证BU多样性）
        while len(result) < target_count and candidates:
            existing_bus = {r.get('bu') for r in result}
            preferred = [c for c in candidates if c.get('bu') not in existing_bus]
            pick_from = preferred if preferred else candidates
            if not pick_from:
                break
            chosen = pick_from[0]
            candidates.remove(chosen)
            result.append(chosen)
            added_count += 1
        # 收敛判定：无超阈值配对 或 候选已耗尽
        if not has_over_pairs(result) or not candidates:
            # 候选耗尽但仍有超阈值配对且数量超标时，再移除多余项
            if not candidates and has_over_pairs(result) and len(result) > target_count:
                result = [r for i, r in enumerate(result) if i not in find_over_pairs(result)]
                continue
            break

    print(f"[去重] 移除了 {removed_count} 条重复新闻，补充了 {added_count} 条新新闻，最终保留 {len(result)} 条")
    return result


def _try_topn_candidates(title, used_urls=None):
    """
    【2026-11-24 P0 新增】EastMoney Top-N 候选回退。

    背景：Tavily 配额长期耗尽(432) ⇒ EastMoney 成为唯一稳定产出真实财经直链的通道。
      但原实现只认 Top1，且搜索期粗排含 0.25 硬阈值，一刀切会误杀真源。
      实测（11-24 探针）：
        - 「昆仑新材港股聆讯…」rel=0.24 被 0.25 阈值差 0.01 砍掉，
          但页面级四重校验 _verify_final_url 判定通过（真源）。
        - 「宜源新能源…1万吨磷酸铁锂」Top1 是「奕境新能源…宁德时代磷酸铁锂电池」（错源），
          Top3「磷酸铁锂高端需求攀升」才是真源且校验通过。

    职责划分：搜索期粗排只负责【排序】，最终采用与否一律由权威的
      _verify_final_url（可达性 + 非404 + 新鲜度≤7天 + 页面自述标题 Dice≥0.30）裁决。
    本函数按粗排顺序遍历候选，每条都过同一套四重校验，命中即返回。
    返回 (url, source)；无候选可用时返回 (None, None)。
    """
    if used_urls is None:
        used_urls = set()
    for cand in _EM_CANDIDATE_CACHE.get(title, []):
        c_url = cand.get('url', '')
        if not c_url or c_url in used_urls:
            continue
        if is_old_url(c_url, max_days=7):
            continue
        print(f"    [TopN回退] 尝试候选(rel={cand.get('rel', 0):.2f}): {c_url[:70]}...")
        if _verify_final_url(c_url, title, max_days=7, sim_threshold=0.30):
            print(f"    [TopN回退] ✅ 候选通过四重校验，采用: {c_url[:70]}")
            return c_url, 'eastmoney.com'
        print(f"    [TopN回退] ❌ 候选未通过，继续下一个")
    return None, None


def enrich_news_with_urls(selected_items, inheritance_map=None, used_urls=None):
    """
    为每条新闻搜索URL，返回带url、url_source、image_url字段的新列表
    如果搜索失败，尝试从继承映射（inheritance_map）中继承相似标题的URL
    inheritance_map: dict, key=旧标题, value={url, url_source, image_url}

    【2026-09-09】新增：传递 BU 名称给搜索函数，用于 BU 感知的多站点路由
    【2026-09-15 P2-2】新增：URL 去重（防止 5 条新闻共用同一 URL）
        - 维护 used_urls 集合，本轮已分配的 URL 不再分配给后续新闻
        - 若 search_news_url 返回的 URL 已被占用，丢弃并尝试继承路径
    【2026-11-10 P0 修复】新增 used_urls 入参：
        原实现中 used_urls 是函数内局部变量，重抽多轮之间互不可见
        ⇒ 同一篇文章链接可能被不同轮次的不同新闻重复占用。
        传入外部共享集合即可实现跨轮次 URL 去重。
    """
    enriched = []
    # 【P2-2】本轮已分配的 URL，去重（可由调用方传入共享集合实现跨轮次去重）
    if used_urls is None:
        used_urls = set()
    for item in selected_items:
        title = item['title']
        bu_name = item.get('bu', '')
        print(f"  [搜索URL] [{bu_name}] {title[:40]}...")
        url, source, image_url = search_news_url(title, bu_name=bu_name)

        # P0-1 (2026-09-07): URL 信任度校验，不通过则置 None（让继承逻辑兜底）
        # 【2026-09-09 优化】白名单站点站内搜索 URL 是构造的，已在 TRUSTED_DOMAINS 中，信任
        # 【2026-09-10 P1-A】is_trusted_url 已内置 _is_article_url 强校验，搜索聚合页会被拒
        if url and not is_trusted_url(url, title):
            print(f"    [Gate] URL未通过信任校验，丢弃: {source} - {url[:60]}...")
            url = None
            source = None

        # 【2026-09-15 P2-1】日期过滤：所有路径的 URL 都过 7 天旧闻检查（防 WebFetch/TrustedSites 绕过）
        if url and is_old_url(url, max_days=7):
            print(f"    [日期过滤] URL是7天前旧闻，丢弃: {source} - {url[:60]}...")
            url = None
            source = None

        # 【2026-09-15 P2-2】URL 去重：本轮已分配过的 URL 不再使用
        if url and url in used_urls:
            print(f"    [URL去重] URL已被其他新闻占用，丢弃: {source} - {url[:60]}...")
            url = None
            source = None

        # 如果搜索失败，尝试继承旧URL（模糊匹配）
        if not url:
            matched = fuzzy_match_title(title, inheritance_map)
            if matched:
                url = matched['url']
                source = matched['url_source']
                image_url = matched.get('image_url')  # 继承时也继承image_url
                # 【2026-09-10 P1-A】继承的 URL 也必须过文章直链校验
                # 防止 09-07/09-10 的 oilchem/mysteel 站内搜旧 URL 被历史包袱带回来
                if url and not _is_article_url(url):
                    print(f"    [继承Gate] 继承的URL非文章直链，丢弃: {source} - {url[:60]}...")
                    url = None
                    source = None
                # 【P2-1】继承的 URL 也过日期过滤
                elif url and is_old_url(url, max_days=7):
                    print(f"    [日期过滤] 继承的URL是旧闻，丢弃: {source} - {url[:60]}...")
                    url = None
                    source = None
                # 【P2-2】继承的 URL 也走去重
                elif url and url in used_urls:
                    print(f"    [URL去重] 继承的URL已被其他新闻占用，丢弃: {source} - {url[:60]}...")
                    url = None
                    source = None
                else:
                    print(f"    [继承] 模糊匹配，使用旧数据的URL: {source} - {url[:60]}...")

        # 【2026-11-24 P0 新增】搜索期粗排即被拒（EastMoney Top1 rel<0.25）时的 Top-N 回退入口
        if not url:
            _c_url, _c_src = _try_topn_candidates(title, used_urls)
            if _c_url:
                url = _c_url
                source = _c_src

        # 【2026-11-06 P0→P1 收口】最终 URL 统一四重校验（任何来源写入前必须通过）
        # P0 只验「可达性(HTTP能打开)」→ 仍可能放行"能打开但内容不相干/旧闻"页
        #    （内容相关性此前只在 Tavily 主源内部做，兜底源/继承来源无校验。
        #     实测：Tavily 故障落到 Bing/EastMoney/WebFetch/TrustedSites 时，
        #     可能写入"点开能开但完全无关"的链接，与 cls.cn 搜索页同病。）
        # P1 升级为四重：可达性 + 非404软页 + 最新性(发布时间≤7天) + 内容相关性
        #    （页面自述标题 vs 早报标题 Dice≥0.30）。任何一项确证失败即丢弃，
        #    杜绝"过渡页/404/旧闻/完全不相干"任何一类错误的 URL 进入 JSON。
        #
        # 【2026-11-24 P0 新增】Top-N 回退：Top1 被收口校验否决时，
        #   按 EastMoney 粗排顺序回退到候选 #2..#N，每条都过同一套四重校验。
        #   理由：EastMoney 的搜索期粗排（含 0.25 硬阈值）远不如页面级校验权威，
        #   实测 rel=0.24 的真匹配会被粗排误杀而页面级校验判定通过。
        #   ⇒ 粗排只负责排序，采用与否一律由 _verify_final_url 裁决。
        if url:
            if not _verify_final_url(url, title, max_days=7, sim_threshold=0.30):
                print(f"    [收口校验] 最终URL未通过四重校验，丢弃: {source} - {url[:70]}...")
                url = None
                source = None
                # ---- Top-N 回退（EastMoney 候选） ----
                _c_url, _c_src = _try_topn_candidates(title, used_urls)
                if _c_url:
                    url = _c_url
                    source = _c_src

        # 【P2-2】记录本轮已用的 URL（去重用）
        if url:
            used_urls.add(url)

        new_item = dict(item)  # 复制原item
        new_item['url'] = url
        new_item['url_source'] = source
        new_item['image_url'] = image_url  # 添加image_url字段
        enriched.append(new_item)
    return enriched

def is_low_quality_image(url):
    """
    检测图片URL是否是低质量的截图/图表
    返回True表示是低质量图片，应该被过滤
    """
    if not url:
        return True
    
    url_lower = url.lower()
    
    # 1. 已知的截图/图表域名（扩展版）
    # 注意：这些域名会被直接过滤，不检查safe_domains
    screenshot_domains = [
        'cv.ce.cn',           # 中国经济网汽车频道，经常返回数据图表
        'img.ce.cn',          # 中国经济网图片
        'eastmoney.com',      # 东方财富，财经门户截图
        'sina.com.cn',       # 新浪财经，截图为主
        'securities.eastmoney.com',  # 东方财富证券APP
        'mobappconfig.securities.eastmoney.com',  # 东方财富APP配置图
        'sinakd',           # 新浪山东分站
        'mmbiz.qpic.cn',     # 腾讯民报公众号
    ]
    for domain in screenshot_domains:
        if domain in url_lower:
            return True
    
    # 1.5 允许来自这些高质量图床/媒体网站的图片（不过滤）
    safe_image_domains = [
        'cctvpic.com',            # 央视图片
        'chinadaily.com.cn',     # 中国日报
        'people.com.cn',         # 人民网
        'xinhua.net',            # 新华网
        'img3.chinadaily.com.cn', # 中国日报图片
        'imgqn.smm.cn',         # 上海有色
        'static.mianbaoban',    # 面包板
        'cankao.com',           # 参考消息
        'ouralpha.app',         # 行业网站
        'catl.com',           # 宁德时代
        'in-en.com',          # 国际能源网
        'sinolub.com',        # 中国润滑油网
        'aliyuncs.com',      # 阿里云OSS
        'faiusr.com',        # 懒人图客
    ]
    for domain in safe_image_domains:
        if domain in url_lower:
            return False  # 允许
    
    # 2. URL路径包含截图特征命名（如 W020260610532405801766.png）
    # 这种命名通常是网页截图或数据图表
    if re.search(r'W\d{12,}\.(png|jpg|jpeg)', url, re.IGNORECASE):
        return True
    
    # 3. URL包含新闻子路径 + png格式（通常是新闻网页截图）
    # 但允许来自大型媒体网站的图片
    if '/news/' in url_lower and url_lower.endswith('.png'):
        # 允许来自这些大型媒体网站的图片
        safe_domains = [
            'cctvpic.com',            # 央视
            'chinadaily.com.cn',     # 中国日报
            'people.com.cn',         # 人民网
            'xinhua.net',            # 新华网
            'img3.chinadaily.com.cn', # 中国日报图片
            'imgqn.smm.cn',         # 上海有色
            'static.mianbaoban',    # 面包板
            'cankao.com',           # 参考消息
            'news.cn',               # 新华网
            'ouralpha.app',         # 行业网站
        ]
        is_safe = any(cdn in url_lower for cdn in safe_domains)
        if not is_safe:
            return True
    
    # 3.1 腾讯民报公众号图片（mmbiz.qpic.cn）- 公众号文章截图，质量差
    if 'mmbiz.qpic.cn' in url_lower:
        return True
    
    # 4. 上传图片的时间戳命名（如 1780909599170804.jpg）
    if re.search(r'/\d{14,}\.(jpg|jpeg|png)', url, re.IGNORECASE):
        return True
    
    # 5. 路径包含 sinakd（新浪山东分站）- 通常是截图
    if 'sinakd' in url_lower:
        return True
    
    # 6. 剪贴板截图（clipboard-*）或本地clipboard-images目录的图片
    if 'clipboard' in url_lower:
        return True
    
    # 7. 包含日期时间戳格式的图片（如 2026-06-16T10-05）
    if re.search(r'\d{4}-\d{2}-\d{2}T\d{2}-\d{2}', url, re.IGNORECASE):
        return True
    
    return False

# 已知公司/品牌名列表（用于从标题中精确提取新闻主体）
KNOWN_COMPANIES = [
    # 锂电池产业链
    '宁德时代', '比亚迪', '亿纬锂能', '国轩高科', '中创新航',
    '欣旺达', '蜂巢能源', '瑞浦兰钧', '远景动力', 'LG新能源',
    '松下电池', '三星SDI', 'SK on', '特斯拉', '蔚来', '小鹏', '理想',
    '吉利', '长城汽车', '长安汽车', '广汽埃安', '赛力斯', '零跑',
    # 上游资源
    '天齐锂业', '赣锋锂业', '盛新锂能', '雅化集团', '融捷股份',
    '藏格矿业', '盐湖股份', '西藏矿业', '西藏城投', '中矿资源',
    '格林美', '华友钴业', '寒锐钴业', '洛阳钼业',
    # 正极材料
    '德方纳米', '湖南裕能', '万润新能', '龙蟠科技', '常州锂源', '长远锂科',
    '容百科技', '当升科技', '杉杉股份', '厦钨新能', '振华新材',
    # 电解液
    '天赐材料', '新宙邦', '多氟多', '石大胜华', '法恩莱特',
    # 隔膜/铜箔
    '恩捷股份', '星源材质', '诺德股份', '嘉元科技',
    # 其他化工
    '蓝黛科技', '阳光氢能', '华电', '国家发改委', '发改委',
    '工信部', '中煤', '山东黄金', '紫金矿业',
]

# 产品/场景关键词（用于补充搜索词）
PRODUCT_KEYWORDS = {
    '锂电池': ['lithium battery', 'battery factory'],
    '磷酸铁锂': ['LFP battery', 'lithium iron phosphate'],
    '碳酸锂': ['lithium carbonate', 'lithium mining'],
    '电解液': ['electrolyte', 'chemical plant'],
    '氢能': ['hydrogen energy', 'green hydrogen'],
    '尿素': ['urea fertilizer', 'agriculture'],
    '润滑油': ['lubricant oil', 'industrial oil'],
    '回收': ['battery recycling', 'EV recycling'],
    '新能源汽车': ['electric vehicle', 'EV car'],
    '储能': ['energy storage', 'battery storage'],
    '光伏': ['solar panel', 'solar energy'],
    '风电': ['wind turbine', 'wind power'],
}


def extract_image_keywords(title, bu_name):
    """
    从新闻标题中提取用于图片搜索的核心关键词

    策略（2026-06-18 优化）：
    1. 优先匹配已知公司/品牌名（最精准）
    2. 提取产品/行业关键词
    3. 去掉行情修饰词、数字、百分比
    4. 如果提取到公司名 + 产品，组合为 "公司 产品" 英文搜索词
    5. 回退到 BU 行业关键词

    返回：Unsplash 可用的英文搜索关键词
    """
    # 步骤1：检查是否包含已知公司名（最高优先级）
    found_company = None
    for company in KNOWN_COMPANIES:
        if company in title:
            found_company = company
            break

    # 步骤2：检查是否包含已知产品/场景关键词
    found_product = None
    for product, eng_terms in PRODUCT_KEYWORDS.items():
        if product in title:
            found_product = eng_terms[0]  # 取英文术语作为搜索词
            break

    # 步骤3：如果有公司名，优先用公司名搜索
    if found_company:
        # 公司名 + 产品（如果有的话）
        if found_product:
            return f"{found_company} {found_product}"
        # 纯公司名 → 用公司名本身（Unsplash 支持中文搜索）
        return found_company

    # 步骤4：没有公司名，尝试从标题提取通用关键词
    # 行情修饰词（需要移除）
    market_words = [
        r'\d+[\.\d]*%', r'涨\d+', r'跌\d+', r'重挫\d+', r'暴跌\d+', r'飙升\d+',
        r'上涨\d+', r'下跌\d+', r'涨停', r'跌停', r'首板', r'腰斩',
        r'\d+元/吨', r'\d+美元', r'\d+万元', r'\d+亿吨',
        r'周涨', r'周跌', r'日涨', r'日跌', r'同比', r'环比',
        r'创.*新高', r'创.*新低', r'突破', r'回落', r'反弹',
        r'第\d+个', r'TOP\d+', r'前\d+', r'\d+强',
        r'年内', r'季度', r'月份', r'年度',
    ]

    keywords = title
    for pattern in market_words:
        keywords = re.sub(pattern, '', keywords)

    # 只保留中英文和空格
    keywords = re.sub(r'[^\u4e00-\u9fa5a-zA-Z\s]', ' ', keywords)
    keywords = re.sub(r'\s+', ' ', keywords).strip()

    # 如果提取的关键词太短或太长，回退到BU关键词
    if len(keywords) < 3 or len(keywords) > 50:
        return BU_KEYWORDS.get(bu_name, "industry")

    # 取前两个有意义的词
    parts = keywords.split()
    if len(parts) >= 2:
        return ' '.join(parts[:2])
    elif len(parts) == 1:
        bu_kw = BU_KEYWORDS.get(bu_name, "industry")
        return f"{parts[0]} {bu_kw}"
    else:
        return BU_KEYWORDS.get(bu_name, "industry")


def fetch_unsplash_image(title, bu_name=""):
    """
    使用Unsplash API搜索与标题相关的图片
    返回图片URL，如���失败返回None
    
    优化策略：
    1. 从标题提取核心关键词（去掉行情词）
    2. 如果提取失败，回退到BU行业关键词
    3. 用更精准的关键词搜索图片
    """
    if not UNSPLASH_ACCESS_KEY:
        return None
    
    try:
        # 提取关键词（使用优化后的函数）
        keywords = extract_image_keywords(title, bu_name)
        
        # 调用Unsplash API
        query = urllib.parse.quote_plus(keywords)
        api_url = f"{UNSPLASH_API_URL}?query={query}&per_page=5&client_id={UNSPLASH_ACCESS_KEY}"
        
        req = urllib.request.Request(
            api_url,
            headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
        )
        
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode('utf-8'))
        
        results = data.get('results', [])
        if results:
            # 返回第一张图片的regular尺寸URL
            image_url = results[0].get('urls', {}).get('regular', '')
            if image_url:
                print(f"    [Unsplash] 找到图片: {image_url[:60]}...")
                return image_url
        
        # 如果第一轮没找到，尝试用BU关键词（兜底）
        if bu_name and keywords != BU_KEYWORDS.get(bu_name, ""):
            bu_kw = BU_KEYWORDS.get(bu_name, "industry")
            query = urllib.parse.quote_plus(bu_kw)
            api_url = f"{UNSPLASH_API_URL}?query={query}&per_page=5&client_id={UNSPLASH_ACCESS_KEY}"
            
            req = urllib.request.Request(
                api_url,
                headers={
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
            )
            
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode('utf-8'))
            
            results = data.get('results', [])
            if results:
                image_url = results[0].get('urls', {}).get('regular', '')
                if image_url:
                    print(f"    [Unsplash] 回退BU关键词找到图片: {image_url[:60]}...")
                    return image_url
        
        print(f"    [Unsplash] 未找到图片: {title[:30]}...")
        return None
        
    except Exception as e:
        print(f"    [Unsplash] API调用失败: {e}")
        return None

def enrich_news_with_images(selected_items):
    """
    为每条新闻绑定image_url（高质量配图）

    ⚠️ 图片策略（2026-06-18 更新）：
    - 完全禁用 Tavily 返回的新闻嵌入图片（截图/图表/活动现场照）
    - 全部使用 Unsplash 高质量图库图片
    - 关键词从新闻标题中提取核心实体（公司名、产品名、行业场景）
    - 如果 Unsplash 也失败，设置为 None（前端会 fallback 到默认图）

    🔒 保护逻辑（2026-06-22 修复）：
    - 如果 item 已有有效 image_url（来自 inheritance_map 或上次运行），
      直接保留，绝不覆盖为 None
    - 只有 image_url 为 null/空 的新闻才尝试获取新图片
    - 获取失败时也保留原 image_url（不强制设为 None）
    """
    enriched = []
    for item in selected_items:
        new_item = dict(item)
        existing_image = new_item.get('image_url')

        # 🔒 保护：已有有效配图，直接保留
        if existing_image and str(existing_image).strip():
            print(f"    [图片] 保留已有配图: [{new_item.get('bu','')}] {new_item['title'][:30]}...")
            enriched.append(new_item)
            continue

        # 无配图，尝试获取
        unsplash_url = fetch_unsplash_image(new_item['title'], new_item.get('bu', ''))
        if unsplash_url:
            new_item['image_url'] = unsplash_url
            print(f"    [图片] Unsplash高质量: {unsplash_url[:60]}...")
        # 🔒 获取失败时保留原 image_url（已是 None，不用再设）
        enriched.append(new_item)
    return enriched

def main():
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 开始生成热点新闻数据...")

    # 【2026-10-13 P1 #3 修复】清理 >2 天的 debug_bing_*.html
    # 这些文件只在 Bing 搜索"未找到结果"时落地，不进入 git 跟踪但占磁盘
    # 保留当天的，便于本次运行诊断；超过 2 天的一律清掉
    try:
        import glob as _glob
        _now_ts = datetime.now().timestamp()
        _2days = 2 * 24 * 3600
        _cleaned = 0
        for _f in _glob.glob('D:/trae/AI Daily report/debug_bing_*.html'):
            if (_now_ts - os.path.getmtime(_f)) > _2days:
                os.remove(_f)
                _cleaned += 1
        if _cleaned:
            print(f"[清理] 移除 {_cleaned} 个 >2 天的 debug_bing_*.html")
    except Exception as _e:
        print(f"[警告] debug_bing 清理失败（不影响主流程）：{_e}")

    # 【2026-10-13 P1 #4 修复】清理 >7 天的 hot-news 备份
    # 仅清理本任务创建的备份（模式：_bak_*_pre_run_hot_news_data* 或 _bak_*_pre_run/），
    # 不动其他功能备份（白名单、inline 修复等，那些有独立业务含义）
    try:
        import glob as _glob, shutil as _shutil
        _now_ts = datetime.now().timestamp()
        _7days = 7 * 24 * 3600
        _cleaned_count = 0
        # 扁平文件
        for _f in _glob.glob('D:/trae/AI Daily report/_bak_*_pre_run_hot_news_data*.json'):
            if (_now_ts - os.path.getmtime(_f)) > _7days:
                os.remove(_f)
                _cleaned_count += 1
        # 目录格式
        for _d in _glob.glob('D:/trae/AI Daily report/_bak_*_pre_run/'):
            if os.path.isdir(_d) and (_now_ts - os.path.getmtime(_d)) > _7days:
                _shutil.rmtree(_d)
                _cleaned_count += 1
        if _cleaned_count:
            print(f"[清理] 移除 {_cleaned_count} 个 >7 天的 hot-news 备份")
    except Exception as _e:
        print(f"[警告] hot-news 备份清理失败（不影响主流程）：{_e}")


    # 【关键】立即保存旧数据的URL映射（防止后续被覆盖）
    # 必须在脚本刚开始运行时就保存，不能等到enrich_news_with_urls内部再读文件
    inheritance_map = load_existing_news_for_url_inheritance()
    print(f"[信息] 已保存旧数据URL映射（{len(inheritance_map)}条），防止后续被覆盖")
    print(f"[信息] 已保存旧数据URL映射（{len(inheritance_map)}条），防止后续被覆盖")

    # 【防重复生成】如果今日已生成热点新闻，则跳过重新抽签，直接返回已有数据
    today_str = date.today().isoformat()
    existing_file = 'hot_news_data.json'
    if os.path.exists(existing_file):
        try:
            with open(existing_file, 'r', encoding='utf-8') as f:
                existing_data = json.load(f)
            existing_date = existing_data.get('generated_at', '')[:10]
            if existing_date == today_str:
                print(f"[跳过] 今日已生成热点新闻（{existing_date}），直接返回已有数据")
                print(f"  如需强制重新生成，请删除 {existing_file} 后重新运行")
                print("  当前新闻：")
                for i, n in enumerate(existing_data.get('news', [])):
                    print(f"    {i+1}. [{n['bu']}] {n['title'][:35]}...")
                existing_data['generated_at'] = datetime.now().isoformat()
                with open(existing_file, 'w', encoding='utf-8') as f:
                    json.dump(existing_data, f, ensure_ascii=False, indent=2)
                print("[完成] 时间戳已更新，新闻内容保持不变")
                return True
        except Exception as e:
            print(f"[警告] 检查现有数据失败：{e}，将继续重新生成")

    # 动态获取所有事业部列表
    bu_list = list(BU_PREFIX_MAP.keys())
    
    # 检查事业部数据是否已更新
    all_updated = True
    updated_count = 0
    found_count = 0
    
    for bu_name in bu_list:
        file_path = find_bu_file(bu_name)
        if file_path:
            found_count += 1
            bu_data = load_bu_data(file_path)
            if bu_data:
                is_updated, report_time = check_bu_updated(bu_data)
                if is_updated:
                    updated_count += 1
                    print(f"  [{bu_name}] 已更新 (报告时间: {report_time})")
                else:
                    all_updated = False
                    print(f"  [{bu_name}] 未更新 (报告时间: {report_time})")
            else:
                all_updated = False
                print(f"  [{bu_name}] 无法加载")
        else:
            all_updated = False
            print(f"  [{bu_name}] 文件不存在")
    
    print(f"[信息] 找到 {found_count}/{len(bu_list)} 个事业部文件")
    
    # 容错逻辑：如果更新的事业部少于7个，沿用昨天的数据
    # 注意：三金锂电、铂源催化可能没有数据，所以阈值是7而不是9
    MIN_UPDATED_THRESHOLD = 7
    if updated_count < MIN_UPDATED_THRESHOLD:
        print(f"[信息] 更新的事业部太少（{updated_count}/{MIN_UPDATED_THRESHOLD}），沿用昨天的热点新闻数据")
        existing_data = load_existing_data()
        if existing_data:
            print(f"[信息] 已加载昨天的数据 (生成时间: {existing_data.get('generated_at', '未知')})")
            print(f"[信息] 不会覆盖 hot_news_data.json")
            return True  # 成功（但不生成新数据）
        else:
            print(f"[警告] 找不到昨天的数据，将继续尝试生成新数据")
    
    # 读取所有事业部数据
    all_items = []
    for bu_name in bu_list:
        file_path = find_bu_file(bu_name)
        if file_path:
            bu_data = load_bu_data(file_path)
            if bu_data:
                items = extract_news_items(bu_data)
                print(f"  [{bu_name}] 提取到 {len(items)} 条今日关注新闻")
                all_items.extend(items)
    
    print(f"总计提取到 {len(all_items)} 条今日关注新闻")
    
    # 过滤掉T-3以外的旧闻（报告日期早于T-3的不要）
    today = date.today()
    t_minus_3 = today - timedelta(days=3)
    
    filtered_items = []
    old_count = 0
    for item in all_items:
        item_date_str = item.get("date", "")
        try:
            item_date = datetime.strptime(item_date_str, "%Y-%m-%d").date()
            if item_date >= t_minus_3:
                filtered_items.append(item)
            else:
                old_count += 1
                print(f"  [过滤] 旧闻(T-3以外): [{item['date']}] {item['title'][:40]}...")
        except Exception as e:
            # 如果日期解析失败，保留该条目
            filtered_items.append(item)
    
    if filtered_items:
        all_items = filtered_items
        print(f"过滤后剩余 {len(all_items)} 条（过滤掉 {old_count} 条T-3以外的旧闻）")
    else:
        print(f"[警告] 过滤后没有剩余新闻（过滤掉 {old_count} 条），将使用未过滤数据")
    
    # 【加固】去重补充候选池排除纯行情类新闻，防止补充时重新引入价格行情
    non_market_items = [it for it in all_items if not is_market_price_news(it.get('title', ''))]
    print(f"[信息] 候选池 {len(all_items)} 条，排除行情类后 {len(non_market_items)} 条用于去重补充")

    # 均匀抽取5条（重试机制：优先选能继承URL的新闻）
    # 【2026-09-15 方案 A+B】抽签 → 搜 URL → 若 URL 数 < P0_THRESHOLD 则从候选池移除已选 → 重抽
    # 最多重抽 P0_MAX_REDRAW_ATTEMPTS 次，最大化命中概率
    selected_items = []
    enriched_items = []
    inherit_count = 0
    remaining_pool = list(non_market_items)  # 候选池（重抽时移除已选标题）
    last_attempt_trusted = 0  # 最后一次尝试的 URL 可信数

    # 【2026-11-10 P0 修复】累积式重抽（原「整批丢弃式」重抽是本次失败主因）
    #
    # 原逻辑缺陷（两条，叠加导致 5 次重抽只拿到 3/5）：
    #   a) 每次未达标时，把【本轮全部 5 条】从候选池剔除 —— 包括那些已经成功
    #      拿到可信 URL 的条目。真正能命中直链的标题反而被优先消耗掉，
    #      而它们成功的 URL 也随整批结果一起被丢弃（下一轮从头重选）。
    #      实测：今日候选池 19 个唯一标题中 11 个可解析出合格直链，
    #      但整批丢弃让好标题与好结果一起被浪费，5 轮后池子耗尽只剩 3/5。
    #   b) URL 可信数只在「本轮 5 条」内统计，跨轮的累计成果完全不参与判定。
    #
    # 修复后：成功条目跨轮累积保留，只把失败条目移出候选池；
    #         每轮只对「缺口」补采，最终按累积量判定是否达标。
    accumulated = {}       # title -> 已带可信 URL 的 enriched 条目（跨轮累积）
    accumulated_order = []  # 保持首次出现顺序
    failed_titles = set()   # 已确认拿不到 URL 的标题，不再重复消耗 Tavily 配额
    shared_used_urls = set()  # 跨轮次 URL 去重

    for attempt in range(1, P0_MAX_REDRAW_ATTEMPTS + 1):
        # 本轮还需要多少条才够 P0_THRESHOLD
        need = P0_THRESHOLD - len(accumulated)
        if need <= 0:
            print(f"\n[抽签+URL] 已累积 {len(accumulated)} 条可信 URL，无需继续")
            break
        print(f"\n[抽签+URL] 第 {attempt}/{P0_MAX_REDRAW_ATTEMPTS} 次...（还缺 {need} 条）")
        # 只从「未失败过」的候选中抽，且本轮只抽缺口数量
        avail_pool = [it for it in remaining_pool
                      if it['title'] not in failed_titles
                      and it['title'] not in accumulated]
        if not avail_pool:
            print("  [抽签] 候选池已耗尽（可用标题全部用完）")
            break
        selected = select_news_evenly(avail_pool, target_count=need)
        # 【去重】防止不同事业部选中同一事件的新闻
        selected = deduplicate_news(selected, avail_pool, target_count=need)
        if not selected:
            print(f"  [抽签] 候选池耗尽，无法继续抽签")
            break

        # 检查选中的新闻是否能继承URL（模糊匹配）
        import re
        local_inherit = 0
        for item in selected:
            title = item['title']
            for old_title in inheritance_map:
                # 前缀匹配
                if title.startswith(old_title[:15]) or old_title.startswith(title[:15]):
                    local_inherit += 1
                    break
                # 关键词匹配
                new_kw = set(re.findall(r'[\w\u4e00-\u9fff]{3,}', title))
                old_kw = set(re.findall(r'[\w\u4e00-\u9fff]{3,}', old_title))
                if len(new_kw & old_kw) >= 2:
                    local_inherit += 1
                    break

        # 为这次抽签搜索 URL
        print(f"  [URL搜索] 本次 {len(selected)} 条...")
        attempt_enriched = enrich_news_with_urls(selected, inheritance_map,
                                                  used_urls=shared_used_urls)
        attempt_trusted = sum(1 for it in attempt_enriched if it.get('url'))
        last_attempt_trusted = attempt_trusted

        # 【2026-11-10 P0 修复】成功条目跨轮累积保留；失败条目才移出候选池
        # 【2026-11-24 P0 修复】累积计数必须与 _select_final_five 的跨轮去重口径一致：
        #   不同 BU 的标题可能描述同一事件（如「商务部等9部门发文…」vs「商务部等九部门发文…」，
        #   相似度约 0.98）。这类条目在 _select_final_five 中会被相似度阈值丢弃，
        #   但此前却被当作两条独立成果计入 accumulated，导致「✅ 达标 5/5」虚高、
        #   最终择优后只剩 4 条，被 Gate 以「仅 4/5 条带 URL」拦下（保留上一版数据）。
        #   ⇒ 累积时即做相似度守卫：与已累积条目近似者视为重复事件，不计数、不再消耗配额。
        import difflib as _dl
        for it in attempt_enriched:
            if it.get('url'):
                if it['title'] not in accumulated:
                    dup_of = None
                    for exist_title in accumulated:
                        if _dl.SequenceMatcher(None, it['title'], exist_title).ratio() > 0.45:
                            dup_of = exist_title
                            break
                    if dup_of:
                        print(f"    [跨轮去重] 与已累积条目重复(相似度>0.45)，不计数: "
                              f"{it['title'][:30]}... ≈ {dup_of[:30]}...")
                        failed_titles.add(it['title'])
                    else:
                        accumulated[it['title']] = it
                        accumulated_order.append(it['title'])
            else:
                failed_titles.add(it['title'])

        print(f"  [累积] 本轮 {attempt_trusted}/{len(selected)} 条可信 URL，"
              f"累计 {len(accumulated)}/{P0_THRESHOLD}")

        if len(accumulated) >= P0_THRESHOLD:
            print(f"  ✅ 第 {attempt} 次达标: 累计 {len(accumulated)} 条可信 URL ≥ {P0_THRESHOLD}")
            break

        # 只移除本轮【失败】的标题，成功的不再消耗配额；本轮已抽过的也不重复抽
        selected_titles = set(it['title'] for it in selected)
        remaining_pool = [it for it in remaining_pool
                          if it['title'] not in failed_titles
                          and it['title'] not in accumulated
                          and it['title'] not in selected_titles]

    # 【2026-11-10 P0 修复】用累积池作为最终结果（原来只保留最后一轮的结果）
    if accumulated:
        ordered = [accumulated[t] for t in accumulated_order]
        # 累积池可能超过 P0_THRESHOLD 条，按原顺序取前 P0_THRESHOLD 条
        selected_items = _select_final_five(ordered)
        enriched_items = selected_items
        print(f"\n[累积池] 最终采用 {len(enriched_items)} 条带可信 URL 的新闻"
              f"（{len(accumulated)} 条候选中择优）")
    else:
        print("[警告] 累积池为空（所有候选均未取得可信 URL）")

    if not selected_items:
        print("[错误] 没有找到任何今日关注新闻，使用默认数据")
        selected_items = [{
            "bu": "系统",
            "title": "暂无今日关注数据，请先生成早报"
        }]
        enriched_items = selected_items
    
    if not selected_items:
        print("[错误] 没有找到任何今日关注新闻，使用默认数据")
        selected_items = [{
            "bu": "系统",
            "title": "暂无今日关注数据，请先生成早报"
        }]
    
    print(f"随机抽取到 {len(selected_items)} 条新闻（{inherit_count}条能继承URL）：")
    for i, item in enumerate(selected_items, 1):
        print(f"  {i}. [{item['bu']}] {item['title']}")

    # 【2026-09-15 方案 A+B】URL 已在抽签循环中搜索过（enriched_items 已就位）
    # 为每条新闻绑定image_url（预绑定图片，避免前端每次加载都调用API）
    print(f"\n开始为新闻绑定图片URL...")
    enriched_items = enrich_news_with_images(enriched_items)

    # 生成输出数据
    output_data = {
        "generated_at": datetime.now().isoformat(),
        "date": date.today().isoformat(),
        "news": enriched_items
    }

    # 🔒 最终合并保护（2026-06-22 新增）
    # 将现有 JSON 中的 image_url 按标题回填到新数据中，
    # 防止因随机抽签变化导致已有配图丢失。
    try:
        if os.path.exists(OUTPUT_FILE):
            with open(OUTPUT_FILE, 'r', encoding='utf-8') as f:
                old_data = json.load(f)
            old_image_map = {}
            for old_item in old_data.get('news', []):
                title = old_item.get('title', '')
                image_url = old_item.get('image_url')
                if title and image_url:
                    old_image_map[title] = image_url

            merged_count = 0
            for item in output_data['news']:
                title = item.get('title', '')
                if not item.get('image_url') and title in old_image_map:
                    item['image_url'] = old_image_map[title]
                    merged_count += 1
                    print(f"    [合并] 保留已有配图: [{item.get('bu','')}] {title[:30]}...")

            if merged_count > 0:
                print(f"[信息] 最终合并保护：为 {merged_count} 条新闻保留了已有配图")
    except Exception as e:
        print(f"[警告] 最终合并保护失败（不影响主流程）: {e}")

    # P0-2 (2026-09-07): URL 质量门禁 — 5 条新闻可信 URL 数 < P0_THRESHOLD 时保留上一版（与运维铁律对齐）
    # 【2026-09-15 调整】阈值 0→1：5 条新闻中只要 ≥1 条 URL 可信就保留（前端"查看详情"按钮允许 4 个空）
    # 【2026-09-09 改进】Bing 抽取修复后仍可能有 URL 缺失，5 条新闻 url=null 时回滚（保持原逻辑）
    trusted_url_count = sum(1 for it in output_data['news'] if it.get('url'))
    if trusted_url_count < P0_THRESHOLD:
        print(f"\n[Gate] ⚠️ 仅 {trusted_url_count}/5 条新闻带 URL（阈值 P0_THRESHOLD={P0_THRESHOLD}），保留上一版 hot_news_data.json（不覆盖）")
        # 不写入新数据，文件保持原状
        return True

    # 写入文件
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, ensure_ascii=False, indent=2)

    print(f"\n[完成] {trusted_url_count}/5 条新闻带可信 URL，已写入 {OUTPUT_FILE}")

    # 【2026-10-13 P2 #7 改进】动 hot_news_data.json 必本地 commit（不 push）
    # 任务说明 2026-08-04 起已弃用 git push，但保持 git 历史连续便于回溯
    # 仅 add 自身文件，不混入其他 dirty 文件（避免被无关改动污染）
    # -m 必须放在 -- 之前（避免路径在 -m 后被静默忽略的坑）
    try:
        import subprocess as _sp
        today_compact = datetime.now().strftime('%Y-%m-%d')
        _msg = f"auto: 热点新闻 {today_compact}（{trusted_url_count}/5 URL）"
        _r1 = _sp.run(['git', 'add', OUTPUT_FILE], capture_output=True, text=True, timeout=10)
        if _r1.returncode != 0:
            print(f"[警告] git add 失败（不影响主流程）: {_r1.stderr.strip()}")
        else:
            _r2 = _sp.run(['git', 'commit', '-m', _msg, '--', OUTPUT_FILE],
                          capture_output=True, text=True, timeout=30)
            if _r2.returncode == 0:
                # 提取短 SHA
                _sha = _r2.stdout.strip().split()[0][:8] if _r2.stdout.strip() else '?'
                print(f"[Git] 本地 commit {_sha}（不 push）")
            else:
                # 非 0 退出（含 pre-commit 拦、nothing to commit 等）
                _err = (_r2.stderr or _r2.stdout).strip()[:200]
                print(f"[警告] git commit 失败（不影响主流程）: {_err}")
    except Exception as _e:
        print(f"[警告] git commit 异常（不影响主流程）: {_e}")

    return True

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
