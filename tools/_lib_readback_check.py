import os,json
os.environ.setdefault("PYTHONIOENCODING","utf-8")
def load(tag):
    out=[]
    for line in open(f"_sources/lib_battery/rb_{tag}.ndjson",encoding="utf-8"):
        line=line.strip()
        if line: out.append(json.loads(line))
    return out
def num(x):
    if x in (None,"","-"): return None
    return float(str(x).replace(",",""))
t1=load("t1"); t2=load("t2"); t3=load("t3"); t4=load("t4")
o1=[r for r in t1 if r["日期"][:7]=="2026-10"]
o2=[r for r in t2 if r["日期"][:7]=="2026-10"]
o3=[r for r in t3 if r["日期"][:7]=="2026-10"]
o4=[r for r in t4 if r["日期"][:7]=="2026-10"]
print("条数: t1=%d(expected2) t2=%d(1) t3=%d(45) t4=%d(29)"%(len(o1),len(o2),len(o3),len(o4)))
# 表1
t1sum=sum(num(r["产量（GWh）"]) for r in o1)
print("表1 Σ产量=%.2f | 三元30.92?=%s 铁锂248.65?=%s"%(t1sum,
    o1[0]["产量（GWh）"]==30.92, o1[1]["产量（GWh）"]==248.65))
# 表2
r2=o2[0]
calc_util=r2["产量（GWh）"]/r2["产能（GWh）"]
print("表2 产量=%.2f(Σ表1=%s) 产能=%s 利用率=%.5f(读回%s) 一致=%s"%(
    r2["产量（GWh）"],t1sum,r2["产能（GWh）"],calc_util,r2["产能利用率"],abs(calc_util-num(r2["产能利用率"]))<1e-4))
# 表3
t3sum=sum(num(r["产量（GWh）"]) for r in o3)
print("表3 Σ分企业产量=%.4f vs 表1 %.2f | diff=%.4f"% (t3sum,t1sum,t3sum-t1sum))
# 表4 产量lookup vs 表3分企业合计
y3={}
for r in o3: y3[r["企业名称"]]=y3.get(r["企业名称"],0)+num(r["产量（GWh）"])
mismatch=0
t4cap=0
for r in o4:
    t4cap+=num(r["产能（GWh）"])
    p4=num(r["产量（GWh）"]) or 0
    p3=y3.get(r["企业名称"],0)
    if abs(p4-p3)>1e-6:
        mismatch+=1
        print("  LOOKUP差异:",r["企业名称"],"表4=",p4,"表3Σ=",p3)
    # 利用率校验
    cu=r["产量（GWh）"]/r["产能（GWh）"] if r["产能（GWh）"] else None
    rb=num(r["产能利用率"])
    if cu and rb and abs(cu-rb)>1e-4:
        print("  利用率差异:",r["企业名称"],"算=",round(cu,5),"读回=",rb)
print("表4 Σ产能=%.2f vs 表2 行业产能=%s | lookup不匹配数=%s"% (t4cap,r2["产能（GWh）"],mismatch))
print("表3 环比/同比非空 check: 环比非空%d/45 同比非空%d/45"%(sum(1 for r in o3 if r.get("环比") is not None),sum(1 for r in o3 if r.get("同比") is not None)))
