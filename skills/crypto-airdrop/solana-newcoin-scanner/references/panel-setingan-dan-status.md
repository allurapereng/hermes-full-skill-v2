# Panel 8080: tombol atas, /setingan, dan status server

## SAKLAR INDUK — satu tombol mematikan SEMUA (permintaan bos ku 19 Okt)

Di `/setingan` bagian paling atas: **MATIKAN SEMUA / AKTIFKAN SEMUA**. Satu
perintah, satu saklar, mencakup scanner + bot tembak + notifikasi.

Saat MATI (semua serentak):
- `kendali.json`: `induk=false`, `solana=false`, `robinhood=false`, `tele=false`
- `/root/tembak/data/setelan.json`: `bot_on=0`
- telinga DIBATALKAN seketika (lihat di bawah), penyegar PAUS, mesin membuang
  koin (`stat.induk_off`), `_tembak()` tidak mengirim, `_tick()` berhenti,
  dan `POST /masuk` dijawab `{"beli": false, "alasan": "SAKLAR INDUK MATI …"}`
- Keadaan saklar sebelum dimatikan disimpan di `_pulih`, dan AKTIFKAN SEMUA
  memulihkan persis keadaan itu (jaringan, tele, bot_on).

Jebakan yang sudah dibayar:
1. **Telinga harus jadi TASK dan di-cancel.** `await ear.jalan()` langsung
   membuat saklar baru berlaku setelah loop telinga keluar sendiri — koin
   masih masuk ~5 menit setelah tombol ditekan. `_penjaga` sekarang
   membuat `asyncio.create_task(ear.jalan())` dan `tugas.cancel()` saat saklar
   mati (terbukti: 0 koin masuk 20 detik setelah MATI).
2. **`_pulih` wajib ditulis di `simpan()` DAN dibaca di `muat()`.** `simpan()`
   menyusun ulang berkas dari daftar kunci yang dikenal; `muat()` juga menyalin
   per kunci — lupa salah satunya = snapshot hilang / `/api/setingan` kosong.
3. **Jangan menimpa snapshot saat MATI ditekan dua kali.** Kalau keadaan saat
   itu sudah semua mati, `_pulih` lama dipertahankan; kalau tidak,
   AKTIFKAN SEMUA hanya memulihkan "semua mati". Ada juga jaring pengaman:
   snapshot yang semua False dianggap rusak → pulihkan ke semua HIDUP.
4. **Bot tembak tidak boleh percaya `bot_on` saja.** `app/mesin.py` tembak
   punya `induk_hidup()` yang membaca `kendali.json` (cache 2 s) — dipakai di
   `_tick()` dan di `server.py` untuk `/masuk`.
5. Endpoint: `POST /api/induk` `{"induk": 0|1}`; status di `/api/setingan`
   (`induk`, `_pulih`).

## SAKLAR PANEL — ON/OFF per panel (analisa, belijual, bonding, dexpaid, fomo)

Berbeda dari SAKLAR INDUK (satu tombol semua), saklar panel mengatur SATU panel.
Sumber kebenaran tetap `data/kendali.json` (`panel.{nama}`); INDUK tetap paling
atas — induk mati = semua panel mati walau saklar panel nyala.

Pembaca saklar lintas-venv: `/root/kendali_cek.py` (stdlib-only, cache 2 detik).
API: `induk_hidup()`, `panel_hidup(nama)` = induk AND saklar panel itu,
`panel_hidup(None)` → dict semua. Scanner mengimpornya lewat
`sys.path.insert(0, "/root")`.

Saklar panel baru = edit di ENAM tempat — melewatkan satu berarti tidak lengkap:
1. `/root/solscan/app/kendali.py` — `BAWAAN["panel"][nama]` + tuple `PANEL`.
2. `/root/kendali_cek.py` — tuple `PANEL` (dipakai semua gate).
3. `web/panel.py` — whitelist POST `/api/setingan` (`if k in (…)` menerima nama
   baru; kalau tidak, toggle dari panel diabaikan senyap).
4. `web/setingan.html` — DUA titik: baris kartu (`id="sakX"` +
   `onclick="balikSak('panel','x')"`) DAN baris `sak('sakX', pa.x)` di `tampil()`.
   Lupa yang kedua → saklar tidak pernah merefleksikan keadaan tersimpan.
