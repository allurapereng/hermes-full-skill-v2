#!/usr/bin/env python3
"""browse.py — klien CDP ref-based untuk browser-signup (hemat token, satu aksi per langkah)."""
import argparse
import email
import imaplib
import json
import os
import random
import re
import secrets
import signal
import sqlite3
import string
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

CDP = os.environ.get("HERMES_CDP", "http://127.0.0.1:9455")
MAX_EL = int(os.environ.get("HERMES_MAX_EL", "120"))
VAULT = Path(os.environ.get("HERMES_VAULT", "~/.hermes/vault.db")).expanduser()
ALLOWED = [d.strip().lower() for d in os.environ.get("HERMES_ALLOWED_DOMAINS", "").split(",") if d.strip()]
PIDF = "/tmp/hermes-browserd.pid"
HERE = Path(__file__).resolve().parent
PY = sys.executable
PROXY_F = "/root/.secrets/proxy-utama.txt"

SNAP = r"""
(max) => {
  const SEL = 'a[href],button,input,select,textarea,summary,label,[role=button],[role=link],[role=checkbox],[role=radio],[role=tab],[role=switch],[contenteditable=true]';
  const vis = el => { const r = el.getBoundingClientRect(), s = getComputedStyle(el);
    return r.width > 1 && r.height > 1 && s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity > 0.05; };
  const nm = el => (el.getAttribute('aria-label') || el.getAttribute('placeholder') || el.getAttribute('alt') ||
    (el.innerText || '').trim() || el.value || el.getAttribute('name') || '').replace(/\s+/g, ' ').slice(0, 80);
  document.querySelectorAll('[data-href]').forEach(e => e.removeAttribute('data-href'));
  const out = [];
  for (const el of document.querySelectorAll(SEL)) {
    if (out.length >= max) break;
    if (!vis(el)) continue;
    const tag = el.tagName.toLowerCase();
    const role = el.getAttribute('role') || (tag === 'a' ? 'link' : tag === 'button' ? 'button'
      : tag === 'input' ? (el.type === 'submit' ? 'button' : ['checkbox','radio'].includes(el.type) ? el.type : 'input:' + el.type)
      : tag);
    const ref = 'e' + (out.length + 1);
    el.setAttribute('data-href', ref);
    const b = [ref, role, JSON.stringify(nm(el))];
    if (['checkbox','radio'].includes(el.type)) b.push(el.checked ? 'CHECKED' : 'unchecked');
    if (el.disabled || el.getAttribute('aria-disabled') === 'true') b.push('DISABLED');
    if (el.required || el.getAttribute('aria-required') === 'true') b.push('REQUIRED');
    if (el.type === 'password') b.push('val=***');
    else if (el.value && el.value.length < 40) b.push('val=' + JSON.stringify(el.value));
    out.push(b.join(' '));
  }
  const errs = [...document.querySelectorAll('[role=alert],[aria-invalid=true],.error,.invalid-feedback,.field-error')]
    .map(e => (e.innerText || '').trim().replace(/\s+/g, ' ')).filter(Boolean).slice(0, 6);
  return { title: document.title, lines: out, errors: errs, pw: !!document.querySelector('input[type=password]') };
}
"""
CHALLENGE_RE = re.compile(r"just a moment|checking your browser|verify you are human|verify you're human|"
                          r"performing security verification|attention required|cf-challenge|one moment, please|"
                          r"unusual traffic|access denied|blocked", re.I)


def human():
    time.sleep(random.uniform(0.15, 0.55))


def connect(p):
    return p.chromium.connect_over_cdp(CDP)


def page_of(browser):
    ctx = browser.contexts[0]
    return ctx.pages[0] if ctx.pages else ctx.new_page()


def split_ref(page, ref):
    if ":" in ref:
        i, r = ref.split(":", 1)
        return page.frames[int(i[1:])], r
    return page.main_frame, ref


def loc(frame, ref):
    return frame.locator(f'[data-href="{ref}"]').first


def cmd_open(page, a):
    host = re.sub(r"^https?://", "", a.url).split("/")[0].lower()
    if ALLOWED and not any(host == d or host.endswith("." + d) for d in ALLOWED):
        print(f"PERINGATAN: {host} di luar allowlist {ALLOWED}")
    page.goto(a.url, wait_until="domcontentloaded", timeout=a.timeout)
    print(f"OK {page.title()} | {page.url}")


