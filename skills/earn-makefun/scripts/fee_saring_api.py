#!/usr/bin/env python3
"""Saring bounty make.fun yang BENAR-BENAR gratis lewat API per-slug (cepat, paralel).

Pakai:
    python3 fee_saring_api.py            # semua bounty di feed.json
    python3 fee_saring_api.py --maks 40  # batasi jumlah slug

Keluaran: baris "GRATIS pool $N sub M tempat P peluang E slug" (urut peluang) + JSON ke
/root/makefun/GRATIS-VERIFIED.json, siap dipakai memilih entri yang tidak butuh saldo.

Kenapa bukan feed.json: field `entryFeeUsd` di feed SELALU null sehingga daftar gratis dari feed palsu.
Kenapa bukan `makefun.mjs fee show` per slug: benar tapi spawn node per slug (lambat).
JEBAKAN yang script ini hindari: respons API per-slug itu TOP-LEVEL (tidak ada pembungkus `competition`),
`entryFeeUsd` berupa STRING ('1.46'), dan null/"0.00" baru berarti gratis.
"""
import argparse, json, sys, time, urllib.request
import concurrent.futures as cf

FEED = "https://make.fun/feed.json"
API = "https://make.fun/api/competitions/{slug}"
KELUARAN = "/root/makefun/GRATIS-VERIFIED.json"


def ambil(url, ulang=2, timeout=30):
    for i in range(ulang):
        try:
            r = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            return json.loads(urllib.request.urlopen(r, timeout=timeout).read().decode())
        except Exception:
            if i == ulang - 1:
                return {"_galat": True}
            time.sleep(1.2)


def angka(v):
    try:
        return float(v)
    except Exception:
        return 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--maks", type=int, default=0, help="batasi jumlah slug (0 = semua)")
    ap.add_argument("--pekerja", type=int, default=12, help="jumlah permintaan paralel")
    a = ap.parse_args()

    feed = ambil(FEED)
    slug = []
    for it in feed.get("items", []):
        s = (it.get("url") or "").rstrip("/").split("/")[-1]
        if s and not any(x in s for x in ("entrants", "contributed")):
            slug.append(s)
    if a.maks:
        slug = slug[: a.maks]
    if not slug:
        print("tidak ada slug dari feed", file=sys.stderr)
        return 2

    def satu(s):
        d = ambil(API.format(slug=s))
        if d.get("_galat"):
            return None
        return {"slug": s, "judul": (d.get("title") or "")[:46], "kategori": d.get("category"),
                "fee": angka(d.get("entryFeeUsd")), "pool": angka(d.get("rewardAmount")),
                "sub": d.get("submissionCount") or 0, "tempat": d.get("paidPlaces"),
                "buka": bool(d.get("acceptingSubmissions")), "tutup": (d.get("deadline") or "")[:16]}

    with cf.ThreadPoolExecutor(max_workers=a.pekerja) as ex:
        semua = [x for x in ex.map(satu, slug) if x]

    bebas = [x for x in semua if x["fee"] == 0 and x["buka"]]
    for x in bebas:
        x["peluang"] = round(x["pool"] / max(1, x["sub"]), 4)
    bebas.sort(key=lambda x: (-x["peluang"], -x["pool"]))

    print(f"diperiksa {len(semua)} bounty · GRATIS & TERBUKA: {len(bebas)}")
    for x in bebas:
        print(f"  GRATIS pool ${x['pool']:<8.0f} sub {x['sub']:<6} tempat {str(x['tempat'])[:3]:<3} "
              f"peluang {x['peluang']:<8} {x['slug'][:48]} · tutup {x['tutup']}")
    bayar = [x for x in semua if x["fee"] > 0]
    print(f"  (berbayar & dilewati: {len(bayar)} · contoh {[(x['slug'][:26], x['fee']) for x in bayar[:5]]})")
    try:
        open(KELUARAN, "w").write(json.dumps(bebas, indent=1))
        print("disimpan:", KELUARAN)
    except Exception as e:
        print("gagal menyimpan:", e, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
