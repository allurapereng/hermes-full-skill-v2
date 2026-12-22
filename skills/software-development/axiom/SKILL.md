---
name: axiom
description: 'Use when auditing assumptions behind a decision or plan.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [assumptions, first-principles, decision, thinking]
triggers:
  - "keputusan besar mentok dan alasannya belum jelas"
  - "minta uji asumsi atau first principles sebelum eksekusi"
dependencies:
  - python3 (opsional; untuk skor Fragility x Impact)
metadata:
  hermes:
    category: software-development
---

# Axiom — Audit Asumsi dari Prinsip Pertama

Membedah keputusan atau keyakinan menjadi premis yang bisa diuji, memberi label
pada tiap asumsi, lalu menyusun ulang kesimpulan hanya dari premis terverifikasi.

## When to Use

- Keputusan besar (pindah kerja, buka usaha, beli rumah) macet dan alasannya belum jelas.
- Strategi atau hipotesis produk perlu di-stress-test sebelum biaya dikeluarkan.
- Ada keyakinan yang dicurigai salah tetapi belum bisa ditunjuk bagian mana.
- Seseorang meminta "pikir dari prinsip pertama" atau "pecah masalahnya".

- Bukan untuk: riset fakta/sumber (`deep-research`), ringkasan keputusan satu halaman (`one-three-one-rule`), atau brainstorming yang belum punya klaim untuk diuji.

## Langkah kerja

1. **Reframe** — tulis pertanyaan inti dalam satu kalimat. Pisahkan masalah akar dari gejala; catat siapa yang mendefinisikan masalah.
2. **Mine** — kumpulkan 8–12 asumsi tersembunyi dalam tiga lapis: fakta tentang objek, aturan/mainstream, dan tujuan/nilai yang dianggap given.
3. **Klasifikasi** — beri satu label per asumsi: `fact` (bisa dicek), `convention` (kebiasaan industri), `belief` (keyakinan pribadi), `interest-driven` (menguntungkan pihak tertentu).
4. **Skor** — nilai Fragility (1 = hampir mustahil dibantah, 5 = sangat mudah) dan Impact (1 = tidak mengubah kesimpulan, 5 = pilar utama). Urutkan `Fragility x Impact`.
5. **Rekonstruksi** — bangun ulang kesimpulan hanya dari premis yang sudah diverifikasi. Tulis tabel "Original Thinking vs Rebuilt Thinking"; bila hasilnya identik, jelaskan kenapa penalaran awal sudah kuat.

Mode cepat: lewati 5 fase, keluarkan **Top 3 asumsi paling berbahaya** + pertanyaan verifikasi yang bisa dijalankan.

## Perintah nyata

```bash
python3 - <<'PY'
rows = [
    # nama, fragility(1-5), impact(1-5), tipe, pertanyaan verifikasi
    ("harga 49 dolar diterima pasar", 4, 5, "belief", "Tanya 5 calon pengguna sebelum launching"),
    ("kompetitor tidak meniru fitur ini", 5, 3, "convention", "Cek roadmap publik 3 kompetitor"),
    ("tim bisa rilis dalam 6 minggu", 3, 4, "fact", "Hitung ulang dari commit terakhir"),
]
for nama, f, i, tipe, q in sorted(rows, key=lambda r: r[1] * r[2], reverse=True)[:3]:
    print(f"{f*i:2d}  {nama}  [{tipe}]  -> {q}")
PY
```

| Tipe | Cara menantang |
|---|---|
| `fact` | cari sumber primer atau ukur sendiri |
| `convention` | cari contoh yang berhasil melanggar kebiasaan itu |
| `belief` | cari data yang bisa membuktikan salah |
| `interest-driven` | tanyakan siapa yang diuntungkan bila asumsi dipertahankan |

## Jebakan

- Berhenti pada gejala: "konversi rendah" bukan akar masalah sampai ditanya kenapa.
- Melabeli keyakinan sebagai fakta membuat skor Fragility terlalu rendah.
- Inflasi skor (semua 4–5) membuat ranking tidak berguna; paksa ada yang bernilai 1–2.
- Rekonstruksi yang sama persis tetap harus dijelaskan, bukan dianggap gagal.
- Jangan mengarang angka atau kutipan sebagai "bukti" pada premis terverifikasi.

## Kriteria selesai

- [ ] Pertanyaan inti tertulis satu kalimat.
- [ ] Minimal 8 asumsi punya label tipe.
- [ ] Top 3 punya skor dan pertanyaan verifikasi yang bisa dijalankan hari itu.
- [ ] Ada perbandingan sebelum vs sesudah (atau alasan eksplisit bila tidak berubah).
- [ ] Tidak ada klaim terverifikasi tanpa sumber/alat.

## Rujukan

- references/asli.md
- references/assumption-types.md
- references/scenarios.md

## Sumber

- https://raw.githubusercontent.com/sickn33/agentic-awesome-skills/main/skills/axiom/SKILL.md
- https://github.com/sickn33/agentic-awesome-skills/blob/main/skills/axiom/SKILL.md
- https://usefulconsultingframeworks.com/frameworks/first-principles
- https://barnabyrobson.org/mental-models/first-principles-thinking
