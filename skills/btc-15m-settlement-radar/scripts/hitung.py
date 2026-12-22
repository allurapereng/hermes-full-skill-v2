#!/usr/bin/env python3
"""Mesin hitung BTC 15m settlement radar. Stdlib saja.

Pakai:
  python3 hitung.py --uji
  python3 hitung.py --tarik
  python3 hitung.py --strike 96412.50 --spot 96489.20 --sigma-m 0.00042 --menit 30 [--funding 0.06 --oi 0.01 --r15 0.0004 --sesi us] [--market 66]

Aturan dipaku: semua log NATURAL; mu dihitung SEKALI per window dan dipakai semua slot.
"""
import argparse, json, math, statistics, urllib.request

UA = {"User-Agent": "Mozilla/5.0"}
TAU_FLOOR = 0.02
VOL_FLOOR = 0.00020
MU_CAP_FRAC = 0.5
SESI = {"us": 1.00, "london": 1.10, "asia": 1.25, "weekend": 1.30}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.load(r)


def phi(z):
    return 0.5 * (1 + math.tanh(0.7988 * z * (1 + 0.04417 * z * z)))


def sigma_from_candles(closes):
    ret = [math.log(closes[i] / closes[i - 1]) for i in range(1, len(closes))]
    if len(ret) < 2:
        return None, 0
    return max(statistics.stdev(ret), VOL_FLOOR), len(ret)


def hitung(strike, spot, sigma_m, menit, mu=0.0, sesi="us", makro=False):
    tau = max(menit / 60.0, TAU_FLOOR)
    sigma_h = sigma_m * math.sqrt(60) * SESI.get(sesi, 1.0)
    if makro:
        sigma_h *= 1.30
    d = math.log(spot / strike)
    sd = sigma_h * math.sqrt(tau)
    z = (d + mu * tau) / sd
    p_up = min(0.99, max(0.01, phi(z)))
    return dict(tau=tau, sigma_h=sigma_h, sd=sd, z=z, p_up=p_up,
                fair_up_cents=round(p_up * 100), gerak_1m=sigma_m * spot)


def drift(spot_r15, sigma_h, funding=None, oi=None):
    """Bobot 0.5/0.3/0.2, renormalisasi bila suku hilang, lalu tanh + MU_CAP."""
    w = {"r": 0.5, "f": 0.3, "o": 0.2}
    if funding is None:
        w["r"] += w["f"] / 2.0
        w["o"] += w["f"] / 2.0
        w["f"] = 0.0
    if oi is None:
        w["r"] += w["o"] / 2.0
        w["f"] += w["o"] / 2.0
        w["o"] = 0.0
    c = w["r"] * (spot_r15 / sigma_h)
    if w["f"]:
        c += w["f"] * (funding / 0.20)
    if w["o"]:
        c += w["o"] * (oi / 0.03)
    return MU_CAP_FRAC * sigma_h * math.tanh(c), c


def gerbang(z, menit, spot, strike, sigma_m, fair, market=None):
    alasan = []
    if abs(z) < 0.35:
        alasan.append("|z| < 0.35 (strike di pita derau)")
    if menit < 3 and abs(spot - strike) < sigma_m * spot:
        alasan.append("<3 menit dan gap < satu gerak 1m")
    if market is not None and abs(fair - market) < 3:
        alasan.append("edge < 3 sen (tidak lewat fee)")
    return alasan


def tier(z, menit, umur_detik=0, makro=False):
    if umur_detik > 90:
        return "LOW (data basi >90s)"
    az = abs(z)
    if az >= 1.0 and menit >= 20 and not makro:
        return "HIGH"
    if az >= 0.6:
        return "MEDIUM"
    if az >= 0.35:
        return "LOW"
    return "-"


