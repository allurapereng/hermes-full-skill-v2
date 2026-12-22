---
name: mikrotik-netops
description: 'Use when operasi PPPoE dan hotspot di RouterOS.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [devops, mikrotik, routeros, pppoe, hotspot]
triggers:
  - cek PPPoE
  - pelanggan offline
  - /ppp/secret/print
  - /ip/service/print
dependencies:
  - python>=3.10
metadata:
  hermes:
    category: devops
---

# MikroTik NetOps (PPPoE + Hotspot, ROS 6)

Operasi harian ISP di RouterOS 6: membaca router lewat API tanpa merusak stream, membedakan secret
vs sesi vs pelanggan yang sebenarnya putus, mengatur rate-limit berpasangan, dan mengubah service
port tanpa mematikan produksi. Skill ini **bukan** pengganti `mikrotik-isp-tuning` (tuning
queue/DNS/CPU) dan `mikrotik-monitoring-panel` (panel baca-saja) — ini lapisan operasi + audit.

## When to use

- Perintah seperti "cek PPPoE", "kenapa pelanggan offline", "hitung yang putus-nyambung".
- Audit read-only: profil tanpa rate-limit, secret tanpa sesi, IP kembar, queue-type hilang,
  server PPPoE yang auth-nya longgar.
- Perlu mengubah port service (`www`, `api`, `winbox`, `api-ssl`) di router produksi.
- Panel menampilkan angka yang tidak cocok dengan router (341 vs 367 vs 5.329).

Bukan untuk: tuning queue/DNS/CPU (pakai `mikrotik-isp-tuning`), panel baca-saja
(`mikrotik-monitoring-panel`), atau keluar dari RouterOS (`docker-container-escape`).

## 0. Langkah kerja

1. Jawab dulu pertanyaan "angka apa yang ditanya": secret, sesi PPPoE, sesi hotspot, atau voucher.
2. Jalankan `ros.py --uji` untuk memastikan koneksi dan identitas router benar.
3. Audit read-only (`pppoe_audit.py`, lalu `flap_report.py` bila perlu) dua kali berturut-turut.
4. Baru boleh menulis: minta persetujuan eksplisit, ambil `.id` dari `/print`, jalankan satu `/set`,
   lalu cetak ulang untuk membuktikan hanya satu service berubah.
5. Laporkan temuan dengan nama + angka; jangan mencampur jenis angka.

## 1. Fakta lapangan (diukur 2026-11-30, CCR1009 produksi)

| Hal | Nilai nyata | Sumber |
|---|---|---|
| Board / OS | CCR1009-7G-1C-1S+, ROS **6.49.23** stable, arsitektur `tile` | `/system/resource/print` |
| RAM / CPU | 1,98 GB (1,74 GB bebas) · CPU 22–28% | idem |
| PPPoE | **341 secret = 341 sesi aktif**, 0 disabled, 0 sesi hantu | `pppoe_audit.py` |
| Profil PPP | 14 (rate-limit contoh `15m/40m`, pasangan 4-tingkat contoh `10M/10M 20M/25M 7500K/7500K 11/14 8 1250K/1250K`) | `/ppp/profile/print` |
| Server PPPoE | 12 server, auth `pap,chap,mschap1,mschap2`, profil default `default` | `pppoe_audit.py` |
| Hotspot | **5.329 voucher/user**, 9 server (8 aktif), 10 profil, **367 online** saat diukur | `/ip/hotspot/user/print` |
| Queue | simple **736** baris, tree 0 | `/queue/simple/print` |
| NAT | 53 baris; **hanya 1** `srcnat masquerade` aktif dan **tanpa out-interface** | `/ip/firewall/nat/print` |
| Service | `api` 8728 & `winbox` 8291 aktif; `www/www-ssl/api-ssl/telnet/ftp/ssh` disabled | `/ip/service/print` |
| Latensi API | 1 koneksi ≈ 1,2 dtk lewat tunnel; 5 perintah ≈ 6 dtk | diukur |
| Flap | 343 user dilacak, 145 putus / 3 hari (1,92/jam), 286 user tanpa putus, terburuk 15× | `flap_report.py` |

Angka-angka ini penting karena tiga angka "pelanggan" yang berbeda sering dikira bug: **5.329** =
jumlah voucher yang pernah dibuat, **367** = sesi hotspot online, **341** = sesi PPPoE online.
Jangan pernah membandingkan angka lintas jenis ini.

## 2. Gerbang keras (sebelum bilang "sudah")

- [ ] Perubahan service: sesudah `set`, `/ip/service/print` menunjukkan **hanya satu** service
      berubah; kalau lebih dari satu berubah, langsung balikkan.
- [ ] Angka pelanggan diambil dari sumber yang jelas jenisnya (secret vs sesi vs voucher) dan
      disebut jenisnya di laporan.
- [ ] Audit read-only dijalankan minimal 2× berturut-turut dengan hasil sama (koneksi tunnel bisa
      putus di tengah; hasil separuh bukan hasil).
