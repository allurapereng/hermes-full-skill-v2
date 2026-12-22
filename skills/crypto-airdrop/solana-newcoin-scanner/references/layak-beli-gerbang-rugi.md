# Daftar LAYAK BELI — gate rugi sebelum koin masuk pantauan

Tujuan: hanya menampilkan koin yang datanya cukup untuk dipertaruhkan, bukan semua koin yang
kebetulan naik. Skor tinggi tanpa likuiditas/holder adalah jebakan.

## Gate keras (semua wajib; satu gagal = tidak masuk)

| syarat | ambang | alasan |
|---|---|---|
| mint authority | `mint_off` true | mint hidup bisa dicetak ulang |
| freeze authority | `freeze_off` true | freeze bisa mengunci penjual |
| pajak | `tax_bps <= 500` | di atas 5% memakan profit |
| konsentrasi | `top10 <= 75` | di atas itu mudah di-dump |
| dev | `dev_pct <= 15` | dev besar = tekanan jual |
| bundler | `bundler_n <= 5` | blok 0-2 yang menumpuk |
| umur | `<= 20 menit` | lewat itu momentum awal hilang |
| mcap awal | `<= 60.000` | sudah tinggi = ruang kecil |
| drop dari puncak | `<= 45%` | sudah runtuh |

## Tier tampil

- **LAYAK (pilih=1)** maks 6: audit >= 8, holder >= 8, liq >= 2.500, top10 <= 65.
- **PANTAU (pilih=2)** maks 8: audit >= 7, (holder >= 1 **atau umur <= 5 menit**), (liq >= 1.500 atau bonding >= 40), umur <= 6 menit.
- Skor urut: audit 30 · holder 20 · liq 15 · bonding 10 · LP lock 8 · dev/top10 5 · kesegaran 7 · delta 5.

Tandai ulang tiap 60 detik dan lepaskan tanda pada koin yang `t_lihat` sudah lebih dari 20 menit —
jangan biarkan daftar berisi koin mati.

## Jebakan yang terukur

- **Holder 0 adalah norma pada koin < 1 menit.** Gate `holders >= 25` (gate mutu v7) membuat daftar
  kosong total; karena itu tier PANTAU menurunkan syarat holder ke 1 untuk koin <= 6 menit, sementara
  LAYAK tetap butuh 8.
- **Genesis/alamat P2PK bukan kanari** untuk uji saldo (kasus lain), tetapi untuk holder: hitung akun
  token, bukan dompet unik; jangan tampilkan angka holder dari tebakan.
- **Filter mcap harus punya fallback DB.** `mcap_kini` dari Dexscreener sering `None` pada koin baru; kalau
  filter `mcap >= 5.000` hanya memakai nilai live, semua koin terbuang walau DB menyimpan `mcap_usd`.
  Urutan nilai: live → snapshot terakhir → `koin.mcap_usd`, baru buang bila ketiganya kosong.
- Sumber riwayat 3 hari bisa basi berhari-hari; jika `max(t0)` riwayat lebih lama dari 1 jam, kosongkan
  hasil riwayat dan pakai DB scanner hidup. Tanpa ini panel menampilkan koin lama dan menyaring semua koin baru.
- Urutkan pilih>0 di depan pada render (setelah filter), dan default mode `semua` — sort di server saja
  tidak terlihat kalau frontend menggambar ulang urutan mcap.

## Penyimpanan

`ALTER TABLE koin ADD COLUMN pilih INTEGER DEFAULT 0` + `pilih_skor REAL` + `pilih_alasan TEXT`
(idempoten: cek `pragma table_info` dulu). API `/api/data` harus meneruskan `pilih` dan menaruh
baris `pilih>0` di depan; UI memberi pil LAYAK/PANTAU dan filter sendiri. Tanpa ketiga sambungan
itu, kolomnya hanya ada di DB dan daftar tidak berubah.
