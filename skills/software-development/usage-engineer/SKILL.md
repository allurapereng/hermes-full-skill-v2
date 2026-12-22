---
name: usage-engineer
description: "Cut agent token spend with measured usage audits."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [tokens, usage, audit, codex, opencode, context, cost]
triggers:
  - pengguna bertanya ke mana pemakaian token Codex/OpenCode pergi atau kenapa kena rate limit
  - keluaran build/test/log akan mencetak lebih dari ~100 baris
  - perintah yang sama gagal dua kali dengan masukan identik
  - AGENTS.md/CLAUDE.md mencurigakan paragraf duplikat atau map proyek perlu dicek
dependencies:
  - python >= 3.9
  - scripts/ue.py (stdlib; tanpa dependensi eksternal)
  - data lokal Codex/OpenCode hanya untuk subcommand audit
metadata:
  hermes:
    category: software-development
    tags: [tokens, usage, audit, codex, opencode, context]
    related_skills: [token-hemat, claude-monitor, agent-context-budget]
---

# Usage engineer — mengukur dan menekan biaya token agen

Alat lokal `scripts/ue.py` (versi 0.3.x) untuk audit pemakaian Codex/OpenCode,
meringkas log alat yang panjang, memeriksa peta proyek, dan memetakan
instruksi duplikat. Semua perintah berjalan lokal; hanya `audit` yang membaca
metadata Codex/OpenCode.

## When to use

- Build, test run, atau log akan mencetak lebih dari sekitar 100 baris dan tidak ingin memenuhi konteks.
- Perintah yang sama gagal dua kali dengan input sama — waktunya ganti pendekatan, bukan mengulang.
- Melanjutkan sesi lama/handoff dan perlu memeriksa peta proyek sebelum memercayainya.
- `AGENTS.md`, `CLAUDE.md`, atau file instruksi lain mungkin memuat paragraf berulang.
- Pengguna bertanya ke mana pemakaian Codex/OpenCode pergi, kenapa kena rate limit, atau cara membuat agen lebih murah.

**Bukan untuk:** kompresi konteks umum di luar alat ini (pakai `token-hemat`);
memantau pemakaian Claude Code real-time (pakai `claude-monitor`); mengubah
kebijakan biaya penyedia model.

## Langkah kerja

1. Cek lingkungan (read-only): `python3 scripts/ue.py doctor`. Catat versi, ketersediaan Codex/OpenCode, dan state dir.
2. Untuk pertanyaan biaya: `audit` dulu (baseline read-only), jangan langsung menyarankan perubahan.
3. Untuk keluaran besar: alihkan ke file, lalu `summarize-log --file build.log`; simpan path log lengkap.
4. Untuk peta proyek: `map check --project . --map <map.json>`; peta yang tidak cocok harus diregenerasi, bukan dipercaya.
5. Untuk instruksi: `instructions` — inventaris, pemetaan duplikat, verifikasi aturan.
6. Ukur sebelum memberi saran: `bench`/`compare` bersifat opt-in dan tidak memanggil model otomatis; `apply-profile` membuat backup dan registry, `rollback` mengembalikannya.
7. Verifikasi keluaran alat (exit code, berkas, isi) sebelum melaporkan angka.

## Contoh

```bash
# Lingkungan
python3 <skill-dir>/scripts/ue.py doctor

# Baseline pemakaian Codex/OpenCode (read-only)
python3 <skill-dir>/scripts/ue.py audit

# Log 3.000 baris -> ringkasan; log penuh tetap di disk
pytest -q > build.log 2>&1
python3 <skill-dir>/scripts/ue.py summarize-log --file build.log

# Peta proyek tidak valid setelah perubahan
python3 <skill-dir>/scripts/ue.py map check --project . --map map.json

# Instruksi duplikat
python3 <skill-dir>/scripts/ue.py instructions

# Selftest alat
python3 <skill-dir>/scripts/ue.py selftest
```

Subcommand yang tersedia: `audit`, `summarize-log`, `prepare-context`, `map`,
`instructions`, `compare`, `apply-profile`, `rollback`, `bench`, `doctor`,
`selftest`. Status disimpan di `~/.usage-engineer` (ubah lewat `UE_STATE_DIR`
atau `--out`).

## Edge case

- **Codex/OpenCode tidak ada** (`doctor` melaporkan UNKNOWN/FileNotFoundError): `audit` tidak bisa memberi angka; katakan itu, jangan mengarang.
- **`prepare-context` tidak dijamin hemat**: pada A/B pertama proyek, konteks siap-pakai memakai sekitar 30% lebih banyak token untuk tugas kecil.
- **Log sangat besar**: `summarize-log` mempertahankan salinan penuh di disk; selalu sertakan path-nya.
- **Peta proyek basi**: `map check` sengaja menginvalidasi saat file berubah; regenerasi daripada memaksa lolos.
- **`apply-profile`**: hanya opt-in, menulis backup + registry; `rollback` menolak bila ada edit setelahnya.
- **Angka token**: perkiraan untuk keluaran alat besar, bukan angka tagihan.

## Guardrail

- Jangan menurunkan syarat test/verifikasi demi menghemat token.
- Jangan menjanjikan penghematan dari `prepare-context` tanpa pengukuran.
- Jangan menyebut pemeriksaan "lulus" bila tidak dijalankan di sesi ini.
- Jangan menulis kredensial atau isi log sensitif ke ringkasan.

## Kriteria selesai

- Perintah dijalankan, exit code diperiksa, dan keluaran nyata dikutip.
- Path log penuh/berkas hasil tersedia bagi pengguna.
- Rekomendasi didahului baseline (`audit`/`bench`) dan menyebut ketidakpastian angkanya.

## Sumber

- https://github.com/noamshorts22-prog/usage-engineer
- https://github.com/ccusage/ccusage
- https://pydantic.dev/docs/ai/harness/tool-output-limits/
