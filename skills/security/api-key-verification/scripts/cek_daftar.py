#!/usr/bin/env python3
"""Cek MASSAL daftar API key: gerbang bentuk dulu (lokal), baru probe vendor.

    python3 cek_daftar.py --milik-saya --folder masuk
    python3 cek_daftar.py --milik-saya --berkas masuk/daftar.txt --jeda 0.8
    python3 cek_daftar.py --milik-saya --folder masuk --proxy 1.2.3.4:1080 --simpan-valid

Keluaran: laporan.md + hasil.jsonl (+ kunci-valid.txt 0600 bila --simpan-valid).
Nilai penuh key TIDAK PERNAH ditulis ke laporan. Berhenti otomatis pada 429/403.
"""
import argparse, hashlib, json, os, re, sys, time, urllib.error, urllib.request

SKIP_NAMA = re.compile(r"^(_|BACA-|hasil-|hasil_|arsip-)", re.I)
BARIS = re.compile(r"^\s*([A-Z][A-Z0-9_]{2,})\s*=\s*(\S+)\s*$")
# Bentuk sah: perketat panjang + struktur, jangan hanya awalan.
BENTUK = [
    ("anthropic", re.compile(r"^sk\-ant\-api\d\d\-[A-Za-z0-9_\-]{80,}$")),
    ("openai",    re.compile(r"^sk\-[A-Za-z0-9]{48}$")),
    ("openai",    re.compile(r"^sk\-(proj|svcacct|admin)\-[A-Za-z0-9_\-]{60,}$")),
]
ENDPOINT = {
    "openai":    ("https://api.openai.com/v1/models",
                  {"Authorization": "Bearer {k}"}),
    "anthropic": ("https://api.anthropic.com/v1/models",
                  {"x-api-key": "{k}", "anthropic-version": "2023-06-01"}),
}
VERDICT = {200: "VALID", 401: "SALAH/MATI", 403: "DITOLAK-GEO/WAF",
           429: "VALID-TAPI-LIMIT", 0: "GALAT-JARINGAN"}


def jenis_dari(nilai):
    for nama, pola in BENTUK:
        if pola.match(nilai):
            return nama
    return "?"


def baca(folder=None, berkas=None):
    """Ambil (nama, nilai) dari satu berkas atau dari semua berkas di folder."""
    target = []
    if berkas:
        target = [berkas]
    elif folder:
        for f in sorted(os.listdir(folder)):
            if SKIP_NAMA.match(f):          # contoh/arsip tidak boleh menutupi daftar asli
                continue
            p = os.path.join(folder, f)
            if os.path.isfile(p):
                target.append(p)
    keluar = []
    for p in target:
        for baris in open(p, encoding="utf-8", errors="ignore"):
            s = baris.strip()
            if not s or s.startswith("#"):
                continue
            m = BARIS.match(s)
            nama, nilai = (m.group(1), m.group(2)) if m else ("-", s)
            if "sk-" in nilai:
                keluar.append((os.path.basename(p), nama, nilai))
    return keluar


def pasang_proxy(proxy):
    if not proxy:
        return True
    host, _, port = proxy.partition(":")
    try:
        import socks  # PySocks
    except ImportError:
        print("! PySocks belum ada (python3 -m pip install pysocks) - lanjut LANGSUNG", file=sys.stderr)
        return False
    socks.set_default_proxy(socks.SOCKS5, host, int(port or 1080))
    import socket
    socket.socket = socks.socksocket
    return True


