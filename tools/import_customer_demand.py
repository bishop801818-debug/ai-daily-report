#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
客户需求监控实证底表 -> public.json (demand/events/signals) 导入管道 (Pilot)
=====================================================================
数据源: 《龙蟠客户需求监控_LGES亿纬_实证事件底表_V0.1》.xlsx (10个Sheet, 37事件/27来源/12案例)
  - 01_事件证据(37) -> events[]
  - 02_来源台账(27) -> sources[]
  - 08_待核清单     -> signals[] (risk 待核信号)
  - 00_概览         -> meta (研究窗口/样本规模/边界, 只读元信息)
  - 04_识别规则(R01-R11)/05_回溯案例/06_合同口径/07_字段字典/09_信源 -> 规则库/测试用例(不入生产UI)
目标: customer_intelligence/data/public.json (供 customer_hub_test.html 的需求监控视图消费)

方法论红线(龙蟠客户需求监控方法论 V1.0):
  1. 事实与推断分离: events.factualSummary 只放原文事实, impactHypothesis 放推断, counterEvidence 放反证
  2. 严格分层/分时: 集团/法人/工厂/产品不跨层; 首次公开日/发生日/适用期间不互相替代
  3. 不填模拟值: 底表缺失的 MD 字段(三状态轴/预警/化学体系/证据强度) -> 'pending'/null, 界面显示"待核/未覆盖"
  4. 保留原始事件 ID 与来源 ID, 不依赖 Excel 行号作为长期主键
  5. 0 / null / 否定 必须分开 (not_disclosed / not_collected / inaccessible / ambiguous)

用法:
  python import_customer_demand.py <底表.xlsx> --dry          # 只预览不写
  python import_customer_demand.py <底表.xlsx> --write        # 合并写回 public.json
  python import_customer_demand.py <底表.csv 或 .json> ...     # 兼容 CSV/JSON 输入
