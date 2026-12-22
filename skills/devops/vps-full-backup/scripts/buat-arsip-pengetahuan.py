#!/usr/bin/env python3
"""Arsip "semua yang kita bangun": daftar akar eksplisit + pangkas sampah + daftar-buang.

Bukan `zip -r /root` (runtime ikut, arsip puluhan GB). Yang masuk hanya akar yang disebut,
folder kelas sampah dipangkas, berkas > MAX_MB dilewat TAPI dicatat ke JSON yang ikut diarsipkan.

Contoh:
  python3 buat-arsip-pengetahuan.py --out /root/OK.zip \
      --root /root/.hermes/skills --root /root/bugbounty --root /root/ILMU \
      --root /root/.hermes/SOUL.md --max-mb 10
"""
import argparse, json, os, time, zipfile

SKIP_DIRS = {"node_modules", "__pycache__", ".venv", "venv", "cache", ".git", "target", "dist",
             "build", ".next", ".cache", "site-packages", ".mypy_cache", ".pytest_cache",
             "coverage", "__snapshots__"}
SKIP_SUFFIX = (".session", ".session-journal")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--root", action="append", required=True)
    p.add_argument("--max-mb", type=float, default=10.0)
    p.add_argument("--prefix", default="root")
    a = p.parse_args()
    limit = int(a.max_mb * 1024 * 1024)

    t0, n, junk, big = time.time(), 0, 0, []
    zf = zipfile.ZipFile(a.out, "w", zipfile.ZIP_DEFLATED, compresslevel=6)

    def add(path, arc):
        nonlocal n, junk
        try:
            if os.path.islink(path):
                return
            if os.path.isdir(path):
                if os.path.basename(path) in SKIP_DIRS:
                    junk += 1
                    return
                for e in sorted(os.listdir(path)):
                    add(os.path.join(path, e), arc + "/" + e)
                return
            sz = os.path.getsize(path)
            if sz > limit:
                big.append((sz, path))
                return
            if path.endswith(SKIP_SUFFIX):
                return
            zf.write(path, arc)
            n += 1
        except OSError:
            pass

    for r in a.root:
        r = os.path.abspath(r)
        if not os.path.exists(r):
            print(f"  ! tidak ada, dilewat: {r}")
            continue
        if os.path.isdir(r):
            add(r, a.prefix + r)
        elif os.path.getsize(r) <= limit:
            zf.write(r, a.prefix + r)
            n += 1

    man = a.out + "-dibuang.json"
    with open(man, "w") as fh:
        json.dump(sorted(big, reverse=True), fh, indent=1)
    zf.write(man, "dibuang.json")
    zf.close()

    print(json.dumps({"file": a.out, "files": n, "dir_dibuang": junk,
                      "berkas_besar_dibuang": len(big),
                      "ukuran_mb": round(os.path.getsize(a.out) / 1048576, 1),
                      "detik": round(time.time() - t0, 1)}))
    print("verifikasi WAJIB: unzip -t <zip> | tail -2  +  unzip -l <zip> | grep -c <path-kunci>")
    print("lalu: unzip -l <zip> | grep -iE '\\.env|config\\.yaml|\\.session|id_rsa|\\.key|wallet'  # rahasia yang menyelinap")


if __name__ == "__main__":
    main()
