---
name: code-digest
description: "Use when packing a repo into a token-counted digest."
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [research, codebase, context, repomix, gitingest, token-budget]
triggers: ["pack this repo for the model", "repo digest", "count tokens for this repo", "gitingest this repository"]
dependencies: [repomix, gitingest]
metadata:
  hermes:
    category: research
---

# Repo → digest untuk prompt AI

Dua alat, dua peran: **repomix** memaket repo lokal/remote menjadi satu berkas +
hitungan token + mode `--compress` (tree-sitter membuang badan fungsi, menyisakan
signature/struktur); **gitingest** mengambil repo dari URL dan menghasilkan ringkasan
struktur + isi berkas dengan estimasi token.

## When to use

- Perlu menyerahkan seluruh repo ke model untuk audit/review tanpa ratusan panggilan
  baca berkas.
- Menakar biaya konteks sebelum menyuntik repo (token dihitung lebih dulu).
- Membandingkan dua repo (pakai dua berkas digest terpisah, jangan dicampur).
- "gitingest repo ini" / "pack repo untuk prompt".

**Bukan untuk:** membaca satu berkas (`read_file`); mencari simbol/fungsi di satu
repo (pakai grep/`search_files`); knowledge graph visual (`gitnexus-explorer`);
repo yang berisi rahasia yang tidak boleh keluar dari mesin.

## Langkah kerja

1. **Ukur dulu tanpa kompresi** untuk melihat ukuran asli:
   `repomix /path/repo -o digest.xml`. Baca `Total Tokens`/`Total Files` di ringkasan.
2. **Kompres bila perlu**: `repomix --compress /path/repo -o digest-compress.xml`
   (mempertahankan signature/tipe/struktur kelas, membuang implementasi).
3. **Batasi cakupan** untuk repo besar: `--include "src/**,*.md"`,
   `--ignore "**/*.min.js,**/node_modules,.env*"`, atau `--token-count-tree 50`.
4. **Remote**: `repomix --remote https://github.com/user/repo --compress -o d.xml`
   atau `gitingest https://github.com/user/repo -o digest.txt`.
5. **Selalu tulis ke `/root/.hermes/cache/scratch`**, bukan ke dalam repo.
6. Laporkan path digest + total token dan sarankan `--include` lebih sempit bila
   melebihi budget.

## Contoh

```bash
cd /root/.hermes/cache/scratch
repomix --compress /path/repo -o digest.xml
repomix --remote https://github.com/user/repo --compress -o digest.xml
repomix --token-count-tree 50 /path/repo
repomix --include "src/**,*.md" /path/repo -o part.xml
gitingest https://github.com/user/repo -o digest.txt
gitingest <url> -i "*.py" -e "tests/*,docs/*" -o d.txt
gitingest <url> --branch dev -o d.txt
```

## Edge case

- **Digest memuat `.env`/kunci/fixture** → saring `--ignore ".env*"` sebelum ditempel ke
  chat; perlakukan digest seperti data sensitif.
- **Audit keamanan butuh logika penuh** → `--compress` memotong badan fungsi; jalankan
  tanpa kompresi atau `--include` sempit.
- **Repo privat** → `GITHUB_TOKEN` di env, bukan argv.
- **Repo >50 MB** → gitingest meng-clone ke temp dan lambat; pakai `-s`/subpath.
- **Token melebihi budget** → pecah per direktori dan beri label bagian.
- **Dua repo dibandingkan** → dua digest terpisah; jangan digabung.

## Guardrail

- JANGAN menempelkan digest berisi rahasia ke pesan/commit.
- JANGAN menulis digest di dalam repo (mengotori status git).
- JANGAN mengklaim isi fungsi dari digest terkompresi; signature ≠ implementasi.
- JANGAN memakai digest sebagai satu-satunya bukti audit keamanan.

## Kriteria selesai

- Berkas digest ada di scratch, ukuran token dilaporkan.
- Cakupan (include/ignore) disebut; tidak ada rahasia terbawa bila untuk dibagikan.
- Perintah dapat diulang dan menghasilkan ringkasan yang sama.

## Sumber

- https://repomix.com/guide/code-compress
- https://repomix.com/guide/command-line-options
- https://github.com/coderamp-labs/gitingest
- https://pypi.org/project/gitingest/
