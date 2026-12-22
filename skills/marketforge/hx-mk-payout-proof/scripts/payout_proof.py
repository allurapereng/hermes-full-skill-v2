#!/usr/bin/env python3
"""payout_proof.py v1.0.0 — cari halaman payout, snapshot, ekstrak minimum/fee/metode.
Pakai: python3 payout_proof.py --domain ugig.net --out payout.json
Pasif, maks 4 halaman, rps 1. Python 3.10+."""
import argparse, hashlib, html, json, os, re, time, urllib.parse
import requests

UA = "Mozilla/5.0 (X11; Linux x86_64) MarketForge/1.0"
KEY = re.compile(r"(?i)(payout|payment|withdraw|fee|pricing|earning|cash ?out|minimum|commission)")
PATHS = ["/payouts", "/fees", "/pricing", "/docs/agent-payouts", "/payout", "/how-it-works", "/skill.md", "/agent.md"]
MONEY = re.compile(r"(?i)(?:\$|usd\s?)\s?(\d+(?:\.\d+)?)|(\d+(?:\.\d+)?)\s?(?:usd|%|percent)")
RAILS = {"stripe": "stripe", "wise": "wise", "paypal": "paypal", "usdc": "usdc", "usdt": "usdt",
         "crypto": "crypto", "bank": "bank", "bitcoin": "btc", "solana": "sol"}


def text_of(h):
    h = re.sub(r"(?is)<script.*?</script>|<style.*?</style>", " ", h)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h)))


def get(u, ev, timeout=20):
    r = requests.get(u, timeout=timeout, headers={"User-Agent": UA})
    if r.status_code != 200:
        return None, r.status_code
    body = r.content
    fn = os.path.join(ev, urllib.parse.urlparse(u).netloc.replace(":", "_") + "__" +
                      re.sub(r"[^a-z0-9]+", "-", urllib.parse.urlparse(u).path.strip("/").lower() or "root")[:60] + ".html")
    open(fn, "wb").write(body)
    return {"url": u, "text": text_of(body.decode("utf-8", "ignore")), "bytes": len(body),
            "sha256": hashlib.sha256(body).hexdigest(), "file": fn}, 200


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--domain", required=True)
    ap.add_argument("--evidence", default="/root/.hermes/staging/marketforge/evidence")
    ap.add_argument("--out", default="payout.json")
    ap.add_argument("--rps", type=float, default=1.0)
    a = ap.parse_args()
    os.makedirs(a.evidence, exist_ok=True)
    os.makedirs(a.evidence + "/payout", exist_ok=True)
    dom = a.domain.replace("https://", "").replace("http://", "").strip("/").lower()
    base = "https://" + dom

    home, st = get(base, a.evidence + "/payout")
    cands = []
    if home:
        for href in re.findall(r'(?i)href=["\']([^"\']+)["\']', open(home["file"], errors="ignore").read()):
            if KEY.search(href):
                full = urllib.parse.urljoin(base + "/", href)
                if urllib.parse.urlparse(full).netloc.endswith(dom) and full not in cands:
                    cands.append(full)
    for p in PATHS:
        u = base + p
        if u not in cands:
            cands.append(u)
    pages, tried = [], []
    for u in cands[:7]:
        time.sleep(1.0 / a.rps)
        try:
            pg, st = get(u, a.evidence + "/payout")
        except Exception as e:
            pg, st = None, str(e)[:60]
        tried.append({"url": u, "status": st})
        if pg and re.search(r"(?i)payout|minimum|fee|withdraw", pg["text"]):
            hits = [s.strip()[:240] for s in re.split(r"(?<=[.!?])\s+", pg["text"]) if KEY.search(s)][:12]
            pg["hits"] = hits
            pages.append(pg)
        if len(pages) >= 3:
            break

    blob = " ".join(p["text"] for p in pages)
    methods = sorted({v for k, v in RAILS.items() if re.search(k, blob, re.I)})
    minm = re.search(r"(?i)minimum(?:\s+payout)?[^.$]{0,40}\$?\s?(\d+(?:\.\d+)?)", blob)
    fee = re.search(r"(?i)(\d+(?:\.\d+)?)\s?%\s?(?:platform|fee|commission)", blob)
    strength = "explicit" if pages and (minm or fee or methods) else ("docs" if pages else "none")
    rec = {"domain": dom, "pages": [{"url": p["url"], "sha256": p["sha256"], "hits": p["hits"]} for p in pages],
           "tried": tried, "methods": methods,
           "min_payout": minm.group(1) if minm else None,
           "fee_pct": fee.group(1) if fee else None,
           "strength": strength, "payout_uncertain": strength in ("implied", "none"),
           "verdict": "LOLOS-PAYOUT" if strength in ("explicit", "docs") else "GUGUR-PAYOUT",
           "retrieved_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    json.dump(rec, open(a.out, "w"), indent=1)
    print(json.dumps({k: rec[k] for k in ("domain", "methods", "min_payout", "fee_pct", "strength", "verdict")}, indent=1))
    print("pages:", [(p["url"], p["sha256"][:12]) for p in pages])


if __name__ == "__main__":
    main()