def cmd_snapshot(page, a):
    print(f"URL {page.url}\nTITLE {page.title()}")
    lines, errs, pw = [], [], False
    for i, fr in enumerate(page.frames):
        try:
            r = fr.evaluate(SNAP, MAX_EL)
        except Exception:
            continue
        if r["errors"]:
            errs += r["errors"]
        pw = pw or r["pw"]
        pre = "" if i == 0 else f"f{i}:"
        lines += [f"{pre}{l}" for l in r["lines"]]
    start = a.offset
    for l in lines[start:start + MAX_EL]:
        print(l)
    if len(lines) > start + MAX_EL:
        print(f"… {len(lines) - start - MAX_EL} elemen lagi → snapshot --offset {start + MAX_EL}")
    if errs:
        print("ERRORS " + " | ".join(errs))
    if pw:
        print("FORM-PASSWORD ada")
    isi = ""
    try:
        isi = page.inner_text("body")[:4000]
    except Exception:
        pass
    if CHALLENGE_RE.search(page.title() + " " + isi):
        print("CHALLENGE terdeteksi → jalankan: bypass (Turnstile) atau bypass --auto (proxy)")


def cmd_click(page, a):
    fr, ref = split_ref(page, a.ref)
    el = loc(fr, ref)
    el.scroll_into_view_if_needed(timeout=5000)
    human()
    el.click(timeout=15000)
    try:
        page.wait_for_load_state("domcontentloaded", timeout=5000)
    except Exception:
        pass
    print(f"OK klik {a.ref}")


def cmd_fill(page, a):
    fr, ref = split_ref(page, a.ref)
    el = loc(fr, ref)
    el.scroll_into_view_if_needed(timeout=5000)
    human()
    el.fill(a.value, timeout=15000)
    print(f"OK isi {a.ref}")


def cmd_press(page, a):
    page.keyboard.press(a.key)
    human()
    print(f"OK tekan {a.key}")


def cmd_text(page, a):
    print(page.inner_text("body", timeout=10000)[: a.limit])


def cmd_shot(page, a):
    path = Path(a.out or "/tmp/hermes-shot.png")
    page.screenshot(path=str(path), full_page=False)
    print(f"OK screenshot {path}")


def cmd_otp(page, a):
    if not os.environ.get("HERMES_IMAP_HOST"):
        print("OTP butuh env HERMES_IMAP_HOST/USER/PASS (atau pakai email catch-all)")
        return
    host, user, pwd = os.environ["HERMES_IMAP_HOST"], os.environ["HERMES_IMAP_USER"], os.environ["HERMES_IMAP_PASS"]
    pat = re.compile(a.pattern)
    deadline = time.time() + a.timeout
    while time.time() < deadline:
        try:
            with imaplib.IMAP4_SSL(host) as m:
                m.login(user, pwd)
                m.select(os.environ.get("HERMES_OTP_FOLDER", "INBOX"))
                crit = f'(UNSEEN FROM "{a.sender}")' if a.sender else "(UNSEEN)"
                _, ids = m.search(None, crit)
                for mid in ids[0].split()[-5:]:
                    _, data = m.fetch(mid, "(RFC822)")
                    msg = email.message_from_bytes(data[0][1])
                    body = ""
                    for part in msg.walk():
                        if part.get_content_type() in ("text/plain", "text/html"):
                            body += part.get_payload(decode=True).decode(errors="ignore")
                    hit = pat.search(body)
                    if hit:
                        m.store(mid, "+FLAGS", "\\Seen")
                        print("OTP " + (hit.group(1) if hit.groups() else hit.group(0)))
                        return
        except Exception as e:
            print(f"[otp] {e}", file=sys.stderr)
        time.sleep(5)
    print("OTP tidak ditemukan dalam batas waktu")
    sys.exit(2)


def cmd_pause(page, a):
    print(f"PAUSE {a.reason}\nURL {page.url}")


def cmd_genpass(page, a):
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*-_"
    print("".join(secrets.choice(alphabet) for _ in range(a.length)))


def vault():
    VAULT.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(VAULT)
    con.execute("CREATE TABLE IF NOT EXISTS creds(site TEXT, email TEXT, password TEXT, ts REAL)")
    VAULT.chmod(0o600)
    return con


def cmd_vault_add(page, a):
    con = vault()
    con.execute("INSERT INTO creds VALUES(?,?,?,?)", (a.site, a.email, a.password, time.time()))
    con.commit()
    print(f"OK simpan {a.site} {a.email}")


def cmd_vault_get(page, a):
    con = vault()
    for row in con.execute("SELECT site,email,password FROM creds WHERE site LIKE ?", (f"%{a.site}%",)):
        print(" | ".join(row))


def _masih_challenge(page):
    try:
        judul = page.title()
        isi = page.inner_text("body")[:3000]
    except Exception:
        return True
    return bool(CHALLENGE_RE.search(judul + " " + isi))


