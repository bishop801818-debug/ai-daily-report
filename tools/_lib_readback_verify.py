import os,sys,re,json,subprocess
os.environ.setdefault("PYTHONIOENCODING","utf-8")
BASE="IZGpbJue9astXisueQ3clEyCnec"
LARK="C:/Users/1/.workbuddy/binaries/node/cli-connector-packages/lark-cli.cmd"
def run(args):
    r=subprocess.run([LARK]+args,capture_output=True,text=True,encoding='utf-8',errors='replace')
    out=(r.stdout or '')+(r.stderr or '')
    try:return json.loads(out)
    except:return out
def read(tid,tag):
    manf=run(["base","+record-list","--base-token",BASE,"--table-id",tid,"--limit","2000","--format","ndjson","--output",f"_sources/lib_battery/rb_{tag}.ndjson","--overwrite","--as","user"])
    rf=None
    if isinstance(manf,dict):
        d=manf.get("data") or manf
        rf=d.get("record_file")
    if not rf: rf=f"_sources/lib_battery/rb_{tag}.ndjson"
    recs=[]
    for line in open(rf,encoding="utf-8"):
        line=line.strip()
        if not line:continue
        recs.append(json.loads(line))
    cnt=manf.get("records_count") if isinstance(manf,dict) else None
    return recs, cnt, rf

TABS={"t1":"tblonrXZ8pjH9tvu","t2":"tbl0rjlKO4VUNoKF","t3":"tblrMGMi6j2u6T88","t4":"tblnx00LwJbn4Vgi"}
result={}
for tag,tid in TABS.items():
    recs,cnt,rf=read(tid,tag)
    oct=[r for r in recs if (str(r.get("日期") or "")[:7]=="2026-10")]
    # print all oct records fully
    print(f"\n===== {tag} ({tid}) 总records_count={cnt} ===== 2026-10 条数={len(oct)}")
    for r in oct:
        print("  ",json.dumps(r,ensure_ascii=False))
    result[tag]=oct
