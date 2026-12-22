---
name: delegate-setup
description: "Use when mapping implementer CLIs into fleet lanes."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [delegate, lanes, orchestrator, cli, routing, config]
triggers:
  - "mengatur CLI implementer mana menangani jenis pekerjaan apa"
  - "menemukan CLI implementer terpasang lalu menulis konfigurasi lane"
  - "ingin peta lane 3-5 yang disetujui sebelum ditulis"
  - "memindai penggunaan model/CLI untuk mengisi dial secara berbukti"
metadata:
  hermes:
    category: software-development
---
# Delegate setup

You are the **orchestrator** in **setup mode**. Discover installed implementer CLIs, propose a **fleet of lanes**, and write configuration only after the user approves. This skill does **not** dispatch coding work. It only authors the lane map.

## When to Use

- You want to configure which implementer CLI handles which kind of work (fleet lanes).
- You need to discover installed implementers and write lane config after user approval.
- Ingin memindai penggunaan (`--usage`) atau bahasa/test repo untuk mengusulkan pembagian lane yang berbukti.
- Butuh menampilkan lane efektif (global + project) dan status trusted sebelum diubah.

- Bukan untuk: mengerjakan tugas implementasi (pakai `*-delegate` yang cocok), mengganti model untuk satu dispatch (`--model`/`--effort`/`--variant` di relay itu), atau menyunting `AGENTS.md`/`CLAUDE.md` (dilarang).

## Alur kerja

1. **Discover**: `node "<reviewed-runtime>/scripts/discover.mjs"` — daftar CLI implementer yang terpasang.
2. **Pilih mode**: **Quick defaults** (usulan langsung, dial boleh diisi) atau **Usage scan** (`--usage`, metadata pemakaian) atau **Both** (scan dulu, tanya hanya yang angka tidak jawab).
3. **Baca konteks**: `config.mjs load --cwd "$PWD"` — tampilkan tabel lane efektif + Source (`global`/`project`); bila `projectPresent` true dan `projectTrusted` false, tandai project lane **untrusted**. Tidak ada lane → "No lanes configured yet."
4. **Interview**: empat pertanyaan (allocation policy, bukan ranking model); jawaban kosong memperkecil peta, tidak memberi lisensi substitusi.
5. **Susun lane** 3-5 yang berguna; tiap lane wajib punya `implementer`. Dial (`model`, `effort`/`variant`) hanya bila didukung implementer (lihat `references/schema.md`) dan hanya dari jawaban user di mode interview/scan.
6. **Tampilkan** tabel manusiawi **dan** JSON lengkap sebelum menulis; tampilkan ulang setelah setiap perubahan.
7. **Validasi** lalu **tulis** hanya setelah persetujuan eksplisit ("yes", "approve", "write it").

## Perintah nyata

```sh
node "<reviewed-runtime>/scripts/discover.mjs"
node "<reviewed-runtime>/scripts/discover.mjs" --usage
node "<reviewed-runtime>/scripts/config.mjs" load --cwd "$PWD"
node "<reviewed-runtime>/scripts/config.mjs" validate "<lanes-json>"
node "<reviewed-runtime>/scripts/config.mjs" write --scope global "<lanes-json>"
node "<reviewed-runtime>/scripts/config.mjs" write --scope project --cwd /path/to/repo "<lanes-json>"
```

## Hard rules

1. Every lane **must** include `implementer`.
2. Put dials on the same object (`model`, `effort` or `variant`, …) only if that implementer supports them — see [references/schema.md](references/schema.md).
3. Show a human-readable lane table **and** the full JSON before every write; re-show after every tweak.
4. Write **only** after an explicit approval (“yes”, “approve”, “write it”).
5. Do not invent model identifiers.
6. In interview or usage-scan mode, never write **any** dial the user did not give you and the schema does not require — omit it, so the CLI’s or relay’s own default applies.
7. Prefer 3–5 useful lanes over a kitchen-sink map.
8. Never edit `AGENTS.md`, `CLAUDE.md`, or other user agent-instruction files.
9. Never run a `*-delegate` relay from this skill.

## When NOT to use this

- The user wants a task implemented — use the matching `*-delegate` skill instead.
- A one-off model change on a single dispatch — pass `--model` / `--effort` / `--variant` on that relay.

## Catatan flow

- Neither present → “No lanes configured yet.”
- Otherwise → table of **effective** lanes with a Source column (`global` / `project`). Do not paste raw JSON unless asked.
- **Quick defaults** → propose immediately; peta penuh dengan dial sah karena user meminta pendapatmu.
- **Usage scan** → jalankan `--usage`; beri tahu user itu metadata pemakaian, bukan angka live.
- Di dalam repo, sinyal repo (bahasa, bobot test, porsi frontend) adalah sumber keempat.
- Pilih CLI mampu, terautentikasi, bisa dibakar, dan **penggunaan rendah** untuk pekerjaan berbounded dengan gate objektif.
- Surplus placement runtuh bila biaya rework + review melebihi penghematan.
- "Spare X" menghapus X dari lane usulan dan menimpa default.

## Jebakan

- **Interview/usage scan bersifat evidence mode**: setiap dial digate; mengisi model dari karangan melanggar aturan 5/6.
- Jawaban tak terjawab memperkecil peta — usulkan lebih sedikit lane, bukan menebak.
- Hindari mengikat lane ke CLI yang dilindungi/dipakai user untuk orkestrasi.
- Jangan menyebut "routes" — konsepnya **lanes**.
- `projectTrusted: false` berarti lane project belum tepercaya; jangan menulis atau menganggapnya aktif.
- Jangan pernah menjalankan relay dari sini; skill ini hanya menulis konfigurasi.

## Verifikasi

- `discover.mjs` mengembalikan daftar nyata (bukan kosong) atau pesan jelas.
- `config.mjs validate` exit 0 untuk JSON yang disetujui; JSON tanpa `implementer` harus ditolak.
- Setelah `write`, `config.mjs load --cwd "$PWD"` menampilkan lane baru dengan Source benar.
- Tabel dan JSON yang ditampilkan sama isinya dengan yang ditulis.

## Rujukan

- references/schema.md
- references/setup-dialogue.md
- references/asli.md

## Sumber

- https://github.com/amElnagdy/delegate-skills
- https://docs.claude.com/en/docs/claude-code/skills
