## FASE 1 — Discovery

Dua mode, pilih sesuai perintah operator:

**Mode A — dari program bounty (default).** Tarik daftar aset in-scope dari program (HackenProof/HackerOne/Intigriti/Bugcrowd/email VDP), lalu jadikan itu kandidat. Urutkan pakai Fase 3.

**Mode B — aset milik sendiri.** Domain/panel milik operator (mis. panel ISP, aplikasi internal) — gate otomatis lulus karena milik sendiri; tetap pertahankan pembatas laju.

**Seleksi "vibe coded" sebagai SINYAL TRIAGE (bukan alat mencari mangsa).** Dalam scope yang sudah berizin, tandai aset yang kemungkinan dibangun cepat dengan generator AI — itu yang paling sering tanpa RLS/rate-limit/validasi:

- URL pola `random-name.vercel.app` / `*.netlify.app` / `*.replit.app`
- Stack: React/Next + Vite + Tailwind + Supabase/Firebase
- README/komentar menyebut Lovable, Bolt.new, v0.dev, Cursor, Replit
- Komponen generik, komentar campur bahasa, error mentah dari framework
- Supabase URL + anon key tampil di bundel klien
- Auth hanya di sisi klien, tanpa RBAC, tanpa rate limit

Query bank (dipakai untuk memfilter HASIL SCOPE, bukan untuk mencari korban baru):
```
"made with Lovable" site:vercel.app
"built with Bolt" ("vercel.app" OR "netlify.app")
"Created with Replit" "web application"
"v0.dev" site:vercel.app
site:github.com "vibe coding" "deployed"
```
Hasil query yang tidak ada di scope program = **hanya catatan**, tidak diuji.

