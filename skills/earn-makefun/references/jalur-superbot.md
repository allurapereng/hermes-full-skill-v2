# Jalur Superbot — bounty make.fun yang hanya menerima sesi Superbot

Dipakai ketika bagian **Transcript gate** di `RULES.txt` berbunyi entri *"takes entries built only in Superbot
(https://superbot.gg/)"* (atau bounty memakai `strict_transcripts`). Sesi Hermes/Cursor/Codex ditolak
`transcripts_tool` **bagaimanapun** dijalankan — termasuk headless maupun lewat rekaman.

Pengecualian yang menipu: sesi agen lain tetap membuat `record` menyegel sesuatu, dan `check` lokal bisa lulus
7 pass / 0 fail, tetapi penolakan datang dari server pada gate `transcripts_tool`/`thinking_*`. Jangan submit
sampai sesi yang direkam benar-benar lahir dari CLI agen yang diwajibkan.

## 1) Pasang & masuk (sekali per akun)

```bash
curl -fsSL -o /tmp/superbot-bootstrap.sh https://superbot.gg/bootstrap.sh
head -20 /tmp/superbot-bootstrap.sh        # periksa isinya sebelum menjalankan
sh /tmp/superbot-bootstrap.sh --no-app     # helper + CLI terpasang ke ~/.local/bin
export PATH="$HOME/.local/bin:$PATH"
superbot-helper run                        # helper hidup: soket ~/.superbot/helper.sock
superbot signin                            # cetak: code XXXX-XXXX + https://api.superbot.gg/pair?user_code=...
```

Kode device **disetujui pemilik** di browser (satu klik, sekali seumur akun); setelah itu log berbunyi
`signed in https://api.superbot.gg`. Kode bisa kedaluwarsa — jalankan `superbot signin` lagi (cetak cepat),
jangan menunggu. `superbot status --json` memastikan helper hidup sebelum sesi dijalankan.

## 2) Bangun entri

```bash
cd <repo entri>                                             # sesi direkam dengan cwd ini
node <kit>/cli/makefun.mjs record --competition <slug> --source <repo> > ~/.makefun/record-<slug>.log 2>&1 &
superbot session --runtime superbot --yolo                   # lane bertanda tangan
# ... kirim tugas sebagai giliran prompt, tunggu selesai, lalu matikan proses record (kill PID)
superbot run -p "<prompt>"                                   # alternatif satu-shot, tanpa giliran
```

- Header sesi yang benar menyebut `engine relay` + `backend superbot` + `model superbot`; kalau tidak, lane-nya salah.
- Jalankan `record` **sebelum** sesi menulis baris pertama: record menangkap store sesi yang muncul setelah baris start-nya.
- Bukti lane benar terlihat saat rekaman disegel: berkasnya dinamai `ses_*.jsonl (superbot)`.
- Sesi satu-shot yang hanya menulis sekali sering gagal gate giliran/revisi (di bawah) — pakai sesi interaktif dan
  kirim tugas berurutan.

## 3) Gate yang menggigit (terukur)

| Gate | Syarat | Cara memenuhinya |
|---|---|---|
| `transcripts_tool` | seluruh sesi entri berasal dari agen yang diwajibkan | jalankan sesi HANYA lewat CLI agen itu |
| `thinking_turns` | **≥5 turn asisten yang membawa teks** | pecah pekerjaan jadi beberapa giliran |
| `thinking_revised` | berkas deliverable ditulis/diedit di **≥2 pesan asisten** | minta sesi menulis v1, menguji, lalu memperbaiki berkas yang sama |

Rancangan giliran yang lolos: (1) baca RULES + sumber target, ringkas; (2) tulis deliverable v1; (3) jalankan
verifikasi/grader dan laporkan angka; (4) perbaiki berkas yang sama dan tunjukkan perubahannya; (5) jalankan ulang
verifikasi dan ringkas. Lima giliran itu sekaligus memenuhi turn dan revisi.

Sesi yang mati di tengah (kuota model habis) juga menggagalkan gate ini walau karyanya sudah benar — periksa
kelengkapan giliran SEBELUM menyegel/mengirim, bukan sesudahnya.

## 4) Kredit model & kuota entri

- `no backend answered — superbot: credits used up` = jatah harian plan Free habis; reset **00:00 UTC**. Jangan
  mengubah apa pun — jadwalkan build ulang setelah reset (mis. daemon yang menunggu, lalu record → sesi → check → submit).
- Kuota entri tetap milik make.fun dan **per bounty**: entri yang ditolak pra-penilaian tidak memakai kuota harian,
  jadi setelah dibangun ulang masih boleh dikirim di hari yang sama. Sebelum `record` baru, cek
  `makefun status --competition <slug>` (`entries made`, `left today`).
- Rekaman lama **tidak** bisa diperbaiki: penolakan `thinking_turns`/`thinking_revised` menuntut rekaman baru +
  commit baru + sesi agen baru.

## 5) Tutup entri

Recording id muncul saat record dihentikan (`saved to ~/.makefun/recordings.json`); submit memakai
`--recording <id> --source <repo> --commit <sha 40 karakter>`. Kalau CLI tidak menyebut id, baca `recordings.json`
(entri untuk kompetisi ini, ambil `sealed_at` terbaru) — jangan menebak.
