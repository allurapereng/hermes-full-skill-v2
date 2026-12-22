# Corong 5 tahap antar-panel — satu pintu, satu telinga

Rantai panel Solana: sc (8080) → /analisa (8112) → /dexpaid (8111) → /belijual (8113).
Aturan induk: tidak ada double scan — kandidat mengalir MAJU lewat API, tidak pernah menyapu mundur DB hulu.

## 1. Buang di SUMBER, bukan sembunyi
- Gerbang hulu (akun-X ATAU website; audit ≥ `audit_min_lolos` dari kendali.json, fallback konstanta)
  dievaluasi saat koin MASUK. Di bawah ambang: hitung statistik (`dibuang_audit`), lalu `return` —
  TIDAK disimpan sebagai baris gugur-beralasan.
- Kenapa: baris gugur yang tersimpan tetap ikut jendela panel, sapu audit, dan poller harga.
  "Disembunyikan" tetap membebani server dan masih bisa bocor ke tampilan; "tidak pernah ada" tidak.
- Ada 3 lapis buang di panel induk (semua aktif): sumber (mesin), sapu (hasil sapu < ambang + jawaban
  cek ≥ 5 → `store.hapus_koin` HAPUS baris koin+hidup, bukan flag), tampil (lihat §3).

## 2. Downstream konsumsi API upstream, gagal-tutup
- Panel hilir mengambil whitelist mint via HTTP GET API hulu (header `User-Agent` wajib), bukan SELECT
  DB hulu — memutus ketergantungan skema dan menegaskan satu arah aliran.
- GAGAL-TUTUP: upstream tak terjangkau / jawaban tak terbaca → sapuan DITAHAN (balik daftar kosong +
  keterangan galat). Jangan pernah fallback ke sapuan sendiri — itu double job yang dilarang operator.

## 3. Saring di tempat angka TAMPIL dihitung
- Angka chip (audit, holder, dst.) dihitung ulang LIVE tiap render dari baris yang sudah digabung data
  hidup; kolom simpanan hanya snapshot saat masuk dan bisa beda (kolom 8, chip live 5–6). Filter yang
  membaca kolom simpanan pasti bocor — operator tetap melihat koin yang katanya sudah dibuang.
- Pasang buang di loop yang memasang chip, memakai angka yang SAMA dengan yang dirender, dan verifikasi
  lewat field payload (bukan kolom DB).

## 4. Stempel waktu per tahap
- Kolom `t_analisa, t_dexpaid, t_belijual` (REAL) di tabel `koin` DB induk. Helper
  `_pastikan_kolom_waktu()` (PRAGMA table_info + ALTER guarded) di SETIAP layanan yang menulis —
  migrasi store.py hanya jalan saat scanner restart; layanan lain butuh kolomnya sebelum itu.
- Tulis idempoten: `UPDATE koin SET kol=? WHERE mint=? AND COALESCE(kol,0)=0` + cache set in-process
  supaya siklus berikut tidak menulis ulang.
- Bawa rantai waktu lewat payload passthrough (`**k`) antar panel; lapisan terakhir merangkai teks
  durasi per koin sejak rilis (tahap yang belum terjadi tampil "—").
