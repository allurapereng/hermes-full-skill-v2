---
name: break-ai-fix-loops
description: 'Use when a fix loop repeats without new evidence.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [debugging, fix-loop, verification, fingerprint, regression, rollback]
triggers: [patch-and-retry loop, fix loop stuck, bukti baru tidak ada, klaim perbaikan palsu]
dependencies: [python3]
metadata:
  hermes:
    category: software-development
    tags: [debugging, fix-loop, verification, fingerprint, regression, rollback]
    related_skills: [systematic-debugging, diagnosing-bugs, agent-acceptance-gate]
---

# Break ai fix loops

## When to use

- Use when an AI coding agent cycles through similar patches without changing the observed failure.
- Use when a focused test passes but the installed, deployed, UI, API, persistence, or other real execution path still fails.
- Use when a repair claim needs a verifier that can reject a known-bad state and a rollback that has actually restored the baseline on a disposable copy.
- Sidik jari kegagalan (command + input + exit + excerpt) berulang walau patch berubah.

Bukan untuk: tugas di luar cakupan skill ini; pakai skill domain yang lebih tepat.
Bukan untuk: edit sekali-jadi yang kriteria terimanya langsung menguji perilaku (`code-polish`), atau investigasi bug tanpa riwayat patch berulang (`systematic-debugging`).

## Alur kerja

1. **Catat kontrak perbaikan** sebelum menyentuh kode: cacat persisnya, perilaku yang membuktikan salah, revisi/konfigurasi/input, perintah baseline + hasil literal, cek terkuat, perintah rollback.
2. **Hitung sidik jari** setiap percobaan; berhenti kalau sidik jari sama dengan percobaan sebelumnya.
3. **Ambil satu observasi baru** di batas eksekusi nyata (tracing, log, inspeksi, probe minimal) — bukan patch kedua yang mirip.
4. **Hipotesis pengganti** harus memprediksi observasi berbeda dan menyerang mekanisme kausal lain.
5. **Lanjut hanya bila bukti baru bisa membedakan** hipotesis; kalau tidak, `BLOCKED`.
6. **Kontrol negatif** pada salinan sekali-pakai: masukkan cacat asli / input known-bad, jalankan perintah verifikasi yang sama, wajib `exit != 0` dari assertion yang dimaksud.
7. **Uji rollback** pada salinan sekali-pakai lain: jalankan perintah rollback, cek path & hash kembali ke baseline.
8. **Rekap** dengan `PASS` / `INCONCLUSIVE` / `BLOCKED` dan bukti literal.

### Daftar yang wajib diisi (kontrak)

- cacat persis dan perilaku yang membantahnya;
- revisi, konfigurasi, input, dan jalur eksekusi yang diuji;
- perintah baseline, hasil literal, dan exit code;
- cek terkuat yang mengamati perilaku yang diklaim langsung;
- perintah rollback dan keadaan yang harus dipulihkan.

### Kapan menyatakan macet

- sidik jari gejala berulang;
- patch berubah tetapi keadaan yang menentukan tidak berubah;
- tes terfokus lolos sementara jalur nyata tetap gagal;
- retry tidak menghasilkan bukti pembeda baru.

### Tiga verdict

- `PASS`: verifikasi utama lulus **dan** kontrol known-bad gagal **dan** rollback memulihkan baseline.
- `INCONCLUSIVE`: ada bukti berguna, tetapi gerbang penentu hilang, false-green, atau ambigu.
- `BLOCKED`: anggaran tiga percobaan habis, sidik jari berulang tanpa pembeda, atau kondisi eksternal menghalangi observasi.

## Perintah kunci

```json
{
  "schema_version": 1,
  "command": "the exact verification command",
  "input_digest": "digest or stable identifier of the tested input",
  "exit_code": 1,
  "failure_class": "stable-machine-readable-class",
  "stable_excerpt": "the smallest decisive output with volatile values removed",
  "real_path_state": "the directly observed state, or NOT_OBSERVED"
}
```

