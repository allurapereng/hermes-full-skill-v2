## Profil sebagai PEKERJA nyata (bukan agent hiasan)

Membuat 14–18 profil membuat HUD naik, tapi **tidak ada satu pun yang bekerja** sampai ada proses yang
memanggilnya. Alur lama `bagi10` mengirim ke `/api/kantor/jalan` (divisi simulasi panel), bukan ke profil —
itu sebabnya kantor bisa menampilkan "working 0" sementara hanya koordinator yang bergerak.

1. **Satu-satunya cara menjalankan profil adalah CLI-nya sendiri**:
   `hermes --profile <nama> -z "<tugas>" --yolo`. Tidak ada flag `-p` (yang ada `--cpu-profile`), jadi
   jangan menebak; uji dulu `hermes --profile riset -z "jawab OK"`.
2. **Tiap profil punya store sesi sendiri** (`/root/.hermes/profiles/<nama>/state.db`). Gateway default
   membaca `/root/.hermes/state.db`, jadi sesi 14 profil **tidak pernah** muncul di `session.list` gateway —
   HUD kantor akan selalu melaporkan 0 working walau pekerja sedang kerja. Jangan mengejar ini dengan
   mengubah gateway: pancarkan status dari sumber kita sendiri (langkah 4).
3. Orkestrator (`kerja.py`): jalankan N profil paralel dengan `ThreadPoolExecutor(max_workers=4)`,
   `subprocess.Popen([... ], stdout=open(<job>/<agent>.log,'w'))`, catat `mulai/selesai/kode` per agent,
   tulis `RINGKASAN.json` (job, tugas, hasil[]) lalu kirim satu ringkasan ke Telegram operator.
4. Jembatan status + pemicu (`jembatan.py`, PM2, 127.0.0.1:3002): `POST /kerja {tugas,agents}` → 202 `{job}`,
   `GET /status` → pekerja mana yang sedang jalan, `GET /riwayat`, `GET /sehat`. Tulis `AKTIF.json`
   **atomik** (`.tmp` + `os.replace`) setiap agent mulai/selesai — pembaca panel tidak boleh melihat JSON separuh.
   Panel/gerbang cukup membaca berkas ini untuk menggambar agent WORKING/IDLE.
5. Verifikasi tanpa menunggu selesai: `POST /kerja` lalu `GET /status` 5 detik kemudian harus memuat
   `pekerja:[{agent,mulai,...}]` dengan timestamp nyata. Bukti kerja sah = berkas hasil yang ditulis agent
   (mis. `bukti-<agent>.txt` berisi angka yang dia ukur sendiri), bukan "proses online".

