---
name: bugcrowd-reporting
description: "Use when filing Bugcrowd submissions with VRT tactics."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: business
tags: [bugcrowd, vrt, severity, triage, reporting]
triggers:
  - "submit to Bugcrowd"
  - "pilih VRT untuk temuan"
  - "tulis laporan Bugcrowd"
dependencies: []
---

# Bugcrowd Reporting — taktik khusus program

Lapisan taktis di atas `report-writing`: cara memilih VRT, meminta severity, menangkis auto-close
OOS, dan menjaga kebersihan sisi peneliti. Isi laporan (template, CVSS, bukti) tetap di
`report-writing`.

## When to use

- Menulis atau mengirim submission ke program Bugcrowd.
- Temuan cocok ke beberapa kategori VRT dan perlu memilih yang paling menguntungkan secara sah.
- Triager menutup sebagai OOS/duplikat dan perlu rebuttal berbasis bukti.
- Perlu memetakan dampak ke prioritas P1–P5 Bugcrowd.

Bukan untuk: platform lain (HackerOne/Immunefi punya aturan sendiri), atau menulis body laporan
dari nol (`report-writing`), atau memvalidasi temuan (`triage-validation`).

## Langkah kerja

1. **Pilih VRT**: buka `vulnerability-rating-taxonomy.json`, cari kategori → subkategori yang paling
   dekat; catat juga "closest available match" di body agar triager bisa memindahkan.
2. **Petakan severity**: P1 Critical (aplikasi tak terpakai), P2 Severe (dampak signifikan),
   P3 Moderate (cacat perlu diperbaiki), P4 Low (minor), P5 Informational (non-rewardable).
3. **Taruh paragraf permintaan severity di AWAL body** bila VRT default merendahkan dampak —
   triager membaca itu pertama dan auto-close biasanya datang dari label P4.
4. **Tambahkan "In-scope justification"** yang mengutip klausa OOS dan menjelaskan kenapa temuan
   tidak cocok dengan klausa itu (bukan retorika; tunjukkan kontrol yang jebol).
5. **Temuan berantai**: file primitive sebagai submission terpisah bila fix surface berbeda; di
   body utama cantumkan daftar submission kembar (UUID) dan jelaskan rantainya.
6. **Catatan triager**: lingkungan QA, akun uji sendiri, target & VRT yang dipilih, kesediaan
   reassign.
7. **Kirim, lalu pantau**; kalau ditutup, baca alasan, balas dengan path untuk membalik keputusan
   (bukti baru / klarifikasi dampak / koreksi pemetaan), bukan emosi.

## Template

```markdown
## Severity request — please review carefully
Dampak sebenarnya adalah <X> (bukan <Y>): <kontrol yang jebol> membuat <aksi> bisa dilakukan
oleh <aktor>. Saya meminta penilaian ulang ke <P2/P3> berdasarkan <bukti di bagian Reproduksi>.

## In-scope justification
Klausa OOS: "<kutip>". Temuan ini bukan <klausa itu>: <alasan teknis>. Yang bocor adalah
<authorization control / mutation surface>, bukan informasi insidental.

## Chain partners (filed separately)
- submission <UUID-1> — <primitive 1>
- submission <UUID-2> — <primitive 2>
Keduanya punya fix surface sendiri; dampak berantai memerlukan keduanya.

## Notes for triagers
- Diuji di QA (<host>) sesuai instruksi program; akun uji sendiri.
- Target: <chosen-target>; VRT: <chosen-VRT> (closest match; silakan reassign).
- Semua request ada di lampiran; tidak ada akun lain yang disentuh.
```

## Edge case

- **VRT tidak punya kategori pas**: pilih induk terdekat + tulis usulan subkategori; jangan
  memaksa kategori yang lebih tinggi tanpa dasar.
- **Program memakai VDP tanpa reward**: P5 tetap bisa diterima; jangan mengklaim bounty.
- **Duplikat**: minta referensi; kalau kamu yang pertama, tunjukkan timestamp bukti.
- **QA vs production berbeda**: sebut kemungkinan perbedaan kontrol; jangan klaim production tanpa uji.
- **Auto-close OOS**: rebuttal harus mengutip klausa + menunjukkan kontrol; kirim sekali, rapi.
- **Submission banyak**: urutkan agar primitive dasar lebih dulu; hindari spam submission.

## Guardrail

- Jangan pernah melebih-lebihkan dampak atau mengarang bukti; severity request harus didukung isi.
- Jangan menguji akun pengguna lain atau data di luar cakupan.
- Jangan mengirim bukti yang memuat token/cookie asli (`evidence-hygiene`).
- Jangan berdebat berulang tanpa bukti baru; satu rebuttal yang jelas lebih baik.

## Kriteria selesai

- [ ] VRT dan target dipilih dan dicatat; body memuat paragraf severity request bila perlu.
- [ ] In-scope justification ada untuk temuan yang mudah dianggap OOS.
- [ ] Rantai primitive difile terpisah dengan rujukan UUID.
- [ ] Bukti bersih, akun uji sendiri, lingkungan disebut.
- [ ] Status submission dan tanggal follow-up tercatat.

## Sumber

- https://docs.bugcrowd.com/customers/submission-management/severity-overview/ — definisi P1–P5 dan P5 non-rewardable.
- https://github.com/bugcrowd/vulnerability-rating-taxonomy — sumber VRT JSON untuk pemilihan kategori.
- https://bugbounty.info/Methodology/Dispute-Handling — cara membalas penutupan N/A/duplikat agar bisa dibalik.

## Referensi

- `references/1-vrt-category-selection-search-fallback-str.md`, `references/2-manual-severity-override.md`
- `references/in-scope-justification.md`, `references/in-scope-justification-2.md`, `references/in-scope-justification-3.md`
- `references/severity-request-please-review-carefully-bef.md`, `references/5-chained-findings-cross-reference-strategy.md`
- `references/6-target-selection-qa-vs-production.md`, `references/7-researcher-side-hygiene-bugcrowd-specific.md`
- `references/8-submission-order-strategy-for-multi-findin.md`, `references/9-reading-a-vdp-page-and-honouring-its-scope.md`
- `references/10-pairing-with-other-skills.md`
