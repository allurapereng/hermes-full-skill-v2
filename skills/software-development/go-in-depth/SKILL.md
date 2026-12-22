---
name: go-in-depth
description: 'Use when a question needs multi-source verified research.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [research, deep-research, multi-agent, verification, citations]
triggers:
  - pertanyaan luas yang butuh banyak sumber dan verifikasi klaim
  - perlu membandingkan klaim yang saling bertentangan
  - jawaban harus disertai sitasi dan tingkat keyakinan
dependencies:
  - web_search / web_extract
  - subagent (delegate_task) untuk fan-out
metadata:
  hermes:
    category: software-development
    tags: [research, multi-agent, verification]
---

# go-in-depth — riset bertingkat yang memverifikasi klaim

Pola riset multi-agen: **pecah → cari paralel → ambil sumber → ekstrak klaim →
verifikasi → sintesis**. Biayanya lebih mahal, jadi pakai hanya bila pertanyaan
memang terbuka dan angka/keputusan bergantung padanya.

## When to use

- Pertanyaan luas yang jawabannya tersebar di banyak sumber (mis. "apakah X
  masih didukung", "kenapa Y lebih cepat dari Z").
- Ada klaim yang saling bertentangan dan perlu ditimbang, bukan dipilih yang
  paling enak dibaca.
- Hasil akan dipakai untuk keputusan (beli, migrasi, publikasi) sehingga sitasi
  wajib.

**Bukan untuk:** pertanyaan faktual cepat (satu `web_search` cukup), pertanyaan
yang jawabannya ada di dokumen lokal (pakai `read_file`/`search_files`), atau
topik yang tidak punya sumber bisa diakses.

## Langkah kerja

1. **Pecah** pertanyaan menjadi 3–5 sudut (mis. definisi, mekanisme, angka,
   kritik, alternatif). Tulis sudut itu eksplisit di catatan.
2. **Cari paralel**, satu agen/query per sudut. Simpan URL, judul, dan kutipan
   pendek; jangan hanya menyimpan ringkasan.
3. **Ambil** sumber unik (dedupe URL), prioritaskan dokumentasi resmi/spesifikasi
   dan sumber primer; buang duplikat dan agregator.
4. **Ekstrak klaim** yang bisa difalsifikasi: satu klaim per baris, dengan URL.
5. **Verifikasi** tiap klaim: cari sumber kedua yang independen. Klaim yang hanya
   didukung satu sumber ditandai `lemah`. Klaim yang bertentangan ditandai
   `konflik` dan kedua sumber dicantumkan.
6. **Sintesis**: gabungkan klaim setara, urutkan berdasarkan keyakinan, dan
   tulis jawaban dengan sitasi inline. Jangan menulis klaim yang tidak punya URL.
7. **Hitung biaya**: catat jumlah sumber dibuka. Kalau pertanyaan sederhana dan
   sumber sudah cukup di 5–8 URL, berhenti.

## Format keluaran

```markdown
## Jawaban
<2–4 paragraf, tiap klaim dengan [sumber](url)>

## Tabel klaim
| Klaim | Keyakinan | Sumber |
|---|---|---|
| ... | kuat / lemah / konflik | url1, url2 |

## Yang belum terjawab
- ...
```

## Edge case

- Sumber saling bertentangan: jangan meratakan jadi "semua benar"; tulis posisi
  masing-masing dan alasannya (tanggal, metodologi, konteks).
- Halaman bayar/diblokir: catat sebagai tidak dapat diakses; jangan mengarang isi.
- Sumber yang sama dikutip banyak situs: hitung sebagai satu sumber.
- Pertanyaan berubah saat riset: catat perubahan scope, jangan diam-diam
  menjawab pertanyaan lain.
- Tanggal penting: dokumen lama bisa usang — cek tanggal publikasi.

## Guardrail

- Jangan pernah menulis "sudah diteliti" tanpa URL yang benar-benar dibuka.
- Jangan mengutip isi halaman yang gagal diekstrak.
- Jangan memakai data sensitif/pribadi dari hasil pencarian.
- Kalau ada keraguan, lebih baik jawab "tidak cukup bukti" daripada berimprovisasi.

## Kriteria selesai

- Setiap klaim utama punya minimal satu URL yang benar-benar dibuka.
- Ada bagian eksplisit tentang ketidakpastian / klaim lemah.
- Jumlah sumber dan tanggal akses tercantum.

## Sumber

- https://www.anthropic.com/research/multi-agent-research-system
- https://agenticdiagrams.com/patterns/deep-research-pattern/
- https://daksmith.dev/blog/deep-research-agent-fan-out-adversarial-verification
