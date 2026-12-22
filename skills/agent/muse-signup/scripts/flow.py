#!/usr/bin/env python3
"""muse_flow.py — sekali pakai: buat inbox mail.tm, daftar Muse, verifikasi, redeem kode."""
import json
import os
import random
import re
import string
import sys
import time
from pathlib import Path

import requests
from playwright.sync_api import sync_playwright

BASE = Path("/root/.hermes/muse")
PROF = BASE / "profile-run"
SHOTS = BASE / "shots"
CHROME = "/opt/google/chrome/chrome"
JOIN = "https://muse.ai/join"
MAIL = "https://api.mail.tm"


def log(*a):
    print(*a, flush=True)


def inbox():
    d = requests.get(MAIL + "/domains", timeout=20).json()["hydra:member"][0]["domain"]
    alamat = "muse" + "".join(random.choices(string.ascii_lowercase + string.digits, k=8)) + "@" + d
    pw = "".join(random.choices(string.ascii_letters + string.digits, k=14)) + "Aa1!"
    r = requests.post(MAIL + "/accounts", json={"address": alamat, "password": pw}, timeout=20)
    r.raise_for_status()
    tok = requests.post(MAIL + "/token", json={"address": alamat, "password": pw}, timeout=20).json()["token"]
    (BASE / "temp.json").write_text(json.dumps({"address": alamat, "password": pw, "token": tok}))
    (BASE / "temp.json").chmod(0o600)
    log("inbox:", alamat)
    return alamat, tok


def tunggu_pesan(tok, batas=150):
    h = {"Authorization": "Bearer " + tok}
    akhir = time.time() + batas
    while time.time() < akhir:
        try:
            msgs = requests.get(MAIL + "/messages", headers=h, timeout=20).json().get("hydra:member", [])
        except Exception:
            msgs = []
        if msgs:
            m = msgs[0]
            detail = requests.get(MAIL + "/messages/" + m["id"], headers=h, timeout=20).json()
            badan = "\n".join(detail.get("text", []) or []) + "\n" + "\n".join(detail.get("html", []) or [])
            log("email masuk:", m.get("subject"))
            return badan
        time.sleep(4)
    return ""


def shot(p, tag):
    SHOTS.mkdir(parents=True, exist_ok=True)
    f = SHOTS / f"{int(time.time())}-{tag}.png"
    p.screenshot(path=str(f))
    log("shot", f)


