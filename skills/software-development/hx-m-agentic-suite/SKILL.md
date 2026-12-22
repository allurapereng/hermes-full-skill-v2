---
name: hx-m-agentic-suite
description: "Use when routing binary, pwn, docs, UI, or TDD work."
vendor: skillforge
version: 1.1.0
author: kurasi-hermes
license: MIT
tags:
  - binary-diff
  - pwn
  - tdd
  - research
triggers:
  - bedah dua versi biner atau turunkan patch jadi PoC
  - susun rantai exploit stack/heap/kernel
  - riset bersitasi, laporan, UI shadcn, atau uji Playwright/TDD
dependencies:
  - checksec
  - pwntools
  - IDA + idapro server
  - git
metadata:
  hermes:
    category: software-development
  hermes_meta:
    kind: router
supersedes: [agentic-skills-binary-diff, agentic-skills-deep-research, agentic-skills-docs-generator, agentic-skills-ida-reverse, agentic-skills-patch-diff-exploit, agentic-skills-pwn-chain, agentic-skills-shadcn, agentic-skills-test-driven-development, agentic-skills-webapp-testing, agentic-skills-writing-skills, binary-diff, ida-reverse, pwn-chain, patch-diff-exploit, docs-generator, tdd, test-driven-development, shadcn, webapp-testing, deep-research]
---

# Suite kerja teknis: biner, pwn, riset, laporan, UI, uji

Satu pintu untuk sepuluh skill teknis yang dulu terpisah. Semua jalur berbagi bentuk yang sama:
tetapkan target + versi → ambil bukti mentah → simpulkan → verifikasi ulang dengan kasus salah.

## When to use

- Membedah dua versi biner, memindahkan simbol, atau menurunkan patch menjadi exploit (1-day).
- Memahami biner di IDA (MCP/HTTP): survey, xref, penamaan, sesi.
- Menyusun rantai exploit: stack, heap, atau kernel.
- Riset mendalam bersitasi (pasar, pesaing, pustaka, due diligence).
- Menulis laporan hasil reverse/pentest/CTF dengan rantai bukti.
- Membangun UI shadcn/ui: tambah komponen, styling, komposisi, migrasi preset.
- Kerja berbasis tes: TDD merah-hijau-rapikan, dan uji webapp dengan Playwright.
- Menulis atau memperbaiki skill untuk agen.

Bukan untuk: memilih/menjalankan agen CLI lain (`hx-m-delegate-cli`), alur track Conductor
(`hx-m-conductor-alur`), atau satu perintah tunggal yang cukup di terminal.

## Peta jalur

| Gejala | Berkas |
|---|---|
| Dua build, simbol harus pindah | `references/diff-biner.md` |
| Ada patch/CVE, butuh PoC | `references/patch-exploit.md` |
| Overflow stack | `references/pwn-stack.md` |
| Bug heap/glibc | `references/pwn-heap.md` |
| Bug driver/ioctl, target root | `references/pwn-kernel.md` |
| Analisis statis di IDA | `references/ida.md` |
| Laporan bersitasi otonom | `references/riset.md` |
| Laporan hasil kerja | `references/laporan.md` |
| Komponen/tema shadcn | `references/shadcn.md` |
| Tes dulu, atau uji UI | `references/uji-kode.md` |
| Menyusun skill | `references/tulis-skill.md` |

## Prasyarat

- Tetapkan dulu: berkas/versi target, arsitektur, dan batas izin (lokal vs remote, boleh kirim data
  ke layanan pihak ketiga atau tidak).
- Alat sesuai jalur: `checksec`/pwntools, IDA + server `idapro`, `gcc`, `git`, Python 3.9+.
  Cek keberadaan alat sebelum menulis langkah yang memakainya (`command -v`).
- Biner/patch disimpan di direktori kerja, bukan menimpa sampel asli; catat sha256 tiap berkas.

## Alur kerja

