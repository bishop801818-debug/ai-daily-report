# -*- coding: utf-8 -*-
"""电池排产预测表(tblsRRePiO9OV7rX) 同步到中台: 从 Base 权威源 rb_batt_pred.ndjson
提取全部期记录 → 同步 ROOT + embedded 的 all_data.json + embedded_data.js → dist 副本。
幂等: 该表整表按 Base 最新镜像替换。字段格式: 价格补 '元/Wh' 单位, 日期 ISO→'YYYY-MM-DD 00:00:00'。
用法: python tools/_lib_sync_battpred_all.py [--noop]
"""
import os, sys, json, re
from datetime import datetime
os.environ.setdefault("PYTHONIOENCODING","utf-8")
ROOT=r"D:/trae/AI Daily report"
SRC=os.path.join(ROOT,"_sources","lib_battery","rb_batt_pred.ndjson")
NAME="电池排产预测"
NOOP="--noop" in sys.argv

all_targets=[
    ("ROOT_all", os.path.join(ROOT,"lib_battery_all_data.json")),
    ("emb_all",  os.path.join(ROOT,"embedded","lib_battery_all_data.json")),
    ("dist_all", os.path.join(ROOT,"dist-miaoda-test","lib_battery_all_data.json")),
]
js_targets=[os.path.join(ROOT,"lib_battery_embedded_data.js"),
            os.path.join(ROOT,"embedded","lib_battery_embedded_data.js"),
            os.path.join(ROOT,"dist-miaoda-test","lib_battery_embedded_data.js")]

def to_date(v):
    return re.sub(r'T00:00:00.*$',' 00:00:00', v) if (isinstance(v,str) and 'T' in v) else v

def fmt_unit(v):
    if v is None or v=='自用': return v
    s=str(v)
    return s+'元/Wh' if not s.endswith('元/Wh') else s

# 读 Base 权威源 (整表镜像)
recs=[]
for line in open(SRC,encoding="utf-8"):
    line=line.strip()
    if not line: continue
    r=json.loads(line); r.pop("record_id",None)
    r["日期"]=to_date(r.get("日期"))
    if "铁锂价格预测（元/wh）" in r: r["铁锂价格预测（元/wh）"]=fmt_unit(r["铁锂价格预测（元/wh）"])
    if "三元价格预测（元/wh）" in r: r["三元价格预测（元/wh）"]=fmt_unit(r["三元价格预测（元/wh）"])
    recs.append(r)
print(f"Base 电池排产预测 全量 {len(recs)} 条")
from collections import Counter
print("月份分布:",dict(sorted(Counter(norm(str(r.get('日期') or '')) for r in recs).items())) if False else "")

def norm(v):
    m=re.search(r'(\d{4})[-年](\d{1,2})',str(v))
    return (m.group(1)+'-'+m.group(2).zfill(2)) if m else str(v)

print("月份分布:",dict(sorted(Counter(norm(r.get('日期')) for r in recs).items())))

ts=datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def update_all(path):
    if not os.path.exists(path): print(f"[skip] {path}"); return
    d=json.load(open(path,encoding="utf-8"))
    found=False
    for t in d["tables"]:
        if t.get("table_name")==NAME:
            t["data"]=recs; t["row_count"]=len(recs); found=True
    if not found: print(f"!! 未找到目标表 {path}"); return
    d["update_time"]=ts
    if not NOOP:
        with open(path,"w",encoding="utf-8",newline="") as f: json.dump(d,f,ensure_ascii=False,indent=2)
        print(f"写 {os.path.basename(os.path.dirname(path)) or path} all_data {len(recs)} 条")

def update_js(path):
    if not os.path.exists(path): print(f"[skip] {path}"); return
    s=open(path,encoding="utf-8").read()
    inner=s
    if inner.startswith("const EMBEDDED_DATA"):
        inner=inner[len("const EMBEDDED_DATA"):].lstrip()
        if inner.startswith("="): inner=inner[1:].lstrip()
    if inner.rstrip().endswith(";"): inner=inner.rstrip()[:-1]
    d=json.loads(inner)
    found=False
    for t in d["tables"]:
        if t.get("table_name")==NAME:
            t["data"]=recs; t["row_count"]=len(recs); found=True
    if not found: print(f"!! js 未找到目标表 {path}"); return
    d["update_time"]=ts
    js="const EMBEDDED_DATA = "+json.dumps(d,ensure_ascii=False,indent=2)+";"
    if not NOOP:
        with open(path,"w",encoding="utf-8",newline="") as f: f.write(js)
        print(f"写 {os.path.dirname(path)} js {len(recs)} 条")

for tag,path in all_targets: update_all(path)
for path in js_targets: update_js(path)
print("DONE")
