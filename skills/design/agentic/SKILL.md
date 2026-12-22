---
name: agentic
description: 'Use when designing a conversational AI first interface.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, agentic, conversational-ui, ux, guardrails]
triggers: ["conversational AI UI", "agentic UX", "desain asisten AI", "chat-first interface"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Agentic — antarmuka yang mengobrol, tapi tetap bisa dipegang

Material desainnya bukan layout: giliran bicara, kata, waktu, dan pemulihan. Kontrol minimal
boleh, tetapi kejelasan status, batas kemampuan, dan cara keluar dari alur tetap wajib.

## When to use

- Merancang asisten/agen chat-first: onboarding, input, hasil, koreksi, eskalasi.
- Menambah panel agen ke produk yang sudah ada (tombol aksi + log + persetujuan).
- Brief menyebut "AI-first", "conversational", "agentic", "copilot".

Bukan untuk: membangun backend/model skill (pakai `hermes-agent` atau skill agen terkait);
halaman editorial (`editorial`); sekadar menempel kotak chat di kanan bawah tanpa alur.

## Aturan inti

1. **Transparansi**: pengguna harus tahu kapan berhadapan dengan AI dan apa yang bisa dilakukan
   (PatternFly). Tulis satu baris batas kemampuan di layar awal, bukan di FAQ.
2. **Konsisten**: istilah, urutan langkah, dan warna aksi harus sama di semua jalur (Rasa rule 1).
3. **Umpan balik untuk tiap aksi**: status (`menunggu`, `mengerjakan`, `selesai`, `gagal`) harus
   terlihat; progres nyata, bukan animasi palsu (Rasa rule 3).
4. **Setiap alur punya penutup**: selesai dengan ringkasan/hasil yang bisa dilihat; gagal dengan
   alasan + langkah berikut (Rasa rule 4).
5. **Kendali pengguna**: bisa berhenti, membatalkan, mengedit, dan membatalkan aksi terakhir
   (undo). Aksi destruktif/berbayar butuh konfirmasi eksplisit dengan nama objek dan biaya.
6. **Pemulihan dirancang**: pertanyaan ambigu → minta klarifikasi atau tawarkan 2-3 tafsir;
   salah paham → "maksud saya ..." tanpa mengulang seluruh percakapan.
7. **Minimalkan memori**: tampilkan ringkasan keputusan yang sudah disepakati di atas input.
8. **Aksesibilitas**: input berlabel, hasil diumumkan (`aria-live`), fokus pindah ke hasil,
   target 44px, pengguna bisa mengetik tanpa drag. Dukung keyboard penuh.
9. **Umpan balik & keluhan**: tawarkan edit/regenerate; riwayat perubahan tidak dikunci.

## Langkah kerja

1. Petakan 5 momen: buka, ajukan tugas, klarifikasi, jalankan, tutup. Untuk tiap momen tulis
   apa yang dilihat pengguna, apa yang bisa ia lakukan, dan apa yang sistem lakukan.
2. Pilih pola input: kotak teks bebas + saran (chip) untuk tugas umum; form bertahap untuk
   data wajib; keduanya jangan tampil sekaligus.
3. Rancang state mesin: `idle → drafting → running → done | error | cancelled`. Setiap state
   punya teks status, kontrol, dan jalur keluar.
4. Tetapkan guardrail keamanan: batas topik, larangan mengeksekusi tanpa konfirmasi, penanganan
   data pribadi ("mengapa saya perlu ini"), handoff ke manusia.
5. Tulis mikro-salta: status, error, konfirmasi, kosong. Hindari kata "tentu", "maaf" berulang.
6. Uji: prompt ambigu, jawaban salah, koneksi putus, pengguna mengganti topik, permintaan
   berbahaya. Pastikan setiap kasus punya balasan yang dirancang, bukan error mentah.
7. Uji aksesibilitas: screen reader menumumkan hasil; fokus tidak hilang saat streaming.

## Contoh

```text
[State: idle]   "Mau saya bantu apa? Contoh: 'rapikan ringkasan mingguan'."
[State: running] "Mengambil 12 file… (3/12)   [Batalkan]"
[State: done]   "Selesai. 12 file dirangkum, 2 dilewati (tanpa izin akses). [Lihat] [Ulangi] [Koreksi]"
[State: confirm] "Akan mengirim email ke 48 pelanggan. Biaya: 0. Lanjut? [Kirim] [Batal]"
[State: error]  "Gagal di langkah 2: koneksi ke drive terputus. [Coba lagi] [Pilih file lain]"
```

## Edge cases

- **Permintaan ambigu**: jangan menebak lalu menjalankan; tawarkan 2 tafsir + "yang lain".
- **Streaming teks**: selesaikan dalam urutan yang bisa dibatalkan; jangan menjalankan tool
  setelah pengguna menekan Stop.
- **Pengguna marah / berulang**: akui, ringkas masalahnya, tawarkan jalur manusia.
- **Topik di luar cakupan**: tolak singkat + sebut yang bisa dilakukan.
- **Data pribadi**: minta hanya yang perlu, jelaskan alasannya sebelum menerima (PatternFly).
- **Jawaban sumber**: tampilkan tautan/sumber agar klaim bisa dicek; jangan mengarang.

## Guardrail

- Jangan menampilkan progres atau kutipan yang dikarang; hanya status nyata.
- Jangan mengeksekusi aksi berdampak (kirim, hapus, bayar) tanpa konfirmasi eksplisit.
- Jangan menyembunyikan bahwa jawaban berasal dari AI atau dari tool yang gagal.
- Jangan mengunci pengguna dalam alur; selalu ada "batal", "kembali", atau "hubungi manusia".
- Jangan menaruh instruksi sistem/rahasia di teks yang terlihat pengguna.

## Kriteria selesai

- [ ] Lima momen (buka, tugas, klarifikasi, jalan, tutup) punya layar/teks yang dirancang.
- [ ] Tiap aksi punya umpan balik nyata; status bisa dibatalkan; hasil bisa dilihat.
- [ ] Aksi destruktif/berbayar dikonfirmasi dengan nama objek + biaya.
- [ ] Jalur pemulihan untuk ambigu, salah, error, dan keluar ke manusia ada.
- [ ] Uji keyboard + screen reader lolos; `aria-live` untuk perubahan status.

## Sumber

Dibuka 21 Des 2026 (query dork: "conversational AI interface design guidelines",
"agentic UX patterns AI first interface", "designing AI agent interfaces patterns"):

- PatternFly — Conversation design guidelines (transparan soal AI, langsung & konsisten, jelaskan
  alasan minta data pribadi, selalu punya kata terakhir):
  https://patternfly.org/patternfly-ai/conversation-design
- Rasa — Conversational UI Design: 13 Rules That Still Work (rule 1 konsistensi, rule 3 umpan
  balik, rule 4 penutup; perubahan era LLM: output governance & pemulihan):
  https://rasa.com/blog/13-rules-for-cui-design
- Referensi pendukung: https://designsystem.maersk.com/guidelines/ai/conversational-ai
