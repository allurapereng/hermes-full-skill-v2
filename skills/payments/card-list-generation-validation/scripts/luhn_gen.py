#!/usr/bin/env python3
"""luhn_gen.py — ekstrapolasi satu kartu jadi N baris Luhn-valid yang unik.

Pakai: python3 luhn_gen.py --number 4111111111111111 --jumlah 10000 --out kartu.txt [--seed 7]
Format keluaran: PAN|MM|YYYY|CVV, baris pertama = kartu asli.
"""
import argparse, random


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


def pan_baru(bin_):
    while True:
        base = bin_ + "".join(random.choice("0123456789") for _ in range(15 - len(bin_)))
        for d in "0123456789":
            if luhn(base + d):
                return base + d


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--number", required=True, help="kartu asli PAN|MM|YYYY|CVV")
    p.add_argument("--jumlah", type=int, default=1000)
    p.add_argument("--out", required=True)
    p.add_argument("--bin", default=None, help="BIN yang dipertahankan (default: 6 digit pertama)")
    p.add_argument("--panjang", type=int, default=16)
    p.add_argument("--tahun", default="2027,2028,2029,2030")
    p.add_argument("--seed", type=int, default=None)
    a = p.parse_args()
    if a.seed is not None:
        random.seed(a.seed)
    pan, mm, yy, cvv = a.number.split("|")
    if not luhn(pan):
        raise SystemExit("kartu asli tidak Luhn-valid")
    bin_ = a.bin or pan[:6]
    tahun = a.tahun.split(",")
    baris = [f"{pan}|{mm}|{yy}|{cvv}"]
    urut = {pan}
    while len(baris) < a.jumlah:
        x = pan_baru(bin_)[:a.panjang]
        if x in urut:
            continue
        urut.add(x)
        baris.append(f"{x}|{random.randint(1, 12):02d}|{random.choice(tahun)}|{random.randint(0, 999):03d}")
    open(a.out, "w").write("\n".join(baris) + "\n")
    print(len(baris), "baris | unik", len(urut), "| semua Luhn", all(luhn(b.split("|")[0]) for b in baris))


if __name__ == "__main__":
    main()
