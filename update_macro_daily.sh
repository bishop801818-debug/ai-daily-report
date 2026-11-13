#!/usr/bin/env bash
# =============================================================================
# update_macro_daily.sh — 宏观要闻卡片「每日 24h」自动更新
# -----------------------------------------------------------------------------
# 干了什么（全套自包含）：
#   1) PATH 自愈（WorkBuddy shell shim 只传极简 PATH -> command not found）
#   2) 跑 macro_weekly_update.py 生成正式 macro_data.js（每日24h窗口）
#   3) 同步 4 处副本（ROOT / embedded / dist-miaoda-test / dist-miaoda-test/embedded）
#   4) 更新 index_v3.html 中 macro_data.js?v= 版本号（强制浏览器重新拉取，防旧缓存）
#   5) 校验：JS 语法 + 4 副本 md5 一致（R4 门禁）
#   6) 任一失败 -> 非 0 退出，绝不写坏/半同步
#
# 用法：bash update_macro_daily.sh [--hours 24]
# 说明：本脚本只更新【本地 8888 中台】数据 + 副本，不发布到妙搭（用户已确认本地即可）
# =============================================================================
set -uo pipefail

BASE="D:/trae/AI Daily report"
cd "$BASE" || { echo "❌ 无法进入 $BASE"; exit 1; }

# ---------- PATH 自愈（参照 validate_and_publish.sh） ----------
_EVP_SH="$BASE/tools/_env_path.sh"
if [ -f "$_EVP_SH" ]; then
  # shellcheck disable=SC1091
  source "$_EVP_SH"
fi
if ! command -v dirname >/dev/null 2>&1; then
  export PATH="/c/Windows/System32:/c/Windows:/c/Users/1/.workbuddy/binaries/PortableGit/versions/1.2.0/usr/bin:/c/Users/1/.workbuddy/binaries/PortableGit/versions/1.2.0/bin:/c/Users/1/.workbuddy/binaries/node/versions/22.22.2-3:/c/Users/1/.workbuddy/binaries/python/envs/default:/c/Users/1/.workbuddy/binaries/python/envs/default/Scripts:$PATH"
  exec env -i PATH="$PATH" HOME="$HOME" "$0" "$@"
fi

PY="C:/Users/1/.workbuddy/binaries/python/versions/3.13.12/python.exe"
HOURS=24
for a in "$@"; do
  case "$a" in
    --hours=*) HOURS="${a#*=}" ;;
  esac
done
export PYTHONIOENCODING=utf-8

ts() { date "+%Y-%m-%d %H:%M:%S"; }

echo "[$(ts)] ===== 宏观要闻每日更新开始 (hours=$HOURS) ====="

# ---------- 1) 跑管道生成正式数据 ----------
echo "[$(ts)] ① 跑管道 macro_weekly_update.py --write --to macro --flash-hours=$HOURS ..."
if ! "$PY" -u macro_weekly_update.py --write --to macro --flash-hours="$HOURS"; then
  echo "[$(ts)] ❌ 管道执行失败，中止（不写坏/半同步）"
  exit 1
fi

# ---------- 2) 同步 4 处副本 ----------
echo "[$(ts)] ② 同步 4 副本 ..."
for d in embedded dist-miaoda-test dist-miaoda-test/embedded; do
  if [ -d "$d" ]; then
    cp -f macro_data.js "$d/macro_data.js" && echo "      → $d/macro_data.js"
  else
    echo "      ⚠️ 目录不存在，跳过: $d"
  fi
done

# ---------- 3) 校验 JS 语法 ----------
echo "[$(ts)] ③ 校验 macro_data.js 语法 ..."
if ! node --check macro_data.js; then
  echo "[$(ts)] ❌ JS 语法非法，中止"
  exit 1
fi

# ---------- 4) 校验 4 副本 md5 一致 (R4) ----------
echo "[$(ts)] ④ 校验 4 副本 md5 一致 ..."
MD5_CNT=$(md5sum macro_data.js embedded/macro_data.js dist-miaoda-test/macro_data.js dist-miaoda-test/embedded/macro_data.js 2>/dev/null | awk '{print $1}' | sort -u | wc -l)
if [ "$MD5_CNT" -ne 1 ]; then
  echo "[$(ts)] ❌ 4 副本 md5 不一致（md5 种类=$MD5_CNT）！！"
  md5sum macro_data.js embedded/macro_data.js dist-miaoda-test/macro_data.js dist-miaoda-test/embedded/macro_data.js
  exit 1
fi

