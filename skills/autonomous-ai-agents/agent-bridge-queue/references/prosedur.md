# Prosedur

## Prosedur
1. **Akses lebih dulu, mengikuti prosedur di `vps-onboarding`** (user khusus, kunci publik pihak lain, uji login dari
   loopback lalu dari jaringan publik). Skill ini mulai setelah agen bisa masuk ke mesin.
2. **Siapkan pohon folder**: `inbox/ kerja/ hasil/ gagal/` + `<agen>/masuk/ <agen>/keluar/` + `log/`. Satu tugas =
   satu berkas `<id>.json`.
3. **Tulis daemon** (satu proses, stdlib): worker `kerja_loop` memindai inbox dengan `sorted(os.listdir())`, mengklaim
   lewat `os.rename(inbox/x, kerja/x)`, lalu merutekan:
   - `ke=hermes` → jalankan CLI Hermes per profil: `hermes [-p <profil>] -z "<tugas>" --yolo`; simpan 40 baris terakhir,
     tulis `hasil/<id>.json` atau `gagal/<id>.json` beserta alasan.
   - `ke=<agen>` → pindahkan berkas ke `<agen>/masuk/`; worker kedua mengangkat `<agen>/keluar/<id>.json` menjadi hasil.
     Ini yang membuat jalur dua arah tanpa jaringan.
4. **Facade HTTP loopback** (`127.0.0.1:<port>`) untuk pemanggil non-berkas: `POST /tugas`, `GET /tugas/<id>`,
   `GET /status`; header kunci dari berkas 0600, endpoint health dibiarkan terbuka. Dari luar mesin hanya lewat SSH
   tunnel (`ssh -L <port>:127.0.0.1:<port> user@host`).
5. **CLI** untuk operator/agen: `kirim --ke hermes|<agen> [--profil] [--dari] "teks"`, `tunggu <id>`, `lihat <id>`,
   `status`, `<agen>-masuk`, `<agen>-jawab <id> "jawaban"`. Cetak id ke stdout supaya bisa dirangkai skrip.
6. **Penjaga**: loop kecil tiap 30 detik yang menyalakan daemon bila port mati; di mesin yang memblokir `pm2` pakai
   `setsid`/background terminal. Tanpa penjaga, daemon mati senyap dan antrean menumpuk tanpa galat.
7. **Uji dua arah dengan beban sepele sebelum melapor**: `ke=<agen>` → berkas muncul di `<agen>/masuk` →
   `<agen>-jawab` → `hasil/`; `ke=hermes` dengan prompt "Balas tepat satu kata: JEMBATAN" → hasil keluar dalam
   hitungan detik. Lalu uji mati-hidup: matikan daemon, pastikan penjaga menyalakannya kembali.

