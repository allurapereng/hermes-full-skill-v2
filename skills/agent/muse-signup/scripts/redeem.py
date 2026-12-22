#!/usr/bin/env python3
"""redeem.py — tukar kode referal di Settings Muse untuk akun berstatus created."""
import os
import re
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).parent))
import pool  # noqa: E402

SETTINGS = ["https://muse.ai/settings", "https://muse.ai/account", "https://muse.ai/dashboard"]
LOGIN = "https://muse.ai/login"


def redeem(email, code):
    pw = pool.creds(email)
    if not pw:
        print(f"password {email} tidak ada"); return "no_cred"
    with sync_playwright() as p:
        b = p.chromium.launch_persistent_context(
            str(pool.BASE / "profiles" / email), headless=False,
            viewport={"width": 1366, "height": 900},
            executable_path=os.environ.get("HERMES_CHROME","/opt/google/chrome/chrome"),
            args=["--no-sandbox"])
        page = b.pages[0] if b.pages else b.new_page()
        for url in SETTINGS:
            page.goto(url, wait_until="domcontentloaded", timeout=30000)
            time.sleep(1)
            body = page.content().lower()
            if any(x in body for x in ("referral", "redeem", "invite code", "promo")):
                break
            if "sign in" in body or "log in" in body:
                page.goto(LOGIN, wait_until="domcontentloaded", timeout=30000)
                for sel, val in (("input[type=email]", email), ("input[type=password]", pw)):
                    try: page.fill(sel, val)
                    except Exception: pass
                page.keyboard.press("Enter"); time.sleep(4)
                tautan = pool.tunggu_email(email)
                m = re.search(r'https?://[^\s"<>]+', tautan) if tautan else None
                if m and "muse.ai" in m.group(0):
                    page.goto(m.group(0), wait_until="domcontentloaded", timeout=45000); time.sleep(3)
        else:
            print("halaman Settings tidak ketemu"); b.close(); return "no_settings"
        boxes = page.locator('input[type=text],input:not([type])').all()
        target = None
        for bx in boxes:
            hint = " ".join(filter(None, [bx.get_attribute("name"), bx.get_attribute("placeholder"),
                                          bx.get_attribute("id")])).lower()
            if any(k in hint for k in ("referral", "invite", "promo", "code")):
                target = bx; break
        if not target:
            target = boxes[0] if boxes else None
        if not target:
            print("field kode tidak ketemu"); b.close(); return "no_field"
        target.fill(code)
        clicked = False
        for btn in page.locator("button").all():
            if any(k in (btn.inner_text() or "").lower() for k in ("redeem", "apply", "submit", "tukar")):
                btn.click(); clicked = True; break
        if not clicked:
            page.keyboard.press("Enter")
        time.sleep(4)
        body = page.content().lower()
        ok = any(x in body for x in ("success", "redeemed", "applied", "you got", "billion"))
        print(f"{email}: {'OK' if ok else 'GAGAL'}")
        pool.set_status(email, "redeemed" if ok else "redeem_failed")
        b.close()
        return "ok" if ok else "fail"


if __name__ == "__main__":
    for e, c, _ in pool.pending_redeem():
        redeem(e, c)
