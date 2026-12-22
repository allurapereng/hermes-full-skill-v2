---
name: apple-reminders
description: "Use when managing Apple Reminders via remindctl."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [apple, reminders, remindctl, macos, eventkit]
triggers:
  - "remind me to ... (harus muncul di iPhone)"
  - "tambah/cari/selesaikan pengingat Apple Reminders"
  - "remindctl"
dependencies: [remindctl, macOS 14+]
metadata:
  hermes:
    category: apple
---

# Apple Reminders (remindctl)

`remindctl` memberi akses terminal ke Apple Reminders lewat EventKit. Pengingat tetap
tersinkron lewat iCloud seperti yang diketik di Reminders.app — bukan database terpisah.

## When to use

- User bilang "ingatkan aku …" dan pengingat harus muncul di Reminders.app / iPhone / iPad.
- User minta menambah, mencari, mengubah, menandai selesai, atau mengekspor pengingat.
- User bertanya "apa saja yang jatuh tempo / terlambat / minggu ini?".
- User ingin membaca atau membersihkan daftar (list) tertentu.

**Bukan untuk:** pengingat yang dikirim agen sebagai pesan (pakai cronjob); acara kalender
(Calendar/Google Calendar); manajemen tugas proyek (GitHub Issues, Notion); notifikasi di
luar macOS — `remindctl` tidak jalan di Linux/VPS.

## Prasyarat

- macOS 14+ (Sonoma) dan Reminders.app; full Reminders access untuk terminal yang menjalankan.
- `brew install steipete/tap/remindctl`.
- `remindctl status` lalu `remindctl authorize` bila izin belum ada.
- `remindctl doctor --for-agent` untuk mendiagnosa izin dan akses rich-store.

## Langkah kerja

1. **Pastikan kanal.** Bila user hanya bilang "remind me", tanyakan apakah maksudnya
   Apple Reminders (sinkron ke ponsel) atau alert agen (cronjob). Jangan menebak.
2. **Cek alat dan izin.** `remindctl status`; bila mentok, `remindctl doctor --for-agent`.
3. **Ambil konteks dulu.** `remindctl list` untuk nama list; `remindctl search "<kata>"` dan
   `remindctl info <id>` untuk memastikan item belum ada (hindari duplikat).
4. **Tulis dengan field eksplisit.** Selalu sebut `--list`, `--due`, dan bila perlu
   `--alarm`; untuk judul multi-kata pakai kutip.
5. **Verifikasi read-back.** `remindctl info <id> --json` atau `remindctl today --json`;
   pastikan `dueDate` (tenggat) dan `alarmDate` (notifikasi) sesuai permintaan.
6. **Mutasi destruktif hanya dengan persetujuan.** `complete` boleh setelah item ditunjukkan;
   `delete`/`list --delete` butuh konfirmasi eksplisit dan `--force`.

## Contoh

```bash
# 1) cek izin
remindctl status
remindctl doctor --for-agent

# 2) lihat daftar dan cari duplikat
remindctl list
remindctl search "hairdresser" --list Personal

# 3) buat: jatuh tempo 14:00, notifikasi 13:30
remindctl add "Hairdresser" --list Personal \
  --due "2026-05-15 14:00" --alarm "2026-05-15 13:30"

# 4) tambah URL (disimpan di EventKit + baris catatan terkelola)
remindctl add "Beli headphone" --list Errands --url "https://example.com/product"

# 5) verifikasi
remindctl info 1 --json
remindctl today --json

# 6) selesai / hapus
remindctl complete 1 2 3
remindctl delete 4A83 --force
```

## Referensi cepat

| Kebutuhan | Perintah |
|---|---|
| Hari ini / besok / minggu / terlambat | `remindctl today` · `tomorrow` · `week` · `overdue` |
| Akan datang / terbuka / selesai / semua | `remindctl upcoming` · `open` · `completed` · `all` |
| Tanggal tertentu | `remindctl 2026-01-04` |
| Cari judul, catatan, URL | `remindctl search "invoice" --list Work --json` |
| Detail satu item | `remindctl info 4A83 --json` |
| Ekspor | `remindctl export --list Work --export-format csv` |
| Buka di aplikasi / deep link | `remindctl open 1` · `remindctl link 1` |
| Buat/ubah/hapus list | `remindctl list Projects --create` · `--rename Office` · `--delete --force` |
| Output | `--json` (skrip), `--plain`, `--quiet` |

Format tanggal yang diterima: `today`, `tomorrow`, `yesterday`, `YYYY-MM-DD`,
`YYYY-MM-DD HH:mm`, ISO 8601 (`2026-01-04T12:34:56Z`).

## Edge case

- **UI menampilkan waktu alarm, bukan waktu due.** Reminders.app bisa mengelompokkan item
  menurut `alarmDate`. Jangan menyimpulkan due bergeser — cek `--json` dan bandingkan
  `dueDate` vs `alarmDate`.
- **`--due` dan `--alarm` field berbeda.** `--due` = tenggat; `--alarm` = pemicu notifikasi
  (warisan perilaku `EKCalendarItem`). Minta nudge lebih awal secara eksplisit.
- **Nama list ambigu.** Resolusi: exact → case-insensitive → normalized (abaikan emoji/tanda
  baca). Bila ambigu, pakai `--list-id 7A12` untuk semua operasi.
- **Indeks bergeser.** `1`, `2` berasal dari listing default; setelah create/complete, indeks
  berubah. Untuk skrip, pakai ID stabil (`info`/`search` mengembalikan ID).
- **Zona waktu.** `YYYY-MM-DD HH:mm` ditafsirkan waktu lokal mesin; bila harus mutlak, kirim
  ISO 8601 dengan offset/`Z`.
- **Izin kurang.** Gejala: command gagal atau list kosong padahal ada isi. Jalankan
  `doctor --for-agent`; jangan mengulang create berkali-kali (bisa menghasilkan duplikat).
- **Item berulang/nota kompleks.** Jangan mengarang dukungan flag yang tidak ada di
  `--help`; bila flag tidak tersedia, katakan tidak didukung.

## Guardrail

- Jangan menghapus item/list tanpa persetujuan eksplisit; `--force` hanya setelah user melihat
  nama item dan setuju.
- Jangan pernah mengklaim berhasil dari exit code saja — selalu read-back `--json`.
- Jangan menyesatkan soal sinkronisasi: remindctl menulis EventKit/iCloud, bukan server lain.
- Jangan menyimpan data pribadi dari reminder ke log/chat di luar yang diminta.
- Bila alat tidak terpasang atau bukan macOS, berhenti dan laporkan; jangan mensimulasikan hasil.

## Kriteria selesai

- [ ] Item yang dibuat/diubah terbaca ulang dengan list, `dueDate`, dan `alarmDate` yang benar.
- [ ] Tidak ada duplikat (pencarian dilakukan sebelum create).
- [ ] Setiap hapus/complete massal punya persetujuan eksplisit.
- [ ] Kanal (Reminders vs cron) sudah dikonfirmasi, bukan diasumsikan.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://raw.githubusercontent.com/steipete/remindctl/main/README.md — dibuka 2026-12-21
- https://raw.githubusercontent.com/openclaw/remindctl/main/README.md — dibuka 2026-12-21 (mirror)
