#!/usr/bin/env python3
"""agregat_batch.py <n> — gabungkan MATRIX-agent-*.csv batch <n> jadi MATRIX-B<n>.md + statistik.

Pakai dari /root/.hermes/skill-upgrade (atau set UP=...).
File yang dicari: MATRIX-agent-<agen>-b<n>.csv (atau MATRIX-agent-<agen>.csv bila n kosong).
Normalisasi skor: kalau ada nilai >10 dianggap skala 0-100 lalu dibagi 10.
"""
import csv
import glob
import os
import sys

UP = os.environ.get("UP", "/root/.hermes/skill-upgrade")


def num(v):
    try:
        return float(str(v).replace(",", "."))
    except Exception:
        return 0.0


def main():
    n = sys.argv[1] if len(sys.argv) > 1 else ""
    pat = f"MATRIX-agent-*-b{n}.csv" if n else "MATRIX-agent-*.csv"
    rows = []
    for f in sorted(glob.glob(os.path.join(UP, pat))):
        with open(f, encoding="utf-8", errors="replace") as fh:
            for r in csv.DictReader(fh):
                r["agen"] = os.path.basename(f).split("-")[2]
                rows.append(r)
    if not rows:
        print("tidak ada baris untuk pola", pat)
        return 1
    sb = [num(r.get("skor_sebelum")) for r in rows if num(r.get("skor_sebelum")) > 0]
    sa = [num(r.get("skor_sesudah")) for r in rows if num(r.get("skor_sesudah")) > 0]
    if any(x > 10 for x in sa):
        sb = [x / 10 for x in sb]
        sa = [x / 10 for x in sa]
    out = os.path.join(UP, f"MATRIX-B{n}.md" if n else "MATRIX-all.md")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(f"# MATRIX BATCH {n}\n\nBaris: {len(rows)}\n\n")
        fh.write("|skill|kategori|status|sumber|sebelum|sesudah|agen|catatan|\n")
        fh.write("|---|---|---|---|---|---|---|---|\n")
        for r in rows:
            note = str(r.get("catatan", "")).replace("|", "/").replace("\n", " ")[:120]
            fh.write("| %s | %s | %s | %s | %s | %s | %s | %s |\n" % (
                r.get("skill"), r.get("kategori"), r.get("status"), r.get("jumlah_sumber"),
                r.get("skor_sebelum"), r.get("skor_sesudah"), r["agen"], note))
    print("ditulis", out)
    print("baris", len(rows), "| sumber", int(sum(num(r.get("jumlah_sumber")) for r in rows)))
    print("skor rata", round(sum(sb) / max(len(sb), 1), 1), "->", round(sum(sa) / max(len(sa), 1), 1))
    print("per agen", {a: sum(1 for r in rows if r["agen"] == a) for a in sorted({r["agen"] for r in rows}, key=str)})
    return 0


if __name__ == "__main__":
    sys.exit(main())
