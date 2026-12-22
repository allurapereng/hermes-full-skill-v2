# Pitfall

## Pitfall

- Template slideshow mengunci scroll dengan `html, body{overflow:hidden}` — selekornya menyertakan **html**, dan biasanya ada salinan kedua di dalam `@media (max-width:640px)`. Override body saja menyisakan `documentElement` terkunci: wheel scroll DAN smooth anchor mati sekaligus — operator mengalaminya sebagai "klik nav stuck". Override html + body + salinan media query dengan `!important`, lalu verifikasi computed style.
- Kode di `browser_exec` berjalan sebagai **Python** — sintaks JS level-atas (`var …`) membuat seluruh call gagal; JS hanya di dalam string `js('…')`.
- **"Reset data analisa ke nol" = pasang WATERMARK titik nol, jangan hapus tabel sumber.** Simpan `t0` di file kecil (mis. `data/panel_awal.json`, tulis atomik `os.replace`), lalu tiap kueri data pakai `batas = max(now - menit*60, t0)`. Hasilnya angka langsung nol dari keadaan lama berapa pun besar DB-nya, satu arah, bisa diulang operator sendiri (POST `/api/reset` + satu tombol di panel), dan tidak ada data historis yang hilang kalau keputusannya keburu direvisi. Hapus HANYA tabel TURUNAN (cuplikan harga/sampel waktu). Tabel mentah yang dipakai fitur lain — deteksi pemakaian ulang, cek umur, riwayat entitas — WAJIB tetap: menghapusnya melumpuhkan fitur yang justru diminta operator, sementara halaman tetap tampak normal sehingga kerusakannya senyap. Backup file DB sebelum wipe, dan pastikan endpoint reset terpisah dari endpoint bersih-bersih rutin (dua `if` dengan `return` masing-masing) — satu `return` yang lupa bikin reset tampak jalan padahal tidak.
- Verifikasi reset lewat API, bukan mata: `curl -s -X POST .../api/reset`, lalu `curl -s '.../api/data?menit=60'` harus `total: 0` DAN titik nolnya terlihat di respons (`t0`/`sejak`) supaya operator tahu panel memang dihitung ulang. Kalau tidak bisa drive browser, cek halaman dengan `curl` isi `<script>` + `node --check` dan pastikan tiap kunci JSON yang dipakai JS benar-benar ada di respons API.
- **Penyegaran berkala TIDAK boleh mengisi ulang form input.** Penanda "kotor" (`SET_KOTOR`) yang hanya dinyalakan dari listener `input`/`change` bocor: menulis `el.value = x` dari tombol preset TIDAK memicu event, jadi penyegaran berikutnya mengembalikan angka lama dan operator menyimpulkan "setelan tidak tersimpan". Nyalakan penanda di setiap penulis `.value`, isi form HANYA saat panel dibuka atau sesudah SIMPAN, dan sediakan tombol "baca ulang dari server" untuk membatalkan editan. Uji tanpa browser: dua kali `curl` `/api/data` sambil mengubah nilai tidak boleh mengubah isi form.
- **Buktikan utas latar hidup lewat DENYUT, bukan lewat penghitung hasil.** `baca: 0` / `hasil: 0` tidak bisa dibedakan dari utas yang mati — apalagi kalau fungsinya `return` lebih awal saat tidak ada pekerjaan, sebelum menaikkan penghitung apa pun. Tulis `tick` + `t_tick` setiap putaran (termasuk saat kosong), kirim di API, tampilkan "HIDUP/MATI · denyut N · terakhir N detik lalu" di halaman. Verifikasi: dua pembacaan berjarak ~3 detik, denyut wajib maju; selisih `t_tick` ke jam sekarang < 5 detik.
- Sisa template (komentar banner seperti `/* POPUP MENU */`) memicu assertion copy yang salah sasaran — assert pada markup (`class="menu-btn"`), bukan pada komentar template.
- Menghapus section yang dirujuk script template: satu `addEventListener` di `null` melempar TypeError dan MEMATIKAN seluruh script (menu mobile, accordion, animasi ikut mati) padahal halaman terlihat normal — buang referensi matinya dari script template atau ganti script-nya. `String.matchAll` juga wajib regex global (`/g`): non-global melempar TypeError.
- Detail checklist adaptasi + skrip uji browser: `references/slideshow-template-adaptation.md`.
- Struktur + checklist landing page token (welcome overlay, hero, roadmap, placeholder kontrak): `references/landing-page-token.md`.
- `express.static` salah root = **API 200 tapi halaman 404** — gejala khas: `/api/status` balas JSON, `GET /` dan `/index.html` 404, log server bersih. Kalau `server.js` disimpen DI DALAM folder dashboard, root-nya `path.join(__dirname)` polos; `path.join(__dirname, "dashboard")` nyari folder bersarang yang gak ada. Jangan langsung curiga nginx — curl port internal dulu buat misahin app vs proxy.
- **Modal konfirmasi untuk aksi uang: satu promise, satu jalur resolve.** Kalau handler
  tombol OK memanggil fungsi tutup yang lebih dulu `resolve(false)` lalu mencoba
  `resolve(true)`, promise sudah selesai — semua konfirmasi (deploy, beli, jual, mode
  asli) membalas "batal" tanpa error dan tombol tampak mati. Pola benar: tombol OK →
  sembunyikan modal, lepas referensi resolver, baru `resolve(true)`; tombol Batal /
  klik latar → `resolve(false)` sekali. Uji dengan satu aksi yang benar-benar
  mengirim permintaan: kalau tidak ada POST sama sekali, tersangka pertama adalah
  resolver ganda ini, bukan endpoint.
