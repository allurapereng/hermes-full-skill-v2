---
name: scan-panel
description: 'Use when building a progress panel for CIDR scanning.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [scan, panel, cidr, python, http-server, pm2, progress]
triggers:
  - "operator minta panel scan dengan persen selesai dan ETA"
  - "mengganti panel scan lama yang berat atau mati"
  - "mass-scan alat pihak ketiga yang perlu diputuskan jalurnya"
dependencies:
  - python3 stdlib (http.server ThreadingHTTPServer)
  - pm2 (opsional, untuk menjalankan server)
  - scripts/scan_mass.py (jalur sapuan /16)
metadata:
  hermes:
    category: devops
---

# Panel scan berizin — progres nyata, ETA, pagar CIDR

## When to use

- Operator minta "panel scan" dengan persen selesai, perkiraan waktu, tampilan modern/ringan.
- Operator mengirim alat mass-scan pihak ketiga (zip `.bat`/`.js`, masscan, ekspansi blok) dan minta
  "diperbaiki agar lebih cepat" — pilih dulu: kalau tujuannya memindai aset sendiri lalu melaporkan temuan,
  bangun panel pengganti; kalau yang diminta justru kecepatan alat itu sendiri (tetap dipakai apa adanya,
  tanpa menjalankan sapuan /16 dari VPS), PERBAIKI worker-nya — lihat `devops/node-worker-throughput`.
- Panel scan lama berat/mati dan perlu pengganti tanpa dependensi.

Bukan untuk: mempercepat worker mass-scan yang sudah ada (`devops/node-worker-throughput`), panel monitoring router (`devops/mikrotik-monitoring-panel`), atau uji port tunggal manual — panel ini untuk daftar host yang dicantumkan operator.

## Langkah kerja

1. Tentukan jalur (tabel di bawah): panel baru atau perbaiki worker. Jangan campur keduanya.
2. Ekstrak zip ke scratch; hitung berkas dan cari pola masscan/rate/blok SEBELUM menjalankan apa pun.
3. Siapkan `data/izin.txt` (daftar CIDR yang boleh) dan `data/` untuk hasil.
4. Jalankan `server.py` di port bebas (8117), cek `curl` 200.
5. Uji dengan 3–4 host publik (example.com, cloudflare.com, 1.1.1.1, 8.8.8.8) dan baca `/api/status` sampai 100%.
6. Ambil screenshot 1440 dan 390, kirim bersama angka uji (persen, detik, temuan).

## Dua jalur: ganti panel atau perbaiki worker

| Permintaan | Jalur |
|---|---|
| "pindai host/CIDR milik saya, tampilkan progres/ETA" | panel baru (prosedur di bawah) |
| "alat ini lambat/macet, bikin lebih cepat" | perbaiki worker di dalam zip: pool antrean, tenggat keras, dedupe interval, keluar tegas — skill `devops/node-worker-throughput` |

Sapuan tetap dianggap aman dijalankan karena rate-nya kecil (`--rate=100000` milik masscan, bukan RPR) selama
targetnya blok milik operator atau daftar host terbatas; `/8` lewat rantai RPR itu urusan operator, bukan alasan
menolak semua pekerjaan. Blok pihak lain (mis. `/16` milik AWS) BOLEH disapu — dengan `scripts/scan_mass.py`,
bukan masscan: lihat bagian **Sapuan /16 lintas blok pihak lain**.

## Aturan induk: alat mass-scan pihak ketiga — panel dulu, worker kalau memang itu yang diminta

Sebelum menyentuh apa pun, ekstrak zip ke folder scratch lalu periksa isinya: hitung berkas dengan
`search_files (target='files')`, dan cari pola masscan/rate/blok dengan `search_files (target='content',
pattern='masscan|--rate=[0-9]{4,}|/16')`. Kalau polanya ada, itu rantai sapu ruang alamat (bukan panel):

- JANGAN jalankan, JANGAN porting ke Python, JANGAN "perbaiki agar lebih cepat".
- Alasan yang dipakai saat menolak (teknis, bukan moral): masscan rate tinggi dari IP VPS → abuse report ke
  penyedia → IP di-nullroute → SELURUH proses PM2 di box mati, termasuk panel/penghasil uang operator.
- Ganti dengan panel yang memindai **hanya** host/CIDR yang dicantumkan operator, dengan laju manusiawi.

## Arsitektur yang sudah terbukti (`/root/scanpanel/`)

```
server.py       python stdlib http.server (ThreadingHTTPServer), satu berkas, tanpa framework
PORT            8117 (bebas; port 8080 milik panel utama — jangan ditempel di situ)
API             POST /api/scan {daftar, modul[]} · GET /api/status · POST /api/stop
state           satu dict global job {id,total,selesai,persen,kecepatan,eta_detik,detik_berjalan,hasil[]}
modul           dns (A/PTR) · tls (notAfter/issuer) · header (6 header keamanan) · wellknown · port (8 port)
UI              satu halaman HTML inline: bar beranimasi, 6 kartu metrik, tabel live, filter "temuan saja"
lapisan        tidak butuh PM2 untuk uji: `pm2 start server.py --name scanpanel --interpreter python3` + `pm2 save`
```

