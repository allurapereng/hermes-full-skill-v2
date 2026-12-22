#!/usr/bin/env python3
"""Audit SEBARAN: tarik URL milik kita dari katalog pihak ketiga, uji tiap URL, laporkan cacat.

Pakai: python3 audit_sebaran.py <domain> <ip-origin> <payTo> [--tambahan <url-katalog> ...]
Contoh: python3 audit_sebaran.py data-bot.my.id 50.6.21.132 0x40019aeB0eD55914aa25429160a40691507434a0

Klasifikasi yang benar (jangan disamakan):
  402 = produk sehat (gerbang)        200 = rute gratis/delta
  429 = kuota per-IP rute coba-gratis  lain = CACAT (404 entri lama berbentuk salah, 5xx = nyata)
Semua permintaan ke <domain> dipaksa lewat IP origin (cache resolver tidak boleh menipu).
"""
import collections, concurrent.futures, re, subprocess, sys, urllib.parse, urllib.request

DOM = sys.argv[1] if len(sys.argv) > 1 else ""
IP = sys.argv[2] if len(sys.argv) > 2 else ""
PAYTO = sys.argv[3] if len(sys.argv) > 3 else ""
TAMBAHAN = sys.argv[4:]
if not (DOM and IP and PAYTO):
    print(__doc__)
    sys.exit(2)

SUMBER = [
    "https://facilitator.payai.network/discovery/resources?payTo=%s&limit=100" % PAYTO,
    "https://facilitator.ultravioletadao.xyz/discovery/resources?q=%s&limit=200" % DOM,
    "https://market402.com/optin.json",
] + TAMBAHAN

POLA = re.compile(r"https?://[A-Za-z0-9.-]+/[A-Za-z0-9._/?=&%~-]*")


arena = set()
for u in SUMBER:
    try:
        isi = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "x402-buyer/1.0"}),
                                     timeout=30).read().decode("utf8", "replace")
    except Exception as e:
        print("  sumber gagal %-60s %s" % (u[:60], str(e)[:60]))
        continue
    milik = {x for x in POLA.findall(isi) if DOM in x.split("/")[2]}
    print("  %-60s URL kita %3d" % (u[:60], len(milik)))
    arena |= milik

print("  total URL unik: %d" % len(arena))


def uji(u):
    a = ["curl", "-s", "-o", "/dev/null", "-L", "-w", "%{http_code}", "--max-time", "25"]
    if DOM in u.split("/")[2]:
        a += ["--resolve", "%s:443:%s" % (DOM, IP)]
    a.append(u)
    r = subprocess.run(a, capture_output=True, text=True)
    return u, (r.stdout or "000").strip()


hasil = list(concurrent.futures.ThreadPoolExecutor(12).map(uji, sorted(arena)))
c = collections.Counter(k for _, k in hasil)
print("  hasil:", dict(c))
cacat = [(u, k) for u, k in hasil if k not in ("200", "402", "429")]
if cacat:
    print("  CACAT %d:" % len(cacat))
    for u, k in cacat[:15]:
        print("   ", k, u)
    print("  Tindakan: 404 pada entri lama berbentuk salah -> pasang alias di origin;")
    print("            5xx/HTML -> cacat nyata pada endpoint/origin.")
    sys.exit(1)
print("  0 cacat (429 pada rute coba-gratis = kuota per-IP, bukan error)")
