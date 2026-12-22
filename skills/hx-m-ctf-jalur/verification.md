# Verifikasi paritas

- Hasil akhir: **35/41 pemicu memilih skill ini** (85,4%, ambang 80%) · 0/3 prompt mirip salah pilih.
- Riwayat: putaran 1 (prompt tanpa prefiks) 5/41 → putaran 2 (prefiks "CTF") 28/41 → deskripsi diperlebar ke nama kelompok 32/41 → ulang yang kosong/timeout 35/41.
- Enam yang tetap lepas dan alasannya (jujur): `k8s control plane` & `kernel container escape` → skill khusus (`cloud-k8s`, `docker-container-escape`) memang lebih spesifik; `runtime routing` → `ctf-sandbox`; `template render path` → `hx-poc-ssti-rce`; `request normalization smuggling` → `hx-poc-http-smuggling-node-cr`; `file parser chain` → masih terbaca `competition-file-parser-chain` (cache indeks belum segar walau foldernya sudah diarsipkan).
- Token: 134 KB body sumber → 68 KB references + 5,4 KB SKILL.md = **54,8%** (target ≤55%).
- Parity: 41 baris, 0 tanpa tujuan; 41 sumber diarsipkan (`manifest-ctf-20261219-232004.json`).
- Bentuk: bagian `When to use` + `Bukan untuk:` ada (aturan baru dipatuhi).
