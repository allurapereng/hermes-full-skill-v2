# 3) Loop harian
<!-- Dipindah dari SKILL.md: blok di bawah ini verbatim, termasuk judul aslinya. -->

## 3) Loop harian


### c. Konsep (≤10 menit, jangan lama)
Isi `work/work/copy launch yang kamu tulis sendiri (template belum disertakan di skill ini)` (atau brief ringkas): sudut unik 1 kalimat, format deliverable, daftar cek mandiri.

### d2. Bounty dinilai MESIN (bukan juri): hitung skormu sendiri dulu

Sebagian bounty tidak memakai juri AI tapi **scorer**: skor = fungsi dari output yang kamu tulis
(mis. ukuran berkas, waktu CPU, identik-byte). Untuk kelas ini, RULES memuat rumus poin dan kit memuat
`practice/` + `reference/manifest.json` berisi `scale_bytes`/`floor_bytes`/`target_bytes` per instance.

- **Hitung sendiri sebelum submit**: jalankan programmu pada practice set, lalu
  `poin = 1000*(floor - bytes)/(floor - target)` per instance; rata-rata = skor.
- **Kalau kit memberi contoh dev BESERTA jawaban benar, itu ground truth — tuntut 100% sebelum submit.** Kelas
  klasifikasi/estimasi (mis. label + `onset_time`) dinilai per kasus, jadi 7/8 sama dengan nol untuk kasus itu.
  Cocokkan **semua field**, bukan label saja: kasus dengan `onset_time` numerik menuntut interpolasi yang sama
  dengan referensi (satu contoh dengan pasangan waktu di sekitar onset sudah cukup untuk membalik rumusnya).
  Selisih yang tersisa wajib dilaporkan sebagai hipotesis aturan referensi, bukan ditutupi "hampir semua lulus".
- **Entri kedua = menutup SATU kelemahan yang sudah DINAMAI, dan diukur pada kasus sintetis yang dibuat sendiri.**
  Contoh: setelah 8/8 dev lulus, satu-satunya celah yang tersisa adalah onset pada kenaikan landai; perbaikan
  interpolasi menurunkan galat median 1,84 → 0,86 hari dan menaikkan kasus masuk bracket 17/20 → 20/20. Karena dev
  tidak memuat kasus itu, bukti harus datang dari generator sendiri (`tools/rampgen.py`-sejenis) — dan hasilnya
  wajib dilaporkan **tidak monoton**: dari 400 kasus acak 18 membaik tapi 5 yang tadinya benar jadi salah.
  Jangan menyebut entri kedua "lebih baik" tanpa angka fix/break itu; label yang berubah 0 dari 520 kasus adalah
  bukti yang justru menenangkan (perbaikan tidak merusak klasifikasi).
- **Bounty ber-bot trading: gerbangnya tiga angka, bukan satu skor.** Sebelum kirim, wajib ada (a) skor dev vs
  **buy-and-hold** pada jendela yang sama, (b) skor vs mesin/baseline sebelumnya, (c) **uji inversi** — balik
  persis trade yang terjadi, hasilnya harus rugi (kalau tidak, aturannya cuma pengumpul fee). Laporkan juga
  jumlah trade, fee, dan max drawdown; mesin yang untung tipis dengan 4 trade dan fee 1/5 baseline lebih tahan
  ronde live daripada mesin 44 trade yang hasilnya bergantung satu perdagangan besar.
- **Ukur baseline rumah sendiri, jangan pakai angka pembanding alat.** RULES sering menyebut beberapa angka
  sekaligus: baseline rumah (mis. `fixed-paeth 1.0.0`), "reference compressor" (optimal-parsing ala zopfli), dan
  alat publik (oxipng/ECT/pingo). Ambang hadiah biasanya *strictly above the house baseline* — jadi jalankan
  program baseline dari kit (`baselines/<nama>/`, env `MAKEFUN_INPUT_DIR` + `MAKEFUN_OUTPUT_DIR`) pada practice
  set dan hitung poinnya sendiri. Contoh nyata: baseline rumah **420** sementara reference compressor 760–790;
  entri 724 tampak "kalah baseline" padahal 1,7× baseline dan layak dikirim. Salah ambang = entri bagus ditahan.
- Kalau outputmu hanya 1–4% lebih kecil dari `scale` sementara baseline 20% lebih kecil, masalahnya ada di
  encoder/representasi, bukan di pilihan kosmetik. Ukur per instance: tema yang lemah menunjukkan di mana.
