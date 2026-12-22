#!/usr/bin/env python3
"""pool.py — pool email/proxy/kartu + ledger akun Muse (SQLite)."""
import json
import os
import random
import re
import sqlite3
import string
import time
from pathlib import Path

BASE = Path(os.environ.get("HERMES_MUSE_DIR", "~/.hermes/muse")).expanduser()
DB = BASE / "state.db"
CARD_FILE = Path(os.environ.get("HERMES_CARD_FILE", str(BASE / "cards.json"))).expanduser()
PROXY_FILE = Path(os.environ.get("HERMES_PROXY_FILE", str(BASE / "proxies.txt"))).expanduser()
DOMAIN = os.environ.get("HERMES_EMAIL_DOMAIN", "")
GMAIL = os.environ.get("HERMES_GMAIL_USER", "")
IMAP_HOST = os.environ.get("HERMES_IMAP_HOST", "")
IMAP_USER = os.environ.get("HERMES_IMAP_USER", "")
IMAP_PASS = os.environ.get("HERMES_IMAP_PASS", "")


def db():
    BASE.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB)
    con.execute("""CREATE TABLE IF NOT EXISTS acct(
        email TEXT PRIMARY KEY, code TEXT, proxy TEXT, card TEXT,
        status TEXT, ts REAL, deadline REAL, note TEXT)""")
    con.execute("""CREATE TABLE IF NOT EXISTS proxy_health(
        proxy TEXT PRIMARY KEY, fails INT DEFAULT 0, dead INT DEFAULT 0)""")
    con.commit()
    return con


def rand(n=8):
    return "".join(random.choice(string.ascii_lowercase + string.digits) for _ in range(n))


def new_email() -> str:
    tag = "muse" + rand()
    if DOMAIN:
        return f"{tag}@{DOMAIN}"
    if GMAIL:
        return f"{GMAIL}+{tag}@gmail.com"
    return f"{tag}@example.com"


def pick_proxy() -> str:
    if not PROXY_FILE.exists():
        return ""
    con = db()
    dead = {r[0] for r in con.execute("SELECT proxy FROM proxy_health WHERE dead = 1")}
    live = [l.strip() for l in PROXY_FILE.read_text().splitlines()
            if l.strip() and not l.startswith("#") and l.strip() not in dead]
    if not live:
        raise SystemExit("semua proxy mati — tambah proxy baru")
    used = {r[0] for r in con.execute("SELECT proxy FROM acct")}
    fresh = [p for p in live if p not in used]
    return random.choice(fresh or live)


def mark_proxy(proxy: str, dead=False):
    if not proxy:
        return
    con = db()
    con.execute("INSERT INTO proxy_health(proxy,fails,dead) VALUES(?,1,?) "
                "ON CONFLICT(proxy) DO UPDATE SET fails=fails+1, dead=excluded.dead",
                (proxy, 1 if dead else 0))
    con.commit()


def pick_card():
    if not CARD_FILE.exists():
        return None
    cards = json.loads(CARD_FILE.read_text())
    now = time.time()
    for c in cards:
        if c.get("uses", 0) < c.get("max_uses", 3) and now - c.get("last", 0) > 86400:
            return c
    return None


def bump_card(number: str):
    if not CARD_FILE.exists():
        return
    cards = json.loads(CARD_FILE.read_text())
    for c in cards:
        if c.get("number") == number:
            c["uses"] = c.get("uses", 0) + 1
            c["last"] = time.time()
    CARD_FILE.write_text(json.dumps(cards, indent=2))
    CARD_FILE.chmod(0o600)


def add_account(email, code, proxy, card):
    con = db()
    con.execute("INSERT OR REPLACE INTO acct VALUES(?,?,?,?,?,?,?,?)",
                (email, code, proxy, card or "", "started", time.time(),
                 time.time() + 48 * 3600, ""))
    con.commit()


def set_status(email, status, note=""):
    con = db()
    con.execute("UPDATE acct SET status=?, note=? WHERE email=?", (status, note, email))
    con.commit()


def pending_redeem():
    con = db()
    return list(con.execute(
        "SELECT email, code, deadline FROM acct WHERE status IN ('created','redeem_failed')"))


def save_creds(email, password):
    BASE.mkdir(parents=True, exist_ok=True)
    f = BASE / "creds.txt"
    with f.open("a") as fh:
        fh.write(f"{email}\t{password}\n")
    f.chmod(0o600)


def creds(email):
    p = BASE / "creds.txt"
    if not p.exists():
        return ""
    for l in p.read_text().splitlines():
        if "\t" in l:
            e, pw = l.split("\t", 1)
            if e == email:
                return pw
    return ""


def tunggu_email(alias, pola=r"muse|verify|confirm|login|masuk", batas=120):
    """Ambil isi email terbaru untuk alias; kosong bila IMAP belum disetel."""
    if not (IMAP_HOST and IMAP_USER and IMAP_PASS):
        return ""
    import imaplib, email, time as _t
    rx = re.compile(pola, re.I) if False else None
    try:
        m = imaplib.IMAP4_SSL(IMAP_HOST, timeout=20)
        m.login(IMAP_USER, IMAP_PASS); m.select("INBOX")
        akhir = _t.time() + batas
        while _t.time() < akhir:
            typ, data = m.search(None, f'(TO "{alias}")')
            ids = (data[0].split() if data and data[0] else [])
            if ids:
                typ, isi = m.fetch(ids[-1], "(RFC822)")
                if isi and isinstance(isi[0], tuple):
                    msg = email.message_from_bytes(isi[0][1])
                    gab = []
                    for part in msg.walk():
                        if part.get_content_type() in ("text/plain", "text/html"):
                            c = part.get_payload(decode=True) or b""
                            gab.append(c.decode(part.get_content_charset() or "utf-8", "replace"))
                    teks = "\n".join(gab)
                    if not rx or rx.search(teks):
                        m.logout(); return teks
            _t.sleep(4)
        m.logout()
    except Exception:
        return ""
    return ""


def status():
    con = db()
    for r in con.execute("SELECT email, code, status, deadline, note FROM acct ORDER BY ts DESC LIMIT 50"):
        left = max(0, (r[3] - time.time()) / 3600)
        print(f"{r[2]:<14} {r[0]:<38} {r[1]:<10} sisa {left:.1f} jam {r[4]}")
