# Provenance — merge 20 skill → `hx-m-agentic-suite`

## Klaster

Dua lapis skill yang menutupi domain **sama**:

1. 10 impor `software-development/agentic-skills-*` (binary-diff, deep-research, docs-generator,
   ida-reverse, patch-diff-exploit, pwn-chain, shadcn, test-driven-development, webapp-testing,
   writing-skills).
2. 10 versi asal yang tetap hidup di jalur lain dan memenangkan pemilihan skill karena deskripsinya
   spesifik: `security/binary-diff`, `security/ida-reverse`, `security/pwn-chain`,
   `security/patch-diff-exploit`, `security/docs-generator`, `software-development/tdd`,
   `software-development/test-driven-development`, `design/shadcn`, `productivity/webapp-testing`,
   `research/deep-research`.

Keduanya digabung ke satu router; tanpa langkah kedua router kalah 0/12 pada uji tembak pertama.

## Sumber & lisensi

`vendor: impor` / `reverse-skill` / `skillforge`, semuanya `license: MIT`. Isi `references/asli.md`
adalah salinan verbatim upstream. Arsip: `skills-arsip/merge-agentic-20261220-000904/20261220-000904/`
dengan `manifest-20261220-000904.json` (20 entri `pulih`). Backup penuh:
`backup/skills-sebelum-merge-klaster-20261220-000904.tgz`.

Berkas pendukung berat tidak disalin (tetap di arsip, ditunjuk dari router): skrip PowerShell IDA,
`scripts/research.py`, `scripts/with_server.py`, `anthropic-best-practices.md`, NOTICE/LICENSE.
Saudara bersama `security/tool-index.md` dan `security/field-journal/` tetap di tempatnya.

## Tipe merge & peningkatan

- **M1** (duplikat): 10 pasang skill = satu domain dua salinan; digabung, bukan dipetakan buta.
- **M3** (melengkapi): diff → patch → PoC; TDD → uji UI; riset → laporan.
- Peningkatan: tabel gejala → berkas (10 deskripsi "agentic skills …" yang tumpang tindih diganti satu
  peta), bentuk bukti seragam (identitas + hash → keluaran mentah → kasus salah), jalur pwn dipecah
  per kelas dengan tabel versi glibc, hukum besi TDD dan larangan mock berlebih dipaku,
  `git apply` di luar repo (`Skipped`, exit 0) dicatat sebagai jebakan — tidak ada di sumber mana pun.
