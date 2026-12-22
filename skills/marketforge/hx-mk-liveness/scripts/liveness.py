#!/usr/bin/env python3
"""liveness.py v1.0.0 — uji hidup/mati + soft-404 + SPA fallback.
Pakai: python3 liveness.py --url https://toku.agency [--out liveness.jsonl]
Pasif, 2 GET/domain, rps 1. Python 3.10+."""
import argparse, hashlib, json, random, re, time, urllib.parse
import requests

UA = "Mozilla/5.0 (X11; Linux x86_64) MarketForge/1.0"


def title_of(html):
    m = re.search(r"(?is)<title[^>]*>(.*?)</title>", html)
    return re.sub(r"\s+", " ", m.group(1)).strip()[:160] if m else ""


def get(url, timeout):
    try:
        r = requests.get(url, timeout=timeout, headers={"User-Agent": UA}, allow_redirects=True)
        return {"status": r.status_code, "final": r.url, "text": r.text, "bytes": len(r.content),
                "sha256": hashlib.sha256(r.content).hexdigest()}
    except Exception as e:
        return {"status": 0, "final": url, "text": "", "bytes": 0, "sha256": "", "error": type(e).__name__}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--timeout", type=int, default=15)
    ap.add_argument("--out", default="liveness.jsonl")
    ap.add_argument("--rps", type=float, default=1.0)
    a = ap.parse_args()
    u = a.url if a.url.startswith("http") else "https://" + a.url
    base = "{0.scheme}://{0.netloc}".format(urllib.parse.urlparse(u))

    home = get(u, a.timeout)
    time.sleep(1.0 / a.rps)
    probe = get(base + "/__mk404-" + "".join(random.choice("abcdef0123456789") for _ in range(10)), a.timeout)

    t_home, t_probe = title_of(home.get("text", "")), title_of(probe.get("text", ""))
    verdict = "ALIVE"
    note = ""
    if home["status"] == 0:
        verdict, note = "DEAD", home.get("error", "timeout")
    elif home["status"] >= 400:
        verdict, note = "DEAD", "homepage status %d" % home["status"]
    elif re.search(r"(?i)not found|404|parked|domain for sale|coming soon", t_home):
        verdict, note = "SOFT-404", "title: " + t_home
    elif probe["status"] == 200 and (t_probe == t_home or abs(probe["bytes"] - home["bytes"]) < 0.05 * max(home["bytes"], 1)):
        verdict, note = "SPA-FALLBACK", "random path -> 200, mirip homepage"
    elif probe["status"] < 400:
        note = "random path -> %d" % probe["status"]

    rec = {"domain": urllib.parse.urlparse(u).netloc.lower().replace("www.", ""), "url": u,
           "status": home["status"], "final_url": home["final"], "title": t_home, "bytes": home["bytes"],
           "sha256": home["sha256"], "probe_status": probe["status"], "probe_title": t_probe,
           "verdict": verdict, "note": note, "retrieved_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    with open(a.out, "a") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(json.dumps(rec, indent=1))


if __name__ == "__main__":
    main()
