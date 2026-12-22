#!/usr/bin/env python3
"""dir_discovery.py v1.0.0 — ekstrak domain kandidat dari daftar markdown (awesome-list).
Pakai: python3 dir_discovery.py --list <url> [--list <url>] --out kandidat.jsonl [--seen f] [--min-score 1]
G1-G12: pasif, 1 rps, tanpa kunci. Python 3.10+."""
import argparse, json, re, sys, time, urllib.parse
import requests

UA = "Mozilla/5.0 (X11; Linux x86_64) MarketForge/1.0"
NOISE = {"github.com", "raw.githubusercontent.com", "gist.github.com", "youtube.com", "youtu.be",
         "twitter.com", "x.com", "medium.com", "discord.gg", "discord.com", "arxiv.org", "reddit.com",
         "linkedin.com", "facebook.com", "instagram.com", "t.me", "telegram.me", "bit.ly", "doi.org",
         "wikipedia.org", "weibo.com", "zhihu.com", "bilibili.com", "habr.com", "producthunt.com",
         "news.ycombinator.com", "google.com", "img.shields.io", "shields.io", "badgen.net",
         "npmjs.com", "pypi.org", "crates.io", "hub.docker.com", "huggingface.co", "gitlab.com",
         "stackoverflow.com", "dev.to", "hashnode.dev", "lu.ma", "eventbrite.com", "coursera.org",
         "udemy.com", "openai.com", "anthropic.com", "google.com", "microsoft.com", "aws.amazon.com",
         "cloud.google.com", "azure.microsoft.com", "docs.google.com", "forms.gle"}
SIGNAL = ["marketplace", "gig", "task", "bounty", "hire", "earn", "get paid", "payout", "x402",
          "agent", "agentic", "mcp", "api", "freelance", "job", "work", "payment", "usdc"]
NEG = ["deprecated", "archived", "dead", "no longer maintained", "shutdown"]

re_url = re.compile(r"https?://[^\s\)\]\>\}'\"`]+", re.I)


def domain_of(u):
    try:
        h = urllib.parse.urlparse(u).hostname or ""
    except Exception:
        return ""
    h = h.lower().rstrip(".")
    if h.startswith("www."):
        h = h[4:]
    return h


def fetch(url, rps, log):
    try:
        time.sleep(1.0 / max(rps, 0.1))
        r = requests.get(url, timeout=25, headers={"User-Agent": UA})
        log.append({"url": url, "status": r.status_code, "bytes": len(r.content)})
        if r.status_code == 200:
            return r.text
    except Exception as e:
        log.append({"url": url, "error": type(e).__name__ + ": " + str(e)[:100]})
    return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="append", required=True)
    ap.add_argument("--out", default="kandidat.jsonl")
    ap.add_argument("--seen", default="")
    ap.add_argument("--min-score", type=int, default=1)
    ap.add_argument("--rps", type=float, default=1.0)
    ap.add_argument("--max-per-domain", type=int, default=60)
    a = ap.parse_args()

    seen = set()
    if a.seen:
        for line in open(a.seen, errors="ignore"):
            try:
                seen.add(json.loads(line).get("domain", ""))
            except Exception:
                pass

    log, per = [], []
    all_rows = []
    for lst in a.list:
        body = fetch(lst, a.rps, log)
        raw = set(re_url.findall(body))
        bydom = {}
        for line in body.splitlines():
            for m in re_url.findall(line):
                d = domain_of(m)
                if not d or d in NOISE or "." not in d:
                    continue
                low = line.lower()
                score = sum(1 for k in SIGNAL if k in low) - 3 * sum(1 for k in NEG if k in low)
                rec = bydom.setdefault(d, {"domain": d, "source_url_verbatim": lst, "score": 0,
                                           "urls": set(), "hint": []})
                rec["score"] = max(rec["score"], score)
                rec["urls"].add(m.split("#")[0].rstrip(".,;)"))
                if len(rec["hint"]) < 3 and score > 0:
                    rec["hint"].append(line.strip()[:120])
        rows = [v for v in bydom.values() if v["score"] >= a.min_score]
        rows.sort(key=lambda x: -x["score"])
        rows = rows[:a.max_per_domain]
        per.append({"list": lst, "raw_urls": len(raw), "domains": len(bydom), "kept": len(rows)})
        for r in rows:
            r["urls"] = sorted(r["urls"])[:3]
            all_rows.append(r)

    uniq = {r["domain"]: r for r in all_rows}
    final = [r for r in uniq.values() if r["domain"] not in seen]
    with open(a.out, "w") as f:
        for r in final:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(json.dumps({"lists": per, "domains_kept": len(final), "dedup_against_seen": len(seen),
                      "top": [(r["domain"], r["score"]) for r in final[:15]]}, indent=1))


if __name__ == "__main__":
    main()
