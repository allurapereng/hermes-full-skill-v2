# Pump & Dump -> tandai wallet jahat (pola naik $10k lalu jatuh $4k dalam 1 menit)

Aturan operator: koin yang layak-beli atau masuk daftar pantau, kalau naik di atas
mcap $10k lalu turun di bawah $4k DALAM 1 MENIT = jejak tukang rug. Pembeli paling
awal (#1 & #2) ditandai wallet jahat + notif Telegram (nama koin + wallet).

## Kenapa "dalam 1 menit" itu kuncinya
Rontok lambat bisa jadi pasar biasa. Rontok >60% dalam <60 detik dari puncak =
likuiditas ditarik / dev+insider jual barengan -> pembeli paling awal = pelakunya.

## Arsitektur yang dipakai (aman, tidak menyentuh loop lama)
- **Sampel**: hook SATU BARIS di `_worker_mcap` tepat setelah `_hijau()` menghitung
  mcap (`self._rekam_mcap(mint, nama, mc)`) — nol tambahan jaringan, granularitas
  ikut `mcap_poll_sec` (4s). Koin di daftar pantau disampel task terpisah pakai
  `MC.harga_many()` tiap 20s (mcap ~ `usdPrice * supply`).
- **Evaluasi**: task baru `_sweep_pumpdump` tiap `pumpdump_cek_sec` (300s) memanggil
  `gates/pumpdump.periksa(sampel, atas, bawah, jendela)` — fungsi MURNI, enak diuji.
- **Tindakan**: `_tandai_jahat_pumpdump` -> `detektif.pembeli_awal(mint, 2)` ->
  tulis `data/wallet-jahat-auto.json` (sumber='pumpdump') -> `jahat.set_daftar()` -> notif.
- **Jejak**: `data/pumpdump-sejarah.json` (sampel + daftar mint yang sudah ditandai)
  supaya restart tidak mengulang notif koin yang sama.

## Algoritma `periksa()`
1. Cari sampel mcap TERBESAR yang >= ambang atas -> itu puncak (+ timestamp).
2. Cari sampel PERTAMA setelah puncak yang < ambang bawah.
3. Kena kalau `ts_bawah - ts_puncak <= jendela_detik`. Kalau jatuh tapi lebih lambat,
   balikin `kena=False` + catatan "jatuh terlalu lambat" (JANGAN dibalik jadi kena).

## Kasus uji yang wajib lulus (9 kasus, tools/uji_pumpdump.py)
| Kasus | Hasil |
|---|---|
| naik $10.4k -> $3.8k dalam 40s | KENA |
| naik $12k -> $3.9k pas 58s (mepet) | KENA |
| naik $10.5k -> $3.5k di 95s | TIDAK (kelamaan) |
| naik cuma $8k lalu jatuh $3k | TIDAK |
| naik $11k lalu jatuh cuma $5.2k | TIDAK |
| $25k -> $2k dalam 12s | KENA |
| 1 sampel / kosong | TIDAK |

## Jebakan
- Pengecekan "patch sudah terpasang?" pakai substring pendek (`"pumpdump"`) GAMPANG
  salah positif -> task tidak pernah didaftarkan tapi skrip mengaku "sudah ada".
  Cek pakai penanda unik (`name="pumpdump"`) dan VERIFIKASI lewat log boot.
- Ambang jangan di-hardcode: simpan di config (`pumpdump_atas/bawah/detik/cek_sec`).
- Butuh >= 2 sampel; sampel pertama cuma jadi pembanding.
