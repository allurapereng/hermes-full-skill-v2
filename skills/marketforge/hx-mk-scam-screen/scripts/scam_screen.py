#!/usr/bin/env python3
"""scam_screen.py v1.0.0 — skor risiko scam berbasis bukti halaman + RDAP.
Pakai: python3 scam_screen.py --domain <domain> --out scam.json
Pasif, maks 6 GET, rps 1. Python 3.10+."""
import argparse, hashlib, html, json, os, re, time, urllib.parse
import requests

UA = "Mozilla/5.0 (X11; Linux x86_64) MarketForge/1.0"
SIGNALS = [
    ("deposit_upfront", 3, r"(?i)(deposit|activation fee|registration fee|pay to (start|join)|upfront (fee|payment))"),
    ("referral_only", 3, r"(?i)(referral only|referral-only|invite to earn|downline|rekrut|ajak teman)"),
    ("no_payout", 2, r"(?i)(no payout page yet|payout coming soon)"),
    ("guaranteed_income", 1, r"(?i)(guaranteed (income|earnings)|risk[ -]free|\$\d+\s?(per|a)\s?(day|hour) guaranteed)"),
    ("social_only", 1, r"(?i)(join our (discord|telegram)|only on discord)"),
]


def text_of(h):
    h = re.sub(r"(?is)<script.*?</script>|<style.*?</style>", " ", h)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--domain", required=True)
    ap.add_argument("--evidence", default="/root/.hermes/staging/marketforge/evidence/scam")
    ap.add_argument("--out", default="scam.json")
    a = ap.parse_args()
    os.makedirs(a.evidence, exist_ok=True)
    dom = a.domain.replace("https://", "").replace("http://", "").strip("/").lower()
    base = "https://" + dom
    ev, snap = {}, {}
    pages = [base, base + "/terms", base + "/pricing"]
    for u in pages:
        try:
            time.sleep(1.0)
            r = requests.get(u, timeout=20, headers={"User-Agent": UA})
            if r.status_code == 200:
                t = text_of(r.content.decode("utf-8", "ignore"))
                ev[u] = t
                fn = os.path.join(a.evidence, re.sub(r"[^a-z0-9]+", "_", u.lower())[:80] + ".html")
                open(fn, "wb").write(r.content)
                snap[u] = hashlib.sha256(r.content).hexdigest()
        except Exception:
            pass
    blob = " ".join(ev.values())
    found, score = [], 0
    for code, w, rx in SIGNALS:
        m = re.search(rx, blob)
        if m:
            score += w
            found.append({"code": code, "weight": w, "quote": blob[max(0, m.start() - 60):m.start() + 120]})
    if not re.search(r"(?i)payout|withdraw|paid|payment", blob):
        score += 2
        found.append({"code": "no_payout", "weight": 2, "quote": "kata payout/withdraw tidak ditemukan di homepage/terms/pricing"})
    created = None
    try:
        time.sleep(1.0)
        r = requests.get("https://rdap.org/domain/" + dom, timeout=20, headers={"User-Agent": UA})
        if r.status_code == 200:
            d = r.json()
            for e in d.get("events", []):
                if e.get("eventAction") == "registration":
                    created = e.get("eventDate", "")[:10]
        if created:
            age = (time.time() - time.mktime(time.strptime(created, "%Y-%m-%d"))) / 86400
            if age < 180:
                score += 2
                found.append({"code": "young_domain", "weight": 2, "quote": "RDAP registration " + created + " (%d hari)" % age})
    except Exception:
        pass
    verdict = "RED" if score >= 6 else ("YELLOW" if score >= 3 else "GREEN")
    rec = {"domain": dom, "score": score, "verdict": verdict, "signals": found,
           "rdap_created": created, "snapshots": snap,
           "retrieved_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    json.dump(rec, open(a.out, "w"), indent=1)
    print(json.dumps({"domain": dom, "score": score, "verdict": verdict,
                      "signals": [s["code"] for s in found], "rdap_created": created}, indent=1))


if __name__ == "__main__":
    main()
