# -*- coding: utf-8 -*-
"""读回验证: 检查 12 张价格表最新记录是否为 2026-11-18 ICC 口径值。"""
import io,sys,json,subprocess
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
_NODE=r"C:/Users/1/.workbuddy/binaries/node/versions/22.22.2-6/node.exe"
_RUNJS=r"C:/Users/1/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js"
BASE_TOKEN="P9gdbmJ8vaWYAms2zXbcNrMwn5d"
def run_lark(args):
    r=subprocess.run([_NODE,_RUNJS]+args,capture_output=True,text=True,encoding="utf-8")
    try: return json.loads(r.stdout or "{}")
    except: return {"raw":r.stdout,"err":r.stderr}
# 表: name -> id
d=run_lark(["base","+table-list","--base-token",BASE_TOKEN,"--format","json"])
tables={t["name"]:t["id"] for t in d.get("data",{}).get("tables",[])}
EXPECT={
 "电解液价格-磷酸铁锂动力型":("2026-11-18","2.85","3.3","3.08"),
 "电解液价格-磷酸铁锂储能型":("2026-11-18","2.75","3.2","2.98"),
 "电解液价格-三元动力型":("2026-11-18","3.15","3.4","3.28"),
 "电解液价格-圆柱2200mAh":("2026-11-18","2.6","2.8","2.7"),
 "电解液价格-圆柱2600mAh":("2026-11-18","2.85","3.14","3.0"),
 "高压电解液-4.35V":("2026-11-18","3.5","3.95","3.73"),
 "高压电解液-4.4V":("2026-11-18","3.65","4.3","3.98"),
 "高压电解液-＞4.4V":("2026-11-18","3.9","4.4","4.15"),
 "溶质价格-六氟主流市场":("2026-11-18","8.9","9.4","9.15"),
 "溶质价格-六氟出口":("2026-11-18","9.5","10.5","10.0"),
 "溶质价格-LiFSI-固态":("2026-11-18","15.0","16.0","15.5"),
 "溶质价格-LiFSI-液态":("2026-11-18","8.0","9.0","8.5"),
}
print("== 读回验证 (最新记录 vs 期望) ==")
allok=True
for nm,(ed,elow,ehigh,eavg) in EXPECT.items():
    tid=tables.get(nm)
    if not tid:
        print(f"  ❌ {nm}: 未找到表id"); allok=False; continue
    r=run_lark(["base","+record-list","--base-token",BASE_TOKEN,"--table-id",tid,
                "--page-size","1","--sort-json",'[{"field":"日期","desc":true}]',"--format","json"])
    try:
        data=r["data"]["data"][0]; fields=r["data"]["fields"]
        row=dict(zip(fields,data))
    except Exception as ex:
        print(f"  ❌ {nm}: 读回失败 {ex}"); allok=False; continue
    # 提取值
    def gt(row):
        low=high=avg=date=None
        for k,v in row.items():
            ks=k.strip()
            if ks=="日期": date=str(v)[:10]
            elif "最低" in ks: low=str(v)
            elif "最高" in ks: high=str(v)
            elif "均价" in ks or "平均" in ks: avg=str(v)
        return date,low,high,avg
    date,low,high,avg=gt(row)
    def norm(s):
        try: return format(float(s),'g')
        except: return str(s).strip()
    ok = date==ed and norm(low)==norm(elow) and norm(high)==norm(ehigh) and norm(avg)==norm(eavg)
    allok = allok and ok
    print(f"  {'✅' if ok else '❌'} {nm}: {date}|低{low}|高{high}|均{avg}  (期望 {ed}|{elow}|{ehigh}|{eavg})")
print("\n== 总判定:", "✅ 全部一致" if allok else "❌ 存在不一致", "==")
