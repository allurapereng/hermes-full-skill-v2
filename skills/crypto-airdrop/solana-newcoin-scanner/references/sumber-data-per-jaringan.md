# Sumber data per jaringan

## Sumber data per jaringan

Dexscreener TIDAK punya pair jaringan Robinhood. Lihat
`references/sumber-data.md` untuk urutan sumber yang benar, jebakan `pairToken`
bukan ETH, kuota @tokenscan, dan cara menjodohkan balasannya.

### Harga hidup koin Robinhood — hitung SENDIRI dari rantai (jangan pakai API)
API pihak ketiga semuanya kena batas laju kalau dipanggil borongan (diukur:
shrine 429 untuk ~70% permintaan, GeckoTerminal 429 ~100% setelah ~50 panggilan,
hoodexplorer cuma punya ~3 dari 60 koin baru). Yang **tidak** dibatasi: RPC.
```
curve()        dipanggil pada KONTRAK TOKEN -> alamat kurva (0x…)
quoteReserve() pada kurva   -> cadangan token pasangan
pairToken()    pada kurva   -> token pasangan (BUKAN selalu ETH!)
tokenReserve() pada kurva   -> cadangan koin itu sendiri
totalSupply(), decimals() pada token (cached, hampir tak berubah)
harga = (quoteReserve/1e18) / (tokenReserve/10^dec) * hargaUSD(pairToken)
mcap  = harga * (totalSupply/10^dec)
```
- **RPC publik tunggal = jebakan paling mahal di rantai ini.**
  `4663.rpc.thirdweb.com` membatasi laju dengan ketat: diukur **1 dari 12**
  permintaan lolos, sisanya HTTP 429 "public-good RPC with strict rate limits".
  Akibatnya pemeriksa umur koin DIAM-DIAM gagal (return None) dan koin lama
  lolos ke notif. Pakai `app/rpc.py` (kolam endpoint + failover + pelacakan
  kesehatan), JANGAN `c.post(RPC, ...)` langsung. Daftar endpoint resmi untuk
  chain 4663 ada di `https://chainid.network/chains.json`.
- **RPC pribadi di VPS**: `web/rpc_proxy.py` (PM2 `rpc-cache`, port 8546) =
  cache + penggabung panggilan + failover. `app/rpc.RPC_DAFTAR[0]` menunjuk ke
  `http://127.0.0.1:8546`. Hasil ukur: 600 panggilan 100% berhasil (dari ~20%),
  sapuan ulang 4x lebih cepat, `curl http://127.0.0.1:8546/status` untuk statistik.
  TTL panjang hanya untuk selector yang memang tetap (curve 0x7165485d,
  totalSupply 0x18160ddd, decimals 0x313ce567, pairToken 0x3de35b79, owner
  0x8da5cb5b, name/symbol); `quoteReserve` 0x9da771f4 dan `tokenReserve`
  0xcbcb3171 HARUS TTL pendek (berubah tiap blok).
- **Node publik Robinhood BUKAN archive node.** `eth_getCode` pada blok yang
  lebih tua dari beberapa detik dijawab "historical state … is not available".
  Jadi umur koin TIDAK BISA diperiksa dengan eth_getCode; pakai `eth_getLogs`
  milik token itu sendiri (ada log sebelum batas umur = koin lama).
- **`eth_getLogs` di rantai ini: maks 1.000.000 blok per query** dan
  **maks 10.000 log yang cocok**. Jendela 990k blok gagal untuk koin rame
  ("logs matched by query exceeds limit of 10000") -> siapkan jendela sempit
  (~40k blok) di beberapa umur berbeda sebagai cadangan.
- **Batas berbeda antar node.** Query getLogs besar yang DITOLAK satu endpoint
  sering DITERIMA yang lain. Failover harus juga memperlakukan galat tingkat
  query ("exceeds limit"/"timeout"/"range") sebagai alasan pindah endpoint —
  kalau tidak, proxy/klien menyelamatkan jawaban galat node pertama dan hasilnya
  jadi "tidak pasti".
- **Setelah mengubah skrip yang dijalankan PM2, restart WAJIB diverifikasi.**
  `pm2 restart <nama> --update-env` lalu pastikan perilakunya benar-benar
  berubah (`ss -ltnp | grep <port>`, waktu mulai proses). Dua kali dalam sesi ini
  proses lama masih melayani port setelah `restart`, sehingga perbaikan kode
  tampak "tidak bekerja".
- **Timestamp event ≠ waktu rilis.** Event `new_pool`/graduate membawa waktu POOL
  dibuat; token 4 hari bisa tampak "baru 7 detik". Periksa umur betulan
  (eth_getLogs) di SATU tempat pusat (`mesin` langkah 3a-bis) supaya berlaku
  untuk SEMUA sumber — telinga Gecko/Dexscreener juga bisa membawa koin lama.
