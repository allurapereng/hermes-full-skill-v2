#!/usr/bin/env python3
"""DAFTAR PROGRAM IMMUNEFI — panen inventaris program bounty + plafon + status KYC.

Sumber: halaman publik https://immunefi.com/bug-bounty/ (payload JSON tertanam/RSC).
Tidak butuh login. Terbukti 14 Des 2026: 151 program, plafon gabungan $88.426.097,
61 aktif tanpa KYC (payout tidak menuntut identitas).

Keluaran: IMMUNEFI-PROGRAM.jsonl + ringkasan; filter --tanpa-kyc / --min 1000000.
"""
import argparse, json, re, sys, urllib.error, urllib.request
from pathlib import Path

D = Path("/root/ladang-dana")
KELUARAN = D / "IMMUNEFI-PROGRAM.jsonl"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/131.0", "Accept": "text/html"}
POLA = re.compile(
    r'\{"contentfulId":"[^"]+","slug":"([^"]+)","url":"([^"]+)","launchDate":"[^"]*",'
    r'"updatedDate":"([^"]*)","pausedAt":([^,]*),"kyc":(true|false),"maxBounty":(\d+),'
    r'"logo":"[^"]*","project":"([^"]*)"(.*?)\}', re.S)


def ambil():
    r = urllib.request.urlopen(urllib.request.Request("https://immunefi.com/bug-bounty/", headers=UA), timeout=40)
    return r.read(4_000_000).decode("utf-8", "replace").replace('\\"', '"')


def panen(teks):
    out = {}
    for m in POLA.finditer(teks):
        slug, url, upd, paused, kyc, maxb, proj, rest = m.groups()
        lang = re.findall(r'"language":\[([^\]]*)\]', rest[:600])
        eco = re.findall(r'"ecosystem":\[([^\]]*)\]', rest[:600])
        out[slug] = {"slug": slug, "url": "https://immunefi.com" + url, "project": proj,
                     "max_bounty_usd": int(maxb), "kyc": kyc == "true",
                     "paused": paused not in ("null",), "updated": upd[:10],
                     "bahasa": (lang[0][:120] if lang else ""),
                     "ekosistem": (eco[0][:80] if eco else "")}
    return sorted(out.values(), key=lambda x: -x["max_bounty_usd"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tanpa-kyc", action="store_true")
    ap.add_argument("--min", type=int, default=0)
    ap.add_argument("--tulis", action="store_true")
    a = ap.parse_args()
    prog = panen(ambil())
    if a.min:
        prog = [p for p in prog if p["max_bounty_usd"] >= a.min]
    if a.tanpa_kyc:
        prog = [p for p in prog if not p["kyc"] and not p["paused"]]
    if a.tulis:
        KELUARAN.write_text("\n".join(json.dumps(p, ensure_ascii=False) for p in prog))
        print(f"ditulis: {KELUARAN} ({len(prog)} program)")
    total = sum(p["max_bounty_usd"] for p in prog)
    print(f"program: {len(prog)} · plafon gabungan ${total:,} · tanpa KYC: {sum(1 for p in prog if not p['kyc'])}")
    for p in prog[:20]:
        print(f"  ${p['max_bounty_usd']:>11,} kyc={str(p['kyc']):5s} paused={str(p['paused']):5s} '
              f"{p['slug'][:28]:28s} {p['project'][:32]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
