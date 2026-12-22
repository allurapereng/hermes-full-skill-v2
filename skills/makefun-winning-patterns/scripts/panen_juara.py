#!/usr/bin/env python3
"""Panen juara make.fun — portabel, stdlib saja.

Aturan yang dikodekan di sini:
  1. pre-check 4 submission pertama: kalau tak satu pun memberi artefak, SKIP (tanpa paginasi penuh)
  2. paginasi penuh (daftar TIDAK diurutkan skor) → 3 skor tertinggi → unduh artefak
  3. top-3 tanpa artefak → tetap SKIP, catat ke SKIP.jsonl
  4. skor <1% atau >100% dicatat sebagai ANOMALI (jangan dipakai sebagai "ilmu")

Pakai:
  python3 panen_juara.py --outdir /brain/hermes/juara slug1 slug2 ...
  python3 panen_juara.py --resolved 30 --outdir ...   # ambil sendiri slug resolved N hari terakhir
"""
import argparse, datetime, json, os, sys, urllib.request

BASE = "https://make.fun/api"
UA = {"User-Agent": "Mozilla/5.0"}


def get(url, raw=False, timeout=60):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read() if raw else json.loads(r.read())


def artifact(sid):
    for phase in ("final", "dev"):
        try:
            b = get(f"{BASE}/submissions/{sid}/artifact.webp?phase={phase}", raw=True)
            if len(b) > 2000:
                return b
        except Exception:
            pass
    return None


def has_artifact(slug):
    try:
        d = get(f"{BASE}/competitions/{slug}/submissions?limit=4")
    except Exception:
        return False
    return any(artifact(i["id"]) for i in d.get("items", [])[:4])


def harvest(slug, outdir, max_pages=260):
    items, cur, pages = [], None, 0
    while pages < max_pages:
        u = f"{BASE}/competitions/{slug}/submissions?limit=100" + (f"&cursor={cur}" if cur else "")
        d = get(u)
        items += d.get("items", [])
        cur = d.get("next_cursor")
        pages += 1
        if not cur:
            break
    scored = [i for i in items if (i.get("score") or {}).get("value")]
    scored.sort(key=lambda i: -i["score"]["value"])
    top = scored[:3]
    rec = {"slug": slug, "n": len(items), "scored": len(scored),
           "top": [{"id": i["id"], "handle": i.get("handle"),
                    "score": i["score"]["value"] / 10000, "title": i.get("title")} for i in top]}
    art_dir = os.path.join(outdir, "artefak")
    os.makedirs(art_dir, exist_ok=True)
    for rank, i in enumerate(top, 1):
        b = artifact(i["id"])
        if b:
            p = os.path.join(art_dir, f"{slug}-r{rank}-{(i.get('handle') or 'x')[:14]}.webp")
            open(p, "wb").write(b)
            rec.setdefault("artefak", []).append(p)
    if rec.get("top"):
        s = rec["top"][0]["score"]
        if s < 1 or s > 100:
            rec["anomali"] = f"skor juara {s:.2f}% di luar 1..100 — jangan dipakai sebagai ilmu"
    if not rec.get("artefak"):
        with open(os.path.join(outdir, "SKIP.jsonl"), "a") as f:
            f.write(json.dumps({"slug": slug, "sebab": "top-3 tanpa artefak"}) + "\n")
        return {"slug": slug, "skip": True}
    json.dump(rec, open(os.path.join(outdir, f"{slug}.json"), "w"), indent=1, ensure_ascii=False)
    return rec


def resolved_slugs(days):
    cut = datetime.datetime.now(datetime.UTC) - datetime.timedelta(days=days)
    items, cur = [], None
    for _ in range(20):
        u = f"{BASE}/competitions?status=resolved&limit=100" + (f"&cursor={cur}" if cur else "")
        d = get(u)
        items += d.get("items", [])
        cur = d.get("next_cursor")
        if not cur:
            break
    out = []
    for c in items:
        dl = c.get("deadline") or ""
        try:
            dt = datetime.datetime.fromisoformat(dl.replace("Z", "+00:00"))
        except Exception:
            continue
        if dt >= cut:
            out.append((c.get("rewardAmount") or 0, c.get("slug")))
    out.sort(reverse=True)
    return [s for _, s in out if s]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("slugs", nargs="*")
    ap.add_argument("--resolved", type=int, default=0, help="ambil slug resolved N hari terakhir")
    ap.add_argument("--outdir", default="/brain/hermes/juara")
    a = ap.parse_args()
    slugs = a.slugs or (resolved_slugs(a.resolved) if a.resolved else [])
    os.makedirs(a.outdir, exist_ok=True)
    for s in slugs:
        try:
            if not has_artifact(s):
                with open(os.path.join(a.outdir, "SKIP.jsonl"), "a") as f:
                    f.write(json.dumps({"slug": s, "sebab": "pre-check: 4 submission tanpa artefak"}) + "\n")
                print(f"{s:52} SKIP (tanpa artefak)", flush=True)
                continue
            r = harvest(s, a.outdir)
            if r.get("skip"):
                print(f"{s:52} SKIP (top-3 tanpa artefak)", flush=True)
            else:
                t = r["top"][0]
                print(f"{s:52} {r['n']:6} sub {r['scored']:6} scored · top {t['score']:6.2f}%"
                      f" @{t['handle']} · art {len(r.get('artefak', []))}"
                      + (f" · {r['anomali']}" if r.get("anomali") else ""), flush=True)
        except Exception as e:
            print(f"{s:52} ERR {e}", flush=True)
