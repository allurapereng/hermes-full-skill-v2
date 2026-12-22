#!/usr/bin/env python3
"""browserd.py — browser persisten (Chrome/CDP) untuk browser-signup.

Jalankan sekali, biarkan hidup:
  python3 browserd.py                       # headless, tanpa proxy
  HERMES_PROXY=1 python3 browserd.py        # pakai proxy utama (/root/.secrets/proxy-utama.txt)
  HERMES_HEADLESS=0 xvfb-run -a python3 browserd.py   # headful di Xvfb (menembus CF lebih baik)
  HERMES_CDP_PORT=9455 HERMES_PROFILE=~/.hermes/browser-profile
"""
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

PORT = int(os.environ.get("HERMES_CDP_PORT", "9455"))
PROFILE = Path(os.environ.get("HERMES_PROFILE", "~/.hermes/browser-profile")).expanduser()
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
PROXY_F = "/root/.secrets/proxy-utama.txt"

STEALTH = """
Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
Object.defineProperty(navigator, 'languages', {get: () => ['en-US', 'id-ID', 'id']});
Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]});
window.chrome = window.chrome || {runtime: {}};
const _q = navigator.permissions && navigator.permissions.query;
if (_q) { navigator.permissions.query = (p) => (p && p.name === 'notifications'
  ? Promise.resolve({state: Notification.permission}) : _q.call(navigator.permissions, p)); }
"""


def proxy_playwright():
    """HERMES_PROXY=1 → baca host:port:user:pass dari /root/.secrets/proxy-utama.txt."""
    nilai = os.environ.get("HERMES_PROXY", "")
    if not nilai:
        return None
    if nilai in ("1", "ya", "true"):
        if not os.path.exists(PROXY_F):
            return None
        nilai = open(PROXY_F).read().strip()
    bagian = nilai.split(":")
    if len(bagian) == 4:
        host, port, user, sandi = bagian
        # Chromium/Playwright tak bisa SOCKS5 ber-auth → relay lokal gost tanpa auth
        relay = "socks5://127.0.0.1:1081"
        if not _port_hidup("127.0.0.1", 1081):
            subprocess.Popen(["/root/gost/gost", f"-L={relay}", f"-F=socks5://{user}:{sandi}@{host}:{port}"],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
            for _ in range(20):
                time.sleep(0.5)
                if _port_hidup("127.0.0.1", 1081):
                    break
        return {"server": relay}
    return {"server": nilai}


def _port_hidup(host, port):
    import socket
    try:
        s = socket.create_connection((host, port), timeout=1)
        s.close()
        return True
    except OSError:
        return False


def main():
    PROFILE.mkdir(parents=True, exist_ok=True)
    proxy = proxy_playwright()
    headless = os.environ.get("HERMES_HEADLESS", "1") != "0"
    with sync_playwright() as p:
        opsi = dict(
            user_data_dir=str(PROFILE),
            headless=headless,
            channel=os.environ.get("HERMES_CHANNEL", "chrome"),
            args=[
                f"--remote-debugging-port={PORT}",
                "--disable-blink-features=AutomationControlled",
                "--no-first-run",
                "--no-default-browser-check",
                "--window-size=1366,850",
            ],
            locale="id-ID",
            timezone_id="Asia/Jakarta",
            viewport={"width": 1366, "height": 850},
            user_agent=UA,
        )
        if proxy:
            opsi["proxy"] = proxy
        ctx = p.chromium.launch_persistent_context(**opsi)
        ctx.add_init_script(STEALTH)
        try:
            open("/tmp/hermes-browserd.pid", "w").write(str(os.getpid()))
        except Exception:
            pass
        print(f"CDP http://127.0.0.1:{PORT} | profil {PROFILE} | headless={headless} | proxy={bool(proxy)}", flush=True)
        signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
        while True:
            time.sleep(3600)


if __name__ == "__main__":
    main()
