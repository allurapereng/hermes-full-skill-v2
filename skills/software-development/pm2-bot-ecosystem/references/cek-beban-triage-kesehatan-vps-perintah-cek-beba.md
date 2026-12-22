# Cek beban & triage kesehatan VPS (perintah "cek beban")
<!-- Dipindah dari SKILL.md: blok di bawah ini verbatim, termasuk judul aslinya. -->

## Cek beban & triage kesehatan VPS (perintah "cek beban")


Operator minta angka, tapi yang dinilai adalah **temuan dari angka itu** — bukan salinan `uptime`/`free`.
Kumpulkan semua metrik dalam SATU batch, lalu sebut rasio + penyebab beban.

```bash
date; uptime; nproc; free -h; df -h / | tail -1
ps -e | wc -l; ps -eo stat,comm | awk '$1 ~ /Z/' | wc -l                 # jumlah proses + zombie
ss -s; vmstat 1 2 | tail -2                                            # koneksi + IO idle
pm2 jlist | python3 -c "import sys,json,collections as C;d=json.load(sys.stdin);print(len(d),C.Counter(x['pm2_env']['status'] for x in d))"
ps -eo rss,comm --no-headers | awk '{a[$2]+=$1} END{for(k in a) if(a[k]>50000) printf "%-16s %5.0f MB\n",k,a[k]/1024}' | sort -k2 -rn | head
ps -eo pcpu,pmem,etime,comm --sort=-pcpu | head -12                     # `comm`, BUKAN `args`
du -sh /root/.pm2/logs/* | sort -rh | head -5
```

- Pakai `comm`/`cut -c1-90`, bukan `args` mentah: baris peluncur Hermes bisa beberapa KB dan menenggelamkan seluruh keluaran.
- Tafsir: `load1 / nproc` = fraksi kapasitas (mis. 0.06 pada 8 vCPU ≈ 0,8% → CPU bukan hambatan). Sisa RAM dinilai dari
  `available`, bukan `free`; **swap 0** berarti lonjakan RAM langsung memukul OOM killer.
- **Beban rendah + satu mesin menyapu antrean tetap yang sama dengan kandidat 0 = hambatannya antrean, bukan CPU.**
  Tulis itu eksplisit (nama mesin · nomor putaran · ukuran antrean), jangan menyodorkan "semua aman, load 0.06".
- **`online` ≠ bekerja, `stopped`/`errored` ≠ rusak.** Entri `stopped` yang memang dimatikan operator bukan temuan;
  entri `errored` yang layanannya sudah digantikan proses lain juga bukan (sebutkan penggantinya) — tapi tetap ditulis.
- Tangga gejala → penyebab (load tinggi vs throughput nol, RAM tipis, disk sesak, zombie, koneksi estab menumpuk,
  log membengkak): `references/vps-load-triage.md`.

### Setelah menambal skrip yang sedang dipegang daemon

1. `python3 -m py_compile <skrip>` → bersih, lalu **uji instansiasi** kelas/fungsi yang diubah (impor + panggil
   `__init__`), bukan hanya "compile OK".
1b. **Rute/endpoint baru tidak hidup sampai prosesnya restart.** Server HTTP (termasuk `http.server` stdlib) memuat
   kode saat start; setelah menambah rute, `curl` ke rute itu masih menjawab `{"ok": false, "galat": "rute tidak ada"}`
   atau 404 walau kode di disk sudah benar. Jangan menyimpulkan tambalan gagal dari respons itu — `pm2 restart <nama>`
   dulu, tunggu port menjawab, baru uji. Bukti urutan yang benar: `grep -n '<rute>' <skrip>` (kode ada) → `pm2 restart`
   → `curl` balas 200/JSON hasil. Kalau setelah restart masih 404, baru itu masalah kode atau prefiks proksi.
2. Ambil **garis dasar galat**: `grep -c "<frasa galat>" /root/.pm2/logs/<nama>-out.log`.
3. Restart saat **jeda tidur** daemon: baca ekor log dulu (`pm2 logs <nama> --lines 10 --nostream`, saring
   `grep -vE "LeakWarning|_enter"`), cari baris `jeda <N>s`, baru `pm2 restart <nama>` — jangan memutus putaran yang sedang jalan.
4. Bukti sesudah: **penghitung galat TIDAK bertambah** (angka lama muncul lagi = belum teruji) **dan** ada baris log
   putaran baru ber-timestamp. Kalau penghitung bertambah, tambalan salah — jangan laporkan sukses.

