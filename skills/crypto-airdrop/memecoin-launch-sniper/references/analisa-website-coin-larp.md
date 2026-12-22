# Analisa website coin -> dossier verdict (perintah `/larp` di panel DM)

Permintaan kelas ini datang sebagai: "bisa gak analisa website kayak gini?" +
tempelan satu dossier contoh. Yang diminta bukan ringkasan artikel, tapi
**verdict jujur** yang memisahkan klaim situs dari fakta on-chain.

Bentuk keluaran yang dipakai (urutan tetap): VERDICT + satu paragraf ringkas ->
cek klaim vs kenyataan dengan tanda ✅ / ⚠️ / ❌ -> yang belum bisa diverifikasi ->
apa yang bisa mengubah verdict -> `nfa/dyor` + kredit bot. Lampirkan blok DATA
MENTAH di ekor (alamat, supply, tanggal, angka) supaya verdict bisa diaudit
operator tanpa buka log.

## Pipeline: 6 langkah, semua TAHAN-GAGAL

Tiap sumber yang mati cuma jadi satu baris catatan/bloker — jangan pernah
membatalkan analisa karena satu endpoint gagal.

1. **Situs + bundel JS-nya.** GET halaman, ambil teks/title/meta, daftar
   `<script src>` dan tiap `0x{40}`. Tarik juga berkas konfigurasi terpisah
   (`config.js` dsb) — di situ tersimpan alamat kontrak DAN status yang
   dilaporkan sendiri oleh situs (`gpusOnline`, `distributedUsdg`, `feeBps`,
   `chainId`, `inferenceUrl`). Status-diri ini justru barang bukti terkuat:
   `""` dan `0` di situ = fitur yang belum ada, ditulis sendiri oleh pembuatnya.
2. **Umur domain.** RDAP lewat `rdap.org/domain/<d>` dulu (paling luas cakupan
   TLD-nya), registry spesifik sebagai cadangan (`rdap.verisign.com/{com,net}`,
   `rdap.identitydigital.services` untuk .io/.ai). Simpan registrar, NS, dan
   event `registration`/`expiry`.
   JEBAKAN: tanggal ISO bisa berdesimal 1 digit (`…:56.0Z`) dan `fromisoformat`
   Python 3.10 MENOLAKNYA — normalisasi fraksi ke 6 digit dulu, kalau tidak
   domain termuda (justru yang paling dicari) dilaporkan "tanggal aneh".
3. **Arsip.** Wayback CDX `web.archive.org/cdx/search/cdx?url=<d>&output=json&limit=1&fl=timestamp`
   → jumlah snapshot = track record. 0 snapshot pada domain baru = konsisten
   dengan "belum ada apa-apa", bukan temuan tersendiri.
4. **Akun X.** Handle dari teks situs/bundel → `api.fxtwitter.com/<handle>`
   (gratis, tanpa key): tanggal dibuat (umur), follower, jumlah tweet.
5. **On-chain (langkah penentu).** Tiap alamat `0x…` yang ditemukan:
   `eth_getCode` (kontrak atau EOA?), `eth_call` `symbol()/decimals()/totalSupply()/owner()`,
   dan `eth_getCode` pada alamat yang ditunjuk untuk mengenali PROXY.
   Untuk yang diklaim "pair": panggil `token0()/token1()/getReserves()`.
   JEBAKAN yang sudah terbukti: tautan berlabel "pair" sering **proxy TOKEN**
   (symbol milik koin lain, ada implementasi di baliknya), bukan pasangan
   likuiditas sama sekali.
6. **Agregator harga.** DexScreener `latest/dex/tokens/<addr>`, lalu
   `search?q=<symbol>` yang difilter `baseToken` cocok; GeckoTerminal search
   pool per jaringan. Balasan kosong = **pool belum terindeks**, laporkan
   sebagai "likuiditas tidak terverifikasi" — JANGAN ditulis "liq 0"/"tidak ada
   likuiditas" (dua hal berbeda di mata operator).
7. **Sintesis LLM** memakai router yang SUDAH dipakai bot (jangan tambah
   provider baru). LLM mati = jatuh ke template deterministik yang menyusun
   dossier dari fakta mentah, plus catatan bloker yang kelihatan — analisa
   tetap terkirim, cuma bahasanya lebih kaku.

## Skor klaim "token yang dideklarasikan situs"

Hanya nilai token yang SITUSNYA sendiri tulis: kontrak ADA on-chain +2;
alamat bukan kontrak −3; tanpa `symbol` −1. Alamat infrastruktur yang masih
string kosong di config situs (treasury/vault/distributor/index) = **belum
deploy** — tampilkan sebagai butir cek klaim, bukan sebagai bug.

## Jebakan LLM (semuanya sudah menghabiskan waktu)

- **Helper HTTP buatan sendiri tidak otomatis membawa auth.** Helper generik yang
  cuma menyetel User-Agent + content-type bikin panggilan LLM dibalas `401`, dan
  gejalanya menyamar sebagai "LLM error". Teruskan `Authorization` EKSPLISIT dari
  pemanggil (atau uji endpoint chat dengan key yang sama sebelum menuduh key mati).
