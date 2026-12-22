# Satu Notif per Koin + Dobel Foto NAIK (perintah juragan muda 10 Okt 2026)

## Masalah yang diperbaiki

1. **Notif NAIK dobel** — koin yang naik dapat DUA pesan Telegram: foto + caption ringkas,
   lalu teks penuh menyusul. Bukti log: `[NAIK] notif ... SOLLY +40%` (20:05:51) lalu
   `[notif] gambar OK dari https://pump.fun/api/og/coin/7DqKq5...pump` (20:05:52).
   Akarnya di `panel._kirim_foto`: kalau teks > 1000 char, foto dikirim dengan caption
   DIPANGKAS lalu teks penuh dikirim LAGI sebagai pesan biasa.
2. **Scan bot jahat terlalu luas** — koin yang gugur gerbang (launchpad lain) ikut discan
   (contoh notif TUSD `0xa1301d44…7777`: `SEGERA · gugur gerbang (launchpad lain)`) →
   antrean panjang, buang waktu, notif bukan pada tempatnya.
3. **Notif layak beli belum bawa status aman/jahat** — belum satu pesan.

## Aturan yang berlaku sekarang

- **Scan jahat hanya 2 jalur:** koin **LULUS LAYAK BELI** dan koin **NAIK** (naik tidak
  layak beli). Koin gugur gerbang / pantau skor rendah TIDAK discan. Saklar balik:
  `config/sniper.json → jahat_scan_gugur = true`.
- **Sapu berkala (`_sweep_jahat`)**: sumber kandidat = `naik.aktif` (koin naik) +
  `_muat_lolos()` (layak beli). Sumber `pantau_scan` DIBUANG.
- **Notif NAIK = teks saja** (tanpa gambar) → tidak ada pasangan foto+teks.
- **Panel satu pesan**: caption kepanjangan → dipangkas TENGAH (kepala + ekor yang memuat
  baris verdict), TIDAK ada pesan kedua. Log: `[notif] caption dipangkas N->M char
  (satu pesan, tanpa dobel)`.
- **Notif LAYAK BELI (koin rilis) membawa semua verdict dalam satu pesan:**
  anti-rug (`_status_rug`) + scan jahat (`_status_jahat`).

## Cara pasang (urutan yang benar)

1. `_on_token`, kalau `v.passed`: **scan jahat dijalankan DULU**
   (`await asyncio.wait_for(self._cekJahatSegera(te, v, aman=False, label="layak beli",
   kembali=True), timeout=satu_notif_tunggu)`) → hasil masuk `self._js_hasil[mint]`.
2. Saring wajib RH/stonkfun (`_rh_saring_scan`) juga dijalankan di situ; kalau tidak lolos,
   notif layak DITAHAN (`[LAYAK-SKIP]`).
3. Baru `self.layak.daftar(te, v)` → `layak_beli.notif` meng-`extend`
   `bot._status_jahat(mint)` + `bot._status_rug(v)` → satu notif.
4. Notif AMAN terpisah dimatikan kalau scan sudah jalan (`if not _sudah_scan:`) — sisanya
   tetap jadi jaring pengaman saat scan timeout.

## Pitfall

- **Timeout `wait_for` membatalkan scan, tapi mint sudah masuk `_js_sudah`** → koin itu
  tidak akan discan lagi. Wajib `_js_sudah.discard(mint)` di blok `except`.
- **`_status_jahat` hanya mengembalikan baris kalau `_js_hasil[mint]` segar** (`umur` 900s).
  Kalau belum discan, kembalikan `[]` — jangan pernah menulis "aman" untuk koin yang belum
  diperiksa.
- **Verifikasi dobel jangan pakai kedekatan baris log** — pakai **kecocokan CA** antara baris
  `[NAIK] notif ... <prefix>...` dan URL foto `pump.fun/api/og/coin/<CA>`. Kedekatan baris
  memberi false positive (foto milik notif LAYAK koin lain).
- **`durasi` log**: periksa `date` dulu sebelum menyusun jendela waktu; jendela yang salah
  (masa depan) menghasilkan hitungan 0 dan bikin salah simpul "sudah beres".

## Dua label jalur notif (perintah juragan muda 10 Okt 2026)

Notif AMAN wajib ikut digabung, tapi barisnya menyebut JALUR-nya karena ada 2 label
berbeda di kepala notif:

