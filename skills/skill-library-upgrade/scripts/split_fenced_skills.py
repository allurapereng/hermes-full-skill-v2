#!/usr/bin/env python3
"""Pecah dokumen yang ditempel operator menjadi berkas skill VERBATIM.

Kasus pakai: operator mengirim satu pesan/dokumen besar berisi beberapa skill berpagar
(```markdown ... ``` atau ````markdown ... ````), sering juga berisi patch SOUL dan
satu blok yang memuat DUA header `# SKILL:`.

Pakai:
    python3 split_fenced_skills.py <sumber.txt> <folder-keluar>

Perilaku:
  * hanya blok berpagar yang diambil (teks penjelas di luar pagar dibuang);
  * nama berkas dari baris pertama `# SKILL: <nama>` di dalam blok;
  * blok tanpa header SKILL tapi memuat 'SOUL PATCH' -> SOUL-PATCH.md;
  * blok berisi >1 header SKILL dipecah per header;
  * TIDAK mengubah isi selain strip whitespace di tepi (verbatim = syarat operator).
Tidak menulis ke ~/.hermes/skills — tulis ke folder proyek dulu, lalu tautkan.
"""
import os
import re
import sys

FENCE = re.compile(r"(`{3,4})markdown\n(.*?)\n\1", re.S)
HEAD = re.compile(r"^#\s*SKILL:\s*([\w\-]+)", re.M)


def split_multi(body):
    """Satu blok bisa memuat lebih dari satu '# SKILL:' -> potong per header."""
    heads = list(HEAD.finditer(body))
    if len(heads) <= 1:
        return [(HEAD.search(body).group(1) if heads else None, body)]
    out = []
    for i, h in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(body)
        out.append((h.group(1), body[h.start():end].rstrip()))
    return out


def main(src, dst):
    os.makedirs(dst, exist_ok=True)
    text = open(src, encoding="utf-8", errors="replace").read()
    blocks = FENCE.findall(text)
    if not blocks:
        print("  tidak ada blok berpagar ```markdown — periksa sumbernya")
        return 1
    print(f"  blok berpagar ditemukan: {len(blocks)}")
    made = []
    for _, body in blocks:
        body = body.strip()
        for name, chunk in split_multi(body):
            chunk = chunk.strip()
            if name:
                path = os.path.join(dst, f"{name}.md")
            elif "SOUL PATCH" in chunk.upper():
                path = os.path.join(dst, "SOUL-PATCH.md")
            else:
                continue
            with open(path, "w") as fh:
                fh.write(chunk + "\n")
            made.append((os.path.basename(path), len(chunk)))
    for n, sz in made:
        print(f"  {n:32s} {sz:6d} B")
    print(f"  total berkas: {len(made)} di {dst}")
    print("  cek: jumlah header '# SKILL:' di sumber harus == jumlah .md skill")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        raise SystemExit(2)
    raise SystemExit(main(sys.argv[1], sys.argv[2]))
