---
name: crypto-airdrop-bot-architecture
description: "Arsitektur bot airdrop dan referral di VPS."
version: 1.2.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [crypto-airdrop, vps, pm2, systemd, telethon, architecture]
triggers: ["bangun bot airdrop di VPS", "pm2 ecosystem bot", "session telethon bentrok", "riset program rewards baru"]
dependencies: [pm2, node, python3, telethon]
metadata:
  hermes:
    category: crypto-airdrop
    requires_toolsets: [terminal, web]
    related_skills: [joincare-auto-referral-bot, belijual-panel, fomo-tracker, crypto-ops]
---

# Arsitektur bot airdrop & referral di VPS

## When to use

- Membangun, men-debug, atau merawat bot airdrop/referral di VPS (Ubuntu, PM2, systemd).
- Operator melempar URL registrasi/program poin dan minta "riset ini, kabarin ke gue".
- Bot berhenti setelah gateway restart, atau session Telegram bentrok (`database is locked`).
- Butuh memutuskan apakah sebuah program rewards layak diotomasi sebelum menulis kode.

Bukan untuk: bot trading (`futures-binance-okx`), bot klaim on-chain satu-chain tertentu (`joincare-auto-referral-bot`), atau riset kontrak (`onchain-security-toolkit`).

## Pipeline

```
URL program ──► viability gate ──► endpoint map ──► pilih bentuk (listener/loop)
                                                        │
   ┌────────────────────────────────────────────────────┴──────────────┐
   ▼                                                                   ▼
one-shot (autorestart:false)                              daemon (autorestart:true)
registrasi/setup                                          monitor + claimer (session terpisah)
   │                                                                   │
   └──────────────► pm2 ecosystem.config.js ◄──────────────────────────┘
                            │
                    pm2 save + pm2 startup (systemd)
                            │
                    log + stop-file + status panel
```

## Langkah kerja

1. **Viability gate dulu** (bagian di bawah) - verdict go/no-go sebelum satu baris bot.
2. Petakan endpoint program: grep bundle JS untuk reward/point/epoch, probe GET publik tanpa auth.
3. Tentukan bentuk: one-shot (registrasi) vs daemon (monitor/claimer). Interval dari cooldown terpendek di tabel task, bukan angka bulat.
4. Pisahkan proses & session per akun/aksi (lihat Session isolation).
5. Daftarkan di satu `ecosystem.config.js`, lalu `pm2 save` dan `pm2 startup` (systemd).
6. Uji restart: `pm2 restart <name>` + cek log; matikan lewat stop-file, bukan `kill -9` asal.
7. Laporkan verdict/status ke operator; jangan menjanjikan reward.

## Core architecture principles

### 1. PM2 ecosystem + systemd persistence
- Semua bot dalam satu `ecosystem.config.js` di `/root/ecosystem.config.js`.
- PM2 sebagai service systemd (`pm2-root.service`) - selamat dari restart gateway.
- `pm2 startup` mencetak perintah `sudo env PATH=... pm2 startup systemd -u <user> --hp <home>`; salin jalankan, lalu `pm2 save` (docs PM2 startup: `/root/.pm2/dump.pm2`).
- Daemon mode (loop `setInterval` internal) > one-shot + wrapper restart.
- `pm2 save` setelah tiap perubahan config.

### 2. Process types

| Type | `autorestart` | Use Case |
|---|---|---|
| Daemon | `true` | Continuous loops (monitor/claimer) |
| One-shot | `false` | Registration, setup scripts |

### 3. Session isolation (critical)
Jangan berbagi file session Telegram antar proses.
- Tiap proses PM2 = file `.session` sendiri.
- Contoh: `yessah_session.session` (monitor) + `yessah_claim_session.session` (claimer).
- `sqlite3.OperationalError: database is locked` = konflik session.

### 4. Telegram userbot patterns (Telethon)
- API modern: `@client.on(events.NewMessage(chats=chat_id))` - bukan `client.dispatcher.build_handler` yang usang (docs Telethon 1.45: event builder `EventBuilder(chats=..., func=...)`).
- Login sekali - file session bertahan - tanpa OTP saat restart.
- Target notifikasi = user ID sendiri (deteksi via `me.id` setelah login).

