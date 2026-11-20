# -*- coding: utf-8 -*-
"""锂电池产业链排产(全链路)表 同步到中台 embedded: 从 Base 权威源 rb_chain.ndjson
提取 2026-11 期记录 → 替换 all_data.json + embedded_data.js 中该表同月份(半幂等, 镜像Base)。"""
import os, sys, json
from datetime import datetime
os.environ.setdefault("PYTHONIOENCODING","utf-8")
ROOT=r"D:/trae/AI Daily report"
JSON=os.path.join(ROOT,"embedded","lib_battery_all_data.json")
JS=os.path.join(ROOT,"embedded","lib_battery_embedded_data.js")
SRC=os.path.join(ROOT,"_sources","lib_battery","rb_chain.ndjson")
NAME="锂电池产业链排产（全链路）"
D="2026-11"
NOOP="--noop" in sys.argv

# 读 Base 权威源
recs=[]
for line in open(SRC,encoding="utf-8"):
    line=line.strip()
    if not line: continue
    r=json.loads(line); r.pop("record_id",None)
    recs.append(r)
newrows=[r for r in recs if str(r.get("数据月份"))==D]
print(f"Base 2026-11 期共 {len(newrows)} 条")

d=json.load(open(JSON,encoding="utf-8"))
found=False
for t in d["tables"]:
    if t.get("table_name")==NAME:
        # 移除该表现存的 2026-11 (幂等), 其余月份保留
        old=[r for r in t["data"] if str(r.get("数据月份"))!=D]
        rows=newrows+[r for r in old if str(r.get("数据月份"))!=D]
        # 保序: 新月份排在历史前(维持原文件风格), 与原文件顺序一致
        t["data"]=newrows+old
        t["row_count"]=len(t["data"])
        found=True
        print(f"表[{NAME}] {t.get('row_count',len(t['data']))}) -> {len(t['data'])} 条 (2026-11新增{len(newrows)}, 历史保留{len(old)})")
if not found:
    print("!! 未找到目标表"); sys.exit(1)

d["update_time"]=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
if NOOP:
    print("[NOOP] 不写文件"); sys.exit(0)
with open(JSON,"w",encoding="utf-8",newline="") as f:
    json.dump(d,f,ensure_ascii=False,indent=2)
js="const EMBEDDED_DATA = "+json.dumps(d,ensure_ascii=False,indent=2)+";"
with open(JS,"w",encoding="utf-8",newline="") as f:
    f.write(js)
print("写",JSON); print("写",JS); print("DONE")