- **Kunci baru di `.env` BELUM ada di `os.environ` sampai `load_dotenv()` jalan.**
  Impor modul config bot (yang memuat dotenv) SEBELUM membaca `os.environ`; kalau
  tidak, kunci terbaca kosong dan modul diam-diam jatuh ke template. Jangan
  menyimpulkan "fitur tidak jalan" dari gejala ini.
- **Model reasoning balas `content` KOSONG kalau `max_tokens` kecil** — seluruh
  anggaran habis di `reasoning_content`. Beri ≥2500 token untuk keluaran sepanjang
  dossier, dan pakai `reasoning_content` sebagai cadangan kalau `content` kosong.
- **Render pesan akhir SETELAH menempelkan catatan gagal-LLM.** Kalau draft
  dirender lebih dulu, bloker tidak akan pernah kelihatan di pesan walau sudah
  ditambahkan ke daftar fakta.

## Titik sambungan di panel (6 titik — lihat juga `analisa-manual-ca-dari-panel-dm.md`)

1. Tombol di keyboard `menu()`.
2. Cabang callback di handler callback (`_tangani_cb`) — pakai id yang TIDAK
   ketelan cabang `startswith` lain.
3. Mode berbatas waktu: `self._larp_sampai = time.time()` + `_larp_aktif()` (< 600s).
4. Cabang mode di `_tangani_teks` **PALING DEPAN**, sebelum jalur copy-trade /
   beli-manual / scan-CA, karena teks berupa DOMAIN bisa ikut kebaca sebagai
   perintah CA. Balas peringatan sopan kalau teksnya bukan domain.
5. Cabang perintah `/larp <arg>` yang memanggil fungsi analisa lalu `return`
   (fungsinya mengirim pesannya sendiri, jangan sampai dobel kirim).
6. Tombol "Analisa ulang" yang membawa DOMAIN di `callback_data` — jaga < 64 byte
   dan saring `:` pertama saat mem-parse.

Jebakan harness: **grep nama handler yang sebenarnya sebelum memalsukan update**
(`_callback` bisa bukan nama aslinya; cari `callback_query` / `async def .*cb`).
Dan `menu()` butuh orkestrator UTUH (`o.risk`, dst) — buktikan tombolnya ada
lewat grep blok keyboard, bukan dengan memanggil `menu()` pakai namespace palsu.

## Disiplin bukti (operator menagih bukti, bukan klaim)

- Buktikan jalur kirim ujung-ke-ujung dengan membangun objek **Panel ASLI** +
  orkestrator palsu (cukup `.cfg`, `paused=`) dan memanggil fungsi perintahnya:
  pesan benar-benar terkirim ke DM admin lewat API Telegram, dan log produksi
  mencetak baris ringkasannya (`[LARP] <domain> verdict=… llm=True 21s`).
- Lalu buktikan ROUTER-nya dengan update palsu tiga kasus: (a) perintah tanpa
  argumen -> teks bantuan, (b) mode aktif + teks bukan domain -> peringatan,
  (c) cabang callback -> tidak melempar exception. Tangkap `kirim` supaya bisa
  mencetak isi yang benar-benar keluar.
- Restart proses setelah wiring dan cek banner boot + nol error: proses yang
  hidup memegang kode lama, jadi "kode sudah ditulis" bukan bukti.
- Modul baru TIDAK boleh menyentuh bot/grup yang sedang jalan: taruh di berkas
  sendiri (`intel/larp.py`) + backup `panel.py` sebelum patch, dan jangan ubah
  jalur notif/beli yang sudah hidup.

## Hasil ephemeral: auto-hapus SETELAH muncul, bukan langsung

Perintah kelas ini datang sebagai "hasil larp di tele hapus setelah 3 menit, jangan langsung
hapus setelah muncul". Jadi: kirim dulu, baru jadwalkan hapus.

- Durasi dari CONFIG, jangan hardcode: `larp_hapus_detik` (bawaan 180; `0` = permanen), plus
  `larp_enabled` dan `larp_detik_maks` di `config/sniper.json`. Mengubah durasi = ubah config,
  nol sentuh kode.
- Kumpulkan `message_id` dari tiap hasil `kirim`/`sendMessage`, lalu
  `asyncio.create_task(self._larp_hapus(ids, detik))` yang tidur `detik` lalu memanggil
  `deleteMessage` per id. Jangan pakai `sleep` yang memblok handler.
- **Jebakan `msg_id`:** fungsi `kirim()` menulis `self.msg_id` yang dipakai refresh menu panel.
  Mengirim hasil analisa lewat jalur itu membuat refresh menu meng-EDIT pesan hasil (gejala:
  dossier berubah jadi menu). Simpan `msg_id` lama sebelum kirim, balikin sesudahnya.
- **Yang dihapus HANYA pesan hasil analisa.** Menu panel dan notifikasi koin (layar pantau manual
  operator) tidak boleh kesenggol — periksa dengan grep `deleteMessage` di seluruh paket: harus
  cuma ada di jalur ini.
- Uji: palsukan fungsi analisa (jangan bakar LLM/jaringan), biarkan `deleteMessage` ASLI, jalankan
  dengan durasi kecil (`tools/uji_larp_hapus.py 12`), lalu buktikan log
  `auto-hapus 1/1 pesan hasil (setelah 12s)` + respons Telegram `ok: true`. Durasi 180s di produksi
  tidak perlu ditunggu penuh — yang diuji mekanismenya, bukan angkanya.
