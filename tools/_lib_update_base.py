import os,sys,re,json,subprocess,math
from html.parser import HTMLParser
from datetime import datetime, timezone, timedelta
os.environ.setdefault("PYTHONIOENCODING","utf-8")

BASE_SRC=r"D:/飞书下载/xiazai"
BASE_TOK="IZGpbJue9astXisueQ3clEyCnec"
LARK="C:/Users/1/.workbuddy/binaries/node/cli-connector-packages/lark-cli.cmd"
APP={'_apply':False}
if '--apply' in sys.argv: APP['_apply']=True

def run(args,inp=None):
    r=subprocess.run([LARK]+args, capture_output=True, text=True, encoding='utf-8', errors='replace')
    out=(r.stdout or '')+(r.stderr or '')
    try: return json.loads(out)
    except: return out

class T(HTMLParser):
    def __init__(self): super().__init__(); self.rows=[]; self.cur=None; self.cell=None
    def handle_starttag(self,tag,attrs):
        if tag=='tr': self.cur=[]
        elif tag in ('td','th'): self.cell=[]
    def handle_endtag(self,tag):
        if tag in ('td','th') and self.cell is not None and self.cur is not None:
            self.cur.append(re.sub(r'\s+',' ',''.join(self.cell)).strip()); self.cell=None
        elif tag=='tr' and self.cur is not None:
            if any(self.cur): self.rows.append(self.cur)
            self.cur=None
    def handle_data(self,d):
        if self.cell is not None: self.cell.append(d)
def parse(fn):
    p=T(); p.feed(open(os.path.join(BASE_SRC,fn),encoding='utf-8',errors='replace').read())
    return p.rows[0] if p.rows else [], p.rows[1:] if p.rows else []
def num(x):
    if x in (None,'','--','-'): return None
    s=str(x).replace(',','').strip()
    try: return float(s)
    except: return None

hd1,d1=parse("down锂电池产量数据.xls")           # 行业产量分规格
hd3,d3=parse("down锂电池产量数据 (1).xls")        # 分企业产量分规格
hd2,d2=parse("down锂电池产能数据.xls")            # 行业产能
hd4,d4=parse("down锂电池产能数据 (1).xls")        # 分企业产能
M="2026-10"

def ms(date_str="2026-10-01"):
    dt=datetime.strptime(date_str,"%Y-%m-%d")
    return int(dt.replace(tzinfo=timezone(timedelta(hours=8))).timestamp()*1000)
DATE_MS=ms("2026-10-01")

# ---- 构造4表 payload(只有可写字段) ----
# 表1 行业产量分规格
t1=[{"日期":DATE_MS,"规格":r[2],"产量（GWh）":num(r[3])} for r in d1 if r[1]==M]
# 表2 行业总量
ind_sum=sum(x["产量（GWh）"] for x in t1)
cap2=num(next((r[3] for r in d2 if r[1]==M),None))
t2=[{"日期":DATE_MS,"产量（GWh）":ind_sum,"产能（GWh）":cap2}]
# 表3 分企业产量分规格
t3=[{"日期":DATE_MS,"企业名称":r[3],"规格":r[2],"产量（GWh）":num(r[4])} for r in d3 if r[1]==M]
# 表4 分企业产能(只写 企业/日期/产能)
t4=[{"日期":DATE_MS,"企业名称":r[2],"产能（GWh）":num(r[3])} for r in d4 if r[1]==M]

PLAN={"tblonrXZ8pjH9tvu":("锂电池行业产量（分规格）",t1),
      "tbl0rjlKO4VUNoKF":("锂电池行业产量产能（不分规格）",t2),
      "tblrMGMi6j2u6T88":("锂电池分企业产量（分规格）",t3),
      "tblnx00LwJbn4Vgi":("锂电池分企业产量产能（不分规格）",t4)}

# ---- 幂等：读现有关键字过滤 ----
def read_keys(tid,keyfields):
    manf=run(["base","+record-list","--base-token",BASE_TOK,"--table-id",tid,"--limit","2000","--format","ndjson","--output",f"_sources/lib_battery/_pre_{tid}.ndjson","--overwrite","--as","user"])
    rf=None
    if isinstance(manf,dict): rf=(manf.get("data",{}) or {}).get("record_file") or manf.get("record_file")
    if not rf: rf=f"_sources/lib_battery/_pre_{tid}.ndjson"
    keys=set()
    if os.path.exists(rf):
        for line in open(rf,encoding="utf-8"):
            line=line.strip()
            if not line: continue
            r=json.loads(line)
            dt=str(r.get("日期") or "")[:7].replace("T"," ")
            if dt!="2026-10": 
                continue
            keys.add(tuple(str(r.get(k) or "").strip() for k in keyfields))
    return keys

def dedup(payload,keyfields):
    existing=read_keys_tid(payload[0][0],keyfields)
    # payload 结构改: 传 tid
    pass

TIDS=list(PLAN.keys())
def existing_keys(tid,keyfields):
    manf=run(["base","+record-list","--base-token",BASE_TOK,"--table-id",tid,"--limit","2000","--format","ndjson","--output",f"_sources/lib_battery/_pre_{tid}.ndjson","--overwrite","--as","user"])
    rf=None
    if isinstance(manf,dict): rf=(manf.get("data",{}) or {}).get("record_file") or manf.get("record_file")
    if not rf: rf=f"_sources/lib_battery/_pre_{tid}.ndjson"
    keys=set()
    if os.path.exists(rf):
        for line in open(rf,encoding="utf-8"):
            line=line.strip()
            if not line: continue
            try:r=json.loads(line)
            except:continue
            dt=str(r.get("日期") or "")[:7]
            if dt!="2026-10": continue
            keys.add(tuple(str(r.get(k) or "").strip() for k in keyfields))
    return keys

# 幂等过滤
PLAN_FINAL={}
for tid,(name,rows) in PLAN.items():
    if tid=="tblonrXZ8pjH9tvu": kf=["日期","规格"]
    elif tid=="tbl0rjlKO4VUNoKF": kf=["日期"]
    elif tid=="tblrMGMi6j2u6T88": kf=["日期","企业名称","规格"]
    else: kf=["日期","企业名称"]
    ex=existing_keys(tid,kf)
    new=[r for r in rows if tuple(str(r.get(k) or "").strip() for k in kf) not in ex]
    PLAN_FINAL[tid]=(name,new)

print("===== DRY-RUN 计划 =====")
for tid,(name,rows) in PLAN_FINAL.items():
    print(f"[{tid}] {name}: 待新增 {len(rows)} 条")
print("\n明细(截断):")
for tid,(name,rows) in PLAN_FINAL.items():
    print(f"\n### {name} ({len(rows)})")
    for r in rows[:5]: print("  ",json.dumps(r,ensure_ascii=False))
    if len(rows)>5: print("   ...")

if APP["_apply"]:
    print("\n===== APPLY: 写入 Base =====")
    for tid,(name,rows) in PLAN_FINAL.items():
        if not rows: continue
        # 分批 ≤100
        for i in range(0,len(rows),100):
            batch=rows[i:i+100]
            jf=f"_sources/lib_battery/_w_{tid}_{i}.json"
            json.dump({"create_records":batch},open(jf,"w",encoding="utf-8"),ensure_ascii=False)
            out=run(["base","+record-batch-create","--base-token",BASE_TOK,"--table-id",tid,"--json",f"@{jf}","--as","user"])
            print(f"   {name} 批{i//100}: {str(out)[:120]}")
            os.remove(jf)
    print("DONE apply")
else:
    print("\n(未 --apply，仅出计划)")
