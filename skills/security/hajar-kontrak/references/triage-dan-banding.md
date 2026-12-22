# Triase & banding — kapan menyerang balik, kapan menerima

Berlaku setelah laporan masuk platform (HackenProof/Immunefi/Intigriti).

## 1. Tiga verdict berbeda, tiga respons berbeda
| Balasan | Arti | Respons |
|---|---|---|
| **Duplicate** | mekanisme + dampak sama dengan laporan lebih awal | **Jangan banding** bila mekanisme identik. Banding hanya bila ada delta: dampak lebih tinggi, vektor berbeda, atau kode ter-deploy berbeda |
| **Informative** | bug ada tapi dampak tidak terbukti / window historis sudah tertutup | Verifikasi klaim triager **on-chain**, bukan di chat. Kalau klaim benar → terima, jangan banding |
| **N/A** | bukan kerentanan menurut scope | Cek apakah ada salah paham scope; kalau tidak, terima |

Banding yang lemah = risiko penalti (mis. spam −20 poin) dan reputasi. Satu banding hanya layak bila
kamu bisa menunjuk bukti baru yang belum dibaca triager.

## 2. Verifikasi klaim triager sebelum menjawab
Triager sering menilai **varian yang berbeda** dari yang kamu kirim (mis. kamu kirim cross-vault replay,
mereka menilai fail-open threshold). Langkah:
1. Baca ulang balasan: mekanisme mana yang mereka sebut? Cocokkan dengan temuan di berkas laporan.
2. Buktikan kondisi live: jumlah instance, parameter aktif, saldo, role — pakai query on-chain
   (Sui: `references/move-sui-poc.md` §6; EVM: `cast call`/`cast storage`).
3. Kalau kondisi live memang aman → **tulis di ledger** "informative benar, alasan: ..." dan tutup.
4. Kalau kondisi live masih rentan → itu bukti baru; baru ajukan banding dengan angka.

## 3. Laporan berisi >1 temuan: kunci temuan kedua
Kalau laporan gabungan dinilai duplikat untuk temuan pertama, temuan kedua bisa hilang dari investigasi.
Kirim komentar **kooperatif** (bukan banding) yang: (a) menerima verdict, (b) menyebut temuan kedua
dengan root cause berbeda + alamat/nomor baris + angka, (c) menanyakan apakah temuan itu sudah dinilai
atau perlu laporan terpisah. Kalau jawabannya "file terpisah", kirim ulang dengan bukti yang **disegarkan**
(jalankan ulang PoC 3× dan simpan log baru).

## 4. Setelah menerima verdict
- Tandai di ledger: verdict, alasan teknis, tanggal. Jangan biarkan temuan yang sudah mati hidup lagi
  di notifikasi atau laporan berikutnya.
- Simpan artefak (form, PoC, log) di `forms/` + `findings/` supaya bisa dipakai sebagai referensi pola,
  walau tidak dibayar.
- Naikkan poin/reputasi: duplicate biasanya memberi bonus kecil; catat agar sesi berikutnya tahu gerbang
  program mana yang terbuka.
