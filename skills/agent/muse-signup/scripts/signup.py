#!/usr/bin/env python3
"""signup.py — daftar akun Muse: heuristik field, rotasi proxy/email/kartu, screenshot."""
import argparse
import os
import re
import os
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).parent))
import pool  # noqa: E402

JOIN = "https://muse.ai/join"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
SHOTS = pool.BASE / "shots"

FIELDS = r"""
() => {
  const vis = e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e);
    return r.width > 1 && r.height > 1 && s.display !== 'none' && s.visibility !== 'hidden'; };
  const out = [];
  let n = 0;
  for (const el of document.querySelectorAll('input,select,textarea,button,label')) {
    if (!vis(el)) continue;
    if (el.tagName === 'BUTTON' || (el.tagName === 'INPUT' && el.type === 'submit')) {
      const t = (el.innerText || el.value || '').trim();
      if (t) { el.setAttribute('data-muse', 'b' + (++n)); out.push({ref: 'b' + n, role: 'button', label: t, type: ''}); }
      continue;
    }
    if (el.tagName === 'LABEL') continue;
    const ref = 'f' + (++n);
    el.setAttribute('data-muse', ref);
    out.push({ref, role: 'field', type: el.type || el.tagName.toLowerCase(),
      label: (el.getAttribute('name') || el.getAttribute('placeholder') ||
              el.getAttribute('aria-label') || el.id || '').toLowerCase(),
      maxlength: el.maxLength || 0});
  }
  const body = document.body.innerText.toLowerCase();
  return {out, body: body.slice(0, 4000),
    captcha: !!document.querySelector('iframe[src*=recaptcha],iframe[src*=hcaptcha],iframe[src*=turnstile]')};
}
"""

BAN = ["blocked", "access denied", "unusual traffic", "too many attempts", "forbidden"]
CARD_ASK = ["card", "credit", "payment", "billing"]
SUCCESS = ["welcome", "dashboard", "you're in", "your agent", "get started"]
VERIFY = ["verify", "check your email", "confirmation", "confirm your"]
TAKEN = ["already", "exists", "sudah terdaftar"]


def classify(f, body):
    t, l = f["type"], f["label"]
    if "email" in t or "email" in l or "e-mail" in l:
        return "email"
    if t == "password" or "password" in l:
        return "password"
    if "card" in l or "cc-number" in l or (f["maxlength"] in (16, 19) and "number" in l):
        return "card"
    if "exp" in l or "mm/yy" in l:
        return "expiry"
    if "cvc" in l or "cvv" in l or "security code" in l:
        return "cvc"
    if "zip" in l or "postal" in l:
        return "postal"
    if "referral" in l or "invite" in l or "promo" in l or "coupon" in l or l == "code":
        return "referral"
    if "name" in l:
        return "name"
    if t == "checkbox" and ("term" in l or "agree" in l or not l):
        return "terms"
    return "other"


def shot(page, tag):
    try:
        SHOTS.mkdir(parents=True, exist_ok=True)
        p = SHOTS / f"{int(time.time())}-{tag}.png"
        page.screenshot(path=str(p), full_page=False)
        print(f"  shot {p}")
    except Exception:
        pass


def fill_form(page, ctx, card, referral, password, dry=False):
    data = page.evaluate(FIELDS)
    if data["captcha"]:
        return "captcha"
    body = data["body"]
    if any(x in body for x in BAN):
        return "banned"
    if any(x in body for x in TAKEN):
        return "taken"
    email = ctx["email"]
    filled = 0
    submit = None
    seen_pw = 0
    for f in data["out"]:
        if f["role"] == "button":
            if re.search(r"sign ?up|create|continue|join|daftar|submit|next", f["label"], re.I):
                submit = f["ref"]
            continue
        kind = classify(f, body)
        sel = f'[data-muse="{f["ref"]}"]'
        try:
            if kind == "email":
                page.fill(sel, email); filled += 1
            elif kind == "password":
                seen_pw += 1
                page.fill(sel, password); filled += 1
            elif kind == "name":
                page.fill(sel, ctx["name"]); filled += 1
            elif kind == "referral" and referral:
                page.fill(sel, referral); filled += 1
            elif kind == "card" and card:
                page.fill(sel, card["number"].replace(" ", "")); filled += 1
            elif kind == "expiry" and card:
                page.fill(sel, card["exp"]); filled += 1
            elif kind == "cvc" and card:
                page.fill(sel, card["cvc"]); filled += 1
            elif kind == "postal" and card:
                page.fill(sel, card.get("zip", "")); filled += 1
            elif kind == "terms":
                if not page.is_checked(sel):
                    page.check(sel); filled += 1
        except Exception:
            continue
    print(f"  field terisi: {filled} · tombol submit: {submit}")
    if dry:
        return "dry-filled"
    if any(x in body for x in CARD_ASK) and not card:
        return "need_card"
    if not filled:
        return "no_fields"
    if submit:
        page.click(f'[data-muse="{submit}"]')
    else:
        page.keyboard.press("Enter")
    time.sleep(3)
    return "submitted"


