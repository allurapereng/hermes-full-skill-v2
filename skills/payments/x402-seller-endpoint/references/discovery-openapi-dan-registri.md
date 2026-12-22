# Penemuan lewat OpenAPI — kontrak pemeriksa (x402scan) dan cara memenuhinya

Sumber aturan: `x402scan.com/openapi.json` (15 path), `discovery/spec.md`, `discovery/architecture.md`,
`llms.txt`, `sitemap.xml` (1.045 URL: 1.000 `/server/<host>` + 33 `/facilitator/*`). Yang di bawah ini
adalah kontraknya, bukan ringkasan pemasaran.

## Urutan prioritas discovery

1. **`/openapi.json`** — sumber utama. Katalog besar menemukan rute lewat berkas ini di AKAR origin.
2. **Tantangan 402 runtime** — cadangan bila OpenAPI tidak ada/rusak.
3. Manifest `/.well-known/x402.json` — dibaca sebagian crawler saja; **tidak menggantikan** OpenAPI.

Konsekuensi: menaruh spec hanya di `/x402/openapi.json` membuat crawler yang berpangkal di akar melihat nol.
Tulis di DUA jalur (akar + prefix) dan bangun spec itu **dari katalog**, bukan daftar tangan.

## Empat kelas operasi (penentu apakah rute diprobe)

| Kelas | Penanda | Perilaku pemeriksa |
|---|---|---|
| Berbayar | `x-payment-info` + `responses.402` | diprobe: harus 402 |
| Beridentitas (SIWX) | `security: [{siwx: []}]` + `securitySchemes.siwx` | diprobe sebagai auth, tanpa uang |
| Gratis | `security: []` dan TANPA `x-payment-info` | **tidak diprobe** — salah menandai = "No 402 challenge" |
| Tak terklasifikasi | tidak ada ketiganya | diprobe lalu gagal |

## Field wajib

Akar: `openapi`, `info.title`, `info.version`, **`info.x-guidance`** (cara bayar untuk agen),
`info.contact.email` (verifikasi kepemilikan + kontak pembeli), `paths`.

Per operasi berbayar:

```json
"x-payment-info": {
  "price": {"mode": "fixed", "currency": "USD", "amount": "0.003000"},
  "protocols": [{"x402": {}}]
}
```

`mode: dynamic` memakai `min`/`max` (bukan `amount`). Tanpa blok ini → **`No Payment Modes Detected`**
dan rute tidak pernah dianggap berbayar walau 402-nya benar.

## Dua skala jumlah uang — paling sering tertukar

- OpenAPI `price.amount` = **dolar desimal** (`"0.003000"`).
- Runtime `accepts[].amount` / `maxAmountRequired` = **satuan atomik token** (USDC 6 desimal → `"3000"`).

Menaruh atomik di OpenAPI atau desimal di runtime = `Malformed Runtime Amount`.

## Kode gagal + sebab + perbaikan

| Kode | Sebab | Perbaikan |
|---|---|---|
| `Not Found` | tak ada `/openapi.json` di akar | terbitkan spec dari katalog |
| `No Payment Modes Detected` | `x-payment-info` absen di semua operasi | tambahkan per operasi berbayar |
| `Input/Output Schema Missing` | `extensions.bazaar` tanpa `info.input.queryParams` / `info.output.example` | lihat bentuk kanonik bazaar di `audit-mppscan-dan-bazaar.md` |
| `Expected 402, got 400` | validasi parameter jalan SEBELUM gerbang bayar | pindahkan gerbang 402 ke baris paling awal handler; buktikan dengan memanggil tanpa parameter dan tanpa bayar |
| `Malformed Runtime Amount` | skala uang tertukar | desimal di OpenAPI, atomik di runtime |
| `No 402 challenge` | endpoint gratis tak bertanda `security: []` | tandai gratis, jangan beri `x-payment-info` |
| temuan tetap ada padahal endpoint benar | pemeriksa memakai spec yang lebih lama | regenerasi + unggah ULANG ke akar, lalu ukur dengan cache-buster |

## Audit diri (wajib sebelum mendaftar ke pintu mana pun)

