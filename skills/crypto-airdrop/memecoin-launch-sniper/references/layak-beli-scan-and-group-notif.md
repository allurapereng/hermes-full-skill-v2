# Scan "LAYAK BELI" + notif ke GRUP Telegram (hoodsniper)

## 1. Arti label LAYAK BELI (perintah operator)
Koin yang **website & akun X-nya benar-benar baru dan belum pernah dipakai**:
1. punya website: domain belum pernah dipakai CA/token mana pun + umur domain <= batas
2. punya akun X: belum pernah dipakai di CA/koin mana pun + umur akun X <= batas

Batas umur default = **60 hari (2 bulan)**, dibaca dari **DUA kunci terpisah**:
`layak_domain_maks_hari` dan `layak_x_maks_hari` (bawaan lama cuma domain 30 hari dan X
TANPA batas umur — operator bisa menggeser angka ini kapan saja, jadi selalu baca config,
jangan hardcode di label/alasan). Umur **tak terbaca = GUGUR** (fail-closed), untuk domain
MAUPUN X — konsisten dengan aturan turunan di bagian 2.

### GERBANG NOTIF != GERBANG BELI (koreksi operator — jangan digabung)
Dua gerbang ini hidup di dua tempat berbeda dan **tidak boleh saling mewarisi ambang**:
- **Gerbang BELI** (`sniper/sim/syarat.py` + `min_liq_usd`, syarat 1-6) = aturan trading:
  liq > ambang, audit, anti-rug, wallet jahat, dst. Ambangnya MILIK jalur beli saja.
- **Gerbang NOTIF** (`sniper/gates/layak_beli.py`) = kriteria tampilan chat: web + X
  belum dipakai CA lain + umur <= batas. **NOL hubungan dengan liq/skor/modal.**

Kelas kesalahan yang sudah menggigit: operator menaikkan ambang BELI (mis. liq > $2.500),
lalu melaporkan "grup tele sepi". Jawaban yang benar BUKAN menyentuh gerbang notif —
pertama tunjukkan bahwa notif grup tidak ikut ambang beli, lalu buktikan dengan hitungan
siapa yang menyaring. Diagnosa "grup sepi" urut begini:
1. `pm2 describe <app>` -> online? (kalau ya, bot tidak mati).
2. heartbeat per telinga (`[ear:...]`) -> pemasok koin hidup?
3. histogram notif TERKIRIM per jam dari log (`TERKIRIM ke grup|DM` di-`awk substr($1,1,13)`)
   -> bandingkan jam ini vs jam-jam sebelumnya.
4. `grep -c "kena batas Telegram"` + lihat stempel TERAKHIR -> pembekuan aktif atau mitos?
5. hitung alasan gugur koin terakhir (`gagal=[...]` di data gugur) -> kalau mayoritas gugur
   di kode ambang yang BARU diubah, penyebabnya ambang (bukan bot), dan itu keputusan operator.
6. uji jalur kirim langsung: `getChat` + `sendMessage` ke `notif_chat_id` -> `ok:true` +
   `message_id` membuktikan jalur grup utuh.
Laporkan hasil 6 langkah itu, baru sebut tuas yang bisa digeser (ambang notif vs ambang beli)
— jangan mengubah salah satunya tanpa perintah.

Notif berisi: pemegang(+top10), skor, **mcap**, **likuiditas**, **dev deploy berapa koin**,
tanggal X dibuat, tanggal web dibuat, tombol GMGN AI + FOMO App.

## 2. Modul aditif: `sniper/gates/layak_beli.py`
- `nilai(te, v)` = **MURNI** baca `v.gates` (nol jaringan) -> bisa diuji offline.
- `daftar(te, v)` dipanggil di orkestrator TEPAT sesudah `self.naik.daftar(te, v)`.
- `loop()` = task PM2 terpisah (`name="layak-beli"`).
- Gerbang beli TIDAK DISENTUH (syarat beli tetap skor>=80, liq>=1k, tunggu mcap).