5. **Menambal skrip besar: jangan bangun blok kode lewat string replacement.** `re.sub`/`str.replace` memproses
   escape di string penggantinya, jadi `"\n".join(...)` yang dikirim sebagai replacement menjadi baris baru sungguhan
   dan meninggalkan string tak tertutup (`SyntaxError: unterminated string literal`) di skrip daemon. Tulis blok
   pengganti ke berkas `.py` tersendiri, lalu sambungkan dengan skrip kecil yang membaca berkas target + berkas blok
   (potong dari penanda fungsi terakhir, tempel blok baru) — dan `python3 -c "import ast;ast.parse(open(p).read())"`
   setelah SETIAP sambungan. Cara yang sama dipakai untuk mengganti seluruh ekor fungsi tanpa menyentuh bagian atasnya.

**Jebakan kelas:** atribut yang hanya dipakai di **jalur pembersihan / bunuh-paksa** (mis. penanda `self.mati` pada
pekerja browser yang dipakai saat pekerja menggantung) paling gampang lupa diinisialisasi di `__init__`. Hasilnya
`AttributeError` senyap yang terulang **setiap putaran**, dan muncul tepat saat sistem sedang gagal — saat jalur itu
paling dibutuhkan. Inisialisasi semua penanda keadaan di `__init__`, dan perlakukan `Traceback` berulang di log daemon
sebagai cacat yang harus ditutup, bukan kebisingan.

### Notifier & state (pelajaran yang mahal)

- **Isi notifier WAJIB dibaca dari berkas state LIVE**, bukan blok teks tetap di dalam skrip. Notifier yang
  menempel laporan lama akan terus berbunyi soal target yang sudah selesai dan merusak kepercayaan laporan.
  Baris yang diminta operator untuk laporan berkala: fase aktif · progres % · URL yang SEDANG dikerjakan ·
  senjata/PoC yang terakhir dijatuhkan · temuan AKTIF.
- **Hitung hanya temuan AKTIF.** Item yang sudah ditandai `DITARIK`/retracted tidak boleh dihitung — kalau tidak,
  penarikan tetap tampil sebagai kemenangan.
- **Dua mode kirim:** (a) kadens yang operator minta (mis. tiap 2 menit) — kirim tanpa syarat "ada perubahan";
  (b) **notif INSTAN** begitu ada temuan baru. Simpan hash isi + `n_temuan` terakhir supaya restart tidak
  mengirim ulang pesan yang sama. Sediakan **saklar berhenti** berbasis berkas (mis. `queue/<nama>-STOP`) — hapus
  berkas = jalan, buat berkas = berhenti tanpa perlu membunuh proses.
- **Tandai item "SUDAH DIKIRIM" hanya setelah Telegram menjawab `ok`.** Menandai item "sudah dikenal" saat ia
  terlihat (bukan saat terkirim) membuat item hilang senyap: begitu muncul lebih banyak item daripada yang muat di satu
  pesan, atau jeda anti-spam belum lewat, sisa item tercatat dikenal tetapi tidak pernah dikirim — dan tidak akan pernah
  dikirim lagi. Simpan `terkirim: {<id>: {kunci, ts}}` (bukan `dikenal: [...]`), dan kiriman yang gagal diulang siklus
  berikutnya. Bukti sehat: jumlah item yang tampil di sumber == jumlah id di `terkirim`.
- **"Semua item, tanpa pengecualian" = bagi per pesan, bukan potong di N pertama.** Kirim daftar penuh dalam kelompok
  (mis. 5 item per pesan) berjarak 3–4 detik, lalu kirim sisanya sebagai pesan berikutnya; kiriman ulang dipicu saat
  **kunci status** item berubah (`kelas|jumlah_syarat_lulus|penanda`), bukan saat teksnya berubah — itu yang membuat
  "menunggu 11/16 → 13/16" terkirim tanpa mengulang pesan identik.
- **Data mahal (RPC/API berbayar) per item wajib lewat cache ber-TTL di disk** (mis. 30 menit, buang entri tertua saat
  melebihi plafon). Tanpa itu, notifier yang jalan tiap menit plus putaran pemeliharaan berkala memanggil endpoint yang
  sama berulang-ulang untuk koin yang sama sampai kuota habis.
- **Satu target = SATU proses.** Menjalankan salinan manual di samping salinan PM2 menggandakan permintaan ke
  target (pelanggaran rate/RoE dan merusak data bukti). Sebelum melaporkan apa pun, hitung prosesnya dan matikan
  salinan sendiri **per-PID** (jangan `pkill`/`pgrep -f` di VPS bersama), lalu buktikan hanya satu yang tersisa.
