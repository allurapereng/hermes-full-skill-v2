#!/usr/bin/env python3
"""diagnosa_ram.py — kelompokkan pemakai RAM nyata (RSS) per aplikasi.

Jalankan tanpa argumen: python3 diagnosa_ram.py
Ubahlah tabel pola di grup() sesuai tumpukan aplikasi di mesin ini (tambahkan nama proyek milik operator),
biarkan urutan pemeriksaan: proyek spesifik dulu, "lain-lain" paling akhir.
"""
import subprocess
from collections import defaultdict

out = subprocess.run(["ps", "-eo", "pid,ppid,etimes,rss,%mem,%cpu,args", "--sort=-rss"],
                     capture_output=True, text=True).stdout.splitlines()[1:]


def grup(cmd: str) -> str:
    c = cmd
    # ── pola proyek (urut dari paling spesifik) ──
    for pola, nama in (
        ("/root/solscan", "bot solscan"),
        ("/root/dexpaid", "dexpaid"),
        ("/root/belijual", "belijual"),
        ("/root/analisa", "analisa"),
        ("/root/tembak", "tembak"),
        ("/root/mikrotik", "mikrotik"),
        ("/root/TRADE", "TRADE (trading)"),
        ("/root/btcpanel", "TRADE (trading)"),
        ("/root/duplikat-panel", "panel kecil (aws/duplikat)"),
        ("/root/aws-panel", "panel kecil (aws/duplikat)"),
    ):
        if pola in c:
            return nama
    # ── infrastruktur ──
    if "chrome" in c or "chromium" in c:
        return "chromium (otomasi web)"
    if "/root/.hermes" in c:
        return "Hermes (runtime agen)"
    if "journald" in c:
        return "systemd-journald"
    if "/opt/weed" in c:
        return "seaweed S3"
    if "postgres" in c:
        return "postgres"
    if "tor" in c.split()[0] or "/tor" in c:
        return "tor"
    if "node" in c or "vite" in c or "npm" in c:
        if "panel-nest" in c:
            return "panel-nest (Node + Vite)"
        if "panel-go" in c:
            return "panel-go (Vite)"
        return "node lainnya"
    return "lain-lain"


tot, jml, contoh = defaultdict(float), defaultdict(int), defaultdict(list)
for l in out:
    f = l.split(None, 6)
    if len(f) < 7:
        continue
    _, _, _, rss, _, _, cmd = f
    mb = int(rss) / 1024
    if mb < 0.5:
        continue
    g = grup(cmd)
    tot[g] += mb
    jml[g] += 1
    if len(contoh[g]) < 3 and mb > 20:
        contoh[g].append(f"{mb:.0f}MB {cmd[:58]}")

print("  TOTAL RAM per kelompok (RSS; memori bersama terhitung berulang → jumlah > angka `used`):")
for g, mb in sorted(tot.items(), key=lambda kv: -kv[1]):
    print(f"   {mb:7.0f} MB  ({jml[g]:2d} proses)  {g}")
print(f"\n   jumlah proses: {sum(jml.values())} · total RSS {sum(tot.values()):.0f} MB")

print("\n  Contoh proses terbesar per kelompok:")
for g, mb in sorted(tot.items(), key=lambda kv: -kv[1]):
    if contoh[g]:
        print(f"   [{g}]")
        for c in contoh[g]:
            print("      ", c)
