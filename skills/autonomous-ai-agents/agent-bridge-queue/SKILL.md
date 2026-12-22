---
name: agent-bridge-queue
description: "Use when two agents on one VPS exchange JSON tasks."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [agent-bridge, queue, filesystem, atomic-rename, polling, orchestration]
triggers: ["kirim tugas ke agen lain", "folder antrean JSON", "os.rename klaim tugas", "agen tanpa port masuk", "peti surat HTTPS", "bridge key X-Bridge-Key"]
dependencies: ["python3 stdlib", "satu VPS/folder bersama atau endpoint HTTPS", "nginx (opsional, facade /bridge/)"]
metadata:
  hermes:
    category: autonomous-ai-agents
    related_skills: ["parallel-cell-swarm", "hermes-agent"]
---

# Jembatan tugas bersama: Hermes ↔ agen lain (folder antrean + daemon)

Menghubungkan Hermes di VPS ini dengan agen/VM lain sehingga perintah dari satu sisi bisa dieksekusi sisi lain dan
jawabannya kembali. Tidak butuh broker atau framework: **satu folder antrean + satu daemon kecil**, setiap tugas =
satu berkas JSON, klaim pakai `os.rename` (atomik) sehingga tidak mungkin dijalankan dua kali.

## When to use

- Operator minta "perintah dari Telegram diteruskan ke saya dan ke agen X, dan sebaliknya" — dua agen di satu VPS harus bertukar tugas.
- Agen seberang (VM operator, agen vendor) perlu mengirim tugas ke Hermes tanpa membuka port publik (pola peti surat HTTPS tarik-keluar).
- Butuh jejak audit: siapa mengirim apa, kapan, hasilnya apa, berapa detik.
- **Bukan untuk:** orkestrasi banyak worker paralel dalam satu mesin (pakai `parallel-cell-swarm`), atau delegasi kode ke CLI (pakai `claude-code`/`grok`/`blackbox`).

## Agen seberang TANPA port masuk — peti surat HTTPS (tarik keluar)

Bila mesin agen seberang tidak membuka satu pun port TCP (pemindaian 1–20000 kosong, `tailscale ping` timeout,
ICMP tetap tembus), berhenti memindai dan jangan tawarkan SSH lagi. Jalur yang bekerja: agen seberang **menarik
keluar** (outbound) ke endpoint HTTPS milik VPS — tidak ada port yang dibuka di sisinya, tidak butuh Tailscale.

1. **Buka facade loopback bridge ke HTTPS** lewat nginx: sisipkan
   `location ^~ /bridge/ { proxy_pass http://127.0.0.1:3003/; proxy_http_version 1.1; proxy_set_header Host $host; proxy_read_timeout 30s; client_max_body_size 1m; }`
   ke blok `server { listen 443 ssl; ... }` — **bukan** blok `listen 80` (blok 80 hanya redirect; blok pertama yang
   cocok dengan `root /var/www/x402;` sering blok 80 → patch masuk ke tempat salah, `nginx -t` gagal, lalu
   `systemctl reload nginx` tetap mencetak sukses tanpa memuat apa pun). Verifikasi `grep -n 'listen 443\|/bridge/'`,
   baru `nginx -t && systemctl reload nginx`.
2. **Tambah tiga endpoint agen di daemon bridge** (kunci `X-Bridge-Key` wajib, 401 tanpa itu):
   - `GET /<agen>/inbox` → daftar berkas di `<agen>/masuk/` (id, tugas, dari, dibuat).
   - `POST /<agen>/klaim {id}` → `os.rename` dari `<agen>/masuk/` ke `<agen>/kerja/`; 404/409 bila sudah diambil.
   - `POST /<agen>/jawab {id, jawaban, ok}` → tulis `<agen>/keluar/<id>.json`. Sebelum menulis, **baca berkas tugas
di `kerja/` atau `masuk/` dan salin `dari`, `tugas`, `dibuat` aslinya** ke berkas jawaban; loop pengangkat memakai
     `dari` itu untuk memutuskan notifikasi Telegram — kalau distempel `dari=<agen>`, notifikasi ditekan dan hasil
     tak pernah sampai ke chat.
   - Konstanta folder baru (mis. `MUSE_KERJA`) diletakkan di blok konstanta atas (sebelum `def pastikan_folder`),
     bukan disisipkan di dalam fungsi; kalau tidak, `NameError` baru muncul saat daemon dinyalakan.
