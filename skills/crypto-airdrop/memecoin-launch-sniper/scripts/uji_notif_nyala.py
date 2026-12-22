#!/usr/bin/env python3
"""Harness setelan NOTIF: buktikan setelan berlaku + jalur kirim ke chat hidup.

Kenapa perlu: membaca file config TIDAK membuktikan kode membacanya. Dua bug senyap
yang ditangkap harness ini:
  1. nama kunci beda ejaan (config `..._menit`, kode baca `..._minit`) -> kode selalu
     pakai default bawaan, setelan tidak pernah berlaku;
  2. `cfg.get("k") or <default>` menelan nilai 0 yang sah -> "tanpa batas"/"mati"
     tidak pernah aktif, gejalanya seolah kode mengabaikan config.

Pakai:
    PANEL_MODUL=sniper.panel PANEL_KELAS=Panel ./.venv/bin/python3 \
        scripts/uji_notif_nyala.py [--no-send]

Default: cari kelas panel di modul yang dicoba berurutan (`sniper.panel`, `panel`),
ambil token dari `.env` (BOT_TOKEN) dan admin dari config/sniper.json.
`--no-send` = cuma cek setelan, tidak mengirim pesan (jangan spam grup operator).
"""
import argparse
import asyncio
import importlib
import json
import os
import sys

sys.path.insert(0, os.getcwd())


class OrchPalsu:
    """Cukup punya `.cfg` - itu satu-satunya yang dibaca konstruktor panel."""

    def __init__(self, cfg):
        self.cfg = cfg


def baca_env(path=".env"):
    env = {}
    try:
        for ln in open(path):
            ln = ln.strip()
            if "=" in ln and not ln.startswith("#"):
                k, v = ln.split("=", 1)
                env[k] = v.strip().strip('"').strip("'")
    except Exception:
        pass
    return env


def ambil_kelas():
    modul = os.environ.get("PANEL_MODUL", "sniper.panel")
    kelas = os.environ.get("PANEL_KELAS", "Panel")
    m = importlib.import_module(modul)
    return getattr(m, kelas)


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-send", action="store_true",
                    help="jangan kirim pesan uji (cuma periksa setelan)")
    ap.add_argument("--config", default="config/sniper.json")
    a = ap.parse_args()

    cfg = json.load(open(a.config))
    env = baca_env()
    Panel = ambil_kelas()

    log = []

    def catat(t):
        log.append(str(t))
        print("   LOG:", str(t)[:110])

    p = Panel(env.get("BOT_TOKEN") or "",
              cfg.get("admin_id") or cfg.get("notif_chat_id") or 1,
              OrchPalsu(cfg), log=catat)

    print("=== NILAI EFEKTIF (yang benar-benar dipakai bot) ===")
    bl = getattr(p, "_batas_notif_menit", None)
    ga = getattr(p, "_gambar_aktif", None)
    print(f"  batas laju   : {bl}" + ("  (0 = TANPA BATAS)" if bl == 0 else
                                     "  <-- MASIH DIBATASI, cek ejaan kunci/`or`"))
    print(f"  gambar aktif : {ga}" + ("  (dimatikan)" if ga is False else
                                     "  <-- MASIH HIDUP"))
    print(f"  umur maks    : {cfg.get('notif_umur_maks_sec')} (0 = jangan pernah buang)")
    print(f"  antre maks   : {cfg.get('notif_antre_maks')}")

    ttl = cfg.get("notif_umur_maks_sec")
    ttl = 0.0 if ttl is None else float(ttl)
    umur = 1645.0
    print(f"  simulasi notif umur {umur:.0f}s -> dibuang? "
          f"{bool(ttl > 0 and umur > ttl)}")

    if a.no_send:
        print("\n(--no-send: pesan uji dilewati)")
        return

    print("\n=== UJI KIRIM (kirim foto juga: harus keluar TEKS) ===")
    j = await p.notif("<b>UJI JALUR NOTIF</b> - harness setelan notif", None,
                      "https://pump.fun/api/og/coin/UJICOBApump")
    print("  hasil:", j)
    bukti = [t for t in log if "TERKIRIM" in t]
    print("  notif masuk chat :", "YA" if (j.get("ok") or bukti) else "TIDAK")
    print("  baris bukti      :", bukti[-1][:90] if bukti else "(tidak ada)")


asyncio.run(main())
