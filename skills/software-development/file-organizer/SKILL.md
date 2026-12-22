---
name: file-organizer
description: 'Use when cleaning up and reorganizing messy folders.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [files, cleanup, duplicates, folder-structure, archive]
triggers:
  - "folder Downloads/Documents berantakan dan sulit dicari"
  - "mencari duplikat sebelum menghapus atau memindahkan"
  - "merencanakan struktur folder dan arsip proyek lama"
dependencies:
  - "bash, find, sha256sum/mv (coreutils)"
  - "opsional: trash-cli untuk hapus yang bisa dipulihkan"
metadata:
  hermes:
    category: software-development
---

# File organizer

## When to Use

- Folder Downloads/Documents berantakan, file tersebar, atau sulit ditemukan.
- Mau menemukan duplikat dan membebaskan ruang dengan aman (usul + persetujuan dulu).
- Struktur folder sudah tidak masuk akal dan perlu rencana reorganisasi.
- Bersiap mengarsipkan proyek lama atau membangun struktur folder proyek baru.

- Bukan untuk: backup penuh VPS (pakai `vps-full-backup`), membersihkan cache/state agen (pakai `hx-bersih-state-lokal`), atau menghapus file secara permanen tanpa rencana yang disetujui user.

## Alur kerja

1. Tanya scope: direktori mana, masalah utama, agresivitas (conservative vs comprehensive), folder yang dilindungi.
2. Inventaris: `du -sh "$DIR"`; `find "$DIR" -type f | wc -l`; `find "$DIR" -type f -printf '%s	%p
' | sort -nr | head -20`.
3. Breakdown tipe: `find "$DIR" -type f | sed 's/.*\.//' | sort | uniq -c | sort -rn | head -20`.
4. Kandidat duplikat: `find "$DIR" -type f -exec sha256sum {} + | sort | uniq -w64 -D | head -30` (hash sama = kandidat, belum tentu aman dihapus).
5. Tulis rencana (folder baru, file dipindah, rename, hapus) dan minta `yes/no/modify`.
6. Eksekusi bertahap: `mkdir -p "$DIR/Work/Documents"`; `mv -n -- "$src" "$dst"`; gunakan `trash-put` bila tersedia, bukan `rm`.
7. Verifikasi: hitung file sebelum/sesudah pada folder sumber, cek `du -sh`, sampel `ls`, dan `git status` bila di repo.

## Alur

- **Analyzes Current Structure**: Reviews your folders and files to understand what you have
- **Finds Duplicates**: Identifies duplicate files across your system
- **Suggests Organization**: Proposes logical folder structures based on your content
- **Automates Cleanup**: Moves, renames, and organizes files with your approval
- **Maintains Context**: Makes smart decisions based on file types, dates, and content
- **Reduces Clutter**: Identifies old files you probably don't need anymore
- **Understand the Scope**
- **Analyze Current State**
- **Identify Organization Patterns**
- **Find Duplicates**
- **Propose Organization Plan**
- **Create new folders**: [list]

## Aturan kerja

- Your Downloads folder is a chaotic mess
- You can't find files because they're scattered everywhere
- You have duplicate files taking up space
- Your folder structure doesn't make sense anymore
- You want to establish better organization habits
- You're starting a new project and need a good structure
- You're cleaning up before archiving old projects
- Which directory needs organization? (Downloads, Documents, entire home folder?)
- What's the main problem? (Can't find things, duplicates, too messy, no structure?)
- How aggressively to organize? (Conservative vs. comprehensive cleanup)
- Total files and folders
- File type breakdown
- Size distribution
- Date ranges
- Obvious organization issues
- Documents (PDFs, DOCX, TXT)

## Perintah kunci

```
   # Get overview of current structure
   ls -la [target_directory]

   # Check file types and sizes
   find [target_directory] -type f -exec file {} \; | head -20

   # Identify largest files
   du -sh [target_directory]/* | sort -rh | head -20

   # Count file types
   find [target_directory] -type f | sed 's/.*\.//' | sort | uniq -c | sort -rn
   
```
```
   # Find exact duplicates by hash
   find [directory] -type f -exec shasum -a 256 {} \;
# Group by the digest field using a filename-safe script; the full output line includes paths.
# Identical hashes are candidates: compare bytes and metadata before any removal.

   # Find files with similar names
   find [directory] -type f -printf '%f\n' | sort | uniq -d

   # Find similar-sized files
   find [directory] -type f -printf '%s %p\n' | sort -n
   
```
```
   # Organization Plan for [Directory]

   ## Current State

   - X files across Y folders
   - [Size] total
   - File types: [breakdown]
   - Issues: [list problems]

   ## Proposed Structure

   [Directory]/
   ├── Work/
   │ ├── Projects/
   │ ├── Documents/
   │ └── Archive/
   ├── Personal/
   │ ├── Photos/
   │ ├── Documents/
   │ └── Media/
   └── Downloads/
   ├── To-Sort/
   └── Archive/

   ## Changes I'll Make

   1. **Create new folders**: [list]
   2. **Move files**:
      - X PDFs → Work/Documents/
      - Y images → Personal/Photos/
      - Z old files → Archive/
   3. **Rename files**: [any renaming patterns]
   4. **Delete**: [duplicates or trash files]

   ## Files Needing Your Decision

   - [List any files you're unsure about]

   Ready to proceed? (yes/no/modify)
   
```

## Jebakan

- Any files or folders to avoid? (Current projects, sensitive data?)
- Avoid spaces (use hyphens or underscores)
- Avoid version numbers in names (use version control instead)
- `mv -n` diam-diam melewati benturan nama; cek hasil dan exit code, jangan asumsi berhasil.
- Flatten banyak file dengan nama sama akan menimpa; pertahankan subfolder/tahun.
- `find -type f` tidak melihat symlink; `-L` bisa loop dan menggandakan hitungan.
- File tersembunyi (`.env`, `.git`) ikut terhitung; kecualikan sebelum memindahkan.
- Hash sama hanya kandidat: bandingkan bytes, mtime, dan konteks sebelum menghapus.
- Jangan memindahkan file yang direferensikan kode/konfigurasi; cek `rg "<nama>"` dulu.
- `mv` lintas filesystem menyalin lalu menghapus; pakai `cp -a` + verifikasi bila ragu.
- Nama dengan spasi/newline: selalu kutip; `find -print0` + `xargs -0` untuk batch.
- Hapus hanya setelah persetujuan eksplisit; pakai trash agar bisa dipulihkan.

## Verifikasi
- Jalankan inventaris 2× pada folder yang sama; jumlah dan ukuran harus konsisten.
- Bandingkan `find "$DIR" -type f | wc -l` sebelum dan sesudah; pemindahan tidak boleh mengurangi/menambah jumlah total.
- Cek sampel file pindah dengan `ls -l` dan `sha256sum` (isi tidak berubah).
- Uji rencana dengan satu file bentrok nama: `mv -n` harus terlihat gagal/skip dan dilaporkan.
- Untuk repo, `git status --short` harus menunjukkan hanya perubahan yang dimaksud.

## Sumber
- https://www.gnu.org/software/coreutils/manual/html_node/du-invocation.html
- https://man7.org/linux/man-pages/man1/find.1.html
- https://www.freedesktop.org/wiki/Specifications/trash-spec/
- https://docs.python.org/3/library/hashlib.html

## Rujukan
- `references/asli.md` — panduan asli dan template rencana organisasi.
