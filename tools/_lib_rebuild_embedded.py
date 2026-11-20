# -*- coding: utf-8 -*-
"""锂电池库 embedded 增量更新: 从 Base 前4表全量取 2026-10 记录, 插入现有 JSON/JS。
仅动前4表; 历史行原样保留(不引入 diff); 4-11 表不动。
字段类型/格式对齐该表历史形态。日期 'YYYY-MM-DD 00:00:00'。
用法: python tools/_lib_rebuild_embedded.py [--noop]
"""
import os, sys, json, re
from datetime import datetime
os.environ.setdefault("PYTHONIOENCODING","utf-8")
ROOT=r"D:/trae/AI Daily report"
JSON=os.path.join(ROOT,"embedded","lib_battery_all_data.json")
JS=os.path.join(ROOT,"embedded","lib_battery_embedded_data.js")
SRC=os.path.join(ROOT,"_sources","lib_battery")
NOOP = "--noop" in sys.argv
TAGS={"t1":"锂电池行业产量（分规格）","t2":"锂电池行业产量产能（不分规格）",
      "t3":"锂电池分企业产量（分规格）","t4":"锂电池分企业产量产能（不分规格）"}
D="2026-10"

def coerce(v):
    if v is None or isinstance(v,bool): return v
    if isinstance(v,(int,float)): return v
    if not isinstance(v,str): return v
    s=v.strip()
    if s=='': return v
    if s.endswith('%') or 'T' in s: return v
    try:
        f=float(s)
        return int(f) if (f.is_integer() and abs(f)<1e15) else f
    except: return v
def to_date(v):
    return re.sub(r'T00:00:00.*$',' 00:00:00', v) if (isinstance(v,str) and 'T' in v) else v

def load_oct(tag):
    fp=os.path.join(SRC,f"rb_{tag}.ndjson")
    recs=[]
    for line in open(fp,encoding="utf-8"):
        line=line.strip()
        if not line: continue
        r=json.loads(line)
        r.pop("record_id",None)
        if str(r.get("日期") or "").startswith(D):
            recs.append(r)
    return recs

d=json.load(open(JSON,encoding="utf-8"))
new_tables=[]; report=[]
for t in d["tables"]:
    name=t.get("table_name"); tag=None
    for tg,nm in TAGS.items():
        if nm==name: tag=tg; break
    if tag is None:
        new_tables.append(t); continue
    old=t["data"]
    # 移除旧 2026-10 (防重复/幂等)
    old=[r for r in old if not str(r.get("日期") or "").startswith(D)]
    newrecs=[]
    for r in load_oct(tag):
        o={}
        # 顺序: 与历史行 key 顺序尽量一致, 但 json 不在乎; 按 Base 记录顺序
        for k,v in r.items():
            if k=="日期": o["日期"]=to_date(v)
            else: o[k]=coerce(v)
        newrecs.append(o)
    # 表4 产量保持字符串(历史为字符串"0.15"); 表4产能利用率/环比/同比 coerce 已数值化(历史数值)
    rows=newrecs+old  # 2026-10 在前
    new_tables.append({"table_name":name,"sheet_name":t.get("sheet_name",name),
                       "data":rows,"row_count":len(rows)})
    report.append((name,len(old)+len(newrecs),len(newrecs)))

d["update_time"]=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
d["source"]="飞书 Base IZGpbJue9astXisueQ3clEyCnec (锂电池行业数据库)"
d["tables"]=new_tables

if NOOP:
    print("[NOOP] 计划增量:"); 
    for n,after,add in report: print(f"  {n}: ->{after} (+{add}@2026-10)")
    sys.exit(0)

with open(JSON,"w",encoding="utf-8",newline="") as f:
    json.dump(d,f,ensure_ascii=False,indent=2)
js='const EMBEDDED_DATA = '+json.dumps(d,ensure_ascii=False,indent=2)+';'
with open(JS,"w",encoding="utf-8",newline="") as f:
    f.write(js)
print("写",JSON); print("写",JS,f"({len(js):,}B)")
print("DONE")
