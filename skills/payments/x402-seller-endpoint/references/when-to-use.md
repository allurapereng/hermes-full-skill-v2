# When to Use

## When to Use
Use when selling an x402 API. Ref `references/distribusi.md`.

Saat menyemai katalog: sertakan `extensions` di `paymentPayload.accepted` (tanpa itu entri tanpa deskripsi/`example`); CDP menolak self-send (pakai dompet uji); hitung pembeli luar dari on-chain dan keluarkan dompet sendiri. Detail pasar: `references/pasar-agentik-tambahan.md`. Router agentik (AgenticRouter dll) tidak menerima pendaftaran — mereka mengindeks katalog; "masuk" = metadata listing bagus di Bazaar/CDP. Filter origin penyemai = host kanonik sekarang, bukan host lama. Peta direktori + pola trust/lint: `references/direktori-agentik-peta.md`. Receipt Ed25519, kartu A2A, dan halaman indeks publik: `references/tanda-terima-dan-identitas-agen.md`.

Berkas pendukung (muat sesuai kebutuhan):
- `references/mengukur-pemasukan-nyata.md` + `scripts/audit_pembeli_luar.py` — menjawab "berapa pembelian orang LUAR dalam N jam": corong (`kind`, bukan `jenis`) + on-chain, jendela blok dari timestamp (6 jam ≈ 108.000 blok, bukan 86.400), dompet sendiri wajib dikecualikan; 402 ≠ pendapatan.
- `references/katalog-contoh-dan-pintu.md` — contoh parameter NYATA di `extensions.bazaar.info.input.queryParams`, gerbang `jaga_katalog.py`/`cek_pintu.py`, dan cara membaca-balik tiap pintu (JSON vs HTML vs 409).
- `references/pintu-pendaftaran-api.md` — endpoint PENDAFTARAN tiap marketplace/fasilitator (YourAITools, agent-tools.cloud, market402, payapi, B402), payload wajib per field, batas laju, dan kanal yang menutup sendiri.
- `references/cdp-facilitator-eddsa.md` — Coinbase CDP: secret 64 byte = Ed25519 (JWT EdDSA), izin baca `www-data`, latensi dingin vs hangat, saklar urutan fasilitator.
- `references/marketplace-agent-baru.md` — kanal pendaftaran baru (YourAITools, AgentTools, PayAPI) beserta batas dan payload; kanal tertutup beserta gejalanya.
- `references/notifikasi-penjualan.md` — notifier tiap pembelian: dedup tx, simpan state per transaksi, mode benih, label dompet sendiri.
- `references/rollout-produk-vps.md` — menambah produk baru sekaligus di origin VPS: `lib-baru.php`, daftar ke katalog live/root/gen + katalog-full + manifest + openapi + `/p/<slug>.html` + kartu beranda + llms + IndexNow, lalu uji 402 luar + `x-inside` dalam + satu bayar nyata; jebakan `situs.norm`, `mb_substr`, angka jumlah.

