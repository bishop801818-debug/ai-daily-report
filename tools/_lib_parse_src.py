import os,sys,re
from html.parser import HTMLParser
os.environ.setdefault("PYTHONIOENCODING","utf-8")
BASE=r"D:/飞书下载/xiazai"
FILES=["down锂电池产量数据 (1).xls","down锂电池产量数据.xls",
       "down锂电池产能数据 (1).xls","down锂电池产能数据.xls",
       "down锂电池成本数据.xls","down锂电池开工率.xls"]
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
for fn in FILES:
    raw=open(os.path.join(BASE,fn),encoding='utf-8',errors='replace').read()
    p=T(); p.feed(raw)
    rows=p.rows
    print("\n"+"="*90)
    print("FILE:",fn,"| 数据行(去表头):",max(0,len(rows)-1))
    hdr=rows[0] if rows else []
    print("表头:",hdr)
    data=rows[1:]
    if data:
        # 找日期列/规格列索引(按表头名)
        date_idx=[i for i,h in enumerate(hdr) if '日期' in h or '月份' in h or '时间' in h]
        spec_idx=[i for i,h in enumerate(hdr) if h=='规格' or '规格' in h]
        print("日期列下标:",date_idx,"| 规格列下标:",spec_idx)
        if date_idx:
            di=date_idx[0]
            dates=sorted(set(r[di] if di<len(r) else '' for r in data))
            print("日期集合:",dates)
        if spec_idx:
            si=spec_idx[0]
            specs=sorted(set(r[si] if si<len(r) else '' for r in data))
            print("规格集合:",specs,"(共%d)"%len(specs))
        print("--- 全部行(截断打印) ---")
        for r in data:
            print(r)
PY
