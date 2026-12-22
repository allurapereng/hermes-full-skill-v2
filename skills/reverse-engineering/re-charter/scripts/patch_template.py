#!/usr/bin/env python3
"""Template patcher sesuai kontrak: hash-gate, dry-run bawaan, verify, restore, idempoten.

Pakai:
  cp patch_template.py patch_<nama>.py          # lalu sunting TARGET_HASH + PATCHES
  python3 patch_<nama>.py --target file.bin     # dry-run (bawaan aman)
  python3 patch_<nama>.py --target file.bin --apply
  python3 patch_<nama>.py --target file.bin --verify
  python3 patch_<nama>.py --target file.bin --restore

PATCHES: list dict {"offset": int, "orig": "hex tanpa spasi", "new": "hex tanpa spasi", "catatan": "..."}
Aturan: tiap byte asli di-assert dulu; berkas dicadang ke <target>.bak sebelum ditulis;
menjalankan --apply pada berkas yang sudah ter-patch = no-op (bukan patch ganda).
"""
import argparse, hashlib, os, shutil, sys

TARGET_HASH = ""   # SHA-256 build yang sah; kosong = terima apa pun tapi peringatkan
PATCHES: list = []  # isi sesuai contoh di docstring


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def baca(path):
    with open(path, "rb") as f:
        return bytearray(f.read())


def cek_hash(path, force):
    if not TARGET_HASH:
        print("[!] TARGET_HASH kosong — hash-gate mati")
        return True
    ada = sha256(path)
    if ada == TARGET_HASH:
        print(f"[+] hash cocok {ada[:16]}…")
        return True
    print(f"[x] hash BEDA\n    ada  : {ada}\n    harus: {TARGET_HASH}")
    if force:
        print("[!] --force: lanjut walau beda")
        return True
    return False


def status(path):
    data = baca(path)
    hasil = []
    for p in PATCHES:
        off, orig, new = p["offset"], bytes.fromhex(p["orig"]), bytes.fromhex(p["new"])
        potong = bytes(data[off:off + len(orig)])
        hasil.append((p, potong == orig, potong == new))
    return hasil


def cmd_dry(path):
    for p, sudah_asli, sudah_patch in status(path):
        tanda = "SUDAH" if sudah_patch else ("OK   " if sudah_asli else "BEDA ")
        print(f"  {tanda} 0x{p['offset']:08x} {p['orig']} -> {p['new']}  # {p.get('catatan','')}")
    beda = [p for p, a, b in status(path) if not a and not b]
    print(f"\n{len(PATCHES)} patch, {len(beda)} tidak cocok. Dry-run selesai (tidak menulis).")
    return 0 if not beda else 1


def cmd_apply(path, force):
    st = status(path)
    if PATCHES and all(b for _, _, b in st):
        print("[=] semua patch sudah terpasang — no-op (idempoten)")
        return 0
    if not cek_hash(path, force):
        return 2
    if not PATCHES:
        print("[x] PATCHES kosong")
        return 1
    beda = [p for p, a, b in st if not a and not b]
    if beda:
        for p in beda:
            print(f"  [x] 0x{p['offset']:08x} byte asli tidak cocok: {p['orig']}")
        print("[!] ada patch yang tidak cocok — tidak menulis apa pun")
        return 1

    cadangan = path + ".bak"
    if not os.path.exists(cadangan):
        shutil.copy2(path, cadangan)
        print(f"[+] cadangan: {cadangan}")
    data = baca(path)
    for p, sudah_asli, _ in st:
        if sudah_asli:
            new = bytes.fromhex(p["new"])
            assert bytes(data[p["offset"]:p["offset"] + len(new)]) == bytes.fromhex(p["orig"])
            data[p["offset"]:p["offset"] + len(new)] = new
    with open(path, "wb") as f:
        f.write(data)
    print(f"[+] {len([1 for _, a, _ in st if a])} patch ditulis · sha baru {sha256(path)[:16]}…")
    return 0


def cmd_verify(path):
    st = status(path)
    if all(b for _, _, b in st):
        print("[+] VERIFY LULUS: semua patch terpasang")
        return 0
    for p, a, b in st:
        print(f"  [x] 0x{p['offset']:08x} {'belum' if a else 'tak dikenal'}")
    print("[x] VERIFY GAGAL")
    return 1


def cmd_restore(path):
    cadangan = path + ".bak"
    if not os.path.exists(cadangan):
        print("[x] tidak ada berkas cadangan .bak")
        return 2
    shutil.copy2(cadangan, path)
    ok = (not TARGET_HASH) or sha256(path) == TARGET_HASH
    print(f"[+] dipulihkan · sha {sha256(path)[:16]}… · {'cocok target' if ok else 'BEDA dari target'}")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", required=True)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--restore", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    if not os.path.isfile(a.target):
        print("[x] target tidak ada:", a.target); return 2
    if a.restore:
        return cmd_restore(a.target)
    if a.verify:
        return cmd_verify(a.target)
    if a.apply:
        return cmd_apply(a.target, a.force)
    return cmd_dry(a.target)


if __name__ == "__main__":
    sys.exit(main())
