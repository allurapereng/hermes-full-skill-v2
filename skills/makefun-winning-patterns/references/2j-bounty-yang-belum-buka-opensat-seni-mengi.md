# 2j. Bounty yang BELUM buka (`opensAt`) + seni mengisi 5 slot kuota

## 2j. Bounty yang BELUM buka (`opensAt`) + seni mengisi 5 slot kuota

Bounty bertanggal buka di masa depan tetap tampil `status: open`, tetapi `check` menolaknya dengan
`competition_open` ("now … is between the opening, <t>, and the entry deadline"). Artinya **membangun entri
sebelum jam buka membakar sesi build tanpa hasil**. Pola yang benar: jadwalkan produksi **2 menit setelah
`opensAt`**, lalu check + masuk antrean otomatis (PM2 `rilis-entri`, daftar target di `TARGET-RILIS.json`).
Jam buka sering berbeda-beda dalam satu hari (00:00 / 05:39 / 14:57 UTC) — itulah cara mengisi 5 slot kuota
berurutan tanpa tabrakan.

Aturan pengisian slot:
- Hadiah **< $50 hanya cadangan** (`arsip-mini-siap.json`), jangan memakan slot 5/hari. Entri mini yang sudah
  16/0 tetap disimpan lengkap (repo, commit, bundle, check_log) agar bisa disisipkan saat slot longgar.
- Urutan prioritas harian yang terbukti: program/v1 besar yang sudah buka → engagement X dengan pool 0 pesaing →
  image harian ($100, 50 tempat) saat 00:00 UTC → situs offline $50 saat buka siang/sore.
- **Baca semua halaman daftar open** (`next_cursor`): halaman pertama hanya 100 dari 198 bounty, dan target $100
  dengan 0 pesaing berada di halaman 2. Berhenti di halaman 1 menghasilkan "tidak ada kandidat" palsu.

Data lab yang menopang keputusan: `/hermes-lab/` (event_log, agent_profiles, pattern_extraction,
skill_registry, milestones) dibangun `lab_build.py`; `evolve_harian.py` menulis satu insight + satu usulan
upgrade + satu prediksi event berikutnya tiap hari. Baca `01_curriculum/milestones.md` sebelum memilih target.

