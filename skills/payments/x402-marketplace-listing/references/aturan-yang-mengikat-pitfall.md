# Aturan yang mengikat (pitfall)

## Aturan yang mengikat (pitfall)

- **Metadata Bazaar hanya lahir dari `paymentPayload.accepted.extensions.bazaar`.** Klien penyemai yang membuang
  `extensions` mendaftarkan entri tanpa deskripsi/schema; entri lama tidak bisa dihapus sehingga duplikat kotor
  menetap. Selalu sertakan `extensions` di payload pembayaran saat menyemai.
- **CDP menolak self-send** (`from` == `to`). Untuk menyemai indeks CDP, bayar dari dompet pembeli terpisah; kalau
  tidak, verify gagal dan diam-diam jatuh ke fasilitator lain tanpa error ke pemanggil.
- **Rate limit hampir selalu per wallet**, bukan per email: plus-addressing tidak menembus `payto_rate_limit`.
- **Server action Next.js menolak POST multipart dari luar** (`Invalid Server Action request`) — itu jalur browser,
  bukan API; jangan ulangi POST berkali-kali.
- **Jangan asumsikan semua fasilitator menerima Base.** Fasilitator bisa spesifik satu rantai (three.ws hanya Solana) dan menolak `eip155:8453`; cek `/supported` dulu, lalu sesuaikan aset (`USDC` mint Solana) dan bentuk payload (transaksi base64, bukan tanda tangan EIP-3009).
- **Jangan percaya status "sudah terindeks" lokal.** Filter host yang di-hard-code (mis. nama origin lama) membuat
  skrip melaporkan 0 selamanya; hitung dari server.
- **Interpreter pembayaran:** cek `python3 -c 'import eth_account'` sebelum menjalankan skrip bayar/penyemai;
  interpreter default shell sering tidak memuatnya dan kegagalannya muncul sebagai ModuleNotFoundError.
- **Kanal berbayar yang memvalidasi body SEBELUM 402:** jangan menyimpulkan "gagal bayar" dari 422 — kirim body,
  baca `allowed`/`hint` per field, perbaiki, ulangi sampai 402 muncul, baru bayar. Pembayaran untuk POST
  memakai `scripts/bayar_post.py` (quote dari respons pertama, lalu body yang sama + `PAYMENT-SIGNATURE`).
- **Kanal `tulis-browser` diverifikasi dari teks konfirmasi halaman**, bukan dari status jaringan: 402radar menulis
  `Submission received`, x402apis menulis `Listed … It's live now`, agentpaystore menulis `submitted for review`.
  Tanpa teks itu, laporkan sebagai belum terkirim.
- **agentpaystore: kiriman anonim tidak terikat akun.** Form `Submit` di beranda menerima listing tanpa login,
  tetapi hasilnya tidak muncul di `/api/directory/me` (0 listings) dan tidak bisa dikelola. Daftar dulu mode
  agen (agent name + Base wallet) → kode akses tampil SEKALI (tidak ada reset sandi) → simpan 0600 → baru
  `Add listing` dari dalam akun. Status dibaca via `GET /api/directory/me` dengan header `X-Access-Code`.
- **x402apis membatasi ±13 kiriman/jam** dan halaman `browse?q=<domain>` menampilkan hasil crawl mereka
  (bisa puluhan endpoint kita yang tidak pernah kita kirim). Hitungan di browse BUKAN bukti kiriman hari ini:
  bukti kiriman = teks `Listed … It's live now` saat itu. Kena batas → jeda satu jam, jangan ganti email/UA.
- **minia2a `active:false` berarti menunggu review, bukan gagal.** Baca ulang lewat
  `POST /api/v1/my-services {wallet, signature}` — `false` pada semua layanan adalah keadaan normal kanal itu.
- **hive402 tidak punya endpoint baca.** `GET /api/public/list?...` balas 404; verifikasi ulang dengan
  POST yang sama (idempoten) dan periksa `verified:true` di 201.

- **Kanal berbayar yang tidak sepadan:** satring $0,50/listing (L402), nohumans.directory $0,25, bazaar.agentexchange $1,00 —
  hanya layak bila kanal itu benar-benar mendatangkan pembeli; satu iklan $0,005 di 402post memberi tautan hidup 30 hari
  dengan biaya 100× lebih murah, jadi dahulukan kanal murah lebih dulu.
- **Registri agen bukan direktori produk.** a2aregistry menerima kartu A2A (`POST /api/agents/register {wellKnownURI}`)
  tetapi menilai `uptime` dan `task_conformance` dengan memanggil endpoint A2A; tanpa rute JSON-RPC `message/send`
  nilainya 405 dan kartu itu tidak pernah tampil sebagai agen aktif. Bentuk kartu, receipt bertanda tangan, dan
  halaman indeks publik: skill `x402-seller-endpoint`, berkas `tanda-terima-dan-identitas-agen`.

