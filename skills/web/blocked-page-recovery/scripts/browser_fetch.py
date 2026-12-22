#!/usr/bin/env python3
"""browser_fetch.py — fetch a URL that refuses plain curl, from INSIDE a real stealth browser page.

Use for the class where curl gets 403/000 on an API path while the site's own page can reach it:
WAF/bot-management verdicts that key on TLS/JS fingerprint rather than on the IP. Measured case: a
`/vas/api/v1/...` call answered 403 to curl (direct, random Tor, pinned Tor AND a live residential
SOCKS proxy), while the same request issued from a page on the same host, over the same VPS IP,
returned 200 with real JSON - so the browser was the missing ingredient, not a different egress.

  python3 browser_fetch.py <url> <out-file> [--asal https://origin.example] [--tunggu 18]

Notes that cost time before they were learned:
  * the in-page fetch must be SAME-ORIGIN for cookies/credentials to apply -> pass --asal the target's
    own origin, not a neutral page;
  * the sync browser API is bound to its creating thread: keep this a standalone script, never call it
    from worker threads of a bigger program;
  * a challenge/ban page (“Just a moment”, error 1006) is an EGRESS verdict and will NOT be fixed by
    this script - check for those signatures in the body before concluding the trick failed.
"""
import json
import os
import sys
import time


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    url, out = sys.argv[1], sys.argv[2]
    asal = url
    for k in ("--asal",):
        if k in sys.argv:
            asal = sys.argv[sys.argv.index(k) + 1]
    tunggu = 18
    if "--tunggu" in sys.argv:
        tunggu = int(sys.argv[sys.argv.index("--tunggu") + 1])
    try:
        from camoufox.sync_api import Camoufox  # "camoufox" is the import name; newer builds warn Camoucat
    except Exception as e:
        print(json.dumps({"ok": False, "error": "browser package missing: %s" % str(e)[:80]}))
        return 3

    hasil = None
    with Camoufox(headless=True, i_know_what_im_doing=True) as cm:
        pg = cm.new_page()
        try:
            pg.goto(asal, wait_until="domcontentloaded", timeout=60000)
        except Exception:
            pass
        time.sleep(max(2, tunggu // 4))          # let the SPA settle before same-origin fetch
        skrip = """
        async (u) => {
          const r = await fetch(u, {credentials: 'include', headers: {'accept': 'application/json'}});
          const t = await r.text();
          return {status: r.status, body: t.slice(0, 400000)};
        }
        """
        try:
            hasil = pg.evaluate(skrip, url)
        except Exception as e:
            hasil = {"status": None, "body": "", "galat": str(e)[:200]}
    hasil = hasil or {"status": None, "body": ""}
    body = hasil.get("body") or ""
    try:
        with open(out, "w") as f:
            f.write(body)
    except Exception:
        pass
    # A body that still smells like a wall is a failure even at 200: say so instead of passing it on.
    tanda = ("Just a moment", "Attention Required", "error code: 1006", "error code: 1009")
    dinding = next((t for t in tanda if t in body), None)
    print(json.dumps({"ok": hasil.get("status") == 200 and not dinding, "status": hasil.get("status"),
                      "bytes": len(body), "wall": dinding, "err": hasil.get("galat", "-"),
                      "out": os.path.abspath(out)}))
    return 0 if (hasil.get("status") == 200 and not dinding) else 1


if __name__ == "__main__":
    sys.exit(main())
