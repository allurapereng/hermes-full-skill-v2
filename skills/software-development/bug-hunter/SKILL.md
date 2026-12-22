---
name: bug-hunter
description: 'Use when reproducing and fixing a bug systematically.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [debugging, bug, bisect, reproduction, regression]
triggers:
  - bug/error dilaporkan dan perlu direproduksi lalu diperbaiki
  - regresi muncul dan perlu commit penyebabnya
  - perlu membuat minimal reproducible example atau tes regresi
dependencies:
  - akses repo, log, dan lingkungan reproduksi
  - git (untuk git bisect)
  - test runner proyek
metadata:
  hermes:
    category: software-development
    tags: [debugging, bug, bisect, reproduction]
---

# bug-hunter — reproduksi, isolasi, perbaikan terbukti

Alur: reproduksi → catat lingkungan/bukti → perkecil kasus → hipotesis → uji
satu variabel → perbaiki → buktikan dengan tes. Untuk regresi, `git bisect`
melakukan binary search commit penyebab; `git bisect run <cmd>` mengotomasi
pencarian dan `git bisect reset` mengembalikan posisi. MRE (minimal,
reproducible example) harus **minimal**, **complete**, dan **reproducible**.

## When to use

- Ada bug/error yang perlu langkah reproduksi dan akar masalah yang jelas.
- Fitur yang dulu jalan kini rusak dan perlu commit/PR penyebabnya.
- Ingin menulis laporan bug atau tes regresi yang bisa direproduksi orang lain.

**Bukan untuk:** pertanyaan "bagaimana cara pakai" (dokumentasi); perf regression
tanpa profil (pakai profiling); menebak-nebak dengan mengubah banyak baris.
Jangan memakai `git bisect` di worktree kotor tanpa menyimpan perubahan.

## Langkah kerja

1. Kumpulkan bukti: langkah persis, versi aplikasi/OS/browser, data input,
   pesan error, stack trace lengkap, timestamp, dan log terkait.
2. Reproduksi lokal. Catat apakah selalu terjadi atau intermiten. Jangan
   memperbaiki sebelum punya langkah reproduksi yang bisa diulang.
3. Perkecil: buang kode/input yang tidak perlu, satu perubahan pada satu waktu,
   sampai kasus terkecil masih memunculkan bug.
4. Buat hipotesis spesifik dan uji dengan log/breakpoint/pengukuran — bukan
   menebak. Catat hasil setiap percobaan.
5. Untuk regresi, cari commit dengan bisect:

```bash
git bisect start
git bisect bad                 # HEAD rusak
git bisect good <sha-lama>     # commit yang masih baik
git bisect run ./repro.sh      # exit 0 = good, non-zero = bad
git bisect reset               # setelah selesai
```

   Untuk commit yang tidak bisa di-build, `git bisect skip`; alternatif manual:
   `git bisect good` / `git bisect bad` di tiap langkah.
6. Tulis tes yang gagal karena bug (regression test), lalu buat perbaikan
   minimal. Jalankan tes tadi dan tes terkait.
7. Hapus instrumentasi debug, perbarui dokumentasi bila perlu, dan catat akar
   masalah + bukti.

## Contoh

Laporan bug yang baik: "Login timeout karena cookie sesi kedaluwarsa sebelum
pemeriksaan auth selesai; terjadi di v1.4.2, Chrome 131, selalu setelah IDLE
15 menit; stack trace ...". Tambahkan perintah/input minimum dan output yang
diharapkan vs diamati.

## Edge case

- Bug intermiten: jalankan dalam loop, tambah log dengan timestamp/korelasi,
  periksa race condition, cache, atau perbedaan lingkungan.
- Heisenbug hilang saat di-debug: ubah timing/logging, jangan ubah logika dulu.
- `git bisect` gagal karena worktree kotor → stash/commit dulu; jangan reset.
- Commit di tengah tidak build → `git bisect skip`, lalu verifikasi dua commit
  terakhir secara manual.
- Bug berasal dari dependency: buat MRE terpisah dan catat versinya.
- Tes yang ada mungkin mengunci perilaku salah; perbaiki tes dengan alasan.

## Guardrail

- Jangan "shotgun debugging" (ubah banyak hal sekaligus).
- Jangan menonaktifkan/menghapus tes agar lulus; jangan menelan error.
- Jangan mengklaim fixed tanpa tes yang gagal sebelum dan lulus sesudah.
- Jangan menjalankan bisect/reset di repo dengan perubahan belum disimpan.
- Jangan memasukkan secret/PII ke laporan bug atau log.

## Kriteria selesai

- Langkah reproduksi terdokumentasi; gagal sebelum fix, lulus sesudahnya.
- Tes regresi ditambahkan; suite terkait hijau.
- Akar masalah dan commit/PR penyebab (bila regresi) dijelaskan.
- Debug artifact sudah dibersihkan.

## Sumber

- https://git-scm.com/docs/git-bisect — start/bad/good/run/skip/reset
- https://stackoverflow.com/help/minimal-reproducible-example — minimal, complete, reproducible
- https://alpeshkumar.com/systematic-debugging-guide — reproduce, isolate, test, verify