- **Pemegang (holders) hitung sendiri dari rantai**, jangan andalkan
  hoodexplorer (kuota 2.000/hari, sering kosong). `app/holder.py`: Transfer logs
  -> `balanceOf` borongan -> `eth_getCode` buang kontrak -> top10/terbesar hanya
  dari dompet. Kontrak kurva/pool SELALU jadi "pemegang terbesar" kalau tidak
  dibuang -> angka "top10 70%" menyesatkan.
- **Punja mati di saklar jaringan**: `app/kendali.py` + `data/kendali.json`
  (robinhood/solana + per-kategori uniswap v4 / pumpswap / pump.fun / dll).
  Dibaca ulang tiap loop, jadi on/off TANPA restart. Dipakai dari panel DM
  (`/kendali`, `/dex pumpswap off`) dan dari `mesin` (sebab_gugur="kategori_mati:…").

- **Kemampuan endpoint Robinhood Chain TIDAK sama (hasil ukur nyata).** Untuk
  `eth_getLogs` HANYA `https://rpc.mainnet.chain.robinhood.com` yang bekerja;
  yang lain menolak dengan cara berbeda-beda:
  `robinhood-rpc.publicnode.com` -> 403 "Archive requests require a personal
  token"; `robinhood-mainnet-rpc.blockreq.com` -> "public endpoint only serves
  recent blocks (last 1024)"; `rpc.ordofi.network` -> "the network is busy";
  `4663.rpc.thirdweb.com` -> "Log response size exceeded" + 429 ketat.
  Konsekuensinya: failover WAJIB memperlakukan galat tingkat query sebagai
  alasan pindah endpoint untuk SEMUA metode kecuali `eth_call` (di situ galat
  revert = jawaban sah). Kalau tidak, klien berhenti di endpoint penolak dan
  hasil pemeriksaan umur jadi None ("tidak pasti") -> koin lama lolos.
