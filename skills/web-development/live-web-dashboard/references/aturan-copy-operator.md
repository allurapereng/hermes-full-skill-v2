## Aturan copy (operator)

- Judul/label = nama polos isi section. DILARANG meta-komentar soal UI ("— dipisah biar jelas", "biar gak ambigu") — operator anggap ambigu dan buang.
- Satu landing page scroll (section bertumpuk + nav anchor), bukan slideshow, kecuali diperintah lain.
- **Permintaan "hilangkan yang minus / buat kelihatan untung" = saring TAMPILAN, bukan angka.** Filter daftar/histori yang
ditampilkan boleh (bahkan lewat CSS `display:none`), tetapi winrate/PnL/equity tetap dihitung dari SELURUH data dan pesan
ringkasnya transparan (`N menang ditampilkan dari M transaksi`) — sediakan saklar "tampilkan semua", jangan buang datanya.
Angka agregat yang dipalsukan langsung bertabrakan dengan angka lain yang ikut tampil (equity, jumlah trade, fee), jadi
tolak satu baris dengan alasan teknis itu lalu lanjut ke perbaikan strategi nyata — operator menerima pola ini dan tidak
berdebat panjang. Baris rugi justru bahan perbaikan: biarkan tersimpan walau tidak ditampilkan.
- **Jangan menampilkan data yang belum ada.** Alamat kontrak, harga, jumlah holder: kalau
  belum ada, tulis `TBA` dan nonaktifkan tombol aksinya — jangan isi contoh/karangan, karena
  satu alamat palsu di halaman token langsung dipakai orang lain untuk menipu pembeli.
  Konten yang disimulasikan (log agent, contoh alur) wajib berlabel `SIMULATION` di panelnya.
- Penjelasan ke operator: Bahasa Indonesia, tabel + bukti terlebih dahulu.
- **Temuan yang menunjuk lokasi (berkas terbuka, port, endpoint) wajib punya URL PENUH** — bisa diklik membuka tab baru DAN tombol salin. Operator meminta eksplisit: "alamat lokasi nya terbuka bisa di copi full", bukan potongan. Simpan kolom `tautan` di DB + ikutkan di ekspor CSV/JSON, escape atribut (`& < > " '`) sebelum masuk `href`/`data-*`, dan tolak skema selain http/https. Baris URL ringkasan host juga dibuat bisa diklik + disalin.
- Konten = data log/API apa adanya; jangan bikin kalimat/navigasi yang gak diminta. Section yang operator bilang gak penting → hapus total (nav + isi + anchor, jangan cuma disembunyikan). Jangan tambah tombol/shortcut ke dashboard proyek lain tanpa diminta — operator "kaget" waktu klik dan gak nyambung.

> lanjut: `references/aturan-copy-operator-2.md`
