---
name: one-three-one-rule
description: "Use when a decision needs a 1-3-1 brief."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [communication, decision-making, brief, options, trade-offs]
triggers:
  - "give me a 1-3-1"
  - "what are my options / pilihan apa saja"
  - "proposal untuk tim dengan trade-off"
dependencies: []
metadata:
  hermes:
    category: communication
---

# 1-3-1 Communication Rule

Format keputusan: **1 masalah** yang tajam, **3 opsi** yang benar-benar berbeda dengan
untung/rugi, **1 rekomendasi** yang tegas. Tujuannya agar pembaca bisa menjawab ya/tidak/
sesuaikan tanpa rapat tambahan.

## When to use

- User minta "1-3-1" secara eksplisit, atau "kasih opsi dong".
- Ada beberapa pendekatan layak dengan trade-off nyata (arsitektur, tooling, migrasi).
- User butuh proposal yang bisa diteruskan ke tim/stakeholder.
- User bilang "saya harus putuskan X" dan belum punya rekomendasi.

**Bukan untuk:** pertanyaan sederhana dengan satu jawaban jelas; debugging (pakai proses
debug); user sudah memilih pendekatan; keadaan darurat/mengancam jiwa (naikkan alarm dulu,
detail belakangan); keputusan yang butuh data primer belum ada (kumpulkan dulu, jangan
mengarang angka).

## Langkah kerja

1. **Rumuskan masalah dalam 1–2 kalimat.** Sertakan akibat bila tidak dilakukan. Jangan
   menyelipkan solusi/teknologi di kalimat masalah. Bila butuh "dan", itu dua masalah.
2. **Buat tiga opsi realistis.** Minimal satu opsi termurah; ketiganya strategi berbeda,
   bukan variasi kosmetik. Sertakan satu keuntungan utama dan satu biaya utama (angka bila
   ada).
3. **Pilih satu rekomendasi.** Sebut alasan dalam satu kalimat, berdasarkan konteks user.
   Tegas, bukan pagar.
4. **Definition of Done.** Kriteria sukses konkret dan bisa diverifikasi untuk opsi yang
   direkomendasikan.
5. **Rencana implementasi.** Langkah konkret (perintah/alat) untuk opsi itu.
6. **Minta keputusan + tenggat.** "Saya butuh jawaban sebelum <waktu>."

Bila user memilih opsi lain, tulis ulang Rekomendasi, DoD, dan Rencana agar selaras.

## Contoh

```text
Masalah: Panggilan API gagal berkala saat beban tinggi dan butuh retry yang aman.
A — Exponential backoff + jitter di utilitas bersama: sederhana, tanpa dependensi; tanpa circuit breaker.
B — Library retry (tenacity) sebagai decorator: bisa per endpoint; menambah dependensi, alur kurang jelas.
C — Antrean async + dead-letter: non-blocking, bisa replay; kompleks, butuh backend antrean.
Rekomendasi: A — volume panggilan tidak membenarkan infrastruktur antrean; backoff+jitter menutup kasus gagal utama.
DoD: retry 429/502/503/504 maks 3×; semua panggilan lewat utilitas; log tiap percobaan; tes untuk sukses/transien/habis.
Rencana: 1) utils/api_retry.py 2) jitter 3) bungkus panggilan 4) unit test 5) uji beban.
Keputusan diminta sebelum: 2026-12-22 17:00.
```

## Edge case

- **Tiga opsi palsu.** Dua opsi sengaja dibuat buruk agar rekomendasi terlihat jelas adalah
  manipulatif; pembaca akan curiga. Semua opsi harus layak.
- **Masalah tenggelam dalam konteks.** Bila tidak bisa 1–2 kalimat, masalahnya belum dipahami.
- **Opsi "jangan lakukan apa-apa".** Sah sebagai salah satu opsi bila realistis; sebut
  biayanya (kehilangan waktu/risiko).
- **Angka belum ada.** Jangan karang; tulis rentang + asumsi, atau "belum diukur".
- **User sudah memutuskan.** Jangan pura-pura netral; tanyakan apakah masih butuh 1-3-1.
- **Trade-off tidak sebanding.** Buat tabel skor singkat (biaya, waktu, risiko) bila opsi
  sulit dibandingkan; tetap pilih satu.
- **Opsi A/B/C dengan nama mirip.** Pastikan perbedaan bisa dijelaskan dalam satu kalimat.
- **Darurat.** Jangan tunda dengan format; ambil tindakan pengamanan dulu.

## Guardrail

- Jangan memanipulasi pilihan (opsi jerami) atau menyembunyikan biaya opsi favorit.
- Jangan mengarang angka, tenggat, atau komitmen; tandai asumsi.
- Jangan memberi rekomendasi tanpa alasan yang bisa dibantah.
- Jangan menukar masalah dengan solusi di kalimat pembuka.
- Bila tidak ada cukup informasi, katakan dan minta data — jangan mengisi dengan tebakan.

## Kriteria selesai

- [ ] Tepat satu kalimat masalah (maks 2) dengan akibatnya.
- [ ] Tepat tiga opsi A/B/C, masing-masing punya keuntungan dan biaya.
- [ ] Satu rekomendasi dengan alasan satu kalimat.
- [ ] DoD dan rencana selaras dengan opsi yang direkomendasikan.
- [ ] Ada tenggat keputusan yang diminta.

## Verifikasi

- Response has exactly one Problem sentence.
- Response has exactly three Options (A, B, C) with pros and cons for each.
- Response has a single Recommendation that picks one option with reasoning.
- Definition of Done and Implementation Plan align with the recommended option.
- If the user selects a different option, Recommendation, DoD, and Implementation Plan update accordingly.

## Sumber

- https://formulbase.com/en/communication/decision-and-synthesis/1-3-1-method — dibuka 2026-12-21
- https://hermes-agent.nousresearch.com/docs/user-guide/skills/optional/communication/communication-one-three-one-rule — dibuka 2026-12-21