- [ ] Setiap temuan punya contoh nama + angka, bukan "ada beberapa".
- [ ] Tidak ada perintah tulis (`/set`, `/add`, `/remove`, `/enable`) tanpa perintah eksplisit
      pemilik router untuk router produksi.

## 3. Perintah (semua read-only, terverifikasi di router ini)

```bash
S=~/.hermes/skills/devops/mikrotik-netops/scripts
python3 $S/ros.py --uji                       # identitas + resource, 2 koneksi
python3 $S/ros.py --perintah '/ppp/profile/print' --proplist name,rate-limit
python3 $S/pppoe_audit.py                     # hitungan + temuan (0 temuan hari ini)
python3 $S/pppoe_audit.py --json --ketat      # untuk cron: exit 1 bila ada temuan
python3 $S/flap_report.py --top 10            # dari state panel
python3 $S/flap_report.py --ukur 25           # ukur langsung 25 dtk, tenggang 10 dtk
```

Gerbang perubahan service (manual, dua langkah, selalu dengan `.id`):

```bash
python3 $S/ros.py --perintah '/ip/service/print' --proplist .id,name,port,disabled
# lalu, hanya setelah pemilik router setuju:
#   /ip/service/set =.id=*1 =disabled=yes      (contoh id, bukan nama)
python3 $S/ros.py --perintah '/ip/service/print' --proplist .id,name,port,disabled
```

Catatan protokol: login API 6.43+ mengirim `=name=` dan `=password=` langsung; router lama membalas
`=ret=<challenge>` dan menuntut `=response=00` + `md5("\x00"+sandi+challenge)`. Semua kata dikodekan
panjang+isi dan tiap perintah ditutup `\x00`; `!done` menutup, `!trap` = galat. Detail di
`references/routeros-api.md`.

## Pitfalls

- **Dua angka mirip dianggap bug**: voucher vs sesi hotspot vs sesi PPPoE (lihat §1). Selalu sebut
  jenis angka saat melapor.
- **Menjalankan audit sekali lalu percaya**: tunnel bisa putus di tengah; hasil separuh terlihat
  seperti "0 temuan". Jalankan 2× dan bandingkan.
- **Mengubah service dengan nama, bukan `.id`**: nama bisa sama/berubah; selalu ambil `.id` dari
  `/ip/service/print` lalu `/set =.id=...`.
- **Dokumentasi umum RouterOS 7**: manual.mikrotik.com menampilkan versi 7.x; di ROS 6 path dan
  output bisa beda. Verifikasi di router (`/system/package/print`) sebelum menulis prosedur.
- **Rate-limit 4 tingkat** (`a/b c/d ...`) dibaca berpasangan; salah pasangan = antrean salah. Lihat
  `references/pppoe-hotspot-model.md`.
- **API lambat lewat tunnel** (~1,2 dtk/koneksi): jangan membuka koneksi baru per perintah; pakai
  klien yang mempertahankan satu koneksi dan tampilkan progres.

## Verifikasi

- `python3 $S/pppoe_audit.py --json --ketat` dijalankan 2×; hitungan dan temuan identik.
- Satu kasus sah dan satu kasus salah: profil dengan rate-limit valid tidak dilaporkan, profil tanpa
  rate-limit dilaporkan.
- `python3 $S/flap_report.py --top 10` exit 0 dan mencetak baris nyata.
- Untuk perubahan service: cetak `/ip/service/print` sebelum dan sesudah; hanya satu baris berbeda.

## Kriteria selesai

- [ ] Jenis angka (secret/sesi/voucher) disebut di laporan.
- [ ] Audit read-only 2× konsisten; ada contoh nama + angka untuk setiap temuan.
- [ ] Tidak ada perintah tulis tanpa persetujuan eksplisit.
- [ ] Perubahan service diverifikasi dengan `.id` dan print sebelum-sesudah.

## Sumber

- https://manual.mikrotik.com/docs/developer-guides/api — protokol API, login 6.43+ dan contoh Python 3.
- https://manual.mikrotik.com/docs/7.25/system-information-and-utilities/services — daftar service (`api` 8728, `api-ssl` 8729, `www` 80, `winbox` 8291).
- https://manual.mikrotik.com/docs/cli-reference/ppp/profile — `/ppp/profile` (versi 7.26; bandingkan dengan ROS 6 di router).
- https://help.mikrotik.com/docs/display/RKB/RouterOS+API — basis pengetahuan API.

## Referensi

- `references/routeros-api.md` — protokol biner, katalog galat, pemetaan path ROS6↔ROS7, transkrip insiden service port.
- `references/pppoe-hotspot-model.md` — model data PPP/hotspot, semantik rate-limit 4 tingkat, aturan flap 10 dtk.
- `references/1-prosedur.md`, `references/3-jebakan-gejala-sebab-perbaikan.md`
- `mikrotik-isp-tuning` — queue/DNS/CPU (tuning, bukan operasi).
- `mikrotik-monitoring-panel` — panel baca-saja yang memakai klien API yang sama.
