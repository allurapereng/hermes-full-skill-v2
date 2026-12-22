# 4f. Putaran ulang program yang laporannya sudah pernah dikirim (hindari duplikat)

## 4f. Putaran ulang program yang laporannya sudah pernah dikirim (hindari duplikat)

Program yang sama boleh digarap lagi, tetapi **permukaan yang sudah dilaporkan tidak boleh diuji ulang** — kelas yang sama
pada host yang sama dijamin duplikat. Tiga laporan beruntun di satu program dibalas duplikat justru karena host itu
digarap lagi, bukan karena kelasnya salah.

1. **Bangun exclusion list DULU dari workspace sendiri**, sebelum satu pun request keluar: `targets/*/findings/`,
   `forms/`, `queue/*TEMUAN*`, `queue/EXCLUDE-HOST.json`. Isinya pasangan **host + kelas** yang sudah dikirim — bukan
   hanya nama host, sebab kelas lain di host yang sama masih boleh dikejar.
2. **Enumerasi ulang wildcard dari sertifikat** (crt.name, cadangan crt.sh / certspotter), lalu **diff dengan exclusion
   list**. Hasil satu putaran: 138 subdomain terkumpul, 45 hidup, dan puluhan host yang belum pernah disentuh — itu modalnya.
3. **Urutkan host baru menurut ada/tidaknya logika server**, jangan rata: API/panel/API-gateway/bridge lebih dulu; host
   konten statis (Next.js/Docusaurus, blog, docs, karier) dibuang lebih awal karena tidak punya permukaan server.
4. **Peta endpoint metadata yang paling sering lupa ditutup**: `/swagger.json`, `/api/v1/about`, `/about.json`,
   `/status`, `/api/v1/`. Satu GET per host sudah memberi versi, daftar route, dan tumpukan internal (versi runtime, DB,
   daftar modul indexer, alamat operator) — pakai itu untuk MEMILIH kelas sebelum menembak.
5. **Laporkan per temuan, saat ditemukan**, dengan kelas + bukti mentah + kontrol negatif; jangan menunggu putaran selesai.
   Non-temuan tetap sunyi di ledger.
6. **Kelas tak-bisa-dinaikkan tetap dilaporkan apa adanya** (tautan paginasi memakai `http://`, listing objek publik,
   `/status` yang membocorkan versi) sebagai Info/Low satu baris bila operator minta "laporkan sekecil apa pun" — jangan
   naikkan tingkatnya demi terlihat berhasil, dan jangan pula membuangnya diam-diam.
7. **CNAME host baru juga bahan sendiri**: `k8s-*.<region>.elb.amazonaws.com`, `*.cloudfront.net`,
   `*.execute-api.<region>.amazonaws.com`, `*.pages.dev`. Yang menunjuk resource HIDUP bukan kandidat takeover;
   yang NXDOMAIN sambil domainnya masih resolve baru kandidat. Cara enumerate + triase: `research/domain-intel`
   (`scripts/doh_cname.py`).

