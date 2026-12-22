# lanjutan

**Tangga kehilangan (kapan sebuah temuan layak dilaporkan):** stabil 3x · ada kontrol negatif se-kelas · ada kehilangan terukur (dampak nyata, bukan absen belaka). Belum lulus ketiganya → label `kandidat`, tetap dilaporkan, jangan ditahan.

### Aturan struktur skill (dipakai saat menulis/merapikan)

1. Satu konsep = satu tempat. Duplikasi dipindah, bukan disalin.
2. Struktur baku: `## When to Use` → `## Prerequisites` (bila perlu) → `## Quick Reference` (bila perlu) → `## Procedure` → `## Pitfalls` → `## Verification`. Hanya yang pertama dituntut linter; sisanya konvensi agar agent menemukan prosedur dan cara verifikasi cepat.
3. Detail panjang pindah ke `references/`, `scripts/` untuk yang bisa dijalankan, `assets/` untuk berkas contoh.
4. Jangan menulis tool/flag/path yang tidak ada. Perintah yang dicantumkan harus pernah dijalankan atau diverifikasi.
5. Setiap perubahan skill: naikkan `version`, catat alasan di changelog berkas terkait.
6. Bukti sebuah skill benar-benar terpilih/dikenal loader: cek `skills_list()`. Tabel `hermes skills list` memotong nama panjang dengan `…`, jadi pencarian nama utuh bisa melaporkan "tidak ada" padahal skill-nya terpasang — jangan pakai tabel CLI sebagai bukti.
7. Audit/consolidasi SELURUH perpustakaan (bukan satu skill): ikuti prosedur + tabel keputusan SERAP / GABUNG / PERTAHANKAN / ARSIP di skill `hermes-skill-creator`, berkas `library-audit.md` di dalam folder rujukannya. Satu taksonomi bersama (tangga bukti, skala sumber) hidup di berkas ini; skill lain menunjuk ke sini, tidak menyalin versi yang berbeda.