### 5. OTP/SMS: provider bisa mati tanpa pemberitahuan
- SMS-Activate tutup akhir Desember 2025; kode yang memanggil `handler_api.php`-nya gagal (kadang senyap).
  Provider pengganti yang masih memakai protokol sama (`getNumber`/`getStatus`/`setStatus`) ada, tetapi
  ID negara, kode `setStatus`, dan jendela batal **tidak universal** - lihat `joincare-auto-referral-bot`.
- Karena itu: bungkus provider OTP di satu adapter (`otp/adapter.js`) dengan health-check `getBalance`;
  jangan sebar URL provider di banyak berkas.

## Rewards-program viability gate (jalankan SEBELUM membangun)

Saat operator melempar URL airdrop/poin baru, deliverable PERTAMA adalah verdict go/no-go, bukan bot:

1. **Apakah program rewards benar-benar diimplementasikan?** Grep bundle JS untuk endpoint reward/point/epoch + route app. String hero "Liquidity Rewards" tanpa route `/rewards` dan tanpa endpoint = janji marketing, **skip**. (Contoh: Trade.Fast / canton.exchange.)
2. **Probe endpoint publik sebelum mengasumsikan butuh akun** - `/airdrop/tasks` dan `/airdrop/leaderboard` sering 200 tanpa auth dan memberi seluruh ekonomi (task key, poin, interval) + bukti partisipasi. (Sweep Finance: 31 task, 31.685 peserta, `chat_message` 20 poin/0,5 jam.)
3. **Klasifikasi bentuk sinyal**: kode lengkap dalam pesan = tukar listener; teka-teki fill-in-the-blank (`SELAY-____-7B9F` + petunjuk) = butuh solving + endpoint submit tak dikenal - katakan terus terang.
4. **Cek apakah farming multi-wallet masih dibayar.** Riset empiris (Hop Protocol, LayerZero; arXiv 2503.14316,
   ICBC 2025) menemukan pola sybil yang lazim dan memperkirakan profit hunter; reaksi organizer adalah
   deteksi berbasis clustering (sumber dana sama, pola waktu, funding graph) plus/atau sybil bounty.
   Implikasi praktis: klaster wallet yang didanai dari satu sumber dan daftar di jam yang sama adalah pola
   pertama yang tersaring - verdict harus menyebut risiko ini, bukan hanya "poin per jam".

Metode lengkap + matriks verdict: `arsip-recon/rewards-program-viability-recon.md`.

**Contoh lapangan - Lattice (app.lattice.cash, Canton, Agu 2026):** auth passkey WebAuthn saja, gate invite-code, poin live tapi `/rewards/tasks` "coming soon", faucet mati di mainnet (`faucetsEnabled:false`), SvelteKit (peta route->node di entry_app.js, prefiks API `Bo=`). Verdict 3 blocker: `arsip-recon/lattice-cash-canton-wallet-recon.md`.

**Poin dari game in-app:** hanya botable kalau CLIENT yang memiliki progres.
- **Siapa pemilik progres?** Server simulasikan dunia -> harus benar-benar main. Client melaporkan event (`pipe`) -> bot headless bisa mengirim event yang sama.
- **Ada envelope krypto?** `emit("start") -> secure_key` + per-event `{iv, data, tag}` = AES-GCM dengan counter; bisa direproduksi di Node (`crypto.createCipheriv('aes-256-gcm', key, iv)`).
Pace mengikuti konstanta fisika game (ada di chunk halaman), bukan interval datar. Contoh: `arsip-recon/sweep-finance-points-and-socketio-game.md`.

## Debugging checklist (recon dulu)

1. Muat semua skill (bundled + custom) dari `~/.hermes/skills/`.
2. Baca Memory + User Profile - infra: VPS NAT, PM2 systemd, Lubu.biz NAT panel.
3. `pm2 list`, `pm2 logs <name> --lines 30`.
4. `ss -tlnp | grep -E '300[1-9]|310[0-9]'` - cocokkan port internal dengan panel NAT.
5. `database is locked` -> pisahkan file session.
6. Telethon: `events.NewMessage`, bukan `dispatcher.build_handler`.
7. Interpreter: `/usr/bin/python3.10` (bukan `python3` milik Hermes venv) bila bot lama memakai itu.