- **Endpoint data live DILARANG menghitung berat di jalur HTTP.** Gejala khas: halaman
  200 dan cepat, tabel selamanya "menghitung…", sementara `curl /api/data` menggantung
  tanpa jawaban (kode 000). Penyebab: handler memanggil sumber luar berantai (puluhan
  permintaan, timeout 25 dtk x 3 percobaan) untuk ribuan baris, jadi satu permintaan
  lambat menahan semua yang lain. Pola benar: permintaan SELALU dijawab dari cache
  (walau basi), penyegaran di utas latar, satu perhitungan pada satu waktu (kunci +
  flag sibuk), hitung ulang tiap 30-90 dtk.
- **Saring dulu, baru ambil dari sumber luar.** Ambil harga/mcap hanya untuk baris yang
  akan tampil (mis. umur <= batas), bukan seluruh isi DB: 9.000 -> 830 baris mengubah
  hasil dari "0 live, semua DATAR" menjadi "704 live, status bervariasi". Kuota penyedia
  (dexscreener +/-300/mnt) habis di baris yang tidak pernah ditampilkan.
- **Batas waktu keras + nilai terakhir yang sah.** Timeout per permintaan 6 dtk, 2
  percobaan, batas total 25 dtk; simpan hasil sukses terakhir per kunci dan pakai itu
  untuk kunci yang gagal — satu batch gagal tidak boleh mengosongkan seluruh tabel.
- Verifikasi wajib: 6 `curl` berurutan ke endpoint data lewat proksi harus milidetik
  (0,004-0,008 dtk); permintaan pertama sesudah restart boleh beberapa detik (pemanasan
  cache), sisanya tidak.
- Verifikasi akses luar: provider NAT (Lubu.biz) bikin curl IP publik sendiri gagal (hairpin) → suruh operator tes browser; provider routing murni (UpCloud) curl IP publik dari dalam VPS HIDUP — pakai itu sebagai bukti, jangan mentok di 127.0.0.1 dole saja.
- Lokasi nginx baru buat dashboard: blok `location = /<nama>` (301 → `/<nama>/`) + `location /<nama>/ { proxy_pass http://127.0.0.1:<port>/; }` — trailing slash di proxy_pass WAJIB supaya subpath ke-strip. `nginx -t` dulu, baru `systemctl reload nginx` (reload, bukan restart — jangan matikan service lain).