1. Petakan gejala ke satu baris tabel; buka berkas referensinya, jangan meracik prosedur dari ingatan.
2. Kumpulkan bukti mentah lebih dulu: `checksec`, `file`, `readelf -h`, `git diff --stat`, log galat.
3. Kerjakan jalurnya sampai ada keluaran yang bisa diperiksa mesin, lalu simpan ke berkas bukti.
4. Jalankan kasus **salah** yang disengaja (offset digeser, versi lain, field kosong) — hasil harus beda.
5. Baru simpulkan; bila menyentuh repo, tunjukkan diff sebelum menerapkan.
6. Untuk laporan: susun Evidence → Finding → Path, lalu jalankan ulang satu perintah dari laporan
   untuk memastikan pembaca bisa mereproduksi.

## Perintah kunci

```bash
file target && checksec --file=target
readelf -h target | head -20
sha256sum target patch.diff
git apply --check patch.diff
```

## Jebakan

- **Versi alat/ABI menentukan hasil**: glibc, libc, IDA, dan Node berbeda perilaku. Catat versi di bukti;
  tanpa itu hasil tak bisa diulang.
- **LLM bukan pengukur**: pada diff, LLM hanya mencocokkan; offset dan penerapan dihitung program.
- **Lokal lulus ≠ remote lulus** (pwn) dan **render lokal ≠ render target** (UI).
- **`--overwrite`/`git checkout` menimpa kerja**: lihat diff dulu.
- **`git apply` di luar repo git** mencetak `Skipped …` dengan exit 0 — bukan berarti tambal jalan.
  Jalankan di work tree, dan `--check` yang sah harus mengeluarkan `Checking patch …` tanpa galat.
- **Jangan menaruh kredensial di repo**; ambil dari secret manager, tulis nama variabelnya saja.
- **Crash/render sekali bukan bukti**: ulangi 2×, bedakan bug dari salah bentuk uji.

## Verifikasi

- Tiap jalur: perintah kunci dijalankan dan keluarannya dikutip (exit code, baris log, hash, screenshot).
- Kasus salah menghasilkan status berbeda dari kasus sah.
- Pwn: rentan runtuh berulang, versi tambal tidak. UI: `--dry-run`/`--diff` bersih sebelum terapkan.
- Laporan: satu perintah reproduksi dijalankan ulang dari nol dan hasilnya sama.

## Guardrail

- Jangan menjalankan `--overwrite` atau `git checkout` tanpa melihat diff.
- Jangan mengirim data target ke layanan pihak ketiga bila batas izin bilang lokal.
- Jangan menimpa sampel asli; salin ke direktori kerja dan catat sha256.
- Jangan menaruh kredensial di repo; pakai secret manager dan sebut nama variabelnya.
- Jangan menyimpulkan dari satu crash/render; ulangi 2× sebelum klaim.

## Kriteria selesai

- [ ] Jalur dipetakan ke satu berkas referensi, bukan dari ingatan.
- [ ] Bukti mentah tersimpan (exit code, log, hash, screenshot).
- [ ] Kasus salah diuji dan memberi status berbeda.
- [ ] Diff ditunjukkan sebelum menyentuh repo.
- [ ] Perintah reproduksi dari laporan dijalankan ulang dari nol.

## Sumber

- `https://docs.pwntools.com/en/stable/` — API pwntools untuk pwn/ROP dan proses lokal.
- `https://ui.shadcn.com/docs` — komponen, preset, dan instalasi shadcn/ui.
- `https://playwright.dev/docs/intro` — uji webapp dan kontrak Playwright.
- `https://hex-rays.com/ida-pro/` — IDA Pro dan server `idapro` untuk analisis statis.

## Rujukan

- `references/` — sebelas berkas jalur di tabel atas; isinya perintah ber-flag dan kriteria bukti.
- `parity.csv` — peta kapabilitas 10 sumber ke bagian/berkas router ini.
- `provenance.md` — sumber, arsip, manifest pemulihan.
- `verification.md` + `bukti-perintah.txt` — hasil gerbang dan keluaran perintah nyata.
