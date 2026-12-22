#!/usr/bin/env python3
"""exec_check.py — kalkulator & penilai futures: ukuran posisi, presisi, expectancy.

Mode:
  --hitung     ukuran posisi dari risiko, plus margin, likuidasi, RR, win-rate impas
  --filtr      bulatkan harga/qty ke tickSize/stepSize dan validasi minNotional
  --eval CSV   baca CSV trade (kolom pnl,fee[,mae,mfe]) -> expectancy, PF, porsi fee, MAE/MFE

Contoh:
  python3 exec_check.py --hitung --entry 100 --sl 98.7 --tp 102.6 --equity 50 --risk-pct 2 --lev 20
  python3 exec_check.py --filtr --harga 100.037 --qty 0.0137 --tick 0.01 --step 0.001 --min-notional 5
  python3 exec_check.py --eval dagang.csv --fee 0.0005

Catatan: pnl pada CSV dianggap sudah bersih dari fee; kolom fee dipakai untuk
menghitung porsi fee terhadap laba kotor. Kode keluar 1 bila hasil evaluasi
menyatakan strategi tidak layak.
"""
from __future__ import annotations

import argparse
import csv
import math
import os
import statistics as st
import sys


def bulat(x: float, langkah: float, arah: str) -> float:
    if langkah <= 0:
        return x
    n = x / langkah
    n = math.floor(n) if arah == "bawah" else math.ceil(n) if arah == "atas" else round(n)
    # hindari 0.30000000000000004
    dec = max(0, -int(math.floor(math.log10(langkah)))) if langkah < 1 else 0
    return round(n * langkah, dec + 2)


def hitung(a) -> int:
    risk_usd = a.equity * a.risk_pct / 100
    sl_dist = abs(a.entry - a.sl)
    if sl_dist <= 0:
        raise SystemExit("SL sama dengan entry")
    qty = risk_usd / sl_dist
    if a.step:
        qty = bulat(qty, a.step, "bawah")
    notional = qty * a.entry
    margin = notional / a.lev
    mmr = a.mmr
    liq = a.entry * (1 - 1 / a.lev + mmr) if a.sl < a.entry else a.entry * (1 + 1 / a.lev - mmr)
    tp_dist = abs(a.tp - a.entry) if a.tp else 0
    fee_usd = 2 * a.fee * notional
    reward = tp_dist * qty - fee_usd
    risk = sl_dist * qty + fee_usd
    rr = (reward / risk) if risk > 0 else 0
    wbe = risk / (risk + reward) if (risk + reward) > 0 else float("nan")

    print(f"risiko      : ${risk_usd:.2f} ({a.risk_pct}% dari ${a.equity:.2f})")
    print(f"jarak SL    : ${sl_dist:.4f} ({sl_dist / a.entry * 100:.2f}% harga)")
    print(f"qty         : {qty}")
    print(f"notional    : ${notional:.2f} · margin @{a.lev}x: ${margin:.2f} ({margin / a.equity * 100:.1f}% ekuitas)")
    print(f"fee putar   : ${fee_usd:.2f} (taker {a.fee*100:.3f}%/sisi × 2)")
    print(f"likuidasi   : ~{liq:.4f} (jarak {abs(liq - a.entry) / a.entry * 100:.2f}%)")
    if tp_dist:
        print(f"RR netto    : {rr:.2f} (reward ${reward:.2f} / risk ${risk:.2f})")
        print(f"win impas   : {wbe*100:.1f}% WR diperlukan agar BEP")
    gagal = []
    if qty <= 0:
        gagal.append("qty 0 setelah pembulatan stepSize")
    if a.min_notional and notional < a.min_notional:
        gagal.append(f"notional ${notional:.2f} < minNotional ${a.min_notional}")
    if sl_dist / a.entry > 0.03:
        gagal.append("jarak SL > 3% harga")
    if abs(a.entry - liq) / a.entry < 2 * sl_dist / a.entry:
        gagal.append("SL lebih dari separuh jarak likuidasi")
    if a.atr and sl_dist < 1.5 * a.atr:
        gagal.append(f"SL {sl_dist:.4f} < 1,5×ATR ({1.5*a.atr:.4f}) = di dalam noise")
    if tp_dist and reward <= 0:
        gagal.append("TP tidak menutup fee")
    print("VERDICT:", "BOLEH ENTRY" if not gagal else "TOLAK — " + "; ".join(gagal))
    return 0 if not gagal else 1


