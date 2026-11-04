#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
将 _aily_kb/*.md 同步到飞书云盘指定文件夹，供 Aily 知识空间「直连云盘文件夹」准实时索引。

前置（用户一次性配置）：
1. 在飞书云盘建一个文件夹（如「AI早报知识库」）。
2. 拿到该文件夹的 folder_token（飞书云盘网页 URL 里 folder/ 后的那段）。
3. 把 token 写入 _aily_config.json 的 feishu_drive_folder_token 字段（该文件已 gitignore，不提交密钥）；
   也可运行时 --folder-token 传入，或设环境变量 FEISHU_DRIVE_FOLDER_TOKEN。
4. 在 Aily 后台建知识空间 -> 数据源选「飞书云盘」-> 直连上述文件夹。

特性：
- 增量：基于文件 sha256 比对 _aily_kb/.sync_state.json，未变更跳过（每日仅上传新增/变更的报告）。
- --dry-run：只列出将要上传的文件，不真实调用 lark-cli（用于本地验证）。
- 不删远端旧文件（retention 由用户/飞书侧策略控制，避免误删）。

用法：
    python _aily_sync.py --dry-run
    python _aily_sync.py --folder-token <token>
    python _aily_sync.py            # 读 _aily_config.json 中的 token
"""
import os, sys, json, hashlib, subprocess, argparse, shutil, time, re
from pathlib import Path

ROOT = Path(r"D:/trae/AI Daily report")
KB = ROOT / "_aily_kb"
STATE = KB / ".sync_state.json"
CONFIG = ROOT / "_aily_config.json"

def load_config_token():
    """从 _aily_config.json 读取 folder_token（git 忽略，不提交密钥）。"""
    if CONFIG.exists():
        try:
            d = json.loads(CONFIG.read_text(encoding="utf-8"))
            t = (d.get("feishu_drive_folder_token") or "").strip()
            if t:
                return t
        except Exception:
            pass
    return ""

def sha256(p: Path):
    h = hashlib.sha256()
    h.update(p.read_bytes())
    return h.hexdigest()

def load_state():
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding="utf-8"))
        except: return {}
    return {}

def save_state(s):
    STATE.write_text(json.dumps(s, ensure_ascii=False, indent=2), encoding="utf-8")

def lark_list_folder(folder_token: str, name: str = ""):
    """列出目标文件夹中所有文件；name 空则全量，否则过滤同名。返回 [{name,token,created_time}]。"""
    lark = shutil.which("lark-cli") or "lark-cli"
    cmd = [lark, "drive", "files", "list", "--folder-token", folder_token, "--page-all"]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        if r.returncode != 0:
            return []
        raw = r.stdout
        i = raw.find("{")
        if i < 0:
            return []
        d = json.loads(raw[i:])
        files = d.get("data", {}).get("files", [])
        if name:
            files = [f for f in files if f.get("name") == name]
        return [{"name": f.get("name"), "token": f.get("token"),
                 "created_time": f.get("created_time")} for f in files]
    except Exception:
        return []


def lark_drive_delete(token: str, ftype: str = "file"):
    """调用 lark-cli 删除云端文件，返回 (ok, msg)。"""
    lark = shutil.which("lark-cli") or "lark-cli"
    cmd = [lark, "drive", "+delete", "--file-token", token, "--type", ftype, "--yes"]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if r.returncode == 0:
            return True, (r.stdout or "").strip()[:200]
        return False, (r.stderr or r.stdout or "未知错误").strip()[:300]
    except Exception as e:
        return False, str(e)


def lark_drive_upload(filepath: Path, folder_token: str, dedupe: bool = True):
    """调用 lark-cli 上传到云盘文件夹，返回 (ok, msg)。
    dedupe=True 时：上传前先列出目标文件夹同名文件，存在则先删除旧副本再上传，
    确保远端永远只有一份最新版（根治「内容修订 → +upload 新建副本」造成的同名重复）。"""
    # Windows 上 lark-cli 实为 lark-cli.cmd，subprocess(shell=False) 不会自动补扩展名，
    # 用 shutil.which 解析真实可执行路径。
    # lark-cli 要求 --file 为「当前目录下的相对路径」，故转成相对 ROOT 的路径。
    lark = shutil.which("lark-cli") or "lark-cli"
    rel = filepath.relative_to(ROOT)

    # —— 上传前去重：删除目标文件夹内同名旧副本 ——
    if dedupe and folder_token:
        dups = lark_list_folder(folder_token, name=filepath.name)
        for d in dups:
            okd, msgd = lark_drive_delete(d["token"])
            if okd:
                print(f"   🧹 已删除同名旧副本 {d['token'][:12]} ({filepath.name})")
            else:
                print(f"   ⚠️ 删除同名旧副本失败 {d['token'][:12]}: {msgd}")

    cmd = [
        lark, "drive", "+upload",
        "--file", str(rel),
        "--folder-token", folder_token,
    ]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if r.returncode == 0:
            return True, (r.stdout or "").strip()[:200]
        return False, (r.stderr or r.stdout or "未知错误").strip()[:300]
    except Exception as e:
        return False, str(e)

def main():
    os.chdir(str(ROOT))  # 保证 --file 相对路径相对于项目根
    ap = argparse.ArgumentParser()
    # 优先级：--folder-token > 环境变量 FEISHU_DRIVE_FOLDER_TOKEN > _aily_config.json
    _env_tok = os.environ.get("FEISHU_DRIVE_FOLDER_TOKEN", "") or load_config_token()
    ap.add_argument("--folder-token", default=_env_tok,
                    help="飞书云盘目标文件夹 token（也可设 FEISHU_DRIVE_FOLDER_TOKEN 或 _aily_config.json）")
    ap.add_argument("--dry-run", action="store_true", help="只列出待上传文件，不真实调用")
    ap.add_argument("--no-dedupe", action="store_true",
                    help="上传前不查重/不删除同名旧副本（默认会先删同名旧副本再上传，根治重复）")
    ap.add_argument("--dedupe", dest="dedupe", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--retention-days", type=int, default=0,
                    help="可选：启用保留窗口，删除目标文件夹中超过 N 天未更新的 .md（0=关闭）。"
                         "建议配合 --dry-run 先预览将删文件再真实执行。")
    args = ap.parse_args()

    if not KB.exists():
        print("⚠️ 未找到 _aily_kb/，请先运行 _aily_export.py 生成 Markdown")
        sys.exit(1)
    mds = sorted(KB.glob("*.md"))
    mds = [m for m in mds if m.name != ".sync_state.json"]
    if not mds:
        print("⚠️ _aily_kb/ 下没有 .md 文件，请先运行 _aily_export.py")
        sys.exit(1)

    state = load_state()
    todo = []
    for m in mds:
        h = sha256(m)
        if state.get(m.name) == h:
            continue
        todo.append((m, h))

    # 默认启用上传前去重（除非 --no-dedupe）；dry-run 不触发真实调用
    dedupe = not getattr(args, "no_dedupe", False) and not args.dry_run

    # —— 可选保留窗口：删除目标文件夹中报告日期早于 N 天前的 .md ——
    retention_days = getattr(args, "retention_days", 0) or 0
    if retention_days > 0 and args.folder_token:
        cut_date = (time.strftime("%Y-%m-%d", time.localtime(time.time() - retention_days * 86400)))
        remote = lark_list_folder(args.folder_token)
        to_remove = []
        for r in remote:
            if not r["name"].endswith(".md"):
                continue
            m = re.match(r"(\d{4}-\d{2}-\d{2})", r["name"])
            if not m:
                continue
            # 按「文件名内嵌的报告日期」判断是否超期（created_time 是上传时间，不可靠）
            if m.group(1) < cut_date:
                to_remove.append(r)
        if to_remove:
            print(f"🧹 保留窗口 {retention_days} 天（报告日期 < {cut_date}）：检测到 {len(to_remove)} 个超期远端文档"
                  + ("（DRY-RUN，不真实删除）" if args.dry_run else ""))
            for r in sorted(to_remove, key=lambda x: x["name"]):
                print(f"   [ret] {r['name']}")
            if not args.dry_run:
                for r in to_remove:
                    okd, _msgd = lark_drive_delete(r["token"])
                    print(f"   {'✅' if okd else '❌'} 删除 {r['name']} ({r['token'][:12]})")
        else:
            print(f"🧹 保留窗口 {retention_days} 天：无超期文档需清理。")

    if not todo:
        print(f"✅ 已是最新，{len(mds)} 个文档均无变更，无需上传。")
        return

    print(f"📤 待同步 {len(todo)} / {len(mds)} 个文档" + ("（DRY-RUN，不真实上传）" if args.dry_run else ""))
    ok_cnt = 0
    for m, h in todo:
        if args.dry_run:
            print(f"   [dry] {m.name}  ({m.stat().st_size} bytes)")
            ok_cnt += 1
            continue
        if not args.folder_token:
            print("❌ 未提供 folder-token（--folder-token 或 FEISHU_DRIVE_FOLDER_TOKEN），中止。")
            sys.exit(1)
        ok, msg = lark_drive_upload(m, args.folder_token, dedupe=dedupe)
        if ok:
            state[m.name] = h
            ok_cnt += 1
            print(f"   ✅ {m.name}")
        else:
            print(f"   ❌ {m.name}: {msg}")

    if not args.dry_run and ok_cnt:
        save_state(state)
    print(f"\n完成：{ok_cnt}/{len(todo)} 成功" + ("（dry-run）" if args.dry_run else ""))

if __name__ == "__main__":
    main()