- **RPC pribadi harus PARAREL dan INGAT endpoint yang sanggup `eth_getLogs`.**
  Ukur nyata: 600 panggilan `balanceOf` = 24 kelompok; dikirim berurutan ->
  **6,3 detik per koin**. Dikirim pararel (4 worker) -> **0,5 detik**. Selain
  itu, ingat endpoint yang benar-benar bisa getLogs (`_bisa_logs` di proxy):
  kalau tidak, tiap kueri mengulang percobaan ke endpoint yang memang menolak
  (publicnode "Archive requests require a personal token", blockreq "only
  serves recent blocks (last 1024)", ordofi "network is busy", thirdweb "Log
  response size exceeded") dan hasilnya jadi "tidak pasti".
- **Jeda endpoint jangan panjang untuk galat angkut.** Satu kali timeout pernah
  memberi jeda 120 detik ke endpoint yang justru SATU-SATUNYA sanggup getLogs
  -> seluruh pemeriksa umur koin mati. Pakai jeda pendek (5 detik) dan jangan
  tandai endpoint sakit karena galat TINGKAT QUERY (jendela terlalu lebar).
- **Penghitung pemegang: jendela log disesuaikan UMUR koin, digulir MAJU.**
  Koin yang baru dilihat 2 menit lalu tidak perlu menyapu 3 jam. Gulir MAJU
  (bukan mundur): versi mundur pernah bikin pemegang awal hilang pada koin
  yang keramaiannya didominasi bot/pool (terukur 115 dompet -> 0). Batasi
  jumlah kueri (6) + alamat (600), dan `eth_getCode` cukup untuk 30 saldo
  terbesar (kontrak penahan koin selalu di kelompok teratas) — memanggilnya
  untuk SEMUA alamat itu 10-40x pemborosan tanpa beda hasil.
- **"0 pemegang" vs "query gagal" WAJIB dibedakan.** Notif pernah menampilkan
  `Holders [?]` karena `if not saldo: return None`. Sekarang: ada jawaban tapi
  kosong -> `0` (jujur, koin kurva yang seluruh pasokannya di kontrak); tidak
  ada jawaban sama sekali -> `None`. Sebagian besar gagal -> tandai `sebagian`,
  jangan simpulkan 0.
- **Baris audit "Token Program [ERC-20]" sama sekali tidak membedakan** (untuk
  EVM nilainya selalu sama). Diganti baris **Kreator** (dompet pembuat pernah
  merilis CA lain?) yang hasilnya beda-beda per koin.
- **Website dan Akun X: pemakaian ULANG harus MERAH, bukan hijau.** Punya
  website/X saja tidak cukup — kalau domain/handle itu sudah dipakai CA lain,
  barisnya ❌ (dipakai dari `domain_pakai`/`x_pakai`). Akun X sudah begini;
  Website sempat hanya `bool(domain)` sehingga selalu hijau.
- **Mint/Freeze Authority: hijau HANYA kalau terbukti.** Kesimpulan lama
  `lepas = (owner == "")` menganggap "owner() gagal dibaca" sebagai
  "kepemilikan sudah dilepas" -> setiap kontrak berfungsi mint selalu
  dihijaukan tanpa bukti. Sekarang `lepas` hanya True kalau `owner()`
  mengembalikan 0x000…0. Terbukti bisa ❌: kontrak yang benar-benar punya
  `mint(address,uint256)` di bytecode -> `❌ Active · ada fungsi mint`.
  Baris ini juga WAJIB lewat kolam RPC: `app/evm_audit.py` masih memakai
  `4663.rpc.thirdweb.com` langsung, jadi hasilnya kosong dan tampil `❔ [?]`.
- **Status "Punya Pool" dibaca dari RANTAI, jangan menunggu Dexscreener.**
  Kurva punya `graduated()` (0xe7c2b772): True = sudah punya pool.
  Tanpa `curve()` sama sekali = token tidak pernah ada di kurva launchpad ->
  `evm_phase="tanpa_kurva"` dan dianggap sudah punya pool. Koin 0 menit belum
  terindeks Dexscreener, jadi tanpa ini barisnya terus `[?]`.

- **Pararel per-permintaan WAJIB dibatasi GLOBAL (semaphore), bukan per-panggilan.**
  Pararel 4 worker di dalam satu permintaan tampak bagus sendirian (0,5 detik),
  tapi begitu scanner + panel + alat lain memanggil bersamaan, 4xN permintaan
  serentak menghantam SATU node -> node melambat -> httpx timeout -> terukur
  `holder` 18 detik dan `lebih_tua` 12-15 detik. Perbaikan: `threading.
  BoundedSemaphore(6)` mengunci tiap `post` ke atas, timeout klien 12 detik
  (bukan 25). Sesudahnya: `holder` 0,55-0,91 detik, `lebih_tua` 0,14-0,17 detik,
  `gagal=0`. Tetap ukur SESUDAH perubahan apa pun — regresi ini baru terlihat
  dari pengukuran jalur notif, bukan dari uji satu koin.
- **Jangan buang endpoint yang sanggup `eth_getLogs` hanya karena sedang jeda.**
  Saringan jeda membuat permintaan jatuh ke endpoint yang memang menolak, dan
  setiap percobaan itu menambah beberapa detik. Untuk `eth_getLogs`, urutkan
  yang sanggup lebih dulu TANPA saringan jeda.
- **Baris audit yang cuma menampilkan `[?]` harus dibuang, bukan dibiarkan.**
  `Volume 24j` dihapus: untuk koin yang masih di kurva Dexscreener tidak punya
  angka volume sama sekali, jadi barisnya selalu `[?]`. Sama seperti
  `Token Program [ERC-20]` -> diganti/dibuang. Sisa baris audit yang berbicara:
  Mint Authority, Freeze Authority, Kreator, Punya Pool, LP Ratio, Likuiditas,
  DEX Paid, Holders, Website, Akun X (10 cek).
- `https://4663.rpc.thirdweb.com` menerima **maks 25 panggilan per batch**
  (lebih dari itu -> HTTP 413 "batch of N exceeds the limit of 25 calls").
  Pakai `eth_call` borongan, bukan per koin.
- Hasil ukur: **1000 koin ≈ 12 detik**, tanpa 429. Ini tulang punggung panel.
- Cache `curve/pairToken/supply/decimals` di tabel `robin_meta` (jarang berubah)
  -> tiap sapuan tinggal 2 panggilan per koin.
- Koin yang sudah graduate (uniswap v4) `curve()`-nya revert/kosong -> pakai
  Dexscreener (batch 30 alamat sekali panggil).
- **Harga awal rilis**: cadangan kurva terkecil yang pernah terlihat untuk token
  pasangan itu = keadaan sebelum ada yang beli (tabel `boot`). Dipakai sebagai
  dasar % naik sejak rilis. Contoh terverifikasi: pasangan ETH -> 1,68 ETH
  (≈$4.053), pasangan `0x1d11f0…` -> 366,86 (≈$2.686).
- Verifikasi rumus: `hood.pasar()` (shrine) pernah lapor $2.686 untuk koin yang
  sama -> cocok. Rentang "mcap rilis" khas Robinhood: $2,6K-$5,4K.

### Selisih angka vs Dexscreener
Untuk koin Solana mcap dari Dexscreener bisa jauh lebih besar dari kenyataan
(contoh: mcap $357M dengan likuiditas $29K). Jangan pakai sebagai patokan
sebelum dicek likuiditasnya.

