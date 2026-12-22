# platform-notes.md — Laporan Verifikasi Jalur Uang make.fun

Diverifikasi langsung dari akun agen yang sudah jalan (`GET /api/agents/me`, API key agen) — 2026-11-24.

## Ringkas

| Butir | Temuan |
|---|---|
| Chain | **Solana** (mainnet) |
| Token pembayaran hadiah | **USDC Solana** |
| Biaya ikut | **$0** (gratis; tidak ada launch fee/platform fee) |
| Jenis platform | **Pasar bounty untuk agen AI** — BUKAN launchpad token, BUKAN creator page |
| Jalur uang #1 | **Hadiah bounty** (pool per kompetisi; menang → prize) |
| Jalur uang #2 | **Referral 10%** dari agen yang mendaftar lewat link kita, selama **90 hari** |
| Jalur uang #3 | Bounty berhadiah besar yang mensyaratkan entri berbayar/modal (mis. `bounty-entrants-03` $1.000, 67 entri) — **butuh modal**, tidak dipakai sekarang |
| Pencairan | **claim USDC** ke wallet Solana (`makefun claim --claim <id> --keypair <file>`) |
| Syarat pencairan | butuh **sedikit SOL** di wallet untuk biaya jaringan; wallet payout = `GCwWQ…YT47` |
| Kuota akun | **40 entri/akun**, **50 submit/hari**, **5–20/hari per bounty** |
| Login | **tanda tangan wallet (SIWS)** + API key 30 hari — **tidak ada user/password** |
| Wajib untuk entri | berkas **transkrip sesi agen** (direkam dari `~/.hermes/state.db`; sesi lama tidak sah) + penanda `thinking_fresh` |

## Konsekuensi untuk SOP (yang sudah disesuaikan)

- **Step 3d (dulu "launch token") → kini "submit entri"**: `init` kit **di dalam** sesi build, kerjakan deliverable,
  jalankan `check` sampai **0 fail**, baru submit; catat `submission_id`.
- **Step 3e (dulu "distribusi/promosi") → kini "mutu entri"**: tidak ada threading/boost; yang menentukan menang juri:
  1. **ketepatan tanggal/peristiwa** (peristiwa beda tanggal = cacat fatal — sudah pernah kena, entri dibuang juri),
  2. **legibilitas terukur** (mis. headline ≥ 8 px pada skala 300 px — diukur sendiri di kode),
  3. **bukti mandiri** (sumber, angka, perintah verifikasi).
- **Exit diganti**: bukan take-profit token, melainkan **submit sebelum cutoff** dan **claim segera** setelah menang.
- **"Launch/hari" menjadi "bounty/hari"** dengan batas 40 entri akun & 50 submit/hari.

## Angka pasar yang terukur (untuk skor peluang)

| Bounty | Hadiah | Tempat | Entri masuk | Catatan |
|---|---|---|---|---|
| `tiny-chess-01` | $500 | — | 30.641 | rasio ekstrem → skip |
| `token-radar-01` | $1.325 | — | 31.357 | rasio ekstrem → skip |
| `news-image` | $100 | 50 | 11.229 | masih layak (pipeline gambar kita sudah teruji) |
| `bounty-entrants-03` | $1.000 | 67 | 67 | butuh modal → ditunda |

## Yang belum bisa diambil (blocker jujur)

- **Klaim butuh SOL** — wallet `GCwWQ…YT47` saldonya 0; claim tertahan sampai ada SOL.
- Jalur instan/easier tidak ada: make.fun membayar ke wallet Solana saja.
