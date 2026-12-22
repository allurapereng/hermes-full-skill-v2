#!/usr/bin/env python3
"""smtp_cek.py — cek kredensial SMTP (bukan AWS): hidup? bisa kirim?

Masukan: berkas gaya .env (blok MAIL_HOST/MAIL_PORT/MAIL_USERNAME/MAIL_PASSWORD/MAIL_FROM_ADDRESS).
Uji: konek (port tertulis → 587 STARTTLS / 465 SSL / 25 / 2525) → EHLO → AUTH (satu metode) → MAIL FROM/RCPT TO,
DATA hanya dengan --mode-kirim.

  python3 smtp_cek.py batch daftar.txt --kirim alamat@operator
  python3 smtp_cek.py batch daftar.txt --kirim x@y --mode-kirim
  python3 smtp_cek.py satu smtp.gmail.com 587 user pass --kirim x@y

Verdict: HIDUP (login+DATA) · HIDUP-kuota (535 limit reached) · LOGIN-SAJA · MATI · TIDAK-BISA-DIUJI.
"""
import argparse
import json
import os
import re
import smtplib
import socket
import ssl
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE
URUT_PORT = [587, 465, 25, 2525, 1025]
PRIORITAS = {"OK": 0, "DITOLAK": 1, "GAGAL": 2, "KONEK-GAGAL": 3, "TIMEOUT": 4, "DNS-GAGAL": 5}


def baca(path):
    blok, cur = [], {}
    for baris in open(path, encoding="utf-8", errors="replace"):
        b = baris.strip()
        if not b or b.startswith("#"):
            continue
        k, _, v = b.partition(":")
        k, v = k.strip().upper(), v.strip()
        if k in ("URL", "METHOD"):
            if cur.get("host") and cur.get("user"):
                blok.append(cur)
            cur = {}
            continue
        if k in ("MAIL_HOST", "SMTP_HOST"):
            cur["host"] = v
        elif k in ("MAIL_PORT", "SMTP_PORT"):
            cur["port"] = v
        elif k in ("MAIL_USERNAME", "SMTP_USERNAME", "MAIL_USER"):
            cur["user"] = v
        elif k in ("MAIL_PASSWORD", "SMTP_PASSWORD", "MAIL_PASS"):
            cur["pass"] = v
        elif k in ("MAIL_FROM_ADDRESS", "MAIL_FROM"):
            cur["dari"] = v
    if cur.get("host") and cur.get("user"):
        blok.append(cur)
    unik, lihat = [], set()
    for x in blok:
        t = (x["host"].lower(), x.get("port", ""), x["user"], x.get("pass", ""))
        if t in lihat:
            continue
        lihat.add(t)
        unik.append(x)
    return unik


def pesan_dari(err):
    return (err.decode("utf-8", "replace") if isinstance(err, bytes) else str(err or ""))[:180]


def coba(host, port, user, sandi, kirim, dari, benar_kirim, timeout=15):
    hasil = {"host": host, "port": port, "login": "", "kirim": "", "kode": "", "ms": 0}
    t0 = time.time()
    s = None
    try:
        if int(port) == 465:
            s = smtplib.SMTP_SSL(host, int(port), timeout=timeout, context=CTX)
        else:
            s = smtplib.SMTP(host, int(port), timeout=timeout)
            s.ehlo()
            if s.has_extn("starttls"):
                s.starttls(context=CTX)
                s.ehlo()
        try:
            # satu metode saja: kalau gagal, smtplib tidak mencoba metode kedua
            # (Gmail menutup koneksi setelah percobaan kedua sehingga 535 hilang)
            if "auth" in s.esmtp_features:
                s.esmtp_features["auth"] = "PLAIN"
            s.login(user, sandi)
            hasil["login"] = "OK"
        except smtplib.SMTPAuthenticationError as e:
            m = pesan_dari(e.smtp_error)
            hasil["login"] = "DITOLAK"
            hasil["kode"] = str(e.smtp_code)
            hasil["pesan"] = m
            if "limit is reached" in m.lower():
                hasil["kuota_habis"] = True
            if "not valid email address" in m.lower():
                hasil["username_tak_sah"] = True
            return hasil
        except Exception as e:
            hasil["login"] = "GAGAL"
            hasil["pesan"] = f"{type(e).__name__}: {str(e)[:140]}"
            return hasil

        if kirim:
            pengirim = dari if dari and "@" in dari else (user if "@" in user else f"{user}@{host}")
            badan = (f"From: {pengirim}\r\nTo: {kirim}\r\nSubject: uji smtp cek\r\n"
                     f"Date: {datetime.now(timezone.utc).strftime('%a, %d %b %Y %H:%M:%S +0000')}\r\n"
                     f"Message-ID: <{int(time.time())}.{abs(hash(user)) % 99999}@{host}>\r\n\r\nhalo\r\n")
            try:
                if benar_kirim:
                    s.sendmail(pengirim, [kirim], badan.encode())
                    hasil["kirim"] = "TERKIRIM"
                else:
                    s.mail(pengirim)
                    kode, pesan = s.rcpt(kirim)
                    hasil["kirim"] = "DITERIMA" if kode in (250, 251) else f"DITOLAK {kode}"
                    hasil["pesan"] = pesan_dari(pesan)
                    try:
                        s.rset()
                    except Exception:
                        pass
            except Exception as e:
                hasil["kirim"] = "GAGAL"
                hasil["pesan"] = f"{type(e).__name__}: {str(e)[:180]}"
    except socket.timeout:
        hasil["login"] = "TIMEOUT"
    except socket.gaierror as e:
        hasil["login"] = "DNS-GAGAL"
        hasil["pesan"] = str(e)[:120]
    except Exception as e:
        hasil["login"] = "KONEK-GAGAL"
        hasil["pesan"] = f"{type(e).__name__}: {str(e)[:140]}"
    finally:
        if s is not None:
            try:
                s.quit()
            except Exception:
                try:
                    s.close()
                except Exception:
                    pass
        hasil["ms"] = int((time.time() - t0) * 1000)
    return hasil


