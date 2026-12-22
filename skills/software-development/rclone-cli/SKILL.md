---
name: rclone-cli
description: 'Use when rclone copies, syncs, or mounts remote storage.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [rclone, sync, backup, cloud-storage, mount]
triggers:
  - "sinkron atau backup data antar remote (S3, Drive, SFTP, dll)"
  - "mount atau serve remote storage lewat rclone"
dependencies:
  - rclone >= 1.60
  - remote yang sudah dikonfigurasi (`rclone listremotes`)
metadata:
  hermes:
    category: software-development
---

# Rclone CLI

## When to Use

- Menyalin, menyinkronkan, atau memverifikasi data antara lokal dan remote (S3, Drive, Dropbox, SFTP, B2).
- Mount remote sebagai filesystem atau serve lewat WebDAV/SFTP/HTTP.
- Enkripsi di sisi klien (`crypt`), filter pola, atau bisync dua arah.

- Bukan untuk: transfer satu file via SSH (`scp`), backup penuh VPS ke zip (`vps-full-backup`), atau sinkronisasi Git (`git-pushing`).

## Langkah kerja

1. Cek versi dan remote: `rclone --version`, `rclone listremotes`.
2. Konfigurasi remote (interaktif atau `config create`); untuk berbagi config pakai `rclone config redacted`.
3. Selalu uji dengan `--dry-run` (atau `--interactive`) untuk `sync`, `move`, `delete`, `purge`.
4. Pilih subcommand: `copy` (tambah/update, tidak hapus), `sync` (dest identik dengan source, menghapus file ekstra), `bisync` (dua arah).
5. Verifikasi dengan `rclone check` / `rclone cryptcheck` sebelum menghapus source.
6. Baru jalankan tanpa dry-run; pantau dengan `-P`.

```bash
rclone config redacted      # config aman dibagikan
rclone config show          # berisi secret, jangan di-log
```

```bash
rclone copy -P --dry-run /data backup:archive/data
rclone sync --interactive /data backup:archive/data
rclone check /data backup:archive/data --one-way
rclone lsjson --max-depth 1 backup:archive/data | head
rclone bisync /data backup:data --resync
```

```bash
# Filter: hanya gambar, kecuali folder cache
rclone copy /data backup:archive/data \
  --include "*.{jpg,png,webp}" --exclude "cache/**" --dry-run

# Mount dan serve
rclone mount backup: /mnt/backup --vfs-cache-mode writes
rclone serve webdav --addr :8080 backup:/
```

```ini
# Enkripsi: remote crypt di atas remote storage
[crypt]
type = crypt
remote = backup:encrypted
filename_encryption = standard
directory_name_encryption = true
```

## Jebakan

- `sync` menghapus file di dest yang tidak ada di source — `--dry-run` wajib.
- `purge` mengabaikan filter dan menghapus seluruh path; perlakukan sebagai destruktif.
- Remote yang overlap (dest di dalam source) tidak didukung; pakai filter atau exclude-if-present.
- Symlink lokal tidak disalin/dihapus tanpa `--links`.
- Duplikat objek di provider bisa memicu error "Duplicate object" — jalankan `rclone dedupe`.
- Flag filter: `*` tidak melewati separator, `**` melewati; `{a,b}` alternatif; `{{regexp}}` regexp Go.
- Exit code `rclone check` non-zero berarti ada beda — jangan dianggap sukses.

## Kriteria selesai

- [ ] `--dry-run` sudah ditinjau dan jumlah file/byte masuk akal.
- [ ] `rclone check`/`cryptcheck` lulus setelah transfer.
- [ ] Tidak ada file ekstra terhapus tanpa persetujuan (atau sudah dipahami).
- [ ] Config tidak memuat secret saat dibagikan (`config redacted`).
- [ ] Mount/serve dihentikan bersih (tidak ada proses menggantung).

## Rujukan

- references/asli.md
- references/commands/ (semua subcommand)
- references/providers/ (S3, Drive, Dropbox, OneDrive, Azure, B2, GCS, SFTP)
- references/filtering.md · flags.md · crypt.md · bisync.md · chunker.md · combine.md · mount/usage
- scripts/install.sh

## Sumber

- https://rclone.org/docs/
- https://rclone.org/commands/rclone_sync/
- https://rclone.org/filtering/
- https://rclone.org/crypt/
