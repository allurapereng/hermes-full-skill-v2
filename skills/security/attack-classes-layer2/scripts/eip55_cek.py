#!/usr/bin/env python3
"""eip55_cek.py — Keccak-256 + EIP-55 murni Python, dengan UJI-DIRI.

Pakai:
  python3 eip55_cek.py --uji                      # bandingkan vektor keccak + checksum alamat dikenal
  python3 eip55_cek.py --periksa 0xAbC…           # periksa alamat (exit 1 kalau checksum campuran salah)
  python3 eip55_cek.py --perbaiki 0xabc…          # cetak bentuk EIP-55 yang benar

Kenapa ada: gerbang checksum massal yang memakai implementasi keccak sendiri WAJIB diuji dulu — kalau salah,
seluruh hasilnya palsu tanpa galat. Skrip ini juga mencetak vektor pembanding untuk `cast keccak`.
"""
import argparse, sys

M64 = (1 << 64) - 1
RC = [0x0000000000000001, 0x0000000000008082, 0x800000000000808a, 0x8000000080008000,
      0x000000000000808b, 0x0000000080000001, 0x8000000080008081, 0x8000000000008009,
      0x000000000000008a, 0x0000000000000088, 0x0000000080008009, 0x000000008000000a,
      0x000000008000808b, 0x800000000000008b, 0x8000000000008089, 0x8000000000008003,
      0x8000000000008002, 0x8000000000000080, 0x000000000000800a, 0x800000008000000a,
      0x8000000080008081, 0x8000000000008080, 0x0000000080000001, 0x8000000080008008]
ROT = [0, 1, 62, 28, 27, 36, 44, 6, 55, 20, 3, 10, 43, 25, 39, 41, 45, 15, 21, 8, 18, 2, 61, 56, 14]


def _rol(x, n):
    n %= 64
    return ((x << n) | (x >> (64 - n))) & M64 if n else x & M64


def _f(A):
    for rnd in range(24):
        C = [A[x] ^ A[x + 5] ^ A[x + 10] ^ A[x + 15] ^ A[x + 20] for x in range(5)]
        D = [C[(x + 4) % 5] ^ _rol(C[(x + 1) % 5], 1) for x in range(5)]
        for x in range(5):
            for y in range(5):
                A[x + 5 * y] ^= D[x]
        B = [0] * 25
        for x in range(5):
            for y in range(5):
                B[y + 5 * ((2 * x + 3 * y) % 5)] = _rol(A[x + 5 * y], ROT[x + 5 * y])
        for x in range(5):
            for y in range(5):
                A[x + 5 * y] = B[x + 5 * y] ^ ((~B[(x + 1) % 5 + 5 * y]) & B[(x + 2) % 5 + 5 * y] & M64)
        A[0] ^= RC[rnd]
    return A


def keccak256(data: bytes) -> bytes:
    rate, p = 136, bytearray(data) + b"\x01"
    while len(p) % rate:
        p.append(0)
    p[-1] ^= 0x80
    A = [0] * 25
    for off in range(0, len(p), rate):
        chunk = p[off:off + rate]
        for i in range(rate // 8):
            A[i] ^= int.from_bytes(chunk[i * 8:(i + 1) * 8], "little")
        A = _f(A)
    return b"".join(A[i].to_bytes(8, "little") for i in range(4))


def eip55(low: str) -> str:
    body = low[2:].lower()
    h = keccak256(body.encode()).hex()
    return "0x" + "".join(c.upper() if c.isalpha() and int(h[i], 16) >= 8 else c for i, c in enumerate(body))


def cek(addr: str):
    if len(addr) != 42 or not addr.startswith("0x"):
        return False, "panjang/prefix salah"
    coba = addr[2:]
    int(coba, 16)  # ValueError kalau ada karakter bukan hex
    if coba == coba.lower() or coba == coba.upper():
        return True, "bentuk polos (diterima; normalkan ke EIP-55)"
    benar = eip55(addr)[2:]
    return (coba == benar), ("cocok" if coba == benar else f"salah; harus {eip55(addr)}")


VEKTOR = {b"": "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470",
          b"abc": "4e03657aea45a94fc7d47ba826c8d667c0d1e6e33a64a036ec44f58fa12d6c45",
          b"transfer(address,uint256)": "a9059cbb2ab09eb219583f4a59a5d0623ade346d962bcd4e46b11da047c9049b"}
ALAMAT_UJI = [("0x00000000219ab540356cbb839cbe05303d7705fa", "0x00000000219ab540356cBB839Cbe05303d7705Fa"),
              ("0x833589fcd6edb6e08f4c7c32d4f71b54bda02913", "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913")]


def uji():
    gagal = 0
    for data, harap in VEKTOR.items():
        dapat = keccak256(data).hex()
        ok = dapat == harap
        gagal += not ok
        print(f"keccak256({data!r:30}) {'OK' if ok else 'SALAH'} {dapat[:24]}")
    for low, harap in ALAMAT_UJI:
        dapat = eip55(low)
        ok = dapat == harap
        gagal += not ok
        print(f"eip55({low[:14]}…) {'OK' if ok else 'SALAH'} {dapat}")
    print("VEKTOR PEMBANDING cast: cast keccak -- '' | cast keccak -- 'abc' | cast keccak -- 'transfer(address,uint256)'")
    print("SELURUH UJI", "LULUS" if not gagal else f"GAGAL ({gagal})")
    return 1 if gagal else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--uji", action="store_true")
    ap.add_argument("--periksa")
    ap.add_argument("--perbaiki")
    a = ap.parse_args()
    if a.uji:
        sys.exit(uji())
    if a.periksa:
        ok, alasan = cek(a.periksa)
        print(("SAH" if ok else "TIDAK SAH"), "-", alasan)
        sys.exit(0 if ok else 1)
    if a.perbaiki:
        print(eip55(a.perbaiki))
    else:
        ap.print_help()
