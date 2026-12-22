# Provenance — penggabungan 4 skill

Skill ini menggabungkan dan menggantikan (versi lebih baik, satu alur berurutan):
1. `hx-peta-permukaan-api` — tahap permukaan + tabel path (sumber data-bot.my.id, MIT).
2. `hx-recon-subdomain-pasif` — tahap 1 (certspotter/hackertarget, MIT).
3. `hx-bucket-exposure` — tahap 4 (klasifikasi bucket, MIT).
4. `hx-peta-parameter-debug` — tahap 3 (baseline + sha, MIT).
Yang ditingkatkan: keempatnya digabung menjadi satu urutan dengan **kontrol negatif wajib di awal** yang dipakai ulang
oleh semua tahap, sehingga 200 SPA dan 404 palsu tertangkap otomatis; ditambah aturan jeda/rate dan pemisahan tegas
“kandidat vs bukti kerentanan”. Keempat skill lama diarsipkan, bukan dihapus.