- **Satu berkas state, satu penulis yang memuat ulang dari disk tiap putaran.** Daemon yang memuat state SEKALI saat
  start lalu menulis ulang seluruh berkas tiap siklus akan **menghapus perubahan yang dibuat proses lain** (agen
  membuka posisi/mengubah setelan dari luar → hilang pada siklus berikutnya, tanpa galat apa pun di log). Perbaikan:
  panggil muat-ulang state di awal setiap putaran (`s = muat()` di dalam loop, bukan sebelum `while`), dan tulis
  perubahan dari luar lewat **fungsi milik engine** (`buka(state, ...)`, `set_...`) — jangan mengedit JSON-nya langsung.
  Bukti bahwa tambalan berlaku: perubahan luar masih ada setelah 2 siklus berjalan (bandingkan berkas state dengan
  keluaran proses di log), bukan hanya "sudah dipatch".
- **Telegram HTML menolak `<br>`**: pesan ber-`parse_mode=HTML` yang memuat `<br>` dibalas `HTTP 400 Bad Request`
  dan **tidak terkirim** — pakai baris baru sungguhan (`\n`), bukan tag HTML. Kalau perlu tahu tujuan kirim yang benar
  (mis. chat_id grup), baca berkas kegagalan kirim proyek: isinya menyimpan `params.chat_id` + teks lengkapnya, jadi
  alamat grup bisa dipulihkan dari sana tanpa menebak.
- **Daftar syarat/gerbang panjang: kirim dalam satu blok `<pre>` rata, bukan baris bercampur teks.** Tanda `✓`/`✗` +
  nama syarat yang dipadkan (`f"{tanda} {nama:<14} {ket}"`) membuat baris mana yang menggagalkan item terbaca sekali
  pandang; `&`, `<`, `>` di dalam keterangan WAJIB lewat `html.escape` sebelum masuk `parse_mode=HTML`. Jangan pakai
  `<br>` (ditolak `HTTP 400`) dan jangan tabel markdown (Telegram tidak merendernya).
- **Batas 4.096 karakter = turunkan blok berat, jangan gagalkan kirim.** Satu item dengan blok syarat + data mahal bisa
  melewati batas saat beberapa item digabung: bagi lebih sedikit item per pesan untuk pesan "lolos" (mis. 1 item/pesan)
  dan lebih banyak untuk pesan ringkas, lalu simpan pengaman terakhir — bila `len(teks) > 3900`, susun ulang pesannya
  TANPA blok berat dan kirim. Bukti: pesan panjang tetap terkirim utuh atau terkirim tanpa blok, bukan hilang.
- **Penyempitan kanal notif ≠ mematikan mesin.** Permintaan "yang dikirim ke grup hanya X dan Y, scanner umum dimatikan"
  berarti mematikan **kanal kelompok sumber**-nya (mis. `pumpfun/stonkfun/pons`), bukan prosesnya: pemindainya tetap
  jalan dan hanya mulutnya ke grup yang ditutup. Setelah setel, buktikan dari endpoint setelan (`sumber`/`panel`/`tele`
  bernilai benar), kirim satu pesan konfirmasi ke grup, dan **sebutkan di laporan bahwa mesinnya masih memantau** —
  kalau tidak, bos akan mengira scannernya berhenti bekerja dan mematikannya sungguhan.
- **Setelan kanal bisa TIDAK menghalangi kiriman — pasang gerbang di pintu keluar, bukan di sumber.** Saklar jenis
  sumber kadang hanya mengatur umpan masuk sementara jalur notif tetap jalan (log tetap menulis `notif=<n>` dan
  `tunggu Ns (batas Telegram) sebelum kirim`). Satu-satunya tempat yang pasti menghalangi adalah **fungsi kirim
  tunggal** di ujung: tambahkan cabang sebelum antrean kirim yang menolak kiriman berdasarkan penanda, mis.
  `elif os.path.exists("data/GRUP-HANYA-DEXPAID") and not d.get("dexpaid"): <hitung & tulis log, jangan antre>`.
  Kelebihan pola berkas-penanda: menghidupkan kembali kanal = hapus satu berkas, tanpa menyentuh kode. Bukti yang benar:
  hitung baris `sebelum kirim`/`antre` di log **sejak restart** (harus 0 untuk kanal yang ditutup); sebutkan terus
  terang bahwa penanda `[KANAL OFF]` baru akan muncul saat ada item pertama yang mencapai tahap kirim.
