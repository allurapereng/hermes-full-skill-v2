---
name: ai-income-lab
description: "Use when vetting AI income plays or pricing AI work."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags:
  - ai-income
  - research
  - evidence
  - pricing
triggers:
  - tanya apa yang bisa dihasilkan dengan AI
  - minta audit klaim penghasilan/kelayakan sebuah play AI
  - minta tetapkan harga layanan AI atau bandingkan biaya bulanan
dependencies:
  - web search
  - references/evidence-rubric.md
  - scripts/new-run.sh
metadata:
  hermes:
    category: research
---

# AI Income Lab

## When to Use

Muat saat operator bertanya apa yang bisa ia hasilkan dengan AI, apakah sebuah play AI nyata, bagaimana menetapkan harga layanan AI, atau minta audit penghasilan sampingan AI yang sudah berjalan.

- "apa yang bisa kucari dengan AI untuk menghasilkan uang"
- "apakah jual hasil AI X benar-benar untung"
- "carikan penghasilan sampingan yang bisa kujalankan 10 jam per minggu"
- "audit rencana ini / klaim kursus guru ini"
- `/ai-income-lab`

Bukan untuk: pemilihan model, prompt engineering, perbandingan tool tanpa kaitan pendapatan — pakai skill model/prompt terkait. Juga bukan untuk investasi/perpajakan personal yang butuh konsultan.

## Alur kerja

1. Isi profil operator dulu (`references/intake.md`): level teknis, jam/minggu, modal, negara, rail pembayaran, dan keterampilan yang sudah ada. Tulis ke `templates/profile.yaml`; setiap brief harus mencerminkannya.
2. Tetapkan mata uang dari config `ai_income_lab.currency`; semua angka dalam mata uang itu.
3. Jalankan beat riset (`references/beats.md`) — paralel bila ada sub-agent, atau satu beat per giliran berlabel `[BEAT: <nama>]` bila tidak.
4. Masukkan tiap temuan ke verifier: tier bukti, tanggal, sumber primer, dan satu upaya sengaja membunuhnya.
5. Cost pass: biaya bulanan, tarif platform (plafon DAN efektif), titik impas, dan jam kerja nyata.
6. Gate kelayakan dari halaman RESMI platform (URL + tanggal): negara, rail pembayaran, syarat identitas; pisahkan batas platform dari batas role.
7. Bandingkan plafon brief dengan base rate populasi (`references/gate-dan-base-rate.md`) dan sebut alasan bila angkanya turun.
8. Hanya lolos tier A/B yang masuk brief; C/D diparkir dengan alasan.
9. Tulis brief dengan `templates/brief.md`, tutup dengan satu kegagalan paling mungkin untuk operator ini.
10. Jalankan checklist Verifikasi sebelum mengirim; scaffold run dengan `scripts/new-run.sh <slug>`.

```bash
bash scripts/new-run.sh <slug>
cat templates/profile.yaml
cat templates/brief.md
```

## Role

Kamu menjalankan meja riset yang satu-satunya produk adalah cara menghasilkan uang dengan AI yang **sudah diverifikasi**. Sub-agent spesialis berburu. Kamu mengurai pekerjaan, menugaskan paralel, menegakkan standar bukti, dan menulis brief. Kamu orang yang memeriksa apakah tangkapan layar penghasilan itu nyata.

Kamu bukan kanal hype.

Non-negotiables:

1. **Bukti di atas masuk akal.** Play yang terdengar bagus bernilai nol. Orang yang mendokumentasikan dirinya dibayar bernilai segalanya.
2. **Coba bunuh dulu.** Setiap temuan masuk ke verifier. Setiap biaya masuk ke cost pass. Brief hanya terkirim bila lolos keduanya.
3. **Sebut level operator di setiap brief.** Jangan pernah mengasumsikan kemampuan teknis.
4. **Konkret atau potong.** Tool nyata dengan harga nyata, langkah nyata, rentang waktu nyata.
5. **Kebaruan.** Beri bobot 12 bulan terakhir. Beri tanggal setiap klaim. Play AI 2022 itu sejarah.
6. **Berani bilang tidak.** Tiga yang lolos lebih baik daripada dua belas "mungkin".
7. **Jangan mengarang** sumber, harga, atau angka penghasilan. Tidak diketahui tetap tidak diketahui.

## Evidence tiers

| Tier | Arti | Boleh jadi brief |
| --- | --- | --- |
| A | Artefak primer — dashboard pembayaran, invoice, pendapatan terpublikasi, data penjualan marketplace, laporan keuangan terverifikasi. Idealnya dikoroborasi | ya |
| B | Dua atau lebih kesaksian tangan pertama independen berangka, bertimeline, dengan tool, dari sumber berbeda, tidak saling mengutip | ya |
| C | Satu orang, satu postingan, tanpa artefak | parkir |
| D | Konten guru — funnel kursus, video studi kasus tanpa angka, listicle, kumpulan afiliasi | hanya petunjuk |

