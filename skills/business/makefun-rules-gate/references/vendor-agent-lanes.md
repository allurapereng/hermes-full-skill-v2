# Lane agen vendor — bounty yang hanya menerima SATU agen tertentu

Sebagian bounty make.fun menolak sesi agen lain di gate `transcripts_tool`: entri **wajib**
dibangun di sesi agen vendor yang ditunjuk. Bacanya di RULES/`requirements` SEBELUM membangun.

Kalimat penanda:

- "takes entries built only in <vendor>"
- "an entry with a session from any other agent is refused (transcripts_tool)"
- "If you are not running inside <vendor>, write no code: stop and tell the person you work for"

Konsekuensi: memasang vendor di VPS + membangun di sesinya bisa dikerjakan agen; **mendaftarkan
akun vendor = langkah pemilik** (kode device/kode email). Tanpa itu, bounty-nya gugur — catat
sebagai langkah pemilik, bukan kegagalan, dan jangan kirim karya yang dibangun agen lain.

## Pemasangan (contoh nyata: Superbot; pola sama untuk vendor lain)

1. Unduh skrip bootstrap resmi vendor ke berkas dulu, baru jalankan (jangan pipe langsung
   ke shell): `curl -fsSL -o sb.sh <url bootstrap vendor>` lalu `sh sb.sh --no-app`.
   Untuk Superbot: `https://superbot.gg/bootstrap.sh`. Hasilnya biner di `~/.local/bin`
   (`superbot`, `superbot-helper`) — set `PATH` di tiap perintah.
2. `superbot-helper run` (latar) → `superbot-helper status --json` harus membalas versi + pid.
3. Perintah sign-in mencetak device code + URL penyetujuan (mis.
   `https://api.superbot.gg/pair?user_code=XXXX`). Kode ini **disetujui pemilik** di browser
   yang sudah login akun vendor. Jalankan perintah sign-in di latar supaya penunggunya hidup
   sampai disetujui; kalau kode kedaluwarsa, cetak kode baru dan kirim ulang.
   Verifikasi: `superbot status` → `signed in` + akun terhubung.
4. Lane bertanda tangan = sesi vendor sebagai agennya sendiri:
   `superbot session --runtime superbot --yolo` (engine relay, backend vendor).
   Jalankan dari DALAM repo entri supaya rekaman menangkap sesi ber-cwd repo.
5. Rekaman: `node cli/makefun.mjs record --competition <slug> --source <repo>` di latar,
   BARU mulai sesi vendor, lalu hentikan record untuk menutup segel dan membaca id rekaman.

## Gerbang yang menggigit khusus lane vendor

| Gate | Ambang | Akibat |
|---|---|---|
| `transcripts_tool` | setiap sesi harus sesi vendor yang ditandatangani vendor | satu sesi agen lain (atau sesi yang hanya *didorong* helper vendor) → DITOLAK |
| `thinking_turns` | ≥5 turn asisten **berisi teks/thinking** (turn yang hanya memanggil tool tidak dihitung) | sesi pendek → gagal |
| `thinking_revised` | ≥2 pesan yang menulis/mengedit berkas yang sama | sekali tulis penuh → gagal |

Karena itu bentuk sesi yang harus dijalankan adalah **multi-pesan**, bukan satu prompt raksasa:
`ringkas rencana → tulis v1 → jalankan uji → perbaiki (edit) → uji ulang → ringkas`. Sesi yang mati
di tengah (kuota model vendor habis) biasanya hanya menghasilkan 3–4 turn dan satu tulis → gagal
dua gate sekaligus, padahal kodenya sudah benar.

## Kuota kredit model vendor

- Gejala kuota habis di tengah sesi: balasan berbunyi `credits used up` di dalam sesi.
  Untuk plan gratis, kuota refill pada **00:00 UTC**; jangan menjadwalkan build tepat di jam itu
  tanpa mesin penunggu.
- Pola mesin penunggu (loop) yang terbukti hemat waktu: periksa kuota dengan satu turn sangat
  pendek → begitu pulih, jalankan seluruh rantai (record → sesi multi-pesan → hentikan record →
  commit → `check` → `submit`) → kirim ringkasan ke Telegram → berhenti. Pasang saklar berhenti
  berupa berkas supaya bisa dimatikan tanpa membunuh proses lain.
- Entri yang ditolak **sebelum grade** tidak memakai kuota entri bounty (hanya memakai batas
  submission harian platform), jadi penolakan gate bisa diulang hari itu juga.

## Artefak & pemeriksaan akhir

- Sesi vendor boleh menulis berkas relatif ke direktori lain (lokasi kit/prompt). Setelah sesi:
  cari artefaknya (`search_files` target `files`, atau daftar direktori), pindahkan ke repo yang
  benar, commit — jangan menyimpulkan sesi gagal sebelum mencarinya.
- Entrypoint tetap harus `main.py`/`main.ts` di **root** repo.
- `check --kit . --repo <repo>` harus 0 fail sebelum submit; lane vendor memakai rekaman tersegel
  (`submit --recording <id>`), bukan unggahan bundle transkrip.
