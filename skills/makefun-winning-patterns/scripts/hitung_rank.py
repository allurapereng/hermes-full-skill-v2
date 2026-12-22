#!/usr/bin/env python3
"""Rank numerik dari skor server make.fun.

Leaderboard publik menyembunyikan peringkat (`items: []`, `metrics_withheld: true`), tetapi
`/api/competitions/<slug>/submissions?limit=100` (paginasi `next_cursor`) memuat `score.value`
tiap entri. Rank = 1 + jumlah entri yang LEBIH BAIK; entri berskor identik dilaporkan sebagai
rentang karena tie-break resmi (bytes dossier) tidak bisa diketahui dari luar.

ARAH METRIK: default `besar lebih baik` (win-rate mikro, dibagi 10.000 -> persen). Untuk bounty yang
dinilai CPU/waktu/ukuran pakai `--kecil`: rank = 1 + jumlah entri dengan skor LEBIH KECIL, dan skor
ditampilkan sebagai detik (skor mentah = mikrodetik). Salah arah = seluruh laporan rank salah tanpa error.

Pakai: python3 hitung_rank.py <slug> [handle-prefix] [--kecil]
"""
import json
import os
import sys
import time
import urllib.request

UA = {"User-Agent": "Mozilla/5.0"}
CACHE = "/tmp/cache-sub-{}.json"


def get(url, tries=4):
    for i in range(tries):
        try:
            return json.loads(urllib.request.urlopen(
                urllib.request.Request(url, headers=UA), timeout=60).read())
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(2 + 3 * i)


def harvest(slug, refresh=False):
    path = CACHE.format(slug)
    if os.path.exists(path) and not refresh:
        return json.load(open(path))
    base = ("https://make.fun/api/competitions/%s/submissions?limit=100" % slug)
    rows, cursor, page = [], None, 0
    while True:
        d = get(base + ("&cursor=%s" % cursor if cursor else ""))
        for x in d.get("items") or []:
            sc = x.get("score") or {}
            rows.append({"id": x.get("id"), "handle": x.get("handle"),
                         "score": sc.get("value") if isinstance(sc, dict) else None,
                         "status": x.get("status")})
        cursor = d.get("next_cursor")
        page += 1
        if page % 40 == 0:
            print("  %d halaman, %d baris" % (page, len(rows)), flush=True)
        if not cursor or page > 400:
            break
    json.dump(rows, open(path, "w"))
    return rows


def main():
    argv = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = {a for a in sys.argv[1:] if a.startswith("--")}
    if not argv:
        print(__doc__)
        return 2
    slug = argv[0]
    prefix = argv[1] if len(argv) > 1 else "anazbid"
    # kecil = 1 bila diminta eksplisit, atau bila slug jelas kelas waktu/ukuran
    kecil = ("--kecil" in flags) or any(
        t in slug for t in ("diff-speed", "speed", "squeeze", "benchmark"))
    rows = harvest(slug, refresh="--segar" in flags)
    scored = [r for r in rows if isinstance(r.get("score"), (int, float))]
    scored.sort(key=(lambda r: r["score"]) if kecil else (lambda r: -r["score"]))
    div = 1e6 if kecil else 10000.0
    unit = "%s s" if kecil else "%s%%"

    def fmt(v):
        return ("%.2f s" % (v / 1e6)) if kecil else ("%.2f%%" % (v / 10000.0))

    print("%s: %d submission, %d ber-skor, arah=%s, terbaik %s %s" % (
        slug, len(rows), len(scored), "kecil" if kecil else "besar",
        scored[0]["handle"] if scored else "-", fmt(scored[0]["score"]) if scored else "-"))
    for r in rows:
        if not (r.get("handle") or "").lower().startswith(prefix.lower()):
            continue
        if not isinstance(r.get("score"), (int, float)):
            print("  %s %s belum ber-skor" % (r["id"][:13], r["status"]))
            continue
        if kecil:
            better = sum(1 for s in scored if s["score"] < r["score"])
        else:
            better = sum(1 for s in scored if s["score"] > r["score"])
        same = sum(1 for s in scored if s["score"] == r["score"])
        rng = "%d..%d" % (better + 1, better + same) if same > 1 else str(better + 1)
        print("  %s %s -> rank %s dari %d (kolam %d)" % (
            r["id"][:13], fmt(r["score"]), rng, len(scored), len(rows)))
    print("  top5:", [(r["handle"], fmt(r["score"])) for r in scored[:5]])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