def main():
    tahap = sys.argv[1] if len(sys.argv) > 1 else "1"
    kode = sys.argv[2] if len(sys.argv) > 2 else "J43BBB"
    temp = json.loads((BASE / "temp.json").read_text()) if (BASE / "temp.json").exists() else {}
    with sync_playwright() as pw:
        b = pw.chromium.launch_persistent_context(
            str(PROF), headless=False, executable_path=CHROME,
            args=["--no-sandbox", "--disable-blink-features=AutomationControlled"],
            locale="en-US", timezone_id="Asia/Jakarta", viewport={"width": 1366, "height": 900})
        page = b.pages[0] if b.pages else b.new_page()
        if tahap == "1":
            alamat, tok = inbox()
            temp = {"address": alamat, "token": tok}
            page.goto(JOIN, wait_until="domcontentloaded", timeout=60000)
            time.sleep(2)
            shot(page, "join")
            sel = 'input[type=email],input[placeholder*="mail" i],input[name*="mail" i],input:not([type])'
            page.fill(sel, alamat)
            page.click("button:has-text('Continue')")
            time.sleep(4)
            shot(page, "after-continue")
            badan = tunggu_pesan(tok)
            open(BASE / "email-1.txt", "w").write(badan)
            mc = re.search(r"Confirmation code.{0,400}?(\d{6})", badan, re.S)
            kode_email = mc.group(1) if mc else ""
            log("kode email:", kode_email)
            temp["code"] = kode_email
            (BASE / "temp.json").write_text(json.dumps(temp))
            if kode_email:
                sel2 = 'input[type=text],input[inputmode=numeric],input:not([type])'
                page.fill(sel2, kode_email)
                page.keyboard.press("Enter")
                time.sleep(6)
                shot(page, "after-code")
                log("URL:", page.url)
                log("TEKS:", re.sub(r"\s+", " ", page.inner_text("body"))[:900])
        elif tahap == "2":
            page.goto("https://muse.ai/settings", wait_until="domcontentloaded", timeout=60000)
            time.sleep(3)
            shot(page, "settings")
            log("URL:", page.url)
            log("TEKS:", re.sub(r"\s+", " ", page.inner_text("body"))[:1200])
            boxes = page.locator("input[type=text],input:not([type])").all()
            log("kotak teks:", len(boxes))
            for i, bx in enumerate(boxes):
                log("  box", i, bx.get_attribute("name"), bx.get_attribute("placeholder"), bx.get_attribute("id"))
        elif tahap == "1b":
            page.goto("https://muse.ai/", wait_until="domcontentloaded", timeout=60000)
            time.sleep(3)
            shot(page, "onboard-awal")
            for i, val in enumerate(["December", "15", "1995"]):
                try:
                    page.select_option("select >> nth=%d" % i, label=val)
                except Exception:
                    try: page.select_option("select >> nth=%d" % i, val)
                    except Exception: pass
            shot(page, "onboard-isi")
            for btn in page.locator("button").all():
                t = (btn.inner_text() or "").lower()
                if any(k in t for k in ("continue", "next", "submit", "lanjut")):
                    log("klik:", t); btn.click(); break
            else:
                page.keyboard.press("Enter")
            time.sleep(5)
            shot(page, "onboard-after")
            log("URL:", page.url)
            log("TEKS:", re.sub(r"\s+", " ", page.inner_text("body"))[:1200])
        elif tahap == "cw":
            page.goto("https://muse.ai/access/verification", wait_until="domcontentloaded", timeout=60000); time.sleep(3)
            data = page.evaluate("""() => [...document.querySelectorAll('input')].map((e,i)=>({i,type:e.type}))""")
            kandidat = [e for e in data if e["type"] not in ("hidden", "checkbox")]
            for e, v in zip(kandidat, ["4111111111111111", "12/28", "123", "12345"]):
                try: page.fill('input >> nth=%d' % e["i"], v)
                except Exception: pass
            try: page.click("button:has-text('Confirm')", timeout=8000)
            except Exception: page.keyboard.press("Enter")
            for i in range(30):
                time.sleep(3)
                t = re.sub(r"\s+", " ", page.inner_text("body")).lower()
                if "processing" not in t:
                    break
            shot(page, "cw-setelah")
            log("URL:", page.url)
            log("TEKS:", re.sub(r"\s+", " ", page.inner_text("body"))[:1400])
        elif tahap == "c":
            page.goto("https://muse.ai/access/verification", wait_until="domcontentloaded", timeout=60000)
            time.sleep(4)
            shot(page, "card-awal")
            data = page.evaluate("""() => [...document.querySelectorAll('input')].map((e,i)=>({i,type:e.type,name:e.name,ph:e.placeholder,al:e.getAttribute('aria-label')}))""")
            log("INPUT:", json.dumps(data))
            kandidat = [e for e in data if e["type"] not in ("hidden", "checkbox")]
            vals = ["4111111111111111", "12/28", "123", "12345"]
            for e, v in zip(kandidat, vals):
                try: page.fill('input >> nth=%d' % e["i"], v)
                except Exception as ex: log("gagal isi", e["i"], ex)
            shot(page, "card-isi")
            try: page.click("button:has-text('Confirm')", timeout=8000)
            except Exception: page.keyboard.press("Enter")
            time.sleep(8)
            shot(page, "card-setelah")
            log("URL:", page.url)
            log("TEKS:", re.sub(r"\s+", " ", page.inner_text("body"))[:1200])
        elif tahap == "full":
            alamat, tok = inbox()
            temp = {"address": alamat, "token": tok}
            page.goto(JOIN, wait_until="domcontentloaded", timeout=60000); time.sleep(2)
            page.fill('input[type=email],input[placeholder*="mail" i],input[name*="mail" i],input:not([type])', alamat)
            page.click("button:has-text('Continue')"); time.sleep(4)
            badan = tunggu_pesan(tok)
            open(BASE / "email-full.txt", "w").write(badan)
            mc = re.search(r"Confirmation code.{0,400}?(\d{6})", badan, re.S)
            kode_email = mc.group(1) if mc else ""
            log("kode email:", kode_email)
            if not kode_email:
                shot(page, "full-tanpa-kode"); b.close(); return
            page.fill('input[type=text],input[inputmode=numeric],input:not([type])', kode_email)
            page.keyboard.press("Enter"); time.sleep(6)
            shot(page, "full-setelah-kode"); log("URL kode:", page.url)
            log("TEKS kode:", re.sub(r"\s+", " ", page.inner_text("body"))[:700])
            # birthday dalam sesi yang sama
            for i, val in enumerate(["December", "15", "1995"]):
                try: page.select_option("select >> nth=%d" % i, label=val)
                except Exception: pass
            shot(page, "full-birthday")
            try:
                page.click("button:has-text('Confirm')", timeout=8000)
            except Exception:
                for btn in page.locator("button").all():
                    if "confirm" in (btn.inner_text() or "").lower():
                        btn.click(); break
            time.sleep(7)
            shot(page, "full-setelah-birthday"); log("URL birthday:", page.url)
            log("TEKS birthday:", re.sub(r"\s+", " ", page.inner_text("body"))[:1200])
            # isi nama bila ada
            for sel in ('input[name*=name i]', 'input[placeholder*=name i]'):
                loc = page.locator(sel)
                if loc.count():
                    try: loc.first.fill("Anas Rifai")
                    except Exception: pass
                    break
            for btn in page.locator("button").all():
                if any(k in (btn.inner_text() or "").lower() for k in ("continue", "next", "done", "finish", "start")):
                    try: btn.click(); break
                    except Exception: pass
            time.sleep(6)
            shot(page, "full-setelah-nama"); log("URL nama:", page.url)
            log("TEKS nama:", re.sub(r"\s+", " ", page.inner_text("body"))[:1200])
            for path in ("/settings", "/account", "/preferences", "/profile", "/me"):
                page.goto("https://muse.ai" + path, wait_until="domcontentloaded", timeout=30000); time.sleep(2)
                t = re.sub(r"\s+", " ", page.inner_text("body"))[:200]
                log("PATH", path, page.url, "|", t)
                if "not found" not in t.lower():
                    shot(page, "full-path" + path.replace("/", "-"))
            b.close(); return
        elif tahap == "x":
            page.goto("https://muse.ai/", wait_until="domcontentloaded", timeout=60000)
            time.sleep(5)
            shot(page, "explore")
            log("URL:", page.url)
            log("TEKS:", re.sub(r"\s+", " ", page.inner_text("body"))[:1500])
            for a in page.locator("a").all()[:40]:
                log("  link", a.get_attribute("href"), "|", re.sub(r"\s+", " ", (a.inner_text() or ""))[:40])
            for b2 in page.locator("button").all()[:20]:
                log("  btn", re.sub(r"\s+", " ", (b2.inner_text() or ""))[:50])
        elif tahap == "3":
            page.goto("https://muse.ai/settings", wait_until="domcontentloaded", timeout=60000)
            time.sleep(3)
            boxes = page.locator("input[type=text],input:not([type])").all()
            target = None
            for bx in boxes:
                hint = " ".join(filter(None, [bx.get_attribute("name"), bx.get_attribute("placeholder"), bx.get_attribute("id")])).lower()
                if any(k in hint for k in ("referral", "invite", "promo", "code")):
                    target = bx; break
            if not target:
                target = boxes[0] if boxes else None
            log("target:", target)
            if target:
                target.fill(kode)
                for btn in page.locator("button").all():
                    t = (btn.inner_text() or "").lower()
                    if any(k in t for k in ("redeem", "apply", "submit", "tukar", "claim")):
                        log("klik:", t); btn.click(); break
                else:
                    page.keyboard.press("Enter")
                time.sleep(5)
                shot(page, "after-redeem")
                log("TEKS:", re.sub(r"\s+", " ", page.inner_text("body"))[:1000])
        b.close()


if __name__ == "__main__":
    main()
