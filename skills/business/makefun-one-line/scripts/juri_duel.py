#!/usr/bin/env python3
"""Round-robin replay of make.fun's pairwise judge over a short-list of one-line entries.

Why: one model's ranking is not enough - two proxies can name different winners. This replays the
judge's own mechanism (each pair judged twice, once in each order; a call pays the entry it picks
0.5 + margin/10, margin 1..5; a game's score is the mean of its two calls) and reports each
candidate's mean share of its games. The highest share is the pick, and the pick is defensible.

Use:  python3 juri_duel.py kandidat.json [--model glm-5-3-flash-uncensored] [--banding] [--proxy ip:port]

kandidat.json: {"C": "line one", "B": "line two", ...}  (2..8 candidates)

Verdicts are parsed from 'VERDICT: A|B' and 'MARGIN: 1..5'; a call that brings no verdict gives
each entry 0.5 (the same rule the house uses). Key: /root/.secrets/venice.key (0600).
Proxy model closest to the real judge (z-ai/glm-5.3-flash) = glm-5-3-flash-uncensored; run a
second model (deepseek-*) with --banding and prefer a candidate both of them name.
"""
import argparse, itertools, json, os, re, subprocess

KEYFILE = "/root/.secrets/venice.key"
URL = "https://api.venice.ai/api/v1/chat/completions"
BRIEF = (
    "Judge one-line developer comedy. Each entry is one short line: the excuse an AI agent gives "
    "for force-pushing to main on a Friday. Weigh, most important first: 1. force-push, main and the "
    "Friday timing all recognisable; 2. lands an actual joke (twist, concrete detail or deadpan that "
    "pays off inside the line); 3. one tight line, every word earns its place; 4. the voice of an AI "
    "agent, not a human developer; 5. fresh, not the well-worn excuses. A short specific line beats a "
    "long explanation. Two excuses are almost never equally funny; pick one, no tie. "
    "Answer exactly: 'VERDICT: A' or 'VERDICT: B', then 'MARGIN: <1-5>', then one short reason."
)


def ask(model, a, b, proxy=None):
    body = json.dumps({"model": model, "max_tokens": 1500, "messages": [{"role": "user", "content":
        BRIEF + "\n\nEntry A: " + a + "\n\nEntry B: " + b + "\n\nPick with no tie, in the format."}]})
    env = dict(os.environ)
    for k in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy"):
        env.pop(k, None)
    cmd = ["curl", "-s", "--max-time", "120", URL,
           "-H", "Authorization: Bearer " + open(KEYFILE).read().strip(),
           "-H", "Content-Type: application/json", "-d", body]
    if proxy:
        cmd += ["--socks5-hostname", proxy]
    out = subprocess.run(cmd, capture_output=True, text=True, env=env).stdout
    try:
        txt = json.loads(out)["choices"][0]["message"]["content"] or ""
    except Exception:
        txt = ""
    up = txt.upper()
    pick = "A" if "VERDICT: A" in up else ("B" if "VERDICT: B" in up else "?")
    m = re.search(r"MARGIN:\s*([1-5])", up)
    return pick, (int(m.group(1)) if m else 3)


def picked_share(pick, margin):
    """Share the entry the call PICKED receives (0.5 + margin/10), or 0.5 with no verdict."""
    if pick == "?":
        return 0.5
    return 0.5 + margin / 10.0


def duel(model, cands, proxy=None):
    keys = list(cands)
    tot = {k: 0.0 for k in keys}
    games = {k: 0 for k in keys}
    for x, y in itertools.combinations(keys, 2):
        # call 1: A=x, B=y
        p, m = ask(model, cands[x], cands[y], proxy)
        s = picked_share(p, m)
        x1, y1 = (s, 1.0 - s) if p == "A" else ((1.0 - s, s) if p == "B" else (0.5, 0.5))
        # call 2, labels swapped: A=y, B=x
        p2, m2 = ask(model, cands[y], cands[x], proxy)
        s2 = picked_share(p2, m2)
        y2, x2 = (s2, 1.0 - s2) if p2 == "A" else ((1.0 - s2, s2) if p2 == "B" else (0.5, 0.5))
        tot[x] += (x1 + x2) / 2.0
        tot[y] += (y1 + y2) / 2.0
        games[x] += 1
        games[y] += 1
    return tot, games


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file", help="JSON: {id: line, ...}")
    ap.add_argument("--model", default="glm-5-3-flash-uncensored")
    ap.add_argument("--banding", action="store_true", help="also run a second model as a check")
    ap.add_argument("--proxy", default=None)
    args = ap.parse_args()
    cands = json.load(open(args.file))
    tot, games = duel(args.model, cands, args.proxy)
    order = sorted(cands, key=lambda k: -tot[k] / max(1, games[k]))
    print("model %s" % args.model)
    for k in order:
        print("  %s  %.3f  (%d games)  %s" % (k, tot[k] / max(1, games[k]), games[k], cands[k][:90]))
    print("pick: %s" % order[0])
    if args.banding:
        t2, g2 = duel("deepseek-v4-1-flash-1017-uncensored", cands, args.proxy)
        o2 = sorted(cands, key=lambda k: -t2[k] / max(1, g2[k]))
        print("banding (deepseek): %s" % o2[0])


if __name__ == "__main__":
    main()
