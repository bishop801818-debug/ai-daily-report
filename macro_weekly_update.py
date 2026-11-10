#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
macro_weekly_update.py — 「宏观/行业要闻」每周两次自动管道（官方接口 + 定向检索 + DeepSeek 分析）

定位：中台首页右列卡片「本周宏观要闻」。针对用户几轮纠正定稿的方向：
  * 不要股票行情、不要热榜（实测财经快讯流偏个股/板块异动，已否决）
  * 不要月频旧数据（PMI/LPR 1 号发布 4 号就不该出现，从卡片移除）
  * 只要「本周(≤7天)真实新发生」的行业/政策事件 + 「今日实时」汇率作唯一参考

管道四步：
  1) 官方接口：sinajs 实时拉取人民币汇率（在岸/离岸），唯一"今日实时"常驻值
  2) 定向检索：Tavily 按锂电产业链多条关键词检索最近 N 天行业/政策事件
  3) DeepSeek 分析：对每条事件生成 影响/应对建议/PESTEL/紧急度/来源
  4) 落盘：按"距今天数≤窗口(7天)"过滤，写 _tmp_macro_news.js（供演示页）或正式 macro_data.js

用法：
  python macro_weekly_update.py                  # 检索+分析+dry-run 预览（不写盘）
  python macro_weekly_update.py --write          # 正式写 _tmp_macro_news.js
  python macro_weekly_update.py --to=macro       # 写到正式 macro_data.js
  python macro_weekly_update.py --queries="关键词1|关键词2"   # 自定义检索词
