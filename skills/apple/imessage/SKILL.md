---
name: imessage
description: 'Use when sending or reading iMessages via imsg.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [apple, imessage, sms, macos, cli]
triggers:
  - "kirim iMessage / SMS lewat terminal"
  - "imsg chats / history / watch"
  - "baca riwayat percakapan Messages.app"
dependencies:
  - macOS dengan Messages.app login
  - "imsg (brew install steipete/tap/imsg)"
  - Full Disk Access untuk terminal + parent process
  - Automation -> Messages untuk mengirim
metadata:
  hermes:
    category: apple
---

# iMessage (imsg CLI)

`imsg` membaca `~/Library/Messages/chat.db` langsung (butuh Full Disk Access) dan
mengirim lewat Messages.app (butuh Automation). Output `--json` adalah **JSON Lines**:
satu objek per baris — pipa ke `jq -s` untuk jadi array.

## When to use

- User minta mengirim iMessage/SMS ke nomor, email iMessage, atau nama kontak.
- Perlu membaca riwayat percakapan atau memantau pesan baru (`watch`).
- Perlu filter riwayat berdasarkan rentang tanggal atau melacak pesan baru dari `rowid` terakhir.

Bukan untuk: Telegram/Discord/Slack/WhatsApp -> kanal gateway masing-masing; mengelola anggota grup (tambah/keluar) -> tidak didukung; kirim massal -> selalu tanya user dulu.

## Langkah kerja

1. Cek izin baca: `imsg chats --limit 3`. Kosong/error -> tambahkan terminal **dan**
   proses induknya (editor, Node, SSH server) ke Full Disk Access, lalu tutup-buka terminal.
2. Cari chat: `imsg chats --limit 20 --json`.
3. Baca riwayat: `imsg history --chat-id 42 --limit 10 --json | jq -s`.
   Filter waktu: `--start 2026-05-01T00:00:00Z --end 2026-05-06T00:00:00Z`.
4. Pantau pesan baru: `imsg watch --chat-id 42 --json`; tambah `--reactions` untuk tapback,
   `--since-rowid <id>` untuk melanjutkan dari penanda terakhir.
5. Kirim (setelah konfirmasi): `imsg send --to "+1..." --text "..."` atau
   `imsg send --chat-id 42 --text "..."` untuk grup. Lampiran: `--file <path>`.
   Layanan: `--service imessage|sms|auto` (default auto).
6. Verifikasi: baca `history` chat tersebut dan pastikan baris pesan baru muncul.

## Contoh

```bash
# temukan kontak "Mom", lalu kirim setelah dikonfirmasi
imsg chats --limit 20 --json | jq '.[] | select(.displayName // "" | contains("Mom"))'
imsg send --to "+155****3456" --text "Aku telat pulang" --service imessage

# riwayat 6 hari terakhir sebagai array JSON
imsg history --chat-id 42 --start 2026-05-01T00:00:00Z --end 2026-05-07T00:00:00Z --limit 50 --json | jq -s
```

## Edge case

- **Izin diberikan ke proses yang salah**: FDA berlaku per binary induk; menjalankan lewat
  SSH/editor/Node butuh izin untuk proses itu juga. Setelah memberi izin, terminal harus di-restart.
- **Nama kontak ambigu** (`--to "Jane"`): bisa cocok ke beberapa entri Contacts. Utamakan nomor
  lengkap atau `--chat-id` untuk grup.
- **`--limit` berlaku setelah filter** (default 50): `--limit 20 --start ...` mengembalikan maks 20 pesan di dalam jendela tanggal, bukan 20 terbaru global lalu difilter.
- **`--json` bukan array**: tanpa `jq -s`, `jq` akan error "Cannot iterate over null" pada skrip yang menganggap array.
- **SMS vs iMessage**: `--service imessage` gagal bila penerima tidak punya iMessage; `auto` membiarkan Messages.app memilih.
- **Ghost row**: dokumen `send` menyebut adanya pemeriksaan kegagalan "ghost row" di macOS Tahoe; jangan percaya begitu saja pada exit code — cek `history` sesudah kirim.
- **Linux**: hanya pratinjau baca-saja dengan `chat.db` yang disalin dari macOS; memantau langsung dan mengirim butuh macOS.
- **Lampiran**: path harus ada dan bisa dibaca; `~` sebaiknya diekspansi sendiri oleh shell.

## Guardrail

- **Selalu konfirmasi penerima dan isi pesan** sebelum `send`. Sebutkan nomor/nama dan teksnya.
- Jangan mengirim ke nomor tak dikenal tanpa persetujuan eksplisit.
- Jangan kirim massal atau berulang (rate-limit diri sendiri); satu pesan per permintaan.
- Jangan mengklaim pesan terkirim hanya karena exit code 0 — verifikasi lewat `history`.
- Jangan membocorkan isi percakapan ke pihak lain atau menulisnya ke berkas publik.

## Kriteria selesai

- Untuk baca: jumlah baris dan chat ID yang diminta benar-benar terambil (array JSON valid).
- Untuk kirim: pesan baru terlihat di `imsg history --chat-id ...` setelah pengiriman.
- Penerima (nomor/nama), layanan (iMessage/SMS), dan isi dilaporkan ke user.
- Bila gagal: pesan error asli disebutkan, bukan disamarkan.

## Sumber

- https://imsg.sh/quickstart (dibuka 2026-12-21) — FDA untuk terminal dan parent process, `--json` JSON Lines + `jq -s`, filter `--start/--end`, `watch --since-rowid`, `send --chat-id`, `--to` menerima nama kontak, dukungan Linux baca-saja.
- https://imsg.sh/history.html (dibuka 2026-12-21) — `--limit` default 50 dan diterapkan setelah filter tanggal; urutan newest-first, tie-break rowid menurun.
- https://github.com/openclaw/imsg/blob/main/docs/attachments.md (terlihat di hasil pencarian, 2026-12-21).
