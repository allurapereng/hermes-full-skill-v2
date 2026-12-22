# SkyBoT & MPChecker — look-up objek dikenal

## SkyBoT (IMCCE) — cone search

`https://ssp.imcce.fr/webservices/skybot/api/conesearch.php`

| Hal | Nilai yang benar | Salah-nya begini |
|---|---|---|
| Epoch signature lama | `-ep <Julian Day>` = MJD + 2400000.5 | mengirim MJD mentah → semua objek meleset |
| Signature modern | `TIME=<ISO UTC>` + `RA`/`DEC` + `SR` dalam **derajat** | `SR` arcmin → kerucut 60x terlalu kecil |
| Observer | kode `W84` (DECam/NOIRLab) | kode kosong → ephemeris tak relevan |
| Batas magnitudo | `V<=24` (`-filter=0` tanpa filter) | batas terlalu terang → `known` hilang |

- **HTTP 204 No Content = kerucut kosong (tidak ada objek dikenal), BUKAN galat.** Body kosong membuat
  `json.load` melempar `Expecting value: line 1 column 1 (char 0)`. Perlakukan 204 sebagai hasil `[]`;
  tanpa penanganan ini, ratusan baris tampak "FAIL" padahal datanya bersih.
- Laju aman ~1 kueri/detik; kegagalan HTTP sesekali normal → ulangi baris itu, jangan hentikan seluruh run.
- Simpan hasil **seluruh daftar** ke satu JSON (`{id: {ok, nearest_arcsec, nearest_name, mjd, …}}`) supaya
  label bisa diaudit ulang tanpa kueri baru, dan tabel jarak-terdekat dapat diregenerasi untuk verifikasi.

## MPChecker — look-up satu posisi

Dua langkah, cookie dulu:

1. `GET https://minorplanetcenter.net/cgi-bin/checkmp.cgi` → simpan cookie sesi.
2. `POST https://minorplanetcenter.net/cgi-bin/mpcheck.cgi` dengan form posisi:
   `RA` = `hh mm ss.ss`, `Dec` = `+dd mm ss.s`, tanggal `yyyy/mm/dd.dd`, radius **5 arcmin**, `V<=24`, `oc=W84`.

- Kueri tunggal bisa > 60 s: beri timeout panjang dan **jangan** fan-out paralel ke MPC.
- Pakai hanya untuk klaim survivor yang perlu dikuatkan, bukan untuk seluruh daftar.
- Di kolektif bertipe Arecibo, look-up MPC boleh; **laporan/email ke MPC atau astronom dilarang**.

## Ambang & arti label

- Objek dikenal <= **10 arcsec** dari posisi pada epoch tengah baris → `known` (sebut `designation`).
- Konflik gerak bukan alasan ganti label di bawah aturan tertulis, tapi **wajib** dicatat di `reason`:
  contoh nyata — objek SkyBoT punya gerak -26.8/-6.7 arcsec/j sementara fit tracklet 13.2 arcsec/j
  (posisi cocok, gerak tidak) → tetap `known`, konflik disorot ke operator sebelum dilaporkan.
- Tanpa match dalam 10 arcsec → bukan `known`; nilai terdekat tetap dicatat sebagai bukti negatif
  (mis. "terdekat 171 arcsec") supaya klaim `unknown_*` punya jejak.
