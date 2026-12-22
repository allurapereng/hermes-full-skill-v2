# Audit gaya @tokenscan (versi terbaru)

## Audit gaya @tokenscan (versi terbaru)
`⚠️ AUDIT 7/10` lalu 10 baris cek bernomor dengan HITUNGAN BERJALAN:
`1/1 ✅ Mint Authority [Revoked · pasokan tetap]`, `2/2 ✅ ...`, `3/4 ❌ ...`
sampai `10/10`. Audit kini MAKSIMAL 10 (baris "Nama Fresh" sudah dibuang):
Urutan cek (JANGAN diubah tanpa mengubah `CEK_MAX` di
`app/tampilan.py` juga): **Mint Authority, Freeze Authority, Kreator, Token Program,
LP Ratio, Likuiditas, DEX Paid, Holders, Website, Akun X** (10 baris).
Nilai tak diketahui -> ❔ dan TIDAK dihitung lulus. **Top 10 Holders dibuang.**
- **Baris "Nama Fresh" DIBUANG dari audit** (permintaan bos ku: chip FRESH di panel
  isinya SAMA -> kembar, dan baris kembar membuat maksimal audit tampak 11 padahal
  cuma 10 cek yang beda). `CEK_MAX = 10`. Chip **FRESH** tetap tampil sebagai info di
  LUAR hitungan audit; penyaringnya (`onclick buka('chip','NF',…)`) membaca kolom
  **`nf`** di payload ringkas panel — kalau kolom itu lupa ditambahkan, klik chip
  FRESH diam-diam tidak menemukan koin apa pun.
- **Jangan menulis skala audit mati ("x/11") di alasan tolak/log/notif** — skalanya
  sudah berubah jadi 10. `aturan.putuskan()` memakai `amax = d.get("audit_max")` supaya
  alasan selalu menyebut skala yang benar.
- **Menghapus baris audit MENGGESER ambang.** Banyak koin tepat 5 karena 5 centang
  yang umum (mint revoked + freeze revoked + SPL klasik + nama fresh + holders terbaca);
  membuang baris nama fresh menjatuhkan mereka 5/11 -> 4/10, jadi daftar "lolos" bisa
  menciut drastis (terukur 146 -> 21 di ambang yang sama). Kalau operator mengeluh
  daftarnya jadi sepi setelah perubahan audit, turunkan ambangnya satu poin.
- **Baris "Punya Pool" DIGANTI "Nama Fresh"** (permintaan bos ku): status kurva
  sudah diwakili baris Bonding, jadi slotnya dipakai menandai nama token yang
  sudah pernah dipakai CA lain (`nama_pakai` > 0 -> ❌ `[dipakai N CA lain]`),
  pola rug berulang yang jauh lebih berguna. Blok NAMA juga menampilkan
  `└ 🏷️ nama FRESH ✅` / `🏷️ nama **dipakai Nx**`.
- **Kolom jejak koin LAMA berisi NULL** (`nama_pakai`/`domain_pakai`/`x_pakai`)
  kalau dihitung sebelum fitur ini ada -> panel salah menampilkan ✅ FRESH untuk
  koin yang namanya jelas daur ulang. Jalankan backfill sekali setelah menambah
  fitur jejak: hitung ulang `pakai_nama/domain/x/creator` untuk koin beberapa
  jam ke belakang (terukur: 26.981 koin dihitung, 18.538 di antaranya terbukti
  memakai nama yang sudah dipakai).
- **Audit dihitung 100% dari data rantai sendiri — jangan bergantung pada
  balasan bot audit pihak ketiga.** Permintaan ke @tokenscan terukur cuma
  ~1/3 dijawab (`minta=36 dapat=12 timeout=24`): tiap koin jadi menunggu
  balasan yang sering tak datang, dan itu gerbang tambahan yang memperlambat
  seluruh pipa. `TOKENSCAN_ON=0` mematikannya (`jalan.py` tidak memanggil
  `ts.mulai()`, jadi sesi Telethon pun tidak dibuka — bonus: hilang konflik
  sesi dengan klien akun user).
- **Sebelum menyimpan/mengirim baris audit, pastikan tiap baris BISA berbicara.**
  Baris yang secara desain cuma bisa `[?]` (nilai tidak pernah tersedia untuk
  kelas koin yang dominan) harus DIHAPUS dari kode, bukan dibiarkan tampil —
  operator membacanya sebagai fitur rusak. Alasan tiap baris juga ikut ditulis
  (`[Revoked · pasokan tetap]`, `[Active · ada fungsi mint]`, `[6 CA lain]`),
  bukan cuma ✅/❌ telanjang.
Tampilan WAJIB padat (tanpa baris kosong) dan link GMGN/FOMO dikirim sebagai
TOMBOL inline URL, bukan link teks di badan pesan. Baris tombol cukup 2:
GMGN·FOMO lalu Solscan·Dexscreener. Jangan pasang tombol callback PANEL /
SCAN ULANG di notif. Username X wajib jadi LINK ke `https://x.com/<handle>`
(bukan teks mati); website resmi proyek tampil sebagai link terpisah.
Cara verifikasi cepat: baca pesan grup lewat Telethon dan cek
`MessageEntityTextUrl.url` — bukan dari teksnya.

12. **Sumber domain/X/TG paling akurat = `pair.info.websites[]` dan
    `pair.info.socials[]` dari Dexscreener.** Kalau cuma pakai metadata on-chain,
    koin besar seperti BONK salah dilaporkan "tidak ada website".
13. **`fxtwitter` mengirim field `website` sebagai OBJEK `{url, display_url}`,
    bukan string.** Menyisipkannya mentah ke HTML bikin link rusak.
14. `ReplyInlineMarkup` di Telethon versi ini (`KeyboardInlineButton`)
    tidak mengekspos `url`/`data` — jangan simpulkan tombol rusak dari itu.
    Verifikasi lewat respons `sendMessage` Bot API (`reply_markup` di-echo balik).

