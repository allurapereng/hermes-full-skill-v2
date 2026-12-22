# Headful Chrome di VPS tanpa layar (Xvfb) — jalur CDP tanpa MCP

## Headful Chrome di VPS tanpa layar (Xvfb) — jalur CDP tanpa MCP

Kalau MCP belum ada (atau halaman butuh WebGL/kanvas), jalankan Chrome **headful di layar virtual** dan
tempel ke proses itu lewat CDP. Ini juga jalur yang menghasilkan tangkapan kanvas WebGL utuh;
mode `--headless`/`--headless=new` dengan `--screenshot` sering menghasilkan kanvas kosong.

```bash
Xvfb :78 -screen 0 1280x900x24 -nolisten tcp &          # pastikan benar-benar hidup
DISPLAY=:78 /opt/google/chrome/chrome --user-data-dir=/tmp/chr-hf \
  --remote-debugging-port=9901 --no-first-run --no-sandbox --disable-dev-shm-usage about:blank &
curl -s http://127.0.0.1:9901/json/version      # wajib membalas JSON; kosong = Chrome tidak start
```

Lalu skrip Python kecil: ambil `webSocketDebuggerUrl` dari `http://127.0.0.1:<port>/json/list`
(cari `type == "page"`), buka WebSocket, kirim `Page.enable` → `Page.navigate` → tunggu →
`Page.captureScreenshot {format:"png"}` (balasannya base64) → tulis ke berkas. Untuk memasukkan teks
ke input React/Vue pakai setter native + `dispatchEvent(new Event('input'))`, dan klik lewat
`element.click()` hasil `Runtime.evaluate`.

Pitfall:

- `--headless=new` **tidak** membuka port debug — pakai `--headless` lama kalau perlu headless, atau
  headful di Xvfb seperti di atas.
- Galat `Missing X server or $DISPLAY` = Xvfb tidak jalan/mati; periksa socket `/tmp/.X11-unix/`
  sebelum menyalahkan Chrome.
- Chrome punya lebih dari satu proses: mematikan hanya PID pembungkus bisa menyisakan anak yang
  memegang `--user-data-dir`; matikan per PID, jangan pola nama proses.
- Server statis yang sudah jalan dari sesi lama bisa menyajikan **proyek lain** di port yang sama —
  pilih port acak dan verifikasi isi halaman (mis. `<title>`) sebelum mempercayai hasil tangkapan.

