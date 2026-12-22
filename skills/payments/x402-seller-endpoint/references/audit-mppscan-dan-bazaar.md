# Audit MPPScan/Bazaar — kode temuan, sebab, dan perbaikannya

Hasil akhir 2026-12-15: **registrasi 36/36 `failed: 0`, audit `BERSIH — 0 TEMUAN`** (sebelumnya
4 kode × 34 endpoint). Ini peta jalan dari temuan ke sebab ke perbaikan.

## BENTUK KANONIK extensions.bazaar (WAJIB, jangan dikarang)
Sumber: `x402-foundation/x402` → `specs/extensions/bazaar.md` + implementasi rujukan Go
`go/extensions/bazaar/resource_service.go`. Bentuk yang dipakai di akar 402, di header
`PAYMENT-REQUIRED`, dan di tiap `accepts[i].extensions`:

```json
{"bazaar": {
  "info": {
    "input": {"type": "http", "method": "GET", "queryParams": {"chain": "contoh"}},
    "output": {"type": "json", "example": {"ok": true}}
  },
  "schema": {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "required": ["input"],
    "properties": {
      "input": {"type": "object", "properties": {
          "type": {"type": "string", "const": "http"},
          "method": {"type": "string", "enum": ["GET"]},
          "queryParams": {"type": "object", "properties": {"chain": {"type": "string"}}},
          "schema": {"type": "object"}},
        "required": ["type", "method"], "additionalProperties": false},
      "output": {"type": "object", "properties": {
          "type": {"type": "string"}, "example": {"type": "object"}},
        "required": ["type"]}
    }
  }
}}
```

ENAM kesalahan yang membuat validator menandai `SCHEMA_INPUT_MISSING` / `SCHEMA_OUTPUT_MISSING`:
1. `schema.properties.output.properties` diisi `{ok,paid,result}` — harus **selubung `{type, example}`**.
2. `schema.properties.input.properties` diisi nama parameter endpoint — harus **selubung
   `{type, method, queryParams, schema}`**.
3. `schema.required` diisi `["input","output"]` — harus **`["input"]`** saja.
4. `info.input.queryParams` berupa LARIK objek `[{name,in,required,schema}]` — harus **PETA nama→contoh**.
5. `info.output` diisi seluruh blok `$OUT` (input+output sekaligus) — harus blok output saja.
6. `info.output.example` diisi **selubung** `{type, example:{…}}` lagi — harus **DATA-nya saja**.

## `info.output.example` harus DATA, bukan selubung (pembeda "bisa dibandingkan" vs `nothing_to_compare`)
Katalog penilai membandingkan jawaban yang benar-benar keluar dari endpoint dengan contoh yang kita
terbitkan; **tanpa contoh berupa data, verdict-nya tetap `nothing_to_compare` walau pembayaran delivered**.
Bentuk salah yang paling mudah lolos: pustaka bersama menerima blok lama `output = {type, example:{…}}`
lalu membungkusnya sekali lagi → `info.output.example` berisi amplop, bukan angka/field jawaban. Karena
fungsi bersama dipakai SEMUA rute, satu cacat membungkus banyak endpoint sekaligus (terukur 21 dari 41).
- Obat di pustaka bersama: sebelum menulis, **buka satu tingkat** bila `example` masih berbentuk amplop:
  `if (is_array($ex) && isset($ex['example'], $ex['type']) && count($ex) <= 3) { $ex = $ex['example']; }`.
- Verifikasi: tarik 402 setiap rute dan pastikan `info.output.example` memuat field jawaban asli
  (mis. `ok`, `result`, angka), BUKAN kunci `type`/`example`; hitung bersih vs terbungkus sebelum/sesudah
  (target: 0 terbungkus dari seluruh rute, termasuk berkas mandiri seperti `preflight.php`/`probe.php`).
- Sisi pembelinya: rute yang **pembelian scout terakhirnya gagal** ditandai mati di indeks — jadi cacat
  listing bukan sekadar nilai turun, ia memutus pembeli otomatis yang datang tiap pekan.

## Kode temuan → sebab → perbaikan
| Kode | Sebab nyata | Perbaikan |
|---|---|---|
| `MPP_CHALLENGE_RECIPIENT_MISSING` (`WWW-Authenticate[0].request.recipient`) | TEPI gagal `fetch` ke origin → membangun tantangan tanpa harga/penerima; pada HEAD body kosong jadi selalu kosong | tepi: 3 strategi berurutan (`fetch` → `node:https` dengan `ciphers DEFAULT@SECLEVEL=1` + `family 4` + ALPN http/1.1 → http polos) + **GET ulang bila kuotasi kosong**; tandai jalur yang dipakai di header `x-tepi-cara` |
| `SCHEMA_INPUT_MISSING` · `SCHEMA_OUTPUT_MISSING` · `L3_INPUT_SCHEMA_MISSING` | bentuk bazaar dikarang sendiri | pakai bentuk kanonik di atas, di SATU fungsi bersama (`x402_bazaar`) supaya 34 rute ikut |
| sisa 2 endpoint (`preflight.php`, `probe.php`) | keduanya MANDIRI (tidak memakai lib bersama) → masih bentuk lama | tambal fungsi `skema_bazaar()` di kedua berkas itu |

