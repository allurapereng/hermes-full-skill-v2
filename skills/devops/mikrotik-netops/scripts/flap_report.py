#!/usr/bin/env python3
"""flap_report.py — siapa pelanggan yang putus-nyambung (flap), dan seberapa sering.

Dua mode:

  --berkas  (default) baca state kolektor panel /root/mikrotik/data/ppp-flap.json
            bentuk: {"uptime": <detik>,
                     "users": {nama: {"mati": n, "hidup": m, "mati_t": t, ...}},
                     "state": {nama: "on"|"off"}}
            Putus nyata = mati - 1 (transisi pertama saat router boot/panel hidup
            adalah baseline, bukan gangguan).

  --ukur N  ukur langsung dari router: sampel /ppp/active tiap 5 detik selama N
            detik. User yang hilang dan TETAP hilang setelah `--tenggang` detik
            (default 10) dihitung putus; hilang lalu kembali di bawah tenggang
            diabaikan (itu jitter polling, bukan gangguan pelanggan).

Aturan tenggang 10 detik itu bukan selera: poller panel berjalan 5 detik, jadi
satu sampel yang meleset tidak boleh dihitung. Di bawah 10 detik, laporan
penuh pelanggan yang sebenarnya online.

  flap_report.py                        top 20 dari berkas state
  flap_report.py --top 50 --json
  flap_report.py --ukur 60              ukur 60 detik langsung dari router

Keluar dengan 0 selalu (read-only); pakai --json untuk panel/cron.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
DEFAULT_BERKAS = "/root/mikrotik/data/ppp-flap.json"
DEFAULT_SETELAN = "/root/mikrotik/data/setelan.json"


def dari_berkas(path: str, top: int) -> dict:
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    # "users" = penghitung {mati, hidup, mati_t, hidup_t}; "state" = on/off terakhir
    state = d.get("users", {}) or {}
    uptime = float(d.get("uptime") or 0)
    baris = []
    for nama, s in state.items():
        putus = max(0, int(s.get("mati", 0)) - 1)
        nyambung = max(0, int(s.get("hidup", 0)) - 1)
        menit = max(1.0, (uptime or 1) / 60.0)
        baris.append({
            "nama": nama,
            "putus": putus,
            "nyambung": nyambung,
            "putus_per_jam": round(putus / (menit / 60.0), 2),
            "terakhir_mati": s.get("mati_t"),
        })
    baris.sort(key=lambda r: (-r["putus"], r["nama"]))
    total = sum(r["putus"] for r in baris)
    return {
        "sumber": path,
        "uptime_detik": int(uptime),
        "user_dilacak": len(state),
        "total_putus": total,
        "putus_per_jam_semua": round(total / max(1e-9, (uptime / 3600.0)), 2),
        "user_tanpa_putus": sum(1 for r in baris if r["putus"] == 0),
        "top": baris[:top],
    }


def ukur_langsung(setelan: str, detik: int, tenggang: int, jeda: int = 5) -> dict:
    import ros

    with open(setelan, encoding="utf-8") as f:
        s = json.load(f)

    def sampel() -> set[str]:
        with ros.Ros(s["host"], s["user"], s["sandi"], int(s.get("port", 8728)),
                     bool(s.get("tls"))) as r:
            return {b.get("name", "") for b in r.jalankan("/ppp/active/print",
                                                          proplist="name")}

    awal = sampel()
    hilang_sejak: dict[str, float] = {}
    putus: dict[str, int] = {}
    t0 = time.time()
    while time.time() - t0 < detik:
        time.sleep(jeda)
        sekarang = sampel()
        sekarang_t = time.time()
        for nama in awal:
            if nama not in sekarang:
                hilang_sejak.setdefault(nama, sekarang_t)
                if sekarang_t - hilang_sejak[nama] >= tenggang:
                    putus[nama] = putus.get(nama, 0) + 1
                    hilang_sejak.pop(nama, None)   # hitung sekali per kejadian
            else:
                hilang_sejak.pop(nama, None)
    baris = [{"nama": n, "putus": k} for n, k in putus.items()]
    baris.sort(key=lambda r: -r["putus"])
    return {"sumber": "router", "detik_ukur": detik, "tenggang_detik": tenggang,
            "sesi_awal": len(awal), "jumlah_flap": sum(putus.values()), "top": baris[:20]}


def main() -> int:
    ap = argparse.ArgumentParser(description="Laporan flap PPPoE (read-only).")
    ap.add_argument("--berkas", default=DEFAULT_BERKAS)
    ap.add_argument("--setelan", default=DEFAULT_SETELAN)
    ap.add_argument("--ukur", type=int, metavar="DETIK",
                    help="ukur langsung dari router selama N detik")
    ap.add_argument("--tenggang", type=int, default=10, help="tenggang detik (default 10)")
    ap.add_argument("--top", type=int, default=20)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    if a.ukur:
        h = ukur_langsung(a.setelan, a.ukur, a.tenggang)
    elif os.path.exists(a.berkas):
        h = dari_berkas(a.berkas, a.top)
    else:
        raise SystemExit(f"berkas tidak ada: {a.berkas} (pakai --ukur untuk mode langsung)")

    if a.json:
        print(json.dumps(h, ensure_ascii=False, indent=1))
        return 0
    if h["sumber"] == "router":
        print(f"ukur {h['detik_ukur']} dtk · {h['sesi_awal']} sesi awal · "
              f"{h['jumlah_flap']} flap (>tenggang {h['tenggang_detik']} dtk)")
    else:
        print(f"{h['user_dilacak']} user dilacak · total putus {h['total_putus']} "
              f"({h['putus_per_jam_semua']}/jam) · {h['user_tanpa_putus']} user tanpa putus")
    if not h["top"]:
        print("tidak ada flap")
    for r in h["top"]:
        ekstra = f" · {r['putus_per_jam']}/jam" if "putus_per_jam" in r else ""
        print(f"  {r['putus']:>3}x  {r['nama']}{ekstra}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
