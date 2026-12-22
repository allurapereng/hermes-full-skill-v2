## Kesehatan data (anti "user hantu")

- Jangan pernah pakai ulang socket API setelah satu balasan gagal/terpotong: sisa byte-nya terbaca sebagai
  balasan perintah berikutnya dan hasilnya tampak "1 baris" padahal router mengirim ratusan. Bendera `kotor` +
  sambung-ulang + gerbang mutu (ambang minimal baris) sebelum data masuk riwayat — rinciannya di
  `references/jebakan-yang-sudah-memakan-waktu.md` butir 25.
- Uji cepat saat panel terlihat flapping: `tail -30 data/kumpul.log` (cari `pppoe=` kecil/melonjak) lalu bandingkan
  dengan uji klien langsung (`RouterosAPI(host,user,sandi,port,tls).buka()` + `jalankan("/ppp/active/print")`).
  Klien langsung penuh = masalah pemakaian-ulang socket di pengumpul, bukan masalah router.
- Restart panel menghapus riwayat di memori yang sudah teracuni baris hantu; perbaiki kodenya dulu, baru restart.

### Penghitung putus-nyambung (flap) per user — HITUNG DI SERVER

Keterangan "sudah mati-hidup berapa x" hanya bisa dipercaya kalau dihitung sisi server: frontend hanya melihat
potret tiap poll dan tidak melihat selang di antaranya. Pola di `app/kumpul.py`:

- **putus** = nama hilang dari daftar aktif melewati tenggang (10 dtk) — tenggang ini mencegah sesi yang
  reconnect sepersekian detik ikut dihitung; **nyambung** = muncul kembali setelah pernah tercatat putus.
- **Persisten ke disk**: tulis atomik (`file.tmp` + `os.replace`) tiap N putaran, muat kembali saat panel start —
  restart panel TIDAK boleh menghapus riwayat, kalau tidak operator kehilangan bukti justru saat dia mau lihat.
- **Reset hanya saat ROUTER reboot**: uptime router turun lebih dari toleransi (5 mnt) = reboot → nol-kan semua
  penghitung. Uptime adalah satu-satunya sinyal reboot yang andal; restart proses panel bukan reboot router.
- **Baseline tidak dihitung**: user yang sudah aktif saat penghitung pertama hidup mulai dari 0 — jangan
  menghitung mereka "seolah pernah putus".
- Tampilan: chip `putus Nx ↻h` di tiap baris (kuning 1–2x, merah ≥3x), baris ringkasan "sesi router <uptime> ·
  N user pernah putus · total Nx", dan daftar MATI diurutkan paling sering putus paling atas — operator
  mencari PELANGGAN BERMASALAH, bukan daftar alfabetis.
- **Notifikasi pelanggan putus/kembali JANGAN dikirim ke chat operator kecuali diminta.** Operator mematikan kanal
  itu ("PPPoE mati/aktif tidak usah dikirim ke sini") — informasi ini tempatnya DI PANEL. Bangun alat notifikasi
  hanya bila berguna untuk diagnosis, default-nya tampil di panel; saat diminta berhenti: hapus prosesnya dari PM2,
  `pm2 save`, DAN pasang saklar berkas (mis. `data/NOTIF-PPP-STOP`) supaya pemanggilan manual pun berhenti.

### Durasi besar per baris ("SUDAH MATI Xh Xm" merah / "HIDUP Xd Xh Xm" hijau terang)

Operator membaca panel lewat WARNA dan UKURAN: durasi per user ditulis besar (14px, weight 800, uppercase) —
merah kuat untuk yang mati, **hijau BIASA (#16a34a, tanpa `text-shadow`/glow) untuk yang hidup**. Operator
menegur versi hijau menyala ("terlalu terang") — jangan pakai hijau neon/glow pada TEKS; gradien cerah cukup
di tombol. Angkanya harus jujur:

- **Semua durasi numerik dihitung DI SERVER**, bukan frontend: kirim epoch detik (`mati_t`, `flap_uptime`),
  bukan string RouterOS mentah.
- **Uptime aktif berformat RouterOS** (`1w2d3h4m5s`, `18h50m59s`) — parse dengan regex per satuan
  (w=604800, d=86400, h=3600, m=60, s=1) di frontend sebelum diformat; `Number()` langsung menghasilkan NaN.
- **`last-logged-out` adalah waktu LOKAL router (WIB)** — dipakai sebagai fallback durasi mati untuk user yang
  putus sebelum ledger hidup. Konversi ke epoch: ambil `/system/clock/print` sekali (cache 1 jam), hitung
  `offset = gmt-offset` (±7j) dan `skew = jam router − jam VPS`, lalu `epoch = timegm(komponen) − offset − skew`.
  Tanpa koreksi ini semua durasi mati meleset 7 jam. Frontend: `r.mati_t || x.mati_t_fb`.
- **fmtDur hitung hari dari 86400 dtk** (36 jam = "1 HARI 12 JAM", bukan "36 JAM"); buang bagian nol di depan.
- **SIG anti-kedip wajib memasukkan menit global** (`Math.floor(Date.now()/60000)`) kalau ada elemen durasi:
  signature tanpa menit membuat render ditolak dan durasi BEKU di angka poll pertama. (Sama satu aturan dengan
  reset-SIG-saat-pindah-tab di atas: signature harus berubah SETIAP kali tampilan wajib berubah.)
- **Kelas CSS baru di dalam selektor bertingkat WAJIB diprefix** — rule `.nam span` (specificity 0,1,1) menimpa
  `.dmati` (0,1,0) walau dideklarasikan sesudahnya, jadi teks benar tapi warna/ukuran tetap lama. Tulis
  `.nam span.dmati` / `.nam span.dhidup`. Uji dengan `getComputedStyle` (color + font-size), bukan cuma cek
  teks elemen.

