# Reverse-Proxy Sub-Panels on Port 8080

## Reverse-Proxy Sub-Panels on Port 8080

`web/panel.py` (PM2 `anazmedia`, port 8080) acts as a reverse proxy for any
sub-panel running on its own internal port. This lets the operator access every
panel through the same public IP without opening extra NAT slots.

**Existing routes (do not break):**

| Public path | Internal port | Upstream | Auth/cookie |
|-------------|---------------|----------|-------------|
| `/mikrotik/` | 8101 | panel MikroTik (+ `/mikrotik/ffth` kalkulator redaman) | Cookie + Content-Encoding diteruskan |
| `/tembak/` | 8099 | panel uji tembak | Cookie + POST body diteruskan |
| `/barbar/` | 8093 | panel security scanner | Cookie + POST body diteruskan |
| `/jos/` | 8097 | panel JOS | GET saja |
| `/download/` | 8095 | panel download | Cookie + POST body diteruskan |
| `/wallet/` | 8102 | scanner winrate dompet | GET + POST JSON |
| `/bonding/` | 8103 | panel bonding | GET + POST JSON |
| `/cari/` | 8104 | analisa pembeli/penjual satu CA | GET + POST JSON |
| `/fomo/` | 8105 | pelacak FOMO/dompet | GET + POST JSON |
| `/edu/` | 8110 | panel uji pembayaran (Authorize.Net sandbox) | GET + POST JSON |

**Dua hal yang bikin sub-panel "tidak jalan" padahal prosesnya online:**

- **HTML panel memanggil `fetch('api/…')` relatif.** Tanpa redirect `302 /x` → `/x/`, jalan
  relatifnya jatuh ke panel 8080 dan semua API balik 404. Selalu tambahkan cabang
  `if u.path == "/x": 302 → /x/` **dan** teruskan body pada `do_POST` untuk rute yang sama.
- **Panel yang menerima JSON butuh `Content-Type: application/json` diteruskan** (jangan
  hardcode `text/plain`); panel uji pembayaran juga butuh timeout POST lebih panjang (~90 s)
  karena memanggil API pihak ketiga.

Setelah `pm2 start <panel>`, jalankan `pm2 save` supaya entri baru ikut `pm2 resurrect`.

**Pattern to add a new sub-panel:**

1. Make sure the upstream server is running on its own PM2 process and listens
   on `127.0.0.1:<PORT>` (or `0.0.0.0:<PORT>`).
2. In `web/panel.py::Handler.do_GET`, add a branch before the root `/` handler:
   - If `u.path == "/newpath"`, redirect 302 to `/newpath/` so the upstream
     index.html loads correctly.
   - If `u.path.startswith("/newpath/")`, proxy the rest of the path +
     query string to `http://127.0.0.1:<PORT>`.
   - Forward `Cookie` and `Accept-Encoding` headers; forward `Set-Cookie` and
     `Content-Encoding` back. Preserve error status codes (e.g. 401/403) so
     the upstream auth flow is visible to the browser.
3. In `do_POST`, add a matching branch for `u.path.startswith("/newpath/")`
   that forwards the body with `Content-Type: application/json` and cookies.
4. Restart PM2 before testing — code edits on disk do not take effect until the
   process reloads.

**Verification template:**

Tambahan dua jebakan yang sudah memakan waktu: (a) rute ber-prefix perlu **redirect `302 /x` → `/x/`** dan penerusan body di `do_POST`, kalau tidak `fetch('api/…')` relatif jatuh ke panel 8080 dan balas 404; (b) kalau panel di-proxy, uji dari LUAR VPS (host publik) sebelum menyatakan hidup — `curl` dari dalam VPS ke IP publik pada VPS NAT hampir selalu gagal (hairpin) dan itu bukan bukti rusak.

Write a small test script in the upstream project (e.g. `uji/proxy_download.py`)
that asserts the public path returns the expected status, headers, and body
shape. Run it immediately after restart to catch stale-code 404s before the
operator reports them.

