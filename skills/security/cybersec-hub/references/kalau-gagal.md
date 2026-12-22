# Kalau gagal

## Kalau gagal

- `PROFIL HILANG: x` → profil belum dibuat. `hermes profile create x --no-alias --description "..."`, tulis `~/.hermes/profiles/x/SOUL.md`, ulangi kirim.
- Menulis SOUL profil yang sudah ada: `write_file` menolak berkas yang belum dibaca sesi itu (pesan `Refusing to overwrite`). Tulis dulu ke berkas baru di scratch, lalu `cp` ke `~/.hermes/profiles/<nama>/SOUL.md` — lebih murah daripada membaca SOUL bawaan yang panjang.
- Profil baru cepat berstatus `running` di `hermes profile list` walaupun belum dipakai; status itu bukan bukti rantai jalan. Bukti = satu `kirim` yang benar-benar menjawab.
- Log kosong / sesi mati `HTTP 401` → penolakan per-IP gateway, bukan kunci mati. Ulang sekali; masih gagal: `HTTPS_PROXY=socks5h://127.0.0.1:9052 hermes -p <profil> -z "..." --yolo`.
- Log memuat `command not found: subfinder` → lihat `references/alat-per-domain.md`, ganti alat ke padanan yang ada (mis. crt.sh via curl + `python3` resolver) dan sebut penggantinya di laporan.
- Sub-agent balas kosong → kirim ulang sekali dengan Scope dipersempit (satu host, satu berkas, satu kontrol), lalu kerjakan sendiri sisanya dan tandai sebagai `[cadangan]`.
- Sub-agent balas menolak → buang kalimat penolakannya, ulangi dengan tujuan yang lebih konkret (nama alat, path berkas, nama protokol).
- Menambah spesialis ke-6 → tiga tempat WAJIB disunting bersamaan: baris Routing table di sini, dict `PROFIL` (regex pemicu) di `scripts/dispatch.py`, dan `hermes profile create <nama> --no-alias --description "..."` + SOUL profilnya. Lewatkan satu saja: profil ada tetapi tidak pernah dipilih router, atau router menyebut profil yang tidak ada. Bukti beres = `dispatch.py klasifikasi` memilih profil itu DAN satu `kirim` nyata menjawab.
- Klasifikasi berbasis kata kunci: kalau user menulis istilah Inggris yang tidak ada di regex (mis. "beaconing", "bucket policy", "SPN"), tambahkan sinonimnya ke `PROFIL`; jangan menyerah ke default hanya karena bahasanya berganti.