def filtr(a) -> int:
    p = bulat(a.harga, a.tick, "bawah") if a.tick else a.harga
    q = bulat(a.qty, a.step, "bawah") if a.step else a.qty
    n = p * q
    ok = (n >= (a.min_notional or 0)) and q > 0
    print(f"harga {a.harga} -> {p} (tick {a.tick})")
    print(f"qty   {a.qty} -> {q} (step {a.step})")
    print(f"notional {n:.6f} · minNotional {a.min_notional} -> {'OK' if ok else 'TOLAK'}")
    return 0 if ok else 1


def eval_csv(a) -> int:
    if not os.path.isfile(a.eval):
        raise SystemExit(f"berkas tidak ada: {a.eval}")
    pnl, fee, mae, mfe = [], [], [], []
    with open(a.eval, newline="") as f:
        for row in csv.DictReader(f):
            try:
                pnl.append(float(row.get("pnl") or 0))
                fee.append(abs(float(row.get("fee") or 0)))
                if row.get("mae"):
                    mae.append(abs(float(row["mae"])))
                if row.get("mfe"):
                    mfe.append(abs(float(row["mfe"])))
            except ValueError:
                continue
    n = len(pnl)
    if n == 0:
        raise SystemExit("tidak ada baris valid (kolom: pnl,fee[,mae,mfe])")
    menang = [x for x in pnl if x > 0]
    kalah = [x for x in pnl if x < 0]
    wr = len(menang) / n
    avg_w = st.mean(menang) if menang else 0
    avg_l = abs(st.mean(kalah)) if kalah else 0
    ev = wr * avg_w - (1 - wr) * avg_l
    pf = sum(menang) / abs(sum(kalah)) if kalah else float("inf")
    gross_profit = sum(menang)
    fee_total = sum(fee)
    print(f"trade      : {n} · menang {len(menang)} ({wr*100:.1f}%) · kalah {len(kalah)}")
    print(f"net PnL    : ${sum(pnl):+.2f} · gross win ${gross_profit:.2f} · gross loss ${sum(kalah):.2f}")
    print(f"fee total  : ${fee_total:.2f} ({fee_total / gross_profit * 100:.1f}% dari laba kotor)" if gross_profit else f"fee total  : ${fee_total:.2f}")
    print(f"expectancy : ${ev:+.3f}/trade · PF {pf:.2f}")
    print(f"avg win/loss: ${avg_w:.2f} / ${avg_l:.2f} · RR {avg_w/avg_l:.2f}" if avg_l else "")
    if avg_l:
        print(f"win impas  : {avg_l/(avg_w+avg_l)*100:.1f}% (aktual {wr*100:.1f}%)")
    if mae:
        print(f"MAE median : {st.median(mae):.4f} · p90 {sorted(mae)[int(len(mae)*0.9)-1]:.4f}")
    if mfe:
        print(f"MFE median : {st.median(mfe):.4f}")
    layak = ev > 0 and (not gross_profit or fee_total / gross_profit < 0.30)
    print("VERDICT:", "LAYAK DILANJUTKAN" if layak else "HENTIKAN/UBAH — expectancy atau porsi fee tidak sehat")
    return 0 if layak else 1


def main() -> int:
    ap = argparse.ArgumentParser(description="Kalkulator ukuran posisi + penilai strategi futures")
    ap.add_argument("--hitung", action="store_true")
    ap.add_argument("--filtr", action="store_true")
    ap.add_argument("--eval", default="", help="CSV dengan kolom pnl,fee[,mae,mfe]")
    ap.add_argument("--entry", type=float, default=0.0)
    ap.add_argument("--sl", type=float, default=0.0)
    ap.add_argument("--tp", type=float, default=0.0)
    ap.add_argument("--equity", type=float, default=50.0)
    ap.add_argument("--risk-pct", dest="risk_pct", type=float, default=2.0)
    ap.add_argument("--lev", type=float, default=20.0)
    ap.add_argument("--mmr", type=float, default=0.005)
    ap.add_argument("--fee", type=float, default=0.0005, help="fee per sisi (0.0005 = 0.05%%)")
    ap.add_argument("--tick", type=float, default=0.0)
    ap.add_argument("--step", type=float, default=0.0)
    ap.add_argument("--min-notional", dest="min_notional", type=float, default=5.0)
    ap.add_argument("--atr", type=float, default=0.0)
    ap.add_argument("--harga", type=float, default=0.0)
    ap.add_argument("--qty", type=float, default=0.0)
    a = ap.parse_args()

    if a.eval:
        return eval_csv(a)
    if a.filtr:
        if not (a.harga and a.qty):
            raise SystemExit("--filtr butuh --harga dan --qty")
        return filtr(a)
    if a.hitung:
        if not (a.entry and a.sl):
            raise SystemExit("--hitung butuh --entry dan --sl")
        return hitung(a)
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