# ---------- 5) 更新 index_v3.html 版本号（防浏览器旧缓存） ----------
echo "[$(ts)] ⑤ 更新 index_v3.html 中 macro_data.js?v= 版本号 ..."
NEWV=$(date "+%Y%m%d_%H%M")
"$PY" - <<PYEOF
import re
p = "$BASE/index_v3.html"
s = open(p, encoding="utf-8").read()
v = "$NEWV"
s2, n = re.subn(r'macro_data\.js\?v=\d{8}_\d{4}', 'macro_data.js?v='+v, s)
if n == 0:
    print("!! 未找到 macro_data.js?v= 引用，跳过版本号更新")
elif s2 == s:
    print("!! 版本号已是最新，无需改")
else:
    open(p, "w", encoding="utf-8").write(s2)
    print("   已更新版本号 → macro_data.js?v=" + v)
PYEOF

# ---------- 6) 同步 index_v3.html 到 dist（发布副本与 ROOT 一致） ----------
cp -f index_v3.html dist-miaoda-test/index_v3.html && echo "[$(ts)] ⑥ 已同步 index_v3.html → dist-miaoda-test/"

# =============================================================================
# 上游环评段（2026-11-13 并入宏观每日任务，A 方案）
#   数据源：fetch_mining_eia.py —— 江西/宜春/四川/青海生态环境厅环评公示→锂词过滤
#   输出：mining_eia_data.js（MINING_UPDATE + MINING_ITEMS），供首页「⛏ 环评」tab
# =============================================================================

# ---------- 7) 跑环评管道 ----------
echo "[$(ts)] ⑦ 跑 fetch_mining_eia.py --write ..."
if ! "$PY" -u fetch_mining_eia.py --write; then
  echo "[$(ts)] ❌ 环评抓取失败，中止（不写坏/半同步）"
  exit 1
fi

# ---------- 8) 同步 4 处副本 ----------
echo "[$(ts)] ⑧ 同步 mining_eia_data.js 4 副本 ..."
for d in embedded dist-miaoda-test dist-miaoda-test/embedded; do
  if [ -d "$d" ]; then
    cp -f mining_eia_data.js "$d/mining_eia_data.js" && echo "      → $d/mining_eia_data.js"
  else
    echo "      ⚠️ 目录不存在，跳过: $d"
  fi
done

# ---------- 9) 校验 JS 语法 ----------
echo "[$(ts)] ⑨ 校验 mining_eia_data.js 语法 ..."
if ! node --check mining_eia_data.js; then
  echo "[$(ts)] ❌ 环评 JS 语法非法，中止"
  exit 1
fi

# ---------- 10) 校验 4 副本 md5 一致 (R4) ----------
echo "[$(ts)] ⑩ 校验 mining_eia_data.js 4 副本 md5 一致 ..."
MN_MD5_CNT=$(md5sum mining_eia_data.js embedded/mining_eia_data.js dist-miaoda-test/mining_eia_data.js dist-miaoda-test/embedded/mining_eia_data.js 2>/dev/null | awk '{print $1}' | sort -u | wc -l)
if [ "$MN_MD5_CNT" -ne 1 ]; then
  echo "[$(ts)] ❌ mining 4 副本 md5 不一致（md5 种类=$MN_MD5_CNT）！！"
  md5sum mining_eia_data.js embedded/mining_eia_data.js dist-miaoda-test/mining_eia_data.js dist-miaoda-test/embedded/mining_eia_data.js
  exit 1
fi

# ---------- 11) 更新 index_v3.html 中 mining_eia_data.js?v= 版本号（防旧缓存） ----------
echo "[$(ts)] ⑪ 更新 index_v3.html 中 mining_eia_data.js?v= 版本号 ..."
"$PY" - <<PYEOF
import re
p = "$BASE/index_v3.html"
s = open(p, encoding="utf-8").read()
v = "$NEWV"
s2, n = re.subn(r'mining_eia_data\.js\?v=\d{8}_\d{4}', 'mining_eia_data.js?v='+v, s)
if n == 0:
    print("!! 未找到 mining_eia_data.js?v= 引用，跳过版本号更新")
elif s2 == s:
    print("!! mining 版本号已是最新，无需改")
else:
    open(p, "w", encoding="utf-8").write(s2)
    print("   已更新版本号 → mining_eia_data.js?v=" + v)
PYEOF

# ---------- 12) 同步 index_v3.html 到 dist（环评已改版本号） ----------
cp -f index_v3.html dist-miaoda-test/index_v3.html && echo "[$(ts)] ⑫ 已同步 index_v3.html → dist-miaoda-test/"

echo "[$(ts)] ===== 完成：宏观要闻 + 上游环评已更新（24h 窗口 + 各自 4 副本一致）====="
exit 0
