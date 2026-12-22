#!/usr/bin/env python3
"""seedscope.py — audit entropi seed & nonce untuk wallet MILIK SENDIRI.

  python3 seedscope.py uji                       # vektor resmi BIP39/BIP44 + self-test nonce
  python3 seedscope.py audit "frasa 12 kata"      # audit kekuatan frasa (lokal)
  python3 seedscope.py audit --dari-berkas f.txt --passphrase ""
  python3 seedscope.py nonce contoh.json          # [{r,s,z,pub}] milik sendiri
  python3 seedscope.py nonce --mandiri            # self-test sintetis

Tidak ada panggilan jaringan. Frasa tidak dicetak ulang, hanya sidik jari.
"""
import argparse
import hashlib
import hmac
import json
import os
import re
import sys
import unicodedata

DIR = os.path.dirname(os.path.abspath(__file__))
WL = [w.strip() for w in open(os.path.join(DIR, "english.txt"), encoding="utf-8") if w.strip()]
IDX = {w: i for i, w in enumerate(WL)}

# ---------- secp256k1 (murni) ----------
P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
     0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)


def inv(a, m=P):
    return pow(a, m - 2, m)


def padd(p, q):
    if p is None:
        return q
    if q is None:
        return p
    if p[0] == q[0] and (p[1] + q[1]) % P == 0:
        return None
    if p == q:
        l = 3 * p[0] * p[0] * inv(2 * p[1]) % P
    else:
        l = (q[1] - p[1]) * inv(q[0] - p[0]) % P
    x = (l * l - p[0] - q[0]) % P
    return (x, (l * (p[0] - x) - p[1]) % P)


def pmul(k, p=G):
    r = None
    while k:
        if k & 1:
            r = padd(r, p)
        p = padd(p, p)
        k >>= 1
    return r


def ser_p(pt):
    x, y = pt
    return bytes([2 + (y & 1)]) + x.to_bytes(32, "big")


def hash160(b):
    h = hashlib.sha256(b).digest()
    try:
        return hashlib.new("ripemd160", h).digest()
    except ValueError:  # OpenSSL 3 tanpa provider ripemd160
        from cek_seed_lemah import ripe_py
        return ripe_py(h)


B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def b58check(payload):
    chk = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
    n = int.from_bytes(payload + chk, "big")
    out = ""
    while n:
        n, r = divmod(n, 58)
        out = B58[r] + out
    return "1" * (len(payload + chk) - len((payload + chk).lstrip(b"\x00"))) + out


def p2pkh(pub):
    return b58check(b"\x00" + hash160(pub))

# ---------- BIP39 / BIP32 ----------


