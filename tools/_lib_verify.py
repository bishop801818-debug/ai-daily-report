import os,sys,re,json
from html.parser import HTMLParser
os.environ.setdefault("PYTHONIOENCODING","utf-8")
BASE=r"D:/飞书下载/xiazai"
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
    p=T(); p.feed(open(os.path.join(BASE,fn),encoding='utf-8',errors='replace').read())
    r=p.rows
    return r[0] if r else [], r[1:] if r else []
def num(x):
    if x in (None,'','--','-'): return None
    s=str(x).replace(',','').strip('%')
    try: return float(s)
    except: return None

# 行业产量分规格(小表), 分企业产量分规格(大表), 行业产能, 分企业产能, 成本, 开工率
h1,d1=parse("down锂电池产量数据.xls")          # 行业产量分规格
h3,d3=parse("down锂电池产量数据 (1).xls")      # 分企业产量分规格
h2,d2=parse("down锂电池产能数据.xls")          # 行业产能
h4,d4=parse("down锂电池产能数据 (1).xls")      # 分企业产能
hc,dc=parse("down锂电池成本数据.xls")          # 成本
h5,d5=parse("down锂电池开工率.xls")            # 开工率

M="2026-10"; Mo="2026-09"
def month(r,di=1): return num(r[di]) if isinstance(num(r[di]),float) else str(r[di])

# 表1 行业产量分规格 2026-10
t1=[r for r in d1 if r[1]==M]
print("=== 表1 行业产量分规格 2026-10 ===")
for r in t1: print(" ",r[2],r[3],r[4])
print("  两规格合计:",sum(num(r[3]) for r in t1))

# 表2 行业总量(不分规格) 2026-10
cap2=[r for r in d2 if r[1]==M]
cap_val=num(cap2[0][3]) if cap2 else None
ind_sum=sum(num(r[3]) for r in t1)
print("\n=== 表2 行业总量 2026-10 ===")
print("  行业产量=Σ表1 =",ind_sum,"| 行业产能(产能数据.xls)=",cap_val,"| 利用率=", (ind_sum/cap_val if cap_val else None))
print("  源给的利用率? 核对:", [(r[2],r[3]) for r in cap2])

# 表3 分企业产量分规格 2026-10
t3=[r for r in d3 if r[1]==M]
print("\n=== 表3 分企业产量分规格 2026-10 行数:",len(t3),"===")
from collections import Counter
print("  规格计数:",dict(Counter(r[2] for r in t3)))
print("  企业数(去重):",len(set(r[3] for r in t3)))
print("  Σ分企业产量:",sum(num(r[4]) for r in t3),"  vs 表1合计",ind_sum)
# 三元/铁锂分别和 vs 表1
for sp in ['三元及数码','铁锂及其它动力']:
    s=sum(num(r[4]) for r in t3 if r[2]==sp)
    ref=next((num(r[3]) for r in t1 if r[2]==sp),None)
    print(f"  {sp}: Σ表3={s} vs 表1={ref}")

# 表4 分企业产能 2026-10
t4=[r for r in d4 if r[1]==M]
print("\n=== 表4 分企业产能 2026-10 行数:",len(t4),"===")
cap_sum=sum(num(r[3]) for r in t4)
print("  企业数:",len(t4),"| Σ产能:",cap_sum," vs 行业产能",cap_val)
cp4={r[2]:num(r[3]) for r in t4}
print("  产能利用率(产量/产能) vs 开工率.xls 对比:")
# 分企业产量(不分规格)=Σ表3该企业两规格; 开工率来自 d5
yield3={}
for r in t3: yield3[r[3]]=yield3.get(r[3],0)+num(r[4])
yield5={r[2]:num(r[4]) for r in d5 if r[1]==M}
n=0
for ent,cap in cp4.items():
    y=yield3.get(ent)
    util=(y/cap) if (y is not None and cap) else None
    src=yield5.get(ent)
    if util is not None and src is not None:
        diff=round(util*100-src,2)
    else: diff=None
    if n<8 or diff is not None and abs(diff or 0)>5:
        print(f"   {ent}: 产量{y} 产能{cap} 利用率(算)={util and round(util*100,1)}% 开工率(源)={src}% diff={diff}")
    n+=1
print("   ... (共",len(cp4),"家,只列前8/deviation>5)")

print("\n=== 成本数据(hc列,仅参考不在前4表):",h1[1:] if False else "skip","===")
