#!/usr/bin/env python3
"""Audit total origin x402: DNS/TLS, katalog+manifest, paritas harga, 402 semua produk,
halaman statis, jalur internal, dan latensi. Keluar 0 hanya bila 0 gagal.

Pakai: python3 audit_total.py <domain> <ip-origin> [kunci-x-inside]
Contoh: python3 audit_total.py data-bot.my.id 50.6.21.132 /root/.secrets/x402-inside.key

Semua permintaan lewat koneksi ke IP origin dengan SNI/Host = domain, supaya cache resolver
tidak membuat audit membaca server lama.
"""
import http.client, json, socket, ssl, statistics, sys, time
from concurrent.futures import ThreadPoolExecutor

DOM = sys.argv[1] if len(sys.argv) > 1 else "data-bot.my.id"
IP = sys.argv[2] if len(sys.argv) > 2 else ""
KEYFILE = sys.argv[3] if len(sys.argv) > 3 else ""
GRATIS = {"coba?tool=gas", "delta.json"}
FAIL, PASS = [], []


def ok(nama, syarat, detail=""):
    (PASS if syarat else FAIL).append((nama, detail))
    print("  %s %-46s %s" % ("PASS" if syarat else "GAGAL", nama, detail))


def ambil(path, timeout=25, header=None):
    ctx = ssl.create_default_context()
    raw = socket.create_connection((IP, 443), timeout=timeout)
    ss = ctx.wrap_socket(raw, server_hostname=DOM)
    h = {"Host": DOM, "User-Agent": "audit/1.0", "Accept": "*/*", "Connection": "close"}
    if header:
        h.update(header)
    ss.sendall(("GET %s HTTP/1.1\r\n" % path + "".join("%s: %s\r\n" % (k, v) for k, v in h.items()) + "\r\n").encode())
    r = http.client.HTTPResponse(ss); r.begin(); badan = r.read(); kode = r.status; ss.close()
    return kode, badan


def j(path, timeout=35):
    k, b = ambil(path, timeout)
    try:
        return k, json.loads(b)
    except Exception:
        return k, None


print("== 1. TLS ==")
try:
    ctx = ssl.create_default_context()
    with socket.create_connection((IP, 443), timeout=8) as sk:
        with ctx.wrap_socket(sk, server_hostname=DOM) as ts:
            san = [v for k, v in ts.getpeercert().get("subjectAltName", []) if k == "DNS"]
    ok("TLS sah untuk %s" % DOM, DOM in san, str(san))
except Exception as e:
    ok("TLS %s" % DOM, False, str(e)[:70])

print("== 2. Katalog & manifest ==")
k, kat = j("/katalog.json")
produk = (kat or {}).get("produk") or []
harga = {p["slug"]: p for p in produk}
slug = [s for s in harga if s not in GRATIS]
ok("katalog 200", k == 200, "HTTP %s" % k)
ok("slug unik", len(slug) == len(set(slug)), "%d berbayar" % len(slug))
k, man = j("/.well-known/x402.json", 45)
res = (man or {}).get("resources") or []
ok("manifest 200", k == 200 and len(res) > 0, "%d resource" % len(res))
ok("semua resource host %s" % DOM, all(DOM in (r.get("resource") or "{}")[:60] for r in res), "")

print("== 3. 402 + paritas harga ==")


def cek(s):
    k, b = ambil("/%s.php" % s, 20, {"Accept": "application/json"})
    units = None
    try:
        a = (json.loads(b).get("accepts") or [{}])[0]
        units = int(a.get("maxAmountRequired") or a.get("amount") or 0)
    except Exception:
        pass
    return s, k, units

hasil = list(ThreadPoolExecutor(8).map(cek, slug))
ok("semua produk 402", all(x[1] == 402 for x in hasil), str([(s, k) for s, k, _ in hasil if k != 402][:5]))
beda = []
for s, k, units in hasil:
    if harga[s].get("price_usdc") is None:
        continue
    harus = int(round(float(harga[s]["price_usdc"]) * 1e6))
    if units is not None and units != harus:
        beda.append((s, units, harus))
ok("harga 402 == katalog", not beda, str(beda[:6]))

print("== 4. Halaman statis ==")
for p in ("/", "/katalog.html", "/llms.txt", "/llms-full.txt", "/robots.txt", "/sitemap.xml",
          "/baru.json", "/status.json", "/.well-known/ai.txt", "/favicon.ico"):
    k, b = ambil(p, 30)
    ok("%s 200" % p, k == 200 and len(b) > 50, "HTTP %s %d B" % (k, len(b)))


def hal(s):
    k, _ = ambil("/x402/p/%s.html" % s, 25)
    return s, k

h = list(ThreadPoolExecutor(8).map(hal, slug))
ok("semua halaman produk 200", all(x[1] == 200 for x in h), str([x for x in h if x[1] != 200][:4]))

if KEYFILE:
    print("== 5. Jalur internal ==")
    try:
        kunci = open(KEYFILE).read().strip()
    except Exception as e:
        kunci = ""
        ok("baca kunci internal", False, str(e)[:60])
    for s, q in (("pricebench", "?class=security&price=0.005"), ("blockinfo", "?chain=base"), ("gasevm", "?chain=base")):
        k, b = ambil("/%s.php%s" % (s, q), 30, {"x-inside": kunci})
        try:
            baik = k == 200 and json.loads(b).get("ok") is True
        except Exception:
            baik = False
        ok("internal %s ok:true" % s, baik, "HTTP %s" % k)

print("== 6. Latensi ==")
w = []
for _ in range(5):
    t0 = time.time()
    ambil("/pricebench.php?class=security&price=0.005")
    w.append((time.time() - t0) * 1000)
ok("median < 100 ms", statistics.median(w) < 100, "%.1f ms" % statistics.median(w))

print("\n  RINGKAS: %d lulus · %d gagal" % (len(PASS), len(FAIL)))
if FAIL:
    for n, d in FAIL:
        print("   GAGAL:", n, d)
    sys.exit(1)
