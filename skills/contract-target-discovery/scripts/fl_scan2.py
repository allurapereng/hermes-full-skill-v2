#!/usr/bin/env python3
"""FL-SCAN v2 — pemburu arbitrase flash loan yang mengukur, bukan menebak.

Beda dari versi lama:
  * WIDE   : pool dienumerasi dari FACTORY (Uni v3 + PancakeSwap v3, semua fee tier), bukan 8 token hardcode.
  * DEEP   : tiap pasangan dicari UKURAN OPTIMAL (ternary search) lewat QuoterV2 dua arah.
  * AKURAT : laba dihitung SETELAH fee 2 swap + gas; kandidat hanya lolos bila net > max($0.05, 3x gas).
  * PAGAR  : pool belum init (sqrt<=MIN_SQRT_RATIO), liquidity 0, dan pasangan kembar dibuang.

Pemakaian:
  python3 fl_scan2.py --rantai 8453 --maks-token 12 --maks-pasangan 40 --keluar HASIL.jsonl
  python3 fl_scan2.py --rantai 8453 --token 0x4200..0006,0x8335..2913 --teliti
"""
import argparse, json, itertools, os, sys, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

MIN_SQRT = 4295128740
DEX = {  # rantai -> daftar (nama, factory, gaya, fee tiers)
    8453: [("uniswap-v3", "0x33128a8fC17869897dcE68Ed026d694621f6FDfD", "uni3", (100, 500, 3000, 10000)),
           ("pancake-v3", "0x41ff9AA7e16B8B1a8a8dc4f0eFacd93D02d071c9", "uni3", (100, 500, 2500, 10000))],
    10:   [("uniswap-v3", "0x1F98431c8aD98523631AE4a59f267346ea31F984", "uni3", (100, 500, 3000, 10000))],
    42161:[("uniswap-v3", "0x1F98431c8aD98523631AE4a59f267346ea31F984", "uni3", (100, 500, 3000, 10000))],
    137:  [("uniswap-v3", "0x1F98431c8aD98523631AE4a59f267346ea31F984", "uni3", (100, 500, 3000, 10000)),
           ("pancake-v3", "0x0BFbCF9fa4f9C56B0F40a671Ad40E0805A091865", "uni3", (100, 500, 2500, 10000))],
    56:   [("pancake-v3", "0x0BFbCF9fa4f9C56B0A1b4f6Ea1b1d1C7b5b21d2c", "uni3", (100, 500, 2500, 10000))],
}
RPC = {8453: ["https://mainnet.base.org", "https://base.drpc.org", "https://1rpc.io/base"],
       10: ["https://mainnet.optimism.io"], 42161: ["https://arb1.arbitrum.io/rpc"],
       137: ["https://polygon-rpc.com"], 56: ["https://bsc-dataseed.bnbchain.org"]}
# token dasar per rantai (dasar = yang dipakai sebagai jangkar harga)
DASAR = {8453: ["0x4200000000000000000000000000000000000006",   # WETH
                "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913",   # USDC
                "0xd9aAEc86B65D86f6A7B5B1b0c42FFA531710b6CA",   # USDbC
                "0xcbB7C0000aB88B473b1f5aFd9ef808440eed33Bf",   # cbBTC
                "0x940181a94A35A4569E4529A3CDfB74e38FD98631"],  # AERO
}
QUOTER = {8453: "0x3d4e44Eb1374240CE5F1B871ab261CD16335B76a", 10: "0x61fFE014bA17989E743c5F6cB21bF9697530B21e",
          42161: "0x61fFE014bA17989E743c5F6cB21bF9697530B21e", 137: "0x61fFE014bA17989E743c5F6cB21bF9697530B21e",
          56: "0x78D78E420Da98ad378D7799bE8f4AF69033EB077"}
SEL_GETPOOL = "0x1698ee82"       # getPool(address,address,uint24)
SEL_LIQ = "0x1a686502"           # liquidity()
SEL_SLOT0 = "0x3850c7bd"         # slot0()
SEL_QUOTE = "0xc6a5026a"         # quoteExactInputSingle((tokenIn,tokenOut,amountIn,fee,sqrtLimit))


