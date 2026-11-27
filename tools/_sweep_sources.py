# -*- coding: utf-8 -*-
"""
[2026-11-27 新增] 热点新闻 URL 真源广搜 + 自动打分

流程（针对单条待修新闻）：
  1. 用多组「要素级查询变体」调东方财富站内搜索 API，收集候选 URL
  2. 过滤：优先未被限流的 host（finance./data./quote./news./hk.）
  3. 用 tools/_score_candidates.py 的同一套语义判定打分
  4. 输出 PASS 候选（按 recall 排序）+ 最佳候选

用法：python tools/_sweep_sources.py <topic_key>
"""
import importlib.util
import json
import sys
import time

_spec = importlib.util.spec_from_file_location('sc', 'tools/_score_candidates.py')
sc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sc)

_ft = importlib.util.spec_from_file_location('fts', 'tools/_find_true_source.py')
fts = importlib.util.module_from_spec(_ft)
_ft.loader.exec_module(fts)

GOOD_HOSTS = ('finance.eastmoney.com', 'data.eastmoney.com', 'quote.eastmoney.com',
              'news.eastmoney.com', 'hk.eastmoney.com', 'stock.10jqka.com.cn',
              'www.10jqka.com.cn', 'finance.sina.com.cn', 'vip.stock.finance.sina.com.cn',
              'www.cctv.com', 'news.cn', 'www.chinanews.com.cn', 'www.yicai.com',
              'www.stcn.com', 'news.cnstock.com', 'www.mrjjxw.com', 'www.cnpowder.com',
              'www.ipo123.com.cn', 'www.sinopecnews.com.cn', 'www.mps.gov.cn')

TOPICS = {
    'lihy_capacity': {
        'title': '2026年中国氢氧化锂产能约94万吨，四川江西合计占比78.4%',
        'must': ['94.0万吨', '47.2万吨', '78.4%'],
        'must_any': [['94.0万吨', '94万吨'], ['47.2万吨'], ['78.4%'], ['硫酸锂法']],
        'queries': ['氢氧化锂 产能 区域集聚 四川 江西', '2026年 中国氢氧化锂产能 万吨 占比',
                    '氢氧化锂 产能 94万吨 SMM 百川', '氢氧化锂 三元材料 产能 340万吨 全球',
                    '锂盐 产业链 周报 氢氧化锂 产能 分布'],
    },
    'dhx_autos': {
        'title': '2025年我国汽车保有量达3.66亿辆，制动液等刚需配套需求稳固',
        'must': ['3.66亿辆'],
        'must_any': [['3.66亿辆', '3.6611亿辆', '36611万辆'], ['制动液'], ['汽车保有量']],
        'queries': ['汽车保有量 3.66亿辆 制动液', '2025年末 全国汽车保有量 3.66亿辆',
                    '公安部 全国机动车保有量 汽车 亿辆 2025年底', '汽车保有量 制动液 防冻液 需求',
                    '我国汽车保有量 3.66亿 新能源汽车 渗透'],
    },
    'lhy_kunlun': {
        'title': '昆仑润滑为水泥行业提供系统化润滑方案，覆盖全流程产品矩阵',
        'must': ['昆仑润滑'],
        'must_any': [['昆仑润滑'], ['水泥'], ['齿轮油', '润滑脂', '液压油']],
        'queries': ['昆仑润滑 水泥行业', '昆仑润滑 水泥 磨辊 辊压机 润滑',
                    '昆仑润滑 从一滴油到一个系统', '中国石油 昆仑润滑 水泥 润滑方案',
                    '昆仑 水泥行业 全品类 160项 准入'],
    },
    'lhy_oil': {
        'title': '国际油价显著上涨，WTI突破85美元/桶、布伦特站上92美元',
        'must': ['WTI'],
        'must_any': [['WTI'], ['85美元', '布伦特', '92美元']],
        'queries': ['WTI 原油 突破85美元 布伦特 92美元', '国际油价 大涨 WTI 布伦特 原油',
                    'WTI 原油价格 上涨 布伦特 站上92美元'],
    },
    # ---- 备选条目（同一日早报池内，真源可验证）----
    'sjl_lihy_contract': {
        'title': '氢氧化锂期货合约规则公布：交割单位10吨，2027年5月1日起办理交割',
        'must': ['氢氧化锂'],
        'must_any': [['氢氧化锂'], ['交割'], ['10吨'], ['2027年5月1日', '5月1日']],
        'queries': ['氢氧化锂期货 合约规则 交割单位 10吨', '广期所 公布氢氧化锂期货 交割业务 有关事项',
                    '氢氧化锂期货 交割 2027年5月1日 办理', '氢氧化锂期货合约 上市 规则 交割'],
    },
    'dhx_antifreeze': {
        'title': '中国防冻液行业重点企业对比：抢抓新能源液冷发展机遇',
        'must': ['防冻液'],
        'must_any': [['防冻液'], ['液冷'], ['新能源']],
        'queries': ['防冻液 行业 重点企业 液冷 新能源 机遇', '防冻液 液冷 新能源汽车 渗透率',
                    '中国防冻液 头部企业 对比 产能', '汽车冷却液 防冻液 市场 液冷'],
    },
    'lhy_cl4': {
        'title': '润滑油公司率先完成新一代CL-4润滑油产品开发',
        'must': ['CL-4'],
        'must_any': [['CL-4'], ['润滑油']],
        'queries': ['润滑油公司 CL-4 润滑油 产品开发', '新一代 CL-4 汽轮机油 研发成功',
                    '昆仑 CL-4 燃气轮机油 机组', 'CL-4 润滑油 中国石油 开发'],
    },
    'dhx_vc': {
        'title': '2026维保报告：制动液、冷却液渗透率上行，配件需求转向故障驱动',
        'must': ['制动液'],
        'must_any': [['制动液'], ['维保', '渗透率'], ['冷却液']],
        'queries': ['2026 维保报告 制动液 冷却液 渗透率', '汽车维保 制动液 冷却液 需求 故障驱动',
                    '制动液 冷却液 渗透率 上行 配件', '汽车售后 维保 报告 2026'],
    },
    'sdmd_gem': {
        'title': '格林美上半年动力锂电池回收拆解量达3.1万吨，同比增长39%',
        'must': ['格林美'],
        'must_any': [['格林美'], ['3.1万吨'], ['拆解']],
        'queries': ['格林美 上半年 动力锂电池 回收拆解量 3.1万吨', '格林美 动力电池回收 拆解 同比增长39%',
                    '格林美 半年报 锂电池回收 拆解 2026'],
    },
    'felt_electrolyte': {
        'title': '10月国内电解液产量同比增长超50%，环比下降约2%',
        'must': ['电解液'],
        'must_any': [['电解液'], ['产量'], ['10月']],
        'queries': ['10月 电解液 产量 同比增长 50% 环比下降', '国内 电解液 产量 10月 同比 环比',
                    '电解液 产量 统计 10月 新能源', '电解液 出货量 10月 增长'],
    },
    'lpsd_licarbonate': {
        'title': '碳酸锂期货主力跌至8.26万元/吨创年内新低，三个月近乎腰斩',
        'must': ['碳酸锂'],
        'must_any': [['碳酸锂'], ['8.26万', '创年内新低'], ['腰斩', '三个月']],
        'queries': ['碳酸锂期货 主力 跌至 8.26万元 创年内新低', '碳酸锂 期货 三个月 近乎腰斩 8.26万',
                    '碳酸锂价格 创年内新低 2026年11月'],
    },
    'bych_reenergy': {
        'title': '重塑能源九江基地投产，年产2000套燃料电池系统',
        'must': ['重塑能源'],
        'must_any': [['重塑能源'], ['九江'], ['2000套', '燃料电池']],
        'queries': ['重塑能源 九江基地 投产 年产2000套 燃料电池系统', '重塑能源 燃料电池 基地 投产 2026',
                    '重塑能源 2000套 燃料电池'],
    },
    'bych_yuntao': {
        'title': '云韬氢能氢燃料电池上车量突破2000辆居全国首位',
        'must': ['云韬氢能'],
        'must_any': [['云韬氢能'], ['2000辆'], ['燃料电池']],
        'queries': ['云韬氢能 氢燃料电池 上车量 突破2000辆 全国首位', '云韬氢能 2000辆 上车',
                    '云韬氢能 燃料电池 2026'],
    },
    'kelan_urea': {
        'title': '尿素期货主力合约收涨1.98%报1754元/吨，现货价格回暖',
        'must': ['尿素'],
        'must_any': [['尿素'], ['1754'], ['1.98%']],
        'queries': ['尿素期货 主力合约 收涨 1.98% 报1754元/吨', '尿素期货 1754 现货价格 回暖',
                    '尿素 期货 收涨 2026年11月'],
    },
    'dhx_guangzhou': {
        'title': '第二十四届广州国际汽车展览会11月27日开幕',
        'must': ['广州'],
        'must_any': [['广州车展', '广州国际汽车展览会'], ['11月27日', '开幕'], ['115台', '1100', '1106台']],
        'queries': ['第二十四届广州国际汽车展览会11月27日开幕', '广州车展 开幕 11月27日 2026',
                    '广州国际汽车展览会 2026 开幕'],
    },
}