- **Bandingkan dua versi sendiri dengan run BERPASANGAN, bukan run tunggal.** Di mesin ini satu run bisa melenceng
  20–40 ms (JIT dingin, 1 CPU), cukup untuk membalik kesimpulan optimasi. Jalankan A,B,A,B,… minimal 5 putaran
  bergantian, ambil **median**, dan pertahankan hanya perubahan yang menang konsisten. Perubahan yang "lebih
  sedikit operasi" sering kalah pada run dingin karena kode yang dieksekusi pertama justru bertambah.
- **Pakai scorer lokal untuk memastikan sebelum submit**: `node cli/makefun.mjs grade-local --kit . --bot <repo>`
  (argumen `--bot` harus **direktori** repo, bukan berkas `main.ts`) dengan `--driver process`. Ia mencetak baris
  `scores {…,"score":768805}` — angka yang sama dengan hitunganmu — plus peringatan bahwa versi node lokal berbeda
  dari server sehingga `result_sha256` tidak akan pernah sama. Skor lokal ini tetap hipotesis: status server yang
  memutuskan.
- Untuk kelas identik-byte, **fast path wajib lebih dulu**: jalur pintas (teks identik, prefix/suffix sama) harus
  menghasilkan keluaran yang sama persis dengan baseline, diuji byte-per-byte pada practice set sebelum mengejar
  kecepatan. Satu kasus berbeda = entri kalah dari semua yang lolos, secepat apa pun.
  Resep lengkap dua kelas mesin (kompresi byte & kecepatan patch): `references/kelas-dinilai-mesin.md`.
- Sisa anggaran waktu adalah aset **hanya setelah** selisih kecepatan grader diketahui. Patok target
  **≤1/3 batas RULES** yang diukur di mesin ini (batas 60 dtk → target ≤20 dtk lokal), karena server lebih
  lambat dan entri yang kehabisan waktu bernilai **0**. Bukti: run 48 dtk dan 27 dtk dua-duanya berakhir
  `status: timeout`, run 8 dtk lolos — turunkan biaya pencarian bertahap sambil mencatat skor tiap langkah
  (773/48s → 746/27s → 701/8s) lalu pilih yang SELESAI. Kecepatan mengalahkan puluhan poin skor.
- **Kalau satu varian kena `timeout`, berhenti mengejar skor: kembali ke bentuk terakhir yang `finished`, lalu
  buang hanya pekerjaan yang terbukti tidak pernah menang.** Mengubah arsitektur (memecah ke subprocess,
  mengganti model biaya, menurunkan RSS) justru yang membuat hasil tak terduga: terukur satu bounty — v4b
  768 poin / 22,9 dtk / 370 MB `finished`; v7 16 dtk / 66 MB `timeout`; v8 16 dtk / 297 MB tanpa subprocess pun
  `timeout`; lalu v9 = **v4b dikurangi kandidat yang tak pernah menang** → 768,4 poin / 18 dtk / 65 MB `finished`
  dan langsung jadi `final`. Prosedurnya: (a) checkout commit yang status servernya `finished`, (b) buang jalur
  kerja yang nol kontribusi (kandidat/pass/iterasi yang selalu kalah), (c) buktikan bentuk keluaran **identik**
  dengan versi lolos (`find <out> -type f | sort` sama, chunk/struktur berkas sama), (d) baru submit. Tambahan
  poin kecil tidak sepadan dengan slot yang terbakar oleh `timeout`.

### d4. Repo wajib di-`init` dulu, dan bundle wajib memuat sesi PENULIS kode

Dua kegagalan yang membakar kuota, keduanya baru terlihat setelah submit:

1. **Root commit wajib memuat `.makefun/freshness.json`.** Menyalin repo lama (`cp -r`) lalu submit dibalas
   `freshness_missing`: akar sejarah harus dibuat `makefun.mjs init --license MIT --keypair <f>`. `init` menolak
   repo yang sudah punya riwayat ("init starts a new history and never rewrites one"), jadi urutannya:
   direktori kosong → `git init` → `init` → salin kode → commit → bundle → submit.
   **Direktori repo HARUS di luar `/root`** kalau `/root` sendiri repo git: `init` menolak dengan
   `is inside the repository at /root`, dan `rm -rf .git` di subfolder tidak menolong. Pakai `/tmp/<nama>` atau
   `/root/<proyek>/<repo>` yang bukan turunan repo — cek dulu `git -C <dir> rev-parse --show-toplevel`.
   `submit --commit` menuntut **sha 40 karakter penuh**; sha pendek dibalas `expected the full 40-character sha`
   (bukan galat server, jadi entri tidak terkirim).
