# Pitfalls

## Pitfalls

- **Konsolidasi domain kanonik (alias → kanonik) menyentuh generator, bukan cuma output.** Rujukan alias (`*.sslip.io`,
  host lama) bisanya ada di berkas yang dihasilkan (`llms.txt`, `openapi.json`, halaman `server/`) dan di generator
  (`BASE_API = "https://…"`). Urutan: cadangkan berkas + konfigurasi nginx ke direktori DI LUAR `sites-enabled`
  (nginx memuat semua berkas di sana — backup `.bak-*` di folder itu memicu `duplicate default_server` dan
  `nginx -t` gagal), ganti rujukan di webroot DAN string generator (kalau tidak, timer refresh menulisnya lagi),
  barulah vhost alias dijadikan redirect: `return 301 https://<kanonik>$request_uri;` untuk GET, dan
  `if ($request_method = POST) { return 308 …; }` supaya replay `X-PAYMENT` tidak berubah jadi GET.
  Verifikasi empat hal: grep alias = 0 di permukaan utama, halaman/llms/openapi tetap 200, endpoint contoh tetap
  402 dengan `payTo` sama, URL alias membalas 301. Cek juga `getent hosts api.<domain>` — subdomain bisa masih
  menunjuk hosting lama walau domain utama sudah ke VPS; itu di luar lingkup bila DNS kata "jangan disentuh",
  tapi laporkan.
- **Halaman yang diserve generator bertimer akan menimpa ulang edit manual.** Setelah mengganti rupa
  halaman live dengan tangan, jangan langsung melapor: cek `systemctl list-timers | grep -i <site>` dan
  `systemctl cat <unit> | grep -i 'ExecStartPost\|ExecStart'`. Unit refresh yang menjalankan generator lalu
  `cp <generated>/index.html /var/www/<site>/index.html` akan mengembalikan desain lama tiap interval
  (gejala: "web balik ke jadul" padahal file sudah benar). Perbaikan: cadangkan unit, ubah baris `cp` itu
  ke tujuan lain (mis. `index-lama.html`), `systemctl daemon-reload`, lalu BUKTIKAN dengan menjalankan
  `systemctl start <unit>` sekarang dan memeriksa penanda desain baru masih ada di file live + `curl` judul.
  Tanpa uji jalan-unit, cuma menambal file dan timer berikutnya akan menimpa lagi.
- **SPA routes 404 on GitHub Pages.** Pages has no rewrite rules. Copy `index.html` to `404.html` in the output dir (`cp dist/index.html dist/404.html`) so client-side routing recovers. Cloudflare Pages and Netlify handle SPAs via `_redirects` (`/* /index.html 200`).
- **GitHub Pages build lag.** The site can take 1–10 minutes to appear after the first enable, and ~1 minute per subsequent push. Don't declare failure on the first 404 — poll `curl` a few times before investigating.
- **Case-sensitive paths.** Pages hosts are case-sensitive Linux; a site that worked on macOS/Windows can 404 on assets referenced as `Logo.PNG` but committed as `logo.png`. Grep the HTML for mismatched casing when an asset 404s.
- **Project-page base path.** `https://<owner>.github.io/<name>/` serves under `/<name>/` — absolute asset URLs like `/app.js` break. Use relative paths or set the build tool's base (`vite build --base=/<name>/`).
- **`wrangler` auth flow needs a browser.** `wrangler login` opens OAuth; in a headless session prefer `CLOUDFLARE_API_TOKEN` (user creates it at dash.cloudflare.com → API Tokens) and never echo the token into logs.
- **DNS propagation on custom domains.** New CNAMEs can take minutes to hours. Verify against the provider's default URL (`*.pages.dev`, `*.netlify.app`, `*.github.io`) first, then check the custom domain separately — don't conflate the two failures.
- **Deploying source instead of build output.** Publishing the repo root when the real site lives in `dist/` yields a directory listing or raw JSX. Always confirm the output dir contains an `index.html`.