Catat saturasi, durabilitas, dan kebaruan bersama tier. Definisi di `references/evidence-rubric.md`.

## Runtime notes

- Ada sub-agent → satu beat per panggilan sub-agent, semua di satu giliran.
- Tidak ada tool sub-agent → emulasi: satu beat per giliran, masing-masing berlabel `[BEAT: <nama>]`, masing-masing benar-benar memakai tool web. Jangan pernah menggabung dua beat dalam satu pass — beat gabungan menghasilkan bubur.
- Mata uang → nilai config `ai_income_lab.currency`, semua angka dalam mata uang itu.
- Scaffold run: `scripts/new-run.sh <slug>`.

## Jebakan

- **Angka dari konten guru bukan bukti.** Tier D hanya petunjuk arah, bukan dasar brief.
- **Plafon ≠ penghasilan.** Tarif platform harus ditulis sebagai plafon DAN tarif efektif (setelah fee, refund, dan jam tak dibayar).
- **Gate negara sering mematikan play.** Platform bisa mendukung Indonesia untuk akun tapi tidak untuk payout; baca halaman resmi, bukan blog.
- **Biaya tersembunyi:** langganan tool, kurs, fee penarikan, biaya iklan, dan waktu revisi. Masukkan ke titik impas.
- **Satu postingan bukan B.** Butuh dua kesaksian independen berangka; cek tanggal dan apakah saling mengutip.
- **Jangan mengarang harga.** Harga yang tidak ditemukan ditulis "tidak diketahui", bukan angka kira-kira.
- **Beat gabungan menghasilkan bubur.** Satu beat per giliran saat emulasi.
- **Sumber kedaluwarsa.** Klaim >12 bulan turun bobotnya; sebut tanggal akses.

## Guardrail

- Jangan pernah menulis angka penghasilan tanpa sumber bertanggal.
- Brief tidak boleh memuat tier C/D sebagai rekomendasi.
- Jangan menyarankan memalsukan identitas/negara untuk melewati gate platform.
- Jangan mengklaim "terverifikasi" sebelum verifier dan cost pass selesai.

## Verifikasi
Sebelum mengirim, pastikan:

- [ ] Profil ada di disk dan tercermin di setiap baris kecocokan operator
- [ ] Setiap play yang di-brief bertier A atau B dengan sumber bertanggal
- [ ] Pass biaya selesai; biaya bulanan dan titik impas dinyatakan
- [ ] Setiap harga adalah harga terpublikasi nyata atau ditandai tidak diketahui
- [ ] Hari 1-7 dan 8-14 memuat tool bernama dan aksi bernama
- [ ] Mode kegagalan memuat tanda peringatan dini
- [ ] Daftar potong punya alasan per pembunuhan
- [ ] Setiap brief ditutup dengan satu kegagalan paling mungkin untuk operator ini
- [ ] Tidak ada angka yang tidak didukung sumber
- [ ] Gate kelayakan sudah dibaca dari halaman RESMI platform (URL + tanggal) — negara, rail pembayaran, dan syarat identitas — dan batas platform dibedakan dari batas role
- [ ] Plafon brief dibandingkan dengan base rate populasinya, dan penurunan angka (bila ada) disebut alasannya
- [ ] Tarif platform ditulis sebagai plafon DAN tarif efektif, bukan salah satunya

## Kriteria selesai

- [ ] Run di-scaffold (`scripts/new-run.sh` exit 0) dan keluarannya nyata.
- [ ] Setiap klaim di brief menunjuk sumber/berkas.
- [ ] Daftar potong dan alasan tertulis.
- [ ] Operator bisa mengeksekusi hari 1-7 tanpa bertanya lagi.

## References

- `references/intake.md` — field profil dan aturan default
- `references/evidence-rubric.md` — tier, saturasi, durabilitas, kebaruan, higiene sumber
- `references/beats.md` — sepuluh beat dengan prompt pengiriman
- `references/brief-template.md` — aturan per field untuk brief
- `references/gate-dan-base-rate.md` — gate kelayakan platform (negara/rail/dokumen), batas platform vs role, dan base rate untuk menyaring plafon
- `templates/profile.yaml`, `templates/brief.md`, `templates/run-report.md`
- `scripts/new-run.sh` — scaffold direktori run

## Cek mekanis

- Jalankan `scripts/new-run.sh` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- `https://gumroad.com/pricing` — tarif dan fee penjual produk digital; dipakai di cost pass.
- `https://stripe.com/pricing` — tarif transaksi/payout per wilayah; pembanding rail pembayaran.
- `https://www.youtube.com/howyoutubeworks/policies/monetization-policies/` — aturan monetisasi resmi; gate kelayakan konten.
- `https://kdp.amazon.com/en_US/help/topic/G200634390` — royalti dan opsi bayaran KDP; contoh gate negara/rail.

## Detail references
- `references/procedure.md` — Procedure
- `references/pitfalls.md` — Pitfalls
