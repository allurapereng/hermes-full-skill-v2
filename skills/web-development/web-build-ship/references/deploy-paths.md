# Jalur deploy + header cache (perintah persis)

## 1. Cloudflare Worker tanpa akun (paling cepat, 60 menit)

```bash
mkdir -p /tmp/worker && cd /tmp/worker
cat > wrangler.toml <<'EOF'
name = "panel-uji"
main = "index.js"
compatibility_date = "2026-11-01"
EOF
echo 'export default { async fetch() { return new Response("ok", {headers:{"content-type":"text/plain"}}) } }' > index.js
npx wrangler@latest deploy --temporary --name panel-uji
```

- `--temporary` membuat akun sementara; URL pola
  `https://<name>.<acak>.<acak>.workers.dev` (ambil dengan
  `grep -oE '[a-z0-9.-]+\.workers\.dev'`).
- Tanpa `--name`: "You need to provide the name of your worker".
  Tanpa `compatibility_date`: "A compatibility_date is required".
- Worker menembus geoblok (Cloudflare 1006/1009) tetapi **tidak** menembus
  WAF rule `Attention Required` (403).
- Untuk site statis, worker harus menyajikan berkas — cara paling ringkas adalah
  menempel HTML/CSS/JS sebagai string di `index.js` (cocok untuk halaman tunggal).

## 2. Cloudflare Pages (butuh akun)

```bash
npx wrangler pages deploy ./dist --project-name <nama>
```
Cache default: HTML 0 (selalu revalidate), aset ber-hash panjang. Jangan
menambahkan `_headers` untuk HTML kecuali tahu akibatnya.

## 3. GitHub Pages

```bash
git add -A && git commit -m "site: <ringkas>" && git push origin main
# aktifkan Pages: Settings → Pages → Deploy from branch → main /docs atau /root
```
HTML di-cache ±10 menit oleh CDN; untuk melihat rilis baru pakai
`curl -sI https://<user>.github.io/<repo>/ | grep -i etag` lalu buka dengan
`?v=$(date +%s)`.

## 4. cPanel hosting (bos ku: data-bot.my.id)

| Hal | Nilai nyata |
|---|---|
| user cPanel | `databotm` |
| doc root | `/home/databotm/public_html` |
| PHP | 8.3.37 (LiteSpeed) |
| Upload MCP | `create_file` (teks), `upload_file` (base64 untuk biner) |
| Hapus MCP | `delete_file` wajib `{"confirm": true}` |
| curl ke MCP | wajib `--http1.1` (default TLS gagal: `sslv3 alert handshake failure`) |
| Imunify360 | IP non-whitelist → 403 "Access denied by Imunify360 bot-protection" |

Langkah aman:
1. `curl -sI --http1.1 https://<domain>/<path>/` → pastikan 200 sebelum menimpa.
2. Upload ke path sementara (`index.html.baru`), verifikasi ukuran, baru ganti nama.
3. Ambil bukti: `curl -s https://<domain>/<path>/ | sha256sum` dibandingkan
   `sha256sum index.html`.

Hosting ini **memblokir koneksi keluar non-standar**: port 80/443/587/993/22/53
terbuka; 8080/8728/16351/16443 ditolak (diuji lewat portquiz). Jadi PHP di sana
tidak bisa memanggil API RouterOS port 16351 — data harus dicerminkan (push)
atau port API dipindah ke 443.

## 5. Header cache

| Berkas | Header | Efek |
|---|---|---|
| `index.html` | `Cache-Control: no-cache` | rilis langsung terlihat |
| `app.<hash>.css/js` | `Cache-Control: public, max-age=31536000, immutable` | tidak pernah diminta ulang |
| `api/data.json` | `Cache-Control: no-store` | panel selalu segar |

Bukti lapangan `https://data-bot.my.id/mikrotik/` (2026-11-30):

```
HTTP/1.1 200 OK
Content-Type: text/html
Content-Length: 50129
Strict-Transport-Security: max-age=63072000; includeSubDomains; preload
X-Content-Type-Options: nosniff
Referrer-Policy: no-referrer
X-Cache-Status: MISS
```

Tidak ada `Cache-Control` sama sekali — pada HTML maupun `api/data`. Kalau panel
tampak beku, ini tersangka pertama; perbaiki di `.htaccess`:

```apache
<FilesMatch "\.html$">
  Header set Cache-Control "no-cache, must-revalidate"
</FilesMatch>
<FilesMatch "\.json$">
  Header set Cache-Control "no-store"
</FilesMatch>
```

## 6. Bukti rilis

```bash
curl -sI --http1.1 https://<domain>/ | head -12
curl -s --http1.1 -o /dev/null -w '%{http_code} %{size_download} %{time_total}\n' https://<domain>/
python3 ~/.hermes/skills/web-development/web-build-ship/scripts/page_audit.py https://<domain>/ --tunggu 2000 --ketat
```
Simpan keluaran ketiganya di laporan; itu yang membedakan "sudah deploy" dari
"sudah saya coba deploy".
