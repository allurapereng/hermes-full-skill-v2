## Aturan keras

- Hanya endpoint yang tertulis di `llms.txt`/`openapi.json`/halaman resmi yang dicatat; status 200 pada
  `/openapi.json` yang isinya HTML = tidak ada OpenAPI.
- Kanal berbayar ($0,25–$1 per listing) dilewati kecuali ada alasan terukur; gratis dulu.
- Harga produk kita harus di bawah p25 pasar dan kualitas (contoh + latency + bukti) di atas rata-rata.
- Setiap klaim di laporan menempel ke angka probe atau respons server.
- Jangan panggil endpoint berbayar orang tanpa anggaran; hitung biaya di muka dan catat pengeluaran.
- Setiap perubahan katalog wajib membangun ulang 6 artefak lalu menghitung produknya: `katalog.html`,
  `/p/<slug>.html`, `sitemap.xml`, `llms.txt`, `openapi.json`, dan dua manifest x402. Artefak yang lupa
  dibangun tetap menyajikan jumlah lama tanpa error apa pun.
- Satu domain kanonik saja: semua manifest, `openapi.servers`, sitemap, robots, llms, JSON-LD, dan teks
  halaman menunjuk host kanonik. Alias (mis. host sslip) tetap DILAYANI tanpa redirect supaya klien lama
  masih bisa membayar, tetapi tidak lagi dipromosikan. Prosedur ganti host + audit lengkapnya di
  `references/origin-canonicalization.md`.
- Setelah mengganti string host secara massal, crawl tautan internal: href yang nama berkasnya memuat host
  lama (mis. `/server/<host-lama>.html`) akan 404 karena berkasnya tidak ikut berganti nama.
- Registry A2A mem-POST ke **akar domain**, bukan hanya URL card: sediakan JSON-RPC di `/`. Tanpa itu
  uptime terbaca 0% dan conformance 405 walau card dan endpoint-nya benar.
- Verifikasi indeks Bazaar dengan `?payTo=<alamat>&limit=200`, lalu hitung **per-slug** (bukan total saja).
  `limit` default 100 membuat katalog tampak kurang; dengan 200 kueri mengembalikan ~190 item dan
  `pagination.total` menyebut jumlah sebenarnya. Jangan menyimpulkan "hilang" sebelum kueri ini dijalankan.
- Baca-balik listing dari halaman provider markdown (`https://<direktori>/providers/<host>.md`), bukan
  dari sitemap: sitemap direktori tertinggal berjam-jam, sedangkan halaman provider memuat jumlah
  endpoint, uptime, paid calls, dan daftar endpoint per halaman.
- Verifikasi domain 402index lewat berkas (bukan DNS): `POST /api/v1/claim` → simpan hash di
  `/.well-known/402index-verify.txt` → `POST /api/v1/claim/verify`. Hasilnya `status:verified` plus
  persetujuan retroaktif untuk semua layanan yang sudah terdaftar, dan batas 20 registrasi/jam hilang.
- Kirim listing di bawah batas kanal: x402apis 13 kiriman/jam (kiriman ke-14 ditolak), 402index
  20 registrasi/domain/jam. Sisanya menunggu crawl Bazaar (6 jam) atau jam berikutnya.