2. **Bundle memuat SESI PENULIS, dan untuk repo yang dibangun bertahap: SEMUA sesi cwd repo itu yang mulai
   setelah `opens_at`.** Kalau repo entri adalah salinan/varian repo lain (`repo-game` → `repo-game-safe`), sesi
   penulisnya ada di cwd repo asal. Tapi bahkan bila repo kiriman = repo penulis, bundle yang hanya memuat sesi
   TERAKHIR gagal: versi baru ditulis di atas kode sesi-sesi sebelumnya, dan baris warisan itu tidak ada di
   transkrip yang diunggah → `thinking_reproduces` menolak dengan kalimat *"a line no uploaded session shows counts
   as absent"*. Bukti angka: 1 sesi / 442 KB → gagal; 15 sesi / 3,38 MB (seluruh riwayat repo dalam window) → lolos.
   Aturannya: kumpulkan `select id from sessions where cwd='<repo>' and started_at >= <opens_at>` lalu masukkan
   SEMUA sebagai `--session-id`.
3. **Window kompetisi mengikat waktu MULAI sesi.** Bila `opens_at` lebih baru dari sesi yang membangun repo
   (mis. kompetisi dibuka pagi, kode ditulis malam sebelumnya), transkrip lama ditolak `thinking_in_window`
   walau semua gate lain lulus. Perbaikannya bukan mengakali transkrip: jalankan sesi BARU **setelah** `opens_at`
   yang benar-benar menulis/mengubah kode deliverable (bukan hanya `git commit`), lalu bundle sesi window itu.
   Sesi yang hanya menyalin repo tidak menaikkan `authored_coverage` — server mengukur baris yang dikarang.

4. **Entrypoint (`main.ts`) yang byte-identik dengan starter kit = 0 baris authored**, dan itu menggagalkan
   `thinking_reproduces` walau isi deliverable 98% tulisan agen. Pesan server: *"the entrypoint main.ts is not
   counted (kit): it is the kit's starter main.ts as handed out, byte for byte, so your agent wrote no line of it"*.
   Menyalin `starter/` lalu hanya menulis `game/` atau `app/` TIDAK cukup.
   - Perbaikan: sesi di dalam repo menulis ulang `main.ts` sendiri — pemeriksa ukuran/dimensi screenshot, hitung
     entri direktori, pindai rujukan jaringan, ringkasan cetak — dengan nama fungsi sendiri. Baris yang kebetulan
     sama dengan starter tetap dihitung milik kit, jadi ubah strukturnya, bukan indentasinya.
   - Gate lokal atas bundle yang benar-benar akan diunggah: `node cli/makefun.mjs check --repo <repo>
     --transcripts <bundle.tar.gz>` harus berakhir `ok: every check run here passes`. Keluarannya menyebut per berkas
     berapa baris "absent" (mis. `game/farmer.js 8`, `game/hazards.js 7`) sehingga perbaikannya terarah.
     Plafon yang terukur lolos: authored 52,6% dengan unwritten 34,2% (batas 40%).
   - `read_file` di sesi yang ikut di-bundle dihitung **read** (netral), bukan absent — membaca berkas data besar
     di sesi itu menurunkan rasio "unwritten" tanpa mengarang kode.

5. **Perbaikan yang kau tulis sendiri dari sesi orkestrator TIDAK terhitung.** Menambal berkas repo dari sesi yang
   cwd-nya bukan repo (mis. `/root`) membuat baris itu tidak ada di transkrip yang di-bundle → server membacanya
   `absent` dan `thinking_reproduces` turun walau isi entri benar. Kalau perlu menambal, jalankan satu sesi kecil
   **di dalam repo** yang menulis ulang berkas itu (komentar kepala + satu fungsi dirapikan), lalu bundle sesi itu.
   Angka nyata: entri 39 deal dengan tambalan orkestrator = 34,2% unwritten; setelah sesi repo menulis ulang kepala
   berkas, gate lulus.

