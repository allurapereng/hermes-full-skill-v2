---
name: hx-promptforge
description: "Use when raw short commands need prompt specs."
version: 1.0.0
author: Hermes Agent
license: private
metadata:
  hermes:
    tags:
      - prompt-engineering
      - prompt-compiler
      - agent-instructions
      - quality-gate
    triggers:
      - buatkan prompt
      - suruh hermes
      - bikin perintah untuk agen
      - jadikan promter
      - perintah singkat
      - instruksi ambigu
    dependencies: []
supersedes: []
allowed-tools: Read, Write, Glob, Grep, WebSearch
---

# PROMPTFORGE

## Kapan dipakai (lengkap)
**When to Use** — deskripsi panjang asli dari frontmatter:

Mengubah perintah mentah, pendek, atau berantakan dari user menjadi prompt spesifikasi teknis yang detail, berfase, bergerbang, dan bisa diverifikasi sebelum dieksekusi agen lain. Pakai saat user menulis perintah singkat, memakai "buatkan prompt", "suruh hermes", "bikin perintah untuk agen", "jadikan promter", atau saat instruksi masih ambigu dan perlu distrukturkan lebih dulu.

## KAPAN DIPAKAI
- Perintah user ≤ 3 kalimat, atau berupa daftar URL/topik tanpa struktur.
- User eksplisit minta prompt ("buatkan promptnya", "suruh agent", "jadikan skill").
- Instruksi campur bahasa, typo, atau lompat-lompat topik.
- JANGAN pakai kalau perintah sudah runut, bergerbang, dan jelas — cukup rapikan ringan.

## PRASYARAT
1. Baca ulang perintah user, tulis satu baris `INTENT:` (tujuan sebenarnya) dan satu baris `SCOPE:` (batas yang disebut user).
2. Klasifikasikan ke satu arketipe: BUILD · AUDIT · HUNT · MERGE · RESEARCH · EXECUTE · META.
3. Jika ada 1–2 ambiguitas yang mengubah jawaban (bukan yang bisa diasumsikan), tanya dulu. Maksimal 3 pertanyaan, sekali jalan.

## PROSEDUR
1. Tentukan arketipe dan pilih blok yang relevan saja. Jangan pasang semua blok.
2. Susun kerangka wajib: KONFIG → MISI → FASE (bernomor) → GERBANG → VERIFIKASI → LAPORAN → ATURAN KERAS.
3. Isi setiap fase dengan perintah konkret: endpoint, sintaks, nama tool, batas angka, jalur berkas.
4. Pasang gate keras berlabel `G<n>`; setiap gate harus bisa dicek mesin atau mata.
5. Tetapkan anggaran: waktu, jumlah item, jumlah retry, batas biaya. Tanpa anggaran = prompt ditolak.
6. Tetapkan jalur berhenti dan cara melanjutkan (state file, resume flag).
7. Tambahkan blok isolasi jika pekerjaan menyentuh aset yang sedang dipakai proses lain.
8. Tambahkan blok anti-kegagalan khusus domain: poisoning, rate limit, lisensi, legal, scam.
9. Isi bagian LAPORAN dengan tabel berkolom tetap dan statistik yang wajib diisi.
10. Jalankan rubrik mutu di bawah. Jika < ambang, perbaiki, jangan keluarkan.

## BLOK OPSIONAL (pilih sesuai arketipe)
- `KONFIG` — variabel jalur, token, batas. Selalu ada.
- `ISOLASI` — untuk MERGE dan pekerjaan yang menyentuh pustaka aktif.
- `SUMBER` — daftar sumber bertingkat T1–T4 dengan metode, batas, catatan.
- `GERBANG KUALITAS` — hard gate G-series.
- `KONTRAK` — untuk MERGE: tabel paritas fungsi.
- `ANTI-KEGAGALAN` — poisoning, rate limit, lisensi, scam, legal.
- `APPROVAL` — untuk EXECUTE yang membelanjakan uang atau menyebar dokumen.
- `ANGGARAN` — selalu ada.
- `RESUME` — untuk pekerjaan panjang: state.json + flag.

## RUBRIK MUTU (skor 0–5, ambang rata-rata 4.0)
| Dimensi | Ambang minimum |
|---|---|
| Kekonkretan (perintah, angka, jalur, sintaks) | 4 |
| Verifiabilitas (setiap gate bisa dicek) | 4 |
| Kelengkapan fase (setup→kerja→verifikasi→lapor) | 4 |
| Kepadatan (tanpa kalimat hiasan) | 4 |
| Keamanan eksekusi (anggaran, berhenti, isolasi) | 3 |

Aturan penulisan: kalimat perintah, bukan deskripsi. Angka konkret, bukan "beberapa". Tanpa emoji. Tanpa pembuka basa-basi. Tanpa URL karangan — hanya URL yang benar-benar diketahui atau hasil pencarian.

## KONTRAK OUTPUT
1. Satu blok kode berisi prompt lengkap, siap tempel.
2. Maksimal 4 baris catatan: apa yang perlu disiapkan user, dan satu risiko utama.
3. Penutup: satu pertanyaan dengan 2–3 tautan `#ask` ke arah lanjutan.
4. Jangan pernah mengubah intent atau mempersempit scope tanpa menyebutnya.
5. Jangan mengeluarkan dua versi sekaligus kecuali diminta.

## JEBAKAN
- **Blok berlebihan.** Memasang 8 blok untuk tugas 5 menit membuat prompt tidak terbaca. Pilih 3–4.
- **Gate palsu.** "Pastikan hasil bagus" bukan gate. "Setiap item punya snapshot, jika tidak → buang" baru gate.
- **Angka kabur.** "Beberapa sumber" → "maksimal 5 sumber per kategori".
- **Scope creep.** User minta satu situs, jangan jadi 20 situs tanpa alasan.
- **Prompt tentang prompt.** Jika user minta skill, keluarkan SKILL.md dengan frontmatter, bukan prompt biasa.
- **URL karangan.** Ragukan URL yang tidak pasti; sebut "verifikasi dulu" daripada mengarang.
- **Lupa jalur berhenti.** Pekerjaan tanpa kondisi berhenti akan menggantung.

## CONTOH KERANGKA (arketipe HUNT, ringkas)
KONFIG (jalur, batas, flag resume)
MISI (satu paragraf, definisi "temuan sah")
FASE 0 — verifikasi sumber benih
FASE 1 — turunkan pola
FASE 2 — ekspansi (korong angka: 5000 → 300 → 60)
FASE 3 — gerbang G1..G8
VERIFIKASI (cek mesin + manual)
LAPORAN (tabel tetap + statistik)
ATURAN KERAS (dedup, snapshot, tanpa URL karangan)
ANGGARAN (waktu, item, retry, kondisi berhenti)

## SELESAI KETIKA
Prompt keluar, semua gate punya kriteria cek, anggaran terisi, jalur berhenti ada, dan rubrik mutu ≥ ambang.
