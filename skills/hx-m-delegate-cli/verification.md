# Verifikasi paritas

- Frontmatter: lolos `yaml_check` + `skill_lint` (0 masalah, 0 benturan).
- Uji tembak per sumber: **18/19 pemicu memilih skill hasil**, 0/3 prompt mirip salah pilih (ambang 16/19).
  Satu pemicu lepas: "pakai relay untuk eksekusi brief" → `agent-bridge-queue` (antrean, bukan relay CLI) — dicatat sebagai batas wajar.
- Token: sumber total 41.940 B → hasil SKILL.md 4.555 B + references 1.470 B = **12,8%** (target ≤55%).
- Parity: 18 baris di `parity.csv`, 0 baris tanpa tujuan; satu baris `DROPPED` beralasan (duplikat codex).
- Audit: tanpa secret, tanpa tool hantu (semua biner dicek `command -v` di prasyarat), versi/model dipatok di contoh.
- Riwayat kegagalan yang diperbaiki: (1) uji sebelum sumber diarsipkan → 5/15 karena router masih memilih skill lama;
  (2) `_archive` di dalam SKILLS_DIR tetap terindeks → dipindah ke `skills-arsip/`; (3) deskripsi terlalu sempit → diperlebar ke nama tool.
