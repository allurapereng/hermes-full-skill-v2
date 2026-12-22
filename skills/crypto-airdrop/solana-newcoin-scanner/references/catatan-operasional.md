## Catatan operasional
- Laporan berkala (5 menit) wajib memuat status mesin (solscan/tembak/analisa), jumlah koin baru, kandidat, hit, dan baris `BELUM`; jangan pernah mengirim "100%" satu tahap seolah seluruh pipeline selesai. Setiap temuan/hit dikabarkan ke chat seketika, bukan ditahan ke ringkasan.
- PM2 mungkin belum ada di VPS bersih: `npm install -g pm2` (node di
  `/root/.hermes/tools/node-*/bin`).
- `KIRIM_SEMUA`, `DEXPAID_MODE`, `PARALEL`, `MAX_UMUR_JAM` diatur lewat
  `config.json` atau `.env`.
- Biaya waktu nyata: coin dari telinga dorong (pumpfun) sampai notif ~4-11 detik;
  coin dari telinga polling (gecko/jupiter) bisa 50-150 detik karena jeda polling.

