# -*- coding: utf-8 -*-
"""锂电池库 embedded 同步: 将 Base 中 销量/出口/装机量/装机量-分企业(表4-7) 的 2026-10
记录转换为中台历史形态(数值化百分比/去字段空格/日期格式化)后增量插入 all_data.json + embedded_data.js。
表8-11 不处理(LFP/三元Base无10月; 排产预测中台已10月; 产业链排产特殊)。
用法: python tools/_lib_sync_other8.py [--noop]
"""
import os, sys, json, re
from datetime import datetime
os.environ.setdefault("PYTHONIOENCODING","utf-8")
ROOT=r"D:/trae/AI Daily report"
JSON=os.path.join(ROOT,"embedded","lib_battery_all_data.json")
JS=os.path.join(ROOT,"embedded","lib_battery_embedded_data.js")
SRC=os.path.join(ROOT,"_sources","lib_battery")
NOOP="--noop" in sys.argv
D="2026-10"

# 表名 -> Base chk ndjson tag
SYNC={"锂电池行业销量":("tbl4OMGCPQcISMBo","cvt_sales"),
      "锂电池出口":("tblkOkXCyi1XorZR","cvt_export"),
      "锂电池装机量":("tblM6vOpghRCwyhm","cvt_install"),
      "锂电池装机量-分企业":("tblyYaMy2MQzBIfu","cvt_install_comp")}

def pct_to_num(s):
    """'12.9%'->0.129, '+9.57%'->0.0957, '-0.93'->-0.93, 数值直返"""
    if s is None: return s
    if isinstance(s,(int,float)): return float(s)
    s=str(s).strip()
    if s=='': return None
    neg = s.startswith('-')
    s2 = s.lstrip('+-')
    if s2.endswith('%'):
        try: return round(float(s2[:-1])/100.0,6)
        except: return s
    try: return float(s2)*-1 if neg else float(s2)
    except: return s

def clean_field(k):
    """去字段名首尾空格"""
    return k.strip()

def to_date(v):
    if isinstance(v,str) and 'T' in v:
        return re.sub(r'T00:00:00.*$',' 00:00:00',v)
    return v

# 各表字段转换器: (字段选择与值转换)
def cvt_sales(r):
    keep=["日期","规格","销量（GWh）","当月占比（%）","环比","同比"]
    out={}
    for k in keep:
        if k in r: out[k]= to_date(r[k]) if k=="日期" else r[k]
    return out
def cvt_export(r):
    keep=["日期","规格","出口量","占比","环比","同比"]
    out={}
    for k in keep:
        if k in r: out[k]= to_date(r[k]) if k=="日期" else r[k]
    return out
# 装机量: 字段去空格 + 百分比列数值化
INSTALL_PCT=["三元占比","三元同比","三元环比","装车量同比","装车量环比","铁锂占比","铁锂同比","铁锂环比"]
INSTALL_NUMKEYS=["动力电池装车量","三元装车量","铁锂装车量"]
def cvt_install(r):
    out={}
    for k,v in r.items():
        k=clean_field(k)
        if k in("record_id","字段 1","字段 2","父记录"): continue
        if k=="日期": out["日期"]=to_date(v)
        elif k in INSTALL_PCT: out[k]=pct_to_num(v)
        else: out[k]=v
    return out
# 装机量-分企业
INSTCOMP_PCT=["占比","同比","环比"]
def cvt_install_comp(r):
    out={}
    for k,v in r.items():
        k=clean_field(k)
        if k in("record_id",): continue
        if k=="日期": out["日期"]=to_date(v)
        elif k in INSTCOMP_PCT: out[k]=pct_to_num(v)
        elif k in("与上月\n占比变化",): out[k]=pct_to_num(v)
        else: out[k]=v
    return out

CVT={"锂电池行业销量":cvt_sales,"锂电池出口":cvt_export,
     "锂电池装机量":cvt_install,"锂电池装机量-分企业":cvt_install_comp}

def load_oct(tid):
    fp=os.path.join(SRC,f"chk_{tid}.ndjson")
    recs=[]
    for line in open(fp,encoding="utf-8"):
        line=line.strip()
        if not line: continue
        r=json.loads(line); r.pop("record_id",None)
        if str(r.get("日期") or "").startswith(D): recs.append(r)
    return recs

d=json.load(open(JSON,encoding="utf-8"))
report=[]
new_tables=[]
for t in d["tables"]:
    name=t.get("table_name")
    if name not in SYNC:
        new_tables.append(t); continue
    tid,key=SYNC[name]
    base=load_oct(tid)
    newrows=[CVT[name](r) for r in base]
    # 移除旧的2026-10(幂等), 并入2026-10到历史前
    old=[r for r in t["data"] if not str(r.get("日期") or "").startswith(D)]
    rows=newrows+old
    new_tables.append({"table_name":name,"sheet_name":t.get("sheet_name",name),
                       "data":rows,"row_count":len(rows)})
    report.append((name,len(old)+len(newrows),len(newrows),len(old)))
    # 打印转换后样例核对
    if newrows and not NOOP or (newrows and NOOP):
        print(f"  {name}: 历史{len(old)} -> 合{len(old)+len(newrows)} (+{len(newrows)}@2026-10)")
        print(f"    转样例: {json.dumps(newrows[0],ensure_ascii=False)[:220]}")

d["update_time"]=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
d["source"]="飞书 Base IZGpbJue9astXisueQ3clEyCnec (锂电池行业数据库)"
d["tables"]=new_tables
if NOOP:
    print("\n[NOOP] 不写文件"); sys.exit(0)
with open(JSON,"w",encoding="utf-8",newline="") as f:
    json.dump(d,f,ensure_ascii=False,indent=2)
js="const EMBEDDED_DATA = "+json.dumps(d,ensure_ascii=False,indent=2)+";"
with open(JS,"w",encoding="utf-8",newline="") as f:
    f.write(js)
print("写",JSON); print("写",JS,f"({len(js):,}B)"); print("DONE")