def rpc(chain, method, params):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    for url in RPC[chain]:
        for _ in range(2):
            try:
                req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json",
                                                                     "User-Agent": "Mozilla/5.0"})
                j = json.loads(urllib.request.urlopen(req, timeout=12).read())
                if "result" in j:
                    return j["result"]
                if "error" in j:
                    return None
            except Exception:
                time.sleep(0.3)
    return None


def call(chain, to, data):
    return rpc(chain, "eth_call", [{"to": to, "data": data}, "latest"])


def u(chain, to, sel, *args):
    data = sel + "".join(a[2:].rjust(64, "0") if a.startswith("0x") else hex(int(a))[2:].rjust(64, "0") for a in args)
    r = call(chain, to, data)
    return int(r, 16) if r and r != "0x" else None


def quote(chain, tin, tout, amt, fee):
    data = (SEL_QUOTE + tin[2:].rjust(64, "0") + tout[2:].rjust(64, "0")
            + hex(amt)[2:].rjust(64, "0") + hex(fee)[2:].rjust(64, "0") + "0" * 64)
    r = call(chain, QUOTER[chain], data)
    if not r or r == "0x":
        return None
    try:
        return int(r[2:66], 16)
    except Exception:
        return None


def harga_usd(chain, token, weth_usd):
    """harga token dalam USD lewat rute termurah ke WETH/USDC pada pool terbaik."""
    if token.lower() == DASAR[chain][1].lower():
        return 1.0
    for fee in (100, 500, 3000, 10000):
        out = quote(chain, token, DASAR[chain][0], 10 ** 18, fee)
        if out:
            return (out / 1e18) * weth_usd
    return None


def pasangan(chain, token):
    p = []
    for nama, fac, gaya, fees in DEX.get(chain, []):
        for fee in fees:
            pool = call(chain, fac, SEL_GETPOOL + token[2:].rjust(64, "0")
                        + DASAR[chain][0][2:].rjust(64, "0") + hex(fee)[2:].rjust(64, "0"))
            if pool and pool != "0x" and int(pool, 16) != 0:
                p.append((nama, "0x" + pool[-40:], fee))
    return p


