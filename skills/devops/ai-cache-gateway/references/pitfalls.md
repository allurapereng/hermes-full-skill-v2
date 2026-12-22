## Pitfalls
- **Catch-all tidak boleh mendahului route POST spesifik.** `@app.post("/{full:path}")` yang didaftarkan sebelum `/purge` menelan `POST /purge` → 404 ke upstream dan cache tak pernah bersih saat tes. Tambahkan cabang eksplisit di awal handler (atau daftarkan route spesifik lebih dulu).
- **Single-flight per hash wajib untuk non-stream.** Tanpa peta in-flight + Future, 10 request identik berbarengan = 10 panggilan berbayar untuk satu jawaban. Leader menembak upstream, follower menunggu hasil leader.
- **Temperature tinggi = TTL pendek**, bukan sebaliknya. Jangan balik logikanya: output variatif yang disimpan 7 hari menyajikan jawaban basi.
- **Kunci cache harus memuat `tools`, `response_format`, `venice_parameters`.** Memasukkannya ke IGNORE menghasilkan hit palsu saat skema tool berubah.
- **SQLite: `check_same_thread=False` + `PRAGMA journal_mode=WAL` + `busy_timeout` sebelum uji paralel**, kalau tidak `database is locked` muncul di bawah beban.
- **Provider tak dikenal harus 500 jelas**, jangan diam-diam jatuh ke default; default membuat path `/foo/v1/...` berubah jadi `/v1/foo/v1/...` dan upstream membalas 404 samar.
- **Penulisan media diserialkan** dengan satu lock; tanpa itu dua store bersamaan lolos cek ruang dan melewati kuota.
- Streaming: httpx client HARUS hidup di dalam generator `pump()`; kalau client di-`async with` di luar, muncul `Cannot send a request, as the client has been closed` setelah potongan pertama.
- Base upstream Venice = `https://api.venice.ai/api` (bukan `/api/v1`); path router menambahkan `/v1` sekali. Base ganda = 404 di semua panggilan.
- Jangan evict 100 file tetap: 100 video 1080p ≈ 2,8 GB. Pakai `evict_to`/`evict_kind` sampai byte target, dan `ensure_space()` sebelum tulis; `store()` boleh balik `""` tanpa menggagalkan request.
- **Ukur plafon dari ukuran media, bukan jumlah entri.** 4 GB aman untuk gambar/audio (PNG 512² ≈ 0,35 MB, 1024² ≈ 1,6 MB, TTS 30 s ≈ 0,5 MB) tetapi tipis untuk video (5 s 720p ≈ 5 MB, 15 s 1080p ≈ 28 MB). Di VPS 40 GB set `GATEWAY_MEDIA_RESERVE_MB=4096` dan taruh `GATEWAY_MEDIA_DIR` di volume terpisah; `degraded:true` di `/stats` berarti cache berhenti menyimpan dan tagihan naik.
- **Uji paralel jangan puas dengan angka < 10.** Target single-flight adalah 1 upstream; 2 masih berarti ada balapan saat future belum terpasang. Harness menerima <=2 sebagai ambang regresi, laporan harus menyebut angka nyatanya.
- **Single-flight saat ini hanya non-stream.** Request SSE identik yang berbarengan tetap membayar satu per satu; jangan klaim stream sudah dilindungi sebelum ada tes yang membuktikannya.
- **`uvicorn --env-file` butuh paket `python-dotenv` di venv.** Tanpanya server QA mati dengan `ModuleNotFoundError: No module named 'dotenv'` sebelum port dibuka — pasang dulu di venv QA, bukan menambah ketergantungan produksi.
- **Env kuota media harus bilangan bulat MB.** `GATEWAY_MEDIA_MB_IMAGE=0.2` gagal `int()` saat import; pakai angka bulat (mis. 1) dan sesuaikan ukuran fixture.
- **Deploy hanya setelah suite hijau.** Urutan: backup `*.bak-qa-*` → salin kode → `py_compile` → restart `ai-gateway` → `POST /purge` harus 200 → smoke miss→hit → matikan mock/QA (port 8787 saja yang tersisa).
- **Follower single-flight hanya menaikkan counter global `m`, bukan kolom `c.hit`.** Entri yang sering di-replay bisa tampak kurang populer bagi perlindungan eviction; jangan kaget saat prune membuangnya.

- 402 Venice (`INSUFFICIENT_BALANCE`) diteruskan apa adanya, jangan di-retry gateway.
- Prefix model `river/` dipotong sebelum diteruskan; `river://` di dalam nama model tidak dipotong.