5. Server target — gate, dua bentuk:
   - loop latar: `if not panel_hidup(nama): berhenti.wait(2); continue`
     (nol panggilan upstream);
   - panel on-demand (tanpa loop): gate di pintu hitung (`ambil()`) — saklar
     mati → sajikan cache terakhir atau jawab kosong dengan `"saklar": "mati"`
     (nol panggilan Dexscreener/RPC).
6. Tulis nilai awal ke `kendali.json` ATOMIK (`json` ke `.tmp` lalu
   `os.replace`), bukan lewat `simpan({})` (lihat jebakan di bawah).

Jebakan yang sudah dibayar:
- **Pindai diff setiap patch fuzzy/tidak-exact.** Patch konteks bisa menulis
  nama variabel yang tidak ada di scope (`kc.` padahal import-nya
  `kendali_cek`) → NameError tertelan try/except loop = putaran mati SENYAP,
  panel tampak sehat. Setelah patch non-exact, verifikasi setiap identifier
  yang ditulisnya benar-benar terimpor.
- **`set_induk(True)` memulihkan snapshot `_pulih`** (tele, bot_on, jaringan).
  Menyalakan induk untuk satu pipeline berarti keadaan lama yang lain ikut
  hidup: sesudahnya PAKSA ulang yang memang harus mati (`tele=False`; tulis
  `bot_on=0` ke `/root/tembak/data/setelan.json`) lalu verifikasi baca-balik.
- Panel yang ikut INDUK saja (fomo) tetap wajib gate keduanya:
  `induk_hidup() and panel_hidup(nama)` — bukan salah satu.

Verifikasi paket (urut, jangan lompat): `py_compile` semua berkas → restart
`anazmedia` + proses target → GET `/api/setingan` cek kunci `panel` → grep id
saklar di HTML `/setingan` → panggil endpoint panel saat MATI harus jawab
`saklar: "mati"` tanpa galat → `pm2 jlist` semua online.

Pola filter isi panel v2 (hemat token analisa/dexpaid) ada di
`references/panel-analisa-dexpaid-v2.md`.

## Satu angka audit (jangan dobel)

Panel 8080 dulu mencetak **dua** angka untuk audit yang sama: `audit 10/14 ·
macam 9/14`. Angka kedua = snapshot `audit_lulus_n`/`audit_cek_n` saat koin baru
masuk (diambil di umur ~3 detik, sering belum lengkap) → selalu tampak lebih
rendah dan membuat bos ku bingung mana yang benar.

Aturan sekarang:
- **Satu angka saja**: `audit ${k.audit_lulus}/${k.audit_cek}` = hitungan LIVE
  dari data rantai tersimpan (fungsi `audit_ringkas` → `tampilan.cek_audit`),
  sumber yang SAMA dengan chip 14 baris dan notif Telegram.
- `audit_masuk`/`audit_masuk_cek` **tidak dikirim lagi** di payload `/api/data`
  (dan tidak dirender). Kalau butuh dasar keputusan gerbang, ambil langsung dari
  DB, jangan tampilkan sebagai angka kedua.
- **Skala label jangan hardcode**: dulu tertulis `AUDIT LULUS ≥5/9` padahal baris
  audit 14 dan gerbangnya 7. Sekarang `stats.audit_lulus_min` = ambang gerbang
  `/setingan` (`_AMBANG`, dipakai juga oleh penghitung `lulus`) dan
  `stats.audit_cek_maks` = `tampilan.CEK_MAX`; label dirender dari dua nilai itu.
