## Panel ringan & responsif (gerbang tetap)

Permintaan berulang operator: panel harus enak di HP dan **tidak berat**. Patuhi ini setiap menambah fitur:

- satu berkas HTML+CSS+JS, **tanpa CDN, tanpa pustaka luar, tanpa gambar**; tambahan CSS ≈2 KB, JS ≈1–2 KB per fitur
- animasi hanya pada properti murah (opasitas/scale) — tidak ada animasi layout
- kartu baru di **paling atas** (mutu link dulu, detail teknis setelahnya)
- grid 2 kolom tetap terbaca di 390 px; sembunyikan detail sekunder di `@media (max-width:420px)`
- verifikasi tiap kali: DOM + piksel canvas + **tidak ada overflow horizontal**
  (`document.body.scrollWidth - window.innerWidth ≤ 0`) + jumlah permintaan jaringan kecil
- kegagalan API fitur baru **tidak boleh mengosongkan panel** — kartunya saja yang jujur berubah (mis. merah), sisa panel tetap jalan
- setelah setiap sunting HTML/CSS/JS panel, jalankan uji **klik nyata** di browser headless (set nilai → klik tombol → baca ulang angka + `dataset.status` + lebar bilah). Error JS di dalam satu fungsi tidak muncul di layar, jadi "halaman tampak normal" bukan bukti
- saat menyisipkan blok kode ke berkas panjang, pilih anchor yang **unik**: penanda seperti `kumpul.mulai()` muncul di dalam fungsi lain juga, dan sisipan yang mendarat di tempat salah langsung mematahkan indentasi. Setelah tiap penulisan: `python3 -c "import ast;ast.parse(open(f).read())"`.

