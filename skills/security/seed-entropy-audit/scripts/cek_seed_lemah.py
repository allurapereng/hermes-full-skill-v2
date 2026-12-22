#!/usr/bin/env python3
"""cek_seed_lemah.py — RDK03-style weak master-seed checker.

Menerima master seed hex (32 byte / 64 karakter, hasil generator entropi rendah),
menurunkan private key + alamat Bitcoin pada index deterministik BIP32/BIP44/BIP49/
BIP84/BIP86, lalu mencetak TSV/JSONL. Tidak menyentuh jaringan.

  python3 cek_seed_lemah.py daftar
  python3 cek_seed_lemah.py hex 2e52a25a5c8b9e4c... --indeks 0-9 --skema b44,b84
  python3 cek_seed_lemah.py berkas seeds.txt --keluar hasil.jsonl
  python3 cek_seed_lemah.py gen --kelas time --mulai 1362096000 --sampai 1362096060

Butuh scripts/seedscope.py di direktori yang sama (matematika BIP32/alamat dipakai ulang).
"""
import argparse
import hashlib
import hmac
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import seedscope as S

# ---------- RIPEMD160 murni (OpenSSL 3 sering membuang provider ripemd160) ----------
_RL = [
    0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15,
    7, 4, 13, 1, 10, 6, 15, 3, 12, 0, 9, 5, 2, 14, 11, 8,
    3, 10, 14, 4, 9, 15, 8, 1, 2, 7, 0, 6, 13, 11, 5, 12,
    1, 9, 11, 10, 0, 8, 12, 4, 13, 3, 7, 15, 14, 5, 6, 2,
    4, 0, 5, 9, 7, 12, 2, 10, 14, 1, 3, 8, 11, 6, 15, 13]
_RR = [
    5, 14, 7, 0, 9, 2, 11, 4, 13, 6, 15, 8, 1, 10, 3, 12,
    6, 11, 3, 7, 0, 13, 5, 10, 14, 15, 8, 12, 4, 9, 1, 2,
    15, 5, 1, 3, 7, 14, 6, 9, 11, 8, 12, 2, 10, 0, 4, 13,
    8, 6, 4, 1, 3, 11, 15, 0, 5, 12, 2, 13, 9, 7, 10, 14,
    12, 15, 10, 4, 1, 5, 8, 7, 6, 2, 13, 14, 0, 3, 9, 11]
_SL = [
    11, 14, 15, 12, 5, 8, 7, 9, 11, 13, 14, 15, 6, 7, 9, 8,
    7, 6, 8, 13, 11, 9, 7, 15, 7, 12, 15, 9, 11, 7, 13, 12,
    11, 13, 6, 7, 14, 9, 13, 15, 14, 8, 13, 6, 5, 12, 7, 5,
    11, 12, 14, 15, 14, 15, 9, 8, 9, 14, 5, 6, 8, 6, 5, 12,
    9, 15, 5, 11, 6, 8, 13, 12, 5, 12, 13, 14, 11, 8, 5, 6]
_SR = [
    8, 9, 9, 11, 13, 15, 15, 5, 7, 7, 8, 11, 14, 14, 12, 6,
    9, 13, 15, 7, 12, 8, 9, 11, 7, 7, 12, 7, 6, 15, 13, 11,
    9, 7, 15, 11, 8, 6, 6, 14, 12, 13, 5, 14, 13, 13, 7, 5,
    15, 5, 8, 11, 14, 14, 6, 14, 6, 9, 12, 9, 12, 5, 15, 8,
    8, 5, 12, 9, 12, 5, 14, 6, 8, 13, 6, 5, 15, 13, 11, 11]
_KL = [0x00000000, 0x5A827999, 0x6ED9EBA1, 0x8F1BBCDC, 0xA953FD4E]
_KR = [0x50A28BE6, 0x5C4DD124, 0x6D703EF3, 0x7A6D76E9, 0x00000000]
M32 = 0xFFFFFFFF


def _f(x, y, z, i):
    if i == 0: return (x ^ y ^ z) & M32
    if i == 1: return ((x & y) | (~x & z)) & M32
    if i == 2: return ((x | ~y) ^ z) & M32
    if i == 3: return ((x & z) | (y & ~z)) & M32
    return (x ^ (y | ~z)) & M32


