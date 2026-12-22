# Peta direktori agentik x402 — siapa menerima kiriman, siapa hanya baca

Diperiksa langsung (HTTP + API publik). Tujuan: jangan habiskan waktu "mendaftar" ke tempat yang tidak punya pintu tulis.

## Kelas dan cara masuk

| Kelas | Contoh | Cara masuk |
|---|---|---|
| Katalog fasilitator (pintu tulis nyata) | Bazaar PayAI, CDP discovery, UVD, Questflow, market402, x402apis, x402dash, connskill, dexter, hive402 | kirim resource + settlement nyata (self-pay cukup) |
| Router yang mengindeks katalog | AgenticRouter (`agentic-router/0.1`), x402scan, x402.new | TIDAK ada pendaftaran: `/docs`, `/submit`, `/api/*` = 404. Masuk = kualitas metadata di Bazaar/CDP |
| Direktori baca-saja / butuh akun GitHub | x402-list.com (`/api/v1/services`, `/api/v1/stats`, `/api/v1/facilitators`), many "awesome" lists | tidak ada API submit; listing lewat PR/akun manusia |
| Mati / parkir | x402station.io, beberapa domain "market" generik | lewati, jangan dicoba berulang |

## Pola yang layak ditiru (terbukti dipakai direktori serius)

1. **Trust/lint score** per endpoint: uptime+latency, kelengkapan envelope (`accepts[]`: scheme, network, payTo, asset, amount), `PAYMENT-REQUIRED`, `extensions.bazaar` + schema, harga vs pasar, kehadiran di indeks. Grade A–F + daftar "fix".
2. **Statistik publik + JSON**: jumlah produk, median/p90 latency, settlement, pembeli luar, ukuran pasar terindeks. Rute `/api/v1/stats.json` gratis, halaman `/status.html` untuk manusia.
3. **Pencarian pasar**: indeks resource publik (bentuk: `{r:resource, p:price_usd, n:network, t:payTo, d:desc}` per baris JSONL) yang bisa dicari per kata kunci + harga maks + network, urut termurah. 51 ribu baris ≈ 16 MB, streaming per baris cukup cepat (<50 ms).
4. **llms.txt + manifest + OpenAPI** sebagai jalur agen, bukan hanya HTML.

## Produk yang terbukti laku sebagai kelas (harga wajar)

`x402lint` $0.005 · `trustscore` $0.005 · `dirsearch` $0.003 — semuanya dibangun dari data yang sudah kita punya (tantangan 402 live + snapshot Bazaar), bukan data baru yang harus dibeli.

## Aturan operasional

- Setiap produk baru WAJIB muncul di `katalog.json`, dua manifest (`/.well-known/x402.json` akar + `/x402/.well-known/`), demo beku, dan halaman katalog yang dibangun ulang.
- Setelah menambah produk, semai Bazaar dengan `--batas 2` dulu; periksa hitungan "sudah terindeks" memakai host kanonik saat ini (filter host lama = hitungan 0 → seluruh katalog dibayar ulang).
- CDP menolak self-send (`from == to`): pakai dompet uji terpisah untuk memicu indeks.
- Entri Bazaar yang diterbitkan tanpa `extensions` di `paymentPayload.accepted` tetap ada sebagai entri lama yang cacat (deskripsi kosong/`example`); bayar ulang dari endpoint yang skemanya sudah benar menghasilkan entri baru yang bersih — duplikat lama tidak bisa dihapus.
