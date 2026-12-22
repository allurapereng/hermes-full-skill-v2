# Grup Telegram sepi + label LAYAK BELI KUAT (hoodsniper, 10 Okt 2026)

## "Notif grup sepi" = Telegram MEMBEKUKAN antrean, bukan bot/telinga mati

Gejala: grup tidak menerima notif berjam-jam, padahal bot online dan tetap
bikin notif (log `[LAYAK] notif ...` tetap nulis).

Diagnosa berurutan (jangan langsung curiga telinga):
1. `grep 'kena batas Telegram\|laju penuh' logs/out.log | tail` —
   kalau ada `antrean DIAM 7642s` dst, itu Telegram flood control.
2. `grep -o '^\S*T[0-9:]*: \[LAYAK\] notif' logs/out.log | cut -c1-13 | sort | uniq -c`
   — hitung notif/jam. ±299 notif/hari + 12/menit = PASTI kena beku.
3. Tes jalur kirim: `sendMessage` ke `notif_chat_id` pakai BOT_TOKEN dari `.env`.
   `ok:true` + message_id = jalur normal, jadi masalahnya volume/antrean.
4. Cek telinga: `[ear:pumpfun] ... 0 error`, `[ear:gecko] ... 0 galat`.
   Telinga sehat + grup sepi = beku antrean, bukan kerusakan.

Kenapa beku bisa berjam-jam: worker lama cuma nunggu 30s lalu nembak lagi,
jadi retry_after panjang (7642s) MOLOR tiap percobaan.

## Fix yang dipasang (sniper/panel.py + config/sniper.json)

| Kunci | Nilai | Fungsi |
|---|---|---|
| `notif_maks_per_menit` | 12 → 4 | token bucket `_jaga_laju()` |
| `notif_umur_maks_sec` | 150 | worker BUANG notif lebih tua dari ini |
| `notif_antre_maks` | 60 | antrean penuh → item TERTUA dibuang |

Item antrean jadi 4-tuple `(teks, kb, foto, ts)`; worker harus toleran item
lama 3-tuple (pakai `len(_it) > 3`). Aturan praktis: notif koin yang sudah
lampau TIDAK BERGUNA — membuangnya bukan kehilangan, malah mencegah beku.

### Kambuh saat setelan "TANPA DELAY/LIMIT" dinyalakan (pelajaran keras)

Setelah operator minta notif tanpa pelambat (`notif_umur_maks_sec=0`,
`notif_antre_maks=100000`, `notif_maks_per_menit` kosong → kode pakai 12/menit),
beku BALIK LEBIH PARAH: 433 kali kena batas, retry_after sampai **7.770 detik
(2 jam 9 menit)**, grup diam 02:00-08:56 sementara bot + telinga + scan normal.
Tiga sebab, semuanya bisa dicegah:

1. **`notif_umur_maks_sec=0` = antrean basi disemprotkan setelah beku.** Semua notif
yang numpuk 6 jam dikirim begitu bantasannya lewat → jam 09 grup kebanjiran notif
koin yang sudah mati. Gejala di mata operator: "sepi lama terus aneh". Setel
kedaluwarsa (150-300s) — itu BUKAN "limit", itu buang sampah.
2. **Satu gelombang kirim setelah beku memicu hukuman BARU.** Hitungan beku
per jam (108-110/jam) = siklus "bebas → semprot antrean → 429 baru → beku lagi".
Setelah `_flood_sampai` lewat, naikkan laju PELAN (1 pesan/3 detik beberapa menit)
sebelum kembali normal; jangan langsung kuras antrean.
3. **Jalur unggah gambar masih dipanggil walau `notif_gambar=false`.**
Gejala di log: `[notif] foto(unggah) error: NameError` + `kandidat gambar gagal`.
Upload media bikin flood control Telegram jauh lebih galak → buang panggilan
jalurnya, jangan cuma matikan saklarnya.

Catatan laju: pemakaian normal cuma **1-3 pesan/menit** (57 notif dalam 2 jam),
jadi pembatas 12/menit bukan penyebab beku — JANGAN salah sasaran menurunkan
pembatas sementara akar masalahnya antrean basi + upload media.

## Label LAYAK BELI KUAT (REVISI — 3 syarat wajib)

| Versi | Syarat |
|---|---|
| lama | X > 7 hari + liq > $3k + pemegang > 60 (dari studi 1.344 koin) |
| **sekarang** | **liq > $1.490** + **lolos scan anti-rug** + **lolos scan wallet jahat** |