### Kunci `v.gates` yang dipakai (terverifikasi di `gates/__init__.py`)
```
g1_x            {ok, age_days, followers, xid}
g2_domain       {ok, age_days, dilewati, reason}   # age_days None = umur tak diketahui
g3_x_reuse      {ok, seen_before}                  # seen_before>0 = sudah dipakai koin lain
g3_domain_reuse {ok, seen_before}
g3b_x_id        {ok, renames, token_lain}          # tahan ganti nama akun X
g4_dev          {ok, dev_coins, token_lain}
g5_audit        {ok, dilewati, reason}
```
Aturan turunan:
- Umur `None` = TIDAK memenuhi (fail-closed), jangan dianggap 0 hari. **Berlaku untuk domain
  DAN akun X** sejak batas umur X dipasang; pesan alasan wajib menyebut ambang EFEKTIF
  (`umur X 61 hari (>60)`), bukan angka hardcode.
- **Batas umur dibaca dari config di SETIAP lapisan yang menyebutnya:** fungsi penilai,
  pesan alasan, DAN baris banner boot. Alasan yang menulis `(>30)` mati rasa begitu ambangnya
  digeser ke 60 — operator membacanya sebagai patch tidak jalan.
- Caranya menegakkan batas umur X yang benar: hitung `s2_umur` sebagai syarat KETIGA di
  samping "ada" dan "bersih", jangan diselipkan ke dalam cek reuse (reuse = soal pemakaian
  ulang, umur = soal kebaruan; menggabung keduanya bikin pesan gugur salah sebab).
- `dilewati` (stonkfun/Robinhood) bukan alasan meloloskan syarat "punya website".
- **Pagar keselamatan:** koin dengan `g5_audit.ok == False` (mint/freeze aktif = gak bisa
  dijual) TIDAK BOLEH dilabeli "LAYAK BELI" walau 2 syarat di atas lolos. Dikecualikan
  kalau `dilewati` atau `reason == "nonaktif"`.

### Marcap + likuiditas (wajib tampil)
```python
from ..chains import sol_price as SPPX, mcap as MC
from . import antirug as AR
px = await SPPX.sol_usd()
k  = await MC.kurva_sumber(te, px)      # pumpfun/stonkfun/pons sekaligus
mc, liq = AR.mcap_usd(k, px), MC.liq_usd(k, px)
```
Pemegang: `HOLDER.info_pemegang(mint, kecuali=[bonding_curve])` -> `{ok, jumlah, top10_pct, terbesar_pct}`.
WAJIB buang akun kurva, kalau tidak kurva kehitung pemegang terbesar & top10 menyesatkan.

### Uji nyata yang terbukti
- `tools/uji_layak_beli.py` = 12 skenario offline (lolos/gagal umur, reuse, rename, audit) -> 12/12 LULUS.
- `tools/uji_layak_notif.py` = kirim notif asli ke Telegram pakai koin NYATA -> kuitansi
  `ok=True message_id=3049` (angka mcap/liq/pemegang ditarik live).
- Umur asli dari internet: `splazu.com` 3,8 hari, `lobbypad.fun` 1,6 hari,
  `runpact.family` 2,5 hari; `coincommunities.org` 143,7 hari -> DITOLAK (filter umur bekerja).
  Umur X: @splazudotcom 6,5 hari, @lobbypadfun 1,6 hari.
- Ambang ketat itu tetap kena: dari 40 koin terakhir yang punya X+web, 15 punya X & web
  yang masih "bersih" di index -> notif memang akan nyala di koin nyata.

## 3. Jebakan yang sudah kena (jangan ulangi)
1. **Bentuk tombol**: `panel._tombol_web()` (modul) balikin daftar **DATAR** `[{},{}]`,
   sedangkan orkestrator `self._tombol_web` balikin **BERSARANG** `[[{},{}]]`. Telegram balas
   `Bad Request: expected an Array of InlineKeyboardButton` kalau salah. Notif pakai yang bersarang.
2. **Nama berkas patcher bentrok**: dua `write_file` ke nama file yang sama saling menimpa
   (patcher hilang, tinggal alat config). Kasih nama berbeda & selalu `grep` bukti di dalam
   kode sesudah patch, sebelum restart.
3. **Kredensial tidak selalu di config**: token/admin dibaca `cfg.get("bot_token") or
   os.environ.get("BOT_TOKEN")` -> di hoodsniper letaknya di `.env`, BUKAN `config/sniper.json`.
   Kalau `python-dotenv` tidak ada di venv, baca `.env` manual (parse baris `K=V`) —
   jangan simpulkan "token kosong".