def host_ok(u):
    h = u.split('/')[2] if '://' in u else ''
    return any(h.endswith(x) for x in GOOD_HOSTS)


def main():
    key = sys.argv[1]
    spec = TOPICS[key]
    title = spec['title']
    must_any = spec.get('must_any') or []

    urls = []
    for q in spec['queries']:
        try:
            cands = fts.em_search(q)
        except Exception as e:
            print(f'  [搜索异常] {q}: {e}')
            cands = []
        for c in cands:
            if c['url'] not in urls:
                urls.append(c['url'])
        time.sleep(0.8)

    # 先测 host 是否被限流（取一个样本）
    ok_urls = [u for u in urls if host_ok(u)]
    print(f'候选 {len(urls)} 条，其中优先 host {len(ok_urls)} 条')

    scored = []
    for u in ok_urls:
        ok, det = sc.score(title, u, None)
        # 附加：must_any 分组命中
        grp = []
        if must_any:
            try:
                html = sc._fetch_text(u)
                bt = sc._body(html)
                for g in must_any:
                    grp.append(any(x in bt for x in g))
            except Exception:
                pass
        ghit = sum(grp)
        scored.append((ok, det, u, ghit, len(must_any)))
        print(f'  [{"PASS" if ok else "FAIL"}] grp={ghit}/{len(must_any)} {det}\n         {u}')
        time.sleep(1.0)

    scored.sort(key=lambda x: (x[0], x[3]), reverse=True)
    print('\n>>> 最佳候选:')
    for ok, det, u, ghit, gn in scored[:3]:
        print(f'   ok={ok} grp={ghit}/{gn} {u}')


if __name__ == '__main__':
    main()