3. **Skrip penarik di sisi agen** (satu berkas stdlib, taruh di situs publik, mis. `https://<domain>/<agen>/inbox.py`):
   perintah `cek` · `ambil [--hook "CMD"]` (klaim semua lalu simpan ke `~/.<agen>/inbox/<id>.json`, mencetak tugas,
   memanggil hook dengan env `<AGEN>_ID`/`<AGEN>_TUGAS`) · `jawab <id> "teks"` · `kirim "tugas"` (agen → Hermes) ·
   `daemon 60`. Kunci dibaca dari `~/.<agen>/bridge.key` (0600) atau env — jangan pernah di URL/argv.
4. **Pemasangan di agen = tiga baris + satu cron**: unduh skrip, tulis kunci ke `~/.<agen>/bridge.key`, tambahkan
   `* * * * * python3 ~/.<agen>/inbox.py ambil >> ~/.<agen>/inbox.log 2>&1`.
5. **Uji ujung-ke-ujung dari VPS sebagai klien agen** (env kunci + `HOME=/tmp/<agen>-uji` supaya berkas uji tidak
   mencemari folder asli): kirim tugas `ke=<agen>` → `inbox` melihatnya → `ambil` → `jawab` → `hasil/<id>.json`
   memuat `oleh=<agen>`, `dari=telegram`; `inbox` tanpa kunci = 401.

### Pitfall khusus peti surat HTTPS
- **`ambil` mengklaim SEMUA tugas, termasuk tugas nyata yang sudah menunggu.** Saat menguji, pakai satu tugas uji
  baru dan jangan menjawab tugas lama; kalau keliru mengklaim, pulihkan berkas tugas aslinya dari salinan
  `~/.<agen>/inbox/<id>.json` ke `<agen>/masuk/` dan hapus `hasil/<id>.json` palsunya, lalu laporkan apa adanya.
- **Restart daemon setelah patch: ambil PID dari pemilik port**, bukan `ps | grep` pola nama skrip — baris perintah
  pemanggil di shell sendiri memuat pola itu sehingga SIGTERM membunuh shell yang sedang bekerja
  (`ss -ltnp | awk '/127.0.0.1:<port>/{match($0,/pid=([0-9]+)/,a); print a[1]}'`). Penjaga 30-detik menyalakan ulang
  daemon; beri jeda satu siklus sebelum menguji HTTP.

## Files
- `references/skema-dan-uji.md` — skema JSON, perintah CLI/HTTP lengkap, dan daftar uji yang dipakai.
- `templates/bridge_starter.py` — kerangka daemon siap salin (folder queue, klaim atomik, dua arah, kunci HTTP).
- `templates/inbox_poller.py` — skrip penarik keluar untuk agen tanpa port masuk (cek/ambil/jawab/kirim/daemon); ubah `AGEN` + `BASE`, kunci di `~/.<agen>/bridge.key` 0600.

## Detail references
- `references/pitfalls-semuanya-pernah-menggigit.md` — Pitfalls (semuanya pernah menggigit)
- `references/prosedur.md` — Prosedur
- `references/menyerahkan-paket-ilmu-skill-soul-memori-ke-.md` — Menyerahkan paket ilmu (skill/SOUL/memori) ke agen seberang

## Verifikasi

- `GET /status` dengan header kunci → `{"ok":true,...}`; tanpa header → 401.
- Dua arah: hasil `ke=<agen>` muncul sebagai `hasil/<id>.json` dengan `oleh`=<agen>, dan `ke=hermes` dengan `oleh:"hermes"` + `detik` wajar.
- `status` setelah uji: `kerja=0`, `<agen>_masuk=0`, `gagal=0` — antrean bersih.
- Mati-hidup penjaga: hentikan proses daemon → port hilang → tunggu ≤1 siklus → port hidup lagi.

## Pola yang sama di sumber lain

- `claude-agent-bus` (MIT): routing kerja antar-agen hanya dengan direktori — tanpa database, tanpa broker pesan.
- `swarm-lib`: "filesystem-as-orchestrator" — antrean `os.rename` atomik + `status.json` checkpoint supaya kerja bertahan saat konteks dipadatkan, crash, ratelimit, atau restart.
- Bila agen tidak bisa membuka webhook, sumber memakai pola **polling inbox** (Mermail): agen menarik keluar sesuai jadwal — sama dengan skrip `inbox.py` di skill ini.

## Sumber

- https://github.com/thedavidmurray/claude-agent-bus
- https://dobryakov.net/howto/a2a-file-bus.html
- https://github.com/dpdanpittman/swarm-lib
- https://mermail.app/blog/agent-email-without-public-webhook
