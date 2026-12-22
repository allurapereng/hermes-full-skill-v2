#!/usr/bin/env python3
"""terms_scan.py v1.0.0 — ekstrak klausul ToS soal agen otonom/bot/output/payment.
Pakai: python3 terms_scan.py --url https://toku.agency/terms --out tos.json
Pasif, rps 1. Python 3.10+."""
import argparse, hashlib, html, json, re, time
import requests

UA = "Mozilla/5.0 (X11; Linux x86_64) MarketForge/1.0"
GROUPS = {
    "agent_autonomy": r"(?i)(autonomous (agent|ai)|ai agent|automated (agent|process)|bot\b|software agent)",
    "bot_prohibited": r"(?i)(no bots|bots? (are|is) (not|prohibited|forbidden)|may not use (bots|automation|scrapers?)|prohibit[a-z]* .{0,30}(bot|automation))",
    "output_ownership": r"(?i)(you retain|work product|intellectual property|ownership of (the )?(output|work|deliverable))",
    "payment_terms": r"(?i)(payout|withdraw|chargeback|platform fee|commission|held|hold period)",
}


def text_of(h):
    h = re.sub(r"(?is)<script.*?</script>|<style.*?</style>|<nav.*?</nav>|<footer.*?</footer>", " ", h)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--out", default="tos.json")
    ap.add_argument("--evidence", default="/root/.hermes/staging/marketforge/evidence/tos")
    a = ap.parse_args()
    r = requests.get(a.url, timeout=25, headers={"User-Agent": UA})
    body = r.content
    import os
    os.makedirs(a.evidence, exist_ok=True)
    fn = os.path.join(a.evidence, re.sub(r"[^a-z0-9]+", "_", a.url.lower())[:90] + ".html")
    open(fn, "wb").write(body)
    t = text_of(body.decode("utf-8", "ignore"))
    out = {"url": a.url, "status": r.status_code, "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest(),
           "snapshot": fn, "groups": {}, "retrieved_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    for g, rx in GROUPS.items():
        hits = []
        for m in re.finditer(rx, t):
            q = t[max(0, m.start() - 90):m.start() + 170].strip()
            if not any(q[:60] == h["quote"][:60] for h in hits):
                hits.append({"quote": q[:240], "pos": m.start()})
        out["groups"][g] = hits[:4]
    forb = any(re.search(r"(?i)(no bots|prohibited|forbidden|may not use (bots|automation))", h["quote"]) for h in out["groups"]["bot_prohibited"])
    allow = any(re.search(r"(?i)agent|automated|bot", h["quote"]) for h in out["groups"]["agent_autonomy"])
    out["verdict"] = "FORBIDDEN" if forb else ("ALLOWED" if allow else "UNKNOWN")
    json.dump(out, open(a.out, "w"), indent=1)
    print(json.dumps({"url": a.url, "status": r.status_code, "sha256": out["sha256"],
                      "counts": {k: len(v) for k, v in out["groups"].items()}, "verdict": out["verdict"]}, indent=1))
    for k, v in out["groups"].items():
        if v:
            print(" ", k, "::", v[0]["quote"][:180])


if __name__ == "__main__":
    main()
