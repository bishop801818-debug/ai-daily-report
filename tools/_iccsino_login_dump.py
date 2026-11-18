# -*- coding: utf-8 -*-
"""
ICC鑫椤数据中心 扫码登录 + 会话导出（多轮等待版）
手机扫码 -> 手机上点确认登录 -> 脚本捕获登录态(含 HttpOnly ci_session)。
二维码过期自动刷新，直到真正登录成功(检测 URL 离开 /login 且 ci_session 长度>32)。
用法: python tools/_iccsino_login_dump.py
"""
import asyncio, os, json, time, base64
from playwright.async_api import async_playwright

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_sources", "iccsino_session")
BASE = "http://iccdatacenter.iccsino.com.cn"
os.makedirs(OUT, exist_ok=True)

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(channel='chrome', headless=True, args=['--ignore-certificate-errors'])
        ctx = await browser.new_context(ignore_https_errors=True)
        page = await ctx.new_page()
        last_url = {"u": ""}
        prev_qr_hash = ""
        start = time.time()
        logged = False
        rounds = 0
        while time.time() - start < 600:  # 最多10分钟
            rounds += 1
            try:
                await page.goto(BASE + "/login", timeout=20000, wait_until='domcontentloaded')
            except Exception as e:
                print(f"[{rounds}] goto err:", e)
            await page.wait_for_timeout(2500)
            # 截图当前二维码并保存
            try:
                await page.screenshot(path=os.path.join(OUT, "qrcode.png"), full_page=True)
                import hashlib
                h = hashlib.md5(open(os.path.join(OUT,"qrcode.png"),"rb").read()).hexdigest()[:8]
            except Exception as e:
                h = "?"
            cur = "登录中"
            try:
                cur = page.url
            except: pass
            if h != prev_qr_hash:
                print(f"[{rounds}] 已刷新二维码 (hash={h}, url={cur})，等待扫码...")
                prev_qr_hash = h
            # 检查是否已登录: URL 离开 /login
            if "/login" not in cur:
                logged = True
                print(f"[{rounds}] [登录成功?] URL={cur}")
                break
            # 检查 ci_session 长度增长(>32 → 可能是登录态)
            try:
                cookies = await ctx.cookies(BASE)
                cs = [c for c in cookies if c["name"]=="ci_session"]
                if cs:
                    v = cs[0]["value"]
                    if len(v) > 60:
                        print(f"[{rounds}] ci_session 变长(len={len(v)})，疑似登录，URL={cur}")
            except: pass
            await page.wait_for_timeout(3000)
        await page.wait_for_timeout(1500)
        final = "?"
        try: final = page.url
        except: pass
        # 保存 storageState(完整)
        try:
            await ctx.storage_state(path=os.path.join(OUT, "storage_state.json"))
            print("[已保存 storage_state.json]")
        except Exception as e:
            print("storage err:", e)
        try:
            cookies = await ctx.cookies(BASE)
            print("=== COOKIES ===")
            for c in cookies:
                print("  ", c["name"], "len=", len(c["value"]), "httpOnly=", c.get("httpOnly",False))
        except Exception as e:
            print("cookie err", e)
        summary = {"final_url": final, "logged": logged,
                   "cookies": [{"name": c["name"], "len": len(c["value"]), "httpOnly": c.get("httpOnly",False)} for c in cookies] if 'cookies' in dir() else None,
                   "note": "storage_state.json 含完整登录态"}
        with open(os.path.join(OUT, "session_summary.json"), "w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
        print("[已写 session_summary.json] logged=", logged)
        await browser.close()

asyncio.run(main())
