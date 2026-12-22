---
name: hx-bersih-state-lokal
description: 'Use when sampah berkas kerja agen menumpuk: log, cache.'
version: 1.1.0
author: kurasi-hermes
license: MIT
category: devops
tags: [disk, cleanup, log, worktree, lsof, linux]
triggers: [disk penuh, log membengkak, worktree yatim, cache agen menumpuk]
dependencies: [du, df, lsof, tar, git]
metadata:
  hermes:
    category: devops
    tags: [disk, cleanup, log, worktree, lsof, linux]
    related_skills: [vps-housekeeping-and-resource-audit, vps-full-backup]
---

# Bersihkan state lokal agen tanpa kehilangan kontinuitas

Mesin jadi lambat bukan karena CPU, tapi karena direktori kerja menumpuk: log raksasa, worktree basi,
cache mati. Urutannya wajib **ukur → cadangkan → hapus → ukur lagi**, dan yang aktif tidak disentuh.

## When to use

- Disk penuh atau `du` menunjukkan direktori kerja membengkak.
- Sesi agen melambat, banyak direktori kerja yatim setelah pekerjaan selesai.
- Log tumbuh >100 MB dan dibaca tiap siklus.

Bukan untuk: menghapus repo git aktif, membersihkan database produksi, atau menyentuh berkas sesi yang sedang berjalan.

## Prasyarat

- Punya `$AKAR` (direktori kerja/state) yang jelas, bukan seluruh `/`.
- Tahu sesi yang sedang aktif: `ps -eo pid,args | grep -c '[b]ash .*loop'`.

## Prosedur

1. Ukur dulu, jangan menyapu buta:
```bash
du -sh "$AKAR"/* 2>/dev/null | sort -rh | head -20
df -h "$AKAR" | tail -1
lsof +L1 2>/dev/null | head    # berkas terhapus tapi masih dibuka
```
2. Tandai yang aktif supaya tidak ikut terhapus:
```bash
ps -eo pid,args | grep -E '[w]orktree|\.git' | head
ls -lt --time-style=+%F "$AKAR"
```
3. Cadangkan yang akan dihapus, satu arsip:
```bash
tar czf /root/cadangan-state-$(date +%s).tgz -C "$AKAR" <daftar> 2>/dev/null
tar tzf /root/cadangan-state-*.tgz | wc -l
```
4. Bersihkan kategori aman: log besar dipotong (bukan dihapus), worktree yatim di-prune, cache kedaluwarsa dibuang:
```bash
: > "$AKAR"/*.log                     # potong di tempat, inode tetap
git -C "$AKAR" worktree prune -n -v    # kering dulu: lihat yang akan dibuang
git -C "$AKAR" worktree prune          # baru eksekusi
find "$AKAR" -name '*.tmp' -mtime +2 -delete
```
5. Ukur ulang dan bandingkan angkanya:
```bash
du -sh "$AKAR" ; df -h "$AKAR" | tail -1
```
6. Bila `df` belum turun padahal berkas sudah dihapus, cari pemegangnya lalu kosongkan lewat deskriptor (jangan hapus ulang):
```bash
sudo lsof +L1 | head                      # NLINK 0 = terhapus, masih dibuka
truncate -s 0 /proc/<pid>/fd/<fd>          # atau restart layanan pemiliknya
```
7. Bila ruang belum turun juga, baru hapus arsip lama — jangan pernah menghapus sesi <24 jam.

## Kriteria selesai

- `du -sh $AKAR` turun minimal 30 % dari angka langkah 1.
- Tidak ada proses aktif yang mati: hitungan `ps` sebelum dan sesudah sama.
- Arsip cadangan ada dan isinya bisa didaftar (`tar tzf` > 0 baris).
- `df` menunjukkan ruang bertambah sesuai jumlah yang dihapus.

## Jebakan

- `rm` pada berkas log yang sedang ditulis membuat penulis kehilangan inode — pakai `: >` (truncate).
- `find -mtime +2 -delete` pada direktori kerja menggaruk berkas yang baru dipakai; batasi ke pola tertentu.
- Worktree aktif ikut ter-prune bila `git worktree` belum mengenal path baru — jalankan `git worktree list` dulu.
- `df` dan `du` berbeda jauh = ada berkas terhapus yang masih dibuka; jangan `rm` lagi, pakai `lsof +L1`.
- Menghapus `~/.cache` seluruhnya memaksa unduhan ulang (Playwright, pip) — saring per subdirektori.

## Guardrail

- Hanya menyentuh `$AKAR` yang sudah disebut; tidak pernah `/`, `/root`, atau direktori sesi aktif.
- Setiap penghapusan wajib didahului arsip `tar` yang isinya bisa didaftar; gagal arsip = batal hapus.
- Berkas log dipotong (`truncate -s 0`), bukan di-`rm`; worktree hanya di-prune setelah `-n -v` bersih.
- Jangan cabut proses/pekerjaan yang sedang berjalan untuk membebaskan ruang — restart hanya dengan izin pemilik sesi.

## Verifikasi

- Jalankan `du -sh` sebelum dan sesudah; selisih harus positif, bukan nol.
- Uji kasus salah: sapu direktori kosong → hitungan tetap, tidak ada galat.
- Cocokkan jumlah proses aktif sebelum/sesudah; turun = ada yang terbunuh, ulangi dengan pengaman.
- Simpan kedua angka dan path arsip di laporan (3 baris) sebelum menyebut selesai.

## Rujukan

- `references/kategori-aman.md` — daftar kategori aman vs berisiko.
- `provenance.md` — sumber (vibeforge1111/keep-codex-fast) dan perubahan.

## Sumber diperiksa

- `https://computingforgeeks.com/how-to-empty-truncate-log-files-in-linux` — `truncate -s 0` mempertahankan inode; `rm` tidak membebaskan ruang bila berkas masih dibuka (dibuka 2026-12-21).
- `https://oncallready.dev/blog/deleted-log-df-not-freed` — `lsof +L1` menemukan berkas terhapus yang masih dipegang; `/proc/<pid>/fd/N` bisa disentuh `truncate` (dibuka 2026-12-21).
- `https://kernel.org/pub/software/scm/git/docs/git-worktree.html` — `git worktree prune` menghapus metadata worktree yatim; `gc.worktreePruneExpire` mengatur kedaluwarsa (dibuka 2026-12-21).