def frasa_ke_entropi(frasa):
    kata = frasa.split()
    if len(kata) not in (12, 15, 18, 21, 24):
        raise ValueError("jumlah kata %d tidak sah" % len(kata))
    try:
        bit = "".join(format(IDX[w], "011b") for w in kata)
    except KeyError as e:
        raise ValueError("kata tidak ada di wordlist: %s" % e)
    ent = int(bit[:-4], 2).to_bytes((len(bit) - 4) // 8, "big")
    cs = bit[-4:]
    harap = format(hashlib.sha256(ent).digest()[0], "08b")[:4]
    return ent, cs == harap


def seed_dari_frasa(frasa, passphrase=""):
    frasa = unicodedata.normalize("NFKD", frasa)
    salt = ("mnemonic" + unicodedata.normalize("NFKD", passphrase)).encode()
    return hashlib.pbkdf2_hmac("sha512", frasa.encode(), salt, 2048, 64)


def master(seed):
    I = hmac.new(b"Bitcoin seed", seed, hashlib.sha512).digest()
    return int.from_bytes(I[:32], "big"), I[32:]


def turunkan(k, c, jalur):
    for seg in jalur:
        keras = seg.endswith("'")
        i = int(seg.rstrip("'")) + (0x80000000 if keras else 0)
        if keras:
            data = b"\x00" + k.to_bytes(32, "big") + i.to_bytes(4, "big")
        else:
            data = ser_p(pmul(k)) + i.to_bytes(4, "big")
        I = hmac.new(c, data, hashlib.sha512).digest()
        k = (int.from_bytes(I[:32], "big") + k) % N
        c = I[32:]
    return k, c


def jalur(s):
    return [x for x in s.split("/") if x and x != "m"]

# ---------- bech32 / bech32m + alamat ----------
CH = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"
GEN5 = [0x3B6A57B2, 0x26508E6D, 0x1EA119FA, 0x3D4233DD, 0x2A1462B3]
B58C = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def _pm(v):
    c = 1
    for x in v:
        b = c >> 25
        c = ((c & 0x1FFFFFF) << 5) ^ x
        for i in range(5):
            if (b >> i) & 1:
                c ^= GEN5[i]
    return c


def _ex(h):
    return [ord(x) >> 5 for x in h] + [0] + [ord(x) & 31 for x in h]


def _conv(d, f, t, pad=True):
    a = b = 0
    o = []
    m = (1 << t) - 1
    for v in d:
        a = (a << f) | v
        b += f
        while b >= t:
            b -= t
            o.append((a >> b) & m)
    if pad and b:
        o.append((a << (t - b)) & m)
    return o


def segwit_encode(hrp, ver, prog):
    d = [ver] + _conv(prog, 8, 5)
    k = 0x2BC830A3 if ver else 1
    pm = _pm(_ex(hrp) + d + [0] * 6) ^ k
    return hrp + "1" + "".join(CH[x] for x in d + [(pm >> 5 * (5 - i)) & 31 for i in range(6)])


def segwit_decode(a):
    if a.lower() != a and a.upper() != a:
        raise ValueError("huruf campur")
    a = a.lower()
    pos = a.rfind("1")
    if pos < 1 or pos + 7 > len(a) or len(a) > 90:
        raise ValueError("panjang/hrp")
    hrp, rest = a[:pos], a[pos + 1:]
    if any(c not in CH for c in rest):
        raise ValueError("charset")
    d = [CH.index(c) for c in rest]
    pm = _pm(_ex(hrp) + d)
    if pm == 1:
        k = 1
    elif pm == 0x2BC830A3:
        k = 0x2BC830A3
    else:
        raise ValueError("checksum")
    v = d[0]
    if v > 16:
        raise ValueError("witness version")
    if v == 0 and k != 1:
        raise ValueError("v0 wajib bech32")
    if v != 0 and k != 0x2BC830A3:
        raise ValueError("v1+ wajib bech32m")
    prog = _conv(d[1:-6], 5, 8, False)
    if not 2 <= len(prog) <= 40:
        raise ValueError("panjang program")
    return hrp, v, bytes(prog)


def b58check(p):
    c = hashlib.sha256(hashlib.sha256(p).digest()).digest()[:4]
    body = p + c
    n = int.from_bytes(body, "big")
    out = ""
    while n:
        n, r = divmod(n, 58)
        out = B58C[r] + out
    return "1" * (len(body) - len(body.lstrip(b"\x00"))) + out


def wif(priv, comp=True, net=0x80):
    return b58check(bytes([net]) + priv + (b"\x01" if comp else b""))


def addr_p2wpkh(pub, hrp="bc"):
    return segwit_encode(hrp, 0, hash160(pub))


def addr_p2tr(x32, hrp="bc"):
    return segwit_encode(hrp, 1, x32)


def _tagged(tag, m):
    th = hashlib.sha256(tag.encode()).digest()
    return hashlib.sha256(th + th + m).digest()


def tap_tweak(k):
    """k -> x-only output key (key-path BIP86), sekaligus kunci internal."""
    P = pmul(k)
    if P[1] & 1:
        k = N - k
        P = pmul(k)
    t = int.from_bytes(_tagged("TapTweak", P[0].to_bytes(32, "big")), "big")
    Q = padd(pmul(t), P)
    return k, Q[0].to_bytes(32, "big")

# ---------- AUDIT ----------
BRAIN = {
    "correct horse battery staple", "password", "bitcoin", "satoshi", "letmein",
    "hello world", "test test test test test test test test test test test junk",
}


def audit(frasa, passphrase=""):
    kata = frasa.split()
    temuan = []
    try:
        ent, cs_ok = frasa_ke_entropi(frasa)
    except ValueError as e:
        return {"sah": False, "alasan": str(e), "temuan": ["frasa tidak dapat diparse"]}
    if not cs_ok:
        temuan.append("checksum BIP39 TIDAK sah (frasa tidak dihasilkan generator BIP39 standar)")
    unik = len(set(kata))
    if unik <= 3:
        temuan.append("hanya %d kata unik — pola berulang" % unik)
    if "abandon" in kata:
        temuan.append("memuat kata 'abandon' — pola frasa contoh dokumentasi")
    if frasa.strip() in BRAIN or any(b in frasa for b in BRAIN if b != "bitcoin"):
        temuan.append("cocok kamus brainwallet/frasa manusia")
    # entropi efektif kasar
    ent_bits = 128 if len(kata) == 12 else (len(kata) * 11 - len(kata) // 3)
    efektif = ent_bits
    if unik <= 4:
        efektif = min(efektif, 11 * unik)
    if "abandon" in kata:
        efektif = min(efektif, 24)
    if frasa.strip() in BRAIN:
        efektif = min(efektif, 20)
    if not cs_ok:
        efektif = min(efektif, ent_bits - 16)
    verdict = "KUAT" if efektif >= 100 and cs_ok else ("SEDANG" if efektif >= 60 else "LEMAH")
    fp = hashlib.sha256(frasa.encode()).hexdigest()[:16]
    return {"sah": True, "checksum": cs_ok, "jumlah_kata": len(kata), "kata_unik": unik,
            "entropi_bit": efektif, "verdict": verdict, "sidik": fp, "temuan": temuan}

# ---------- NONCE ----------

def pulih(r, s1, z1, s2, z2, pub):
    hasil = []
    for f1 in (0, 1):
        for f2 in (0, 1):
            a, b = (N - s1, N - z1) if f1 else (s1, z1)
            c, e = (N - s2, N - z2) if f2 else (s2, z2)
            if (a - c) % N == 0:
                continue
            k = (b - e) * pow(a - c, -1, N) % N
            for rr in {r, N - r}:
                d = (a * k - b) * pow(rr, -1, N) % N
                if 0 < d < N:
                    R = pmul(k)
                    if R and R[0] % N == r % N:
                        if ser_p(pmul(d)) == pub:
                            hasil.append((d, k, f1, f2))
    return hasil


def nonce_mandiri():
    d = 0x1F2E3D4C5B6A798897A6B5C4D3E2F10F1E2D3C4B5A69788796A5B4C3D2E1F001 % N
    k = 0x0BADC0FFEE1234567890ABCDEF0123456789ABCDEF0123456789ABCDEF012345 % N
    hasil = []
    for z in (0x1111, 0x2222):
        R = pmul(k)
        r = R[0] % N
        s = pow(k, -1, N) * (z + r * d) % N
        hasil.append((r, s, z, ser_p(pmul(d))))
    r = hasil[0][0]
    got = pulih(r, hasil[0][1], hasil[0][2], hasil[1][1], hasil[1][2], hasil[0][3])
    return d, got


def uji():
    lulus, gagal = [], []
    frasa = " ".join(["abandon"] * 11 + ["about"])
    seed = seed_dari_frasa(frasa, "TREZOR")
    harap = ("c55257c360c07c72029aebc1b53c05ed0362ada38ead3e3e9efa3708e53495531"
             "f09a6987599d18264c1e1c92f2cf141630c7a3c4ab7c81b2f001698e7463b04")
    (lulus if seed.hex() == harap else gagal).append("vektor seed BIP39 (TREZOR)")
    seed0 = seed_dari_frasa(frasa, "")
    k, c = master(seed0)
    kk, _ = turunkan(k, c, jalur("m/44'/0'/0'/0/0"))
    alamat = p2pkh(ser_p(pmul(kk)))
    (lulus if alamat == "1LqBGSKuX5yYUonjxT5qGfpUsXKYYWeabA" else gagal).append("alamat BIP44 m/44'/0'/0'/0/0")
    ent, ok = frasa_ke_entropi(frasa)
    (lulus if ok and ent.hex().startswith("00000000000000000000000000000000") else gagal).append("checksum entropi 128-bit")
    d, got = nonce_mandiri()
    (lulus if any(g[0] == d for g in got) else gagal).append("pemulihan nonce reuse (4 flip)")
    # --- bech32m / taproot ---
    x = bytes.fromhex("a60869f0dbcf1dc659c9cecbaf8050135ea9e8cdc487053f1dc6880949dc684c")
    (lulus if addr_p2tr(x) == "bc1p5cyxnuxmeuwuvkwfem96lqzszd02n6xdcjrs20cac6yqjjwudpxqkedrcr" else gagal).append("bech32m vector BIP86")
    (lulus if segwit_decode("BC1P5CYXNUXMEUWUVKWFEM96LQZSZD02N6XDCJRS20CAC6YQJJWUDPXQKEDRCR")[0] == "bc" else gagal).append("bech32m huruf besar")
    bad_ok = True
    for bad in ("bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t5",
                "bc1p5cyxnuxmeuwuvkwfem96lqzszd02n6xdcjrs20cac6yqjjwudpxqkedrcR"):
        try:
            segwit_decode(bad)
            bad_ok = False
        except ValueError:
            pass
    (lulus if bad_ok else gagal).append("bech32m menolak checksum/case salah")
    # taproot dari seed sendiri: m/86'/0'/0'/0/0
    seed0 = seed_dari_frasa(frasa, "")
    k0, c0 = master(seed0)
    k86, _ = turunkan(k0, c0, jalur("m/86'/0'/0'/0/0"))
    _, xo = tap_tweak(k86)
    (lulus if addr_p2tr(xo) == "bc1p5cyxnuxmeuwuvkwfem96lqzszd02n6xdcjrs20cac6yqjjwudpxqkedrcr" else gagal).append("taproot key-path dari seed (BIP86)")
    a = audit(frasa)
    (lulus if a["verdict"] == "LEMAH" else gagal).append("audit menandai frasa contoh sebagai LEMAH")
    print("  LULUS %d/%d" % (len(lulus), len(lulus) + len(gagal)))
    for x in lulus:
        print("   ok  %s" % x)
    for x in gagal:
        print("   GAGAL %s" % x)
    return 0 if not gagal else 1



# ---------- SUMBER LEMAH (audit seed milik sendiri) ----------
class MT:
    N = 624

    def __init__(self, seed):
        self.s = [0] * MT.N
        self.s[0] = seed & 0xFFFFFFFF
        for i in range(1, MT.N):
            p = self.s[i - 1]
            self.s[i] = (1812433253 * (p ^ (p >> 30)) + i) & 0xFFFFFFFF
        self.i = MT.N

    def _twist(self):
        for k in range(MT.N):
            y = (self.s[k] & 0x80000000) | (self.s[(k + 1) % MT.N] & 0x7FFFFFFF)
            self.s[k] = self.s[(k + 397) % MT.N] ^ (y >> 1) ^ (0x9908B0DF if y & 1 else 0)
        self.i = 0

    def next(self):
        if self.i >= MT.N:
            self._twist()
        y = self.s[self.i]
        self.i += 1
        y ^= y >> 11
        y ^= (y << 7) & 0x9D2C5680
        y ^= (y << 15) & 0xEFC60000
        y ^= y >> 18
        return y & 0xFFFFFFFF


def idx_java(seed, varian):
    s = (seed ^ 0x5DEECE66D) & ((1 << 48) - 1)

    def nxt():
        nonlocal s
        s = (s * 0x5DEECE66D + 0xB) & ((1 << 48) - 1)
        return s >> 17
    if varian == "java256":
        return [nxt() >> 23 for _ in range(16)]
    return [nxt() >> 20 for _ in range(12)]


def idx_mt(seed, varian):
    m = MT(seed & 0xFFFFFFFF)
    out = []
    while len(out) < 12:
        r = m.next()
        if varian == "v2":
            out.append(r >> 21)
        elif varian == "v3":
            sc = 0xFFFFFFFF // 2047
            if r <= 2047 * sc:
                out.append(r // sc)
        else:
            out.append(r & 2047)
    return out


def frasa_dari_idx(ix):
    return " ".join(WL[i] for i in ix)


def cek_sumber(frasa, mulai, sampai, varian, passphrase=""):
    target = frasa.split()
    if len(target) != 12:
        return {"ok": False, "alasan": "audit sumber hanya untuk frasa 12 kata"}
    tidx = [IDX[w] for w in target]
    ketemu = []
    n = 0
    for t in range(mulai, sampai + 1):
        n += 1
        for v in varian:
            if v.startswith("java"):
                ix = idx_java(t // (1000 if v == "java-ms" else 1), v)
                if len(ix) == 16:
                    # varian B: 16 byte -> entropi+checksum; bandingkan via frasa
                    bit = "".join(format(b, "08b") for b in ix)
                    ent = int(bit, 2).to_bytes(16, "big")
                    cs = format(hashlib.sha256(ent).digest()[0], "08b")[:4]
                    ix = [int((bit + cs)[i * 11:(i + 1) * 11], 2) for i in range(12)]
            else:
                ix = idx_mt(t, v)
            if ix == tidx:
                ketemu.append({"t": t, "varian": v})
                if len(ketemu) >= 5:
                    return {"ok": True, "diperiksa": n, "ketemu": ketemu,
                            "verdict": "SEED LEMAH: dihasilkan dari timestamp/MT"}
    return {"ok": True, "diperiksa": n, "ketemu": ketemu,
            "verdict": "tidak ditemukan dalam jendela ini" if not ketemu else "SEED LEMAH"}


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("uji")
    a = sub.add_parser("audit")
    a.add_argument("frasa", nargs="?")
    a.add_argument("--dari-berkas")
    a.add_argument("--passphrase", default="")
    al = sub.add_parser("alamat")
    al.add_argument("frasa", nargs="?")
    al.add_argument("--dari-berkas")
    al.add_argument("--passphrase", default="")
    al.add_argument("--jalur", default="m/84'/0'/0'/0/0")
    sm = sub.add_parser("sumber")
    sm.add_argument("frasa", nargs="?")
    sm.add_argument("--dari-b  ", dest="dari_berkas")
    sm.add_argument("--dari-berkas")
    sm.add_argument("--mulai", type=int, required=False)
    sm.add_argument("--sampai", type=int, required=False)
    sm.add_argument("--varian", default="v1,v2,v3,java-sec")
    n = sub.add_parser("nonce")
    n.add_argument("berkas", nargs="?")
    n.add_argument("--mandiri", action="store_true")
    args = ap.parse_args()
    if args.cmd == "uji":
        return uji()
    if args.cmd == "audit":
        f = args.frasa or (open(args.dari_berkas).read() if args.dari_berkas else "")
        if not f.strip():
            print("  butuh frasa"); return 2
        print(json.dumps(audit(f, args.passphrase), indent=1, ensure_ascii=False))
        return 0
    if args.cmd == "alamat":
        f = args.frasa or (open(args.dari_berkas).read() if args.dari_berkas else "")
        if not f.strip():
            print("  butuh frasa"); return 2
        ent, cok = frasa_ke_entropi(f)
        kk, cc = master(seed_dari_frasa(f, args.passphrase))
        k2, _ = turunkan(kk, cc, jalur(args.jalur))
        pub = ser_p(pmul(k2))
        out = {"jalur": args.jalur, "checksum": cok,
               "p2pkh": p2pkh(pub), "p2wpkh": addr_p2wpkh(pub),
               "wif": wif(k2.to_bytes(32, "big"))}
        _, xo = tap_tweak(k2)
        out["p2tr"] = addr_p2tr(xo)
        for k in ("p2pkh", "p2wpkh", "p2tr"):
            _, v, pr = segwit_decode(out[k]) if k != "p2pkh" else (None, None, None)
            out[k + "_cek"] = "ok" if (k == "p2pkh" or len(pr) in (20, 32)) else "BEDA"
        print(json.dumps(out, indent=1))
        return 0
    if args.cmd == "sumber":
        f = args.frasa or (open(args.dari_berkas).read() if args.dari_berkas else "")
        if not f.strip() or args.mulai is None or args.sampai is None:
            print("  butuh frasa + --mulai + --sampai (epoch)"); return 2
        var = [x.strip() for x in args.varian.split(",") if x.strip()]
        print(json.dumps(cek_sumber(f, args.mulai, args.sampai, var), indent=1, ensure_ascii=False))
        return 0
    if args.cmd == "nonce":
        if args.mandiri or not args.berkas:
            d, got = nonce_mandiri()
            print("  kunci asli ditemukan kembali:", bool(got))
            if got:
                print("  d =", hex(got[0][0]))
            return 0 if got and got[0][0] == d else 1
        data = json.load(open(args.berkas))
        grup = {}
        for x in data:
            grup.setdefault(x["r"], []).append(x)
        for r, g in grup.items():
            if len(g) < 2:
                continue
            for i in range(len(g) - 1):
                out = pulih(int(r, 16) if isinstance(r, str) else r,
                            int(g[i]["s"], 16) if isinstance(g[i]["s"], str) else g[i]["s"],
                            int(g[i]["z"], 16) if isinstance(g[i]["z"], str) else g[i]["z"],
                            int(g[i + 1]["s"], 16) if isinstance(g[i + 1]["s"], str) else g[i + 1]["s"],
                            int(g[i + 1]["z"], 16) if isinstance(g[i + 1]["z"], str) else g[i + 1]["z"],
                            bytes.fromhex(g[i]["pub"]))
                for d, k, f1, f2 in out:
                    print("  HIT r=%s… d=%064x (flip %d/%d)" % (str(r)[:12], d, f1, f2))
        return 0
    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
