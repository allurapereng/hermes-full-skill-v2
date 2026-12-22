# Audit penuh sebelum kirim (semua instrumen, bukan satu gerbang)

## Audit penuh sebelum kirim (semua instrumen, bukan satu gerbang)

Standing requirement operator: satu entri tidak dikirim sebelum diaudit dengan **seluruh** alat yang kita punya,
dan setiap temuan diperbaiki di karya. Jalankan berurutan, catat angkanya, baru submit.

| alat | perintah | ambang lulus |
|---|---|---|
| brief 3 lapis | `python3 meta_brief.py <RULES.txt>` | matriks eksplisit/dinilai/larangan terbaca |
| kriteria juri | `python3 juris5.py --repo <repo>` | **5/5**, exit 0 |
| audit karya | `python3 audit_karya.py --repo <repo>` | skor **100**, **0 temuan**, halaman semua lulus |
| rubrik visual | `vision_analyze` pada cover **dan** panel detail | **≥40/50** (10 komponen artfex), dan angka di gambar wajib cocok dengan log generator |
| cek halaman | `python3 tools/verify-page.py out` | semua cek lulus |
| audit repo | `bash tools/audit.sh` | `every check passed` |
| simulator | `python3 expert_pack.py simulate <slug>` | **≥75** |
| firewall | `python3 expert_pack.py firewall <slug>` | **LULUS** |
| gate resmi | `check --kit . --repo <repo> --transcripts <tar>` | **0 fail** |

Aturan yang membuat audit ini berguna:

- **Perbaiki karya, bukan angka laporan.** Temuan ditutup dengan perubahan nyata (kontras, kualitas gambar,
  judul, isi), lalu audit diulang. Kalau temuan berasal dari gerbang yang salah ukur, perbaiki gerbangnya dan
  tulis alasannya — jangan menurunkan karya demi alat sendiri.
- **Perbaikan visual lewat token, bukan prosa.** Kontras/palet diubah di variabel CSS (`--muted`, `--faint`) karena
  byte-nya netral; menambah prosa saat teks sumber sudah ~99% dari 65.536 byte akan memotong sumber yang dibaca juri.
- **Setiap perubahan wajib rebuild penuh** (build → render screenshot → build ulang → audit). Screenshot lama
  membuat angka audit menipu: halaman lulus, gambar tidak mencerminkan kode.
- **Urutan biaya:** audit murah dulu (juris5, audit_karya, simulate, firewall), audit mahal terakhir (audit.sh,
  check resmi) supaya tidak membakar waktu pada entri yang masih bercacat.
- **Rubrik vision bukan saksi untuk angka.** Model penglihatan bisa melaporkan jumlah/region/elemen yang tidak ada
  di berkas. Verifikasi dengan log generator + crop zoom (skill `visual-byte-craft` aturan 12); jangan pernah
  "memperbaiki" karya karena satu bacaan vision.

> Dipindah ke `references/mekanik-kirim-lima-hal-yang-menahan-entri-sebelu.md` — detail topik ini tidak lagi memakan konteks tiap muat.

