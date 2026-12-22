#!/usr/bin/env python3
"""ros.py — klien RouterOS API minimal (stdlib saja), satu koneksi per perintah.

Kenapa satu koneksi per perintah: kalau satu socket dipakai untuk beberapa
perintah berurutan, sisa jawaban yang belum terbaca (mis. jawaban `!re` yang
besar) membuat perintah berikutnya dibaca sebagai sampah dan router membalas
`no such command prefix`. Gejalanya acak dan menipu: perintah pertama sukses,
perintah kedua gagal padahal perintahnya benar.

Pemakaian:
  ros.py --uji                                  identitas + resource (2 koneksi)
  ros.py --perintah "/ppp/active/print"          satu perintah, tabel ringkas
  ros.py --perintah "/ppp/secret/print" --json   keluaran JSON mentah
  ros.py --perintah "/ip/service/print" --proplist name,port,disabled

Kredensial dibaca dari --setelan (default /root/mikrotik/data/setelan.json,
kunci: host, port, user, sandi, tls). Sandi tidak pernah dicetak.
"""
from __future__ import annotations

import argparse
import json
import os
import socket
import ssl
import sys

DEFAULT_SETELAN = "/root/mikrotik/data/setelan.json"


# ---------------------------------------------------------------- protokol
def enc_len(n: int) -> bytes:
    if n < 0x80:
        return bytes([n])
    if n < 0x4000:
        return (n | 0x8000).to_bytes(2, "big")
    if n < 0x200000:
        return (n | 0xC00000).to_bytes(3, "big")
    if n < 0x10000000:
        return (n | 0xE0000000).to_bytes(4, "big")
    return b"\xf0" + n.to_bytes(4, "big")


class RosError(Exception):
    pass


class Ros:
    """Satu instance = satu koneksi. Pakai `with Ros(...) as r:` per perintah."""

    def __init__(self, host: str, user: str, sandi: str, port: int = 8728,
                 tls: bool = False, timeout: float = 20.0):
        self.host, self.user, self.sandi = host, user, sandi
        self.port, self.tls, self.timeout = int(port), bool(tls), timeout
        self.sock = None

    # -- koneksi
    def __enter__(self):
        raw = socket.create_connection((self.host, self.port), timeout=self.timeout)
        if self.tls:
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            raw = ctx.wrap_socket(raw)
        self.sock = raw
        self._login()
        return self

    def __exit__(self, *_):
        try:
            if self.sock:
                self.sock.close()
        finally:
            self.sock = None

    def _kata(self, w: str) -> bytes:
        b = w.encode() if isinstance(w, str) else w
        return enc_len(len(b)) + b

    def _tulis(self, kata: list[str]) -> None:
        buf = b"".join(self._kata(k) for k in kata) + b"\x00"
        self.sock.sendall(buf)

    def _tepat(self, n: int) -> bytes:
        out = b""
        while len(out) < n:
            potong = self.sock.recv(n - len(out))
            if not potong:
                raise RosError("koneksi ditutup router")
            out += potong
        return out

    def _panjang(self) -> int:
        b0 = self._tepat(1)[0]
        if b0 < 0x80:
            return b0
        if b0 < 0xC0:
            return int.from_bytes(self._tepat(2), "big") ^ 0x8000
        if b0 < 0xE0:
            return int.from_bytes(self._tepat(3), "big") ^ 0xC00000
        if b0 < 0xF0:
            return int.from_bytes(self._tepat(4), "big") ^ 0xE0000000
        return int.from_bytes(self._tepat(4), "big")

    def _kalimat(self) -> list[str]:
        kata: list[str] = []
        while True:
            n = self._panjang()
            if n == 0:
                return kata
            kata.append(self._tepat(n).decode("utf-8", "replace"))

    def _login(self) -> None:
        # ROS 6.43+ menerima name/password langsung di /login (plain).
        self._tulis(["/login", f"=name={self.user}", f"=password={self.sandi}"])
        while True:
            kal = self._kalimat()
            if not kal:
                continue
            if kal[0] == "!done":
                return
            if kal[0] == "!trap":
                raise RosError("login ditolak: " + " ".join(kal[1:]))

    # -- perintah
    def jalankan(self, perintah: str, *attr: str, proplist: str | None = None) -> list[dict]:
        kata = [perintah, *attr]
        if proplist:
            kata.append(f"=.proplist={proplist}")
        self._tulis(kata)
        hasil: list[dict] = []
        while True:
            kal = self._kalimat()
            if not kal:
                continue
            tag = kal[0]
            if tag == "!re":
                d = {}
                for k in kal[1:]:
                    if k.startswith("=") and "=" in k[1:]:
                        nama, nilai = k[1:].split("=", 1)
                        d[nama] = nilai
                hasil.append(d)
            elif tag == "!done":
                return hasil
            elif tag == "!trap":
                raise RosError(" ".join(kal[1:]) or "!trap tanpa pesan")
            elif tag == "!fatal":
                raise RosError("fatal: " + " ".join(kal[1:]))


# ---------------------------------------------------------------- CLI
def muat_setelan(path: str) -> dict:
    if not os.path.exists(path):
        raise SystemExit(f"setelan tidak ada: {path}")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def satu_perintah(s: dict, perintah: str, proplist=None) -> list[dict]:
    with Ros(s["host"], s["user"], s["sandi"], int(s.get("port", 8728)),
             bool(s.get("tls"))) as r:
        return r.jalankan(perintah, proplist=proplist)


def cetak_tabel(baris: list[dict]) -> None:
    if not baris:
        print("(kosong)")
        return
    kol = []
    for b in baris:
        for k in b:
            if k not in kol:
                kol.append(k)
    print(" | ".join(kol))
    for b in baris:
        print(" | ".join(str(b.get(k, "")) for k in kol))


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Klien RouterOS API (read-only helper). Satu koneksi per perintah.")
    ap.add_argument("--setelan", default=DEFAULT_SETELAN)
    ap.add_argument("--host")
    ap.add_argument("--port", type=int)
    ap.add_argument("--user")
    ap.add_argument("--sandi")
    ap.add_argument("--perintah", help="mis. /ppp/active/print")
    ap.add_argument("--proplist", help="kolom yang diminta, mis. name,service,address")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--uji", action="store_true",
                    help="2 koneksi berurutan: identitas lalu resource")
    a = ap.parse_args()

    s = muat_setelan(a.setelan) if (a.host is None or a.sandi is None) else {}
    for k, v in (("host", a.host), ("port", a.port), ("user", a.user), ("sandi", a.sandi)):
        if v is not None:
            s[k] = v
    if not s.get("sandi"):
        raise SystemExit("sandi kosong: pakai --setelan atau --sandi")

    if a.uji:
        idn = satu_perintah(s, "/system/identity/print")
        res = satu_perintah(s, "/system/resource/print")
        print("identitas:", idn[0].get("name") if idn else "?")
        if res:
            r = res[0]
            print("papan    :", r.get("board-name"), "| ROS", r.get("version"),
                  "| uptime", r.get("uptime"), "| CPU", r.get("cpu-load") + "%")
        print("OK: 2 koneksi terpisah, tidak ada 'no such command prefix'")
        return 0

    if not a.perintah:
        ap.print_help()
        return 2
    baris = satu_perintah(s, a.perintah, a.proplist)
    if a.json:
        print(json.dumps(baris, ensure_ascii=False, indent=1))
    else:
        print(f"{len(baris)} baris dari {a.perintah}")
        cetak_tabel(baris)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:      # mis. dipipa ke `head` — bukan galat
        os._exit(0)