"""
import os, re, sys, json, time, ssl, gzip, datetime, urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)

# ── DeepSeek 通道（复用政策分析器配置）──────────────────────
LLM_URL = "https://ai_mid.lopal.cn:18100/xspark/api/v1/chat/completions"
LLM_MODEL = "DeepSeek-V4-Flash"
LLM_APIKEY = "bce46c0d3e924ee086f24a4b3a37fa52"
TAVILY_ENDPOINT = "https://api.tavily.com/search"

OUT_DEMO = os.path.join(BASE, "_tmp_macro_news.js")
OUT_REAL = os.path.join(BASE, "macro_data.js")

# 可信新闻源域名白名单：已验证这些源「返回且能解析出发布日期的比例最高」。
# （2026-11-04 实测：k.sina/sohu/news.qq/21jingji/eastmoney/cls.cn 可解析率≈100%；
#    paper.cnstock 等反爬强、解不出日期，故不列入。）
TRUSTED_DOMAINS = [
    # 财经/新闻门户（均实测日期可解析率≈100%）
    "k.sina.com.cn", "sohu.com", "news.qq.com", "21jingji.com",
    "eastmoney.com", "cls.cn", "yicai.com", "stcn.com",
    "thepaper.cn",       # 澎湃新闻
    "bjnews.com.cn",     # 新京报
    "caixin.com",        # 财新
    "money.163.com",     # 网易财经
    "news.smm.cn",       # 上海有色网（锂电行业垂直源）
    "cnstock.com",       # 上证报（部分页可解析）
]

# 默认定向检索关键词（时间强约束，保证"本周新事件"命中率）
# 经验：Tavily 免费层不返回 published_date，但检索词带"2026年11月/最新/动态/快讯"
#       能框定本周新事件；再经页面日期解析精确确认"X天前"。
DEFAULT_QUERIES = [
    # 锂电产业链供需/排产
    "2026年11月 锂电 电池 排产 环比 政策 动态",
    "2026年11月 碳酸锂 磷酸铁锂 行业 最新 动态",
    # 出口/关税/退税（本周宏观重点）
    "2026年11月 锂电 出口 关税 储能 政策 新规",
    "2026年 锂电 新能源汽车 出口退税 政策 最新",
    # 技术产业化
    "2026年11月 固态电池 钠电池 产业化 进展",
    # 下游需求/招标项目（真新闻，非行情）
    "2026年11月 储能 招标 中标 项目 锂电",
    # 欧盟出海法规（合规资讯）
    "2026年11月 欧盟 电池 碳足迹 法规 锂电",
    # 上游资源（关注供需与政策，避开行情价）
    "2026年11月 锂矿 钴 镍 供给 供需 锂电",
    # ── 汽车产业链·非锂电后市场（集团 BU：可兰素/润滑油/铂源催化/迪克化学）──
    # 排放法规是后市场 BU 的统一政策抓手（国六/国七同时利多尿素/催化剂/冷却液）
    "2026年11月 车用尿素 柴油车 国六 国七 排放标准 政策 新规",
    "2026年11月 柴油车 尾气排放 SCR 尿素 供需 政策 动态",
    # 润滑/催化/化学品（政策、供需、技术与法规，避开股票行情）
    "2026年11月 润滑油 基础油 添加剂 供需 价格 动态",
    "2026年11月 汽车催化剂 铂钯铑 排放 标准 政策 动态",
    "2026年11月 防冻液 冷却液 乙二醇 汽车化学品 行业 动态",
    # 下游整车产销（燃油+新能源统一覆盖）
    "2026年 中国 汽车 产销 乘用车 商用车 重卡 月度 数据",
]

# ============================================================
# 快讯流（实时源）：解决"搜索索引滞后、搜不到刚发布几小时的新闻"的问题
# 实测：新浪财经7x24 + 东方财富全球快讯，免费稳定、每条带精确到秒的时间戳
# ============================================================
FLASH_SOURCES = [
    # (名称, URL模板, 分页参数模板, 解析方式)
    ("新浪财经", "https://zhibo.sina.com.cn/api/zhibo/feed?page={page}&page_size=100"
                 "&zhibo_id=152&tag_id=0&dire=f&dpc=1", "新浪7x24"),
    ("东方财富", "https://np-listapi.eastmoney.com/comm/web/getFastNewsList?client=web&biz=web_724"
                 "&fastColumn=102&sortEnd=&pageSize=100&req_trace=1&pageIndex={page}",
     "东财快讯"),
]
FLASH_PAGES = 12          # 每源翻页数（12*100=1200条，覆盖约24小时）
FLASH_REFERER = {
    "新浪7x24": {"Referer": "https://finance.sina.com.cn/7x24/"},
    "东财快讯": {"Referer": "https://kuaixun.eastmoney.com/"},
}

# 产业/企业主体：快讯必须命中其一（或宏观主体+实质内容词）才算命中
FLASH_INDUSTRY_SUBJ = [
    # 电池/整车/储能系统
    "宁德时代","比亚迪","亿纬锂能","国轩高科","中创新航","欣旺达","蜂巢能源","远景动力",
    "正力新能","海辰","阿特斯","阳光电源","章鱼能源","新能安","远景","天合","晶科",
    # 材料与设备
    "天赐材料","当升科技","德方纳米","湖南裕能","万润新能","富临精工","容百科技",
    "杉杉股份","贝特瑞","璞泰来","恩捷股份","星源材质","中材科技","利元亨","先导智能",
    "赢合科技","海目星","曼恩斯特","高能数造","六氟","正极","负极","电解液","隔膜",
    # 资源
    "碳酸锂","锂矿","锂盐","盐湖","赣锋","天齐锂业","盛新锂能","中矿资源","融捷",
    "藏格","紫金","洛钼","雅化集团","永兴材料",
    # 技术/应用
    "磷酸铁锂","三元","钠离子","固态电池","半固态","动力电池","储能","新型储能","大储",
    "工商业储能","电池回收","梯次利用","新能源汽车","电动车","充电桩","换电",
    "光伏","风电","氢能","电网",
    # 汽车后市场（集团非锂电 BU：可兰素/润滑油/铂源催化/迪克化学）
    # ⚠️ 不用裸词"尿素"(多为农业化肥尿素)、"贵金属"(多为黄金投资)，避免噪声；
    #    只用限定词"车用尿素"+ 明确催化/排放/车用液体的词。
    "车用尿素","AdBlue","SCR","柴油车","国六","国七","排放标准","尾气处理",
    "润滑油","基础油","润滑油添加剂",
    "铂钯铑","铂族金属","尾气催化剂","三元催化","催化转化器","分子筛",
    "防冻液","冷却液","乙二醇","玻璃水","汽车化学品","冷却系统",
]
# 宏观/政策主体
FLASH_MACRO_SUBJ = [
    "发改委","工信部","国务院","财政部","商务部","海关总署","市场监管总局","能源局",
    "生态环境部","国资委","中国人民银行","央行","国家能源局","中国汽车工业协会","中汽协",
    "欧盟委员会","美国商务部","国际能源署","IEA","工信部","海关","税务总局","外汇局",
]
# 实质内容词（宏观主体必须搭配其一，避免"会见/表态"类空信息）
FLASH_SUBSTANTIVE = [
    "关税","反补贴","双反","出口退税","补贴","退税","碳足迹","电池护照","新电池法",
    "新规","办法","条例","目录","标准","规范","通知","意见","规划","方案","政策",
    "签署","合作","投产","扩产","产能","中标","招标","订单","交付","量产","下线",
    "开工","建成","发布","宣布","启动","落地","战略合作","签署MOU","备忘录",
    "产量","销量","出口","进口","需求","供给","价格","供需","排产","景气",
    "研发","中试","产业化","装机","出货","海外市场","出口额","自研","停产","复产",
    "涨价","降价","融资","募投","上市","召回","技术路线","应用场景","海外布局",
]
# 明确排除的主体（海外央行与我们战略无关）
FLASH_EXCLUDE_SUBJ = [
    "瑞典央行","越南央行","土耳其央行","日本央行","韩国央行","印度央行","印尼央行",
    "巴西央行","墨西哥央行","加拿大央行","英国央行","瑞士央行","俄罗斯央行",
    "美联储","欧洲央行","纽约联储","里拉","克朗","比索","卢比",
]
# 明确排除的写法（个股公告/研报评级/政治/股票金融）
FLASH_EXCLUDE_PAT = [
    r"[一-龥]{2,6}(股份|公司)\s*[（(]\d{6}[)）]",      # XX股份(300145)
    r"\d{6}\.(SH|SZ|BJ)",                                 # 股票代码
    r"投资者向.{0,14}(提问|询问)", r"请问.{0,10}(贵司|公司)",
    r"(获|获批|通过).{0,8}(FDA|临床|上市许可)",
    r"特朗普|拜登|民主党|共和党|中期选举|民调|参议院|众议院|白宫|总统大选",
    r"加息|降息|议息|鲍威尔|非农|CPI|PPI|PMI",
    r"评级|目标价|研报|买入|增持|首次覆盖|维持.*评级",
    r"股票回购|再贷款|平准|证金|证监会|交易所",
    r"外汇|汇率|掉期|逆回购|MLF|银行间|理财|保险|券商",
    r"会见|会谈|接待|出席.*并讲话|通电话",
]
# 明确排除的词（股票/行情）
# ============================================================
# 股票/行情排除 —— 统一基准表（检索通道 + 快讯通道共用）
# ============================================================
# ⚠️ 2026-11-05 修复：原先检索通道用 STOCK_WORDS(36词)、快讯通道用
#    FLASH_EXCLUDE_WORDS(26词)，两表漂移 31 个词；且双方都缺中文财经快讯
#    高频行情写法（高开/连板/走高/涨超/涨幅达/日内涨幅…）⇒
#    "光伏设备板块高开 永臻股份3连板"等 10 条行情内容完整穿透过滤。
#    现在统一为一份基准表 + 正则，两通道共用，杜绝再次漂移。
STOCK_QUOTE_WORDS = [
    # ── 原有词（保留）──
    "涨停","跌停","异动","拉升","领涨","领跌","概念板块","换手","主力资金","资金流入",
    "股价上涨","股价下跌","封板","大跌","大涨","逆势","走势","行情","期货","创两年新高",
    "新高","突破10万","盘中","回调","反弹","强势","走强",
    "ETF","申赎","标的指数","基金","伦敦基本金属","基本金属上涨","逆市涨",
    "外汇","升准","存款准备金率","汇率走贬","汇率大幅","报收","收涨","收跌",
    "沪指","深成指","创业板指","板块涨幅","概念涨幅",
    "人民币兑","中间价上调","中间价下调","成交额","北向资金","主力净流入",
    "创新高","振幅","收盘","股价",
    # ── 2026-11-05 补齐：中文财经快讯的高频行情写法 ──
    "高开","低开","平开","高开高走","低开低走",
    "连板","炸板","开板","涨停潮","连续涨停","跌停板",
    "走高","涨超","涨逾","涨达","翻红","跌幅达","涨幅达",
    "日内涨幅","盘中涨幅","盘中拉升","尾盘拉升","盘后拉升",
    "板块异动","个股异动","个股表现","涨幅榜","跌幅榜","领涨股",
    "概念股","振幅扩大","创历史新高","涨幅居前","成交放量","缩量上涨",
    "开盘表现","集体涨停","批量涨停","连续跌停","回吐涨幅",
]

# 个股 / 指数 / 板块 + 行情动作 的组合模式（词表覆盖不到，靠正则兜底）
# ⚠️ 不写死"上市公司"等宽泛主体词，避免误杀"上市公司积极扩产"这类产业新闻；
#    一律用「主体+行情动词」的紧邻组合判定。
STOCK_QUOTE_PAT = [
    # 个股名 + 行情动词（涨超/涨逾/连板/涨停…）
    r"[\u4e00-\u9fa5]{2,8}\s*[\u4e00-\u9fa5]{0,3}(涨超|涨逾|涨达|跌超|跌逾|跌幅达|连板|涨停|跌停|高开|低开)",
    # 涨幅/跌幅 + 具体数字（最强信号）
    r"(涨超|涨逾|涨幅达|跌幅达|日内涨幅|盘中涨幅)\s*\d",
    r"\d+连板",
    # 指数 + 涨跌（纳斯达克/科创50/沪指…）
    r"(纳斯达克|道琼斯|标普|科创\d*|创业板|沪指|深成指|上证|恒生|金龙指数|中证\d*|北证\d*)[^，。；]{0,12}(涨|跌|涨幅|跌幅)",
    # 概念/板块/个股/题材 + 行情词
    r"(概念|板块|个股|题材|赛道|指数)[^，。；]{0,6}(活跃|走高|拉升|高开|低开|异动|领涨|领跌|连板|涨超|涨逾|翻红|回调)",
    # 涨跌 + 「超/近/逾」+ 数字（即使漏了百分号）
    # ⚠️ 不可用 [涨跌升降]任意+N% 通配 —— 产业数据本身就有涨跌百分比：
    #    "环比下降6.1%""消费税由10%上调至35%" 会被误杀（08:48 黄金样本实测）。
    #    只认「涨/跌/挫 + 超/近/逾」这一行情专用组合。
    r"[涨跌大挫](超|近|逾)\s*\d",
    # 涨跌 + 具体关口/价位（"跌破15.2万关口""突破74美元"）
    r"(突破|跌破|涨破|失守).{0,6}(美元|万元|万关口|关口|元大关|元关口)",
    # 期货/主力合约行情（2026-11-05 补：碳酸锂期货日内涨幅推送）
    #   "碳酸锂连续主力合约日内涨6%，现报93680.00元。" 不含"期货"二字，
    #   必须靠「主力合约 / 日内涨跌+数字」识别。
    r"(连续主力|主力合约|期货合约|日内[涨跌]\s*[\d.])",
    # 大盘/市场 + 行情动作
    # ⚠️ "A股/港股" 不能作为独立词表项 —— "净息差暂列A股上市银行倒数第一"
    #    这类产业/财务分析新闻会被误杀（08:48 人工确认版保留该条）。
    #    必须要求「A股+行情动作」组合才判定为行情。
    r"(A股|港股|美股|大盘)[^，。；]{0,10}(涨|跌|涨幅|跌幅|收涨|收跌|走高|领涨|领跌|拉升|回落|跳水|飙升|大涨|大跌)",
]


def is_stock_quote(text):
    """统一判定：是否属于股票/大盘/基金行情类内容。
    词表命中 或 正则命中 即为 True（命中任一即排除）。"""
    if not text:
        return False
    t = str(text)
    if any(w in t for w in STOCK_QUOTE_WORDS):
        return True
    for p in STOCK_QUOTE_PAT:
        if re.search(p, t):
            return True
    return False


# 兼容旧调用名（检索通道使用）
STOCK_WORDS = STOCK_QUOTE_WORDS

FLASH_EXCLUDE_WORDS = [
    "涨停","跌停","异动","拉升","领涨","领跌","换手","主力资金","股价","封板",
    "大涨","大跌","逆势","创新高","盘中","回调","反弹","ETF","基金","主力净流入",
    "沪指","深成指","创业板指","北向资金","收盘","收涨","收跌","成交额","振幅",
    # 2026-11-05：并入统一基准表，避免与 STOCK_QUOTE_WORDS 漂移
] + STOCK_QUOTE_WORDS
# 个股公告的"资本市场/治理"动作 → 排除（对战略无价值）
FLASH_EXCLUDE_CORP_ACT = [
    "质押","减持","增持","回购","配股","股权转让","出售股权","资产出售","收购股权",
    "诉讼","仲裁","处罚","警示函","问询函","关注函","业绩预告","业绩快报","更正公告",
    "股票交易异常波动","停牌","复牌","换届","辞职","辞职报告","补充更正",
]
# 个股公告的"产业价值"动作 → 保留（对战略有价值）
FLASH_KEEP_CORP_ACT = [
    "中标","预中标","签约","签署","交付","投产","扩产","量产","下线","开工","建成",
    "融资","募投","订单","合作","战略","研发","中试","产业化","首发","供货","基地",
    "项目","产线","装机","出货","技术","专利","认证","通过评估","入选",
]
# 宏观主体必须搭配"产业相关词"之一，否则视为无关宏观（避免"发改委+航道""国台办+金门舰"）
FLASH_MACRO_REQUIRE = [
    "新能源","电池","储能","锂","正极","负极","电解液","隔膜","正极材料",
    "电动汽车","新能源汽车","汽车","乘用车","商用车","重卡",
    "出口","进口","外贸","关税","退税","反补贴","贸易","供应链","海关",
    "碳足迹","碳排放","碳关税","绿色","低碳","环保","节能","减排",
    "光伏","风电","氢能","充电","换电","矿产","稀土","锂矿","资源",
    "制造业","材料","化工","装备","电力","电网","虚拟电厂",
    # 汽车后市场产业链（2026-11-05 扩展：排放法规串起尿素/催化剂/冷却液）
    "柴油车","燃油车","发动机","尾气","排放","国六","国七","尾气处理",
    "车用尿素","润滑油","基础油","催化剂","催化","铂族金属","铂钯铑",
    "防冻液","冷却液","乙二醇","汽车化学品","机油","柴油机",
]
# 与我司主业无关的行业（即便命中政策词也排除）
FLASH_EXCLUDE_SECTORS = [
    "国家电网","南方电网","智能电表","电表","配网","输配电","用电信息采集",
    "电力营销","电网设备集成",
    # 非相关行业
    "数据中心","服务器","半导体","芯片","晶圆","光刻","AI芯片","GPU",
    "台办","金门","军事","国防","解放军","演训",
    "火灾","火情","爆炸","伤亡","疫情","安全事故","事故",
    "水运航道","航运","港口","航道",
    # 纯资本运作 / 财务动作（非产业信息，即便命中企业名也排除）
    "股权","债权","股权转让","出售","质押","解押","减持","增发","配股",
    "重大资产重组","停牌","复牌","并购重组","借壳","上市辅导","IPO",
    "中标国家电网","中标国网","中标南网",
]



# 质量过滤：剔除「非本周新闻」的凑数类条目（研报/白皮书/目录/纯商品页/聚合页）
QUALITY_BADWORDS = [
    "深度报告","研究系列","白皮书","行业深度","现状与未来趋势","行业发展现状",
    "产业综述","情况综述","价格查询","多少钱一吨","走势图","最新行情",
    "招标与数据","数据中心","系列之","现状分析","技术现状","盘点",
    "周报（","月报（","周刊","一览","汇总","合集","专题页","目录",
]
# 明显是目录/聚合/非新闻的域名后缀或片段
QUALITY_BAD_FRAG = ["数字贸易网","行业协会","商会","政府门户","贸易促进会",
                    "图库","导航","index","数据网首页","服务企业平台","贸促会"]


def is_quality_news(title, url="", domain=""):
    """判断是否为"本周新闻"，剔除研报/白皮书/目录/纯商品页/聚合页"""
    t = title or ""
    if any(w in t for w in QUALITY_BADWORDS):
        return False
    if any(w in url for w in QUALITY_BAD_FRAG):
        return False
    # 太短/无意义（纯商品名或栏目名）——如 SMM 栏目页"锂_有色资讯-上海有色网""锂矿_"
    if len(t) < 8:
        return False
    # 栏目/导航型标题：去掉站点与下划线后核心词过短（"锂""锂矿""招投标""SMM锂电快讯"）
    core = re.sub(r"[_｜|【】\[\]\s·\-—]+", "", t)
    core = re.sub(r"(上海有色网|有色资讯|金属专题|东方财富网|快讯)$", "", core)
    # 栏目词结尾且无具体数字/具体主体 → 栏目页（如"SMM锂电快讯金属专题"核心全栏目词）
    if re.search(r"(快讯|专题|资讯|一览|日报|周报|快报|行情|价格|数据|导读|观察|盘点|汇总|合集)$", core) and \
       not re.search(r"\d", t):
        return False
    # 只剩单个汉字/无实质名词短语 → 栏目页（如"锂""锂矿""招投标"）
    if len(core) < 4:
        return False
    if re.fullmatch(r"(锂|锂矿|钴|镍|磷|招投标|招标|中标|价格|行情|快讯|SMM锂电|数据|资讯|专题|电解液|正极|负极|隔膜|废旧|回收|储能|新能源|有色|碳|期|评)", core):
        return False
    return True

PESTEL_HINT = "按内外部宏观维度：政治P/经济E/社会S/技术T/环境N/法律L"

SYSTEM = (
    "你是锂电池产业链战略分析师（服务对象是磷酸铁锂正极材料企业）。"
    "针对【一条宏观/行业新闻事件】，输出结构化的『影响 + 应对建议』，纪律：\n"
    "① 紧扣该事件本身，禁止套话；\n"
    "② 影响必须结合锂电/正极材料行业具体业务（成本/需求/出口/合规/技术路线）；\n"
    "③ 应对建议给出 2-3 条可执行动作，不要空泛的'加强关注'；\n"
    "④ 只对该事件明确信息做判断，不臆造未出现的事实；\n"
    f"⑤ PESTEL 维度只能从以下选一个：{PESTEL_HINT}。\n"
    "输出严格 JSON，无额外字段。"
)

USER_TEMPLATE = (
    "【事件标题】{title}\n"
    "【事件时间】{date}\n"
    "【事件内容】{content}\n\n"
    "请输出严格 JSON，字段唯一：\n"
    "{{\n"
    '  "title": "本事件的简明中文标题(12-30字)；只允许使用【事件内容】中已出现的实体与数字，不得添加原文没有的事实；若原标题无信息量(如「蔚来：11月10日」)，请据内容重写",\n'
    '  "pestel": "P/E/S/T/N/L 之一",\n'
    '  "impact": "对锂电/正极行业的影响(60-140字，紧扣事件，讲清对成本/需求/出口/合规/技术哪个层面)",\n'
    '  "action": "2-3条应对建议，用分号;分隔，每条针对该事件给出可执行动作",\n'
    '  "urgency": "high/medium/low 之一(按对业务影响紧迫度)"\n'
    "}}"
)


def load_env_key(name):
    env = os.path.join(BASE, ".env")
    if os.path.exists(env):
        with open(env, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith(name + "="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    return os.environ.get(name, "")


# ────────────── 1) 官方接口：实时汇率 ──────────────
def fetch_realtime_rate():
    """sinajs 实时拉取在岸/离岸人民币汇率。失败返回 None。带重试。"""
    import time as _t
    for _ in range(3):
        try:
            req = urllib.request.Request(
                "https://hq.sinajs.cn/list=fx_susdcny,fx_susdcnh",
                headers={"Referer": "https://finance.sina.com.cn/"})
            body = urllib.request.urlopen(req, timeout=10).read().decode("gbk", "ignore")
            cny = cnh = None
            for line in body.splitlines():
                if "=" not in line:
                    continue
                name = line.split("=")[0].replace("var hq_str_", "").strip()
                data = line.split('"')[1].split(",")
                if name == "fx_susdcny" and len(data) > 1:
                    cny = float(data[1])
                elif name == "fx_susdcnh" and len(data) > 1:
                    cnh = float(data[1])
            if cny or cnh:
                return {"cny": cny, "cnh": cnh,
                        "time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}
        except Exception as e:
            _t.sleep(2)
    return None


# ────────────── 2) 定向检索：Tavily ──────────────
def tavily_search(query, api_key, max_results=8, max_days=7, domains=None):
    body = {
        "api_key": api_key, "query": query, "max_results": max_results,
        "search_depth": "advanced", "include_answer": False,
        "include_raw_content": False, "include_images": False,
        "max_days": max_days,
    }
    if domains:
        body["include_domains"] = domains
    req = urllib.request.Request(TAVILY_ENDPOINT,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=25) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    out = []
    for r in (data.get("results") or []):
        u = (r.get("url") or "").strip()
        t = (r.get("title") or "").strip()
        if not u or not t:
            continue
        out.append({
            "title": t, "url": u,
            "domain": (r.get("url") or "").split("/")[2] if "/" in (r.get("url") or "") else "",
            "published_date": (r.get("published_date") or "").strip()[:10],
            "content": (r.get("content") or "").strip()[:400],
        })
    return out


def is_stocky(text):
    """兼容入口：转发到统一判定 is_stock_quote（2026-11-05 统一两套词表）"""
    return is_stock_quote(text)


# ============================================================
# 快讯流采集与严格过滤
# ============================================================
def _http_get(url, headers=None, timeout=15):
    req = urllib.request.Request(url, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            if resp.headers.get("Content-Encoding") == "gzip":
                import gzip as _gz
                raw = _gz.decompress(raw)
            return raw.decode("utf-8", "ignore")
    except Exception:
        return ""


def _parse_flash_time(ts):
    """快讯时间文本 → datetime（新浪/东财均为 'YYYY-MM-DD HH:MM:SS'）"""
    if not ts:
        return None
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            return datetime.datetime.strptime(ts.strip(), fmt)
        except Exception:
            continue
    return None


def fetch_flash_news(hours=24, pages=None, verbose=True):
    """采集快讯流并做严格过滤。返回 [{title, source, ts, published_date, content}]。
    快讯自带精确到秒的时间戳，因此天然满足"过去 N 小时"窗口。"""
    pages = pages or FLASH_PAGES
    now = datetime.datetime.now()
    cutoff = now - datetime.timedelta(hours=hours)
    collected = []
    for src_name, url_tpl, kind in FLASH_SOURCES:
        hdr = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                             "AppleWebKit/537.36 Chrome/124.0 Safari/537.36"}
        hdr.update(FLASH_REFERER.get(kind, {}))
        for page in range(1, pages + 1):
            body = _http_get(url_tpl.format(page=page), headers=hdr, timeout=15)
            if not body:
                break
            try:
                j = json.loads(body)
            except Exception:
                break
            if kind == "新浪7x24":
                lst = (j.get("result") or {}).get("data", {}).get("feed", {}).get("list", []) or []
                rows = [(it.get("rich_text") or it.get("text") or "", it.get("create_time") or "")
                        for it in lst]
            else:
                lst = (j.get("data") or {}).get("fastNewsList") or []
                rows = [(it.get("title") or it.get("summary") or "", it.get("showTime") or "")
                        for it in lst]
            if not rows:
                break
            for txt, ts in rows:
                txt = (txt or "").strip()
                dt = _parse_flash_time(ts)
                if not txt or not dt:
                    continue
                if dt < cutoff or dt > now + datetime.timedelta(minutes=10):
                    continue
                collected.append({
                    "title": txt, "source_name": src_name, "ts": dt,
                    "published_date": dt.strftime("%Y-%m-%d"),
                    "time_hhmm": dt.strftime("%H:%M"),
                    "content": txt, "url": "",
                })
            time.sleep(0.25)
        if verbose:
            print("   %s 累计 %d 条(近%d小时)" % (src_name, len(collected), hours))

    # 严格过滤
    kept = []
    for ev in collected:
        t = ev["title"]
        if _flash_excluded(t):
            continue
        if not _flash_hit(t):
            continue
        if is_flash_digest(t):
            continue
        kept.append(ev)

    # 同源同内容去重（快讯常在多源重复推送）
    seen = set()
    out = []
    for ev in sorted(kept, key=lambda x: x["ts"], reverse=True):
        key = re.sub(r"[\s【】\[\]｜|·\-—_（）()]", "", ev["title"])[:26]
        if key in seen:
            continue
        seen.add(key)
        out.append(ev)
    if verbose:
        print("   快讯流: 采集 %d → 严格过滤 %d → 去重 %d" % (len(collected), len(kept), len(out)))
    return out


def _flash_excluded(t):
    # 1) 明确排除的主体（海外央行等）
    for w in FLASH_EXCLUDE_SUBJ:
        if w in t:
            return True
    # 2) 明确排除的写法
    for p in FLASH_EXCLUDE_PAT:
        if re.search(p, t):
            return True
    # 3) 股票/行情（统一判定：词表 + 正则，2026-11-05）
    if is_stock_quote(t):
        return True
    # 4) 与主业无关的下游设备主体（电网/电表等，与锂电正极无战略关联）
    for w in FLASH_EXCLUDE_SECTORS:
        if w in t:
            return True
    # 5) 个股公告动作分类：资本市场/治理动作排除，产业动作保留
    if any(w in t for w in FLASH_EXCLUDE_CORP_ACT):
        # 若同时含产业价值动作且与锂电主体相关，则保留
        if not (any(w in t for w in FLASH_KEEP_CORP_ACT)
                and any(k in t for k in FLASH_INDUSTRY_SUBJ)):
            return True
    return False


def _flash_hit(t):
    # 产业/企业主体直接命中
    if any(k in t for k in FLASH_INDUSTRY_SUBJ):
        return True
    # 宏观主体 + 实质内容词 + 产业相关词（三者同时满足）
    if (any(k in t for k in FLASH_MACRO_SUBJ)
            and any(k in t for k in FLASH_SUBSTANTIVE)
            and any(k in t for k in FLASH_MACRO_REQUIRE)):
        return True
    return False


# 业务主题词（主题级去重用）：命中同一核心主题只保留一篇，避免同一事件多源刷屏。
# 按优先级排序，标题里命中时取第一个出现的词为主指纹。
TOPIC_WORDS = [
    "出口退税", "退税", "排产", "关税", "消费税", "双反", "反倾销",
    "固态电池", "钠电池", "半固态", "电池护照", "碳足迹", "新电池法",
    "碳酸锂", "磷酸铁锂", "锂矿", "锂价", "锂电材料", "正极材料", "隔膜", "电解液",
    "储能", "大储", "招投标", "中标", "扩产", "涨价", "降价", "氢能",
    "回收", "梯次利用", "美国", "欧盟", "东南亚", "土耳其",
]


def topic_key(title):
    """从标题抽取核心主题指纹；无命中返回去站点后的标题前缀。"""
    for w in TOPIC_WORDS:
        if w in (title or ""):
            return w
    return None


def dedupe(items, by_topic=True):
    seen_title = set(); seen_topic = set(); out = []
    def _norm_keys(t):
        """生成标题的候选 key 集合：完整归一化 + 【】内首段 + 去尾部站点后缀。
        同一事件的【标题】正文版 与 干净标题版 会命中同一候选 → 视为重复。
        2026-11-05 增补：行情类标题额外生成「去数字」指纹 ——
        "纳斯达克中国金龙指数涨超4%/3%/2%" 三条只有数字不同，原归一化
        因数字不同判为三条不同事件 → 同一事件重复刷屏。"""
        ks = set()
        base = re.sub(r"(东方财富网|新浪财经|财联社|财联社电报|腾讯新闻|21经济网|上海证券报|证券时报|第一财经|天眼查|财富号|搜狐|网易|澎湃|新京报|财新|上海有色网|生意社|北极星储能网|高工锂电|鑫椤资讯|SMM|CCTV|央视财经)$", "", t)
        # 候选1：完整串去除所有括号/空白/横线
        k1 = re.sub(r"[_｜|【】\[\]\s·\-—_（）()：:，,。…]","", base)
        ks.add(k1[:28])
        # 候选2：【】内首段（若存在）——"【比亚迪…公示期】据浙江…" → "比亚迪…公示期"
        m = re.search(r"【([^】]{6,})】", base)
        if m:
            ks.add(re.sub(r"[_｜|【】\[\]\s·\-—_（）()：:，,。…]","", m.group(1))[:28])
        # 候选3（仅行情标题）：去掉数字与百分号后的指纹，用于合并"涨超4%/3%/2%"这类重复推送
        if is_stock_quote(t):
            k3 = re.sub(r"[0-9０-９.%％]+", "", k1)
            if len(k3) >= 6:
                ks.add(k3[:28])
        return ks
    for it in items:
        key_or = it.get("title") or ""
        keys = _norm_keys(key_or)
        tk = topic_key(key_or)
        # 与已收录任一候选重复 → 跳过
        if not keys or keys & seen_title:
            continue
        if by_topic and tk and tk in seen_topic:
            continue
        seen_title |= keys
        if tk:
            seen_topic.add(tk)
        out.append(it)
    return out


# ────────────── 3) DeepSeek 分析 ──────────────
def call_llm(messages, max_tokens=1500, retries=2):
    ctx = ssl._create_unverified_context()
    payload = {"model": LLM_MODEL, "messages": messages,
               "max_tokens": max_tokens, "temperature": 0.3}
    headers = {"Content-Type": "application/json",
               "Authorization": f"Bearer {LLM_APIKEY}"}
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(LLM_URL,
                data=json.dumps(payload).encode("utf-8"),
                headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=180, context=ctx) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            return data["choices"][0]["message"]["content"]
        except Exception as e:
            if attempt < retries:
                time.sleep(5); continue
            raise RuntimeError(f"LLM 调用失败: {e}")


def extract_json(text):
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.M)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    s, e = text.find("{"), text.rfind("}")
    if s != -1 and e > s:
        try:
            return json.loads(text[s:e + 1])
        except json.JSONDecodeError:
            pass
    raise ValueError("无法从 LLM 输出解析 JSON")


def analyze_event(ev):
    """对单条事件生成分析。返回 dict。失败返回 None（不因单条失败中断整批）。"""
    try:
        user = USER_TEMPLATE.format(
            title=ev["title"], date=ev.get("published_date") or "近期",
            content=ev.get("content") or ev["title"])
        out = call_llm([{"role": "system", "content": SYSTEM},
                        {"role": "user", "content": user}])
        doc = extract_json(out)
        pestel = doc.get("pestel", "经济").upper()
        if pestel not in ("P", "E", "S", "T", "N", "L"):
            pestel = "E"
        return {
            "pestel": {"P": "政治", "E": "经济", "S": "社会",
                       "T": "技术", "N": "环境", "L": "法律"}[pestel],
            "title": (doc.get("title") or "").strip(),
            "impact": doc.get("impact", ""), "action": doc.get("action", ""),
            "urgency": doc.get("urgency", "medium") if doc.get("urgency") in ("high", "medium", "low") else "medium",
        }
    except Exception as e:
        print("  ! 事件分析失败:", ev.get("title", "")[:30], "->", e)
        return None


# ────────────── 4) 落盘 ──────────────
def days_ago(date_str):
    """按事件发布日期计算距今天数（无日期则按 -1 返回）"""
    if not date_str or len(date_str) < 10:
        return -1
    try:
        d = datetime.datetime.strptime(date_str[:10], "%Y-%m-%d").date()
        return (datetime.date.today() - d).days
    except Exception:
        return -1


HEADERS_UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36"}

# Playwright 渲染兜底：用真渲染抓取反爬壳页的发布时间。失败返回 None。
def render_date_playwright(url):
    """用 Playwright 真渲染抓取页面，解析发布时间。失败返回 None。"""
    if not url or not url.startswith("http"):
        return None
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch(channel='chrome', headless=True)
            pg = b.new_page(viewport={"width": 1280, "height": 900},
                            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36")
            try:
                pg.goto(url, wait_until="domcontentloaded", timeout=12000)
                time.sleep(1.0)
                metas = pg.eval_on_selector_all(
                    "meta[property='article:published_time'], meta[itemprop='datePublished'], meta[name='parsetime']",
                    "es => es.map(e => e.content)")
                dts = pg.eval_on_selector_all(
                    "time[datetime], .date, .time, .pubtime, .article-time",
                    "es => es.map(e => (e.getAttribute('datetime')||e.textContent)).slice(0,10)")
                body = pg.evaluate("document.body ? document.body.innerHTML : ''")
            except Exception:
                metas, dts, body = [], [], ""
            b.close()
        html = "".join(metas) + " ".join(dts) + "\n" + (body or "")[:16000]
        return parse_article_date(html)
    except Exception:
        return None


def fetch_article_page(url, timeout=12):
    """抓取事件 URL 页面 HTML。失败返回 None。"""
    if not url or not url.startswith("http"):
        return None
    try:
        req = urllib.request.Request(url, headers=HEADERS_UA)
        r = urllib.request.urlopen(req, timeout=timeout)
        data = r.read()
        if r.headers.get("Content-Encoding") == "gzip":
            data = gzip.decompress(data)
        # 仅保留 html（部分页面是 json/pdf）
        return data.decode("utf-8", "ignore")
    except Exception:
        return None


def parse_article_date(html):
    """从页面 HTML 解析发布日期 YYYY-MM-DD。解析不到返回 None。"""
    if not html:
        return None
    # 常见结构化 meta / JSON-LD
    for pat in [
        r"property=[\"']article:published_time[\"']\s+content=[\"']([^\"']+)",
        r"itemprop=[\"']datePublished[\"']\s+content=[\"']([^\"']+)",
        r"name=[\"']parsetime[\"']\s+content=[\"']([^\"']+)",
        r"[\"']datePublished[\"']\s*:\s*[\"']([^\"']+)",
        r"<time[^>]*datetime=[\"']([^\"']+)",
    ]:
        m = re.search(pat, html)
        if m:
            mm = re.search(r"(\d{4}-\d{1,2}-\d{1,2})", m.group(1))
            if mm:
                return mm.group(1)
    # 中文日期: 2026年11月04日 / 2026-11-04 / 2026/11/4（看前14000字符，避免页脚撞车）
    m = re.search(r"(20\d{2})[-/年\.](\d{1,2})[-/月\.](\d{1,2})日?", html[:14000])
    if m:
        return "%s-%02d-%02d" % (m.group(1), int(m.group(2)), int(m.group(3)))
    return None


def resolve_date(ev, window=7):
    """为事件确定发布日期：优先页面 urllib 解析；其次 Playwright 渲染解析（救回反爬壳页）。
    返回 (date_str, days) 或 None(无法确认日期→剔除，宁缺毋滥)。"""
    # 1) urllib 直连解析
    html = fetch_article_page(ev.get("url", ""))
    if html:
        d = parse_article_date(html)
        if d:
            dd = days_ago(d)
            if 0 <= dd <= window:
                return d, dd
            return None  # 超窗口/未来 → 旧料，剔除
    # 1.5) Playwright 渲染兜底（救回需要 JS 渲染才能看到发布日期的反爬页）
    if resolve_date.render_quota > 0 and not ev.get("_rendered"):
        ev["_rendered"] = True
        resolve_date.render_quota -= 1
        rd = render_date_playwright(ev.get("url", ""))
        if rd:
            dd = days_ago(rd)
            if 0 <= dd <= window:
                return rd, dd
            return None
    # 2) 标题内嵌日期（如"周报（2025.7.26-..."是去年料 → 剔除）
    t = ev.get("title", "")
    m = re.search(r"(20\d{2})[\./\-]?(\d{1,2})[\./\-]?(\d{1,2})", t)
    if m:
        try:
            dd = (datetime.date.today() - datetime.date(int(m.group(1)), max(1, int(m.group(2))), max(1, int(m.group(3))))).days
            if 0 <= dd <= window:
                return "%s-%02d-%02d" % (m.group(1), int(m.group(2)), int(m.group(3))), dd
            return None  # 标题内嵌日期且超窗 → 剔除
        except Exception:
            pass
    return None  # 无日期可确认 → 剔除


# Playwright 渲染兜底配额：全局可渲染条数上限（控制耗时）。渲染用于救回反爬壳页，
# 但多数本周新闻用 urllib 的 meta/中文日期已可解析，配额足够覆盖剩余重点即可。
resolve_date.render_quota = 10



# ────────────── 快讯流标题质量治理（2026-11-10 新增） ──────────────
# 背景（根因）：
#   快讯流标题 = 源站整段快讯文本，经 clean_title「按第一个逗号截断」后，
#   常只剩「主体：日期」这类零信息量引导语 —— 例如
#     原文「蔚来：11月10日，NIO Power 7站上线。截至今日…累计换电超1.3亿次。」
#     → 按第一个逗号切 → 标题只剩「蔚来：11月10日」，正文实质被整段丢弃。
#   且快讯通道从未经过 is_quality_news 标题质检（该质检仅对 Tavily 检索通道生效）。
#
# 本组函数为**快讯流专用**，检索通道行为不变（零回归）：
#   ① is_flash_digest  → 目录/栏目型快讯（如《新闻联播》主要内容、报纸编号目录）整条丢弃
#   ② clean_flash_title → 剥离「主体：日期，」「主语+空谓语，」引导语后取实质首句
#   ③ is_low_value_title → 判定标题信息量不足，触发 LLM 兜底
#   ④ validate_ai_title  → 校验 LLM 标题忠于原文（数字须出现 + 2-gram 重合率）

# 主体 + 日期前缀（如「蔚来：11月10日，NIO Power 7站上线。…」）
_FLASH_LEAD_DATE_RE = re.compile(
    r"^(?P<subj>[^：:，。！？]{2,12})[:：]\s*\d{1,2}月\d{1,2}日\s*[，,]\s*(?P<body>.+)$")
# 主语 + 空谓语引导（如「加拿大财政部长表示，加拿大正对部分…」）
_FLASH_LEAD_VERB_RE = re.compile(
    r"^(?P<subj>[^，,。！？]{2,15}?)(?P<verb>表示|称|指出|认为|强调|宣布|回应|介绍|透露)"
    r"\s*[，,]\s*(?P<body>.+)$")


def _first_sentence(t, limit=60):
    """取首个完整句子（按句读边界切，**保留逗号** —— 中文标题常含逗号）。

    ⚠️ 与 clean_title 的差异：clean_title 按「。；，,！!？?」切（即逗号也切），
    这正是「蔚来：11月10日」坏标题的直接根因；此处只按句号/分号/叹号切。
    """
    t = (t or "").strip()
    if not t:
        return ""
    head = re.split(r"[。！？!?；;]", t)[0].strip()
    if len(head) >= 6:
        return head if len(head) <= limit else head[:limit].rstrip("，,、 ") + "…"
    return t[:limit].rstrip("，,、 ") + ("…" if len(t) > limit else "")


def _has_entity(sent, subj):
    """主体核心词是否已出现在正文中（避免标题重复「主体：」前缀）。"""
    for i in range(len(subj) - 1):
        if subj[i:i + 2] in sent:
            return True
    return False


def is_flash_digest(t):
    """目录/栏目型快讯 —— 整条不是新闻事件，直接丢弃。

    覆盖体裁：
      · 报纸财经目录「除了头版内容，今天《人民日报》…主要内容还包括：1、…2、…」
      · 新闻联播栏目「11月9日《新闻联播》主要内容」
      · 纯编号列表（以「1、」开头）
    """
    if not t:
        return True
    if re.search(r"主要内容(还)?包括", t):
        return True
    if re.search(r"主要内容$", t):
        return True
    if re.match(r"^\s*\d+[、.]", t):
        return True
    if re.search(r"《[^》]{2,12}》\s*主要(内容|新闻)", t):
        return True
    return False


def is_low_value_title(t):
    """标题信息量不足 —— 需 LLM 兜底重写（**不是丢弃**，是判定标题不合格）。"""
    if not t:
        return True
    t = t.strip()
    if len(t) < 8:
        return True
    # 仍是「主体：日期」或「主语+空谓语」的裸引导语
    if re.fullmatch(r".{2,12}[:：]\s*\d{1,2}月\d{1,2}日", t):
        return True
    if re.fullmatch(r".{2,15}(表示|称|指出|认为|强调|宣布|回应|介绍|透露)", t):
        return True
    return False


def clean_flash_title(t):
    """快讯流专用标题清洗（2026-11-10）。

    与通用 clean_title 的差异：
      ① 先剥离「主体：日期，」「主语+空谓语，」引导语 —— 坏标题的直接根因；
      ② 超长时按句读边界（句号/分号）截断，**不再按逗号切**。
    检索通道仍走原 clean_title，行为不变。
    """
    if not t:
        return t
    t = t.strip()
    # ① 【】体裁：取【】内真实标题（正文铺垫已由 LLM 研判覆盖）
    m = re.match(r"^\s*【\s*(.+?)\s*】", t)
    if m:
        inner = m.group(1).strip()
        if 4 <= len(inner) <= 60:
            return inner
        if len(inner) > 60:
            return inner[:58].rstrip("，,、 ") + "…"
    # ② 剥离引导语（日期型）
    m = _FLASH_LEAD_DATE_RE.match(t)
    if m:
        subj = m.group("subj").strip()
        sent = _first_sentence(m.group("body").strip())
        if len(sent) >= 6:
            return "%s：%s" % (subj, sent)
    # ③ 剥离引导语（空谓语型）
    m = _FLASH_LEAD_VERB_RE.match(t)
    if m:
        subj = m.group("subj").strip()
        sent = _first_sentence(m.group("body").strip())
        if len(sent) >= 6:
            if _has_entity(sent, subj):
                return sent
            return "%s：%s" % (subj, sent)
    # ④ 超长：按句读边界截断（不按逗号）
    if len(t) > 60:
        return _first_sentence(t, limit=60)
    return t


def validate_ai_title(t, content):
    """校验 LLM 生成的标题是否忠于原文（防编造）。任一项不过 → 返回 None。

    校验项：
      ① 长度 8-40
      ② 标题中出现的数字必须全部在原文中出现
      ③ 标题 2-gram 与原文的重合率 ≥ 0.55（防止引入原文没有的实体）
      ④ 不得残留「XX表示」这类空谓语引导语
    """
    if not t:
        return None
    t = re.sub(r"\s+", "", str(t).strip().strip("「」\"'"))
    if not (8 <= len(t) <= 40):
        return None
    content = (content or "")
    if not content.strip():
        return None

    # ② 数字一致性：比对前统一去掉千分位逗号，避免「9,833」vs「9833」误杀
    cnums = set(re.findall(r"\d+(?:\.\d+)?", content.replace(",", "")))
    for num in re.findall(r"\d+(?:\.\d+)?", t.replace(",", "")):
        if num not in cnums:
            return None

    # ③ 2-gram 重合率：比对前只保留中文/字母/数字，去掉标点与空格差异
    def _grams(s):
        s2 = re.sub(r"[^0-9A-Za-z\u4e00-\u9fff]", "", s)
        return [s2[i:i + 2] for i in range(len(s2) - 1)]

    grams = _grams(t)
    if not grams:
        return None
    cg = set(_grams(content))
    if sum(1 for g in grams if g in cg) / len(grams) < 0.55:
        return None
    if re.match(r"^.{2,15}(表示|称|指出|认为|强调|宣布|回应|介绍|透露)[，,]", t):
        return None
    return t


def clean_title(t):
    """清洗标题：
    1) 剥离搜索引擎拼接的栏目尾巴（如 "..._企业_储能_产业" / "..._东方财富网"）
    2) 快讯体裁 "【真实标题】正文铺垫..." → 只取【】内的真实标题（正文铺垫已由 LLM 研判覆盖）
    3) 无【】但仍过长 → 截到第一个句读边界
    """
    if not t:
        return t
    t = t.strip()
    # 反复剥离尾部 "_xxx" 片段（最多 4 段），每段为 2-12 字的栏目/站点名
    for _ in range(4):
        m = re.search(r"_[^_]{1,12}$", t)
        if not m:
            break
        seg = m.group(0)[1:]
        # 站点名/常见栏目后缀才剥；含数字或百分号的是正文实体，保留
        if re.search(r"[0-9%]", seg):
            break
        t = t[: m.start()].strip()
    # 去掉尾部残留的下划线与多余标点
    t = re.sub(r"[_\-—\s]+$", "", t)
    # 快讯体裁：【标题】正文铺垫 → 只取标题
    m = re.match(r"^\s*【\s*(.+?)\s*】", t)
    if m:
        inner = m.group(1).strip()
        if 4 <= len(inner) <= 60:
            return inner
        if len(inner) > 60:
            return inner[:58].rstrip("，,、 ") + "…"
    # 无【】且过长 → 截到第一个句读边界
    if len(t) > 60:
        head = re.split(r"[。；，,！!？?]", t)[0].strip()
        if len(head) >= 8:
            return head
        return t[:58].rstrip("，,、 ") + "…"
    return t or t


# 域名 → 中文媒体名（避免页面上裸露 finance.eastmoney.com 这类裸域名）
SOURCE_NAME_MAP = {
    "finance.eastmoney.com": "东方财富",
    "wap.eastmoney.com": "东方财富",
    "eastmoney.com": "东方财富",
    "news.smm.cn": "SMM上海有色网",
    "smm.cn": "SMM上海有色网",
    "zhibo.sina.com.cn": "新浪财经",
    "finance.sina.com.cn": "新浪财经",
    "news.sina.com.cn": "新浪财经",
    "sina.com.cn": "新浪财经",
    "cnstock.com": "上海证券报",
    "stcn.com": "证券时报",
    "yicai.com": "第一财经",
    "cls.cn": "财联社",
    "10jqka.com.cn": "同花顺",
    "ofweek.com": "OFweek",
}


def clean_source(s):
    """把来源统一成中文媒体名：域名 → 媒体名；已是中文名则原样保留。"""
    if not s:
        return "行业快讯"
    s = str(s).strip()
    if "://" in s:
        s = s.split("://", 1)[1]
    s = s.split("/")[0].strip().lower()
    if not s:
        return "行业快讯"
    if s in SOURCE_NAME_MAP:
        return SOURCE_NAME_MAP[s]
    if "." in s:
        base = s.split(".")[0]
        # 已知主域名简称
        for k, v in SOURCE_NAME_MAP.items():
            if k.startswith(base + ".") or k == base:
                return v
        return base
    return s


def js_syntax_ok(js_text):
    """用 node 做 JS 语法自检；node 不可用时退回括号/引号启发式检查。"""
    import subprocess
    import tempfile
    try:
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as tf:
            tf.write(js_text)
            tmp = tf.name
        r = subprocess.run(["node", "--check", tmp], capture_output=True, text=True, timeout=20)
        try:
            os.unlink(tmp)
        except OSError:
            pass
        if r.returncode == 0:
            return True
        print("   node --check 报错:", (r.stderr or "").strip()[:300])
        return False
    except FileNotFoundError:
        # 无 node：启发式检查（重复 var 声明 / 未闭合）
        import re as _re
        if _re.search(r"var\s+(\w+)\s*=\s*var\s+\1\s*=", js_text):
            return False
        return js_text.count("{") == js_text.count("}") and js_text.count("[") == js_text.count("]")


def build_js(upd, items):
    # ── 写盘前最终安全网（2026-11-05）────────────────────────────
    # 前面各通道（检索/快讯）都做过行情过滤，但词表/正则总有覆盖不到的表达。
    # 此处对最终条目再跑一次统一判定，命中行情的一律剔除并打印清单，
    # 确保「不要股票行情」是硬保证，而不是"各通道各自尽力"。
    # ⚠️ 只判定「标题」：impact/action 是 DeepSeek 生成的研判文本，
    #    其中出现"价格走高""创新高"等属正常产业表述，若一并判定会误杀。
    kept, dropped = [], []
    for it in items:
        if is_stock_quote(it.get("title", "")):
            dropped.append(it.get("title", "")[:40])
        else:
            kept.append(it)
    if dropped:
        print("   ⚠️ 写盘前安全网剔除行情类 %d 条:" % len(dropped))
        for d in dropped:
            print("      - %s" % d)
    else:
        print("   ✓ 写盘前安全网：未发现行情类条目")
    items = kept

    lines = []
    lines.append("/* 宏观/行业要闻 · 纯本周新事件版（Weekly News）· 由 macro_weekly_update.py 自动生成 */")
    lines.append("/* 生成时间: %s */" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M"))
    lines.append("")
    lines.append("var MACRO_UPDATE = " + json.dumps(upd, ensure_ascii=False, indent=2) + ";")
    lines.append("")
    lines.append("var MACRO_ITEMS = " + json.dumps(items, ensure_ascii=False, indent=2) + ";")
    lines.append("")
    return "\n".join(lines)


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true", help="写盘(默认 dry-run)")
    ap.add_argument("--to", choices=["demo", "macro"], default="demo")
    ap.add_argument("--queries", default="")
    ap.add_argument("--max-days", type=int, default=7)
    ap.add_argument("--window", type=int, default=1, help="卡片新鲜度窗口(天)，默认1=仅最新24h")
    ap.add_argument("--flash-hours", type=int, default=24, help="快讯流时间窗(小时)")
    ap.add_argument("--no-flash", action="store_true", help="禁用快讯流，仅用搜索索引")
    ap.add_argument("--no-llm", action="store_true", help="跳过 DeepSeek 分析(仅调试用)")
    args = ap.parse_args()

    api_key = load_env_key("TAVILY_API_KEY")
    queries = [q.strip() for q in args.queries.split("|") if q.strip()] or DEFAULT_QUERIES

    # ① 官方接口汇率
    rate = fetch_realtime_rate()
    print("① 官方接口·汇率:", rate)

    # ② 快讯流（实时源：过去 N 小时，带精确时间戳）
    flash = []
    if not args.no_flash:
        print("② 快讯流采集(近 %d 小时, 每源 %d 页)..." % (args.flash_hours, FLASH_PAGES))
        flash = fetch_flash_news(hours=args.flash_hours)
    else:
        print("② 快讯流采集: 已禁用(--no-flash)")

    # ③ 定向检索（补充深度报道；索引有滞后，故只作补充源）
    print("③ 定向检索(%d 组关键词, 最近 %d 天)..." % (len(queries), args.max_days))
    found = []
    for q in queries:
        try:
            res = tavily_search(q, api_key, max_days=args.max_days, domains=TRUSTED_DOMAINS)
            found.extend(res)
            print("   ✓ %s -> %d 条" % (q[:22], len(res)))
        except Exception as e:
            print("   ✗ %s -> %s" % (q[:22], e))
        time.sleep(1)
    found = [f for f in found if not is_stocky(f["title"])]   # 剔除股票行情
    found = [f for f in found if is_quality_news(f["title"], f.get("url",""), f.get("domain",""))]  # 剔除研报/目录/纯商品页
    # 产业链相关性门槛（2026-11-05：汽车大产业链全扩展）
    # 检索通道此前只有"去股票+质量过滤"，没有产业链相关性判断 ⇒ 会带进大量与
    # 集团业务无关的财经/社会新闻（如 2026-11-05 有 ~21 条与锂电产业链弱相关）。
    # 现复用与快讯通道一致的 _flash_hit（产业主体直接命中 / 宏观主体+实质内容+产业词），
    # 标题未命中再查内容摘要前 200 字兜底，确保卡片只留集团"汽车产业链(锂电+后市场)"相关。
    found = [f for f in found
             if _flash_hit(f["title"]) or _flash_hit((f.get("content") or "")[:200])]
    found = dedupe(found, by_topic=False)   # 此阶段只做标题去重；主题去重放到日期过滤之后，避免误杀
    print("   检索原始 %d 条, 去股票+去重+质量过滤后 %d 条" % (0, len(found)))

    # ④ 合并快讯流 + 搜索结果（快讯优先，搜索补深度）
    events = []
    for ev in flash:
        events.append({
            "title": ev["title"], "url": ev.get("url", ""),
            "domain": ev.get("source_name", "快讯"),
            "published_date": ev.get("published_date", ""),
            "content": ev.get("content", ""),
            "_flash": True, "_hhmm": ev.get("time_hhmm", ""),
        })
    for ev in found:
        events.append(ev)
    # 标题跨源去重（快讯与搜索可能指向同一事件）
    events = dedupe(events, by_topic=False)
    print("   合并后待处理 %d 条(快讯 %d + 检索 %d)" % (len(events), len(flash), len(found)))

    # ⑤ DeepSeek 分析 + 日期解析
    print("④ DeepSeek 分析 + 日期解析 %d 条事件..." % len(events))
    items = []
    for ev in events:
        if args.no_llm:
            ana = {"pestel": "经济", "impact": ev.get("content", "")[:120],
                   "action": "关注该事件对我司成本/需求的影响", "urgency": "medium"}
        else:
            ana = analyze_event(ev)
            if ana is None:
                continue
        # 快讯自带时间戳，日期可信；搜索结果需抓页面核验
        if ev.get("_flash"):
            ddate = ev.get("published_date", "")
            d = 0
        else:
            rd = resolve_date(ev, args.window)
            if rd is None:
                print("    ✗ 剔除(无近%d天日期):" % args.window, ev.get("title", "")[:36])
                continue
            ddate, d = rd
        # 标题：快讯流走专用清洗（剥引导语）；检索通道仍走原 clean_title（零回归）
        rule_t = clean_flash_title(ev["title"]) if ev.get("_flash") else clean_title(ev["title"])
        title_t = rule_t
        if is_low_value_title(rule_t):
            # 规则修不好的标题 → LLM 兜底改写（须通过原文一致性校验，否则回退规则版）
            ai_t = validate_ai_title(ana.get("title") or "", ev.get("content") or "")
            title_t = ai_t if ai_t else (rule_t or (ana.get("title") or "")[:40])
        items.append({
            "id": len(items) + 1, "type": "event", "pestel": ana["pestel"],
            "date": ddate, "days": d,
            "title": title_t, "url": ev.get("url", ""),
            "source": clean_source(ev.get("domain") or "行业检索"),
            "impact": ana["impact"], "action": ana["action"],
            "urgency": ana["urgency"],
            "meta": ("快讯流 · %s" % ev.get("_hhmm", "")) if ev.get("_flash")
                    else ("本周检索新事件 · %d天前" % d),
            "hhmm": ev.get("_hhmm", ""),
        })

    # ④ 新鲜度过滤 + 排序（已剔除无日期/超窗，此处兜底）
    items = [i for i in items if i["days"] <= args.window]
    # 主题级去重只作用于"搜索结果"（同一事件的深浅两版报道合并）；
    # 快讯流是彼此独立的新事件，合并会误杀 → 只按标题去重
    flash_items = [i for i in items if i.get("meta", "").startswith("快讯流")]
    search_items = [i for i in items if not i.get("meta", "").startswith("快讯流")]
    search_items = dedupe(search_items, by_topic=True)
    # 快讯流两两之间也做标题级去重：同一事件的【】版本+简版会并存（如"比亚迪香港合营"出现2次）
    flash_items = dedupe(flash_items, by_topic=False)
    items = flash_items + search_items
    # 合并后再做一次纯标题去重：搜索与快讯可能命中同一事件（分属不同子集，前面互不合并）
    items = dedupe(items, by_topic=False)
    # 统一按时间倒序：快讯用 HH:MM（最新在上），搜索结果无精确时间 → 沉底
    items.sort(key=lambda i: (i.get("hhmm") or "00:00"), reverse=True)

    session = datetime.datetime.now().strftime("%Y-%m-%d")
    # 下次更新：每日一次（次日同一时刻）
    _now = datetime.datetime.now()
    _next = _now + datetime.timedelta(days=1)
    _next_str = "%s %02d:%02d" % (_next.strftime("%m-%d"), _next.hour, _next.minute)
    upd = {
        "label": "宏观·行业要闻", "cadence": "每日更新", "schedule": "每日 08:30",
        "session": session, "lastUpdate": _now.strftime("%Y-%m-%d %H:%M"),
        "nextUpdate": _next_str, "eventCount": len(items),
        "filterWindow": args.window, "flashHours": args.flash_hours,
        "liveRate": ("人民币汇率 在岸 %.4f / 离岸 %.4f · 今日实时 %s"
                     % (rate["cny"], rate["cnh"], rate["time"]) if rate
                     else "人民币汇率 (今日实时)"),
        "chain": "快讯流(新浪7x24+东财，近%d小时) + Tavily检索 → 去股票/去重 → DeepSeek分析"
                 % args.flash_hours,
    }

    print("\n⑤ 结果: 卡内事件 %d 条 | 实时汇率 %s" % (len(items), upd["liveRate"]))
    for i in items[:20]:
        print("   [%s][%s] %s" % (i["pestel"], i.get("hhmm") or ("%d天前" % i["days"]),
                                  i["title"][:46]))

    if args.write:
        js = build_js(upd, items)
        path = OUT_REAL if args.to == "macro" else OUT_DEMO
        # 写盘前语法自检：防止生成非法 JS 导致页面脚本整体不执行（静默白屏/空卡片）
        if not js_syntax_ok(js):
            print("!! 生成内容 JS 语法非法，已中止写盘（避免覆盖出坏文件）")
            print(js[:400])
            raise SystemExit(2)
        with open(path, "w", encoding="utf-8") as f:
            f.write(js)
        print("已写盘:", path)


if __name__ == "__main__":
    main()