def verifikasi_email(page, email):
    txt = pool.tunggu_email(email)
    if not txt:
        return False
    m = re.search(r'https?://[^\s"<>]+', txt)
    if m and "muse.ai" in m.group(0):
        page.goto(m.group(0), wait_until="domcontentloaded", timeout=45000); time.sleep(3); return True
    c = re.search(r"\b(\d{4,8})\b", re.sub(r"https?://\S+", "", txt))
    if c:
        try:
            page.fill('input[type=text],input:not([type])', c.group(1)); page.keyboard.press("Enter"); time.sleep(3); return True
        except Exception:
            pass
    return False


def run_one(code, dry=False, headed=True):
    email, proxy, card = pool.new_email(), pool.pick_proxy(), pool.pick_card()
    password = pool.rand(10) + "Aa1!"
    ctx = {"email": email, "name": "Muse User"}
    profile = pool.BASE / "profiles" / email
    profile.mkdir(parents=True, exist_ok=True)
    proxy_cfg = None
    if proxy and os.environ.get("HERMES_MUSE_PROXY", "0") == "1":
        hostport = proxy.split("://", 1)[-1].split("@")[-1]
        proxy_cfg = {"server": f"socks5://{hostport}"}
        if "@" in proxy:
            print("  catatan: proxy ber-auth — pastikan gost 127.0.0.1:1081 dipakai di proxies.txt")
    with sync_playwright() as p:
        b = p.chromium.launch_persistent_context(
            str(profile), headless=not headed, proxy=proxy_cfg, locale="en-US",
            timezone_id="Asia/Jakarta", viewport={"width": 1366, "height": 900}, user_agent=UA,
            args=["--no-sandbox","--disable-blink-features=AutomationControlled"],
            executable_path=os.environ.get("HERMES_CHROME","/opt/google/chrome/chrome"))
        page = b.pages[0] if b.pages else b.new_page()
        page.goto(JOIN, wait_until="domcontentloaded", timeout=45000)
        time.sleep(2)
        shot(page, "join")
        r = "unknown"
        for step in range(12):
            r = fill_form(page, ctx, card, code, password, dry=dry)
            print(f"[{email}] langkah {step+1}: {r}")
            shot(page, f"step{step+1}-{r}")
            if dry:
                break
            if r in ("banned", "captcha", "need_card", "no_fields"):
                break
            if r == "submitted":
                body = page.content().lower()
                if any(x in body for x in SUCCESS) or "dashboard" in page.url:
                    r = "created"; break
                if any(x in body for x in VERIFY):
                    r = "verify"
                    if verifikasi_email(page, email):
                        continue
                    break
                if any(x in body for x in BAN):
                    r = "banned"; break
                continue
        if dry:
            print(f"dry-run: {email} | proxy {proxy or '-'} | kartu {card.get('last4') if card else '-'}")
            b.close()
            return
        pool.add_account(email, code, proxy, card["number"] if card else "")
        pool.set_status(email, r)
        if r == "banned":
            pool.mark_proxy(proxy, dead=True)
        if card and r in ("created", "verify"):
            pool.bump_card(card["number"])
        pool.save_creds(email, password)
        print(f"HASIL {r} | {email} | {page.url}")
        b.close()


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--code", required=True)
    r.add_argument("--count", type=int, default=1)
    r.add_argument("--dry-run", action="store_true")
    r.add_argument("--headless", action="store_true")
    sub.add_parser("status")
    sub.add_parser("pending")
    a = ap.parse_args()
    if a.cmd == "status":
        pool.status(); return
    if a.cmd == "pending":
        for e, c, d in pool.pending_redeem():
            print(f"{e}\t{c}\t{max(0,(d-time.time())/3600):.1f}j")
        return
    for _ in range(a.count):
        try:
            run_one(a.code, dry=a.dry_run, headed=not a.headless)
        except SystemExit as e:
            print(e); break
        except Exception as e:
            print(f"gagal: {e}")
        time.sleep(5)


if __name__ == "__main__":
    main()