def ripe_py(pesan: bytes) -> bytes:
    h = [0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476, 0xC3D2E1F0]
    ml = len(pesan) * 8
    pesan += b"\x80" + b"\x00" * ((56 - (len(pesan) + 1) % 64) % 64) + ml.to_bytes(8, "little")
    for off in range(0, len(pesan), 64):
        X = [int.from_bytes(pesan[off + i:off + i + 4], "little") for i in range(0, 64, 4)]
        al, bl, cl, dl, el = h
        ar, br, cr, dr, er = h
        for j in range(80):
            r = j // 16
            t = (al + _f(bl, cl, dl, r) + X[_RL[j]] + _KL[r]) & M32
            t = ((t << _SL[j]) | (t >> (32 - _SL[j]))) & M32
            t = (t + el) & M32
            al, el, dl, cl, bl = el, dl, ((cl << 10) | (cl >> 22)) & M32, bl, t
            t = (ar + _f(br, cr, dr, 4 - r) + X[_RR[j]] + _KR[r]) & M32
            t = ((t << _SR[j]) | (t >> (32 - _SR[j]))) & M32
            t = (t + er) & M32
            ar, er, dr, cr, br = er, dr, ((cr << 10) | (cr >> 22)) & M32, br, t
        t = (h[1] + cl + dr) & M32
        h = [t,
             (h[2] + dl + er) & M32,
             (h[3] + el + ar) & M32,
             (h[4] + al + br) & M32,
             (h[0] + bl + cr) & M32]
    return b"".join(x.to_bytes(4, "little") for x in h)


def _hash160(b: bytes) -> bytes:
    return ripe_py(hashlib.sha256(b).digest())


try:
    hashlib.new("ripemd160", b"x").hexdigest()
except Exception:
    S.hash160 = _hash160

# kelas generator lemah: (nama, entropi bit, keterangan, pola produksi)
LEMAH = [
    ("minstd", 31, "std::minstd_rand C++11 (LCG 2^31-1)", "linear"),
    ("randu", 31, "RANDU klasik, korelasi kuat antar nilai", "linear"),
    ("java", 48, "java.util.Random / LCG 48 bit (OpenJDK)", "linear"),
    ("java-sec", 48, "java.security.SecureRandom yang di-seed satu long", "linear"),
    ("milk-sad", 32, "CVE-2023-31290, time(nullptr) sebagai seed frasa", "waktu"),
    ("time", 32, "time(NULL)/epoch detik langsung", "waktu"),
    ("pid-time", 47, "PID (~15 bit) + time (32 bit)", "waktu"),
    ("urandom-boot", 32, "simulasi /dev/urandom fase boot: hanya waktu", "waktu"),
    ("mt19937", 32, "std::mt19937 seed 32 bit (aman hanya bila seed kuat)", "linear"),
]

SKEMA = {
    "b32": "m/{i}",                 # BIP32 mentah
    "b44": "m/44'/0'/0'/0/{i}",     # P2PKH
    "b49": "m/49'/0'/0'/0/{i}",     # P2SH-P2WPKH
    "b84": "m/84'/0'/0'/0/{i}",     # P2WPKH
    "b86": "m/86'/0'/0'/0/{i}",     # P2TR key-path
}


def alamat_dari(k, skema, testnet=False):
    hrp = "tb" if testnet else "bc"
    if skema == "b44":
        return S.p2pkh(S.ser_p(S.pmul(k)))
    if skema == "b49":
        pub = S.ser_p(S.pmul(k))
        redeem = b"\x00\x14" + S.hash160(pub)
        return S.b58check(bytes([0xC4 if testnet else 0x05]) + S.hash160(redeem))
    if skema == "b84":
        return S.addr_p2wpkh(S.ser_p(S.pmul(k)), hrp)
    if skema == "b86":
        _, x = S.tap_tweak(k)
        return S.addr_p2tr(x, hrp)
    if skema == "b32":
        return S.p2pkh(S.ser_p(S.pmul(k)))
    raise ValueError(skema)


def periksa_hex(seed_hex, skema, indeks, testnet=False):
    seed_hex = seed_hex.strip().lower().replace("0x", "")
    if len(seed_hex) % 2 or not (16 <= len(seed_hex) <= 128) or any(c not in "0123456789abcdef" for c in seed_hex):
        raise ValueError("master seed harus 16–128 karakter hex (dipad kiri ke 32 byte)")
    seed_hex = seed_hex.rjust(64, "0")
    seed = bytes.fromhex(seed_hex)
    k0, c0 = S.master(seed)
    hasil = []
    for sk in skema:
        for i in indeks:
            jalur = SKEMA[sk].format(i=i)
            k, _ = S.turunkan(k0, c0, S.jalur(jalur))
            hasil.append({
                "seed": seed_hex,
                "skema": sk,
                "jalur": jalur,
                "index": i,
                "priv": "0x" + k.to_bytes(32, "big").hex(),
                "wif": S.wif(k.to_bytes(32, "big"), True, 0xEF if testnet else 0x80),
                "alamat": alamat_dari(k, sk, testnet),
            })
    return hasil


def parse_indeks(t):
    out = []
    for bag in t.split(","):
        if "-" in bag:
            a, b = bag.split("-", 1)
            out += list(range(int(a), int(b) + 1))
        else:
            out.append(int(bag))
    return sorted(set(out))


# ---------- generator lemah ----------
class LCG:
    def __init__(self, seed, a, c, m, bits):
        self.s, self.a, self.c, self.m, self.bits = seed % m, a, c, m, bits

    def next(self):
        self.s = (self.a * self.s + self.c) % self.m
        return self.s >> (self.bits - 32) if self.bits > 32 else self.s << (32 - self.bits)