## Contoh

```js
// ecosystem.config.js
module.exports = { apps: [
  { name: "airdrop-monitor", script: "monitor.py", interpreter: "/usr/bin/python3.10",
    autorestart: true, max_restarts: 20, env: { SESSION: "monitor.session" } },
  { name: "airdrop-claim", script: "claim.py", interpreter: "/usr/bin/python3.10",
    autorestart: true, max_restarts: 20, env: { SESSION: "claim.session" } },
  { name: "airdrop-register", script: "register.py", autorestart: false, env: { SESSION: "reg.session" } },
]};
```

```bash
pm2 start ecosystem.config.js && pm2 save
pm2 startup            # salin perintah sudo yang dicetak, lalu jalankan
pm2 logs airdrop-claim --lines 40
```

## Edge case

- Dua bot memakai session sama -> `database is locked`; jangan retry ketat, pisahkan file.
- `pm2 save` lupa setelah tambah app -> app hilang setelah reboot walau `pm2 list` benar.
- One-shot dengan `autorestart:true` -> loop registrasi berulang, akun kena limit.
- Endpoint publik 200 saat probe tetapi butuh token saat submit -> verifikasi jalur tulis sebelum janji bot jalan.
- Program mengubah cooldown task -> interval lama jadi terlalu cepat (rate limit) atau lambat (poin kecil).
- Bot dihentikan `kill` polos -> file session bisa korup; kurangi dengan stop-file/graceful shutdown.
- Provider OTP tutup -> `getBalance` mengembalikan HTML/`BAD_KEY`; health-check ini harus memblokir registrasi sebelum membakar waktu.

## Guardrail

- Satu akun per identitas yang diizinkan ToS; jangan membuat akun massal atau memalsukan KYC.
- Hormati rate limit endpoint; backoff saat 429; jangan bypass captcha dengan jasa ilegal.
- Jangan mengklaim program "pasti membayar"; verdict harus menyebut blocker.
- Kredensial/session tidak di repo; file session mode 0600.

## Kriteria selesai

- Verdict go/no-go ditulis dengan bukti endpoint (status + isi), bukan opini.
- Bot terdaftar di PM2, `pm2 save` dijalankan, restart diuji, log menunjukkan loop hidup.
- Session tiap proses terpisah; tidak ada error `database is locked` setelah 2 siklus.
- Stop-file/graceful shutdown terbukti (proses berhenti tanpa membakar akun).

## Verifikasi

- `pm2 jlist | jq '.[] | select(.name|test("airdrop")) | {name:.name,status:.pm2_env.status}'` -> semua `online`.
- Setelah `pm2 restart <name>`, log 20 baris terakhir harus memuat siklus baru, bukan error berulang.
- Dua kali siklus monitor+claimer: `grep -c "database is locked"` harus 0.
- Verdict gate harus menyebut minimal satu bukti negatif/positif berupa status HTTP + potongan respons.

## Referensi

- `references/detail-references.md` - detail tambahan.
- `arsip-recon/rewards-program-viability-recon.md` - metode viability gate.
- `joincare-auto-referral-bot` - contoh bot referral satu chain.

## Sumber diperiksa

- `https://arxiv.org/abs/2503.14316` - "Toward Resilient Airdrop Mechanisms" (ICBC 2025): pola sybil Hop/LayerZero, estimasi profit hunter, model game-theory deteksi (dibuka 2026-12-21).
- `https://dev.to/johnyjohn/sms-activate-is-gone-moving-your-handlerapi-code-to-another-provider-without-silent-bugs-6bh` - SMS-Activate tutup akhir Des 2025, perbedaan protokol handler_api (dibuka 2026-12-21).
- `https://airdropfarming.org/blog/reading-a-sybil-report-a-project-publishes` - cara proyek menerbitkan laporan sybil (hasil pencarian 2026-12-21; tidak dibuka).
