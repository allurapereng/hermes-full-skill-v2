# Jebakan yang WAJIB diingat

## Jebakan yang WAJIB diingat
1. **pump.fun v2 tidak lagi mengirim log `Instruction: Create`.** Deteksi coin
   baru hanya dari discriminator `1b72a94ddeeb6376` pada baris `Program data:`.
   Filter teks lama bikin cuma 3 create/90s (harusnya puluhan).
2. **`info.header` (banner) Dexscreener BUKAN bukti bayar.** Menghitungnya sebagai
   "DEX PAID" membuat 55% coin salah masuk label PRIORITAS. Yang benar: `info.boosts`
   pada pair, atau daftar `token-boosts/latest/v1`.
3. **Cache daftar boost/profil Dexscreener minimal 60 detik.** Tanpa cache, tiap
   coin memanggil 2 endpoint -> ratusan request/menit -> rate limit.
4. **Cek handle X/TG HARUS sebelum `_host_simpan()`.** Kalau `x.com`/`twitter.com`
   masuk daftar "host buang" lebih dulu, akun X tidak pernah kebaca (gejala: semua
   notif `x=-`).
5. **Domain sampah dari deskripsi token**: tiktok.com, bcebos.com, 4plebs.org,
   news site, axiom-cdn.io. Butuh daftar blokir terpisah dari daftar launchpad.
6. **GeckoTerminal `name` berformat `NAMA / QUOTE`** (quote = SOL/WETH). Jangan
   jadikan QUOTE sebagai simbol coin; isi simbol dari Dexscreener.
7. **Base token WSOL/WETH/zero-address bukan coin baru** — saring sebelum diproses.
8. **`getProgramAccounts` untuk coin besar (holder ratusan ribu) sangat lambat.**
   Timeout 10s di jalur realtime, 25s di jalur scan manual.
9. **Update SQLite sebagian tidak boleh menimpa kolom lain dengan NULL** — filter
   hanya kolom yang benar-benar dikirim.
10. **Panel: argumen kedua `kirim(teks, chat_id)` adalah chat_id**, bukan payload
    data. Salah panggil -> chat_id jadi dict -> Telegram 400 -> notif hilang tanpa
    error yang kelihatan.
11. Gecko new_pools Robinhood sering **HTTP 429**; stonkfun bisa **403** kalau
    dipanggil agresif. Wajib backoff eksponensial, jangan hajar terus.
12. **DUA PROSES MENULIS SATU SQLITE = NOTIFIKASI MATI.** Panel (PM2
    `anazmedia`) dan scanner (PM2 `solscan`) menulis ke `data/solscan.db` yang
    sama. Menulis per koin dengan `commit()` sendiri-sendiri di penyegar panel
    (ratusan koin / 45 detik) membuat scanner kena `OperationalError: database
    is locked`. Gejalanya MENIPU: proses tetap `online`, panel tetap HTTP 200,
    tapi notifikasi berhenti — karena `simpan_koin()` dipanggil SEBELUM
    pengiriman, jadi satu galat tulis membatalkan seluruh langkah berikutnya.
    Bukti diagnostik: `grep -c "database is locked" data/out.log` lalu bandingkan
    waktu galat pertama dengan `MAX(t_lihat) WHERE dikirim=1`. Aturan:
    (a) penyimpanan **tidak boleh jadi gerbang hidup-matinya notifikasi** —
    pakai pembungkus yang tak pernah melempar (`simpan_koin_tenang`);
    (b) tulis borongan SATU transaksi (`executemany`) untuk sapuan massal;
    (c) `CREATE INDEX ON koin(lower(mint))` karena `UPDATE … WHERE
    lower(mint)=lower(?)` tanpa indeks memindai 30 ribu+ baris tiap koin;
    (d) ulangi penulisan yang kena kunci (backoff 0,3→2,4 detik), jangan menyerah;
    (e) `PRAGMA busy_timeout=15000` di SETIAP koneksi, bukan hanya `timeout=`
    saat `connect()`.
13. **Saklar jaringan ON ≠ jaringan itu discan.** `data/kendali.json` punya DUA
    tingkat: jaringan (robinhood/solana) DAN kategori per-DEX (pump.fun,
    jupiter, raydium, meteora, pumpswap, uniswap v4, flap, pons). Menyalakan
    `solana` saja tidak ada gunanya kalau kategori Solana semuanya `false` —
    setiap koin dibuang dengan `sebab_gugur="kategori_mati:<dex>"` dan dari luar
    tampak "bot Solana mati padahal sudah dihidupkan". Sebelum menyimpulkan
    "saklar rusak": baca `data/kendali.json` apa adanya, lalu cocokkan dengan
    `sebab_gugur` koin terakhir; perintah `/solana on` memang hanya mengubah
    tingkat jaringan. Uji perintahnya dari bot asli lewat akun user
    (`tools/tanya.py sniperrhsol_bot "/solana on"`) lalu BACA ULANG berkasnya —
    jangan percaya tampilan balasan bot sebagai bukti keadaan.

14. **Saklar SUMBER tidak ikut screenshot `_pulih` — "induk ON" tetap membunuh arus koin.**
    Koin dibuang diam-diam di gerbang `sumber_luar` (`masuk` naik, `lolos`/`gugur` nol,
    DB berhenti bertambah, log bersih). Gejala nyata: 385 koin dibuang / 15 menit.
    `set_induk` kini menyimpan & memulihkan `sumber` juga, dan log statistik mencetak
    `sumber_luar=` supaya ini terlihat. Kalau aliran 0 tapi jaringan ON: baca
    `data/kendali.json` bagian `sumber` DULU, lalu `pm2 restart solscan --update-env`
    dan konfirmasi `sumber_luar` berhenti tumbuh.
15. **PM2 tanpa systemd unit = satu daemon mati dan SEMUA panel/bot hilang** (kasus nyata:
    14 aplikasi `online` tapi daemon kosong setelah proses restart — karena tidak ada
    `pm2-root.service`). Unit dibuat: `pm2 resurrect --no-daemon` + `Restart=always`,
    `systemctl enable pm2-root`. Verifikasi layanan: `XDG_RUNTIME_DIR=/run/user/0
    systemctl --user ...` tidak dipakai — ini unit SISTEM (`systemctl status pm2-root`).