def nilai(h):
    if h["login"] == "OK" and h["kirim"] == "TERKIRIM":
        return "HIDUP"
    if h.get("kuota_habis"):
        return "HIDUP-kuota"
    if h["login"] == "OK":
        return "LOGIN-SAJA"
    if h["login"] in ("DNS-GAGAL",) or h.get("username_tak_sah"):
        return "TIDAK-BISA-DIUJI"
    return "MATI"


def periksa(x, kirim, benar_kirim, hanya=False):
    daftar_port = [x["port"]] if x.get("port") else []
    if not hanya:
        for p in URUT_PORT:
            if str(p) not in daftar_port:
                daftar_port.append(str(p))
    catatan = []
    for p in daftar_port[:4]:
        h = coba(x["host"], p, x["user"], x.get("pass", ""), kirim, x.get("dari"), benar_kirim)
        h["user"] = x["user"]
        catatan.append(h)
        if h["login"] == "OK":
            break
    best = sorted(catatan, key=lambda c: PRIORITAS.get(c["login"], 9))[0]
    best["percobaan"] = [{"port": c["port"], "login": c["login"], "kode": c["kode"]} for c in catatan]
    best["verdict"] = nilai(best)
    return best


def main():
    ap = argparse.ArgumentParser(description="Cek kredensial SMTP (hidup + bisa kirim)")
    ap.add_argument("mode", choices=["batch", "satu"])
    ap.add_argument("arg1")
    ap.add_argument("arg2", nargs="?")
    ap.add_argument("arg3", nargs="?")
    ap.add_argument("arg4", nargs="?")
    ap.add_argument("--kirim", default="", help="alamat tujuan uji")
    ap.add_argument("--mode-kirim", dest="benar", action="store_true", help="benar-benar kirim (DATA)")
    ap.add_argument("--pekerja", type=int, default=4)
    ap.add_argument("--keluar", default="hasil-smtp")
    a = ap.parse_args()

    if a.mode == "satu":
        daftar = [{"host": a.arg1, "port": a.arg2 or "587", "user": a.arg3, "pass": a.arg4 or ""}]
    else:
        daftar = baca(a.arg1)

    print(f"[baca] {len(daftar)} kredensial unik · uji kirim ke {a.kirim or '(tidak diuji)'}")
    hasil = []
    with ThreadPoolExecutor(max_workers=max(1, a.pekerja)) as ex:
        hanya = (a.mode == "satu")
        for i, h in enumerate(ex.map(lambda x: periksa(x, a.kirim or None, a.benar, hanya), daftar), 1):
            hasil.append(h)
            print(f"[{i}/{len(daftar)}] {h['verdict']:<15} {h['host']}:{h['port']} {h['login']} {h['kirim']} {h['user']}")

    os.makedirs(a.keluar, exist_ok=True)
    with open(os.path.join(a.keluar, "hasil.jsonl"), "w", encoding="utf-8") as f:
        for h in hasil:
            f.write(json.dumps(h, ensure_ascii=False) + "\n")
    md = os.path.join(a.keluar, "HASIL.md")
    with open(md, "w", encoding="utf-8") as f:
        f.write(f"# Cek SMTP — {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC\n\n")
        f.write("| no | verdict | host:port | user | login | kirim | pesan |\n|---|---|---|---|---|---|---|\n")
        for i, h in enumerate(hasil, 1):
            f.write(f"| {i} | {h['verdict']} | {h['host']}:{h['port']} | {h['user']} | {h['login']} | {h['kirim']} "
                    f"| {(h.get('pesan') or '').replace('|', '/')[:90]} |\n")
    ringkas = {v: sum(1 for h in hasil if h["verdict"] == v) for v in ("HIDUP", "HIDUP-kuota", "TIDAK-BISA-DIUJI", "MATI")}
    print(f"\n[selesai] {ringkas} · {md}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
