#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_notify_publish_failure.py —— 发布失败主动通知（2026-10-19 P0-A 落地）

背景：
  validate_and_publish.sh / auto_miaoda_daily_test.py 历史失败均"只写日志不发通知"，
  2026-10-15 baseline 误回退导致 10-15/16/19 连续 3 个工作日发布失败无人知晓。
  本脚本由发布链在 trap EXIT / 异常路径上调用，复用 feishu_notify 双通道告警
  （群 webhook 全员可见 + lark-cli 私聊冗余），并落盘 .LAST_PUBLISH_FAILED
  标志供后续自动化任务启动时检测（兜底：即使网络/妙搭挂也能留下信号）。

调用方式（任一）：
  python tools/_notify_publish_failure.py [--reason "..."] [--stage "..."] [--exit N]

参数：
  --reason    失败原因（一句话，标题用）
  --stage     失败阶段（第 0/0.5/1/2/3 步）
  --exit      退出码（默认 1）
  --dry-run   不真实发送，只打印（自检用）

返回码：
  0  = 通知成功（或至少 .LAST_PUBLISH_FAILED 落盘成功）
  非0 = 通知失败且落盘也失败（极少见；磁盘写入失败）
"""
import argparse
import datetime
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
try:
    import feishu_notify  # 项目根目录的 feishu_notify.py
except Exception as e:
    feishu_notify = None
    _IMPORT_ERR = repr(e)

LOG_DIR = os.path.join(ROOT, "publish_logs")
FLAG_PATH = os.path.join(LOG_DIR, ".LAST_PUBLISH_FAILED")


def latest_log_tail(n=40):
    """拉取最新 validate_*.log 的尾部 n 行，用于上下文摘要。"""
    try:
        logs = sorted(glob.glob(os.path.join(LOG_DIR, "validate_*.log")),
                      key=os.path.getmtime, reverse=True)
        if not logs:
            return ""
        with open(logs[0], "r", encoding="utf-8", errors="replace") as f:
            lines = f.readlines()
        return "".join(lines[-n:])
    except Exception as e:
        return f"<log read failed: {e}>"


def build_content(reason, stage, exit_code, log_tail):
    """构造告警内容（飞书 markdown）。"""
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    content = (
        f"**失败阶段**：第 {stage} 步\n"
        f"**退出码**：{exit_code}\n"
        f"**原因**：{reason}\n\n"
        f"**最新校验日志尾部**：\n"
        f"```\n{log_tail[:1200]}\n```\n\n"
        f"📌 硬约束【不发布，保留线上上一版本】已生效。\n"
        f"📌 24h 展示未受影响（线上仍展示上一次成功版本）。\n\n"
        f"⚠️ 三个工作日 10-15 / 10-16 / 10-19 静默失败事件暴露：发布链 fail-closed 但 fail-silent。\n"
        f"已落地 P0-A（通知）/ P0-B（baseline 守护）/ P0-C（自动 refresh）三道防御。"
    )
    return content


def write_flag(reason, stage, exit_code):
    """落盘 .LAST_PUBLISH_FAILED 标志（兜底：网络/妙搭挂也能留下信号）。"""
    payload = {
        "ts": datetime.datetime.now().isoformat(),
        "reason": reason,
        "stage": stage,
        "exit_code": exit_code,
    }
    try:
        os.makedirs(LOG_DIR, exist_ok=True)
        tmp = FLAG_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        os.replace(tmp, FLAG_PATH)
        print(f"[notify] ⛔ .LAST_PUBLISH_FAILED 标志已写入：{FLAG_PATH}")
        return True
    except Exception as e:
        print(f"[notify] ❌ 落盘标志失败（极少见）：{e}", file=sys.stderr)
        return False


def main():
    ap = argparse.ArgumentParser(description="发布失败主动通知（P0-A）")
    ap.add_argument("--reason", default="未知失败")
    ap.add_argument("--stage", default="?")
    ap.add_argument("--exit", type=int, default=1)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    log_tail = latest_log_tail(40)
    title = f"🚨 AI 早报发布失败 — {args.reason[:60]}"
    content = build_content(args.reason, args.stage, args.exit, log_tail)

    flag_ok = write_flag(args.reason, args.stage, args.exit)
    if not flag_ok:
        return 2

    if args.dry_run:
        print(f"[notify] (dry-run) title={title!r}")
        print(f"[notify] (dry-run) content[:200]={content[:200]!r}")
        return 0

    if feishu_notify is None:
        print(f"[notify] ⚠️  feishu_notify 不可用（{_IMPORT_ERR}），仅落盘标志。")
        return 0

    try:
        feishu_notify.alert(title, content, blocked=True)
        print("[notify] ✅ 飞书双通道告警已发出（群 webhook + 私聊）")
        return 0
    except Exception as e:
        print(f"[notify] ⚠️  告警调用异常（不影响 .LAST_PUBLISH_FAILED 兜底）：{e}")
        return 0


if __name__ == "__main__":
    sys.exit(main())