- **Notifier yang menyusun pesan dari JSON panel wajib memaksa tipe sebelum `float()`/format.** Panel sering menaruh
  dict/list/None pada field yang terlihat numerik (`v3`, `holders`, `bonding`, `grade`), dan satu field begitu membuat
  notifier melempar `TypeError: float() argument must be ... not 'dict'` — mati tepat pada saat item pertama muncul,
  yaitu saat pesannya paling dibutuhkan. Pakai penjaga tunggal (`_n(x)` → ambil kunci umum `total/nilai/count`, atau
  `None`) untuk SEMUA angka, dan uji formatter memakai item nyata dari endpoint sebelum menyerahkannya. Bukti uji:
  satu pesan contoh dikirim ke **DM operator**, bukan ke grup, supaya grup tidak terisi pesan uji.
- **Payload notif yang diminta operator: detail penuh + tautan sekali-klik.** Minimal per item: nama/simbol · jaringan ·
  skor + grade · harga · mcap kini/awal/puncak · likuiditas · holder/top10/dev% · gerbang lulus · bentuk/EMA/zona ·
  web/X · umur & waktu masuk · sumber · CA penuh di `<code>` (bisa disalin). Tambahkan tautan **dua lapis**: tombol
  `inline_keyboard` untuk beberapa item teratas (`📈 GMGN <SIMBOL>`, `🔥 FOMO <SIMBOL>`) + tautan teks di badan pesan
  untuk semua item. Kirim tombol lewat `reply_markup=json.dumps({...})` pada field urlencoded, dan uji `HTTP 400`
  hanya dari percobaan nyata — sekali kirim.
- **State crawler dikomit SETELAH artefak ditulis** — cursor/halaman-dilihat yang disimpan lebih dulu membuat
  crash menghilangkan halaman secara senyap. Detail pola korpus ada di skill `intel-navigation-atlas`.

- **"Matikan notif jenis X" = saklar JENIS di dalam notifier, bukan mematikan prosesnya.** Simpan set di kepala
  skrip (`MATI = {"zona"}` — kunci jenis: `arah`, `yak`, `sl`, `tp1`, `sign`, `pnlb`, …), saring di loop pengiriman
  sebelum menyentuh Telegram, dan cetak `mati: <jenis> dilewati` di log. Tulis daftar lengkap kunci jenis sebagai
  komentar supaya permintaan berikutnya cukup satu baris + `pm2 restart`. Hanya matikan prosesnya kalau operator
  bilang "matikan semua".
- **Uji penekanan notif TANPA mengirim pesan sungguhan.** Salin skrip ke scratch, ganti isi `kirim()` jadi print
  (`[STUB] KIRIM -> …`), arahkan konstanta berkas sumbernya ke fixture JSON yang dibuat supaya syaratnya benar-benar
  menyala (mis. harga tepat di dalam zona), lalu jalankan dengan `timeout`. Lulus = log memuat `mati: … dilewati`
  dan TIDAK ada baris `[STUB] KIRIM`. Menguji di skrip hidup berarti kegagalan filter mengirim satu pesan sampah
  tepat pada notif yang baru diminta dimatikan — persis yang membuat operator marah.
- **Notifier harga/status: kadens rutin + pemicu instan, state menyimpan nilai terakhir.** Aturan yang diterima:
  rutin tiap 15 menit, instan bila harga bergerak ≥1% sejak kiriman terakhir ATAU bias/arah berbalik; state
  `{harga_terakhir, bias_terakhir}` supaya restart tidak mengirim ulang; catat sebab kiriman di log
  (`rutin|Δ besar|bias berubah`). Tanpa pemicu instan, notifier ketinggalan saat pasar bergerak; tanpa kadens rutin,
  grup diam berjam-jam saat pasar tenang.
- **Bukti terkirim = `result.message_id` yang dicatat saat kirim, bukan `ok:true`.** Riwayat grup tidak bisa dibaca
  bot, jadi simpan id-nya dan kutip di laporan; sebelum kirim, pastikan identitas tujuan lewat
  `getChat?chat_id=<id>` (balas `title`) supaya tidak salah kanal.
- **Memindahkan tujuan notif (DM → grup) = bikin notifier kanal BARU, jangan sunting yang lama.** Notifier lama
  dibiarkan hidup sampai operator menyebutnya; di laporan sebutkan kanal yang baru, yang masih hidup, dan satu
  perintah untuk mematikannya.
