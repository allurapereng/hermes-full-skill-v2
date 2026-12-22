---
name: article-writing
description: "Draft long-form articles with a real voice."
version: 1.1.0
author: hermes
license: MIT
vendor: impor-ecc
tags: [writing, articles, blog, editing, voice]
triggers:
  - menulis blog post, esai, launch post, tutorial, atau newsletter panjang
  - mengubah catatan, transkrip, atau riset menjadi artikel jadi
  - mencocokkan suara penulis/brand dari contoh atau merapikan struktur naskah
dependencies:
  - Naskah sumber (catatan/transkrip/riset) atau URL referensi
  - Contoh gaya penulisan bila ada; bila tidak, gunakan operator voice default
  - Skill hx-brand-voice untuk membuat VOICE PROFILE (opsional)
metadata:
  hermes:
    category: agent
    tags: [writing, articles, editing, voice]
    related_skills: [hx-brand-voice, humanizer]
---

# Article Writing — naskah panjang yang punya sudut pandang

Tulis seperti orang sungguhan yang punya poin, bukan LLM yang menghaluskan
semuanya menjadi pasta. Aturan inti: mulai dari hal konkret, jelaskan setelah
contoh, pakai bukti alih-alih kata sifat, jangan mengarang fakta.

> Sumber asli: `affaan-m/ECC` :: `.agents/skills/article-writing/SKILL.md`

## When to use

- Menulis blog post, esai, launch post, panduan, tutorial, atau edisi newsletter.
- Mengubah catatan, transkrip rapat, atau hasil riset menjadi artikel yang rapi.
- Mencocokkan suara founder/operator/brand yang sudah ada dari contoh tulisan.
- Merapikan struktur, tempo, dan bukti pada naskah panjang yang sudah ditulis.

**Bukan untuk:** copywriting iklan/pendek atau caption sosial (pakai skill konten terkait);
membuat VOICE PROFILE dari nol (pakai `hx-brand-voice`); mengarang studi kasus/testimoni;
menulis dokumentasi API teknis (pakai docs-writing).

## Alur kerja

1. **Klarifikasi audiens & tujuan**: siapa pembaca, apa yang harus mereka lakukan/percaya setelah membaca.
2. **Kumpulkan bahan**: catatan, transkrip, data, screenshot, kode. Tandai klaim yang belum punya sumber.
3. **Tentukan suara**: bila ada contoh, pakai `VOICE PROFILE` dari `hx-brand-voice`; jangan menjalankan analisis gaya kedua kalinya. Bila tidak ada, pakai operator voice: konkret, tanpa sentimen, berguna.
4. **Outline keras**: satu bagian satu pekerjaan; tiap bagian dibuka dengan bukti, artefak, konflik, atau contoh.
5. **Tulis**: mulai dari hal konkret → jelaskan setelahnya. Kalimat rapat kecuali suara sumber memang ekspansif.
6. **Potong**: buang transisi AI, penjelasan berlebihan, dan kalimat yang membanggakan diri sendiri. Perluas hanya bila kalimat berikutnya layak mendapat ruang.
7. **Quality gate** sebelum menyerahkan (lihat bagian Verifikasi).

## Aturan inti

1. Mulai dengan hal konkret: artefak, contoh, output, anekdot, angka, screenshot, atau kode.
2. Jelaskan setelah contoh, bukan sebelumnya.
3. Kalimat rapat kecuali suara sumber memang panjang.
4. Pakai bukti, bukan kata sifat.
5. Jangan pernah mengarang fakta, kredibilitas, pelanggan, atau kutipan.

## Pola terlarang (hapus & tulis ulang)

- "In today's rapidly evolving landscape"
- "game-changer", "cutting-edge", "revolutionary"
- "here's why this matters" sebagai jembatan berdiri sendiri
- arc kerentanan palsu (false vulnerability)
- pertanyaan penutup yang hanya untuk memancing interaksi
- padding biografi yang tidak memajukan argumen
- throat-clearing AI generik yang menunda inti

## Panduan struktur

- **Technical guide**: buka dengan apa yang didapat pembaca; kode/perintah/screenshot/output nyata di bagian utama; tutup dengan langkah yang bisa dilakukan, bukan rekap lunak.
- **Esai/opini**: mulai dari ketegangan, kontradiksi, atau observasi spesifik; satu benang argumen per bagian; opini harus menjawab bukti.
- **Newsletter**: layar pertama harus bekerja nyata; jangan buka dengan catatan harian; label bagian hanya bila memudahkan scan.

## Perintah nyata

```bash
# Cek panjang dan sinyal naskah
wc -w -l -c draft.md
wc -w draft.md | awk '{print "kata:", $1}'

# Cari pola terlarang (case-insensitive)
grep -inE "in today'?s rapidly evolving|game[- ]changer|cutting[- ]edge|revolutionary|here'?s why this matters" draft.md

# Cari klaim yang butuh sumber / placeholder yang belum diisi
grep -nE "\[[A-Z][^]]*\]|TODO|TBD|riset menunjukkan|studies show|banyak orang" draft.md

# Hitung paragraf & heading
grep -c '^$' draft.md; grep -c '^#' draft.md
```

```bash
# Bila VOICE PROFILE tersimpan sebagai file, tempelkan ke prompt/berkas kerja
ls voice-profile.md 2>/dev/null && sed -n '1,60p' voice-profile.md
```

## Jebakan

- **Mengarang bukti** — testimoni, angka pelanggan, nama studi kasus — tidak boleh; tandai sebagai placeholder untuk diisi pengguna.
- **Membuka dengan latar belakang** alih-alih hal konkret; pembaca berhenti di paragraf kedua.
- **Menjalankan analisis gaya dua kali** bila `VOICE PROFILE` sudah ada; itu duplikasi dan bisa menggeser suara.
- **Menyalin pola banned dari LLM** tanpa sadar; jalankan grep di atas dan perbaiki.
- **Kalimat "here's why this matters"** sebagai jembatan kosong — sambung langsung ke bukti.
- **Arc kerentanan palsu** ("Saya dulu salah, lalu...") tanpa fakta — klise dan merusak kepercayaan.
- **Pertanyaan penutup untuk engagement** — ganti dengan aksi/takeaway.
- **Over-explaining**: menjelaskan konsep yang sudah ditunjukkan oleh contoh/kode.
- **Biografi padding**: paragraf tentang penulis yang tidak menggerakkan argumen.
- **Format tidak cocok medium**: heading/panjang blok disesuaikan blog vs newsletter vs PDF.
- **Klaim sepihak tanpa sumber** untuk angka atau perubahan tren.

## Verifikasi

- Semua klaim faktual punya sumber yang diberikan; placeholder ditandai jelas.
- `grep` pola terlarang kosong (atau setiap hit sudah diperbaiki dengan sadar).
- Suara cocok dengan contoh atau `VOICE PROFILE` yang disetujui.
- Setiap bagian menambah informasi baru; tidak ada bagian yang hanya mengulang.
- Format sesuai medium; cek panjang kata dan jumlah heading di akhir.

## Sumber

- https://raw.githubusercontent.com/affaan-m/ECC/main/.agents/skills/article-writing/SKILL.md
- https://github.com/affaan-m/ECC
- https://hermes-agent.nousresearch.com/docs

## Referensi lokal

- `hx-brand-voice` — membuat `VOICE PROFILE` dari contoh tulisan
- `humanizer` — membuang sisa gaya AI dari naskah jadi
