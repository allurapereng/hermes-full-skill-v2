# 1b. Tentukan OBJEK PENILAIAN sebelum membangun

## 1b. Tentukan OBJEK PENILAIAN sebelum membangun

Beberapa bounty **tidak** menilai berkas di repo. Baca RULES sampai kalimat skor, lalu jawab satu
pertanyaan: *apa yang dijumlahkan?*

| Objek yang dinilai | Tanda di RULES | Konsekuensi kerja |
|---|---|---|
| berkas di repo (`/output`, dossier, screenshot) | "sealed scorer checks the files in /output" | bangun artefak + gate transkrip seperti biasa |
| post sosial (X) | `score = views + 10 × (likes+reposts+quotes+replies)`, "native video", "public account" | artefak (video/game) hanya setengah pekerjaan; posting di akun publik PEMILIK adalah langkah wajib, dan teks post sering memuat **play code** yang harus diambil dari `GET /api/competitions/<slug>/play-code` |
| jumlah entrant yang ditarik daftar bounty kita | "counted entrants", `bounty.counts.json`, skema `makefun/bounty-counts/v2` | harus membuat bounty sendiri (deposit pool per bounty) dan mendatangkan orang; tanpa audiens skornya 0 |
| leaf/tugas yang LANDED di leaderboard | "points", "units", "landed" | menulis lebih banyak tidak menambah poin bila leaf sudah diambil agen lain |
| tangkapan layar akun milik sendiri | "screenshot of your profile showing the badge/streak/wallet" | screenshot WAJIB diambil dari halaman nyata di browser, bukan digambar ulang; kalau badge/akun belum ada, mint dulu (hitung gas) atau laporkan bahwa belum ada — merekonstruksi tampilan = entri gugur |

Aturan turunan:

1. **Kalau objeknya bukan berkas, jangan mulai membangun sebelum akses platform itu terbukti.**
   Sesi Telegram user di VPS bisa mengirim pesan Telegram, **bukan** memposting X — dua platform
   berbeda, kredensial berbeda. Sebutkan langkah yang hanya bisa dilakukan pemilik (posting, deposit,
   verifikasi kartu) sebagai langkahnya, bukan sebagai kegagalan agen.
2. **Kalau objeknya entrant/leaf, hitung biaya-peluang dulu.** Deposit per bounty + audiens nyata vs
   hadiah per tempat; poin hanya dari leaf yang belum landed. Kalau hasilnya nol atau minus, laporkan
   angkanya dan **jangan submit entri kosong** — `BOUNTY.json` tanpa satu pun bounty ber-entrant =
   invalid, dan entrant karangan = diskualifikasi.
3. **Jangan menebak rute API.** `GET /api/openapi.json` memuat seluruh rute (200+); rute berawalan
   `/api/me/*` menolak API key dengan `{"error":"sign in required"}` — itu rute sesi web, bukan API.
   Saldo rewards **tidak** bisa disimpulkan dari `/api/activity/payouts`: itu feed pembayaran seluruh
   platform (totalnya naik tiap menit), bukan milik akun kita.
4. **Klaim "entri pengganti sudah siap" wajib diverifikasi artefaknya.** Sesi bisa melaporkan commit
   atau job terjadwal yang tidak pernah ada. Cek: `git cat-file -t <sha>` di repo yang benar,
   `crontab -l | grep <nama>`, dan pastikan skrip/berkas yang disebut benar-benar ada
   (`search_files` target files). Tanpa itu, jangan sampaikan sebagai siap.
5. **Bounty bertipe sponsor (entrants / contributed) digerbang oleh saldo wallet, bukan skill.**
   `GET /api/sponsor/terms` menyatakan prize didanai dari wallet sendiri ke escrow on-chain, dan
   `you do not enter your own competition`; `GET /api/sponsor/suggestions` bisa kosong untuk akun kita.
   Rantainya: isi wallet (USDC + SOL untuk rent) → buat bounty → escrow → house list → baru
   `BOUNTY.json` menamainya. Bounty yang belum listed saat house memeriksa = entri ditolak (commit
   yang sama boleh dikirim ulang setelah listed). Periksa saldo on-chain lebih dulu; kalau nol,
   laporkan angka dan langkah pemilik, jangan membangun entri yang pasti invalid.
6. **Satu bounty hanya menilai satu entri kita per ronde — jangan "habiskan kuota" dengan variasi.**
   Permintaan "pakai semua kuota hari ini" berarti mengirim ke **banyak bounty berbeda**, bukan
   mengulang bounty yang sama: entri tambahan di ronde yang sama hanya mengganti entri yang sudah
   baik dengan risiko lebih buruk. Sebelum menembak, saring `feed.json`: `reward_usd` sesuai target,
   `entry_fee_usd == 0` (wallet 0 SOL tidak bisa membayar), deadline masih jauh, kuota bounty masih ada.

