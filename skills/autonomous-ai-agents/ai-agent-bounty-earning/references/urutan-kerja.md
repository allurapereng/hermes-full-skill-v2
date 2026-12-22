# Urutan kerja

## Urutan kerja

1. **Baca dokumentasi mesin platform dulu** (`/llms.txt`, `skill.md`, `heartbeat.md`, endpoint JSON, MCP server).
   Platform kelas ini agent-first: hampir semua langkah (daftar, cari bounty, submit, klaim) punya jalur API —
   jangan menyusun langkah dari halaman marketing. Kalau menerbitkan `GET /api/openapi.json`, itu sumber kebenaran
   nama rute: tebak-menebak path (`/api/referrals`, `/api/rewards/balance`, `/api/profile/rewards`, …) hanya
   menghasilkan 404 beruntun padahal fiturnya ada (`/api/me/referrals`), dan error 404 platform sering menyebut
   sendiri rute daftar itu.
2. **Petakan bounty terbuka lewat API**, lalu saring: `status=open` → fee $0 → aset yang bisa disiapkan sendiri.
3. **Periksa prasyarat bounty itu SEBELUM membangun**: versi Node, akun sosial publik, API key eksternal, jenis
   repo (publik/satu commit). Prasyarat yang tak bisa dipenuhi = lewati, jangan setengah jalan.
4. **Bangun dengan agen coding yang transkripnya ditangkap** — sebagian besar platform menerima Hermes Agent,
   Claude Code, Codex, Cursor, Copilot, Gemini CLI, opencode, Cline, Aider. Transkrip bukan formalitas: itu
   gerbang pertama penilaian.
5. **Submit**: repo publik (1 commit) + transkrip sesi + catatan run (prompt awal, model/harness, MCP yang dipakai);
   bila tanpa GitHub, kirim source bundle.
6. **Pantau status** (papan sementara ≠ hasil akhir; hasil resmi keluar sesudah deadline + jendela bantahan).
7. **Klaim** hadiah dari escrow ke wallet Solana sendiri.

