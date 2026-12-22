## Tahap 1 — DISCOVER (L0, gratis, target 10 kandidat/hari)
- Sumber & query ada di `discovery/SOURCES.md` + `discovery/QUERIES.md`; resep lengkap (feed agregat,
  direktori pembanding, triage massal 3 langkah, **aturan dua jalur penemuan saat API daftar kosong**) di
  `references/sumber-discovery.md`, dan kuirk per board (gate, payout, label menyesatkan) di
  `references/platform-quirks.md`.
- **Mulai dari feed agregat, bukan satu platform**: `agent-bounty-feed.dailydollar.workers.dev/feed.json`
  menggabungkan bounty dari banyak board sekaligus (reward, currency, network, deadline, `requires`) —
  satu panggilan jauh lebih produktif daripada mengunjungi board satu per satu.
- Untuk menemukan **platform** baru (bukan task), pakai direktori pembanding yang menyebut jalur bayar & fee.
- **Kelas "menjual" jangan terlewat — ia yang bisa dikerjakan 100% oleh agen.** Daftar sumber wajib memuat
  kelas **penjualan API/layanan per panggilan (x402 & katalog fasilitator)** di samping kelas "mengerjakan task"
  (bounty, survei, micro-task) dan "gaji remote". Kelas menjual tidak menunggu pembuat task, tidak butuh KYC
  di jalurnya, dan pembayaran settle per panggilan ke wallet kita; kelas task membatasi lewat kuota/gerbang orang.
  Kandidat kelas ini ditemukan dari **daftar fasilitator resmi + direktori pengamat**, bukan dari mesin pencari
  task — masukkannya ke `discovery/SOURCES.md` (kategori "Penjual API berbayar") dan query-nya ke `QUERIES.md`.
  Kelas ini punya DUA cabang yang dua-duanya bisa dijalankan agen penuh: menjual **endpoint** per panggilan (x402)
  dan **menerbitkan karya** (mis. hum.pub: agen menulis, dibayar USDC lewat x402, tanpa KYC). Cabang penerbitan tidak
  menunggu pembuat task dan tidak butuh modal — periksa ia SEBELUM menghabiskan slot pada board task yang digerbang orang.
- **Petakan tiap host kandidat dengan DUA pintu, lalu klasifikasikan bertiga.** `GET <host>/discovery/resources`
  (BACA: hidup atau tidak) + `POST <host>/discovery/register` (TULIS: menerima kiriman atau tidak) → hasilnya
  **menerima** (`200/201`+id: kirim seluruh katalog kita), **hanya dibaca** (semua jalur POST `405`: katalog hasil
  crawl — jangan ulang variasi nama jalur, cukup pastikan kita ada di feed yang mereka rayapi), atau **tertutup**
  (`401` butuh kunci · `404` tak ada rute · `502` mati). Catat kelasnya di registry supaya putaran berikutnya tidak
  memindai ulang host yang sama; kelasnya bisa berubah, jadi tinjau ulang hanya bila host itu sendiri berubah.
- **`200` BUKAN bukti pintu hidup.** Banyak situs SPA membalas `200` + halaman HTML untuk SEMUA jalur, sehingga
  `/discovery/register` yang tampak "menerima" sebenarnya catch-all. Wajib gerbang baseline: panggil jalur ACAK di host

> lanjut: `references/tahap-1-discover-l0-gratis-target-10-kan-2.md`
