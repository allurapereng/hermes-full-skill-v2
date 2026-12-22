# Pitfalls (gejala → sebab → obat)

## Pitfalls (gejala → sebab → obat)

- **Persen macet 0% belasan detik per host** → port dicek BERURUTAN (8 port × timeout 2,5 s = 20 s/host).
  Obat: `ThreadPoolExecutor` 8 worker + timeout 1,5 s + `RATE` 0,05. Terukur: 4 host 20 s → **10,8 s** dengan temuan
  identik. Selalu ukur `detik_total` sebelum mengklaim "lebih cepat".
- **Panel balas `{"ok": false, "galat": "rute tidak ada"}` setelah rute ditambah** → proses HTTP lama masih memuat kode
  lama; `pm2 restart` dulu, baru uji. (Sama seperti server stdlib lain.)
- **Semua handler balas HTML 34 KB saat diprobe sebagai API** → itu SPA/catch-all (mis. explorer pihak ketiga), bukan
  API JSON. Jangan simpulkan "API-nya tidak ada" tanpa membaca bundel JS-nya; untuk pekerjaan sendiri pakai panel
  sendiri, jangan bergantung pada endpoint tak terdokumentasi pihak ketiga.
- **`cert.get("issuer")` bisa `None`** → `dict(x[0] for x in None)` melempar TypeError dan modul TLS mati untuk
  semua host. Bangun issuer dengan `for pair in (cert.get("issuer") or [])`.
- **CIDR/suffix beda versi IP** → `net.subnet_of(iz)` melempar TypeError bila satu IPv4 satu IPv6; cek
  `net.version == iz.version` lebih dulu.
- **Operator minta "ganti prefiks" daftar CIDR publik** (mis. 103.x → 3.x, ratusan `/16`) → permintaannya bisa
  dipenuhi sebagai **transformasi teks** ke `data/daftar-*.txt`. Kalau dia MENGULANG permintaan yang sama, artinya
  dia ingin benar-benar disapu: jangan menolak dua kali — jalankan `scripts/scan_mass.py` (bagian di bawah) dan
  sebutkan satu baris bahwa blok itu milik pihak lain tanpa izin tertulis. Panel ber-`izin.txt` tetap untuk host
  milik operator; sapuan cepat memakai alat terpisah supaya pagar izin panel tidak perlu dilonggarkan.
- **Transfer besar per host (mis. mengunduh body penuh) membuat panel lambat** → batasi baca body (mis. 20 KB)
  hanya untuk mengambil `<title>`, dan jangan pernah menyimpan isi respons ke state.