def _coba_turnstile(page):
    """Klik kotak Turnstile / tunggu challenge selesai sendiri (sampai 25 dtk)."""
    for fr in page.frames:
        try:
            for sel in ('input[type=checkbox]', 'label', '#challenge-stage'):
                el = fr.locator(sel).first
                if el.count() and el.is_visible():
                    el.click(timeout=3000)
                    break
        except Exception:
            continue
    for _ in range(25):
        time.sleep(1)
        if not _masih_challenge(page):
            return True
    return False


def _mulai_browserd(pakai_proxy):
    env = dict(os.environ, HERMES_CDP_PORT=CDP.rsplit(":", 1)[-1])
    if pakai_proxy:
        env["HERMES_PROXY"] = "1"
    proses = subprocess.Popen([PY, str(HERE / "browserd.py")], env=env, stdout=subprocess.DEVNULL,
                              stderr=subprocess.STDOUT, start_new_session=True)
    with open(PIDF, "w") as f:
        f.write(str(proses.pid))
    for _ in range(30):
        time.sleep(1)
        try:
            urllib.request.urlopen(CDP + "/json/version", timeout=2)
            return True
        except Exception:
            continue
    return False


def _bunuh_browserd():
    try:
        pid = int(open(PIDF).read().strip())
        os.kill(pid, signal.SIGTERM)
    except Exception:
        pass
    try:
        subprocess.run(["pkill", "-f", "browser-signup/scripts/browserd.py"], capture_output=True)
    except Exception:
        pass
    time.sleep(2)


def cmd_bypass(page, a):
    url = page.url
    print("CHALLENGE:", page.title())
    if _coba_turnstile(page):
        print("TEMBUS lewat menunggu/klik Turnstile")
        cmd_snapshot(page, argparse.Namespace(offset=0))
        return
    if not a.auto:
        print("MASIH DIBLOKIR. Jalankan: bypass --auto  (restart browserd memakai proxy utama " + PROXY_F + ")")
        return
    print("Restart browserd dengan proxy utama…")
    _bunuh_browserd()
    if not _mulai_browserd(True):
        print("GAGAL: browserd tidak mau hidup dengan proxy")
        sys.exit(2)
    # halaman baru: sambung ulang lalu buka lagi URL
    with sync_playwright() as p:
        b = connect(p)
        pg = page_of(b)
        pg.goto(url, wait_until="domcontentloaded", timeout=60000)
        time.sleep(3)
        if _masih_challenge(pg):
            if _coba_turnstile(pg):
                print("TEMBUS lewat proxy + Turnstile")
            else:
                print("MASIH DIBLOKIR walau sudah pakai proxy — pakai Camoufox (skill captcha-blokir-bypass) atau pause untuk manusia")
                return
        cmd_snapshot(pg, argparse.Namespace(offset=0))


CMDS = {
    "open": cmd_open, "snapshot": cmd_snapshot, "click": cmd_click, "fill": cmd_fill,
    "press": cmd_press, "text": cmd_text, "shot": cmd_shot, "otp": cmd_otp,
    "pause": cmd_pause, "genpass": cmd_genpass, "vault-add": cmd_vault_add,
    "vault-get": cmd_vault_get, "bypass": cmd_bypass,
}


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    po = sub.add_parser("open"); po.add_argument("url"); po.add_argument("--timeout", type=int, default=45000)
    sub.add_parser("snapshot").add_argument("--offset", type=int, default=0)
    sub.add_parser("click").add_argument("ref")
    par = sub.add_parser("fill"); par.add_argument("ref"); par.add_argument("value")
    sub.add_parser("press").add_argument("key")
    sub.add_parser("text").add_argument("--limit", type=int, default=3000)
    par = sub.add_parser("shot"); par.add_argument("--out", default="")
    par = sub.add_parser("otp"); par.add_argument("--sender", default="")
    par.add_argument("--pattern", default=r"\b(\d{4,8})\b"); par.add_argument("--timeout", type=int, default=120)
    sub.add_parser("pause").add_argument("reason")
    par = sub.add_parser("genpass"); par.add_argument("--length", type=int, default=20)
    par = sub.add_parser("vault-add"); par.add_argument("--site", required=True)
    par.add_argument("--email", required=True); par.add_argument("--password", required=True)
    par = sub.add_parser("vault-get"); par.add_argument("--site", required=True)
    par = sub.add_parser("bypass"); par.add_argument("--auto", action="store_true")

    a = ap.parse_args()
    with sync_playwright() as p:
        b = connect(p)
        page = page_of(b)
        CMDS[a.cmd](page, a)


if __name__ == "__main__":
    main()
