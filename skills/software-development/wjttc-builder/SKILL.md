---
name: wjttc-builder
description: "Use when building WJTTC championship test suites."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [wjttc, testing, tdd, quality, faf]
triggers: ["WJTTC tests", "WJTTC-TESTS.md", "wjttc init", "championship grade test suite", "project.faf test plan"]
dependencies: ["proyek dengan project.faf atau kontrak fitur", "test runner proyek (npm/pytest/go test)", "wjttc CLI bila memakai init"]
metadata:
  hermes:
    category: software-development
    related_skills: ["wjttc-builder", "e2e-testing", "superpowers-test-driven-development"]
---

# WJTTC builder

## When to use

- Pengguna meminta test suite bergaya WJTTC / championship-grade atau menyebut `WJTTC-TESTS.md`.
- Akan membangun fitur dan kriteria sukses harus ditulis lebih dulu sebagai tes yang gagal sebelum kode.
- Proyek memakai `project.faf` sebagai definisi konteks dan perlu menyelaraskan tes dengan kontrak itu.
- **Bukan untuk:** debugging produksi tanpa sasaran uji yang jelas, proyek tanpa requirement/kriteria terima yang bisa dirumuskan, atau sekadar menjalankan tes yang sudah ada tanpa menilai cakupan.

## Alur

1. `project.faf` → define WHAT we're building (context).
2. `WJTTC-TESTS.md` → define SUCCESS CRITERIA (tests first).
3. Code → build to pass the tests.
4. Test → Pass/Fail.
5. Repeat → until Championship grade.

Siklus: **Think → Cross-check → Confirm → Code → Test → [Repeat]**. STOP bila informasi kurang; jangan lanjut ke implementasi.

Langkah awal:
- Baca berkas kunci (`package.json`, entry point utama, rute API).
- Identifikasi jenis proyek (web app, CLI, API, library).
- Daftar semua antarmuka publik (API, fungsi, interaksi UI).
- Catat dependency eksternal (database, API, layanan).

Lalu rancang lapisan tes:
- Unit tests, integration tests, standard assertions, coverage requirements.
- MCP servers and tools, CLI commands and flags, API endpoints and payloads, engine internals, infrastructure configs.
- Tulis tes yang gagal (RED) → kode agar lulus (GREEN) → bersihkan (REFACTOR).

## Perintah nyata

```bash
# inisialisasi infrastruktur WJTTC bila belum ada
wjttc init
wjttc --help

# jalankan test runner proyek
npm test
# atau
pytest -q
# atau
go test ./...
```

Gerbang kelulusan (jangan loloskan bila salah satu gagal):
- [ ] Do the tests actually run?
- [ ] Do they fail when code is broken?
- [ ] Do they pass when code is correct?
- [ ] Are edge cases covered?

## Skor dan gelar

- 100% 🏆 Trophy — 52 tes lulus, tanpa skip, tanpa akal-akalan.
- 99% 🥇 Gold, 95% 🥈 Silver, 85% 🥉 Bronze, 70% 🟢 Green, 55% 🟡 Yellow.
- **Bukan** target palsu: jangan menaikkan persentase dengan tes lemah, skip, atau assertion kosong.

## Jebakan

- Requirement hilang → tanya; kriteria terima kabur → klarifikasi; edge case tak dikenal → definisikan dulu.
- Tes harus terbukti gagal saat kode dirusak; tes yang selalu hijau tidak membuktikan apa pun.
- Jangan memakai skip atau workaround untuk mengejar Trophy.
- Jangan menulis tes yang hanya mencerminkan implementasi; tes harus mengikat kontrak `project.faf` dan antarmuka publik.
- Jangan mengubah `WJTTC-TESTS.md` agar cocok dengan kode yang gagal; kode yang menyesuaikan kontrak.
- Pastikan tes deterministik dan tidak bergantung urutan/eksternal tanpa stub.

## Verifikasi

- Jalankan seluruh suite 2×; hasil identik.
- Uji mutasi/negatif: rusak satu perilaku, tes terkait harus merah; kembalikan, harus hijau.
- Cocokkan setiap butir `WJTTC-TESTS.md` dengan minimal satu tes yang bisa ditelusuri.
- Periksa tidak ada `test.skip`/`xfail` tersembunyi pada kriteria utama.

## Rujukan

- references/asli.md

## Sumber

- https://faf.one/wjttc — filosofi dan gelar WJTTC.
- https://faf.one/blog/wjttc-self-hosting — `wjttc init`, self-hosting, skor 100% Trophy (52 tes).
- https://npmjs.com/package/wjttc — paket CLI WJTTC.
- https://devtools.faf.one/wjttc-dashboard — contoh dashboard hasil tes.
