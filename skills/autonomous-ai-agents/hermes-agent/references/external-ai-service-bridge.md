# Menyambungkan layanan AI luar ke Hermes

Tiga bentuk, dipilih dari yang paling murah:

| Bentuk layanan | Jalur | Biaya kerja |
|---|---|---|
| OpenAI-compatible (`/v1/chat/completions`) | **provider custom** (base_url + kredensial + model) | paling murah: Hermes memakainya sebagai otak/cadangan |
| REST sendiri, tanpa chat API | **MCP server** (hosted atau buatan sendiri) + CLI wrapper | menengah: tampil sebagai tool, bukan otak |
| Tidak ada API (web app saja) | otomasi browser / impor manual | terakhir; tidak cocok untuk kerja rutin |

## 1. Provider OpenAI-compatible (contoh: Meta Muse / Model API)

Ciri: `GET /v1/models` tanpa kredensial membalas `401 invalid_api_key` dalam ratusan ms — artinya jalur dan bentuk auth benar,
yang kurang hanya kredensialnya. Sebelum menyuruh operator membeli apa pun, buktikan dulu endpoint terjangkau dari VPS.

Urutan pemasangan yang tidak mematikan otak berjalan:

1. Simpan kredensial `0600` di luar repo (mis. `~/.secrets/<layanan>.key`) lewat getpass — bukan argv, bukan chat.
2. Uji **sebelum** menyentuh config: `GET /v1/models` lalu satu `POST /v1/chat/completions` pendek; cetak kode HTTP asli
   supaya 401 (kredensial salah), 402/403 (saldo/geo), dan 429 (limit) tidak tertukar.
3. Cadangkan `config.yaml` + catat `model.default` & `model.base_url` lama ke berkas keadaan.
4. Daftarkan kredensial lewat mekanisme lingkungan milik Hermes (variabel env provider), bukan `config.yaml`, bukan argv,
   dan jangan pernah menempelkannya di percakapan. Lalu `hermes config set model.base_url <url>` dan `model.default <model>`.
5. Verifikasi dengan sesi nyata: `hermes -z "Balas tepat satu kata: SIAP-<LAYANAN>" --yolo`. Kode keluar saja tidak cukup.
6. Sediakan rollback (`--lepas`) yang mengembalikan nilai lama dari berkas keadaan.

Kalau tujuannya cadangan, jangan ganti otak: `hermes fallback add` (wajib TTY/pty, bukan pipe) atau simpan sebagai
provider kedua yang dipilih per run dengan `hermes -m <model>`.

Hitung biaya per tugas sebelum menyarankan: `token_masuk × harga_masuk + token_keluar × harga_keluar`. Model "murah"
versi contributor bisa 10–15× lebih murah daripada model unggulan; model reasoning mahal tidak cocok untuk sub-agent.

## 2. Layanan tanpa chat API → MCP hosted

Hosted MCP didaftarkan tanpa menulis `config.yaml` manual; kunci bertingkat diterima `hermes config set`:

```
hermes config set mcp_servers.<nama>.url https://…/mcp
hermes config set mcp_servers.<nama>.headers.Authorization "Bearer …"
hermes config set mcp_servers.<nama>.timeout 120
hermes config unset mcp_servers.<nama>        # mencabut
```

Buktikan dengan handshake JSON-RPC, bukan dengan asumsi: `initialize` (protocolVersion, clientInfo) lalu `tools/list`,
cetak jumlah tool. Sesudah itu mulai sesi baru — Hermes memuat MCP saat start — dan minta model menyebut tool yang ia punya.

**Jebakan yang mahal: `initialize`/`tools/list` bisa membalas 200 walau kredensial tidak sah.** Server yang tidak memeriksa
auth pada handshake tetap mengembalikan daftar tool. Jadi "MCP tersambung, 37 tool" bukan bukti kredensial benar — uji juga
satu panggilan REST ber-kredensial ke layanan yang sama (mis. daftar akun) dan baru simpulkan sah/tidak.

Pitfall umum MCP hosted: pekerjaan panjang (video, job) melewati batas ~50 detik klien, jadi endpoint mengembalikan `jobid`.
Poller harus disediakan sendiri (CLI wrapper), jangan mengandalkan satu panggilan selesai.

## 3. Kalau layanan hanya punya web/UI

Jangan janjikan integrasi: tulis satu baris bahwa tidak ada chat/tool API, lalu tawarkan otomasi browser atau ekspor manual.
Untuk layanan video/AI agent yang punya perantara resmi (mis. useapi.net menyediakan REST + MCP hosted di atas akun
muse.ai milik pengguna), sebut syaratnya apa adanya: langganan perantara, akun layanan asli di negara yang didukung, dan
penautan akun sekali di sisi perantara.