class MT:
    def __init__(self, seed):
        self.mt = [0] * 624
        self.mt[0] = seed & 0xFFFFFFFF
        for i in range(1, 624):
            self.mt[i] = (1812433253 * (self.mt[i - 1] ^ (self.mt[i - 1] >> 30)) + i) & 0xFFFFFFFF
        self.i = 624

    def next(self):
        if self.i >= 624:
            for j in range(624):
                y = (self.mt[j] & 0x80000000) | (self.mt[(j + 1) % 624] & 0x7FFFFFFF)
                self.mt[j] = self.mt[(j + 397) % 624] ^ (y >> 1) ^ (0x9908B0DF if y & 1 else 0)
            self.i = 0
        y = self.mt[self.i]
        self.i += 1
        y ^= y >> 11
        y ^= (y << 7) & 0x9D2C5680
        y ^= (y << 15) & 0xEFC60000
        y ^= y >> 18
        return y


def hex_dari_angka(n, lebar=64):
    return f"{n & ((1 << 256) - 1):0{lebar}x}"[:lebar]


def hasilkan(kelas, mulai, sampai, jumlah=0):
    if kelas == "minstd":
        r = LCG(mulai, 48271, 0, 2147483647, 31)
    elif kelas == "randu":
        r = LCG(mulai, 65539, 0, 2 ** 31, 31)
    elif kelas in ("java", "java-sec"):
        r = LCG(mulai, 25214903917, 11, 2 ** 48, 48)
    elif kelas == "mt19937":
        r = MT(mulai)
    elif kelas == "milk-sad":
        for t in range(mulai, sampai + 1):
            yield hashlib.sha256(str(t).encode()).hexdigest(), t
        return
    elif kelas == "pid-time":
        for t in range(mulai, sampai + 1):
            for pid in range(1, 32768):
                yield hex_dari_angka((pid << 32) | t), (t, pid)
        return
    else:  # time / urandom-boot
        for t in range(mulai, sampai + 1):
            yield hex_dari_angka(t), t
        return
    for n in range(jumlah or (sampai - mulai + 1)):
        yield hex_dari_angka(r.next()), n


def utama():
    p = argparse.ArgumentParser(description="Pemeriksa master seed lemah (RDK03-style)")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("daftar", help="tampilkan kelas generator lemah")

    a = sub.add_parser("hex", help="periksa satu master seed hex")
    a.add_argument("seed")
    a.add_argument("--skema", default="b44", help="b32,b44,b49,b84,b86 (pisah koma)")
    a.add_argument("--indeks", default="0-4", help="0-19 atau 0,3,7")
    a.add_argument("--testnet", action="store_true")

    b = sub.add_parser("berkas", help="periksa berkas: satu seed hex per baris")
    b.add_argument("berkas")
    b.add_argument("--skema", default="b44")
    b.add_argument("--indeks", default="0-4")
    b.add_argument("--testnet", action="store_true")
    b.add_argument("--keluar", default="")

    g = sub.add_parser("gen", help="hasilkan seed dari generator lemah")
    g.add_argument("--kelas", required=True, choices=[x[0] for x in LEMAH])
    g.add_argument("--mulai", type=int, required=True, help="seed/epoch awal")
    g.add_argument("--sampai", type=int, default=0, help="epoch akhir (kelas waktu)")
    g.add_argument("--jumlah", type=int, default=10, help="jumlah hasil (kelas linear)")
    g.add_argument("--keluar", default="")

    n = p.parse_args()
    if n.cmd == "daftar":
        print("kelas\tentropi_bit\tketerangan")
        for k, e, ket, _ in LEMAH:
            print(f"{k}\t{e}\t{ket}")
        return
    if n.cmd == "gen":
        for hx, asal in hasilkan(n.kelas, n.mulai, n.sampai or n.mulai + n.jumlah, n.jumlah):
            baris = f"{hx}\t{n.kelas}\t{asal}"
            print(baris)
            if n.keluar:
                with open(n.keluar, "a") as f:
                    f.write(baris + "\n")
        return

    skema = [x.strip() for x in n.skema.split(",") if x.strip() in SKEMA]
    if not skema:
        raise SystemExit("skema tidak dikenal: " + n.skema)
    indeks = parse_indeks(n.indeks)
    keluar = open(n.keluar, "w") if getattr(n, "keluar", "") else None
    seeds = [n.seed] if n.cmd == "hex" else [x.strip() for x in open(n.berkas) if x.strip()]
    for hx in seeds:
        try:
            for r in periksa_hex(hx, skema, indeks, n.testnet):
                baris = "\t".join([r["seed"], r["skema"], r["jalur"], r["priv"], r["wif"], r["alamat"]])
                print(baris)
                if keluar:
                    keluar.write(json.dumps(r) + "\n")
        except ValueError as e:
            print(f"# lewati {hx[:16]}…: {e}", file=sys.stderr)


if __name__ == "__main__":
    utama()