4. `grep -c` balik 0 = exit 1 -> memutus rantai perintah `&&`.

## 4. Notif ke GRUP Telegram (bukan DM)
Panel `sniper/panel.py` punya `self.notif_chat`:
- `__init__`: `self.notif_chat = admin`; kalau `cfg["notif_chat_id"]` diisi -> id grup
  (bilangan negatif `-100...`, atau `@username` grup publik).
- Titik kirim yang WAJIB ikut berubah: `notif()` jalur LANGSUNG (chat_id) **dan**
  `_notif_worker()` jalur ANTREAN (`json={"chat_id": ...}`). Kalau cuma satu yang diubah,
  sebagian notif tetap nyasar ke DM.
- Yang TIDAK diubah: `kirim()` + `ubah()` (menu/kendali tetap DM) -> grup gak kebanjiran menu.
- Keamanan: callback & pesan cek `from.id != self.admin` -> anggota grup lain gak bisa nyetir bot.
- Pasang: `tools/pasang_notif_grup.py <chat_id|@username|--lepas>` lalu `pm2 restart hoodsniper`.
- Bukti uji routing: notif_chat = DM/grup/@grup -> `sendMessage` ke tiga tujuan berbeda (LULUS).
- Grup nyata yang dipakai: **@botsolanagendeng = `-1004333666310` (judul "BOT PEKOK")**,
  dipasang sebagai ID angka (lebih kuat dari @username kalau nama grup berubah).

## 5. Mode privasi bot di grup (penyebab "halo" & tag gak kedengeran)
Bot di grup secara BAWAAN cuma menerima: perintah (`/cmd@botnya`), balasan ke pesannya,
dan pesan yang dikirim lewat bot. **Teks biasa dan tag `@bot` TIDAK dikirim ke bot.**
Buktinya: `getUpdates?offset=-1` + `offset=0` balik **0 update** — Telegram memang gak
bikin update-nya, jadi bukan bug panel.
Jangan simpulkan "panel rusak" sebelum cek queue Telegram sendiri:
```python
httpx.get(f"https://api.telegram.org/bot{TOK}/getUpdates",
          params={"offset": -1, "timeout": 0,
                  "allowed_updates": json.dumps(["message", "my_chat_member"])})
```
`offset=-1` = intip update TERAKHIR tanpa ngonfirmasi/ngerusak yang lain.

### 3 jalur deteksi grup (semua terpasang di panel.py)
1. `my_chat_member` di `allowed_updates` -> nyala saat bot dimasukkan/di-admin-kan.
2. Pesan dari grup (perintah/reply/mention yang lolos privasi) -> `[panel] GRUP terlihat`.
3. Forward 1 pesan grup ke DM bot -> baca `forward_origin.chat` (Bot API 7+)
   atau `forward_from_chat` (lama) -> `[panel] GRUP terlihat (forward)`.
Urutan termudah buat operator: `/start@botnya` di grup, forward 1 pesan, jadikan admin,
atau kirim @username grup (kalau publik).

### Jangan duplikat sesi Telethon
Sesi `data/tg.session` dipakai pendengar @RickBurpBot/@tokenscan. Memakai auth key yang
SAMA dari proses kedua berisiko Telegram me-revoke sesi (AuthKeyDuplicated) -> pendengar
mati. Kalau butuh data grup, pakai jalur Bot API di atas, jangan buka sesi kedua.

## 6. Tindak lanjut LAYAK BELI: notif "KOIN JOS NAIK"
Modul `sniper/gates/jos_naik.py` (aditif, gerbang beli 0 disentuh) + `tools/pasang_jos_naik.py`.
Syarat: koin yang SUDAH lolos LAYAK BELI naik >= 30% dari mcap saat masuk dalam <= 120 detik
dan pemegang > 35 -> notif label **KOIN JOS NAIK** ke grup, isi detail SAMA dengan notif
LAYAK BELI + 3 baris tambahan (naik%, mcap sekarang, pemegang).

Desain yang dipakai (bisa ditiru untuk tindak lanjut lain):
- **Jendela 120 detik dihitung dari PERTAMA RILIS koin**, bukan dari saat masuk daftar.
  Acuan waktu = `self.bot._masuk_seen["<chain>:<mint>"]` (diisi orkestrator saat telinga
  pertama lihat koin; cadangan: sekarang). Koin yang saat masuk daftar umurnya sudah
  > jendela -> langsung **MATI** (dilepas, TANPA notif). Lewat jendela tanpa naik -> MATI.
