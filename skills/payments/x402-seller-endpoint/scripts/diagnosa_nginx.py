#!/usr/bin/env python3
"""diagnosa_nginx.py — baca log akses nginx satu vhost, jawab: penemuan atau konversi yang rusak?

Pakai:  python3 diagnosa_nginx.py /var/log/nginx/<vhost>-akses.log [--sendiri 1.2.3.4]

Keluaran: hitungan status, IP luar yang menerima 402, pembelian 200 dari IP luar (di luar IP sendiri),
UA teratas, dan jalur dengan 402 terbanyak (sinyal permintaan). Tidak menyentuh jaringan.
"""
import argparse, collections, re, sys

POLA = re.compile(r'^(\S+) \S+ \S+ \[([^\]]+)\] "(GET|POST|HEAD) ([^ ]+) [^"]*" (\d{3}) (\d+) "([^"]*)" "([^"]*)"')
CRAWLER = ("crawler", "health/", "directory", "indexer", "probe", "scanner", "bazaar", "radar",
           "observer", "lens", "prober", "monitor", "uptime")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("log")
    ap.add_argument("--sendiri", action="append", default=[], help="IP milik kita (boleh berulang)")
    a = ap.parse_args()
    sendiri = set(a.sendiri)
    st = collections.Counter()
    luar402 = collections.Counter()
    luar200 = collections.Counter()
    jalur402 = collections.Counter()
    ua = collections.Counter()
    crawl = collections.Counter()
    n = 0
    for ln in open(a.log, errors="replace"):
        m = POLA.match(ln)
        if not m:
            continue
        ip, _tgl, _v, url, kode, _byt, _ref, agent = m.groups()
        n += 1
        st[kode] += 1
        p = url.split("?")[0]
        ua[agent[:42]] += 1
        if any(c in agent.lower() for c in CRAWLER):
            crawl[agent[:42]] += 1
        if ip in sendiri:
            continue
        if kode == "402":
            luar402[ip] += 1
            jalur402[p] += 1
        elif kode == "200" and p.endswith(".php"):
            luar200[(ip, p)] += 1
    print("  baris terurai            :", n)
    print("  status                   :", dict(st.most_common()))
    print("  IP luar dapat 402        :", len(luar402), "IP ·", sum(luar402.values()), "kali")
    print("  200 berbayar dari luar   :", sum(luar200.values()), "kejadian ·", len({k[0] for k in luar200}), "IP")
    print("  UA pengindeks (agregat)  :", sum(crawl.values()), "dari", sum(ua.values()), "permintaan")
    print("\n  jalur dengan 402 terbanyak (sinyal permintaan):")
    for p, c in jalur402.most_common(10):
        print("   %-34s %5d" % (p[-34:], c))
    print("\n  UA teratas:")
    for k, v in ua.most_common(8):
        print("   %-42s %d" % (k, v))
    print("\n  BACAAN: 402 banyak + 200-luar 0 = PENEMUAN jalan, KONVERSI mati (uji-gratis/harga/kejelasan nilai)."
          " 402 sedikit/0 = masalah penemuan (daftar ulang pintu, dorong ke MCP).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
