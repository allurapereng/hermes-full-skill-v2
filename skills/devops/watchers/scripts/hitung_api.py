#!/usr/bin/env python3
"""hitung_api.py — tally request waste from a JSONL loop log.

Answers "which loop is burning quota" with three numbers per target: sends,
"already done" replies (duplicates), and 429s (rate-limited). Everything else
is speculation until these are counted.

Usage:
  hitung_api.py LOG.jsonl [--target nama] [--http http] [--status status]
                        [--already "already registered,already exists,duplicate"]
                        [--tail N]

Defaults assume log lines like {"door"|"target": ..., "http": 429, "status": ...}
Any missing field is tolerated; a line without a target becomes "(tanpa-target)".
"Already done" is detected in the whole line text, because providers word it
differently and often return 200 for it.
"""
import argparse
import collections
import json
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("log")
    ap.add_argument("--target", default="door")
    ap.add_argument("--http", default="http")
    ap.add_argument("--status", default="status")
    ap.add_argument("--already", default="already registered,already listed,already exists,already_pending,duplicate")
    ap.add_argument("--tail", type=int, default=0, help="hanya N baris terakhir (0 = semua)")
    a = ap.parse_args()

    frasa = [s.strip().lower() for s in a.already.split(",") if s.strip()]
    rows = []
    with open(a.log, errors="replace") as f:
        for ln in f:
            ln = ln.strip()
            if not ln:
                continue
            try:
                rows.append((json.loads(ln), ln.lower()))
            except Exception:
                rows.append(({}, ln.lower()))
    if a.tail:
        rows = rows[-a.tail:]

    kirim = collections.Counter()
    sudah = collections.Counter()
    limit = collections.Counter()
    gagal = collections.Counter()

    for obj, teks in rows:
        target = str(obj.get(a.target) or obj.get("target") or "(tanpa-target)")
        kirim[target] += 1
        http = obj.get(a.http)
        ok_already = any(f in teks for f in frasa)
        if ok_already:
            sudah[target] += 1
        if str(http) == "429" or "rate limit" in teks or "too many" in teks:
            limit[target] += 1
        elif not ok_already and (http is None or str(http)[0] not in "23"):
            gagal[target] += 1

    total = sum(kirim.values())
    print("  %-22s %7s %8s %6s %6s" % ("TARGET", "kirim", "sudah", "429", "gagal"))
    for t, n in kirim.most_common():
        print("  %-22s %7d %8d %6d %6d" % (t, n, sudah[t], limit[t], gagal[t]))
    print()
    print("  total kirim : %d" % total)
    print("  duplikat    : %d (%.1f%%)" % (sum(sudah.values()), 100.0 * sum(sudah.values()) / max(total, 1)))
    print("  kena 429    : %d (%.1f%%)" % (sum(limit.values()), 100.0 * sum(limit.values()) / max(total, 1)))
    print("  gagal lain  : %d" % sum(gagal.values()))
    print("  -> yang bisa dihemat: %d request (%.1f%%)" % (
        sum(sudah.values()) + sum(limit.values()),
        100.0 * (sum(sudah.values()) + sum(limit.values())) / max(total, 1)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
