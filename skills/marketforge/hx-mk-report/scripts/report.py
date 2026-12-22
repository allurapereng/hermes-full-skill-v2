#!/usr/bin/env python3
"""report.py v1.0.0 — tabel corong TEMUAN/GUGUR + statistik dari kandidat.jsonl.
Pakai: python3 report.py --data kandidat.jsonl --out REPORT-bagian.md
Skema baris: {domain,status:LOLOS|GUGUR|PENDING,mode:auto|semi|manual,model,fee,min_payout,
              method,id_ok,score,gate_failed,evidence,source}
Python 3.10+, offline."""
import argparse, collections, json

GATES = ["LIVENESS", "PAYOUT", "ID", "SCAM", "TOS", "LOBBIES", "DEDUP", "SNAPSHOT"]


def dash(v):
    return "-" if v in (None, "", [], "unknown") else str(v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", default="REPORT-bagian.md")
    ap.add_argument("--top", type=int, default=10)
    a = ap.parse_args()
    rows = [json.loads(l) for l in open(a.data) if l.strip()]
    tot = len(rows)
    st = collections.Counter(r.get("status", "PENDING") for r in rows)
    gates = collections.Counter(r.get("gate_failed", "-") for r in rows if r.get("status") == "GUGUR")
    modes = collections.Counter(r.get("mode", "manual") for r in rows if r.get("status") == "LOLOS")
    if st["LOLOS"] + st["GUGUR"] + st["PENDING"] != tot:
        raise SystemExit("hitungan tidak konsisten")
    lolos = [r for r in rows if r.get("status") == "LOLOS"]
    lolos_auto = [r for r in lolos if r.get("mode") == "auto"]
    gugur = [r for r in rows if r.get("status") == "GUGUR"]
    out = []
    out.append("## Statistik\n")
    out.append(f"- kandidat: {tot}")
    out.append(f"- lolos: {st['LOLOS']} (auto={modes.get('auto',0)}, semi={modes.get('semi',0)}, manual={modes.get('manual',0)})")
    out.append(f"- gugur: {st['GUGUR']} · pending: {st['PENDING']}")
    out.append("- gugur per gate: " + ", ".join(f"{k}={v}" for k, v in gates.most_common()))
    out.append(f"- OTOMATIS-PENUH: {len(lolos_auto)}")
    out.append("\n## TEMUAN (lolos)\n")
    out.append("| domain | model | fee | minimum | metode payout | ID | mode | skor | bukti |")
    out.append("|---|---|---|---|---|---|---|---|---|")
    for r in sorted(lolos, key=lambda x: -float(x.get("score", 0) or 0)):
        out.append("| {domain} | {model} | {fee} | {min_payout} | {method} | {id_ok} | {mode} | {score} | {evidence} |".format(
            **{k: dash(r.get(k)) for k in ("domain", "model", "fee", "min_payout", "method", "id_ok", "mode", "score", "evidence")}))
    out.append("\n## GUGUR\n")
    out.append("| domain | gate | bukti |")
    out.append("|---|---|---|")
    for r in gugur:
        out.append("| {domain} | {gate_failed} | {evidence} |".format(
            **{k: dash(r.get(k)) for k in ("domain", "gate_failed", "evidence")}))
    out.append("\n## 10 TERATAS SIAP JALAN\n")
    for i, r in enumerate(sorted(lolos_auto, key=lambda x: -float(x.get("score", 0) or 0))[:a.top], 1):
        out.append(f"{i}. {r.get('domain')} — {r.get('model')} — skor {r.get('score')}")
    open(a.out, "w").write("\n".join(out) + "\n")
    print("\n".join(out[:12]))
    print("...\nfile:", a.out)


if __name__ == "__main__":
    main()
