#!/usr/bin/env python3
"""Kerangka jembatan tugas bersama (folder queue + daemon). Salin lalu sesuaikan path.

Pola inti yang wajib dipertahankan:
- klaim atomik os.rename(inbox, kerja)
- dua arah: ke=hermes (CLI) dan ke=<agen> (folder masuk/keluar)
- medan `dari` disalin ke hasil (menentukan notifikasi)
- kunci HTTP dari berkas 0600, loopback saja
"""
import json, os, threading, time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

BASE = "/root/bridge"
INBOX, KERJA, HASIL, GAGAL = (os.path.join(BASE, d) for d in ("inbox", "kerja", "hasil", "gagal"))
AGEN_MASUK = os.path.join(BASE, "agen", "masuk")
AGEN_KELUAR = os.path.join(BASE, "agen", "keluar")
KUNCI_F = "/root/bridge.key"
HERMES = "/root/.hermes/hermes-agent/.hermes/bin/hermes"
PORT = 3003
BATAS = 1200


def iso():
    return datetime.now(timezone.utc).isoformat()


def baca(p):
    try:
        return json.load(open(p))
    except Exception:
        return None


def tulis(p, o):
    tmp = p + ".tmp"
    json.dump(o, open(tmp, "w"), ensure_ascii=False, indent=1)
    os.replace(tmp, p)


def siap():
    for d in (INBOX, KERJA, HASIL, GAGAL, AGEN_MASUK, AGEN_KELUAR):
        os.makedirs(d, exist_ok=True)


def jalan_hermes(t):
    import subprocess
    cmd = [HERMES] + (["-p", t["profil"]] if t.get("profil") else []) + ["-z", t["tugas"], "--yolo"]
    t0 = time.time()
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=BATAS, cwd="/root")
        teks = ((r.stdout or "") + (r.stderr or "")).strip()
        return r.returncode == 0 and bool(teks), "\n".join(teks.splitlines()[-40:])[-6000:], time.time() - t0
    except Exception as e:
        return False, "%s: %s" % (type(e).__name__, str(e)[:200]), time.time() - t0


def simpan_hasil(t, ok, hasil, detik, oleh):
    out = {"id": t["id"], "status": "selesai" if ok else "gagal", "hasil": hasil, "oleh": oleh,
           "dari": t.get("dari"), "selesai": iso(), "detik": round(detik, 1), "tugas": t.get("tugas", "")[:400]}
    tulis(os.path.join(HASIL if ok else GAGAL, t["id"] + ".json"), out)
    # kirim notifikasi di sini bila t.get("dari") bukan agen tujuan
    return out


def kerja_loop():
    while True:
        for nama in sorted(os.listdir(INBOX)):
            if not nama.endswith(".json"):
                continue
            try:
                os.rename(os.path.join(INBOX, nama), os.path.join(KERJA, nama))
            except OSError:
                continue
            t = baca(os.path.join(KERJA, nama))
            if not t:
                continue
            if t.get("ke") == "agen":
                tulis(os.path.join(AGEN_MASUK, nama), t)
                os.remove(os.path.join(KERJA, nama))          # WAJIB: jangan tertinggal
                continue
            ok, hasil, detik = jalan_hermes(t)
            simpan_hasil(t, ok, hasil, detik, "hermes")
            os.remove(os.path.join(KERJA, nama))
        time.sleep(3)


def agen_loop():
    while True:
        for nama in sorted(os.listdir(AGEN_KELUAR)):
            if not nama.endswith(".json"):
                continue
            d = baca(os.path.join(AGEN_KELUAR, nama))
            if not d:
                continue
            tid = d.get("id") or nama[:-5]
            simpan_hasil({"id": tid, "dari": d.get("dari", "agen"), "tugas": d.get("tugas", "")},
                         bool(d.get("ok", True)), str(d.get("hasil", ""))[:6000], float(d.get("detik") or 0), "agen")
            os.remove(os.path.join(AGEN_KELUAR, nama))
            f = os.path.join(AGEN_MASUK, tid + ".json")
            if os.path.exists(f):
                os.remove(f)                                   # sudah dijawab, bersihkan
        time.sleep(3)


def kunci_sah(h):
    try:
        if not os.path.exists(KUNCI_F):
            return True
        return (h.get("X-Bridge-Key") or "").strip() == open(KUNCI_F).read().strip()
    except Exception:
        return True


class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _k(self, kode, o):
        b = json.dumps(o, ensure_ascii=False).encode()
        self.send_response(kode)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        if self.path.startswith("/status"):
            if not kunci_sah(self.headers):
                return self._k(401, {"ok": False})
            n = lambda d: len([x for x in os.listdir(d) if x.endswith(".json")])
            return self._k(200, {"ok": True, "inbox": n(INBOX), "kerja": n(KERJA), "hasil": n(HASIL),
                                 "gagal": n(GAGAL), "agen_masuk": n(AGEN_MASUK)})
        return self._k(404, {"ok": False})

    def do_POST(self):
        if not self.path.startswith("/tugas"):
            return self._k(404, {"ok": False})
        if not kunci_sah(self.headers):
            return self._k(401, {"ok": False})
        isi = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        if not (isi.get("tugas") or "").strip():
            return self._k(400, {"ok": False, "galat": "tugas kosong"})
        tid = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-") + os.urandom(2).hex()
        o = {"id": tid, "dari": isi.get("dari", "telegram"), "ke": isi.get("ke", "hermes"),
             "profil": isi.get("profil"), "tugas": isi["tugas"], "dibuat": iso()}
        tulis(os.path.join(INBOX, tid + ".json"), o)
        return self._k(202, {"ok": True, "id": tid})

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    siap()
    threading.Thread(target=kerja_loop, daemon=True).start()
    threading.Thread(target=agen_loop, daemon=True).start()
    print("bridge 127.0.0.1:%d" % PORT, flush=True)
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