- **Harga rilis** = `self.bot._acuan_ambil(mint)` (acuan yang SAMA dipakai gerbang beli:
  harga saat koin pertama kelihatan), cadangan `MC.awal_dari(k)` (harga awal kurva).
  Jadi "naik%" di notif = "naik dari harga rilis", konsisten dengan jalur beli.
- Naik% dihitung dari RASIO HARGA (`k["harga"] / harga_rilis`), bukan mcap — mcap dari
  kurva bisa 0 kalau koin sudah lepas dari kurva, sedangkan harga rilis tetap ada.
- Cek pemegang (jaringan berat) HANYA setelah harga tembus +30%, maks 1x/15 detik.
- Notif dipakai ulang: `layak.notif(te, None, info, label="KOIN JOS NAIK", tambahan=[...])`
  -> parameter `label`/`tambahan` OPSIONAL, perilaku lama tak berubah kalau tidak diisi.
- Putusan (`putus(naik, pemegang, umur_rilis)`) + `_rilis()`/`_harga_awal()` murni angka
  -> bisa diuji offline tanpa jaringan pakai bot tiruan berisi `_masuk_seen`/`_acuan_ambil`.
## Cacat angka di notif (mcap/likuiditas) + cara menambalnya

Pembaca kurva pump.fun (`chains/mcap.py::kurva_sumber` -> `antirug.kurva`) hanya hidup
selama koin masih di bonding curve. Dua cacat nyata yang muncul di notif:
1. **Koin sudah lepas kurva / alamat kurva kosong -> mcap & likuiditas $0.**
2. **Likuiditas MINUS** — `antirug.py`: `terangkat_sol = (vs - INIT_VSOL)/1e9`,
   jadi minus kalau SOL kurva turun di bawah nilai awalnya (contoh nyata `-$1,727`).
   Di GERBANG BELI ini aman (fail-closed), tapi di notif angkanya ngawur.

Penambal (additif, TAMPILAN saja — gerbang beli nol disentuh):
- `layak_beli._dari_dex(te)`: cadangan DexScreener. **Jangan pakai `dexscreener.best_pair()`**
  — fungsi itu menyaring `config.DEX_CHAIN_MATCH` (bawaan `robinhood`), jadi koin Solana
  selalu kosong. Pakai `token_pairs(ca)` lalu saring sendiri: `chainId == 'solana'`
  (atau `DEX_CHAIN_MATCH` untuk chain lain) + `baseToken.address == ca`, pilih
  likuiditas `usd` terbesar. Panggil sync pakai `asyncio.to_thread`.
- Cache 60s per mint + cooldown gagal 30s, kalau tidak scan 5 detik x ratusan koin
  akan membanjiri DexScreener. Kunci cache via `getattr(self, '_dex_cache', None)`
  biar tak perlu ubah `__init__` (aman untuk patch kecil).
- `_angka()`: kurva dulu; kalau `mcap <= 0` atau `liq <= 0` baru isi dari Dex
  per-field (`mcap` kurva tetap dipakai kalau dia positif), `sumber` jadi
  `kurva` / `kurva+dex` / `dexscreener` (tercatat di log untuk diagnosa).
- Klamp tampilan: `liq < 0` -> tampil `0`, nilai asli disimpan di `liq_minus`.
- PITFALL: koin pump.fun yang BARU lahir belum keindeks DexScreener (mcap $0 dua-duanya
  normal) — untuk koin seperti itu kurva tetap sumber satu-satunya, jadi jangan
  hapus pembaca kurva. DexScreener juga sering balas `liquidity.usd = 0` untuk pair
  pump.fun (belum lulus kurva) — mcap tetap kepakai, liq $0 itu jujur.

Uji yang dipakai: `tools/uji_angka_minus.py` (5/5 LULUS) — suntik tiruan ke modul
`chains/mcap.py` & `chains/sol_price.py` di dalam proses tes (patch atribut modul,
bukan ubah kode) lalu panggil `_angka()` ASLI: kasus kurva normal, kurva kosong -> Dex,
likuiditas minus -> 0 + `liq_minus`, mcap 0 -> `kurva+dex`.