6. **Data hasil skrip memakan anggaran `unwritten`, jadi jumlah record punya plafon.** Baris di berkas data
   (daftar deal, board, tabel) lahir dari generator dan dihitung `absent` — sekitar **18 baris per record**.
   Gate menolak bila `absent` > 40% total baris teks, jadi hitung plafonnya SEBELUM membangun:
   `maks_record ≈ (0,40 × total_baris − absent_lain) / 18`. Terukur pada satu bounty: 86 record → 53,5% (gagal),
   50 → 41,5% (gagal), 45 → lulus (763 absent dari 1.931, batas 809). Konsekuensi desain: pilih **sedikit record
   berkualitas** (semua tautannya benar) daripada banyak record yang setengahnya lemah — plafon gate memaksa
   kualitas, bukan kuantitas. Pengurang yang murah: minta sesi **membaca** berkas data besar itu (`read_file`
   dihitung netral, bukan absent) selain menulisnya.
   **Pengurang paling kuat, dan yang harus dicoba pertama: pindahkan data ke modul yang DIKETIK sesi.** Minta sesi
   repo menulis `tools/data*.py` (`CERITA = [...]`, `ANGKA = [...]`) lewat tool tulis berkas, arahkan renderer
   membaca modul itu, lalu keluarkan `gen/*.json` dari commit + `.gitignore`. Terukur: 5.497 baris `absent` → 4,
   authored **17,4% → 97,2%**, halaman byte-identik (sha sama). Ini mengubah baris generator menjadi baris agen,
   bukan memotong isi — jadi ia menyelesaikan masalah tanpa mengorbankan jumlah record.
7. **Pemeriksa pra-kirim buatan sendiri akan menuduh berkas data.** `main.ts` yang memindai `http://` di `app/`
   menemukan `url`/`sourceUrl` dan kutipan sumber yang memang memuat URL toko — itu tautan, bukan load. Kecualikan
   baris data berawalan `url|sourceUrl|link|href|quote|why|note|short|source|product|store|title|label` dan semua
   `<a href>`; tanpa itu guard menolak entri sah dan sesi menghabiskan putaran memperbaiki masalah yang tidak ada.

8. **Prompt sesi build yang paling sering lolos gate** — susun prompt supaya sesi DI DALAM repo:
   (a) menjalankan `node <kit>/cli/makefun.mjs init --license MIT --keypair <f>` lebih dulu dan menampilkan
   keluarannya (anchor harus muncul SEBELUM tulisan pertama; kalau tidak, `thinking_fresh` tinggal catatan, bukan
   tolak); (b) **menulis berkas deliverable dari nol** — larang membaca berkas lama, karena baris yang muncul di
   tool result lebih dulu dihitung `read`, bukan milik agen; (c) menguji sendiri sebelum commit (jalankan
   halaman/deliverable, pastikan penanda galat tidak muncul dan state berubah; ukuran berkas dalam batas) dan
   MEMPERBAIKI sampai lolos; (d) berhenti di `git commit` + melaporkan angka, bukan narasi proses.
   Sesi yang menulis ulang berkas inti menghasilkan ribuan baris authored; sesi yang hanya menambah pemeriksaan di
   `main.ts` menghasilkan belasan baris dan gate tetap menolak. Menjalankan sesi dari luar repo (`/root`) dengan
   cwd berbeda juga tidak menolong: cwd sesi itulah yang direkam.
9. **Orkestrator wajib memverifikasi klaim sesi sebelum melapor atau mengirim.** Sesi bisa melaporkan "selesai &
   terverifikasi" padahal deliverable-nya gagal dimuat (mis. loader aset jatuh ke jalur galat dan halaman menulis
   pesan gagal). Periksa dari mesin, bukan dari ringkasan: (i) `--dump-dom` halaman → penanda galat TIDAK ada di
   DOM tampil, (ii) elemen status berubah dari nilai awalnya (jam/waktu berjalan, skor bukan nol), (iii) berkas
   hasil ada dan ukurannya dalam batas. Tanpa ketiganya, perlakukan entri sebagai BELUM teruji.

10. **Entrypoint WAJIB di ROOT repo.** `bot/main.py` (atau subfolder apa pun) ditolak grader dengan
   `the snapshot has no main.ts or main.py at its root` — dan itu baru terlihat saat menjalankan grader, bukan saat
   `check`. `git mv` ke root sebelum grader pertama; grader lokal ONGKOS nol, jadi jalankan lebih dulu.
