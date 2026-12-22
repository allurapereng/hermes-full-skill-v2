---
name: apple-notes
description: 'Use when reading or editing Apple Notes via memo.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [apple, notes, macos, cli, memo]
triggers:
  - "buat/cari catatan di Apple Notes"
  - "memo notes -a / -s / -f"
  - "ekspor catatan Notes ke Markdown"
dependencies:
  - macOS dengan Notes.app dan iCloud login
  - "memo (brew tap antoniorodr/memo && brew install antoniorodr/memo/memo)"
  - Automation permission untuk Notes.app
metadata:
  hermes:
    category: apple
---

# Apple Notes (memo CLI)

`memo` adalah CLI Python untuk Apple Notes **dan** Apple Reminders dari terminal.
Catatan dibaca sebagai Markdown; tambah/edit lewat `$EDITOR`; pindah folder, telusuri
subfolder, cari fuzzy, dan ekspor ke HTML lalu Markdown. Status proyek: *under
development* — perilaku flag bisa berubah, cek `memo notes --help` bila ragu.

## When to use

- User minta membuat, mencari, mengedit, memindahkan, atau mengekspor catatan Apple Notes.
- Informasi perlu muncul di semua perangkat Apple (sinkron iCloud), bukan cuma di sesi agen.
- Perlu membersihkan/merapikan catatan ke folder atau mengekspor ke Markdown.

Bukan untuk: pengingat/tugas ber tanggal -> `apple-reminders`; catatan internal agen yang tak perlu sinkron -> tool `memory`; vault Markdown -> `obsidian`; Notes.app tidak ada (Linux/Windows) -> tidak didukung.

## Langkah kerja

1. Pastikan host macOS dan `memo --version` jalan; kalau belum:
   `brew tap antoniorodr/memo && brew install antoniorodr/memo/memo`.
2. Verifikasi izin: `memo notes | head` harus menampilkan catatan. Bila kosong/ditolak,
   beri Automation access (System Settings -> Privacy -> Automation) lalu ulangi.
3. Cari dulu sebelum menulis: `memo notes -s "kata kunci"` (fuzzy) atau
   `memo notes -f "Nama Folder"`.
4. Tulis: set `EDITOR` lebih dulu (mis. `export EDITOR=vim`), lalu `memo notes -a`
   (atau `memo notes -a -f "Folder"`). `-a` adalah flag tanpa argumen judul — judul
   ditulis di dalam editor.
5. Edit/pindah/hapus bersifat interaktif: `memo notes -e`, `-m`, `-d`. Jalankan dengan
   `pty=true` bila agen butuh terminal interaktif.
6. Ekspor: `memo notes -ex` (HTML, lalu konversi ke Markdown bila perlu).

## Contoh

```bash
export EDITOR=nano
memo notes -s "invoice"                 # cari
memo notes -a -f "Keuangan"             # tambah ke folder Keuangan
memo notes -ex                          # ekspor
```

User: "catat ide meeting tadi ke Notes folder Kerja" -> buka editor lewat `memo notes -a -f "Kerja"`, tulis isi, simpan, lalu konfirmasi dengan `memo notes -s "<judul>"`.

## Edge case

- **Catatan berisi gambar/attachment**: edit lewat AppleScript terbatas — gambar yang dipertahankan akan ditambahkan di **akhir** catatan walau placeholder-nya di tengah. Jangan edit catatan bergambar kalau urutan gambar penting.
- **`memo notes -a` tidak menerima judul** sebagai argumen; itu membuka `$EDITOR`. Tanpa `EDITOR` yang diset, perintah bisa gagal/menggantung.
- **Perintah interaktif** (`-e`, `-d`, `-m`) butuh TTY; di sesi non-interaktif pakai `pty=true`.
- **Subfolder**: daftar menampilkan struktur folder; pakai nama folder seperti yang tercetak, jangan mengarang path.
- **Sinkron iCloud** butuh jeda; catatan yang baru dibuat mungkin belum muncul di perangkat lain saat itu juga.
- `memo` juga menangani Reminders; jangan campur aduk dengan skill `apple-reminders` (remindctl) dalam satu alur.

## Guardrail

- Jangan hapus catatan tanpa konfirmasi eksplisit user (`-d` interaktif, tetap minta izin).
- Jangan menimpa isi catatan yang sudah ada untuk "merapikan"; buat catatan baru atau tunjukkan diff dulu.
- Jangan mengklaim catatan tersimpan tanpa membaca ulang (`memo notes -s`).
- Jangan menulis data sensitif ke Notes tanpa diminta.

## Kriteria selesai

- Catatan yang diminta ada dan bisa ditemukan ulang lewat `memo notes -s "<judul>"` (atau terlihat di daftar folder).
- Isi yang dibaca ulang cocok dengan yang diminta (bukan hanya "perintah sukses").
- Folder tujuan benar; disebutkan ke user.
- Untuk operasi hapus/pindah: user sudah mengonfirmasi dan hasilnya diverifikasi.

## Sumber

- https://raw.githubusercontent.com/antoniorodr/memo/master/README.md (dibuka 2026-12-21) — fitur (Notes + Reminders, baca Markdown, subfolder, ekspor HTML), status under development, keterbatasan gambar yang dipindah ke akhir catatan.
- https://antoniorodr.github.io/memo/ (dibuka 2026-12-21) — dokumentasi resmi memo: Notes + Reminders, keyboard-driven, demo.
- https://github.com/antoniorodr/memo (terlihat di hasil pencarian, 2026-12-21).
