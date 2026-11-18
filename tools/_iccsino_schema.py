# -*- coding: utf-8 -*-
"""抓电解液多维表关键价格表的字段名(精确值,含空格), 确认写回字段。"""
import io,sys,json
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
_NODE=r"C:/Users/1/.workbuddy/binaries/node/versions/22.22.2-6/node.exe"
_RUNJS=r"C:/Users/1/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js"
import subprocess
def run_lark(args):
    r=subprocess.run([_NODE,_RUNJS]+args,capture_output=True,text=True,encoding="utf-8")
    try: return json.loads(r.stdout or "{}")
    except: return {"raw":r.stdout,"err":r.stderr}
BASE_TOKEN="P9gdbmJ8vaWYAms2zXbcNrMwn5d"
TABLES={
 "电解液-铁锂动力":"tblMzzYj2zrVMXFi",
 "电解液-铁锂储":"tblfPwOh84u3oIcy",
 "电解液-三元动力":"tblorWdZYXmux59d",
 "圆柱2200":"tblSWMN9bR9H7Nfk",
 "圆柱2600":"tbliwapBBGtB0RSy",  # placeholder,需取真实id
}
# 先 table-list 拿真实 table->name
d=run_lark(["base","+table-list","--base-token",BASE_TOKEN,"--format","json"])
tables=d.get("data",{}).get("tables",[])
name2id={t["name"]:t["id"] for t in tables}
print("== 关键价格表 id 定位 ==")
for nm,q in name2id.items():
    if any(k in nm for k in ["磷酸铁锂动力","磷酸铁锂储能","三元动力","圆柱2200","圆柱2600","高压","LiFSI-固态","LiFSI-液态","六氟主流","六氟出口","添加剂-价格-VC"]):
        print(f"  {q} | {nm}")
# 抓其中几张的字段
wanted=["电解液价格-磷酸铁锂动力型","电解液价格-磷酸铁锂储能型","电解液价格-三元动力型","高压电解液-4.4V","溶质价格-LiFSI-固态","溶质价格-LiFSI-液态","溶质价格-六氟主流市场","添加剂-价格-VC"]
for nm in wanted:
    tid=name2id.get(nm)
    if not tid: 
        print(f"\n[缺] {nm}"); continue
    fld=run_lark(["base","+field-list","--base-token",BASE_TOKEN,"--table-id",tid,"--format","json"])
    fields=fld.get("data",{}).get("fields",[])
    print(f"\n[表] {nm} ({tid})")
    for f in fields:
        print(f"    {repr(f.get('name'))} | type={f.get('type')}")