def uji():
    K, sm, mu = 96412.50, 0.00042, 0.0004
    sh = sm * math.sqrt(60)
    rows = [("T+15", 96502.00, 0.75, 0.383, 64.9), ("T+30", 96489.20, 0.50, 0.433, 66.7),
            ("T+45", 96492.00, 0.25, 0.537, 70.5), ("T+55", 96441.00, 0.083, 0.315, 62.3)]
    print("sigma_h = %.7f  (mu = %.4f, dipakai untuk SEMUA slot)" % (sh, mu))
    print("%-5s %12s %6s %13s %8s %7s %8s %8s %9s" % ("slot", "spot", "tau", "s*sqrt(tau)", "z", "P_UP", "z-asli", "P_UP", "selisih"))
    for s, S, tau, zt, pt in rows:
        h = hitung(K, S, sm, tau * 60, mu)
        mu_i = ((zt * sh * math.sqrt(tau)) - math.log(S / K)) / tau
        print("%-5s %12.2f %6.3f %13.7f %8.3f %6.1f%% %8.3f %7.1f%% %+8.1f   (mu implisit %+.6f)"
              % (s, S, tau, h["sd"], h["z"], h["p_up"] * 100, zt, pt, h["p_up"] * 100 - pt, mu_i))
    a = hitung(K, 96502.00, sm, 45, mu)["p_up"]
    b = hitung(K, 96489.20, sm, 30, mu)["p_up"]
    print("\nKlaim 'T+15 -> T+30 P_UP naik 1,8 poin walau spot turun $12,80': %+.1f poin (dengan mu konsisten)" % ((b - a) * 100))
    print("T+55 NO-EDGE: gap $%.2f vs gerak 1m khas $%.2f -> %s" % (96441.00 - K, sm * 96441.00,
          "NO-EDGE" if gerbang(hitung(K, 96441.00, sm, 5, mu)["z"], 5, 96441.00, K, sm, 62) else "-"))


def tarik():
    t = float(get("https://www.okx.com/api/v5/market/ticker?instId=BTC-USDT")["data"][0]["last"])
    c = get("https://www.okx.com/api/v5/market/candles?instId=BTC-USDT&bar=1m&limit=60")["data"]
    closes = [float(x[4]) for x in c][::-1]
    sm, n = sigma_from_candles(closes)
    cb = float(get("https://api.coinbase.com/v2/prices/BTC-USD/spot")["data"]["amount"])
    f = float(get("https://www.okx.com/api/v5/public/funding-rate?instId=BTC-USDT-SWAP")["data"][0]["fundingRate"])
    oi = float(get("https://www.okx.com/api/v5/public/open-interest?instType=SWAP&instId=BTC-USDT-SWAP")["data"][0]["oiCcy"])
    print(json.dumps({"okx_last": t, "coinbase": cb, "komposit_median": (t + cb) / 2,
                      "sigma_m": round(sm, 8), "sigma_m_bps": round(sm * 1e4, 3), "bar_dipakai": n,
                      "funding_rate": f, "funding_annualized": round(f * 3 * 365, 4), "oi_btc": oi}, indent=2))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--uji", action="store_true")
    ap.add_argument("--tarik", action="store_true")
    ap.add_argument("--strike", type=float)
    ap.add_argument("--spot", type=float)
    ap.add_argument("--sigma-m", type=float)
    ap.add_argument("--menit", type=float)
    ap.add_argument("--funding", type=float, default=None, help="funding tahunan desimal (mis. 0.14)")
    ap.add_argument("--oi", type=float, default=None, help="perubahan OI 1 jam sebagai fraksi (mis. 0.01)")
    ap.add_argument("--r15", type=float, default=0.0)
    ap.add_argument("--sesi", default="us", choices=list(SESI))
    ap.add_argument("--makro", action="store_true")
    ap.add_argument("--market", type=float, default=None, help="harga kontrak live dalam sen")
    a = ap.parse_args()
    if a.uji:
        uji()
    elif a.tarik:
        tarik()
    elif a.strike and a.spot and a.sigma_m and a.menit is not None:
        sigma_h = a.sigma_m * math.sqrt(60)
        mu, c = drift(a.r15, sigma_h, a.funding, a.oi)
        h = hitung(a.strike, a.spot, a.sigma_m, a.menit, mu, a.sesi, a.makro)
        gate = gerbang(h["z"], a.menit, a.spot, a.strike, a.sigma_m, h["fair_up_cents"], a.market)
        print(json.dumps({"z": round(h["z"], 4), "p_up_pct": round(h["p_up"] * 100, 1),
                          "fair_up_cents": h["fair_up_cents"], "mu": round(mu, 6), "c": round(c, 4),
                          "tau": round(h["tau"], 3), "sigma_h_sqrt_tau": round(h["sd"], 7),
                          "gerak_1m_usd": round(h["gerak_1m"], 2),
                          "tier": tier(h["z"], a.menit, 0, a.makro),
                          "verdict": "NO-EDGE" if gate else ("UP" if h["p_up"] > 0.5 else "DOWN"),
                          "no_edge_alasan": gate}, indent=2))
    else:
        ap.print_help()