def tanya(jenis, kunci, batas=25):
    url, kepala = ENDPOINT[jenis]
    req = urllib.request.Request(url, headers={k: v.format(k=kunci) for k, v in kepala.items()})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=batas) as r:
            d = json.loads(r.read())
            model = [x.get("id") for x in (d.get("data") or [])][:4]
            return 200, model, round((time.time() - t0) * 1000)
    except urllib.error.HTTPError as e:
        return e.code, [], round((time.time() - t0) * 1000)
    except Exception as e:
        print(f"  ! {jenis}: {str(e)[:70]}", file=sys.stderr)
        return 0, [], round((time.time() - t0) * 1000)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--milik-saya", action="store_true", help="gerbang wajib: key milik operator")
    ap.add_argument("--folder")
    ap.add_argument("--berkas")
    ap.add_argument("--jeda", type=float, default=0.6)
    ap.add_argument("--proxy", help="host:port SOCKS5 (opsional)")
    ap.add_argument("--simpan-valid", action="store_true")
    ap.add_argument("--keluar", default=".")
    a = ap.parse_args()
    if not a.milik_saya:
        sys.exit("GERBANG: tambahkan --milik-saya (alat ini hanya untuk key milik operator)")
    if not (a.folder or a.berkas):
        sys.exit("sebutkan --folder <dir> atau --berkas <file>")
    pasang_proxy(a.proxy)

    baris = baca(a.folder, a.berkas)
    print(f"kandidat: {len(baris)} · jeda {a.jeda}s · {'proxy ' + a.proxy if a.proxy else 'langsung'}")
    hasil, stop = [], None
    for i, (berkas, nama, nilai) in enumerate(baris, 1):
        jenis = jenis_dari(nilai)
        rec = {"berkas": berkas, "nama": nama, "jenis": jenis, "panjang": len(nilai),
               "prefix": nilai[:11], "sha8": hashlib.sha256(nilai.encode()).hexdigest()[:8]}
        if jenis == "?":
            rec.update({"kode": None, "ms": 0, "model": [], "verdict": "BENTUK-TIDAK-SAH"})
        else:
            kode, model, ms = tanya(jenis, nilai)
            rec.update({"kode": kode, "ms": ms, "model": model,
                        "verdict": VERDICT.get(kode, f"KODE-{kode}")})
            if rec["verdict"] in ("VALID-TAPI-LIMIT", "DITOLAK-GEO/WAF"):
                hasil.append(rec)
                stop = f"{rec['verdict']} di baris {i} - berhenti supaya IP tidak diblokir"
                print("  " + stop)
                break
        hasil.append(rec)
        print(f"  {i:4}/{len(baris)} {rec['prefix']}… len {len(nilai)} {rec['verdict']:18} {rec['ms']:6} ms")
        time.sleep(a.jeda)

    with open(os.path.join(a.keluar, "hasil.jsonl"), "w") as f:
        for r in hasil:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    hitung = {}
    for r in hasil:
        hitung[r["verdict"]] = hitung.get(r["verdict"], 0) + 1
    hidup = [r for r in hasil if r["verdict"] == "VALID"]
    L = ["# Hasil Cek Massal API Key", "", f"waktu: {time.strftime('%d/%m/%Y %H:%M:%S')}",
         f"kandidat: {len(baris)} · diuji: {len(hasil)}", ""]
    if stop:
        L += [f"BERHENTI OTOMATIS: {stop}", ""]
    L += ["| verdict | jumlah |", "|---|---|"] + [f"| {k} | {v} |" for k, v in sorted(hitung.items(), key=lambda kv: -kv[1])]
    L += ["", f"KEY VALID: {len(hidup)}"]
    for r in hidup:
        L.append(f"  - {r['jenis']} {r['prefix']}… sha8 {r['sha8']} model: {', '.join(r['model']) or '-'}")
    L += ["", "| prefix | panjang | verdict | ms |", "|---|---|---|---|"] + [
        f"| {r['prefix']}… | {r['panjang']} | {r['verdict']} | {r['ms']} |" for r in hasil[:40]]
    open(os.path.join(a.keluar, "laporan.md"), "w").write("\n".join(L) + "\n")
    if a.simpan_valid and hidup:
        p = os.path.join(a.keluar, "kunci-valid.txt")
        with open(p, "w") as f:
            for r in hidup:
                f.write(f"{r['berkas']}\t{r['nama']}\t{r['jenis']}\tsha8={r['sha8']}\n")
        os.chmod(p, 0o600)
    print(f"\nringkasan: {hitung}")
    print(f"→ {os.path.join(a.keluar, 'laporan.md')} · hasil.jsonl")


if __name__ == "__main__":
    main()
