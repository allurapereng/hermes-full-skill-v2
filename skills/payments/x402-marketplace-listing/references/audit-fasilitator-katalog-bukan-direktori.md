# Audit fasilitator (katalog, bukan direktori)

## Audit fasilitator (katalog, bukan direktori)

Fasilitator x402 menyajikan `/discovery/resources` miliknya sendiri; entri di sana yang dibaca router — beda dari direktori yang meng-crawl settle. Audit keterwakilan kita di kelas ini murah untuk dibaca dan tidak butuh kredensial:

1. Untuk tiap fasilitator: `GET <base>/discovery/resources?limit=200`, hitung kemunculan domain sendiri di body, sekaligus catat jumlah `items`.
2. Klasifikasi hasil: terindeks (`>0`), belum (`0`), atau tak bisa dibaca (404/400/502/TLS). Fasilitator tanpa `/discovery/resources` bukan target listing.
3. Pintu daftarnya berbeda-beda bentuk dan **bukan** POST JSON resource biasa: `three.ws/api/x402-facilitator/register` menuntut `paymentPayload` + `paymentRequirements`; `openfacilitator.io/discovery/register` membalas `307` ke host `www` (dan di `www` malah `404` halaman Next — kemungkinan lewat dashboard); `facilitator.questflow.ai/discovery/register` membalas HTML SPA (endpoint JSON-nya harus dicari di bundle); `x402.load.network` membalas `502` dari sisi mereka.
4. **Baca `/supported` fasilitator SEBELUM menyusun payload** — jaringan yang didukung bisa sama sekali bukan Base. Terukur pada three.ws: `/supported` → `{kinds:[{x402Version:2, scheme:exact, network:"solana:5eykt4…"}]}`; payload Base dibalas `400 unsupported_network:eip155:8453`. Untuk jaringan itu bangun transaksi transfer USDC versi 0 bertanda tangan (lihat `scripts/tx_solana.py`), isi `paymentPayload.payload.transaction` dengan base64-nya.
5. `three.ws` mengeksekusi `verify`/`settle`/`register` lewat parser yang sama: tanpa body dibalas `400 missing paymentPayload/paymentRequirements`, body acak dibalas `200 deserialize_failed…`, dan setelah transaksi terbentuk baik balasannya `500 internal_error` + `ref` yang bisa dikutip ke support. Dengan body valid `/register` justru `404 unknown_action:register` — jadi arahkan dulu ke `/verify` untuk menguji bentuk, jangan menyimpulkan register tidak ada hanya dari 404 itu.
6. Laporkan angka mentah (jumlah item terbaca vs kemunculan domain) — itulah bukti, bukan kesan “sudah didaftarkan”.

Helper Solana diletakkan di `scripts/tx_solana.py` (butuh `solders` + `solana` di venv terpisah: `solders` 0.29 memakai `Instruction(program, data, accounts)` dengan `AccountMeta`, dan `solana` 0.42 **tidak** lagi punya `solana.rpc.api` — ambil blockhash lewat panggilan JSON-RPC `getLatestBlockhash` biasa). Transaksi yang dibangun belum tentu settle bila payer tidak punya SOL; untuk uji bentuk itu tidak masalah.

Catatan kejujuran: metode audit di atas tervalidasi; pendaftaran ke fasilitator-fasilitator itu **belum** tervalidasi berhasil di sesi pertama — jangan tulis “sudah terdaftar” sebelum entri kita muncul di `/discovery/resources` fasilitator ybs.