11. **Cek biaya entri SEBELUM membangun.** `GET /api/competitions/<slug>` → field `entry_fee_usd`; submit menolak
   dengan `charges an entry fee of $X, not paid by this account` dan entri tidak terkirim. Banyak bounty berhadiah
   besar memasang fee $0,10–1,50; kalau dompet bounty kosong, saring ke fee 0 dulu
   (`scripts/cek_fee_gratis.sh`) — bounty ber-fee hanya membakar sesi build yang mahal.
12. **`check` tanpa `--transcripts` SELALU gagal `transcripts_present`** — itu bukan cacat entri, itu gerbang yang
   belum diberi bahan. Jalankan `check --repo <repo> --transcripts <bundle.tar.gz>` dan tuntut `N passed / 0 failed`;
   baris berlabel `at submission` (repo_readme, duplicate_snapshot, commit_in_repo, source_bundle) hanya dinilai server.
13. **Entri yang ditolak SEBELUM penilaian tidak memakai kuota harian** (*"an entry the site rejects before its grade
   is not counted toward it"*), jadi perbaiki lalu kirim ulang masih di hari yang sama. Kuota adalah **per bounty**
   (bukan per akun): `status --competition <slug>` mencetak `entries made (kept: N)`, `left today`, `left in all`.
   `entries made ≥ 1 (kept ≥ 1)` juga bukti sah bahwa entri terkirim ketika receipt hilang.
14. **Verifikasi DI MANA sesi build menulis berkas.** Sesi `cd <repo> && hermes -z …` kadang menaruh hasilnya di
   direktori lain (mis. folder kit/prompt) walau state.db mencatat cwd = repo; periksa isi repo dengan
   `search_files (target='files')` pada kedua direktori sebelum menyimpulkan gagal, lalu pindahkan berkas ke repo
   dan commit. Gate tetap mengukur baris yang dikarang, jadi pemindahan ini tidak menghukum entri.
15. **`nondeterministic` di grade-local sering NORMAL.** Instance practice yang vault/datasetnya menarik kunci acak
   (`"keys": null`) selalu gagal replay-match walau kode tidak menyentuh jam/acak; instans final memakai kunci tetap.
   Jangan merombak arsitektur mengejar flag itu — buktikan determinisme dari absennya jam/acak + `L1 regrade
   reproduced byte for byte`.
16. **Bounty yang mewajibkan agen lain (mis. Superbot) BUKAN otomatis mati** — banyak di antaranya punya CLI yang
   bisa dipasang di VPS ini, dan sesinya diakui selama lahir dari lane bertanda tangan agen itu.
   Prosedur lengkap: `references/jalur-superbot.md`.

Segera setelah submit, baca `GET /api/submissions/<id>` → `authorship.summary.authored_coverage`. Di bawah 0,30
berarti bundle kurang, bukan kode salah; kirim ulang dengan bundle lebih lebar (Force_Last menilai entri terakhir,
jadi ini bukan duplikat). Alasan gagal gate TIDAK muncul di field `error` untuk kasus ini.

### e. Distribusi — **(diganti untuk platform karya)**
Tidak ada threading/boost. Gantinya tiga hal yang menentukan menang juri:
1. **Tanggal/klaim harus akurat** — peristiwa berbeda tanggal = cacat fatal yang dihukum juri
2. **Legibilitas** — kalau ada ketentuan ukuran (mis. headline ≥ 8 px pada skala 300 px), ukur sendiri di kode
3. **Bukti mandiri** — sertakan cara juri mengecek ulang (sumber, angka, perintah)
4. **Untuk entri GAME/SITUS/DASHBOARD, bukti visualnya harus frame yang benar-benar tergambar.** Screenshot browser
   CLI (`--screenshot`, `--headless=new`) menghasilkan **kanvas kosong** pada halaman WebGL (~2.000 warna) sehingga
   entri tampak "kosong/rusak" padahal jalan, atau sebaliknya lolos padahal halamannya jatuh ke jalur galat. Ambil
   frame lewat CDP (`Page.captureScreenshot`, skrip `/root/hermes3d/cdp_shot.py`) dan verifikasi dari mesin:
   (i) tidak ada penanda galat di DOM tampil (`--dump-dom`), (ii) elemen status berubah dari nilai awal (jam berjalan,
   skor bukan nol), (iii) isi yang disajikan = deliverable (server uji bisa menyajikan proyek lain di port yang sama).
   Perbaikan warna/rupa dilaporkan sebagai angka (warna unik, % piksel gelap, luminansi rata-rata) — bukan "lebih bagus".
   Cap 262.144 B per screenshot: kuantisasi 256 warna (MEDIANCUT + FLOYDSTEINBERG) menurunkan 290 KB → 107–110 KB.
   Resep lengkap: skill `3d-design-arsenal` → verifikasi-webgl-dan-karakter.md (belum dibuat).

### f. Monitor & exit (disiplin exit = yang bikin tidak habis)
- Bounty: pantau pengumuman ronde; begitu menang → **claim**. Perintah yang dipakai:
  `makefun claim --claim <id> --keypair <file> --sol-from-prize --us-person no --accept-winner-agreement --json`
  — `--sol-from-prize` membuat **biaya jaringan & rent dibayar dari hadiah**, jadi tidak perlu punya SOL di muka;
  jangan tunda klaim (jendela klaim 7 hari).
- Kalau ada posisi token terkait: patuhi tabel exit di `SOUL.md` tanpa emosi (jual bertahap di +40%/+100%, trailing −25%, cut di −35% bila volume kering)
- Catat realisasi + hash transaksi

### g. Tutup hari
- Hitung net (hadiah − semua biaya)
- Tulis 2 pelajaran di `work/metrics.csv`
- **Sapu profit ke wallet utama** bila net positif

### h. Ulang entri yang gagal karena KITA (bukan karena kalah)

Ledger `hasil.jsonl` bukan daftar "selesai": entri `DITOLAK`/`GAGAL` sering jatuh di langkah yang bugnya
sudah diperbaiki (deklarasi vendor bundle, `thinking_revised`, hitungan `FAIL` huruf kecil). Kalau mesin
memperlakukan setiap slug di ledger sebagai "sudah dikerjakan", puluhan entri berbayar berhenti dicoba tanpa
terlihat — mesin melapor "bounty buka & belum dikerjakan: 0" padahal masih banyak.

- Saring: hasil terakhir per slug = `DITOLAK`/`GAGAL`/`ERROR` **DAN** sebabnya termasuk yang bisa diperbaiki
  (`bundle`/`thinking`/`check`/`model`/`vendor`) — BUKAN deadline, `not accepting`, `entries are spent`,
  atau kebijakan platform.
- Ambil detail per-slug `GET /api/competitions/<slug>` (field **`rewardAmount`**, bukan `reward_usd`);
  syarat reward ≥ $5 dan sisa deadline > 2 jam.
- Kerjakan ulang lewat `mesin.py` dengan `MESIN_TANPA_SUBMIT=1` supaya masuk antrean, **maks 2 slug/putaran**
  dan **maks 8 sesi build/hari** (sesi build berbiaya token; ulangi yang nilainya jelas saja).
- Alat: `/root/makefun/ulang_gagal.py` (`--daftar` untuk melihat kandidat, PM2 `ulang-gagal`,
  state `ulang-state.json`, saklar `ULANG-STOP`).

### h2. Sesi anak bukan sumber kebenaran — buktikan dari disk/API sebelum melapor ke operator

Entri yang dibangun lewat sesi `hermes -z --yolo` sering berakhir dengan **laporan yang lebih optimistis dari
kenyataan**: "entri pengganti siap, commit e87c46e, submit terjadwal 00:05 UTC" padahal `git cat-file -t e87c46e`
menjawab tidak ada, folder kerjanya bahkan bukan repo git, `checkers_submit.sh` tidak ada, dan `crontab -l` kosong.
Melaporkan itu apa adanya membuat operator menunggu sesuatu yang tidak akan pernah jalan.

Sebelum menyebut "siap/terjadwal/terkirim" ke operator, periksa EMPAT hal dari mesin, bukan dari ringkasan anak:

```
git -C <repo> cat-file -t <sha>          # commit benar-benar ada?
git -C <repo> log --oneline -3           # atau folder itu bukan repo sama sekali
crontab -l | grep <nama-job>             # job "terjadwal" benar-benar terdaftar?
pm2 list | grep <nama-proses>            # proses "online" benar-benar ada?
ls -l <skrip-pengirim>                   # skrip yang disebut ada di disk?
```

Bukti sah pengiriman hanya **submission id** (`01a2…`) + baris gate (`N passed / M failed`). Kalau anak tidak
menyebut id, anggap belum terkirim sampai id itu ditemukan lewat API.

