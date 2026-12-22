#!/usr/bin/env python3
"""Mesin hitung Crypto Analyst: EMA/ribbon/volume/RSI lintas TF + skor confluence.

Pakai:
  python3 analis.py --pasangan BTC-USDT
  python3 analis.py --pasangan ETH-USDT --paksa-agregasi   # uji jalur sintesis 4H
"""
import argparse
import json
import urllib.request

UA = {"User-Agent": "Mozilla/5.0"}


def get(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20))


def candles(inst, bar, limit=300):
    d = get(f"https://www.okx.com/api/v5/market/candles?instId={inst}&bar={bar}&limit={limit}")["data"]
    return [dict(t=int(x[0]), o=float(x[1]), h=float(x[2]), l=float(x[3]), c=float(x[4]), v=float(x[5])) for x in d][::-1]


def agregasi_4h(c1h):
    out = []
    for i in range(0, len(c1h) - 3, 4):
        b = c1h[i:i + 4]
        out.append(dict(t=b[0]["t"], o=b[0]["o"], h=max(x["h"] for x in b),
                        l=min(x["l"] for x in b), c=b[-1]["c"], v=sum(x["v"] for x in b)))
    return out


def ema(v, n):
    k = 2 / (n + 1); e = v[0]
    for x in v[1:]:
        e = x * k + e * (1 - k)
    return e


def sma(v, n):
    return sum(v[-n:]) / n if len(v) >= n else None


def rsi(v, n=14):
    if len(v) < n + 2:
        return None
    d = [v[i] - v[i - 1] for i in range(1, len(v))]
    ag = sum(x for x in d[:n] if x > 0) / n
    al = -sum(x for x in d[:n] if x < 0) / n
    for x in d[n:]:
        ag = (ag * (n - 1) + max(x, 0)) / n
        al = (al * (n - 1) + max(-x, 0)) / n
    return 100.0 if al == 0 else 100 - 100 / (1 + ag / al)


def bbw(c, n=20, k=2):
    ws = []
    for i in range(n, len(c) + 1):
        s = c[i - n:i]; m = sum(s) / n
        sd = (sum((x - m) ** 2 for x in s) / n) ** 0.5
        ws.append(4 * sd / m * 100)
    if not ws:
        return None, None
    w = ws[-1]
    return w, sum(1 for x in ws if x <= w) / len(ws) * 100


def vote(c, r):
    cl = [x["c"] for x in c][-150:]
    if len(cl) < 60:
        return "mixed"
    e5, e21, e55 = ema(cl, 5), ema(cl, 21), ema(cl, 55)
    px = cl[-1]
    if px > e5 > e21 > e55 and (r or 50) >= 40:
        return "bull"
    if px < e5 < e21 < e55 and (r or 50) <= 60:
        return "bear"
    return "mixed"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pasangan", default="BTC-USDT")
    ap.add_argument("--paksa-agregasi", action="store_true", help="paksa sintesis 4H dari 4x1h")
    a = ap.parse_args()
    inst = a.pasangan
    c15, c1h, c1d, c1w = candles(inst, "15m"), candles(inst, "1H"), candles(inst, "1D"), candles(inst, "1W", 200)
    if a.paksa_agregasi:
        c4h = agregasi_4h(c1h)
        sumber = "SINTESIS 4x1h"
        cek = "OK" if len(c4h) == len(c1h) // 4 else f"BUG {len(c4h)} vs {len(c1h)//4}"
    else:
        c4h = candles(inst, "4H")
        sumber = "NATIVE OKX bar=4H"
        cek = "OK"
    cl4 = [x["c"] for x in c4h]
    e5, e21, e55 = ema(cl4[-150:], 5), ema(cl4[-150:], 21), ema(cl4[-150:], 55)
    r15, r1h, r4 = rsi([x["c"] for x in c15]), rsi([x["c"] for x in c1h]), rsi(cl4)
    rd, rw = rsi([x["c"] for x in c1d]), rsi([x["c"] for x in c1w])
    w, pct = bbw(cl4)
    sma200 = sma([x["c"] for x in c1d], 200)
    px = cl4[-1]
    votes = {"15m": vote(c15, r15), "1H": vote(c1h, r1h), "4H": vote(c4h, r4), "1D": vote(c1d, rd)}
    nb = sum(1 for v in votes.values() if v == "bull")
    nr = sum(1 for v in votes.values() if v == "bear")
    arah = "bull" if nb > nr else ("bear" if nr > nb else "netral")
    n_al = max(nb, nr)
    bracket = "70-85" if n_al == 4 else ("55-70" if n_al == 3 else "50-55")
    hi30 = max(x["h"] for x in c1d[-30:]); lo30 = min(x["l"] for x in c1d[-30:])
    inv = lo30 if arah == "bull" else hi30
    v = [x["v"] for x in c4h]; m20 = sum(v[-21:-1]) / 20
    spike = sum(1 for x in v[-30:] if x > 2 * m20)
    print(f"=== {inst} | sumber 4H: {sumber} | cek agregasi: {cek} | bar 4H: {len(c4h)}")
    print(f"  harga {px:.4f} | RSI 15m {r15:.2f} · 1H {r1h:.2f} · 4H {r4:.2f} · 1D {rd:.2f} · 1W {rw:.2f}")
    print(f"  EMA 4H 5/21/55 = {e5:.2f} / {e21:.2f} / {e55:.2f} | SMA200 1D = {round(sma200,2) if sma200 else 'n/a'}")
    print(f"  posisi vs SMA200: {'DI ATAS' if sma200 and px > sma200 else 'DI BAWAH'}")
    print(f"  ribbon 4H lebar {w:.2f}% (persentil {pct:.0f}) | spike volume 4H (30 bar): {spike}")
    print(f"  rentang 30 hari: {lo30:.2f} - {hi30:.2f}")
    print(f"  skor {n_al}/4 {arah} | bracket {bracket}% | invalidation {inv:.2f} | suara TF {votes}")


if __name__ == "__main__":
    main()
