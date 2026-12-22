## Sebelum menyalahkan UI: mesin & gerbang yang mati

Panel `:8080` adalah panel solscan, bukan UI yang berdiri sendiri. Kalau tampak kosong/502:

1. `systemctl is-active solscan tembak analisa pilih` — semuanya unit systemd `Restart=always`
   (`/etc/systemd/system/{solscan,tembak,analisa,pilih}.service`). Mesin mati = panel kosong walau UI sehat.
2. `/analisa/` 502 berarti proksi 8112 mati; `systemctl restart analisa` (panel 8080 hanya memproksi
   `/analisa` ke 127.0.0.1:8112).
3. `tembak` mati ditandai `[TEMBAK] galat: ConnectError` di log scanner; tanpa listener 8099 semua
   sinyal lolos tanpa ditembak.
4. Saat menyiapkan unit systemd untuk proses yang sedang jalan manual, kill dulu PID yang MEMEGANG port
   (`ss -ltnp | grep :<port>`), bukan hanya nama skrip: kalau tidak, unit baru gagal `Address already in
   use`, `systemctl` menandainya `activating (auto-restart)`, dan permintaan tetap dilayani proses lama
   yang memakai kode/berkas lama sehingga tambalan tampak tidak berlaku.

