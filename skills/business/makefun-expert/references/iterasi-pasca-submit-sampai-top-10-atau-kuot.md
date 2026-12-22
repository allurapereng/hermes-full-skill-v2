## Iterasi pasca-submit (sampai top-10 atau kuota habis)

Alat: `iterasi.py` (PM2 `iterasi`, 45 menit) — diagnosa → **satu** parameter → gate → check → submit ulang.
- `--diagnosa <slug>`: posisi kita, skor/bytes vs top-5, selisih skor ke #1.
- `--jalankan <slug> [--kering]`: eksekusi satu perubahan (kecilkan band gambar 8%) + rebuild + audit + check + submit.
- Aturan: rank ≤10 → **tahan** (jangan sentuh yang sudah aman); byte sudah ≤ #1 tetapi skor kurang → **tahan**,
  karena itu urusan isi/model, bukan parameter mekanis; `check_fail>0` → perbaiki gate, jangan kirim.
- Quota: **5 per bounty per UTC day, 10 total per bounty** (bukan per akun). Pesan `today's entries are spent`
  hanya berlaku untuk bounty itu — bounty lain tetap bisa dikirim di hari yang sama, jadi jangan menyimpulkan
  "kuota akun habis" dari satu penolakan. `ITERASI-STOP` mematikan loop.
- Pelajaran lapangan ditulis ke `ILMU-LAPANGAN.jsonl` + `/hermes-lab/05_daily_loop/lapangan-<tanggal>.md`.

> Dipindah ke `references/menyelamatkan-entri-yang-ditolak-gate-rescue.md` — detail topik ini tidak lagi memakan konteks tiap muat.

