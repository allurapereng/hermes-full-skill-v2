---
name: grilling
description: "Use when stress-testing a plan by hard questions."
vendor: ok-skills
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [grilling, planning, design-tree, interview, decision]
triggers:
  - "grill me about this plan"
  - "stress-test my decision or idea"
  - "ask me hard questions before implementation"
dependencies: []
metadata:
  hermes:
    category: software-development
---

## When to Use

Grill the user relentlessly about a plan, decision, or idea until you reach a shared understanding. Map this as a **design tree**: every decision branches into the decisions that hang off it.

- Pengguna meminta "grill me", "pressure-test this plan", atau ingin menguji keputusan sebelum implementasi.
- Rencana/spec sudah ada dan perlu dityerang, bukan divalidasi: asumsi diam-diam, dependensi yang belum diputuskan, alternatif yang belum dibandingkan.

**Bukan untuk:** brainstorming ide dari nol (pakai `idea-refine`), review kode, atau langsung mengeksekusi rencana tanpa sesi tanya-jawab.

## Langkah kerja

1. Nyatakan pemahaman awal rencana dalam 1–2 kalimat dan petakan keputusan sebagai design tree.
2. Hitung **frontier**: semua keputusan yang prasyaratnya sudah pasti — pertanyaan yang bisa ditanyakan sekarang tanpa menebak jawaban yang belum ada.
3. Ajukan seluruh frontier dalam satu **ronde**: nomori tiap pertanyaan dan sertakan rekomendasi jawaban. Tunggu jawaban pengguna sebelum ronde berikutnya.
4. Format tiap pertanyaan:
   ```
   ❓ **Q1** - **<judul pertanyaan>**: <isi, boleh beberapa paragraf/pilihan>

   ➡️ <rekomendasi jawaban Anda>
   ```
   Rumuskan pertanyaan sehingga jawaban "ya" menerima rekomendasi.
5. Setelah pengguna menjawab, perbarui pohon: keputusan yang sudah pasti membuka frontier baru. Pertanyaan yang bergantung pada pertanyaan lain yang masih terbuka masuk ronde berikutnya, bukan ronde ini.
6. Cari **fakta** sendiri (filesystem, tools, dokumen) — siapa pun yang bisa dicari, jangan tanyakan ke pengguna. Hanya **keputusan** yang ditanyakan dan ditunggu.
7. Sesi selesai saat frontier kosong: semua cabang pohon dikunjungi, fakta sudah dicari, tidak ada asumsi yang diam-diam tersisa. Jangan bertindak sampai pengguna mengonfirmasi pemahaman bersama.

## Contoh

```
❓ **Q1** - **Target latensi**: apakah p95 < 300 ms untuk semua permintaan baca?

➡️ Ya — target p95 < 300 ms untuk baca; tulis < 800 ms untuk batch.

---

❓ **Q2** - **Sumber kebenaran**: apakah PostgreSQL tetap jadi satu-satunya sumber kebenaran saat migrasi?

➡️ Ya — pertahankan PostgreSQL; read replica hanya untuk laporan.
```

## Edge case

- Pengguna menjawab "terserah kamu": tetap catat asumsi yang dipilih sebagai keputusan eksplisit dan minta konfirmasi sebelum lanjut.
- Pertanyaan bisa memiliki banyak pilihan; sertakan konsekuensi singkat tiap pilihan.
- Jika satu jawaban membatalkan cabang lain, buang cabang itu dan hitung ulang frontier.
- Jangan menanyakan fakta yang bisa dibaca dari repo/berkas — cari dulu (boleh lewat sub-agent dengan konteks segar).

## Guardrail

- Jangan mengajukan pertanyaan yang prasyaratnya belum diputuskan; itu menebak jawaban.
- Jangan melanjutkan ke implementasi sebelum pengguna menyatakan pemahaman bersama.
- Jangan mengarang fakta lingkungan; verifikasi atau tandai belum diketahui.

## Kriteria selesai

- Frontier kosong dan pengguna mengonfirmasi pemahaman bersama.
- Semua keputusan penting beserta alasannya tercatat; tidak ada asumsi implisit.
- Tidak ada aksi implementasi yang dijalankan sebelum konfirmasi.

## Sumber

- https://github.com/mattpocock/skills/blob/main/skills/productivity/grilling/SKILL.md — protokol design tree, frontier, format ronde.
- https://ctx.ist/recipes/scrutinizing-a-plan — wawancara adversarial sebelum commit; kapan dipakai.
- https://github.com/NousResearch/hermes-agent/blob/main/optional-skills/software-development/grill-me/SKILL.md — varian `grill-me` di Hermes.
