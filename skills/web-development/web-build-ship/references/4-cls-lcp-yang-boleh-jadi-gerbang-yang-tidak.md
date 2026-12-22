## 4. CLS & LCP: yang boleh jadi gerbang, yang tidak

- **CLS** = jumlah `layout-shift` tanpa input. Gerbang: **≤ 0,1** untuk halaman
  statis. Dashboard yang memperbarui angka tiap 2–5 detik akan mencatat 0,09–0,50
  (terukur: panel `/mikrotik` 0,095 di 1440 px, **0,499** di 390 px) — itu
  perilaku, bukan cacat tata letak. Kalau tidak bisa dihindari, beri tinggi tetap
  pada wadah yang isinya berganti (mis. `min-height` baris tabel) lalu ukur ulang.
- **LCP** = waktu elemen terbesar. Di localhost angkanya menipu: 124 ms
  (`/mikrotik` dari VPS) vs **1.572 ms** untuk halaman yang sama lewat internet
  (`https://data-bot.my.id/mikrotik/`). Karena itu LCP **bukan** gerbang keras di
  localhost — catat sebagai perkiraan, dan baru jadikan gerbang bila diukur dari
  URL publik.
- Yang bisa dijanjikan tanpa jaringan: byte, jumlah permintaan, tidak ada font
  eksternal, `width`/`height` pada setiap `<img>`.

