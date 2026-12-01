# -*- coding: utf-8 -*-
"""电池排产预测表(tblsRRePiO9OV7rX) 完整导入管道 —— 每期复用入口。

背景: 数据源(如桌面 11月.xlsx/12月.xlsx)电池环节用"公司1~7"占位命名,
     实为可推断的实名企业。本脚本固化 MAPPING 推断表 + 完整流程:
     解析文件电池 → 映射实名 → 写 Base(幂等) → 三副本同步 → md5 一致性校验。

用法示例(本期为2026-12期: 当期11月文件+下期12月文件):
  python tools/_lib_battpred_import_all.py --month 2026-12 \
      --x11 "C:/Users/1/Desktop/11月.xlsx" --x12 "C:/Users/1/Desktop/12月.xlsx" [--apply]

  --month  新一期, YYYY-MM (写入 Base 的"数据期")
  --x11    当期文件 (表头如 "11月铁锂产量规划预估"), 电池行: 环A,企业B,铁锂C,三元D,其他E,价格F
  --x12    下期文件 (下期规划)
  --apply  省略则仅 dry-run 出计划; 带 --apply 才写 Base 并同步三副本

字段说明(电池环节列序): 0环节 1企业 2铁锂 3三元 4其他 5价格
价格解析: '铁锂模组0.56元/wh，三元模组0.7元/wh' → (0.56, 0.7); '自用' 原样保留。
"""
import os, sys, json, subprocess, re
os.environ.setdefault("PYTHONIOENCODING","utf-8")
APP='--apply' in sys.argv

BASE_TOK="IZGpbJue9astXisueQ3clEyCnec"
TID="tblsRRePiO9OV7rX"
LARK="C:/Users/1/.workbuddy/binaries/node/cli-connector-packages/lark-cli.cmd"
ROOT=r"D:/trae/AI Daily report"

def arg(name, default=None):
    for i,a in enumerate(sys.argv):
        if a==name and i+1<len(sys.argv): return sys.argv[i+1]
    return default
MONTH   = arg("--month", "2026-12")
X11     = arg("--x11")
X12     = arg("--x12")
if not X11 and not X12:
    X11=r"C:/Users/1/Desktop/11月.xlsx"; X12=r"C:/Users/1/Desktop/12.xlsx"
D=MONTH

# ============ 🔴 核心推断表 (固化, 更新到新一期时如名单变化须核对) ============
# 依据: Base 中 9/10/11 月铁锂排产量级从大到小排序与文件"公司N"排序严格一致。
# 若不适用(如企业名单变化), 先跑 dry-run 对比排序再改此表。
MAPPING = {
    "公司1":"宁德时代",
    "公司2":"比亚迪",
    "公司3":"国轩高科",
    "公司4":"蜂巢能源",
    "公司5":"亿纬锂能",
    "公司7":"中创新航",
}

import openpyxl

def run(args):
    r=subprocess.run([LARK]+args,capture_output=True,text=True,encoding='utf-8',errors='replace')
    out=(r.stdout or '')+(r.stderr or '')
    try: return json.loads(out)
    except: return out

def read_battery(fn):
    """返回 dict[占位] = (铁锂, 三元, 其他, 价格文本)"""
    wb=openpyxl.load_workbook(fn, data_only=True)
    ws=wb[wb.sheetnames[0]]
    out={}; cur_sec=''
    for i,row in enumerate(ws.iter_rows(values_only=True),1):
        if i<3: continue
        cells=[None if c is None else c for c in row]
        a=str(cells[0]).strip() if cells[0] else ''
        b=str(cells[1]).strip() if cells[1] else ''
        if a.startswith('电池'): cur_sec='电池'
        elif a.startswith('正极'): cur_sec='正极'
        if cur_sec!='电池': continue
        b=b.replace('\n','')
        m=re.match(r'(公司\d+)', b)
        if not m: continue
        comp=m.group(1)
        def v(i):
            x=cells[i] if i<len(cells) else None
            if x is None or str(x).strip() in ('','/'): return None
            return float(str(x).replace(',','').strip())
        fl,sy,qt=v(2),v(3),v(4)
        pr=str(cells[5]).strip() if len(cells)>5 and cells[5] else ''
        out[comp]=(fl,sy,qt,pr)
    return out

