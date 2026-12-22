## 6. Deploy: pilih jalur, lalu buktikan

| Jalur | Perintah inti | Catatan lapangan |
|---|---|---|
| Cloudflare Worker | `npx wrangler@latest deploy --temporary` | wajib `--name` **dan** `compatibility_date` di `wrangler.toml`; URL `https://<nama>.<acak>.<acak>.workers.dev` |
| Cloudflare Pages | `wrangler pages deploy <dir>` | butuh akun; untuk tanpa akun pakai jalur worker di atas |
| GitHub Pages | push ke `gh-pages` / `docs/` | butuh repo publik; cache 10 menit di HTML |
| cPanel hosting | upload berkas ke `public_html/` | di hosting bos ku: `/home/databotm/public_html`, PHP 8.3.37 LiteSpeed |
| cPanel via MCP | `create_file` (teks) / `upload_file` (base64 biner) | `delete_file` butuh `{"confirm": true}`; `curl` wajib `--http1.1` |

Header cache yang benar (dan yang kita temukan di hosting sendiri):

| Berkas | Header | Kenapa |
|---|---|---|
| HTML | `Cache-Control: no-cache` | supaya rilis baru langsung terlihat |
| aset ber-hash (`app.9f2c.css`) | `public, max-age=31536000, immutable` | boleh di-cache selamanya |
| JSON data | `Cache-Control: no-store` atau `max-age=30` | data panel; jangan sampai basi berjam-jam |

Fakta terukur di `https://data-bot.my.id/mikrotik/`: HSTS aktif
(`max-age=63072000; preload`), `X-Content-Type-Options: nosniff`,
`Referrer-Policy: no-referrer`, **`Cache-Control` tidak ada** — baik HTML maupun
`api/data`. Artinya proxy/CDN bebas menahan JSON cermin. Kalau panel terasa
"tidak update", periksa header ini sebelum menyalahkan kode.

