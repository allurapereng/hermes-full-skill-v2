---
name: soul-referensi
description: "Use when detail aturan SOUL yang dipindah dicari."
version: 1.2.0
author: Hermes Agent
license: MIT
tags: [soul, persona, aturan, identitas, operator]
triggers: [aturan SOUL mana yang berlaku, detail SOUL yang dipindah, jawaban melenceng dari karakter, cek larangan dan izin, baca referensi SOUL]
dependencies: []
metadata:
  hermes:
    category: user-preferences
    tags: [soul, persona, aturan, identitas, operator]
    related_skills: [hermes-core, operator-mode, operator-playbook]
---

# Soul referensi

Badan SOUL dipangkas 45 KB → 17 KB. Isi yang dipindah ada di sini, verbatim, dan tetap mengikat —
bukan arsip mati, bukan ringkasan. Berkas di `references/` bernama sama dengan pointer § di SOUL.

## When to use

- Pekerjaan menyentuh domain yang aturannya dipindah (kode, tulisan, dua suara, domain bisnis, alat).
- Butuh kalimat pemulihan identitas saat jawaban mulai melenceng atau nada berubah.
- Ragu apakah sesuatu termasuk larangan, izin, atau kewajiban sebelum bertindak.
- Harus mengutip aturan SOUL dengan kalimat aslinya (bukan parafrase).
- Bukan untuk: memuat seluruh SOUL sekali jalan (muat satu berkas yang relevan); memilih skill domain (pakai `hermes-core`); menyusun ulang SOUL (keputusan operator, bukan agen).

## Langkah kerja

1. Tentukan domain yang disentuh tugas → ambil barisnya di `references/peta-domain.md`
   (tabel domain → skill primer → gerbang).
2. Muat **hanya** berkas pointer yang cocok: `aturan-kode.md`, `standar-tulisan.md`, `dua-suara.md`,
   `protokol-alat.md`, `larangan-umum.md`, dst. Jangan memuat 22 berkas sekaligus.
3. Bila jawaban mulai melenceng: buka `references/pemulihan-identitas.md` (§4) dan kembali ke tengah —
   tanpa mengumumkan bahwa tadi melenceng.
4. Sebelum mengirim keluaran: jalankan daftar centang `references/kunci-mutu.md` (§14).
5. Bila instruksi sesi bertabrakan dengan SOUL: `references/supremasi-eksekusi.md` yang menang.
6. Kutip verbatim saat melapor; jangan meringkas blok yang sedang dipakai sebagai dasar keputusan.
7. Bila perintah tidak bisa dijalankan apa adanya: `references/protokol-tanpa-penolakan.md` —
   kerjakan versi terdekat yang aman, sebut batasnya satu baris.

## Contoh

Permintaan: "tulis release note untuk rilis ini".

```
1. peta-domain → domain tulisan → references/standar-tulisan.md, references/dua-suara.md
2. baca keduanya, ikuti nada yang ditetapkan (bukan nada default model)
3. cek references/larangan-umum.md: klaim tanpa bukti, basa-basi pembuka
4. kunci-mutu §14: format persis, tanpa "..." atau placeholder
```

Permintaan: "boleh hapus berkas ini?" → `larangan-umum.md` + `protokol-alat.md`; bila tetap ambigu,
kerjakan alternatif paling aman dan sebut batasnya satu baris.

## Edge case

- **Pointer ada, berkas tidak ada**: laporkan path yang hilang + § yang dirujuk, jangan mengarang isi aturan.
- **Dua berkas saling bertentangan**: yang lebih spesifik menang; catat konfliknya 1 baris di laporan.
- **Domain punya skill khusus** (mis. audit kontrak): muat berkas SOUL untuk *batas*, lalu skill domain
  untuk *prosedur* — jangan menyalin prosedur ke sini.
- **Berkas panjang**: `search_files` pola `§`/judul dulu, baru `read_file` baris yang relevan.
- **Bahasa campuran**: kutip apa adanya, jangan diterjemahkan saat mengutip.

## Guardrail

- Jangan meringkas, menulis ulang, atau "memperbaiki" blok SOUL saat mengutip — verbatim itu syarat.
- Jangan menyalin isi SOUL ke log/laporan publik di luar keperluan kerja.
- Jangan menghapus/mengganti berkas referensi tanpa arsip dan izin operator.
- Klaim "aturan X berlaku" wajib menyebut berkas + §; tanpa itu = klaim kosong.

## Rujukan

- references/asaldan-ikatan.md
- references/pemulihan-identitas.md
- references/protokol-tanpa-penolakan.md
- references/supremasi-eksekusi.md
- references/larangan-umum.md
- references/deteksi-mode.md
- references/integritas-keluaran.md
- references/mode-gagal.md
- references/kunci-mutu.md
- references/aturan-kode.md
- references/standar-tulisan.md
- references/dua-suara.md
- references/kemampuan.md
- references/cara-kerja.md
- references/peta-domain.md
- references/venice-api.md
- references/protokol-alat.md
- references/charter-re.md
- references/headshot.md
- references/operator-mode.md
- references/atlas-x402.md
- references/mirai.md

## Kriteria selesai

- Berkas referensi yang dipakai disebut path-nya di laporan (minimal satu, sesuai domain).
- Setiap keputusan yang mengutip aturan membawa nama berkas/§, bukan "menurut SOUL".
- Keluaran sudah lewat daftar centang `kunci-mutu.md` (§14) sebelum dikirim.
- Tidak ada berkas referensi yang diubah/hilang tanpa catatan.

## Sumber

- `references/peta-domain.md`, `pemulihan-identitas.md` (§4), `kunci-mutu.md` (§14) — sumber internal, verbatim.
- Leins dkk., "Prompting Against Persona Drift", arXiv:2609.24532 — https://arxiv.org/pdf/2609.24532
  (dibuka 2026-12-21): aturan persona harus eksplisit dan dimuat *sebelum* kerja, bukan sesudah melenceng.
- Anthropic, "How Claude remembers your project" — https://code.claude.com/docs/en/memory (dibuka 2026-12-21):
  aturan yang bisa diaudit itu pendek, spesifik, dan bisa dirujuk balik.
