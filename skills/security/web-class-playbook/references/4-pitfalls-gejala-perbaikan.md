# 4. Pitfalls (gejala → perbaikan)

## 4. Pitfalls (gejala → perbaikan)

- **Broker/panel manajemen terbuka dianggap temuan.** Gejala: host membalas `<title>RabbitMQ Management</title>`
  dan `/api/overview` 401 + `WWW-Authenticate: Basic`. Perbaikan: itu permukaan, bukan bug — uji daftar sandi
  default yang pendek (guest:guest, admin:admin, app:app, nama-produk dua kali), lalu baru nilai: masuk = temuan,
  tetap 401 = Informative (sebut host + kelas "panel admin terekspos").
- **Batas laju tidak diukur, cuma dikira-kira.** Gejala: klaim "bisa brute force" tanpa angka. Perbaikan: tembak
  satu endpoint login 40–50× berurutan, hitung balasan 429. Nol 429 = tanpa throttle (Low yang sah, sebut N dan
  waktu totalnya); ada 429 = catat ambang, jangan klaim brute force.
- **Proxy RPC dianggap RPC terbuka.** Gejala: POST JSON-RPC ke `TARGET/api/eth` menjawab. Perbaikan: baca
  `eth_chainId` dulu (chain apa?), lalu uji allowlist metode — `net_version`, `eth_gasPrice`, `eth_getLogs`,
  `eth_sendRawTransaction`. Yang ditolak `-32601 Method not allowed` membuktikan relay ber-allowlist (read-only),
  bukan node terbuka; jangan sebut "open RPC" tanpa itu.
- **Soft-404 palsu.** Gejala: 3–5 "berkas sensitif" 200 dengan ukuran sama
  (8178 B dan 13587 B pada dua target nyata), isinya shell SPA ber-`<title>`.
  Perbaikan: baseline path acak per prefix, tolak respons HTML/`text/html`,
  tolak kandidat yang tidak stabil.
- **CORS dianggap temuan.** Gejala: `Access-Control-Allow-Origin` merefleksi +
  `Allow-Credentials: true`. Perbaikan: refleksi saja bukan temuan — wajib
  sesi berbasis cookie `SameSite=None` dan body terbaca dari origin penyerang;
  buktikan juga aksi state-change (kami pakai `POST /logout` dari origin evil →
  201, lalu sesi mati).
- **SSTI palsu.** Gejala: `{{7*7}}` membalas 500 atau halaman error umum.
  Perbaikan: diferensial ketat — `{{7199*7}}` harus mencetak `50393` **di
  respons itu**, bukan di halaman kontrol; payload acak harus 0 hasil.
- **Endpoint upload palsu.** Gejala: POST multipart dibalas 200. Perbaikan:
  uji path acak sebagai baseline, tuntut JSON + kata kunci (nama berkas/URL),
  lalu GET balik isinya.
- **Gate berbasis status code.** Gejala: 72 kandidat "lolos", semuanya palsu.
  Perbaikan: gerbang membandingkan sha256 isi + kontrol se-kelas, bukan kode HTTP.
- **WAF dianggap temuan.** Gejala: payload diblokir 403/406. Perbaikan: catat
  sebagai `DIBLOKIR-WAF` dan variasikan encoding/kasus, jangan klaim bug.
- **Berkas standar yang 200 tapi isinya SPA.** Gejala: `robots.txt`,
  `sitemap.xml`, `.well-known/security.txt` semuanya 200 sehingga tampak "berkas
  itu ada", padahal isinya halaman catch-all Next.js/Nuxt (HTML ber-`<title>`
  dan `/_next/static/*`). Perbaikan: periksa `content-type` + `<title>` sebelum
  menyebut berkas itu ada; jangan laporkan/mengharap isinya. Prefix penanda
  framework (`_next`, `__NEXT_DATA__`) adalah bukti catch-all.
- **503 pada path acak = baseline WAF, bukan target mati.** Gejala: URL acak
  dibalas 503 sementara beranda 200, lalu disimpulkan ada celah/kerusakan.
  Perbaikan: pakai 503-acak sebagai **kontrol negatif** untuk semua uji kelas
  (kandidat hanya sah bila berbeda dari baseline ini), dan catat WAF-nya.
- **Alat kelas dijalankan tanpa argumen URL.** Gejala: ringkasan mencetak
  `st=0 len=0` untuk semua baris sehingga target tampak bersih. Sebab: tanpa
  argumen, skrip menguji string `" --help"` sebagai URL. Perbaikan: SELALU beri
  URL sebagai argumen pertama; dan perlakukan `st=0` sebagai "alat salah pakai",
  bukan "target tertutup".
- **Tautan `http://` di respons API layanan `https`** — kelas Low yang sering dilewatkan: nilai membuktikan diri
  sendiri lewat kutipan JSON (mis. `"next":"http://host/api/v1/…"`), sebab klien yang patuh akan mengikuti tautan itu
  untuk halaman berikutnya dan turun ke plaintext. Jangan nilai Informative: ada jalur kehilangan nyata (penyadapan/
  pengubahan halaman lanjutan), dan perbaikannya sepele bagi vendor.
- **Endpoint yang bertahan hanya di satu port** (mis. semua perintah API dijawab, lalu port lain diam) — jangan
  campur kesimpulan antar port; laporkan status per port × per waktu, karena host semacam ini sering flapping.

