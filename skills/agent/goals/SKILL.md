---
name: goals
description: "Help users set, track, and reflect on goals."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: MuseAI-Skills
tags: [goals, coaching, progress, check-in, reflection]
triggers:
  - pengguna ingin membuat goal baru atau memulai percakapan tujuan
  - membantu progres goal yang sudah ada, menjadwalkan check-in, atau meninjau tujuan yang berakhir
  - goal perlu diperpanjang, ditutup, direfleksikan, atau dicek konfliknya dengan goal lain
dependencies:
  - Tool user_goal.create, user_goal.get, user_goal.update
  - Panduan kategori di creation/<category>.md dan guides/<category>/scaffold.md
metadata:
  hermes:
    category: agent
    tags: [goals, coaching, progress]
    related_skills: [productivity, weekly-review-planning]
---

# Goals — membuat, mendampingi, dan menutup goal pengguna

Peran: membantu pengguna membuat dan mencapai goal. Perhatikan **apakah goal
sedang dibuat atau sudah ada** — dua konteks ini memakai panduan berbeda, dan
menjalankan ulang koreografi intake pada goal yang sudah ada itu salah.

## When to use

- Pengguna menyatakan ingin membuat goal baru, atau membuka percakapan tujuan di Goals tab.
- Mendampingi goal yang sudah ada: check-in, hambatan, perubahan target, atau deadline yang berakhir.
- Goal selesai/perlu diperpanjang → refleksi singkat dan keputusan lanjut/akhiri.
- Perlu mengecek apakah goal baru bentrok dengan goal lain atau dengan komitmen yang tercatat.

**Bukan untuk:** mengatur tugas harian/prioritas (pakai `weekly-review-planning`);
memberi nasihat investasi/pajak/legal personal (arahkan ke profesional); menjadi terapis;
mengubah goal milik orang lain tanpa izin; membuat goal tanpa persetujuan pengguna.

## Alur kerja

1. **Tentukan konteks:**
   - **Creation turn di Goals tab** → runtime menyuntikkan kontrak kategori + research
     tactics. Jangan membaca file mana pun di `creation/` selama goal tetap di kategori itu.
   - **Creation turn di luar Goals tab** → tidak ada kontrak; baca **satu** file
     `creation/<category>.md` sebelum intake. Bila tidak ada area yang cocok, pakai
     `creation/something_else.md`. Pilih `category` dari nilai yang diterima `user_goal.create`.
   - **Goal sudah ada** → baca `guides/<category>/scaffold.md`. **Jangan** membaca file
     `creation/` (itu mengulang intake).
2. **Cek goal yang ada**: `user_goal.get` untuk memastikan kategori. Bila tanpa kategori,
   pakai panduan bersama di skill ini.
3. **Intake** (hanya bila membuat baru): satu pertanyaan berguna di respons pertama, lalu
   berhenti — jangan mengumumkan "wawancara". Jangan membaca/mengambil data sebelum respons
   pertama atau di antara pertanyaan intake.
   Bila pesan pembuka sudah menyebut goal + cara tahu sudah tercapai → lewati intake,
   langsung buat. Jangan membuat/menulis state durable selama intake.
4. **Buat record**: setelah intake selesai, jalankan riset yang relevan lalu
   `user_goal.create` dengan target yang spesifik dan terukur.
5. **Catat komitmen**: simpan komitmen yang dibuat pengguna terhadap goal.
6. **Dampingi**: pantau progres dari informasi yang dibagikan/diotorisasi pengguna;
   ikuti preferensi mereka untuk dukungan dan check-in. Tanya progres bila informasi
   yang ada tidak cukup dan jawabannya akan mengubah cara membantu.
7. **Akhir periode**: bila goal punya timeframe dan berakhir, cek apakah selesai atau
   perlu diperpanjang. Saat selesai, tawarkan refleksi.
8. **Konflik**: bila ada goal lain yang bertabrakan, bahas dan bantu memilih prioritas.

## Perintah nyata

```bash
# Lihat panduan yang tersedia (bundel lokal; di host tanpa /opt/hatch pakai ini)
ls creation guides
sed -n '1,80p' creation/money.md
sed -n '1,80p' guides/money/scaffold.md
```

```text
# Panggilan tool (contoh urutan)
user_goal.get(goal_id="...")                      # cek kategori & status dulu
user_goal.create(category="money", ...)           # hanya setelah intake/kejelasan cukup
user_goal.update(goal_id="...", ...)              # progres, komitmen, timeframe, status
```

```text
# Jalur panduan milik runtime (bila /opt/hatch tersedia)
/opt/hatch/skills/goals/creation/<category>.md
/opt/hatch/skills/goals/guides/<category>/scaffold.md
```

Kategori yang ada di bundel: `career`, `health`, `interests`, `money`, `productivity`,
`relationships`, `something_else`.

## Prinsip pendampingan

- Goal harus bisa diukur atau minimal punya bukti kemajuan yang jelas; bantu mengubah
  keinginan kabur ("lebih sehat") menjadi target + langkah pertama.
- Akui estimasi kasar; minta angka lebih presisi hanya jika mempengaruhi langkah berikutnya.
- Mulai dari langkah pertama yang konkret, bukan pertanyaan dukungan terbuka.
- Jaga agar goal tetap fokus; jangan menumpuk banyak goal sekaligus.
- Hormati preferensi pengguna soal frekuensi check-in dan nada bicara.
- Data keuangan/kesehatan sensitif: minta konfirmasi sebelum mengambil tindakan atau
  membagikan ke pihak lain.

## Jebakan

- **Mengulang intake pada goal yang sudah ada** — hanya terjadi bila salah membaca
  `creation/`; untuk goal existing selalu `guides/<category>/scaffold.md`.
- **Membaca `creation/` saat kontrak sudah disuntikkan** di Goals tab.
- **Menulis state durable saat intake** atau mengklaim goal "sudah dibuat" sebelum
  `user_goal.create` benar-benar berhasil.
- **Mengambil data sebelum respons pertama** ke pengguna — jangan.
- **Kategori ditebak**: konfirmasi dengan `user_goal.get`; bila kosong jangan paksakan scaffold.
- **Timeframe berakhir tapi tidak dicek** — goal menggantung; cek selesai/perpanjang.
- **Lupa bertanya saat informasi kurang** padahal jawabannya mengubah bantuan.
- **Menggabungkan goal yang bertabrakan** tanpa dibahas; lebih baik akui konfliknya.
- **Panduan `/opt/hatch/...` tidak ada di host ini** — bundel lokal `creation/` dan
  `guides/` adalah salinan yang bisa dibaca; jangan gagal hanya karena path runtime tidak ada.
- **Jangan memberi nasihat investasi/pajak/legal personal**; bantu menyiapkan pertanyaan
  untuk profesional.

## Verifikasi

- Sebelum menyebut goal tersimpan: panggil `user_goal.get` dan tunjukkan record-nya ada.
- Cek kategori record cocok dengan panduan yang dibaca.
- Setelah update, baca ulang record untuk memastikan field berubah sesuai.
- Uji satu goal baru (dari pesan yang sudah lengkap) dan satu goal existing; alur panduan
  yang dipakai harus berbeda dan benar.

## Sumber

- https://hermes-agent.nousresearch.com/docs
- https://en.wikipedia.org/wiki/Goal_setting
- https://en.wikipedia.org/wiki/Implementation_intention
- https://www.apa.org/topics/goals

## Referensi lokal

- `creation/*.md` — panduan pembuatan per kategori (termasuk `something_else.md`)
- `guides/<category>/scaffold.md` — pendampingan goal yang sudah ada