def price(text):
    if not text: return (None,None)
    def find(kw):
        m=re.search(re.escape(kw)+r'\s*([0-9.]+)', text)
        return float(m.group(1)) if m else None
    return find('铁锂模组'), find('三元模组')

if not os.path.exists(X11): X11=None
if not os.path.exists(X12): X12=None
m11=read_battery(X11) if X11 else {}
m12=read_battery(X12) if X12 else {}
print("当期文件:", X11, "→", m11)
print("下期文件:", X12, "→", m12)

# ===== 月份推导 =====
# x11 文件 = 当月(如"11月铁锂产量") → 月份 = MONTH-1
# x12 文件 = 下期/规划月(如"12月...") → 月份 = MONTH (最新期, 参数 --month)
def prev_month(m):
    y=int(m[:4]); mo=int(m[5:7])
    py,pm = (y-1,12) if mo==1 else (y,mo-1)
    return "%04d-%02d"%(py,pm)
M11 = prev_month(MONTH)   # x11 → 当月
M12 = MONTH               # x12 → 最新期

payload=[]
for comp, real in MAPPING.items():
    fl1,sy1,qt1,p1 = m11.get(comp,(None,None,None,''))
    fl2,sy2,qt2,p2 = m12.get(comp,(None,None,None,''))
    pr_final = p2 if p2 else p1   # 价格优先最新期(x12)
    flp,syp = price(pr_final) if pr_final else (None,None)
    if real=='比亚迪':
        if pr_final in ('', '自用'): flp,syp='自用','自用'
    # —— x11 当月记录
    if fl1 is not None or sy1 is not None:
        payload.append({
            "企业名称":real,"日期":"%s-01T00:00:00.000+08:00"%M11,
            "铁锂排产（GWh）":fl1,"三元排产（GWh）":sy1,"钴酸锂排产（GWh）":None,
            "铁锂价格预测（元/wh）":flp,"三元价格预测（元/wh）":syp,
        })
    # —— x12 最新期记录
    if fl2 is not None or sy2 is not None:
        payload.append({
            "企业名称":real,"日期":"%s-01T00:00:00.000+08:00"%M12,
            "铁锂排产（GWh）":fl2,"三元排产（GWh）":sy2,"钴酸锂排产（GWh）":None,
            "铁锂价格预测（元/wh）":flp,"三元价格预测（元/wh）":syp,
        })

# 幂等: 已存在(日期,企业)则跳过
manf=run(["base","+record-list","--base-token",BASE_TOK,"--table-id",TID,"--limit","2000","--format","ndjson","--output",os.path.join(ROOT,"_sources","lib_battery","rb_batt_pred_chk.ndjson"),"--overwrite","--as","user"])
rf=(manf.get("data",{}) or {}).get("record_file") if isinstance(manf,dict) else None
if not rf: rf=os.path.join(ROOT,"_sources","lib_battery","rb_batt_pred_chk.ndjson")
ex=set()
if os.path.exists(rf):
    for line in open(rf,encoding="utf-8"):
        line=line.strip()
        if not line: continue
        r=json.loads(line)
        dt=str(r.get("日期") or "")[:7]
        if dt in (M11, M12):
            ex.add((dt,str(r.get("企业名称") or "").strip()))
new=[r for r in payload if (r["日期"][:7], str(r["企业名称"]).strip()) not in ex]

print(f"\n已存在{len(ex)}条组合 | 待新增{len(new)}条 (写 {sorted(set(r['日期'][:7] for r in payload))})")
for r in new: print(r.get('企业名称'), r.get('日期','')[:10], '铁锂=',r.get('铁锂排产（GWh）'))

if APP and new:
    jf=os.path.join(ROOT,"_w_batt_pred_w.json")
    json.dump({"create_records":new},open(jf,"w",encoding="utf-8"),ensure_ascii=False)
    out=run(["base","+record-batch-create","--base-token",BASE_TOK,"--table-id",TID,"--json",f"@{jf}","--as","user"])
    print("写入:",str(out)[:160]); os.remove(jf)
    # 三副本同步
    import subprocess as sp
    r=sp.run([sys.executable, os.path.join(ROOT,"tools","_lib_sync_battpred_all.py")],capture_output=True,text=True,encoding='utf-8',errors='replace')
    print(r.stdout); print(r.stderr[-400:] if r.stderr else "")
    print("DONE apply (已同步三副本)")
elif APP:
    print("无新增，跳过")
else:
    print("\n(未 --apply，仅出计划)")