Config: `jos_enabled`, `jos_cek_sec` (10), `jos_jendela_sec` (120), `jos_naik_pct` (0.30),
`jos_holder_min` (35). "di atas 35" = `> 35` (35 tepat TOLAK), "naik 30%" = `>= 0.30` (PAS LOLOS).
Log berkala: `[JOS] dipantau N koin layak-beli · notif X · mati Y`.

## 7. Jebakan yang ketangkep saat bikin modul ini
- **`<=` di teks HTML Telegram = error**: `can't parse entities: Unsupported start tag "="`.
  Tulis pakai `\u2264` (<=) atau `<` di-escape `&lt;`. Tanda `>` sendirian AMAN.
- **Ada DUA `_tombol_web` yang beda bentuk**: `sniper/panel.py` (1 lapis) dan
  `sniper/orchestrator.py` (2 lapis, `[[baris]]`). Jalur notif pakai punya orkestrator;
  harness uji yang manggil punya panel akan gagal `expected an Array of InlineKeyboardButton`.
  Jangan "perbaiki" panel-nya sebelum cek `grep -c "expected an Array"` di log.
- **Uji modul pakai `./.venv/bin/python3`, bukan `/usr/bin/python3.10`**: import
  `sniper.intel.meta` butuh `httpx` yang cuma ada di venv (`ModuleNotFoundError: httpx`).
- **Kuitansi wajib**: `layak.notif()` mengembalikan hasil `sendMessage` -> tangkap dan
  cetak `ok` + `message_id` + `chat_id` + `judul`; modul ini mencatat sukses walau
  Telegram menolak, jadi tanpa kuitansi bug HTML/tombol lolos sebagai "berhasil".

## 8. Cacat data yang ketemu: likuiditas bisa MINUS di notif
`antirug.py:89` -> `terangkat_sol = (vs - INIT_VSOL) / 1e9`. Kalau SOL virtual kurva turun
DI BAWAH INIT_VSOL (30 SOL) — wajar kalau holder jual balik ke kurva — hasilnya negatif,
sehingga notif menampilkan `likuiditas: $-1,727` (nyata: ELITEFOUR).
Di gerbang beli efeknya AMAN (fail-closed: `terangkat_sol < min_raised` -> tolak), jadi
JANGAN ubah rumus itu tanpa bukti. Perbaikan yang benar = clamp KHUSUS TAMPILAN di notif
(`max(0, liq)`) atau baca likuiditas pool untuk koin yang sudah graduate — bukan nyentuh gerbang.

### MODE PRIVASI Telegram — sebab #1 "bot gak dengar apa-apa di grup"
Di grup, bot **TIDAK menerima teks biasa maupun tag `@namabot`**. Yang sampai ke bot cuma:
command (`/cmd@namabot`), balasan ke pesannya sendiri, dan pesan yang lewat bot itu.
Jadi gejala "udah tak masukin grup + udah ketik halo + udah tag, kok gak ada jejak" itu
NORMAL, bukan bug panel. Jalur yang pasti sampai:
1. `/start@namabot` (atau command apa pun) di grup.
2. Jadikan bot **admin** grup, atau copot lalu masukkan ulang.
3. Operator forward 1 pesan dari grup itu ke DM bot.
4. Grup publik -> pakai `@username` grup, gak perlu deteksi sama sekali.

### Tiga jalur deteksi ID grup (semua aditif, aman)
Panel `allowed_updates` dinaikkan jadi `["message","callback_query","my_chat_member"]`:
- `my_chat_member` -> grup kelihatan begitu bot dimasukkan/dijadikan admin.
- pesan dari grup (`chat.type` group/supergroup) -> `[panel] GRUP terlihat: id=... judul=...`.
- `forward_origin.chat` (Bot API 7+) **atau** `forward_from_chat` (versi lama) di pesan DM
  yang di-forward dari grup. Ini jalur paling berguna saat mode privasi menyembunyikan grup.
Semua jalur cuma MENULIS log; tidak mengubah gerbang/notif sampai `notif_chat_id` diisi.

### Cara memastikan cepat (jangan nunggu buta)
- Intip update terakhir Telegram TANPA mengganggu polling panel: `getUpdates?offset=-1`.
  Kalau hasilnya 0 update, berarti Telegram MEMANG tidak pernah mengirim pesan itu
  (mode privasi) — bukan panel yang membuangnya.