```bash
curl -s "https://<origin>/openapi.json?cb=$(date +%s)" -o /tmp/oa.json
python3 - <<'PY'
import json; d=json.load(open('/tmp/oa.json')); p=d['paths']
berbayar=[k for k,v in p.items() if any('x-payment-info' in (m or {}) for m in v.values())]
n402=[k for k,v in p.items() if any('402' in ((m or {}).get('responses') or {}) for m in v.values())]
gratis=[k for k,v in p.items() if any((m or {}).get('security')==[] for m in v.values())]
print('paths',len(p),'| x-payment-info',len(berbayar),'| 402',len(n402),'| gratis',len(gratis),
      '| x-guidance',bool(d['info'].get('x-guidance')))
print('berbayar tanpa x-payment-info:', [k for k in n402 if k not in berbayar][:10])
PY
```

Target: setiap operasi ber-`responses.402` punya `x-payment-info`, dan SETIAP rute gratis bertanda
`security: []`. Selisih di dua daftar itu adalah daftar kerja, bukan opini.

## Panen ilmu dari pemeriksa (pola yang bisa ditiru)

- Explorer + registri + API berbayar sendiri: pendapatan utama dari **data**, bukan dari listing.
- Halaman per-server (`/server/<host>`) adalah mesin trafik organik — ratusan/ribuan URL terindeks.
- Registri ditulis lewat API dengan tanda tangan dompet (SIWX), bukan formulir: `POST /api/x402/registry/register-origin {origin}`,
  `POST /api/x402/registry/register {url}`.
- API baca mereka berbayar $0,01–0,02/panggilan; read = `X-Payment`, write = SIWX gratis.

## Basis arsitektur yang mereka tulis sendiri

**Thin proxy**: pembayaran, identitas wallet, otorisasi per-wallet, rate-limit, dan dokumen discovery
dipegang lapisan proxy; backend tetap memegang logika bisnis. Ini pembenaran pola "origin di VPS + cermin
di hosting" — lihat `arsitektur-origin-dan-cermin.md`.

## Registrasi SIWX ke registri x402scan — resep yang bekerja

Endpoint: `POST https://www.x402scan.com/api/x402/registry/register-origin`, body `{"origin":"https://<host>"}`.
Ada juga `POST /api/x402/registry/register {url}` untuk satu resource.

1. **Tarik tantangan.** Tanpa header, balasan `402` memuat `extensions["sign-in-with-x"].info`:
   `{domain, uri, version, chainId, type:"eip191", nonce, issuedAt, expirationTime}`.
   Header yang diminta dideklarasikan di `components.securitySchemes.siwx` = apiKey di header **`SIGN-IN-WITH-X`**.
2. **Susun pesan CAIP-122** (EIP-4361-like), urutan baris mengikat:

   ```
   <domain> wants you to sign in with your Ethereum account:
   <alamat checksum>

   <statement>

   URI: <uri>
   Version: <version>
   Chain ID: 8453
   Nonce: <nonce>
   Issued At: <issuedAt>
   Expiration Time: <expirationTime>
   ```

3. **Tanda tangan EIP-191** (`personal_sign` atas teks itu) memakai dompet `payTo`; hasil heksa `0x…`.
4. **Kirim ulang** dengan `SIGN-IN-WITH-X: <base64(json)>`; JSON-nya = field `info` + `address` + `statement` +
   `expirationTime` + `signature`. **JSON polos (tanpa base64) dijawab `siwx_malformed`** — ini yang paling sering
   menghabiskan percobaan. Nonce sekali pakai, jadi tiap percobaan harus menarik tantangan baru.
5. **Baca hitungannya**, bukan `success` saja:
   `{success, registered, public, apiKey, failed, skipped, deprecated, total, source}`.
   `registered` = rute berbayar yang diterima; `public` = rute `security: []`; `skipped`+`deprecated` besar berarti
   spec masih memuat path hantu (mis. `/x402/demo/*`, atau rute yang sama di dua prefix) — bangun ulang spec dari
   katalog (berbayar + `security: []` saja), unggah, lalu daftar ulang: hasil yang sehat `failed 0`, `skipped ≤ 1`.
6. **Verifikasi di sisi mereka**: halaman publik `https://www.x402scan.com/server/<host>` harus 200 dan memuat host
   kita. Halaman itu SPA (nama alat dihidrasi JS), jadi bukti yang sah = status + ukuran + jumlah kemunculan host,
   bukan grep nama rute di HTML.

