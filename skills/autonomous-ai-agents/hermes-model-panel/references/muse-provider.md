# Muse (Meta) sebagai otak/cadangan + Muse lewat useapi.net

Dua produk berbeda dengan nama mirip. Tentukan dulu yang mana yang dimaksud operator.

| Yang dimaksud | Bentuk | Jalur ke Hermes |
|---|---|---|
| **Meta Model API** (model bahasa Muse) | OpenAI-compatible | provider biasa: base_url + kunci + model |
| **muse.ai** (agen/video Meta Muse) | REST + MCP hosted useapi.net | MCP server di `config.yaml`, bukan otak |

---

## 1. Meta Model API (Muse sebagai otak)

- Base URL `https://api.meta.ai/v1` · auth `Authorization: Bearer …` · bentuk kunci `LLM|…`.
- Endpoint `/chat/completions` dan `/responses` (juga menerima bentuk Anthropic Messages di `https://api.meta.ai` tanpa `/v1`).
- Model: `muse-spark-1.3` (utama), `muse-spark-1.2/1.1`, varian `-contributor` (paling murah, 150 RPM),
  `muse-wonder-1.0` (terkuat), `muse-ember-1.1/1.0` (murah untuk sub-agent), `muse-image-1.0` ($0,01/gambar),
  `muse-voice-transcribe-1.0`, `sam-3.1`. Konteks 1.048.576 token.
- Batas: **3.000 RPM / 4.000.000 TPM per TEAM** (kunci satu tim berbagi; menambah kunci tidak menambah kuota).
  Tanpa free tier — kunci hidup tapi tanpa saldo akan tampak seperti "kunci salah", bedakan dari kode HTTP (401 vs 402/403).
- Kunci hanya ditampilkan sekali di dashboard; simpan lewat getpass ke berkas 0600 di `/root/.secrets/`.

### Prosedur pasang (aman-gagal)
1. Simpan kunci 0600 (jangan lewat chat/argv).
2. Uji `GET /models` **dan** satu `POST /chat/completions` pendek. Gagal → **jangan sentuh config**.
3. Cadangkan `config.yaml` + catat `model.default`/`model.base_url` lama ke berkas rollback.
4. Jalankan alat pasang (lihat bawah) yang menyambungkan kunci ke otak Hermes; jangan menaruh kunci di chat,
   argumen perintah, atau berkas yang ikut ter-commit.
5. Bukti: `hermes -z "Balas tepat satu kata: <penanda>" --yolo`.
6. Sediakan `--lepas` yang mengembalikan dua nilai lama dari berkas rollback.

Alat siap: `/root/muse-hermes/muse_ke_hermes.py` (`--status/--uji/--pasang/--lepas/--model`).

### "Muse tidak pernah merespon" — diagnosa 4 baris sebelum menyimpulkan apa pun
1. `python3 /root/muse-hermes/muse_ke_hermes.py --status` → baris `kunci file` harus ada; `BELUM ADA` berarti
   belum pernah ada kunci, bukan bug jaringan. Jangan bilang "sudah terpasang".
2. **Periksa prefiks nilai env, jangan percaya namanya.** `HERMES_MODEL_API_KEY` bisa berisi kunci
   penyedia lain (mis. 59 karakter awalan `VENI…` = kunci Venice). Kunci Meta berbentuk `LLM|…`. Cetak
   panjang + 4 karakter pertama saja (tanpa nilai), lalu `curl /models` dengan kunci itu: `401 invalid_api_key`
   berarti kunci salah jenis, bukan model salah.
3. `fallback_providers: []` di `config.yaml` berarti Muse tidak punya jalur apa pun untuk dipanggil; Muse hanya
   menjawab bila model aktif = model Muse. `hermes fallback list` membuktikannya.
4. Kunci Meta hanya bisa dibuat pemilik di https://dev.meta.ai (tampil sekali). Minta dikirim sebagai
   BERKAS lampiran atau ditulis ke `/root/.secrets/muse-model-api.key` (0600) — jangan pernah ditempel di chat —
   lalu jalankan `--pasang` yang menguji dulu sebelum menyentuh config.

---

## 2. muse.ai lewat useapi.net (MCP, bukan otak)

useapi.net menjual REST + MCP hosted untuk Muse: gambar, video 10 detik **bersuara**, chat dengan agen Muse,
Library/asset, workspace file, live browser. Meta tidak menjual video API sendiri.

- REST base `https://api.useapi.net/v1/muse` · MCP `https://api.useapi.net/v1/muse/mcp` (37 tool).
- Auth: token useapi.net (`user:<id>-…`) sebagai `Authorization: Bearer`.
- Biaya: useapi.net **$15/bulan** (1 token, 3 akun per layanan; refund 14 hari bila <50 generasi).
  Muse sendiri: Free / Power $16 (500 juta token/minggu) / Maximum $80 (3 miliar/minggu);
  1 video ≈ 2–3% jatah mingguan akun Free.
- Prasyarat: akun muse.ai (hanya US/CA/UK/JP/SG/AU), lalu **Setup Muse** di useapi.net (email+sandi sekali).

### Daftarkan MCP ke Hermes
`hermes config set mcp_servers.<id>.url <MCP_URL>` menerima kunci bersarang; lanjutkan
`mcp_servers.<id>.headers.Authorization` = `Bearer <token>` dan `.timeout 120`. Cabut dengan
`hermes config unset mcp_servers.<id>`.

### Jebakan yang wajib diingat
- **MCP Muse tidak memeriksa token saat `initialize`/`tools/list`** — dummy token tetap dibalas 200 + 37 tool.
  Jadi "MCP tersambung" bukan bukti token sah: uji juga REST `GET /accounts` (401 = token salah) sebelum memasang.
- Job video hampir selalu melewati batas ~50 detik banyak klien MCP → pakai `jobid` + polling sendiri
  (`GET /jobs/{jobid}`), jangan mengandalkan satu panggilan.
- `412` = jatah mingguan akun habis (tunggu reset) · `429` = semua akun sibuk (tunggu, jangan spam).
  `GET /accounts` menunjukkan `percentUsed`, `resetsAt`, `quotaStatus`.
- Muse memilih model/resolusi/durasi sendiri: aspect ratio dan dialog ditulis di prompt, bukan parameter.
- Setiap hasil punya `assetId`; job berikutnya memakai id itu langsung (tanpa unduh/unggah ulang).

Alat siap: `/root/muse-hermes/useapi_muse.py` (`simpan/akun/gambar/video/job/aset/unduh/mcp/pasang/lepas`).
