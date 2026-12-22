#!/usr/bin/env python3
"""cdp_validate.py — sapu discovery-config semua resource lewat validator CDP (TANPA API key, TANPA biaya).

Pakai:
  python3 cdp_validate.py https://data-bot.my.id/x402/            # satu basis URL
  python3 cdp_validate.py --katalog /var/www/x402/katalog-final.json
  python3 cdp_validate.py --slug dorklib --slug preflight

Keluaran: ringkas per slug (valid / sebab gagal) + ringkasan sebab terbanyak + JSON ke cdp-validasi.json.
Exit 1 bila ada yang tidak valid, supaya bisa dipakai sebagai gerbang.
"""
import json, sys, concurrent.futures as cf
import requests

VALIDATOR = "https://api.cdp.coinbase.com/platform/v2/x402/validate"
UA = {"User-Agent": "cdp-validate/1.0"}


def slug_dari_katalog(path):
    d = json.load(open(path))
    for k in ("produk", "products", "items"):
        if isinstance(d.get(k), list):
            return [x["slug"] for x in d[k] if x.get("slug")]
    if isinstance(d, list):
        return [x["slug"] for x in d if x.get("slug")]
    raise SystemExit("katalog tidak memuat daftar produk")


def uji(url):
    try:
        r = requests.post(VALIDATOR, json={"resource": url, "method": "GET"}, headers=UA, timeout=45)
        d = r.json()
        gagal = [(x.get("check"), str(x.get("detail"))[:160]) for x in (d.get("preflight") or []) if not x.get("passed")]
        return url, bool(d.get("valid")), (d.get("simulation") or {}).get("outcome"), gagal
    except Exception as e:
        return url, False, type(e).__name__, [("exception", type(e).__name__)]


def main():
    args = sys.argv[1:]
    urls = []
    if "--katalog" in args:
        p = args[args.index("--katalog") + 1]
        basis = "https://data-bot.my.id/x402/"
        urls = [basis + s + ".php" for s in slug_dari_katalog(p)]
    elif "--slug" in args:
        basis = "https://data-bot.my.id/x402/"
        urls = [basis + a + ".php" for i, a in enumerate(args) if i and args[i - 1] == "--slug"]
    elif args:
        basis = args[0]
        urls = [basis + s + ".php" for s in slug_dari_katalog("/var/www/x402/katalog-final.json")]
    else:
        raise SystemExit(__doc__)

    with cf.ThreadPoolExecutor(6) as ex:
        hasil = list(ex.map(uji, urls))

    sah = [h for h in hasil if h[1] and h[2] == "accepted"]
    for url, ok, out, gagal in hasil:
        if not (ok and out == "accepted"):
            print(f"GAGAL {url.rsplit('/', 1)[-1]:28} outcome={out} " + "; ".join(f"{c}: {d[:80]}" for c, d in gagal[:2]))
    print(f"\nvalid+accepted: {len(sah)}/{len(hasil)}")
    json.dump([{"url": u, "valid": o, "outcome": s, "gagal": g} for u, o, s, g in hasil],
              open("cdp-validasi.json", "w"), indent=1)
    return 0 if len(sah) == len(hasil) else 1


if __name__ == "__main__":
    sys.exit(main())
