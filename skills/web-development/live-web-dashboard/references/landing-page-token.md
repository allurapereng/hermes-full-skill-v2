# Landing page token (satu berkas, di balik gateway 8080)

Kelas: halaman publik untuk satu token/koin — bukan dashboard ber-data-live. Satu `index.html`
berisi CSS + JS inline, Flask kecil yang menyajikan berkas statis, satu blok proksi GET di
`panel.py`, satu proses PM2.

## Struktur yang terbukti

1. **Welcome overlay** (`#boot`, `position:fixed; inset:0; z-index:100`): logo di tengah,
   dua cincin `conic-gradient` berputar + halo `radial-gradient` yang bernafas. Klik di mana
   saja memulai. Body diberi `overflow:hidden` selama overlay hidup, dilepas saat overlay pergi.
2. **Boot log** setelah klik: 4–6 baris (`perception online`, `reasoning core online`,
   `execution layer armed`), tiap baris ~260 ms, lalu overlay `opacity:0` + `visibility:hidden`.
3. **Site** (`opacity:0` → kelas `.on`): header lengket, hero dua kolom (teks kiri, robot kanan
   dengan cincin orbit), strip statistik 4 kolom, tiga kartu (Perception · Reasoning · Execution),
   panel terminal berlabel `SIMULATION`, blok token + langkah beli, roadmap tiga fase, footer
   berisi disclaimer.
4. **`.reveal` + IntersectionObserver** untuk masuknya section; hormati `prefers-reduced-motion`
   kalau menambah animasi baru.

## Placeholder kontrak (wajib)

Satu objek konfigurasi di akhir `<script>`:

```js
const CFG = { mint: "", x: "https://x.com/<akun>", telegram: "", pump: "" };
```

- `mint` kosong → tombol beli `disabled`, panel status menulis `TBA`, `COPY` menolak dengan pesan.
- `mint` terisi → tombol aktif ke `CFG.pump || 'https://pump.fun/coin/' + CFG.mint`, alamat
  ditampilkan terpotong (`slice(0,4)+'…'+slice(-4)`) dan `COPY` menyalin alamat penuh.
- Jangan pernah menaruh alamat contoh di HTML, termasuk di komentar — orang menyalinnya.

## Server & proksi

- Flask: `GET /` → `Response(read_text(), mimetype="text/html")` + `Cache-Control: no-store`,
  `GET /img/<path>` dengan penjagaan `resolve().startswith(...)` sebelum `send_file`,
  `GET /favicon.ico`, `GET /robots.txt`. Tanpa database, tanpa cookie, tanpa input.
- Header keamanan di respons HTML: CSP (`default-src 'self'`, font Google kalau dipakai),
  `X-Content-Type-Options`, `Referrer-Policy`, `X-Frame-Options`, `Permissions-Policy`.
- Proksi `panel.py`: `=<prefix>` tanpa garis miring → 302 ke `=<prefix>/`; sisanya diteruskan
  ke upstream; **GET saja cukup** untuk situs statis; jangan kirim `Cache-Control` via `extra`.
- PM2: `pm2 start /root/<proyek>/run.sh --name <nama>` (run.sh `exec` venv sendiri), lalu
  `pm2 save`. Restart yang benar: `pm2 restart <nama>` untuk situs, `pm2 restart anazmedia`
  untuk perubahan proksi.

## Verifikasi sebelum lapor

1. `curl -s -o /dev/null -w '%{http_code} %{content_type}'` untuk halaman, tiap gambar, favicon
   lewat port internal DAN lewat `:8080/<prefix>/`.
2. `curl -sI` port internal → assert `content-security-policy` dan `cache-control: no-store` ada.
3. Browser: tangkap layar welcome → `js("document.getElementById('boot').click()")` → tunggu
   ~4 dtk → tangkap layar kedua; assert kelas `gone`/`on`; assert `[...document.images]`
   semua `naturalWidth > 0`; assert tidak ada overflow horizontal.
4. `vision_analyze` kedua tangkapan layar: minta penilaian elemen terpotong/tumpang tindih —
   ini menangkap teks menabrak yang tidak terlihat dari DOM.
5. Kirim kedua gambar ke operator (`MEDIA:/path`) supaya ia melihat hasilnya tanpa membuka dulu.

## Aset gambar

- Buat logo/hero dengan model gambar (prompt: subjek terpusat, latar mendekati `#05060d`,
  aksen sian + ungu, tanpa teks), lalu simpan lokal: `web/img/hero.png` (1024), `hero-512.png`,
  `favicon.png` (128). Jalankan `PIL` untuk resize, bukan menautkan URL eksternal.
- Verifikasi gambar hasil generate dengan `vision_analyze` sebelum dipakai — cek teks liar,
  watermark, dan subjek yang tidak terpusat.