```bash
# SHA-256 kanonik dari satu record (exit 0 = valid, 2 = record rusak)
python3 scripts/fingerprint.py evidence/attempt-1.json
# bandingkan dengan percobaan sebelumnya: hash sama = sidik jari berulang, berhenti
python3 scripts/fingerprint.py evidence/attempt-2.json

# uji regresi skrip itu sendiri
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest scripts/test_fingerprint.py -v

# kontrol negatif pada salinan sekali-pakai (JANGAN di working tree utama)
git worktree add -b tmp/neg ../neg-copy HEAD
cd ../neg-copy && git apply ../bad.patch && pytest -q tests/test_regression.py; echo "exit=$?"
```

```bash
# uji rollback pada salinan lain, lalu cocokkan hash
git worktree add ../rollback-copy HEAD
cd ../rollback-copy && ./scripts/rollback.sh
git diff --stat HEAD..HEAD   # harus kosong
sha256sum $(git ls-files src) > /tmp/after.sha
diff /tmp/baseline.sha /tmp/after.sha && echo "baseline restored"
```

## Aturan kerja

- Do not use for a one-shot, already-understood edit whose acceptance check directly exercises the complete claimed behavior.
- Keep negative controls and rollback trials on disposable copies. Never inject a known defect into the primary working tree or a live environment.
- Anggaran **tiga percobaan** per hipotesis; lewat dari itu tanpa bukti pembeda = `BLOCKED`, bukan "coba satu patch lagi".
- Jangan menyebut "sudah diperbaiki" hanya karena tes terfokus hijau; verifikasi harus mengamati jalur nyata.

## Batas yang harus disebut

- This workflow cannot prove a repair when the defect is not reproducible, the real execution path is inaccessible, or the primary verifier cannot observe the acceptance claim.
- A three-attempt budget exposes stagnation; it does not identify the correct architecture or replace domain expertise.
- A known-bad control demonstrates that one verifier catches one defect class. It does not prove complete test coverage.
- Rollback verification covers the recorded paths and baseline behavior only; external systems need their own provider-side readback.

## Jebakan

- **Menghitung "percobaan" dari jumlah patch** — yang dihitung adalah sidik jari yang berbeda. Tiga patch dengan fingerprint sama = satu percobaan, sudah macet.
- **`stable_excerpt` masih memuat timestamp/PID** — sidik jari jadi berubah tiap run dan menyembunyikan pengulangan. Buang nilai volatil dulu.
- **Kontrol negatif di working tree utama** — risiko mencemari kode yang sedang dipakai. Selalu worktree/salinan terpisah.
- **Rollback dianggap benar karena skrip exit 0** — harus ada bukti path & hash sama dengan baseline.
- **Tes fokus dipakai sebagai verifikasi utama** — kalau jalur nyatanya beda (UI, deploy, DB), tes itu false-green.
- **`real_path_state: NOT_OBSERVED` diabaikan** — itu tanda bukti belum cukup; jangan naikkan verdict.
- **Menghapus jejak percobaan** — kegagalan yang sama nanti terulang tanpa pelajaran; simpan `evidence/attempt-N.json`.

## Rujukan

- references/asli.md
- references/evidence-ledger.md
- scripts/fingerprint.py
- scripts/test_fingerprint.py

## Verifikasi

- `python3 scripts/fingerprint.py evidence/attempt-1.json` exit 0 dan mencetak fingerprint nyata.
- Dua record identik (urutan key beda, newline beda) → fingerprint sama; record dengan excerpt beda → fingerprint beda.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest scripts/test_fingerprint.py -v` lulus.
- Kontrol negatif memberi `exit != 0`; rollback mengembalikan hash baseline.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://www.debuggingbook.org/ — kerangka debugging sistematis: observasi, hipotesis, dan pengukuran, bukan trial-and-error.
- https://en.wikipedia.org/wiki/Delta_debugging — teknik mempersempit input/kondisi penyebab kegagalan secara terukur.
- https://en.wikipedia.org/wiki/Regression_testing — dasar kontrol negatif dan kenapa perbaikan harus dibuktikan dengan tes yang bisa gagal.