| Kepala notif | Jalur | Baris AMAN hasil gabung |
|---|---|---|
| `💎 KOIN LAYAK BELI` | koin lolos filter layak beli | `✅ <b>AMAN - KOIN LOLOS LAYAK BELI</b> — pemegang, pembeli awal & fresh wallet bersih` |
| `📈 NAIK — TIDAK LAYAK BELI` | koin naik (>= ambang, mis. 30%) tapi tidak lolos layak beli | `✅ <b>AMAN — KOIN NAIK +NN% (TIDAK LAYAK BELI)</b> — …` |

- Kalau ada wallet jahat, baris ☠️ juga menyebut jalur: `💀 ADA WALLET JAHAT DI KOIN INI — KOIN LOLOS LAYAK BELI`.
- API: `_status_jahat(mint, umur=900.0, label="KOIN LOLOS LAYAK BELI")`. `label=""`
  mempertahankan teks lama `✅ scan aman — …` sebagai jaring pengaman.
- Notif NAIK merakit barisnya sendiri (bukan lewat `_status_jahat`) dan menyisipkan
  `naik_pct` asli dari data pantau → label selalu memuat persen kenaikannya.

## Tanda aman/jahat WAJIB ada di notif LAYAK BELI (10 Okt 2026)

GEJALA: operator tidak melihat tanda aman/jahat di notif 💎 KOIN LAYAK BELI.

AKAR MASALAH: scan jahat dijadwalkan hanya saat `v.passed` (lolos **gerbang beli**),
sedangkan notif layak beli dikirim untuk koin yang lolos **daftar layak beli** — dua
syarat yang BERBEDA. Koin yang masuk daftar layak tapi tidak lolos gerbang beli tidak
pernah discan. Bukti log: `[LAYAK] MASUK daftar: QUANTS` (20:21:15) tanpa satu pun
`[JAHAT-SEGERA] QUANTS`, lalu `[LAYAK] notif QUANTS` (20:21:17) tanpa baris tanda.

ATURAN PASANG (penting — jangan diulang salahnya):

- **Jalur BELI tidak boleh menunggu scan.** Di `_on_token` cukup
  `asyncio.create_task(self._cekJahatSegera(te, v, aman=False, label="koin lolos layak beli", kembali=True))`.
- **Jalur TAMPILAN yang menunggu.** Di `layak_beli.notif`, SEBELUM menyusun pesan:
  `await asyncio.wait_for(self.bot._cekJahatSegera(te, v, aman=False, label="koin lolos layak beli", kembali=True), timeout=cfg["satu_notif_tunggu"])` → baris tanda dijamin ada.
- Kalau hasilnya tetap kosong, tulis jujur `⚪ scan wallet jahat belum selesai — cek manual dulu`,
  JANGAN menulis "aman" untuk koin yang belum diperiksa.
- Notif AMAN terpisah dimatikan total (sudah digabung)

## Bunyi tanda (dipakai di kedua jalur)

```
✅ KOIN AMAN DARI WALLET JAHAT / BOT JAHAT — <JALUR> — pemegang, pembeli awal & fresh wallet bersih
☠️ KOIN TERINDIKASI ADA WALLET JAHAT / BOT JAHAT — <JALUR>
   <baris rincian per jalur: pemegang / pembeli paling awal / fresh wallet>
```

## Jejak bukti di log (untuk verifikasi cepat)

`[LAYAK] notif <SYM> · tanda ✅ AMAN DARI WALLET JAHAT · …` — baris log menyebut
status tanda yang BENAR-BENAR masuk ke pesan (`✅ AMAN…` / `☠️ TERINDIKASI…` / `BELUM SCAN`),
jadi tidak perlu menebak dari layar Telegram.

## Bukti verifikasi

- 7 notif NAIK sesudah perbaikan → **0 pasangan foto** (semua teks saja).
- `[JAHAT-SEGERA] gugur gerbang` → **0** sesudah `jahat_scan_gugur=false`.
- Uji baris verdict: bersih → `✅ scan aman — pemegang, pembeli awal & fresh wallet bersih`;
  jahat → `💀 ADA WALLET JAHAT DI KOIN INI` + rincian; `_status_rug` → `✅ koin sudah melewati
  indikasi anti-rug` / `🚨 INDIKASI RUG — <reason>`.
