#!/usr/bin/env python3
"""pppoe_audit.py — audit PPPoE/Hotspot RouterOS secara READ-ONLY.

Yang diperiksa (semuanya dari `/print`, tidak ada yang menulis ke router):
  1. hitungan: secret, secret disabled, sesi aktif, sesi tanpa secret (hantu),
     secret tanpa sesi
  2. profil TANPA rate-limit (pelanggan tanpa batas) + berapa secret memakainya
  3. secret menunjuk profil yang tidak ada
  4. format rate-limit aneh (jumlah sisi tidak genap, token >1 pasangan)
  5. remote-address kembar antar secret, dan IP kembar antar sesi aktif
  6. queue-type yang dipakai profil tapi tidak ada di /queue/type
  7. server PPPoE: profile default, method auth, keepalive

Pemakaian:
  pppoe_audit.py                        pakai /root/mikrotik/data/setelan.json
  pppoe_audit.py --json                 keluaran JSON (untuk panel/cron)
  pppoe_audit.py --ketat                exit 1 bila ada temuan (untuk gerbang)
  pppoe_audit.py --snapshot snap.json   baca snapshot, tanpa menyentuh router

Snapshot: JSON {"secret": [...], "active": [...], "profile": [...],
"queue_type": [...], "server": [...]} — bentuk yang sama dengan hasil /print.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PERINTAH = {
    "secret": "/ppp/secret/print",
    "active": "/ppp/active/print",
    "profile": "/ppp/profile/print",
    "queue_type": "/queue/type/print",
    "server": "/interface/pppoe-server/server/print",  # ROS6; ROS7: /ppp/server
}


def ambil_dari_router(setelan_path: str) -> dict:
    import ros  # klien lokal (satu koneksi per perintah)

    with open(setelan_path, encoding="utf-8") as f:
        s = json.load(f)
    hasil = {}
    for kunci, cmd in PERINTAH.items():
        try:
            with ros.Ros(s["host"], s["user"], s["sandi"], int(s.get("port", 8728)),
                         bool(s.get("tls"))) as r:
                hasil[kunci] = r.jalankan(cmd)
        except Exception as e:  # jalur ROS6/ROS7 berbeda: jangan matikan audit
            hasil[kunci] = []
            hasil.setdefault("_galat", {})[kunci] = f"{type(e).__name__}: {e}"
    return hasil


def cek_pasangan_rate(rate: str) -> bool:
    """True bila format rate-limit wajar: tiap token 1-2 sisi dipisah '/'.

    RouterOS: rx/tx [burst-rx/tx [threshold-rx/tx [time-rx/tx [priority
    [limit-at-rx/tx [min-rx/tx]]]]]]. Token tanpa '/' sah (berlaku dua arah).
    """
    for tok in rate.split():
        if tok.count("/") > 1:
            return False
        for sisi in tok.split("/"):
            if not sisi:
                return False
            inti = sisi.rstrip("kKmMgG")
            if not inti.isdigit() and not inti.replace(".", "", 1).isdigit():
                return False
    return True


def audit(d: dict) -> dict:
    secret = d.get("secret", [])
    active = d.get("active", [])
    profil = {p.get("name"): p for p in d.get("profile", [])}
    qtype = {q.get("name") for q in d.get("queue_type", [])}
    server = d.get("server", [])

    nama_secret = {s.get("name"): s for s in secret}
    nama_aktif = {a.get("name"): a for a in active}

    temuan: list[dict] = []

    def tambah(kelas, tingkat, pesan, contoh=None):
        temuan.append({"kelas": kelas, "tingkat": tingkat, "pesan": pesan,
                       "contoh": contoh or []})

    mati = [s for s in secret if s.get("disabled") == "true"]
    hantu = [a for a in active if a.get("name") not in nama_secret]
    tanpa_sesi = [s for s in secret if s.get("name") not in nama_aktif
                  and s.get("disabled") != "true"]

    # 1. profil tanpa rate-limit
    dipakai: dict[str, list[str]] = {}
    for s in secret:
        dipakai.setdefault(s.get("profile", "default"), []).append(s.get("name", ""))
    kosong = []
    for nama, p in profil.items():
        if not (p.get("rate-limit") or "").strip():
            kosong.append({"profil": nama, "jumlah_secret": len(dipakai.get(nama, [])),
                           "contoh": dipakai.get(nama, [])[:5]})
    dipakai_tanpa_batas = [k for k in kosong if k["jumlah_secret"] > 0]
    catatan = [k["profil"] for k in kosong if k["jumlah_secret"] == 0]
    if dipakai_tanpa_batas:
        tambah("profil-tanpa-rate-limit", "tinggi",
               f"{len(dipakai_tanpa_batas)} profil tanpa rate-limit DIPAKAI secret"
               " (pelanggan tak terbatas)", dipakai_tanpa_batas)

    # 2. secret menunjuk profil hilang
    hilang = sorted({s.get("profile", "default") for s in secret} - set(profil))
    if hilang:
        tambah("profil-hilang", "tinggi",
               "secret menunjuk profil yang tidak ada", hilang)

    # 3. format rate-limit aneh
    aneh = [{"profil": n, "rate": p.get("rate-limit")}
            for n, p in profil.items()
            if (p.get("rate-limit") or "").strip()
            and not cek_pasangan_rate(p.get("rate-limit", ""))]
    if aneh:
        tambah("rate-limit-format", "sedang", "rate-limit tidak berpasangan benar", aneh)

    # 4. remote-address kembar / IP sesi kembar
    alamat: dict[str, list[str]] = {}
    for s in secret:
        ra = (s.get("remote-address") or "").strip()
        if ra and ra not in ("0.0.0.0",):
            alamat.setdefault(ra, []).append(s.get("name", ""))
    kembar = [{"alamat": a, "secret": n} for a, n in alamat.items() if len(n) > 1]
    if kembar:
        tambah("ip-kembar-secret", "tinggi",
               "dua secret memakai remote-address sama (satu konek, satu gagal)", kembar)

    ip_aktif: dict[str, list[str]] = {}
    for a in active:
        ip = (a.get("address") or "").strip()
        if ip:
            ip_aktif.setdefault(ip, []).append(a.get("name", ""))
    kembar_aktif = [{"ip": i, "sesi": n} for i, n in ip_aktif.items() if len(n) > 1]
    if kembar_aktif:
        tambah("ip-kembar-sesi", "tinggi", "dua sesi aktif memakai IP sama", kembar_aktif)

    # 5. queue-type dipakai profil tapi tidak ada
    qt_hilang = sorted({p.get("queue-type", "") for p in profil.values()}
                       - qtype - {""})
    if qt_hilang:
        tambah("queue-type-hilang", "sedang",
               "profil memakai queue-type yang tidak terdaftar", qt_hilang)

    # 6. server PPPoE
    ringkas_server = [{"service": s.get("service-name", ""),
                       "interface": s.get("interface", ""),
                       "default_profile": s.get("default-profile", ""),
                       "auth": s.get("authentication", ""),
                       "keepalive": s.get("keepalive-timeout", ""),
                       "disabled": s.get("disabled", "false")} for s in server]

    return {
        "hitung": {"secret": len(secret), "secret_disabled": len(mati),
                   "sesi_aktif": len(active), "profil": len(profil),
                   "queue_type": len(qtype), "server_pppoe": len(server)},
        "profil_tanpa_rate_tak_dipakai": catatan,
        "sesi_tanpa_secret": [a.get("name") for a in hantu][:20],
        "secret_tanpa_sesi": len(tanpa_sesi),
        "server": ringkas_server,
        "temuan": temuan,
        "galat": d.get("_galat", {}),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit PPPoE RouterOS read-only.")
    ap.add_argument("--setelan", default="/root/mikrotik/data/setelan.json")
    ap.add_argument("--snapshot", help="berkas JSON snapshot, tanpa router")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--ketat", action="store_true", help="exit 1 bila ada temuan")
    a = ap.parse_args()

    if a.snapshot:
        with open(a.snapshot, encoding="utf-8") as f:
            d = json.load(f)
    else:
        d = ambil_dari_router(a.setelan)

    h = audit(d)
    if a.json:
        print(json.dumps(h, ensure_ascii=False, indent=1))
    else:
        c = h["hitung"]
        print(f"secret {c['secret']} (disabled {c['secret_disabled']}) · "
              f"sesi aktif {c['sesi_aktif']} · profil {c['profil']} · "
              f"queue-type {c['queue_type']} · server {c['server_pppoe']}")
        print(f"sesi tanpa secret: {len(h['sesi_tanpa_secret'])} · "
              f"secret tanpa sesi: {h['secret_tanpa_sesi']}")
        for s in h["server"]:
            print(f"  server {s['service'] or '-'} di {s['interface']} "
                  f"profil {s['default_profile']} auth {s['auth']}")
        if h["profil_tanpa_rate_tak_dipakai"]:
            print("catatan: profil tanpa rate-limit yang tidak dipakai secret: "
                  + ", ".join(h["profil_tanpa_rate_tak_dipakai"]))
        if not h["temuan"]:
            print("TEMUAN: 0")
        for t in h["temuan"]:
            print(f"[{t['tingkat']}] {t['kelas']}: {t['pesan']}")
            for c in t["contoh"][:6]:
                print("   ", c if isinstance(c, str) else json.dumps(c, ensure_ascii=False))
        for k, v in h["galat"].items():
            print(f"  (galat baca {k}: {v})")
    if a.ketat and h["temuan"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