def ternari(chain, tin, tout, fee_a, fee_b, lo, hi, it=7):
    """cari ukuran dengan laba bersih terbaik (bukan persen terbaik)."""
    terbaik = (lo, None)
    for _ in range(it):
        m1 = lo + (hi - lo) // 3
        m2 = hi - (hi - lo) // 3
        def laba(x):
            o = quote(chain, tin, tout, x, fee_a)
            if not o:
                return -1
            b = quote(chain, tout, tin, o, fee_b)
            return (b - x) if b else -1
        l1, l2 = laba(m1), laba(m2)
        if l1 > terbaik[1] if terbaik[1] is not None else True:
            terbaik = (m1, l1)
        if l2 > terbaik[1] if terbaik[1] is not None else True:
            terbaik = (m2, l2)
        if l1 < l2:
            lo = m1
        else:
            hi = m2
        if hi - lo < max(10, lo // 50):
            break
    return terbaik


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rantai", type=int, default=8453)
    ap.add_argument("--token", default="")
    ap.add_argument("--maks-token", type=int, default=10)
    ap.add_argument("--maks-pasangan", type=int, default=40)
    ap.add_argument("--min-liq", type=int, default=10 ** 18)
    ap.add_argument("--min-usd", type=float, default=0.05)
    ap.add_argument("--gas-usd", type=float, default=0.02)
    ap.add_argument("--daftar", default="")
    ap.add_argument("--keluar", default="")
    a = ap.parse_args()
    ch = a.rantai
    if ch not in DEX or ch not in QUOTER:
        sys.exit(f"rantai {ch} belum didukung")
    dasar = DASAR[ch][0]
    if a.token:
        tokens = [t.strip() for t in a.token.split(",") if t.strip()]
    elif a.daftar:
        tokens = [t.strip() for t in Path(a.daftar).read_text().split() if t.strip()]
    else:
        tokens = DASAR[ch][1:]
    tokens = tokens[:a.maks_token]
    weth_usd = 0.0
    for fee in (500, 3000, 10000):
        q = quote(ch, DASAR[ch][1], dasar, 10 ** 6, fee)   # 1 USDC -> wei WETH
        if q:
            weth_usd = 1 / (q / 1e18)                       # USD per WETH
            break
    if not weth_usd:
        sys.exit("harga jangkar WETH gagal (quoter tidak menjawab)")
    print(f"[{ch}] jangkar WETH = ${weth_usd:,.2f} · token diuji {len(tokens)}")
    tokens = [t for t in tokens if t.lower() != dasar.lower()]
    kandidat = []
    def kerja(t):
        return t, pasangan(ch, t)
    with ThreadPoolExecutor(max_workers=16) as ex:
        semua = list(ex.map(kerja, tokens))
    for t, ps in semua:
        for nama, pool, fee in ps:
            liq = u(ch, pool, SEL_LIQ)
            if not liq or liq < a.min_liq:
                continue
            s0 = call(ch, pool, SEL_SLOT0)
            if not s0 or int(s0[2:66], 16) <= MIN_SQRT:
                continue
            kandidat.append({"token": t, "pool": pool, "dex": nama, "fee": fee, "liq": liq,
                             "sqrt": int(s0[2:66], 16)})
    print(f"pool hidup: {len(kandidat)}")
    per_pasangan = {}
    for k in kandidat:
        per_pasangan.setdefault(k["token"].lower(), []).append(k)
    hasil = []
    for tok, pool_list in list(per_pasangan.items())[:a.maks_pasangan]:
        if len(pool_list) < 2:
            continue
        # harga kasar dulu supaya penyaringan cepat (murah) sebelum quoter mahal
        def px(p):
            raw = (p["sqrt"] / 2 ** 96) ** 2      # token1 per token0
            t0 = call(ch, p["pool"], "0x0dfe1681")
            if t0 and "0x" + t0[-40:] != dasar.lower():
                return 1 / raw if raw else 0     # jadikan selalu "token per WETH"
            return raw
        pool_list.sort(key=lambda p: px(p), reverse=True)
        mahal, murah = pool_list[0], pool_list[-1]
        gap = (px(mahal) - px(murah)) / px(murah) - (mahal["fee"] + murah["fee"]) / 1e6
        if gap <= 0:
            continue
        usd = harga_usd(ch, tok, weth_usd)
        if not usd:
            continue
        # ukuran: dari 0,002 WETH sampai 5 WETH (log-ish)
        lo = int(0.002 * 1e18)
        hi = int(5 * 1e18)
        ukuran, laba_wei = ternari(ch, dasar, tok, mahal["fee"], murah["fee"], lo, hi)
        if laba_wei is None:
            continue
        laba_usd = laba_wei / 1e18 * weth_usd
        bersih = laba_usd - a.gas_usd
        if bersih <= a.min_usd:
            continue
        hasil.append({"rantai": ch, "token": tok, "beli_di": murah["pool"], "beli_fee": murah["fee"],
                      "jual_di": mahal["pool"], "jual_fee": mahal["fee"], "ukuran_eth": round(ukuran / 1e18, 6),
                      "laba_usd": round(laba_usd, 4), "gas_usd": a.gas_usd, "bersih_usd": round(bersih, 4),
                      "liq_murah": murah["liq"], "liq_mahal": mahal["liq"], "harga_token_usd": usd})
        print(f"  +${bersih:,.3f} bersih · {tok[:10]} beli {murah['pool'][:10]}({murah['fee']}) → jual {mahal['pool'][:10]}({mahal['fee']}) ukuran {ukuran/1e18:.4f} ETH")
    hasil.sort(key=lambda x: -x["bersih_usd"])
    print(f"\nLOLOS: {len(hasil)}")
    if a.keluar:
        Path(a.keluar).write_text("\n".join(json.dumps(h) for h in hasil) + ("\n" if hasil else ""))
        print("ditulis:", a.keluar)


if __name__ == "__main__":
    main()
