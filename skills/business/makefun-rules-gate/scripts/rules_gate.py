#!/usr/bin/env python3
"""rules_gate.py — ubah RULES.txt bounty make.fun menjadi tabel gerbang + cek lokal.

Membaca aturan, memisahkan tiga lapis (gerbang biner / rubrik / mekanik), lalu
memeriksa repo yang mau dikirim: beacon freshness di root commit, entrypoint,
kebersihan git, panjang sha, dan ukuran bundle bila diberikan.

Contoh:
    python3 rules_gate.py --rules RULES.txt --repo .
    python3 rules_gate.py --rules RULES.txt --repo /root/makefun/repo-tr --bundle /tmp/tr.tar.gz
    python3 rules_gate.py --rules RULES.txt --repo . --json
    python3 rules_gate.py --self-test

Kode keluar: 0 = semua gerbang lokal lulus, 1 = ada gerbang gagal, 2 = argumen salah.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys

BINER = re.compile(
    r"\b(must|required|disqualif\w*|reject\w*|will be ignored|not eligible|"
    r"at most|no more than|maximum of|entries close|deadline)\b", re.I)
RUBRIK = re.compile(r"\b(judged|scored|reviewed|evaluated|criteria|rubric|ranked)\b", re.I)
MEKANIK = re.compile(r"\b(entry fee|fee of|\$\d|per day|per UTC day|in all|blind|quota|slots?)\b", re.I)

ENTRYPOINTS = ("main.py", "main.ts", "main.js", "main.mjs", "run.sh", "solve.js", "solve.py", "server.js")


def lapis(teks: str) -> dict:
    out = {"biner": [], "rubrik": [], "mekanik": []}
    for baris in teks.splitlines():
        b = baris.strip()
        if len(b) < 8 or b.startswith("#"):
            continue
        if BINER.search(b):
            out["biner"].append(b)
        if RUBRIK.search(b):
            out["rubrik"].append(b)
        if MEKANIK.search(b):
            out["mekanik"].append(b)
    return out


def run(cmd: list[str], cwd: str) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=30)
        return p.returncode, (p.stdout + p.stderr).strip()
    except Exception as e:  # noqa: BLE001
        return 1, f"{type(e).__name__}: {e}"


def cek_repo(repo: str, bundle: str = "") -> list[dict]:
    hasil = []
    if not os.path.isdir(repo):
        return [{"gerbang": "repo ada", "lulus": False, "detail": repo}]

    rc, sha = run(["git", "rev-parse", "HEAD"], repo)
    hasil.append({"gerbang": "git HEAD ada", "lulus": rc == 0 and len(sha) == 40,
                  "detail": sha or "bukan repo git"})

    rc, root = run(["git", "rev-list", "--max-parents=0", "HEAD"], repo)
    if rc == 0 and root:
        rc2, files = run(["git", "ls-tree", "-r", "--name-only", root.split()[0]], repo)
        punya = ".makefun/freshness.json" in files
        hasil.append({"gerbang": "beacon freshness di root commit", "lulus": punya,
                      "detail": ".makefun/freshness.json" if punya
                      else f"root commit memuat: {', '.join(files.splitlines()[:4]) or '-'}"})

    ep = [f for f in ENTRYPOINTS if os.path.isfile(os.path.join(repo, f))]
    hasil.append({"gerbang": "entrypoint ada", "lulus": bool(ep), "detail": ", ".join(ep) or "tidak ada"})

    rc, status = run(["git", "status", "--porcelain"], repo)
    hasil.append({"gerbang": "worktree bersih", "lulus": rc == 0 and status == "",
                  "detail": "bersih" if not status else f"{len(status.splitlines())} berkas belum di-commit"})

    if bundle:
        if os.path.isfile(bundle):
            mb = os.path.getsize(bundle) / 1024 / 1024
            # tidak ada batas ukuran resmi; 33 MB pernah lolos. Peringatan saja di atas 35 MB.
            hasil.append({"gerbang": "bundle ada (ukuran bukan gerbang)", "lulus": True,
                          "detail": f"{mb:.2f} MB" + (" — kecilkan bila unggah gagal" if mb > 35 else "")})
        else:
            hasil.append({"gerbang": "bundle ada", "lulus": False, "detail": bundle})
    return hasil


def main() -> int:
    ap = argparse.ArgumentParser(description="RULES make.fun -> tabel gerbang + cek lokal")
    ap.add_argument("--rules", help="berkas RULES.txt")
    ap.add_argument("--repo", default=".", help="repo entri (default: .)")
    ap.add_argument("--bundle", default="", help="tar transkrip (opsional)")
    ap.add_argument("--json", action="store_true", help="keluarkan JSON")
    ap.add_argument("--self-test", action="store_true", help="uji parser dengan aturan contoh")
    args = ap.parse_args()

    if args.self_test:
        contoh = ("Entries must run without network access.\n"
                  "Entries will be disqualified if the transcript is edited.\n"
                  "Judged on whether the radar works, then the model.\n"
                  "At most 10 entries per UTC day and 20 in all.\n"
                  "An entry fee of $0.10 applies.\n")
        l = lapis(contoh)
        ok = len(l["biner"]) == 3 and len(l["rubrik"]) >= 1 and len(l["mekanik"]) >= 2
        print(json.dumps(l, indent=1, ensure_ascii=False))
        print("SELF-TEST:", "LULUS" if ok else "GAGAL")
        return 0 if ok else 1

    if not args.rules:
        ap.print_help()
        return 2
    teks = open(args.rules, encoding="utf-8", errors="replace").read()
    l = lapis(teks)
    cek = cek_repo(args.repo, args.bundle)
    gagal = [c for c in cek if not c["lulus"]]

    if args.json:
        print(json.dumps({"rules": args.rules, "lapis": {k: len(v) for k, v in l.items()},
                          "gerbang": cek, "gagal": len(gagal)}, indent=1, ensure_ascii=False))
        return 0 if not gagal else 1

    print(f"RULES: {args.rules} · {len(teks)} byte")
    print(f"  gerbang biner : {len(l['biner'])}")
    print(f"  rubrik        : {len(l['rubrik'])}")
    print(f"  mekanik       : {len(l['mekanik'])}")
    print("\n-- gerbang biner (harus lulus semua) --")
    for b in l["biner"][:20]:
        print(f"  [ ] {b[:150]}")
    print("\n-- rubrik (urut; kriteria pertama menentukan) --")
    for b in l["rubrik"][:10]:
        print(f"  - {b[:150]}")
    print("\n-- mekanik (biaya & kuota) --")
    for b in l["mekanik"][:10]:
        print(f"  - {b[:150]}")
    print("\n-- cek lokal repo --")
    for c in cek:
        print(f"  [{'v' if c['lulus'] else 'x'}] {c['gerbang']}: {c['detail']}")
    print(f"\nHASIL: {'LULUS' if not gagal else f'{len(gagal)} GAGAL — jangan submit'}")
    return 0 if not gagal else 1


if __name__ == "__main__":
    sys.exit(main())
