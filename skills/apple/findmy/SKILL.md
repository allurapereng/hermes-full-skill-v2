---
name: findmy
description: "Use when locating Apple devices or AirTags via Find My."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [apple, findmy, airtag, macos, peekaboo, applescript]
triggers:
  - "where is my iPhone / AirTag / keys"
  - "track AirTag location over time"
  - "buka Find My di Mac"
dependencies: [macOS, FindMy.app, peekaboo (opsional), screencapture]
metadata:
  hermes:
    category: apple
---

# Find My (Apple)

Apple tidak menyediakan CLI/API untuk Find My. Skill ini membuka FindMy.app lewat
AppleScript, lalu membaca layar dengan screenshot + `vision_analyze` atau UI map
dari `peekaboo`. Akurasi dan kesegaran lokasi tetap milik Apple; skill hanya membaca.

## When to use

- User bertanya "di mana iPhone/AirTag/dompet/kucing saya?".
- User minta memantau pergerakan AirTag (rute kucing, barang) dalam rentang waktu.
- User minta membuka Find My, memilih tab Devices/Items, atau menyalin lokasi sebuah item.
- User minta mengecek apakah perangkat sedang offline ("No location found").

**Bukan untuk:** melacak perangkat orang lain tanpa izin; mengubah pengaturan iCloud;
mengakses Find My lewat server/API (tidak ada); mencari file atau data di perangkat.

## Prasyarat

- macOS dengan FindMy.app dan iCloud sudah masuk; item/perangkat sudah terdaftar.
- Terminal punya Screen Recording (dan Accessibility untuk klik UI).
- Opsional: `brew install steipete/tap/peekaboo` untuk otomasi UI yang lebih andal.
- Untuk sesi SSH/LaunchAgent, screenshot butuh host/bridge yang punya izin; siapkan
  Peekaboo Bridge bila perlu (`peekaboo permissions status`, `peekaboo bridge status`).

## Langkah kerja

1. **Konfirmasi target.** Minta nama perangkat/item dan apakah ini perangkat user sendiri.
   Tolak permintaan yang mengarah ke pelacakan orang tanpa persetujuan.
2. **Buka aplikasi.** `osascript -e 'tell application "FindMy" to activate'` lalu tunggu
   ±3 detik sampai UI termuat.
3. **Pilih tab.** Devices untuk iPhone/iPad/Mac/AirPods; Items untuk AirTag/AirTag lain.
4. **Ambil bukti layar.** `screencapture` atau `peekaboo see`; simpan ke folder scratch,
   bukan ke repo.
5. **Baca dengan vision.** Tanyakan lokasi, timestamp, dan status (mis. "No location found").
   Jangan mengarang koordinat dari piksel.
6. **Catat/iterasi.** Untuk pemantauan, ulangi tiap interval dan simpan hasil terstruktur
   (timestamp, label, alamat, confidence); hentikan bila user sudah cukup.

## Contoh

```bash
# Cara dasar: buka, tunggu, screenshot, baca
osascript -e 'tell application "FindMy" to activate'
sleep 3
screencapture -w -o ~/.hermes/cache/scratch/findmy.png

# Pindah ke tab Items (AirTag)
osascript -e '
tell application "System Events"
  tell process "FindMy"
    click button "Items" of toolbar 1 of window 1
  end tell
end tell'

# Cara disarankan: peekaboo memetakan elemen + anotasi
peekaboo permissions status
peekaboo see --app "FindMy" --json --annotate --path ~/.hermes/cache/scratch/findmy-ui.png
peekaboo click --on B3 --app "FindMy"
peekaboo see --app "FindMy" --no-elements --path ~/.hermes/cache/scratch/findmy-detail.png
```

```bash
# Pantau airtag tiap 5 menit (batasi durasi; jangan jalan tanpa batas)
for i in $(seq 1 12); do
  screencapture -w -o ~/.hermes/cache/scratch/findmy-$(date +%H%M%S).png
  sleep 300
done
```

Setelah screenshot, panggil `vision_analyze` dengan pertanyaan: "Sebutkan item yang
terlihat, alamat/lokasi, timestamp update, dan status 'No location found' bila ada."

## Referensi cepat (peekaboo)

| Kebutuhan | Perintah |
|---|---|
| Izin | `peekaboo permissions status` · `permissions grant` |
| Peta UI + ID elemen | `peekaboo see --app FindMy --json` |
| Screenshot beranotasi | `peekaboo see --app FindMy --annotate --path out.png` |
| Klik elemen | `peekaboo click --on <id> --app FindMy` |
| Klik via teks | `peekaboo click "Items" --app FindMy --window-id <id>` |
| Daftar window | `peekaboo window list --app FindMy --json` |

## Edge case

- **"No location found".** Item offline, baterai habis, atau belum pernah terlihat jaringan
  Find My. Laporkan status itu apa adanya; jangan mengulang screenshot tanpa batas.
- **Aplikasi tidak di depan.** Update live dan pembacaan UI bisa berhenti saat Find My
  diminimalkan/tertutup; jaga tetap foreground selama sesi.
- **Izin layar.** Tanpa Screen Recording, `screencapture` menghasilkan gambar kosong.
  Cek `peekaboo permissions status` sebelum menyalahkan AppleScript.
- **UI berubah antar versi macOS.** Nama tombol/elemen bisa berbeda; bila `--on` gagal,
  refresh `see` dan pakai `window list` untuk mengunci window.
- **Sesi SSH/headless.** Screenshot bisa hanya wallpaper; gunakan Peekaboo Bridge host
  yang punya izin, atau minta operator menjalankan langkah ini di layar lokal.
- **AirTag bergerak.** Satu screenshot hanya satu titik waktu; jangan mengklaim rute dari
  dua titik. Butuh banyak sampel + timestamp.
- **Item dibagikan.** Find My bisa menampilkan item milik orang lain yang dibagikan ke user;
  pastikan kepemilikan sebelum melaporkan.

## Guardrail

- Hanya lacak perangkat/item milik user atau yang dibagikan secara eksplisit. Tolak
  permintaan stalking, pelacakan mantan, atau pemantauan tanpa persetujuan.
- Jangan menyimpan riwayat lokasi lebih lama dari yang diminta; hapus screenshot/log
  sementara setelah ringkasan dibuat.
- Jangan mengklaim lokasi presisi lebih tinggi dari yang terlihat di layar.
- Jangan mengubah pengaturan Find My/iCloud atau mematikan notifikasi.
- Bila izin tidak tersedia, berhenti dan jelaskan langkah manual; jangan memalsukan hasil.

## Kriteria selesai

- [ ] Item/perangkat yang benar sudah dipilih dan terlihat di screenshot.
- [ ] Jawaban menyertakan lokasi yang terbaca, timestamp, dan status keandalan.
- [ ] Tidak ada klaim lokasi yang tidak didukung screenshot.
- [ ] Screenshot sementara dibersihkan atau lokasinya disebutkan ke user.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://github.com/openclaw/Peekaboo/blob/main/docs/quickstart.md — dibuka 2026-12-21
- https://github.com/steipete/peekaboo/blob/main/docs/commands/see.md — dibuka 2026-12-21
- https://github.com/openclaw/Peekaboo/blob/main/docs/commands/click.md — dibuka 2026-12-21
- https://support.apple.com/guide/findmy-mac/locate-an-item-fmmc686ad7a1/mac — dibuka 2026-12-21
