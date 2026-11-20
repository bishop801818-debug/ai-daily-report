# -*- coding: utf-8 -*-
"""锂电池产业链排产(全链路表 tbl7rik8M3HiKG5b)导入: 解析 1.xlsx → 写入 Base 2026-11 期。
结构: 环节(电池/正极/负极/隔膜/电解液) + 匿名企业(公司N) + 当期(10月)/下期(11月规划) + 环比 + 价格。
字段: 当期铁锂产量=C 当期三元产量=D 当期其他产量=E | 下期铁锂规划=F 下期三元规划=G 下期其他规划=H | 环比=I 当期价格=J 下期价格预计=K 备注=L
用法: python tools/_lib_sync_chain.py [--apply]
"""
import os,sys,re,json,subprocess
from collections import OrderedDict
os.environ.setdefault("PYTHONIOENCODING","utf-8")
APP='--apply' in sys.argv
BASE_TOK="IZGpbJue9astXisueQ3clEyCnec"
TID="tbl7rik8M3HiKG5b"
LARK="C:/Users/1/.workbuddy/binaries/node/cli-connector-packages/lark-cli.cmd"
XLSX=r"C:/Users/1/Downloads/1.xlsx"
D="2026-11"  # 新一期: 当期10月 / 下期11月

def run(args,inp=None):
    r=subprocess.run([LARK]+args,capture_output=True,text=True,encoding='utf-8',errors='replace')
    out=(r.stdout or '')+(r.stderr or '')
    try: return json.loads(out)
    except: return out

# ---- 解析 xlsx ----
import zipfile
z=zipfile.ZipFile(XLSX)
xml=z.read("xl/worksheets/sheet2.xml").decode("utf-8","replace")
rows=re.findall(r'<row[^>]*>(.*?)</row>', xml, re.S)
def cell(seg,ref):
    m=re.search(r'<c r="%s"[^>]*>(.*?)</c>'%re.escape(ref),seg,re.S)
    if not m: return None
    body=m.group(1)
    v=re.search(r'<v>(.*?)</v>',body,re.S)
    isv=re.search(r'<is>.*?<t[^>]*>(.*?)</t>.*?</is>',body,re.S)
    return (isv.group(1) if isv else v.group(1)) if (isv or v) else None
def norm_huan(a):
    for h in ["电池","正极","负极","隔膜","电解液"]:
        if h in a: return h
    return None
skip=("（Gwh","(Gwh","（吨","(吨","（万平","(万平","*重要说明")
data=[]; cur=None
for i in range(3,len(rows)):
    no=i+1
    a=cell(rows[i],f"A{no}"); b=cell(rows[i],f"B{no}")
    h=norm_huan(a) if a else None
    if h: cur=h
    if not b or any(w in b for w in skip): continue
    V={c:cell(rows[i],f"{c}{no}") for c in "ABCDEFGHIJKL"}
    data.append((cur,b,V))
def cv(x):
    if x in ('/','/ ',None,''): return None
    return x
def fnum(x):
    if x in ('/','/ ',None,''): return None
    s=str(x).replace(',','').strip()
    try: return float(s)
    except: return None
def pct(x):
    if x in ('/','/ ',None,''): return None
    s=str(x).strip().rstrip('%')
    try: return round(float(s)/100.0,6)
    except: return None

UNIT={"电池":["GWh"],"正极":["吨"],"负极":["吨"],"隔膜":["万平"],"电解液":["吨"]}
KOU={"电池":"当期/下期列：铁锂、三元、其他","正极":"当期/下期列：铁锂、三元、钴酸锂",
     "负极":"仅一列产量（吨）","隔膜":"当期/下期列：湿法、干法（万平）","电解液":"仅一列产量（吨）"}

payload=[]
for huan,b,V in data:
    rec={
        "环节":[huan], "环节企业":f"{huan}-{b}", "企业简称":b, "数据月份":D,
        "单位":UNIT[huan], "口径说明":KOU[huan],
        "当期铁锂产量":fnum(V['C']), "当期三元产量":fnum(V['D']), "当期其他产量":fnum(V['E']),
        "下期铁锂规划":fnum(V['F']), "下期三元规划":fnum(V['G']), "下期其他规划":fnum(V['H']),
        "环比":pct(V['I']), "当期价格":cv(V['J']), "下期价格预计":cv(V['K']), "备注":cv(V['L']),
    }
    payload.append(rec)

# 幂等: 数据月份+环节企业
manf=run(["base","+record-list","--base-token",BASE_TOK,"--table-id",TID,"--limit","2000","--format","ndjson","--output","_sources/lib_battery/chk_chain.ndjson","--overwrite","--as","user"])
rf=(manf.get("data",{}) or {}).get("record_file") if isinstance(manf,dict) else None
if not rf: rf="_sources/lib_battery/chk_chain.ndjson"
ex=set()
if os.path.exists(rf):
    for line in open(rf,encoding="utf-8"):
        line=line.strip()
        if not line: continue
        r=json.loads(line)
        if str(r.get("数据月份") or "")==D:
            ex.add(str(r.get("环节企业") or "").strip())
new=[r for r in payload if r["环节企业"] not in ex]

print(f"解析 {len(data)} 条 | 目标表 2026-11 已有 {len(ex)} 条 | 待新增 {len(new)} 条")
for r in new:
    print(json.dumps(r,ensure_ascii=False))
print(f"\n待新增合计: {len(new)}")

if APP and new:
    jf="_sources/lib_battery/_w_chain.json"
    json.dump({"create_records":new},open(jf,"w",encoding="utf-8"),ensure_ascii=False)
    out=run(["base","+record-batch-create","--base-token",BASE_TOK,"--table-id",TID,"--json",f"@{jf}","--as","user"])
    print("写入:",str(out)[:200])
    os.remove(jf)
    print("DONE apply")
elif APP:
    print("无新增，跳过")
else:
    print("\n(未 --apply，仅出计划)")