- Update yang sudah diproses panel (Ia memajukan offset tiap siklus) akan hilang dari
  `getUpdates`, jadi cek juga log `[panel]` sebelum menyalahkan kode.

### JANGAN duplikat sesi Telethon `.session`
Untuk cari ID grup dari akun operator, jangan buka file `data/tg.session` yang sama dari
proses kedua: auth key ganda bisa membuat sesi operator di-revoke (padahal sesi itu yang
menjalankan pendengar @RickBurpBot/@tokenscan). Pakai jalur command/forward/admin di atas.

## 9. Blok `━━ SYARAT BOT ━━` di notif GRUP (Solana & Robinhood)

Permintaan kelas ini: "notif grup ditambah info lengkap kayak di DM". Jawabannya BUKAN menyalin
blok ke perender notif, tapi **memakai satu fungsi blok bersama** supaya DM dan grup tidak bisa
bercabang.

Bentuk yang dipakai:
- `sniper/analisa_manual.py` -> `blok_syarat(info, v, judul="━━ SYARAT BOT ━━")` = SATU-SATUNYA
  perender blok untuk Solana. Dipanggil panel DM DAN perender notif grup
  (`sniper/gates/layak_beli.py`, di dalam pembangun badan notif).
- `sniper/orchestrator.py` -> `_rh_syarat_blok(...)` = varian Robinhood, karena sumber datanya beda
  (bukan audit mint/freeze): reuse dari scanner RHC, umur+ID domain dari `probe-situs`,
  umur/follower X dari fxtwitter, anti-rug RH sebagai baris audit.
- Bentuk baris (urut): website (❌/✅ + umur + "PERNAH dipakai N CA ☠️") -> akun X (❌/✅ + umur +
  follower + reuse + indeks ID + "pernah ganti nama Nx") -> audit (mint/freeze atau anti-rug RH) ->
  `PUTUSAN BOT:` + alasan dalam tanda kurung (`website x · X x`) -> `🕐 dd/mm/yy hh:mm`.
- Satuan umur dari lapangan: `637 hari lalu` / `10254.6 hari lalu`; domain yang umurnya tak terbaca
  ditulis `dibuat ? (umur domain gak kebaca)` — itu bukan error, jangan diganti angka karangan.

Detail yang menentukan benar/salahnya:
1. **Probe scanner bukan sumber umur/follower.** `probe-x-web?username=<h>` cuma balikin
   `{status, handle, http, website, bio, sumber}`. Umur & follower HARUS dari fxtwitter
   (`user.joined` + `user.followers`), dan di-cache per handle (~1 jam) — tanpa cache, tiap notif
   grup menambah satu panggilan jaringan dan notif telat beberapa detik.
2. **Impor blok dibungkus `try/except`** dengan baris ringkas cadangan (pakai field `g1_x` / `g2_domain`
   yang sudah ada di `v.gates`). Impor yang gagal TIDAK boleh bikin notif kosong — buktikan dengan
   mematikan impor sementara dan melihat pesan tetap terkirim.
3. **Blok ini murni TAMPILAN.** Gerbang beli Solana dan "tanpa filter"-nya RH tidak disentuh;
   sebutkan eksplisit ke operator supaya tidak dikira pelonggaran/pengetatan filter.

Cara menguji tanpa mengirim ke grup sungguhan:
- Bangun builder notif ASLI dari modul (`layak_beli`), ganti objek Telegram dengan tiruan yang
  mengumpulkan `sendMessage` ke list, lalu cetak isi pesannya — cek tiga hal: blok ada, baris
  `PERNAH dipakai N CA` muncul, dan `PUTUSAN BOT` muncul.
- Untuk RH, panggil `_rh_syarat_blok` langsung dengan data uji bentuk asli (web dipakai 24×,
  X umur 637 hari/620 follower, anti-rug gagal) — follower diambil live dari fxtwitter, jadi tidak
  perlu menunggu koin nyata.
- Sesudah patch: `py_compile` semua berkas yang disentuh, `pm2 restart hoodsniper`, lalu baca banner
  boot + cari `Traceback` sebelum melapor. Backup tiap berkas (`backups/<file>.<ts>-pre-syaratgrup`).
