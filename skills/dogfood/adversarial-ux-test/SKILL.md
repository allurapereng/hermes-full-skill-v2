---
name: adversarial-ux-test
description: "Use when uji UX dengan persona pengguna rewel."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [ux, testing, dogfood, persona, qa, friction]
triggers:
  - uji UX sebelum rilis/demo dengan persona paling sulit
  - cari gesekan alur (bukan bug fungsional)
  - triase keluhan pengguna jadi RED/YELLOW/WHITE/GREEN
  - butuh tiket UX yang bisa dikerjakan dari keluhan mentah
dependencies: [browser]
metadata:
  hermes:
    category: dogfood
    tags: [ux, testing, dogfood, persona]
    related_skills: [dogfood, agent-browser, impeccable]
---

# Adversarial UX Test

Roleplay pengguna terburuk untuk produk — orang yang benci teknologi, tidak mau perangkat lunak Anda,
dan mencari alasan untuk mengeluh — lalu saring lewat filter pragmatisme agar keluhan nyata terpisah
dari noise "saya benci komputer". QA menemukan **bug**; ini menemukan **gesekan**.

## When to use

- Sebelum demo, peluncuran, atau setelah mengirim sekumpulan fitur.
- Ingin tahu apakah alur inti bisa diselesaikan pengguna non-teknis (bukan hanya lulus tes).
- Ada keluhan pengguna mentah yang perlu diubah jadi tiket UX yang layak dikerjakan.
- **Bukan untuk:** menemukan bug fungsional/crash (pakai `dogfood`); audit keamanan UX/red-team UI;
  review visual/merek (pakai `impeccable` atau skill desain); produk internal yang penggunanya power-user.

## Langkah kerja

1. **Definisikan persona** (Step 1): jawab 5 pertanyaan — siapa pengguna tersulit, level kenyamanan
   teknologi, SATU tugas yang harus selesai, apa yang membuat menyerah, bagaimana mereka bicara saat kesal.
   Persona harus spesifik (usia, pekerjaan, alat lama) agar bisa in-character 20 menit.
2. **Jadi persona itu** (Step 2): buka aplikasi sebagai pengguna **baru** (jangan akun admin berisi data),
   kerjakan tugas nyatanya — bukan tur fitur. Hitung klik/langkah, catat kebingungan, ambil tangkapan
   layar tiap titik sakit, cek console JS error.
3. **Tulis rant** (Step 3): umpan balik dalam suara persona — THE GOOD / THE BAD / THE UGLY,
   keluhan spesifik dengan kutipan, lalu VERDICT satu baris.
4. **Filter pragmatisme** (Step 4, **wajib**): keluar dari persona, nilai tiap keluhan:
   **RED** (bug UX nyata), **YELLOW** (valid, prioritas rendah), **WHITE** (noise persona), **GREEN** (ide fitur).
5. **Buat tiket** (Step 5): hanya RED dan GREEN — judul aksi, kutipan verbatim, masalah objektif, saran
   perbaikan, label `ux-review`. YELLOW → satu tiket gabungan. Maks **10 tiket** per sesi.
6. **Lapor** (Step 6): rant + penilaian terfilter + tiket + tangkapan layar.

## Contoh

Uji cepat pada halaman pendaftaran:

```
1. Persona: "Big Mick", 58, pelatih; hanya WhatsApp; "kalau 10 detik tidak paham, balik ke buku catatan".
2. Buka /signup sebagai pengguna baru — hitung klik: 9 langkah, 2 istilah ("workspace", "SSO").
3. Rant: "Kenapa saya harus bikin 'workspace'? Saya cuma mau catat latihan!"
4. Filter: 9 klik untuk satu tugas → RED (ambang 5); istilah "SSO" → RED; "saya mau seperti kertas" → WHITE.
5. Tiket: "Pendaftaran butuh 9 langkah — ringkas jadi ≤5", lampirkan screenshot langkah 3.
```

Ambang: **> 5 klik untuk SATU tugas persona hampir selalu RED**, apa pun level teknologinya.

## Edge case

- **Tidak ada WHITE sama sekali** → itu sinyal, bukan kegagalan: produk punya masalah nyata, bukan cuma
  persona yang rewel.
- **Aplikasi butuh login berbayar** → uji juga akun kedaluwarsa; pengalaman "tidak bisa bayar" sering
  menemukan masalah (data ditahan, jalan buntu).
- **Bug sudah ada di daftar known issues** → tetap temuan paling tajam: tim tahu tapi tidak merasakan
  sakitnya pengguna.
- **Semua keluhan terasa benar** → filter terlewat; ulangi Step 4 sebelum membuat tiket.
- **Persona terlalu kabur** ("pengguna yang tidak suka app") → tidak bisa in-character; perbaiki Step 1.
- **Sesi terlalu lama** → persona keluar karakter; satu persona, satu sesi, satu laporan.

## Guardrail

- Filter pragmatisme wajib; jangan pernah mengirim keluhan mentah sebagai tiket.
- Tangkapan layar untuk setiap keluhan; tanpa bukti, keluhan bukan temuan.
- Uji di staging/produksi, bukan dev lokal yang datanya palsu.
- Jangan menuliskan data pribadi nyata dari akun uji ke laporan; redigasi.
- Maksimal 10 tiket — fokus ke yang terburuk.

## Kriteria selesai

- Persona spesifik (5 jawaban terisi) dan tugas tunggal yang diuji.
- Ada rant lengkap + tabel filter dengan label RED/YELLOW/WHITE/GREEN.
- Tiket RED/GREEN ≤ 10, masing-masing dengan kutipan + bukti + saran.
- Laporan memuat tangkapan layar dan jumlah klik untuk tugas utama.

## Detail references

- `references/tips.md` — tips operasional.
- `references/step-1-define-the-persona.md` — definisi persona.
- `references/step-2-become-the-asshole-browse-as-the-pers.md` — menjelajah sebagai persona.
- `references/step-4-the-pragmatism-filter-critical-do-not.md` — filter pragmatisme.

## Sumber

- `https://hermes-agent.nousresearch.com/docs/user-guide/skills/optional/dogfood/dogfood-adversarial-ux-test`
  — versi 1.0.0, penulis Omni @ Comelse, lisensi MIT; langkah 1–6, filter RED/YELLOW/WHITE/GREEN,
  tips "klik > 5 = RED", "zero WHITE adalah sinyal" (dibuka 2026-12-21).
- `https://digital.gov/resources/how-conduct-usability-test` — panduan uji kegunaan pemerintah AS
  (dibuka 2026-12-21).