依赖: 仅 Python 标准库 (zipfile+xml 解析 xlsx), 无需第三方
"""
import os, sys, io, json, re, zipfile, argparse, copy
from xml.etree import ElementTree as ET
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

NS = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main',
      'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUBLIC_JSON = os.path.join(ROOT, "customer_intelligence", "data", "public.json")

# MD 6.1: 底表 10 个 Sheet 的标准化列头候选 (模糊匹配用)
SHEET_COL = {
    "01_事件证据": {},
    "02_来源台账": {},
    "08_待核清单": {},
}

# ============ xlsx 解析(标准库) ============
def parse_xlsx(path):
    z = zipfile.ZipFile(path)
    shared = []
    if 'xl/sharedStrings.xml' in z.namelist():
        root = ET.fromstring(z.read('xl/sharedStrings.xml'))
        for si in root.findall('m:si', NS):
            shared.append(''.join(t.text or '' for t in si.iter('{%s}t' % NS['m'])))
    wb = ET.fromstring(z.read('xl/workbook.xml'))
    rels = ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
    relmap = {rel.get('Id'): rel.get('Target') for rel in rels.findall('{%s}Relationship' % NS['r'])}
    sheets = []
    for sh in wb.find('m:sheets', NS):
        sheets.append((sh.get('name'), relmap.get(sh.get('{%s}id' % NS['r']))))
    out = {}
    for name, rel in sheets:
        p = 'xl/' + rel.lstrip('/')
        if p not in z.namelist():
            continue
        root = ET.fromstring(z.read(p))
        rows = []
        for row in root.iter('{%s}row' % NS['m']):
            vals = []
            for c in row.findall('m:c', NS):
                t = c.get('t')
                v = c.find('m:v', NS)
                val = ''
                if v is not None:
                    if t == 's':
                        idx = int(v.text)
                        val = shared[idx] if idx < len(shared) else ''
                    elif t == 'inlineStr':
                        is_ = c.find('m:is', NS)
                        if is_ is not None:
                            val = ''.join(x.text or '' for x in is_.iter('{%s}t' % NS['m']))
                    else:
                        val = v.text or ''
                vals.append(val)
            rows.append(vals)
        out[name] = rows
    return out

def parse_csv(path):
    import csv
    with open(path, encoding='utf-8-sig') as f:
        return {"sheet": list(csv.reader(f))}

def read_input(path):
    if path.lower().endswith('.xlsx'):
        return parse_xlsx(path)
    if path.lower().endswith('.csv'):
        return parse_csv(path)
    raise ValueError("仅支持 .xlsx/.csv 输入")

# ============ 通用工具 ============
def norm(s):
    if s is None: return ""
    return str(s).strip().replace("\u3000", " ")

def col_index(headers, *cands):
    """模糊匹配列头, 返回首个命中列索引; 支持候选取别名列表."""
    def clean(x):
        x = norm(x).lower()
        x = re.sub(r'[\s_\-（）()]', '', x)
        return x
    hc = [clean(h) for h in headers]
    for cand in cands:
        cc = clean(cand)
        for i, h in enumerate(hc):
            if cc in h or h in cc:
                return i
    return None

def safe_date(v):
    """把 yyyy-mm-dd / yyyy/m/d / 20260918 等转成 yyyy-mm-dd, 无法识别返回 None."""
    s = norm(v)
    if not s: return None
    m = re.match(r'^(\d{4})[-/](\d{1,2})[-/](\d{1,2})', s)
    if m:
        y, mo, d = m.groups()
        return f"{y}-{int(mo):02d}-{int(d):02d}"
    m = re.match(r'^(\d{4})(\d{2})(\d{2})$', s)
    if m:
        return f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
    return None

def first_num(v):
    m = re.search(r'-?\d+(\.\d+)?', norm(v))
    return float(m.group(0)) if m else None

# ============ MD 枚举(以前端 data_provider/app.js 中文枚举为事实标准) ============
DIR_VALS = ['增长','收缩','结构转移','区域迁移','暂未见方向性变化','证据不足']
STAGE_VALS = ['战略','框架','订单','项目建设','试产','量产','爬坡','采购','发货','验收','延期','取消','未知']
REL_VALS = ['已供货','已有长协未兑现','认证或准入待核','潜在需求','暂无可见关联','未知']
CHEM_VALS = ['LFP','NMC','未知']
AP_VALS = ['P0','P1','P2']
ES_VALS = ['A','B','C']

# 归一: MD英文/中文别名 -> 前端中文枚举
_ENUM_ALIAS = {
    # A 需求方向
    '增长':'增长','growth':'增长','上升':'增长','up':'增长','increase':'增长','增':'增长','positive':'增长',
    '收缩':'收缩','decline':'收缩','下降':'收缩','down':'收缩','decrease':'收缩','减':'收缩','negative':'收缩',
    '结构转移':'结构转移','structural_shift':'结构转移','结构':'结构转移','shift':'结构转移',
    '区域迁移':'区域迁移','move':'区域迁移','迁移':'区域迁移','regional':'区域迁移',
    '暂未见方向性变化':'暂未见方向性变化','flat':'暂未见方向性变化','平稳':'暂未见方向性变化','stable':'暂未见方向性变化','无方向':'暂未见方向性变化',
    '证据不足':'证据不足','insufficient_evidence':'证据不足','不足':'证据不足','unk':'证据不足','unknown':'证据不足',
    'potential_growth':'增长','潜在增长':'增长','可能增长':'增长','potential':'潜在需求',
    # B 兑现阶段
    '战略':'战略','strategy':'战略',
    '框架':'框架','framework':'框架','frm':'框架','moU':'框架','mou':'框架','协议':'框架',
    '订单':'订单','order':'订单','ord':'订单','合同':'订单','签约':'订单','signed_contract':'订单',
    '项目建设':'项目建设','building':'项目建设','construction':'项目建设','con':'项目建设','建设':'项目建设','建厂':'项目建设','投产':'项目建设',
    '试产':'试产','trial':'试产','pilot':'试产',
    '量产':'量产','mass_production':'量产','量产爬坡':'量产','scale':'量产','sm':'量产','sop':'量产',
    '爬坡':'爬坡','ramping':'爬坡','ramp':'爬坡',
    '采购':'采购','procurement':'采购','procure':'采购',
    '发货':'发货','delivery':'发货','ship':'发货','supply':'发货','供货':'发货',
    '验收':'验收','acceptance':'验收',
    '延期':'延期','delay':'延期','deferred':'延期','cancel':'取消','取消':'取消','终止':'取消',
    '未知':'未知',
    # C 龙蟠关联
    '已供货':'已供货','supplying':'已供货','supply':'已供货','供货中':'已供货',
    '已有长协未兑现':'已有长协未兑现','long_term_contract':'已有长协未兑现','longterm':'已有长协未兑现','长协':'已有长协未兑现','contract':'已有长协未兑现','长协未兑现':'已有长协未兑现',
    '认证或准入待核':'认证或准入待核','qualifying':'认证或准入待核','qual':'认证或准入待核','认证':'认证或准入待核','准入':'认证或准入待核',
    '潜在需求':'潜在需求','potential_unverified':'潜在需求','potential':'潜在需求','潜在':'潜在需求','unverified':'潜在需求',
    '暂无可见关联':'暂无可见关联','unrelated':'暂无可见关联','none':'暂无可见关联','无关联':'暂无可见关联',
    # 化学体系
    'lfp':'LFP','磷酸铁锂':'LFP','LFP':'LFP','nmc':'NMC','三元':'NMC','NMC':'NMC','lmo':'NMC','锰酸锂':'NMC',
    '未知':'未知','unknown':'未知','na':'未知',
}

def pick_enum(v, allowed, kind=''):
    """把底表取值(中/英)归一为前端中文/枚举;无法识别返回 None(待核)."""
    s = norm(v)
    if not s: return None
    # 直接命中
    if s in allowed: return s
    # P/A级
    m = re.search(r'[Pp][012]', s)
    if m and m.group(0).upper() in allowed: return m.group(0).upper()
    m = re.search(r'\b[ABC]\b', s)
    if m and m.group(0) in allowed: return m.group(0)
    # 别名归一
    key = s.lower().replace('\u3000','').replace(' ','').replace('_','')
    for k, v2 in _ENUM_ALIAS.items():
        if key == k.replace('_','').lower():
            return v2 if v2 in allowed else None
    # 包含式
    if any(x in s for x in ['证据不足','不足']):
        if '证据不足' in allowed: return '证据不足'
    if '潜在' in s:
        if '潜在需求' in allowed and kind=='rel': return '潜在需求'
        if '暂未见' in s and '暂未见方向性变化' in allowed: return '暂未见方向性变化'
    return None

# 客户名 -> 既有 company id (LGES/亿纬 试点)
CUSTOMER_COMPANY = {
    'lges':'co-99aedd044187','lg新能源':'co-99aedd044187','lg':'co-99aedd044187','lg新能源科技':'co-99aedd044187',
    '亿纬':'co-f0818cd4a041','亿纬锂能':'co-f0818cd4a041','eve':'co-f0818cd4a041',
}
def resolve_company(name, extra_map):
    s = norm(name).lower()
    if s in extra_map: return extra_map[s]
    for k, v in CUSTOMER_COMPANY.items():
        if s == k or (k in s and len(k) >= 2):
            return v
    return None  # 未知客户 -> 需在 extra_map 指定

# 事件分类 (MD R01-R11 / 默认)
def event_category(event_type, title):
    s = norm(event_type).lower()
    if 'r01' in s or '订单' in s or '协议' in s: return 'contract'
    if 'r02' in s or '产能' in s or '基地' in s or '工厂' in s: return 'capacity'
    if 'r03' in s or '项目' in s or 'state' in s: return 'project'
    if 'r04' in s or '指标' in s: return 'metric'
    if 'r11' in s or '预警' in s: return 'alert'
    # 依据标题兜底
    t = norm(title)
    if '订单' in t or '框架' in t or '合同' in t or '供货' in t: return 'contract'
    if '产能' in t or '投产' in t or '基地' in t or '建厂' in t: return 'capacity'
    return 'operation'

# ============ Sheet -> 结构 ============
def parse_events(rows, extra_map):
    """01_事件证据 -> events[]"""
    headers = [norm(x) for x in rows[0]]
    events = []
    for r in rows[1:]:
        if not any(norm(x) for x in r): continue
        def g(*cands):
            i = col_index(headers, *cands)
            return norm(r[i]) if i is not None and i < len(r) else ""
        eid = g('event_id','事件ID','事件编号','id')
        cname = g('customer_group','客户','客户集团','客户名','company')
        title = g('title','事件标题','标题','事件')
        fact = g('fact','事实','事实文本','factual_summary','事件事实','factualSummary')
        event_type = g('event_type','事件类型','规则','rule','R01','R11','type')
        if not (eid or title or fact): continue
        cid = resolve_company(cname, extra_map)
        ev = {
            "id": eid or ("eve-%s" % re.sub(r'\W','',(title or 'ev')[:8]).lower()),
            "companyIds": [cid] if cid else [],
            "divisionIds": [],
            "category": event_category(event_type, title),
            "title": title,
            "factualSummary": fact.replace("\n", " ").strip(),
            "eventDate": safe_date(g('event_occurred_date','实际发生日','发生日期','eventDate','实际发生日期')),
            "publishedAt": safe_date(g('first_public_date','首次公开日','披露日期','公开日期','publishedAt','发布日期')) or safe_date(g('date','日期')),
            "periodEnd": safe_date(g('metric_period_end','期间截止','适用期间至','periodEnd','适用期间')),
            "impactHypothesis": g('claim','推断','判断','impact_hypothesis','impactHypothesis','结论'),
            "counterEvidence": g('counter_evidence','反证','限制','counterEvidence','反证与限制'),
            "evidenceStatus": 'pending',
            "sourceIds": [],
            "lastReviewedAt": None,
            # MD 6.3 扩展
            "demandDirection": pick_enum(g('demand_direction','需求方向','需求','demandDirection'), DIR_VALS, 'dir'),
            "realizationStage": pick_enum(g('realization_stage','兑现阶段','阶段','stage','realizationStage'), STAGE_VALS, 'stage'),
            "longpanRelation": pick_enum(g('longpan_relation','龙蟠关联','龙蟠关系','longpanRelation'), REL_VALS, 'rel'),
            "alertPriority": pick_enum(g('alert_priority','预警级别','预警','alertPriority','优先级'), AP_VALS),
            "evidenceStrength": pick_enum(g('evidence_quality','证据强度','evidenceStrength','证据等级'), ES_VALS),
            "chemistry": pick_enum(g('chemistry','化学体系','chemistry'), CHEM_VALS),
            "claimStrength": g('claim_strength','推断强度','claimStrength'),
            "missingFields": [],
            "reviewStatus": norm(g('review_status','复核状态','reviewStatus')) or 'pending',
            "metricPeriod": norm(g('metric_period','适用期间','metric_period','期间')),
            "legalEntity": norm(g('legal_entity','法人','法律主体','legal_entity')),
            "plantId": norm(g('plant_id','基地','工厂','plant_id')) or None,
            "productApplication": norm(g('product_application','应用','下游应用','productApplication')) or None,
        }
        # 解析 metrics (event_metrics) — 尝试多列
        metrics = []
        for pref in ('framework_total','2027_commitment','2028_2031_reserved','total','volume','value'):
            v = g(pref)
            if v:
                metrics.append({"name": pref, "value": first_num(v), "unit": "", "value_kind": ""})
        if metrics: ev["metrics"] = metrics
        # sourceIds 由来源列拆分
        src = g('source_ids','来源','来源ID','source_ids','source')
        if src:
            ev["sourceIds"] = re.split(r'[,，;；\s]+', src)
        events.append(ev)
    return events

def parse_sources(rows):
    """02_来源台账 -> sources[]"""
    if not rows or len(rows) < 2: return []
    headers = [norm(x) for x in rows[0]]
    out = []
    for r in rows[1:]:
        if not any(norm(x) for x in r): continue
        def g(*cands):
            i = col_index(headers, *cands)
            return norm(r[i]) if i is not None and i < len(r) else ""
        sid = g('source_id','来源ID','id','source')
        title = g('title','标题','来源标题')
        url = g('url','链接','URL','原文链接')
        pub = g('publisher','发布主体','来源方','publisher')
        pa = safe_date(g('publishedAt','发布日期','发布时间','published_at','发布日期'))
        if not (sid or title or url): continue
        out.append({
            "id": sid or ("src-%s" % re.sub(r'\W','',(title or '')[:8]).lower()),
            "title": title,
            "url": url,
            "publisher": pub,
            "publishedAt": pa,
            "retrievedAt": None,
            "sourceType": norm(g('source_type','来源类型','sourceType')) or 'web',
            "evidenceLevel": norm(g('evidence_level','证据等级','evidenceLevel')) or None,
            "reviewStatus": norm(g('review_status','核验状态','reviewStatus')) or 'pending',
        })
    return out

def parse_signals(rows, extra_map):
    """08_待核清单 -> signals[] (risk 待核信号)"""
    if not rows or len(rows) < 2: return []
    headers = [norm(x) for x in rows[0]]
    out = []
    for r in rows[1:]:
        if not any(norm(x) for x in r): continue
        def g(*cands):
            i = col_index(headers, *cands)
            return norm(r[i]) if i is not None and i < len(r) else ""
        q = g('question','问题','待核事项','事项','issue','question')
        if not q: continue
        cid = resolve_company(g('customer','客户','company','客户集团'), extra_map)
        out.append({
            "id": "sig-%s" % re.sub(r'\W','',(q[:8]).lower()),
            "companyId": cid or None,
            "type": "risk",  # 待核清单均为不确定性风险
            "title": q[:120],
            "detail": g('detail','详情','说明','note') or q,
            "direction": "unknown",
            "status": "open",  # 待核 -> open
            "evidenceIds": [],
            "createdAt": None,
            "reason": "来自底表08_待核清单, 尚无公开证据, 不得假设已解决",
        })
    return out

def parse_meta(rows):
    """00_概览 -> meta 增量"""
    out = {}
    if not rows: return out
    for r in rows:
        cells = [norm(x) for x in r]
        if len(cells) >= 2 and cells[0]:
            key = cells[0]
            val = cells[1]
            out[key] = val
    return out

# ============ 主流程 ============
def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input", help="实证底表 .xlsx/.csv 路径")
    ap.add_argument("--dry", action="store_true", help="只预览不写回")
    ap.add_argument("--write", action="store_true", help="合并写回 public.json")
    ap.add_argument("--company-map", default="", help="额外客户映射 JSON: {\"客户名\":\"co-id\"}")
    ap.add_argument("--backup", action="store_true", help="写回前备份 public.json 到 _archive/versions/")
    ap.add_argument("--target", default="", help="指定输出 JSON 路径(默认 public.json; 测试用)")
    args = ap.parse_args()

    extra_map = {}
    if args.company_map:
        try:
            extra_map = json.loads(args.company_map)
        except Exception as e:
            print(f"⚠ company-map 解析失败: {e}")

    print(f"== 读取底表: {args.input}")
    sheets = read_input(args.input)
    sheet_names = list(sheets.keys())
    print(f"   含 {len(sheet_names)} 个 sheet: {sheet_names}")

    # 按 sheet 名定位
    def find_sheet(prefixes):
        for nm in sheet_names:
            for p in prefixes:
                if p in nm:
                    return sheets[nm]
        return None

    def sniff(rows, kind):
        """按表头嗅探 sheet 类型 (单sheet/csv 时用)"""
        if not rows: return False
        hd = ''.join(norm(x).lower() for x in rows[0])
        if kind == 'events':
            return any(k in hd for k in ['event_id','fact','事件标题','factual'])
        if kind == 'sources':
            return any(k in hd for k in ['source_id','来源','url','publisher'])
        if kind == 'signals':
            return any(k in hd for k in ['question','问题','待核'])
        if kind == 'meta':
            return any(k in hd for k in ['研究窗口','样本规模','使用边界'])
        return False

    ev_rows = find_sheet(['01_事件','事件证据'])
    src_rows = find_sheet(['02_来源','来源台账'])
    sig_rows = find_sheet(['08_待核','待核清单'])
    meta_rows = find_sheet(['00_概览','概览'])
    # 未找到时按表头嗅探剩余 sheet
    used = set()
    if ev_rows is None:
        for nm, r in sheets.items():
            if sniff(r, 'events'): ev_rows = r; used.add(nm); break
    if src_rows is None:
        for nm, r in sheets.items():
            if nm not in used and sniff(r, 'sources'): src_rows = r; used.add(nm); break
    if sig_rows is None:
        for nm, r in sheets.items():
            if nm not in used and sniff(r, 'signals'): sig_rows = r; used.add(nm); break
    if meta_rows is None:
        for nm, r in sheets.items():
            if nm not in used and sniff(r, 'meta'): meta_rows = r; break

    events = parse_events(ev_rows, extra_map) if ev_rows else []
    sources = parse_sources(src_rows) if src_rows else []
    signals = parse_signals(sig_rows, extra_map) if sig_rows else []
    meta = parse_meta(meta_rows) if meta_rows else {}

    print(f"\n== 解析结果 ==")
    print(f"   events    : {len(events)} 条")
    for e in events[:5]:
        print(f"     - id={e['id']} | 公司={e['companyIds']} | {e['title'][:30]} | 方向={e['demandDirection']} 阶段={e['realizationStage']} 关联={e['longpanRelation']} 预警={e['alertPriority']}")
    print(f"   sources   : {len(sources)} 条")
    print(f"   signals   : {len(signals)} 条")
    print(f"   meta      : {len(meta)} 项")

    # 未匹配客户检查
    unmapped = set()
    for e in events:
        if not e["companyIds"] and e["title"].strip():
            unmapped.add(e["title"][:20])
    if unmapped:
        print(f"\n⚠ {len(unmapped)} 条事件未匹配到既有客户(需 --company-map 指定,否则 companyIds 为空)")

    # 校验 (6.4: 缺失值语义; 枚举白名单)
    issues = []
    for e in events:
        if e["companyIds"] and not e["publishedAt"]:
            issues.append(f"事件 {e['id']} 缺首次公开日(分时红线)")
        if e["evidenceStrength"] and e["evidenceStrength"] not in ES_VALS:
            issues.append(f"事件 {e['id']} evidenceStrength 非法: {e['evidenceStrength']}")
    if issues:
        print("\n== 校验问题 ==")
        for x in issues: print("   ⚠", x)
    else:
        print("\n== 校验: 通过 ==")

    if args.dry:
        print("\n== dry 模式: 未写回 ==")
        return

    if not args.write:
        print("\n== 未指定 --write, 仅预览。加 --write 写回 ==")
        return

    # ---- 合并写回 public.json ----
    target = args.target or PUBLIC_JSON
    pub = json.load(open(target, encoding="utf-8"))
    if args.backup:
        bdir = os.path.join(ROOT, "_archive", "versions", "customer_demand_import")
        os.makedirs(bdir, exist_ok=True)
        bp = os.path.join(bdir, "public_backup_%s.json" % (re.sub(r'\D','',__import__('datetime').datetime.now().isoformat())[:15]))
        with open(bp, "w", encoding="utf-8") as f:
            json.dump(pub, f, ensure_ascii=False, indent=1)
        print(f"   已备份: {bp}")

    # 防重复: 按 id 去重合并
    old_ids = {x["id"] for x in pub.get("events", [])}
    new_events = [e for e in events if e["id"] not in old_ids]
    src_ids_old = {x["id"] for x in pub.get("sources", [])}
    new_sources = [s for s in sources if s["id"] not in src_ids_old]
    sig_ids_old = {x["id"] for x in pub.get("signals", [])}
    new_signals = [s for s in signals if s["id"] not in sig_ids_old]

    pub.setdefault("events", []).extend(new_events)
    pub.setdefault("sources", []).extend(new_sources)
    pub.setdefault("signals", []).extend(new_signals)
    pub.setdefault("meta", {}).setdefault("demand", {})
    if meta:
        pub["meta"]["demand"].update({"research_window": meta.get("研究窗口"), "sample": meta.get("样本规模"), "boundary": meta.get("使用边界")})

    with open(target, "w", encoding="utf-8") as f:
        json.dump(pub, f, ensure_ascii=False, indent=1)
    print(f"\n== 写回完成 ==")
    print(f"   新增 events: {len(new_events)} (现共 {len(pub['events'])})")
    print(f"   新增 sources: {len(new_sources)} (现共 {len(pub['sources'])})")
    print(f"   新增 signals: {len(new_signals)} (现共 {len(pub['signals'])})")

if __name__ == "__main__":
    main()
