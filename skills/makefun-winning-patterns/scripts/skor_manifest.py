#!/usr/bin/env python3
"""Hitung skor resmi bounty yang dinilai UKURAN (kelas png-squeeze / kompresi lossless).

Pakai SEBELUM submit: bandingkan hasil kita dengan baseline rumah. Di bawah baseline = $0.

Contoh:
python3 skor_manifest.py \\
  --manifest <kit>/practice/reference/manifest.json \\
  --outdir /tmp/pngout \\
  --baseline-dir <kit>/baselines/fixed-paeth/out   # opsional

Struktur yang diharapkan (bentuk kit make.fun):
  manifest.json -> {"instances":[{"id":"i001","key":{"scale_bytes":..,"floor_bytes":..,"target_bytes":..,"theme":"flat"}}]}
  <outdir>/<id>/image.png   (atau <outdir>/<id>/<file>)
"""
import argparse, json, os, sys


def size_of(root: str, iid: str):
    d = os.path.join(root, iid)
    if not os.path.isdir(d):
        return None
    for name in sorted(os.listdir(d)):
        p = os.path.join(d, name)
        if os.path.isfile(p):
            return os.path.getsize(p)
    return None


def points(key, nbytes):
    floor_b, target_b = key["floor_bytes"], key["target_bytes"]
    if floor_b == target_b:
        return 0.0
    return max(0.0, min(1000.0, 1000.0 * (floor_b - nbytes) / (floor_b - target_b)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--outdir", required=True, help="direktori keluaran kita")
    ap.add_argument("--baseline-dir", help="direktori keluaran baseline (opsional)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    m = json.load(open(a.manifest))
    rows, tot, miss = [], 0.0, []
    for it in m.get("instances", []):
        iid, key = it["id"], it["key"]
        n = size_of(a.outdir, iid)
        if n is None:
            miss.append(iid)
            continue
        p = points(key, n)
        tot += p
        base = size_of(a.baseline_dir, iid) if a.baseline_dir else None
        rows.append({"id": iid, "theme": key.get("theme"), "bytes": n,
                     "scale": key.get("scale_bytes"), "poin": round(p, 1),
                     "baseline": base,
                     "delta_pct": round(100.0 * (n - base) / base, 2) if base else None})

    n_ok = len(rows)
    score = 1000.0 * tot / n_ok if n_ok else 0.0
    if a.json:
        print(json.dumps({"score": round(score, 1), "points_mean": round(tot / n_ok, 2) if n_ok else 0,
                          "answered": n_ok, "missing": miss, "rows": rows}, ensure_ascii=False, indent=1))
    else:
        print(f"{'id':6} {'tema':6} {'bytes':>9} {'scale':>9} {'poin':>7} {'vs baseline':>12}")
        for r in rows:
            d = f"{r['delta_pct']:+.1f}%" if r["delta_pct"] is not None else "-"
            print(f"{r['id']:6} {str(r['theme']):6} {r['bytes']:9} {r['scale']:9} {r['poin']:7.1f} {d:>12}")
        print("-" * 58)
        print(f"skor = {score:.0f} dari 1.000.000 · {n_ok} instance" + (f" · HILANG: {miss}" if miss else ""))
        if n_ok < len(m.get('instances', [])):
            print("PERINGATAN: instance hilang = 0 poin untuk gambar itu; jangan submit begini.")
        if a.baseline_dir:
            worse = [r['id'] for r in rows if r['delta_pct'] is not None and r['delta_pct'] > 0]
            if worse:
                print(f"KALAH dari baseline di {len(worse)} instance ({', '.join(worse)}) — perbaiki dulu, jangan kirim.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