- Kotak `DARI TOTAL` dihapus — nilainya identik dengan `KOIN DISCAN`.
- **JEBAKAN**: komentar HTML di dalam template literal JS tidak boleh memuat
  backtick (`` ` ``) — backtick menutup template dan panel mati total (HTTP 200
  tapi JS SyntaxError, layar kosong). Uji tiap habis edit:
  `curl -s http://127.0.0.1:8080/ | python -c "..."` lalu `node --check`.

## Kesehatan & kebersihan (permintaan bos ku: "bersihkan data yg membuat berat")

- **Thread penyegar panel WAJIB membaca saklar jaringan.** Dulu `_penyegar()` tetap
  menyapu audit + menarik harga walau `solana`/`robinhood` DIMATIKAN dari panel —
  RPC tetap terbakar padahal bos ku mengira mesinnya mati. Sekarang: tanpa jaringan
  hidup, penyegar hanya tidur (cetak "penyegar PAUS" SEKALI, bukan tiap putaran),
  dan `_pemantau_x` dilewati. Verifikasi:
  `pm2 logs anazmedia --lines 20 --nostream | grep PAUS`.
- **Batasi WAL.** `data/rpc_cache.db-wal` pernah 40 MB karena proses hidup terus dan
  tak ada batas: pasang `journal_size_limit` + `wal_autocheckpoint` di SETIAP koneksi
  sqlite (store.db(), cache disk sol_proxy, tembak). Setelah patch, truncate dengan
  `PRAGMA wal_checkpoint(TRUNCATE)` dari koneksi BARU (koneksi lama yang masih hidup
  membuat WAL tumbuh lagi).
- **Cap jejak**: `_JEJAK_MAKS` 100.000 -> 30.000 (101 ribu baris membuat panel berat).
- **Buang yang mati**: `pm2 delete jos` + `pm2 save` (kalau hanya di-stop dia masih
  terdaftar dan bisa hidup lagi setelah reboot), plus sisa `jos.db*`.
- Angka nyata: solscan 154 MB -> 99 MB, solscan.db 27,7 -> 7,4 MB, WAL 29 MB -> <1 MB,
  jejak -71.035 baris, `data/out.log` 6 MB dihapus, `__pycache__` dibersihkan.
- Sisa lalu lintas saat SEMUA saklar mati: ~1 panggilan/menit (Solana) + ~8/menit
  (Robinhood), dari proses `solscan` yang masih memegang koneksi ke proksi 8546.

## Peta halaman (satu python server, `web/panel.py`)

Pola rute ini yang dipakai: halaman + API-nya satu berkas, tanpa framework.

- `/` dan `/index.html` → `web/index.html` (panel utama, 4 kolom)
- `/setingan` → `web/setingan.html` (gerbang utama + status server + telegram)
- `/api/setingan` GET → jaringan, sumber, gerbang, tele, identitas_tua, kategori,
  DAN `server` (sekali jalan, hemat permintaan)
- `/api/setingan` POST → simpan jaringan/sumber/gerbang/tele/identitas_tua
- `/api/server` → bahan blok status (dipakai penyegaran 5 detik)
- `/jos`, `/tembak` → proksi ke proses lain (cookie + status HTTP wajib diteruskan)

Tombol atas = **KOIN · JOS · TEMBAK · STATUS · SETINGAN** (permintaan bos ku).
Saklar Telegram & identitas tua DIPINDAH ke `/setingan`; elemen `btnTele`/`btnIdt`
di header dihapus, jadi kode JS yang mengisinya juga harus dibuang (kalau tidak
`el()` mengembalikan null dan halaman berhenti di tengah penyegaran).

## Model setelan kendali (satu berkas untuk panel + scanner)

`data/kendali.json` sekarang memuat DUA KELOMPOK BARU selain jaringan/kategori:

    "sumber":  {"pumpfun": true, "stonkfun": true, "pons": true}
    "gerbang": {"wajib_x": 0, "wajib_website": 0, "wajib_x_atau_website": 1,
                "audit_min_lolos": 0, "mcap_min": 0,
                "holder_min": 0, "umur_maks_menit": 10}

### Gerbang "salah satu" (`wajib_x_atau_website`)

Aturan tetap "koin wajib punya domain ATAU akun X, kalau tidak → dibuang" dibuat
SAKLAR supaya bisa dikendalikan dari panel. Saat HIDUP jalur DEX PAID tidak lagi
menolong (`lolos_dex` dipaksa False). `wajib_x`/`wajib_website` bawaannya 0 —
kalau keduanya 1, artinya minta X **dan** website sekaligus, bukan "salah satu".
Ukur dulu sebelum mengklaim saklarnya bekerja: dari 387 koin tersimpan, **0**
tanpa X & domain, jadi efek praktis saklar ini kecil — yang penting aturannya
kini terlihat & bisa diubah dari panel, bukan terkubur di kode.

### Gerbang audit minimal (`audit_min_lolos`) — angka saat MASUK vs angka terbaru

Gerbang ini menilai **jumlah baris audit yang lulus** (0–10, daftar cek sama
dengan panel & notifikasi: `tampilan.cek_audit`) dan membuang koin di bawah
ambang. Dua hal yang WAJIB dipahami sebelum menyetel angkanya:

1. **Koin baru 3 detik belum bisa lulus banyak baris.** Pemegang, LP, DEX Paid,
   X/website baru terbaca beberapa menit kemudian (sapu audit panel menyegarkan
   baris tersimpan). Terukur pada 387 koin: angka SAAT MASUK rata-rata 2–3 dari
   10, sedangkan angka TERBARU di panel untuk koin yang sama sering 5–6.
2. **Karena itu "audit 6/10" di daftar bukan angka yang dipakai gerbang.**
   Petunjuk ambang di panel HARUS memakai sebaran angka SAAT MASUK
   (`sebaran_audit_masuk()`, `GROUP BY audit_lulus_n`), bukan angka terbaru —
   kalau tertukar, bos ku memilih ambang yang membuang hampir semua koin.
   Sebaran nyata saat masuk: ambang 1 → 94% lolos · 2 → 89% · 3 → 62% · 4 → 32%
   · 5 → 15% · 6 → 2%.

Agar tidak ada dua angka yang saling bertentangan, mesin MENYIMPAN angka yang
dipakai memutuskan (`audit_lulus_n`, `audit_cek_n` — kolom baru lewat migrasi di
`store.db()`), dan baris panel menampilkan keduanya: `audit 6/10 · masuk 3/10`.
Tanpa ini, koin bisa lolos gerbang "minimal 6" dan tetap tampil "audit 3/10" —
persis yang membuat fitur ini terlihat rusak saat pertama diuji.

**Bawaan `audit_min_lolos` = 0 (mati).** Jangan menyalakannya dengan angka
karangan: ambang 4–5 sudah membuang 68–85% koin.

## Baris audit ke-11: DEV HOLD (developer memegang atau sudah jual)

Permintaan bos ku: "developer jual silang / developer hold centang". Satu baris
baru di `tampilan.cek_audit` (dipakai panel DAN notifikasi sekaligus — satu
sumber, jadi tidak mungkin beda) + kolom `dev_hold`/`dev_token`/`dev_pernah`/
`dev_pct` di tabel `koin`.

Putusannya (`tampilan.dev_hold_state`): saldo sekarang > 0 dan ≥ 0,1% supply →
✅ memegang · saldo > 0 tapi di bawah ambang → ❌ bag kecil · saldo 0 & pernah
punya → ❌ **JUAL SEMUA** · saldo 0 & tak pernah punya → ❌ tanpa bag ·
tidak terdaftar tapi pernah punya → ❌ tidak memegang lagi · data tak ada → ❔.

### Sumber angka: pakai laporan RugCheck, JANGAN RPC per-dompet

Dua jalan RPC untuk saldo token SATU dompet **mati di pemasangan ini** — jangan
ulangi percobaannya:

- `getTokenAccountsByOwner` → keempat endpoint publik menolaknya: mainnet-beta
  `429 Too many requests for a specific RPC call`, solanatracker `Rate limit`,
  publicnode `Indexed requests require a personal token`, drpc `chain is not
  available on free plan`. Hasilnya berhasil ~1 dari 10 percobaan (terukur),
  tidak layak dipakai gerbang.
- `getProgramAccounts` → dilarang proksi pribadi (`Method ... is not allowed`)
  dan ditolak hulu yang sama.
- Menghitung alamat ATA sendiri (`solders.Pubkey.find_program_address`) lalu
  `getAccountInfo` juga tidak menolong: token developer bisa berada di akun
  token NON-ATA, jadi ATA kosong bukan bukti "tidak pegang".

Yang dipakai: laporan RugCheck yang SUDAH diambil untuk baris audit lain (nol
panggilan tambahan). `topHolders` memuat entri milik developer **walau saldonya
sudah 0**, jadi `uiAmount`-nya = saldo SEKARANG; `creatorBalance` = cuplikan saat
koin terindeks. Selisih keduanya yang membedakan "JUAL SEMUA" dari "tanpa bag".
Perhatikan satuan: `creatorBalance` satuan DASAR (dibagi `10**decimals` dulu),
`topHolders[].uiAmount` sudah satuan UI — mencampur keduanya membuat baris audit
menampilkan angka 12 digit lebih besar.

### Jebakan: CEK_MAX

`cek_audit()` diakhiri `out[:CEK_MAX]`. Menambah baris ke-11 tanpa menaikkan
`CEK_MAX` (10 → 11) membuat baris baru **langsung terpotong tanpa galat apa pun**
— fitur tampak "sudah dipasang" tapi tidak pernah muncul. Setiap kali menambah
baris audit: naikkan `CEK_MAX`, tambahkan nama ke `AUDIT_URUT` dan
`KODE_CEK` di `web/panel.py`, dan naikkan `max`/teks skala di `setingan.html`.

### Jebakan: urutan argumen sapu audit

`sol_audit.audit(mint, curve, creator)` dipanggil di sapu audit panel sebagai
`audit(m, cr)` — artinya CREATOR dikirim sebagai CURVE dan petunjuk creator
hilang. Tidak terlihat selama ini karena RugCheck biasanya mengisi creator
sendiri. Tulis selengkapnya: `audit(m, "", cr)`.

## Jebakan: `simpan({})` MENULIS, bukan membaca

`kendali.simpan(kamus)` menyimpan. Memanggilnya dengan kamus kosong untuk
"membaca setelan" akan **mengembalikan seluruh gerbang ke bawaan** dan menimpa
setelan bos ku tanpa peringatan: `audit_min_lolos` 7 → 0, `umur_maks_menit` 20 →
10, `identitas_tua` True → False. Membaca setelan = `kendali.muat()`.
Kalau terlanjur: tulis ulang kamus lengkap lewat `simpan(...)` (nilai asli bisa
dibaca dari keluaran `cat data/kendali.json` sebelum ditimpa) lalu verifikasi lewat
`GET /api/setingan`. Lebih aman lagi: ubah saklar lewat panel
(`POST /api/setingan`) yang memang untuk itu.

## Cetak penghitung gerbang di baris statistik

`jalan.py` mencetak `tua=<terlalu_tua> audit_kurang=<audit_kurang>`. Tanpa
keduanya dicetak, koin yang dibuang gerbang umur/audit tidak bisa dibuktikan
dari log mana pun, dan "kenapa koin bagus tidak muncul" hanya bisa ditebak.

**Jebakan yang sudah menggigit dua kali**: di `muat()` dan `simpan()` jangan
samakan semua kunci bertipe int sebagai saklar. HANYA kunci berawalan `wajib_`
yang saklar (0/1); `holder_min`/`mcap_min`/`umur_maks_menit` itu ANGKA. Salah
klasifikasi -> `holder_min: 40` tersimpan/terbaca jadi 1 (tanpa galat apa pun).
Aturan yang terbukti: `if k.startswith("wajib") -> int(bool(v)) elif bawaan int
-> int(float(v)) else float(v)`, dipakai di KEDUA fungsi.

Saklar `buang_identitas_tua` di panel = kebalikan nilai `identitas_tua` di
berkas (True = identitas tua DIIZINKAN dan pemeriksaan RDAP/X dilewati -> cepat).

## Pengikatannya di scanner (`app/mesin.py`)

- Sumber: `kendali.sumber_izin(jaringan, sumber, kategori)` → koin dari platform
yang saklarnya mati dibuang (`stat["sumber_luar"]`).
- Umur: `umur_maks_menit` diperiksa lebih awal dari audit; umur tak terbaca =
TIDAK dihukum.
- Identitas: `ken_mod.identitas_tua_aktif()` menggantikan hardcode `True`.
- Mcap & pemegang: diperiksa SETELAH pengayaan (nilai baru terbaca di sana),
tepat sebelum `store.simpan_koin_tenang` dan sebelum jalur tembak. Nilai tak
terbaca tidak dihukum.

## Blok status server (`web/status_server.py`)

Tersedia tanpa pustaka luar: `/proc/meminfo` (RAM), `/proc/cpuinfo` +
`os.getloadavg()` (CPU), `shutil.disk_usage("/")` (cakram), `os.uname()`,
`/proc/uptime`. Kecepatan RPC diukur NYATA (satu panggilan, hitung ms) + tabel
latensi per-hulu dari `/status` proksi. Laju scan dibaca dari baris statistik
terakhir di `data/out.log` (`detik_min`, `masuk`, `lolos`, `q`) plus hitungan
koin/menit dari basis data (mode `ro`).

**Robinhood = rantai EVM**: memakai `getSlot` membuat RPC-nya terbaca MATI
(proxy menjawab galat). Pakai `eth_blockNumber` untuk 8546.

## Cek cepat setelah mengubah panel

1. `curl` semua rute (200) dan `/api/setingan` (bentuk JSON benar).
2. Buka di browser sungguhan, baca `[...document.querySelectorAll('nav .nev')]`,
   klik satu saklar, pastikan DOM **dan** API berubah, lalu kembalikan.
3. Uji lebar 420 px: `document.documentElement.scrollWidth > clientWidth`
harsnya **false** (tanpa geser samping).