- **"Matikan notif <TOPIK>" = sapu SEMUA jalur kirim topik itu, bukan satu proses.** Satu topik (mis. harga BTC)
  biasanya punya beberapa mulut: proses notifier DM, mesin sinyal yang punya fungsi kirim sendiri, dan skrip laporan
  yang tidak dijalankan PM2 sama sekali. Urutan kerja: (1) `grep -rln "<chat_id tujuan>" /root/<kandidat>/*.py` untuk
  menemukan SEMUA pengirim; (2) matikan proses yang memang khusus notif (`pm2 stop`+`delete`+`save`); (3) untuk mesin
  yang harus tetap jalan (penulis data panel), matikan **notifnya** lewat saklar berkas yang sudah ada atau tambahkan
  gerbang di fungsi kirimnya; (4) tutup juga skrip yang **tidak** dijalankan PM2 — tambahkan gerbang penanda berkas di
  fungsi kirimnya lalu BUAT berkas penandanya, supaya ia tidak berbunyi saat dijalankan manual nanti. Bukti akhir:
  hitungan proses yang cocok = 0 (bukan status PM2) + satu berkas catatan (`CATATAN-NOTIF.md`) berisi jenis yang mati,
  yang masih hidup, dan perintah penyalan ulangnya.
- **Mematikan notifier/pengingat:** `pm2 stop` + `pm2 delete` + `pm2 save`, skripnya DIBIARKAN di disk, dan tulis
  perintah penyalan ulang di catatan berkas. Bukti = hitungan proses yang cocok = 0, bukan status PM2.

### Panel kendali operator (ON/OFF + edit input + progres)

Panel yang bisa menekan tombol adalah permukaan berbahaya — bukan sekadar dashboard.

- **Tombol ON wajib lewat gerbang allowlist milik operator** (mis. daftar CIDR miliknya sendiri di
  `queue/RANGE-MILIK-SENDIRI.txt`): yang tidak ada di allowlist → DITOLAK dengan alasan yang tampil di panel + log.
  Jangan pernah menyambungkan tombol ke mesin penyapu ruang alamat pihak ketiga (masscan rate tinggi, brute) —
  abuse report membuat IP VPS di-nullroute dan SEMUA proses di VPS ikut mati. Sertakan angka nyata penolakannya.
- **Panel yang bisa mengubah apa pun wajib terkunci** (Basic-auth, sandi ter-hash di berkas 0600, dicek di SETIAP rute).
- **Progres datang dari state yang ditulis runner**, bukan dihitung dari waktu; sediakan tombol Refresh, endpoint `/api`,
  dan auto-refresh 5 detik.
- **Tombol OFF harus benar-benar menghentikan** (`terminate` → `kill`, set state `jalan=False`) dan tidak memakai
  `pkill`/`pgrep -f`.
- Perintah "matikan scan X" = tiga lapis: `pm2 delete` mesin+notifier, berkas saklar STOP, dan host dimasukkan ke
  daftar kecuali (`queue/EXCLUDE-HOST.json`) supaya mesin generik juga berhenti — bukti lama dibiarkan utuh dan
  ditulis `CARA-NYALAKAN-LAGI.md`.
- **"Matikan SEMUA pemindai" ≠ matikan semua proses.** Bedakan **mesin pemindai** (engine bounty/scan yang menembak
  target) dari **pembantu milik operator** (scanner koin untuk trading, panel manual yang hanya jalan saat dia klik,
  penyerap intel pasif). Matikan yang pertama, JANGAN diam-diam yang kedua — memutus aliran sinyal uangnya jauh lebih
  mahal daripada satu scanner yang tetap hidup. Setelah mati: laporkan daftar yang **sengaja dibiarkan hidup** + satu
  perintah untuk mematikannya juga, supaya keputusan itu di tangannya.
- **Bukti mati = hitungan sisa 0, bukan status PM2.** Pertanyaan yang dijawab: proses yang cocok pola pemindai = 0,
  mesin+notifier = `stopped`, dan saklar STOP ada di disk. Tulis putaran penghentian ini ke berkas state
  (`queue/SCANNER-DIHENTIKAN.json`: apa yang dihentikan, saklar, apa yang tetap hidup, jumlah pemindai online) +
  riwayat, supaya putaran berikutnya tidak menghidupkan ulang tanpa sengaja.
- **Jangan hapus apa pun saat mematikan.** Ledger, findings, evidence, queue tetap utuh — yang berhenti cuma prosesnya.
  Sebutkan itu di laporan, karena operator akan mencarinya.
Contoh lengkap + pola runner yang aman: `references/operator-control-panel.md`.

