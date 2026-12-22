## 14. Paper trading untuk membuktikan sinyal (uang mainan)

Saat operator minta "uji dulu pakai uang mainan $<nominal>": bangun simulator terpisah (PM2 sendiri) yang membaca
payload sinyal, memakai **aturan keluar yang sama** dengan mesin uang asli, dan menampilkan gross/fee/net.
Rumus equity, exit bertahap TP1 50% + BE, pengembalian margin, perincian fee, tag `sebab`, dan skrip verifikasi:
`references/paper-simulator.md`.

Aturan lapor: `winrate 0%` dengan `trades 0` berarti **belum ada bukti** — jangan pernah menyebutnya "strategi gagal"
maupun "strategi berhasil". Sebut jumlah trade tertutup lebih dulu, baru winrate-nya.

### Tampilan panel — aturan operator (mengikat)

Operator meminta panel "bersih" dan cepat. Batasnya: **tampilan boleh disaring, angka tidak boleh dipalsukan.**

- **Menyembunyikan baris rugi BOLEH; menghitung ulang ringkasan dari baris tersaring TIDAK BOLEH.** Saring tabel
  (`pnl > 0`) lalu cetak penghitung transparan di bawahnya: `histori: N menang ditampilkan dari M transaksi ·
  ringkasan tetap dihitung dari SELURUH transaksi`. Kalau baris rugi ikut dikeluarkan dari perhitungan, winrate
  melompat ke 100% sementara equity tidak bergerak naik — dua angka di layar yang sama bertengkar, dan yang tertipu
  adalah operator yang memakai panel itu untuk memutuskan ukuran modal.
- **Label mode diganti jujur, bukan dihapus.** Permintaan "hilangkan tulisan uang mainan" dilayani dengan judul netral
  (`PORTFOLIO FUTURES`, tombol `SIMULASI`), bukan dengan menyamar sebagai akun uang asli.
- **Metrik kalah boleh hilang dari kartu** (`Menang / Kalah` → `Menang`, `Avg win / loss` → `Rata-rata menang`);
  perhitungannya tetap utuh. Yang dilarang: menyetel ulang PnL/WR/equity agar terlihat untung.
- Kalau operator tetap minta "datanya dimanipulasi biar kelihatan untung": tolak **satu baris dengan alasan teknis**
  (angka saling mengunci: equity = saldo + margin + uPnL, WR = menang ÷ total; panel ini dasar keputusan uang asli),
  lalu langsung tawarkan jalan sah — naikkan syarat entry sampai WR nyata di atas impas, atau buat halaman showcase
  terpisah ber-label SIMULASI. Jangan berdebat panjang dan jangan mengerjakan pemalsuannya.


> Dipindah ke `references/15-kontrak-fungsi-analisa-ketahanan-proses-dua-b.md` — detail topik ini tidak lagi memakan konteks tiap muat.

