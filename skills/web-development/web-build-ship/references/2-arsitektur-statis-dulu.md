# 2. Arsitektur: statis dulu

## 2. Arsitektur: statis dulu

- HTML + CSS + JS yang di-serve apa adanya. Tanpa build step, tanpa framework,
  kecuali ada alasan terukur (butuh state kompleks, dsb).
- Data dinamis = satu berkas JSON yang diambil `fetch`, bukan HTML yang dirender
  server. Panel MikroTik di hosting memakai pola ini: `api/data` (JSON cermin)
  dibaca halaman statis; kalau VPS mati, halaman tetap terbuka dengan data terakhir.
- **Dua kelas halaman, dua cara render.** Panel/dashboard → HTML tipis + `fetch` satu JSON saat dibuka
  (data berubah tiap detik, mesin pencari tidak perlu isinya). Halaman publik yang harus dibaca crawler,
  router, dan agen AI (katalog, daftar produk, indeks) → **server-render kartu ringkas ke dalam HTML**,
  jangan membekukan 300 KB teks panjang dan jangan menggantungkan isi pada JS. Bentuk yang terukur:
  97 kartu (nama · harga · kategori · ringkasan ≤128 char pada batas kata · path GET · tautan demo)
  = 75 KB mentah / **15 KB gzip**, LCP 68 ms desktop & 52 ms mobile, dan isi tetap terbaca tanpa JS.
  Filter/pencarian/urut cukup JS kecil (±1,5 KB) yang menyembunyikan kartu via `data-*`, bukan merender ulang.
- **Sertakan JSON-LD `ItemList` untuk setiap kartu** (nama + URL produk) dan `<link rel="alternate"
  type="application/json">` ke katalog.json — itu yang membuat halaman daftar bisa dikutip agen.
- **Suntingan tangan pada berkas hasil generate akan hilang juga oleh TIMER/cron, bukan hanya oleh generator yang dijalankan manual.** Sebelum menyimpulkan "desain kembali jadul", cari proses yang menulis ulang berkas itu: `systemctl list-timers` lalu `systemctl cat <unit> | grep -E 'ExecStart|ExecStartPost'` (sering ada `cp <hasil-generate> /var/www/.../index.html`). Pola perbaikan: patch baris `ExecStartPost` supaya menyalin ke `index-lama.html` (jangan menghapus semua post lain), `systemctl daemon-reload`, lalu `systemctl start <unit>` SEKALI dan buktikan penanda desain baru masih ada sesudahnya; baru laporkan aman. Timer 3-jaman yang tidak dicari akan mengulang insiden yang sama.
- **Satu generator = satu sumber kebenaran.** Bila halaman dihasilkan beberapa skrip, patch SEMUA skrip
  lain supaya memanggil pembangun baru (bukan menulis versi lamanya), kalau tidak regenerasi berikutnya
  mengembalikan halaman 322 KB. Simpan versi lama sebagai `.bak-…` untuk pembanding.
- **Kalau halaman dihasilkan SKRIP generator, desainnya harus menang di dalam generator.**
  HTML yang ditulis tangan akan hilang senyap pada regenerasi berikutnya: simpan desain
  sebagai template terpisah (`gen/<nama>-template.html`) dan buat generator **menyalin
  template itu** setelah blok HTML bawaannya (atau hapus blok bawaannya). Menyunting
  artefak hasil generate = pekerjaan yang menguap di rilis berikutnya.
- Semua aset relatif (`./app.css`), tidak ada `http://localhost` di berkas rilis.
- Satu berkas CSS, satu berkas JS, tanpa CDN. Font sistem
  (`system-ui, -apple-system, Segoe UI, Roboto`) — 0 byte, tidak ada FOUT.

