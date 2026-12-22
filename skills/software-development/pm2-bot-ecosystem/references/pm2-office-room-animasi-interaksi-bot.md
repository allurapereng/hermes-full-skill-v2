## PM2 Office Room — Animasi & Interaksi Bot

Untuk panduan lengkap setup, troubleshooting, dan arsitektur PM2 Office Room (Next.js + PixiJS 8):
→ `references/pm2-office-room.md`

### Tahap 2 — Sistem Animasi
5 state animasi di AgentSprite.tsx: `idle`, `working`, `bored`, `sleeping`, `error`.
- Server-side idle tracking via `idleSince` timestamp
- `working` = CPU > 5%: pulse scale + ⚡ icon
- `sleeping` = idle > 5 menit: kapsul horizontal abu-abu + 💤 floating
- `bored` = idle > 1 menit: bob goyang (Math.sin)
- `error` = badan merah #dc2626 + outline tebal

### Tahap 3 — Posisi Tetap & Interaksi
- **Fixed DESK_MAP**: 10 bot nama → desk number 1-10, posisi grid 4 kolom
- **Interaksi tetangga**: 5 pasang ngobrol random tiap 20 detik + 40% chance boss praise
- **Arrival animation**: 25 detik pertama di elevator (640,80) → state `arriving` → XState machine handle jalan ke meja

Detail implementasi ada di `references/pm2-office-room.md`.

> Dipindah ke `references/job-periodik-online-bukan-bukti-kerja.md` — detail topik ini tidak lagi memakan konteks tiap muat.