Alat siap pakai: `/root/x402-vps/siwx_daftar.py` (mencoba json → base64 → base64url, menyimpan bukti ke
`siwx-hasil.json`). Kunci dompet dari berkas 0600, jangan dari argv.

## Registrasi per RESOURCE — yang menentukan rute benar-benar terindeks

`register-origin` mendaftarkan origin + spec; `POST /api/x402/registry/register {"url": "<rute>"}` mendaftarkan SATU
resource. Origin yang sudah terdaftar **tidak** membuat rutenya muncul satu per satu — keduanya dijalankan.

Alur per resource (dua round-trip, tanpa jalan pintas):

1. `POST register {url}` TANPA header → 402 berisi `extensions["sign-in-with-x"].info` (nonce baru).
2. Susun pesan CAIP-122, tanda tangan EIP-191 dengan dompet `payTo`, kirim ulang dengan `SIGN-IN-WITH-X: base64(json)`.
3. `200` → catat `{url, ok:true}` di jsonl; `siwx_nonce_used` = header dipakai dua kali (tanda tangan harus ditarik
   ulang per resource); `siwx_invalid_signature` = transien pada worker paralel → ulangi sekuensial.

Kecepatan, retry, dan verifikasi:

- Sekuensial ≈13 dtk/resource (tantangan + kirim + jeda sopan). **4 worker paralel** menyelesaikan 64 resource ≈4 menit;
  jangan dinaikkan lebih jauh — registri membalas lambat lewat proxy.
- Kumpulkan yang gagal lalu ulangi SATU per satu dengan tantangan baru: semua `invalid_signature` lolos pada percobaan
  kedua, sementara entri yang memang bukan endpoint (berkas statis) gagal selamanya.
- **Baca-balik resmi berbayar:** `GET /api/x402/registry/origin?url=<origin>` membalas `402` badan kosong, jadi bukan
  bukti. Bukti = URL unik ber-`ok` di jsonl lokal dibandingkan jumlah slug katalog + satu `/server/<host>` yang `200`.
- Sesudah katalog berubah, daftar ulang origin dan tuntut `skipped 0` dengan `registered` = jumlah rute berbayar;
  `deprecated` besar hanya berarti path lama dipensiunkan (normal setelah spec dirampingkan).
- **Gerbang sebelum menyusun spec:** uji setiap slug dan pertahankan hanya `200`/`402`. Satu "produk" yang berkasnya
  tidak ada membuat `x-payment-info` menunjuk 404: registri menolaknya, `skipped` naik, halaman publik memuat rute mati.

## Halaman server sendiri (meniru mesin trafik mereka)

Struktur yang terbukti: `/p/<slug>.html` (judul, kategori, harga, latensi terukur, satu `curl` siap tempel,
penjelasan 402 singkat, tautan ke server page) + `/server/<host>.html` (ringkasan: jumlah resource, jaringan,
fasilitator, median/p90, tautan manifest & openapi & sampel gratis; tabel semua alat) + `/server/index.html` +
`sitemap.xml` (beranda + tiap halaman) + `robots.txt` berisi baris `Sitemap:`.

Dua jebakan yang sudah menggigit:

- **Timer perapian tidak menyalin direktori baru.** Unit systemd yang `ExecStart`-nya generator dan `ExecStartPost`
  hanya `cp index.html` akan membuat `/p/*` dan `/server/*` basi/hilang tiap putaran. Tambahkan drop-in
  (`/etc/systemd/system/<unit>.d/override.conf`) dengan `cp -a <out>/p/. <docroot>/p/` dan serupa untuk `server/` +
  sitemap/robots, `daemon-reload`, restart, lalu buktikan `Result=success` dan halaman tetap 200 sesudahnya.
- **`pre` tanpa `pre-wrap` memotong perintah `curl`** di halaman alat (teks panjang + `overflow:auto` terlihat
  terpotong walau datanya utuh). Pakai `white-space:pre-wrap; word-break:break-all` untuk blok kode satu-baris.

Bukti wajib sebelum melapor: tiap jenis halaman `200` + ukuran, jumlah `<tr>` di server page = jumlah alat + 1,
jumlah tautan `/p/` = jumlah alat, jumlah `<loc>` di sitemap, dan luber horizontal 0 px di 1440 & 390.
