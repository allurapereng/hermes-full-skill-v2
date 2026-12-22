#!/usr/bin/env python3
"""card_check.py — validasi daftar kartu: BIN (tanpa kunci) dan gerbang Stripe.

Pakai:
  python3 card_check.py --bin 517416
  python3 card_check.py --berkas kartu.txt --sampel 150
  python3 card_check.py --berkas kartu.txt --semua --worker 6 --out kartu-hasil.tsv
"""
import argparse, json, random, subprocess
from concurrent.futures import ThreadPoolExecutor

PK = "pk_test_TYooMQauvdEDq54NiTphI7jx"


def luhn(n):
    s = 0
    for i, d in enumerate(reversed(n)):
        d = int(d)
        if i % 2:
            d *= 2
            if d > 9:
                d -= 9
        s += d
    return s % 10 == 0


def bin_info(bin_):
    for url, hdr in ((f"https://lookup.binlist.net/{bin_}", "Accept-Version: 3"),
                     (f"https://data.handyapi.com/bin/{bin_}", None)):
        cmd = ["curl", "-s", "-m", "20", "-A", "Mozilla/5.0"]
        if hdr:
            cmd += ["-H", hdr]
        keluar = subprocess.run(cmd + [url], capture_output=True, text=True).stdout
        try:
            d = json.loads(keluar)
        except Exception:
            continue
        bank = (d.get("bank") or {}).get("name") or d.get("Issuer")
        negara = (d.get("country") or {}).get("alpha2") or (d.get("Country") or {}).get("A2")
        print(f"{url.split('/')[2]}: skema={d.get('scheme') or d.get('Scheme')} tipe={d.get('type') or d.get('Type')} bank={bank} negara={negara}")


def tokenisasi(baris):
    p, mm, yy, cvv = baris.split("|")
    keluar = subprocess.run(["curl", "-s", "-m", "20", "-X", "POST", "https://api.stripe.com/v1/tokens",
                             "-u", f"{PK}:", "-d", f"card[number]={p}", "-d", f"card[exp_month]={mm}",
                             "-d", f"card[exp_year]={yy}", "-d", f"card[cvc]={cvv}"],
                            capture_output=True, text=True).stdout
    try:
        d = json.loads(keluar)
    except Exception:
        return baris, "parse"
    if "error" in d:
        return baris, d["error"].get("code", "error")
    return baris, "OK:" + d.get("card", {}).get("brand", "")


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--bin")
    a.add_argument("--berkas")
    a.add_argument("--sampel", type=int, default=0)
    a.add_argument("--semua", action="store_true")
    a.add_argument("--worker", type=int, default=6)
    a.add_argument("--out", default="kartu-hasil.tsv")
    a.add_argument("--kontrol", action="store_true", help="tambahkan kontrol negatif Luhn rusak")
    o = a.parse_args()
    if o.bin:
        bin_info(o.bin)
    if o.berkas:
        baris = [x.strip() for x in open(o.berkas) if x.strip()]
        if o.kontrol:
            p = baris[0].split("|")
            rusak = p[0][:-1] + str((int(p[0][-1]) + 1) % 10)
            baris = ["|".join([rusak] + p[1:])] + baris
        if not o.semua:
            baris = random.sample(baris, min(o.sampel or 150, len(baris)))
        with ThreadPoolExecutor(max_workers=o.worker) as ex:
            hasil = list(ex.map(tokenisasi, baris))
        with open(o.out, "w") as f:
            for b, st in hasil:
                f.write(f"{b}\t{st}\n")
        ok = sum(1 for _, st in hasil if st.startswith("OK"))
        print("total", len(hasil), "diterima", ok, "ditolak", len(hasil) - ok)
        for b, st in hasil[:3]:
            print(b, st)


if __name__ == "__main__":
    main()
