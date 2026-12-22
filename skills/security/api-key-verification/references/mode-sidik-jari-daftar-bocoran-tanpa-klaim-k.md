# Mode sidik-jari (daftar bocoran TANPA klaim kepemilikan): 3 lapis, 0 permintaan

## Mode sidik-jari (daftar bocoran TANPA klaim kepemilikan): 3 lapis, 0 permintaan

Bila operator menempel daftar kredensial temuan dan tidak menyatakan "ini milik saya", jawab dengan sortir lokal dan
sebutkan satu baris kenapa vendor tidak disentuh (memakai kredensial pihak ketiga menaruh IP mesin ini di log pemilik
— dan pada host jebakan, justru itu tujuan pemasangnya — sementara hasilnya nol bila bentuknya sudah terbukti palsu).

1. **Bentuk** (regex per vendor, `0` permintaan) — menahan daftar ribuan baris dalam hitungan milidetik.
2. **Decoy base64**: bila AK/secret bukan bentuk sah, coba `base64.b64decode` dan lihat apakah hasilnya teks terbaca.
   Sinyal kuat: AK yang di-decode berbunyi seperti sapaan/olok-olok (mis. "Hello, how is your day? …" dengan secret
   "Hello, World! I like …"). Nilai seperti itu bukti jebakan — laporkan sebagai `DECOY`, jangan pernah dikirim.
3. **Sidik jari**: `sha256[:8]` per AK dan per secret + panjang + prefix per penyedia → itu isi ledger
   (`LEDGER-bocoran-*.md`) dan satu-satunya hal yang boleh muncul di chat. Berkas masukan berisi nilai penuh dihapus
   sesudah sortir.
4. **Dedup pasangan dulu**: daftar 8 baris sering hanya 2–3K pasangan unik (satu host bocor lewat beberapa jalur `.env`).
5. **Nilai tambah ke pemilik host**: RDAP per IP (`rdap.apnic.net/ip/<ip>`, `rdap.db.ripe.net/ip/<ip>`,
   `rdap.arin.net/registry/ip/<ip>`) memberi organisasi + kontak abuse, dan `HEAD /.env` (tanpa unduh isi) membuktikan
   berkasnya masih terbuka — paket bukti + draf pemberitahuan siap tempel. Alat: `triage_aws.py` dan
   `DRAF-LAPOR-bocor-env.md` di `/root/ladang/audit-kunci/`.
6. Bila operator kemudian bilang **"ini milik saya"**, baru jalankan jalur vendor (bagian AWS di bawah) — read-only,
   satu perintah, hasilnya hidup/mati + izin.

