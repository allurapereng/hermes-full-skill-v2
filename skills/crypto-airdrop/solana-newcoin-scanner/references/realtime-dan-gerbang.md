# Harga realtime, putusan yang tahan pangkas, dan gerbang scanner

## 1. Menurunkan umur data "live" tanpa melanggar kuota Dexscreener

Gejala: panel menulis `live 23,7 dtk` walau UI sudah polling tiap 1 detik. Penyebabnya
bukan UI — **pengambilan batch berjalan berurutan**, jadi satu putaran = 14 batch ×
(0,28 dtk gerbang + latensi) ≈ 20+ detik.

Resep yang terbukti (data 420 koin):

- Jalankan batch **paralel** (`ThreadPoolExecutor(max_workers=6)`) — gerbang global yang
  mengatur laju, bukan tidur di akhir putaran. Satu putaran turun ke ±2 dtk.
- Gerbang laju tetap satu pintu untuk SEMUA pemanggil (jalur cepat, `/api/cek`, analisa):
  jarak minimum 0,28 dtk ≈ 214 permintaan/menit, di bawah batas ±300.
- **Adaptif 429**: saat balasan 429, naikkan jeda gerbang (`jeda = min(1.5, jeda*1.8)`);
  setiap sukses turunkan perlahan (`max(0.28, jeda*0.85)`). Memaksa laju tetap = data kosong.
- **Gabung, jangan timpa**: `_KILAT["isi"].update(gab)`. Kalau satu batch gagal dan hasil
  ditimpa, koin dari batch lain ikut hilang lalu panel tampak kosong.
- Hasil ukur yang pantas dilaporkan: umur data rata-rata 1,1 dtk, maks 2,2 dtk.

Batas jujur: 1 detik untuk SEMUA koin mustahil dengan Dexscreener gratis (30 alamat per
permintaan, ±300/menit). Sub-detik hanya dengan feed berbayar (Helius/Geyser/Birdeye).
Jangan memalsukan angka umur supaya terlihat cepat.

Kuota itu **dibagi** dengan scanner utama (`pasar()` per koin baru). Setelah scanner
restart, pemanggilan melonjak dan panel ikut kena 429 — karena itu backoff adaptif wajib,
bukan opsional.

## 2. Putusan bahaya harus disimpan, bukan dihitung ulang

Snapshot mentah (`hidup`/`snap`) dipangkas. Kalau penilaian dihitung ulang tiap render,
koin yang jelas berbahaya **kehilangan bukti** dan badge-nya hilang setelah beberapa menit.

```sql
CREATE TABLE IF NOT EXISTS bahaya (mint TEXT PRIMARY KEY, detik REAL, mcap REAL, t REAL);
INSERT INTO bahaya VALUES (?,?,?,?)
  ON CONFLICT(mint) DO UPDATE SET
    detik=MIN(bahaya.detik, excluded.detik),
    mcap =CASE WHEN excluded.detik < bahaya.detik THEN excluded.mcap ELSE bahaya.mcap END,
    t    =CASE WHEN excluded.detik < bahaya.detik THEN excluded.t    ELSE bahaya.t    END;
```

Baca tabel ini SEBELUM menghitung ulang; detik terkecil menang. Backfill sekali dari
`hidup` lalu `snap` (`mcap >= ambang AND 0 <= t - t_rilis <= 60`).

## 3. Jangan menurunkan mcap awal rilis dari perubahan harga (h1)

`mcap_awal = mcap / (1 + h1/100)` **salah untuk koin yang migrasi pool**: h1 reset saat
pindah ke pumpswap, hasilnya koin bermcap awal 4,4 juta terbaca "naik 13.681%" dan
mcap awal palsu 38 ribu (lolos gerbang padahal seharusnya dibuang).

Urutan sumber yang benar:
1. mcap pada **snapshot pertama** koin itu (`hidup.mcap_awal`, atau baris `MIN(t)`).
2. mcap sekarang — **hanya** bila umur koin ≤ 120 detik.
3. tidak diketahui → jangan dihukum.

## 4. Urutan gerbang menentukan sebab yang terbaca

Gerbang murah dan menentukan (mcap awal, umur) ditaruh **sebelum** gerbang mahal/ketat
(audit). Kalau audit lebih dulu, koin yang lahir mahal "terbunuh" sebagai `audit_kurang`
dan sebab sebenarnya tidak pernah terlihat di statistik.

Gerbang yang menolak sebaiknya **disimpan** sebagai baris `sebab_gugur=<kode>` (bukan
`return` senyap) supaya bos bisa menghitung berapa yang dibuang, dan panel memetakan
kode itu ke label manusia (`mcap_awal_besar` → "mcap awal > $50K").

## 5. Jangan menutup koneksi DB bersama

`store.db()` adalah koneksi global proses. Memanggil `.close()` padanya dari fungsi bantu
mematikan seluruh scanner: `ProgrammingError: Cannot operate on a closed database` di
setiap penyimpanan berikutnya. Untuk pembacaan tambahan buka koneksi sendiri:

```python
sqlite3.connect(f"file:{cfg.DB_PATH}?mode=ro", uri=True, timeout=5)
```

## 6. Aturan tampilan yang dipakai bos

- `/belijual`: **hanya dua status** — BELI dan MENUNGGU. Tidak ada JUAL / JUAL SEBAGIAN /
  CUT LOSS; koin yang dulu divonis jual jadi `MENUNGGU (<alasan>)`. Filter "jual" diganti
  filter "bahaya" (kartu bahaya selalu merah, termasuk badge-nya).
  Ambang bahaya di panel ini: **$60.000 dalam 10 dtk pertama** (`AMBANG_INSTAN=60000`,
  `DETIK_INSTAN=10`, `DETIK_JENDELA=60` sebagai batas ukur snapshot). Kalau bagian BAHAYA
  di SKILL.md masih tertulis 70.000/60 dtk, angka itu sudah usang — pakai yang di sini.
- `/analisa`: koin berbahaya **tidak ditampilkan** (bukan sekadar ditandai) — buang bila
  mcap menembus $70.000 dalam 10 dtk pertama (batas ukur 60 dtk) atau mcap awal rilis >
  $50.000. Angka pembuangan ditampilkan di kaki halaman.
- Tabel: satu angka per metrik tanpa satuan panjang (`100%`, bukan bar + "100,0%"), kolom
  tanggal/jam panjang dibuang (cukup umur), dan lebar wadah dinaikkan sampai
  `scrollWidth == clientWidth` di 1280–1440 px — tanpa geser ke samping.
