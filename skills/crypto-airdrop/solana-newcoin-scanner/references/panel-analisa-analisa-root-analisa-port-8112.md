# Panel ANALISA (`/analisa`, /root/analisa, port 8112)

## Panel ANALISA (`/analisa`, /root/analisa, port 8112)

Bedah SEMUA koin hasil scan: bertahan ≥ ambang mcap, naik/turun, dan pola per kelompok.

- Sumber: tabel `koin` + **`hidup`** (deret waktu: `mint, t, mcap_usd, liq_usd, vol_usd, harga,
  mcap_awal`) — `hidup` dipakai untuk awal → puncak → akhir, `koin` untuk audit/bonding/rilis.
  Buka DB read-only (`file:...?mode=ro`) supaya tidak bertabrakan dengan scanner/panel.
- **mcap "kini" WAJIB live Dexscreener**: `GET /latest/dex/tokens/<csv>` **maks 30 alamat per
  panggilan** (250 koin ≈ 9 permintaan). Ambil `marketCap` (fallback `fdv`), pilih pair dengan
  likuiditas terbesar per base address. Kalau tidak ada pair, pakai snapshot terakhir dan
  tandai sumbernya — jangan campur tanpa label.
- **Jendela data pendek = batasan yang harus DITAMPILKAN.** Scanner memangkas riwayat (terukur
  ~23 menit), jadi "bertahan" berarti bertahan dalam jendela itu. Cetak `data_mulai → data_akhir`
  + jumlah menit di kaki halaman, dan jangan pernah menyebutnya performa harian.
- **`bonding` NULL ≠ 0%.** Mengubah null jadi 0 menciptakan kelompok "bonding 0%" palsu dengan
  angka bertahan tinggi. Simpan None, beri label "tidak terukur", dan tampilkan "—" di UI.
- Analisa kelompok = bucket audit / bonding / DEX PAID vs gratis / holders, masing-masing berisi
  n, %bertahan, %naik, median Δ; kalimat kesimpulan dihasilkan dari angka itu (bukan opini).
  Sertakan catatan sampel kecil — jangan menyimpulkan tren dari bucket berisi 2 koin.
- Panel UI (permintaan operator): **tema putih**, kartu statistik, tab "daftar koin" +
  "analisa kelompok", filter cepat (≥ambang / naik / semua), dan **chip CA di bawah nama koin
  yang diklik = tersalin** (jalur `execCommand('copy')` + toast; `navigator.clipboard` tidak ada
  di `http://`).

## Jendela 4 jam + mcap minimum $5.000 (aturan operator)

Panel ini punya dua saringan masuk yang tidak boleh dilonggarkan tanpa perintah baru:

- `UMUR_MAKS_MENIT = 240` — hanya koin rilis ≤ 4 jam. Jangan biarkan nilai lama `100000`.
- `MCAP_MIN = 5000` — buang koin dengan mcap kini di bawah $5.000. Cek dilakukan **setelah**
  `sekarang` dihitung dan **sebelum** audit/status; koin yang belum punya harga live memakai
  fallback `_angka(k["mcap_usd"])`, kalau tidak filter membuang koin yang sebenarnya valid dan
  panel tampak kosong padahal DB berisi.

Verifikasi filter dari API, bukan dari tampilan: `max(umur_menit) <= 240` dan `min(mcap_kini) >= 5000`.

## Sumber data basi: riwayat 3 hari tidak boleh menang atas scanner

`riwayat.db` dipilih lebih dulu karena tahan pemangkasan, tetapi berkasnya bisa berhenti berhari-hari.
Sebelum dipakai, hitung `max(t0)` dari `seri`; jika lebih tua dari 3600 detik, kosongkan `koin/seri/
pertama/terakhir` dan lanjut ke jalur scanner. Tanpa ini, semua koin baru berumur "berhari-hari" dan
terbuang oleh jendela 4 jam sementara DB `solscan.db` berisi data segar.

## Sambungan daftar pilih ke UI (tiga titik, semua wajib)

1. `/api/data` meneruskan `pilih`, `pilih_skor`, `pilih_alasan`.
2. `rincian.sort` memakai kunci `(-(pilih or 0), -(mcap_kini or 0))`.
3. UI: tombol filter `layak` (`x.pilih > 0`), pil `LAYAK BELI`/`PANTAU`, dan sort pilih di atas
   setelah filter. Default `modeSaring` harus `'semua'`; default `'tampil'` menyembunyikan koin
   yang belum memenuhi gate tampil sehingga daftar pilih tidak kelihatan.

Tabel lebar wajib `#panelKoin{overflow-x:auto}` + `table{min-width:980px}`; tanpa itu halaman
luber 257 px di 1440. Koin dengan holder 0 tetapi umur ≤ 5 menit tetap boleh masuk PANTAU —
hitung holder belum sampai, bukan alasan membuang koin baru.

