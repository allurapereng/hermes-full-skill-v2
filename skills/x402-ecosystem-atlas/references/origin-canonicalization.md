# Kanonikalisasi host + audit pasca-ganti

Dipakai ketika satu layanan punya dua nama host (domain kanonik vs alias DNS wildcard seperti sslip.io)
dan referensinya tercampur di halaman, manifest, dan dokumen discovery.

## Kenapa harus satu host

- Manifest, `openapi.servers`, sitemap, robots, llms, JSON-LD, dan tautan halaman menentukan alamat yang
dipakai direktori, crawler, dan agen. Campur dua host = listing ganda, cache terpecah, receipt menunjuk
resource yang berbeda dari yang dibayar.
- Alias tetap hidup supaya klien yang sudah menyimpan URL lama tidak gagal bayar. Jangan 301 pada jalur
berbayar: sebagian klien mengubah POST ber-`X-PAYMENT` menjadi GET saat redirect → pembayaran gagal.

## Prosedur

1. Tetapkan kanonik (contoh: `https://data-bot.my.id`), alias tetap dilayani (contoh: `api.<ip>.sslip.io`).
2. Backup berkas yang akan disunting (satu folder `.bak-<alasan>/`), lalu ganti string host di
   `*.html`, `*.json`, `*.txt`, `*.xml`, `*.md` — kecuali halaman yang memang mendokumentasikan nama host.
3. Bangun ulang artefak turunan: `katalog.html`, `/p/<slug>.html`, `sitemap.xml`, `llms.txt`,
   `llms-full.txt`, `openapi.json`, dua manifest x402, `status.json` + `status.html` + `api/v1/stats.json`.
4. Audit (semua harus 0 temuan sebelum lapor selesai):
   - setiap endpoint katalog: 402 (atau 200 untuk demo gratis) — 0 mati;
   - manifest: JSON valid, semua `resource` menunjuk host kanonik;
   - semua halaman produk: 200, JSON-LD valid, 0 kemunculan host lama;
   - sitemap: 0 host lama, sampel 40 URL semuanya 200;
   - robots: `Sitemap:` menunjuk kanonik;
   - tautan internal beranda: crawl semua `href="/..."`, 0 404.

## Kerusakan yang khas muncul

- **Href berisi nama host lama** (`/server/<host-lama>.html`) → 404 karena berkasnya tidak ikut berganti
  nama. Perbaiki dengan menyalin berkas ke nama kanonik (pertahankan yang lama bila masih dirujuk).
- **Manifest dilaporkan rusak padahal sehat**: pemeriksa yang memotong body (mis. 400 KB) memotong JSON
  500 KB. Unduh penuh ke berkas, baru `json.load`.
- **Artefak basi tanpa error**: `llms.txt` masih menulis jumlah produk lama, `status.json` masih 99 dari
  110. Selalu baca angka dari artefak live, bukan dari ingatan sesi.
- **Undercount status**: prober memanggil endpoint tanpa parameter; produk yang butuh parameter tampak
  "bukan ok". Sebutkan sebabnya, atau tambahkan contoh parameter sebelum memakai angka itu sebagai mutu.

## Perintah pemeriksa yang terbukti

```bash
# manifest utuh, bukan terpotong
curl -s https://<kanonik>/.well-known/x402.json -o /tmp/m.json && python3 -c "import json;d=json.load(open('/tmp/m.json'));print(len(d['resources']))"

# sisa host lama di semua halaman
grep -rc 'sslip' --include='*.html' --include='*.json' --include='*.txt' --include='*.xml' /var/www/x402 | grep -v ':0'

# endpoint katalog: harus 402 (demo 200, rate-limit 429 wajar)
curl -s -o /dev/null -w '%{http_code}\n' https://<kanonik>/<slug>.php
```

## Batas

- Alias tidak perlu masuk sitemap/manifest; cukup tetap resolve dan melayani pembayaran.
- Kalau direktori pihak ketiga sudah menyimpan URL alias, biarkan; yang penting sumber kita konsisten.