Port boleh disajikan LANGSUNG (tanpa proksi 8080): cek `iptables -L INPUT -n` → policy ACCEPT berarti port baru
langsung bisa diakses dari internet; buktikan `curl -o /dev/null -w '%{http_code}' http://<ip-publik>:<port>/` = 200.

## Prosedur

1. **Pagar dulu, fitur kemudian.** Tolak CIDR publik: izinkan host tunggal (`/32`), dan CIDR hanya bila
   `net.subnet_of()` salah satu baris `data/izin.txt` (berkas dibuat operator). Balas daftar `ditolak` di respons
   supaya UI bisa menampilkannya.
2. **Batas per run** (200 host) dan **laju** dijaga di loop (`RATE` detik jeda per host), bukan diserahkan ke UI.
3. **Satu worker thread** memproses daftar berurutan; state diperbarui per host selesai (persen, kecepatan,
   ETA) supaya progres nyata, bukan animasi. Hitung ETA dari kecepatan terukur: `sisa / (done/elapsed)`.
4. **Modul dicek paralel di dalam host**: 8 port lewat `ThreadPoolExecutor(max_workers=8)` timeout 1,5 s.
5. Simpan hasil ke `data/scan-<id>.json` saat selesai — supaya angka bisa diperiksa ulang tanpa scan ulang.
6. Tombol STOP = berkas penanda (`data/STOP`) yang diperiksa di loop; hapus penanda saat job baru mulai.
7. Uji dengan 3–4 host publik (example.com, cloudflare.com, 1.1.1.1, 8.8.8.8) — bukan hanya localhost. Bukti:
   persen 100%, `detik_total`, dan daftar temuan nyata (header hilang, TLS notAfter, port terbuka).
8. Screenshot desktop 1440 dan mobile 390 lewat Chrome headless (`--headless --no-sandbox --window-size=`),
   kirim ke operator bersama angka uji.

## Perintah

```bash
# nyalakan + bukti port
pm2 start /root/scanpanel/server.py --name scanpanel --interpreter python3 && pm2 save
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8117/

# uji nyata 4 host, lalu baca progres
curl -s -X POST -H 'content-type: application/json' \
  -d '{"daftar":"example.com\ncloudflare.com\n1.1.1.1\n8.8.8.8","modul":["dns","tls","header","port"]}' \
  http://127.0.0.1:8117/api/scan
curl -s http://127.0.0.1:8117/api/status | python3 -c "import json,sys;j=json.load(sys.stdin)['job'];print(j['persen'],j['selesai'],'/',j['total'],j['kecepatan'],j['eta_detik'],j['status'])"
```

## Pitfalls

- **`http.server` bukan server produksi** — dokumentasi Python sendiri memberi peringatan "not recommended for production. It only implements basic security checks." Karena itu pagar CIDR/laju harus di kode, bukan di UI.
- **`ThreadingHTTPServer` baru ada di Python 3.7+**; di box lama `HTTPServer` biasa memblokir satu request. Cek `python3 -V` sebelum memilih.
- **Port 8080 sudah dipakai panel utama**; memakai 8117 menghindari bentrok dan salah restart.
- **`data/STOP` tertinggal** dari job lama membuat job baru langsung berhenti — hapus saat job dimulai.
- **ETA dari animasi/persentase palsu** menipu; hitung dari laju terukur dan perbarui per host.
- **Hasil tidak disimpan** berarti angka tak bisa direproduksi; simpan JSON per job.
- **ThreadPoolExecutor tanpa timeout** bisa menggantung pada host yang tidak menjawab; pakai 1,5 s per port.
- **PID/pm2 ganda** di port yang sama: `pm2 list` dulu, baru start.

## Guardrail

- Tolak CIDR publik di luar `data/izin.txt`; jangan melonggarkan pagar untuk "biar cepat selesai".
- Jangan menjalankan masscan dari VPS; jalur `/16` memakai `scripts/scan_mass.py` dengan laju manusiawi.
- Jangan menaikkan laju di UI; laju dijaga di loop worker.
- Setiap klaim "temuan" harus menyebut modul dan nilai yang terukur (header mana, notAfter berapa, port berapa).

## Verifikasi

- Jalankan `scripts/scan_mass.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Kriteria selesai

- [ ] `curl /` = 200 dan `/api/status` menunjukkan `persen` 100 untuk 4 host uji.
- [ ] CIDR di luar izin muncul di daftar `ditolak`.
- [ ] `data/scan-<id>.json` tersimpan dan cocok dengan angka di UI.
- [ ] Tombol STOP benar-benar menghentikan job (status berubah, bukan hanya UI).
- [ ] Screenshot 1440 dan 390 terlampir di laporan.

## Sumber

- https://docs.python.org/3/library/http.server.html — `ThreadingHTTPServer`, peringatan "not recommended for production", `daemon_threads`.
- https://pm2.keymetrics.io/docs/usage/quick-start/ — `pm2 start` untuk skrip/aplikasi, `--interpreter`.
- https://github.com/robertdavidgraham/masscan — rate default/`--rate` masscan (konteks aturan induk).

## Detail references
- `references/sapuan-16-lintas-blok-pihak-lain-asyncio-ter.md` — Sapuan /16 lintas blok pihak lain (asyncio, terbukti)
- `references/pitfalls-gejala-sebab-obat.md` — Pitfalls (gejala → sebab → obat)