Baseline studi lama (kenapa angkanya dulu begitu): baseline "pernah naik ≥2x" cuma
3,3%; X > 7 hari → 14,7% (n=34), liq > $3k → 11,4% (n=35), pemegang > 60 → 13,0%
(n=23), skor koin tinggi TIDAK berguna. Data ini masih berlaku sebagai konteks, tapi
**syarat label sekarang ditentukan perintah operator**, bukan studi: umur X &
jumlah pemegang cuma jadi keterangan, BUKAN penentu.

Kunci config: `layak_kuat` (saklar) + `layak_kuat_liq_usd` (1490). Kunci lama
`layak_kuat_x_hari`/`layak_kuat_pemegang` DIBUANG dari config — kunci mati yang
kelihatan aktif itu cuma nyesatin operator berikutnya.

### Aturan implementasi yang WAJIB dipegang

1. **Hitung label SETELAH kedua scan jalan, bukan sebelum.** Dua dari tiga syarat
   (lolos anti-rug, lolos scan wallet jahat) baru punya hasil SETELAH blok scan di
   `notif()` — anti-rug dari `v.gates["g6_antirug"]`, jahat dari cache
   `bot._js_hasil[mint] = (ts, kena, kap)`. Nilai label sebelum baris itu = label
   cuma baca syarat liq, sisanya bohong.
2. **Baca putusan dari SUMBER yang sama dengan baris notifnya.** Anti-rug:
   `gates.g6_antirug["ok"]` (persis yang dipakai `_status_rug`). Jahat:
   `_js_hasil[mint][1]` (persis yang dipakai `_status_jahat`). Kalau label punya
   sumber sendiri, suatu hari baris notif bisa bilang "INDIKASI RUG" sementara
   banner di atasnya bilang "KUAT".
3. **Belum selesai / None = BELUM lolos (fail-closed).** Cache jahat kosong, gate
   anti-rug nggak ada, atau fieldnya tak terbaca → TIDAK dilabeli KUAT. Jangan
   pernah anggap "belum diperiksa" sebagai "lolos".
4. **Anti-rug yang TIDAK PERNAH JALAN bukan "lolos".** `gates/__init__.py` menulis
   `g6_antirug = {"ok": True, "reason": "gerbang dasar belum lolos"}` saat gerbang
   dasar belum lolos (nilainya default-True, jangan tertipu `ok`). Penjaga:
   ```python
   if str(g.get("reason") or "") == "gerbang dasar belum lolos":
       return False
   ```
5. **Banner disisipkan di posisi, bukan sekadar di-append.** Label sekarang dihitung
   di akhir `notif()`, sedangkan tempat visualnya di ATAS (setelah judul + baris
   kosong, sebelum nama koin): `b.insert(2, banner)`.
6. **Log wajib menyebut SEBAB saat bukan KUAT** — `(bukan KUAT: liq $1.400 · rug ok ·
   jahat ok)` — biar operator bisa audit sendiri tanpa baca kode.

### Cara mengujinya (yang benar-benar menangkap bug)

Uji dua lapis (`tools/uji_kuat.py`, 23/23 lulus): (1) unit `_kuat()` di semua batas
(1490 tepat = BUKAN, 1489, 1491) + bukti syarat lama (umur X 1 hari, pemegang 3)
sudah tidak berpengaruh; (2) **jalankan `notif()` ASLI** dengan `_angka`/`_pemegang`/
`_cekJahatSegera`/`_notif` di-stub — impor `Orchestrator` asli buat
`_status_rug`/`_status_jahat` supaya yang diuji bukan tiruan. Lapis 2 ini yang
menangkap kelas error "variabel `_kuat` dipakai sebelum dihitung" (gejala: notif
gagal total / label hilang) yang gampang lahir dari memindah blok.

Murni TAMPILAN: gerbang beli TIDAK disentuh — label KUAT tidak menambah/mengurangi
koin yang dibeli. Kalau operator mau label ini jadi filter BELI, itu perubahan
gerbang dan harus diminta eksplisit.

## PITFALL alat analisis candle GeckoTerminal

`ohlcv/minute?limit=120&before_timestamp=created+60000` (= +16,7 jam)
cuma mengembalikan jendela SISA 2 JAM terakhir, bukan 120 menit pertama →
spike peluncuran KELEWAT dan puncak jadi palsu rendah (LOORD: GT 1,46x vs
rekaman DexScreener sendiri 2,91x). Pakai **`limit=1000`** → jendela = seluruh
umur koin sejak rilis (terbukti n_candle 137-289, bentang 977-989 menit).
GT hanya menulis candle saat ADA transaksi → koin yang mati setelah ~1 jam
history-nya pendek itu wajar, bukan error. Sweep GT realistis ≈4-6 panggilan/
menit/IP; dua proses sweep barengan = rebutan kuota dan 429 palsu.
