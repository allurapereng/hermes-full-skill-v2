#!/usr/bin/env python3
"""yaml_check.py — validasi YAML frontmatter SELURUH SKILL.md (gerbang wajib sebelum/sesudah edit massal).

Kenapa ada: gerbang bentuk (skill_lint) memeriksa panjang deskripsi & bagian, BUKAN validitas YAML.
Skill dengan frontmatter rusak tetap "bersih" di linter tapi HILANG dari daftar skill yang tersedia.

Pakai:
  python3 yaml_check.py                 # ringkas: sehat / rusak + nama berkas rusak
  python3 yaml_check.py --perbaiki      # kolaps deskripsi berbaris-banyak jadi SATU BARIS BERKUTIP (validasi per berkas)
  python3 yaml_check.py --json hasil.json

Aturan perbaikan: bangun ULANG seluruh blok `description:` (baris pertama + semua baris lanjutan) menjadi satu nilai
berkutip, jangan memotong baris demi baris. Tulis hanya bila YAML hasilnya lolos parse.
"""
import argparse
import glob
import json
import os
import re
import sys

ROOT = os.path.expanduser("~/.hermes/skills")
BATAS = 60
SAMBUNG = {"and", "or", "of", "to", "the", "a", "an", "with", "for", "in", "on", "at", "by", "as",
           "from", "into", "during", "that", "which", "your", "it", "is", "are"}


def daftar():
    return sorted(glob.glob(os.path.join(ROOT, "**", "SKILL.md"), recursive=True))


def bagian(t):
    if not t.lstrip().startswith("---") or t.count("---") < 2:
        return None, t
    _, sisa = t.split("---", 1)
    fm, isi = sisa.split("---", 1)
    return fm, isi


def periksa(perbaiki=False):
    try:
        import yaml
    except Exception:
        print("  PyYAML tidak ada: pip install pyyaml (tanpa itu validasi tidak bisa dijalankan)")
        return 2
    sehat, rusak, diperbaiki = [], [], []
    for p in daftar():
        t = open(p, errors="ignore").read()
        fm, isi = bagian(t)
        if fm is None:
            rusak.append((p, "tanpa frontmatter"))
            continue
        try:
            yaml.safe_load(fm)
            sehat.append(p)
            continue
        except Exception as e:
            alasan = str(e).split("\n")[0][:60]
        if not perbaiki:
            rusak.append((p, alasan))
            continue
        baris, out, i, nilai = fm.splitlines(), [], 0, None
        while i < len(baris):
            b = baris[i]
            if re.match(r"^description:", b):
                buf = [b.split(":", 1)[1].strip()]
                j = i + 1
                while j < len(baris) and (baris[j].startswith((" ", "\t")) or not re.match(r"^[A-Za-z_][\w-]*:", baris[j])):
                    buf.append(baris[j].strip())
                    j += 1
                nilai = re.sub(r"\s+", " ", " ".join(x for x in buf if x)).strip().strip("\"'").replace('"', "'")
                if len(nilai) > 57:
                    for pem in (" \u2014 ", " \u2013 ", "; ", ": ", ", "):
                        if pem in nilai:
                            kepala = nilai.split(pem)[0].strip()
                            if 18 <= len(kepala) + 1 <= BATAS:
                                nilai = kepala
                                break
                    else:
                        nilai = nilai[:57].rsplit(" ", 1)[0]
                nilai = re.sub(r"\s*\([^)]*$", "", nilai).rstrip(" ,;:-(")
                if len(nilai) < 12:
                    nilai = "See the body of this skill for details"
                if not nilai.endswith("."):
                    nilai += "."
                out.append('description: "' + nilai + '"')
                i = j
                continue
            out.append(b)
            i += 1
        fm2 = "\n".join(out)
        try:
            yaml.safe_load(fm2)
        except Exception as e:
            rusak.append((p, "masih gagal: " + str(e).split("\n")[0][:40]))
            continue
        open(p, "w").write("---" + fm2 + "---" + isi)
        diperbaiki.append(p)
        sehat.append(p)
    print(f"  frontmatter SEHAT: {len(sehat)}/{len(sehat) + len(rusak)}")
    if diperbaiki:
        print(f"  diperbaiki (kolaps deskripsi -> satu baris berkutip): {len(diperbaiki)}")
    if rusak:
        print(f"  MASIH RUSAK: {len(rusak)}")
        for p, a in rusak[:15]:
            print(f"    {os.path.relpath(p, ROOT)} | {a}")
    return 0 if not rusak else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--perbaiki", action="store_true")
    ap.add_argument("--json")
    a = ap.parse_args()
    if a.json:
        import io
        buf = io.StringIO()
        lama = sys.stdout
        sys.stdout = buf
        kode = periksa(a.perbaiki)
        sys.stdout = lama
        open(a.json, "w").write(json.dumps({"keluaran": buf.getvalue()}, indent=1))
        print(buf.getvalue())
        raise SystemExit(kode)
    raise SystemExit(periksa(a.perbaiki))