## Pendaftaran gagal / hanya sebagian (`total: 17` padahal kita punya 36)
Sebab: auditor membaca manifest **dari tepi** (`openapi.json` yang disajikan Vercel = berkas di repo tepi),
bukan dari hosting. `gen_openapi.py` mengambil spec dari **akar dokumen** `https://data-bot.my.id/openapi.json`,
sedangkan berkas baru kita berada di `/x402/openapi.json` → tepi tetap memakai versi lama 17 path.
Perbaikan: unggah openapi.json ke AKAR dokumen juga, jalankan `gen_openapi.py --terbit`, terbitkan tepi.
Gejala pendamping: 500 intermiten pada `/api/mpp/register` = pembatasan sementara bila kita mengetuk
berulang — **satu ketukan bersih per ~45 menit**, jangan dihajar.

## Perintah pemeriksa
- `curl -s https://data-bot.my.id/x402/<rute> | json` → cek `extensions.bazaar.schema`
- `curl -sI` → cek `WWW-Authenticate`; **dekode `request`** (base64url) dan pastikan `recipient` tidak kosong
- registrasi + hitung temuan per endpoint (perhatikan field `path` di tiap warning)

## JEBAKAN BERBAHAYA: salinan lokal pustaka bisa BASI
`lib-x402.php` lokal pernah ketinggalan (12.717 B) dibanding yang HIDUP di hosting (15.951 B yang
sudah memuat HMAC MPP + penanda sekali-pakai atomis). Mengunggah dari salinan lokal = **menghapus
pengaman pelunasan**. Aturan: tarik dulu berkas hidup (`mcp_full.py baca`), jadikan itu sumber otoritatif,
baru tambal. Cek penanda: `grep -c hash_hmac` dan `grep -c mpp-terpakai`.

## Jebakan lain yang sudah kena
- Jalur tolak sekali-pakai memakai `$rv1/$rv2` SEBELUM didefinisikan → tantangan penolakan berisi
  `accepts: [null,null]`. Bangun `$rv1/$rv2` di awal fungsi gerbang.
- Alat uji pembeli yang mengurai CETAKAN (dipotong 500 char) selalu melaporkan gagal padahal 200;
  impor modulnya dan baca `body` penuh.
- `eth_account` menolak alamat non-checksum → `to_checksum_address()` sebelum menandatangani.

## Diagnosa "kenapa tidak ada yang beli" (17 Des 2026, terukur)

- **IP VPS sendiri diblok Imunify** di domain hosting: semua URL balas HTML `One moment, please...` (200, ~12 KB).
  Pembeli TIDAK terblokir (PayAI-Bazaar 3.633 permintaan & Market402SelfTest sampai). Semua uji endpoint sendiri
  WAJIB lewat proxy (`socks5h://...@89.42.82.181:12323`), jangan simpulkan endpoint rusak dari curl VPS.
- **Corong**: 38.907 baris log → 23.649 `402` dari 307 IP, tapi pembayaran luar hanya 21 tx (12+5+4); 299 "bayar"
  lain milik kita (`x402-buyer/1.0`). Mayoritas lalu lintas = pengindeks (python-httpx, mpp-front, PayAI-Bazaar,
  SettledProbe, GENESIS) yang tidak pernah membayar.
- **market402**: verifikasi = probe mingguan (Senin 03:00 UTC). `POST /submit` balas `already_listed` bila sudah ada;
  tidak ada jalan mempercepat. Cek `/op/<payTo>.json` → `unknown_operator` bila belum pernah diprobe.
- **minia2a**: layanan bisa `pending` berhari-hari (`active:false`, `reviewStatus:pending`); batas 10/wallet/24 jam.
- **Manifest**: bangun OFFLINE dari `katalog.json` (`build_manifest2.py`) — `build_wellknown.py` versi lama menarik
  tantangan 402 dari domain sendiri sehingga gagal total saat IP diblok (91 request × proxy = timeout).
- **Pintu konversi**: `coba.php` (1 panggilan gratis/IP/jam → data nyata + `paid_url`) terdaftar sebagai resource
  gratis di manifest; kelas "verdict" (grade A-F) adalah yang paling laku di pasar, dijual $0,003.

## Arsitektur 17 Des 2026: API di VPS + cermin hosting (terukur)

- API primer: `https://50-6-21-132.sslip.io` (nginx + php8.1-fpm di VPS ini). TLS LE via `/opt/certbot` venv
  (`certbot certonly --webroot -w /var/www/x402 -d <host>`); hostname `sslip.io` resolve ke IP tanpa DNS.
- Latensi gerbang 402 turun dari ~1,2 s (hosting+Imunify) menjadi **36–65 ms**; endpoint median 305 ms,
  p90 1,6 s setelah `exposurecheck`/`statusbatch` dibatasi (`CURLOPT_TIMEOUT` 20→4/6 s; 9,4 s → 0,9 s).
- Cermin: `data-bot.my.id/scan/` + `/x402/*.php` (harga & manifest ikut disinkronkan). Unggah mirror WAJIB
  `--paksa`: perbandingan ukuran saja melewatkan perubahan 1000→3000 (panjang string sama).
- Halaman explorer dibangun `bangun_situs.py` dari `katalog.json` + `latensi-vps.json` (TERUKUR) + `delta.json`
  (inventory Bazaar 52.532). Timer systemd `x402pulse-refresh` (3 jam) membangun ulang.
- JEBAKAN CSS: `pre` di dalam grid memaksa kolom melebar (luber 496 px di 390 px) → `grid-template-columns:minmax(0,1fr)`
  + `.two>*{min-width:0}`. Verifikasi wajib: Playwright hitung `scrollWidth` dan lebar elemen terlebar.
- Bukti bayar nyata di origin baru: tx `0x5a089656…` $0,005 (payai), grade C untuk USDC (proxy marker).
