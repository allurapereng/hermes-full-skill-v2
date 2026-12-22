#!/usr/bin/env python3
"""ledger.py v1.0.0 — catat pendapatan, hitung net, konversi IDR, rekonsiliasi.
Pakai: python3 ledger.py --in tx.jsonl --out ledger.csv --fx https://open.er-api.com/v6/latest/USD --target IDR
Input JSONL: {"ts","domain","job_id","gross_usd","fee_pct","payout_ref","paid_usd"}
Python 3.10+, tanpa dependensi eksternal."""
import argparse, csv, json, sys, time, urllib.request


def fx_rate(url, target):
    with urllib.request.urlopen(url, timeout=20) as r:
        d = json.load(r)
    rate = d["rates"].get(target)
    if not rate:
        raise SystemExit("kurs %s tidak ada" % target)
    return rate, d.get("time_last_update_utc", "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out", default="ledger.csv")
    ap.add_argument("--fx", default="https://open.er-api.com/v6/latest/USD")
    ap.add_argument("--target", default="IDR")
    ap.add_argument("--ringkas", action="store_true")
    a = ap.parse_args()
    rate, fxdate = fx_rate(a.fx, a.target)
    rows, tot = [], {"gross": 0.0, "fee": 0.0, "net": 0.0}
    per_ref = {}
    for line in open(a.inp):
        if not line.strip():
            continue
        t = json.loads(line)
        gross = float(t.get("gross_usd", 0) or 0)
        pct = float(t.get("fee_pct", 0) or 0)
        fee = round(gross * pct / 100.0, 6)
        net = round(gross - fee, 6)
        tot["gross"] += gross; tot["fee"] += fee; tot["net"] += net
        per_ref[t.get("payout_ref", "")] = per_ref.get(t.get("payout_ref", ""), 0.0) + net
        rows.append({"ts": t.get("ts", ""), "domain": t.get("domain", ""), "job_id": t.get("job_id", ""),
                     "gross_usd": f"{gross:.6f}", "fee_pct": f"{pct:g}", "fee_usd": f"{fee:.6f}",
                     "net_usd": f"{net:.6f}", "fx_rate": f"{rate:g}", "fx_date": fxdate[:30],
                     "net_idr": f"{net * rate:.2f}", "payout_ref": t.get("payout_ref", "")})
    # rekonsiliasi
    mismatch = []
    for line in open(a.inp):
        if not line.strip():
            continue
        t = json.loads(line)
        if t.get("payout_ref") and t.get("paid_usd") is not None:
            exp = per_ref.get(t["payout_ref"], 0.0)
            paid = float(t["paid_usd"])
            if abs(paid - exp) / max(exp, 1e-9) > 0.01:
                mismatch.append({"payout_ref": t["payout_ref"], "net_expected": round(exp, 4), "paid": paid})
    cols = ["ts", "domain", "job_id", "gross_usd", "fee_pct", "fee_usd", "net_usd", "fx_rate", "fx_date", "net_idr", "payout_ref"]
    with open(a.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader()
        for r in rows:
            w.writerow(r)
    # cek ulang dari CSV
    chk = sum(float(r["net_usd"]) for r in rows)
    summary = {"rows": len(rows), "gross_usd": round(tot["gross"], 6), "fee_usd": round(tot["fee"], 6),
               "net_usd": round(tot["net"], 6), "net_idr": round(tot["net"] * rate, 2),
               "fx_rate": rate, "fx_date": fxdate, "mismatch": mismatch,
               "recount_ok": abs(chk - tot["net"]) < 1e-6}
    print(json.dumps(summary, indent=1))
    if a.ringkas:
        print("RINGKAS: gross=$%.2f fee=$%.2f net=$%.2f net_idr=Rp%s" % (
            tot["gross"], tot["fee"], tot["net"], f"{tot['net'] * rate:,.0f}"))


if __name__ == "__main__":
    main()
