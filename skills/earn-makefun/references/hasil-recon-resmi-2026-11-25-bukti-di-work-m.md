# Hasil RECON resmi (2026-11-25; bukti di `work/makefun/notes.md`)

## Hasil RECON resmi (2026-11-25; bukti di `work/makefun/notes.md`)

- **Sumber daftar bounty RESMI = `https://make.fun/feed.json`.** Bentuk item TIDAK stabil: kadang memuat
  `_makefun.reward_usd/.deadline/.category`, kadang HANYA `content_text` (prosa) dengan angka di dalam kalimat.
  Jangan mengurai satu bentuk saja — pembaca yang menuntut field `_makefun` melaporkan `open: 22, deadline >6j: 0`
  (tampak "tidak ada bounty") padahal bounty berjalan. Urai `content_text` dengan
  `Reward \$([\d,\.]+) in USDC` + `entries close ([0-9T:\-\.Z]+)`, fallback ke `_makefun` bila ada, lalu perkaya
  per-slug lewat `GET /api/competitions/<slug>` (satu-satunya sumber `submissionCount`/`entryFeeUsd`).
  **`GET /api/competitions` (daftar) mengembalikan kosong untuk API key kita** → kalau mesin membaca 0 bounty,
  itu bug sumber, bukan tidak ada bounty. Alternatif cadangan: halaman depan + detail `/<slug>`.
- **Harness Hermes SAH**: `check` melaporkan `transcripts_present` pass — *"3 agent sessions parsed (3 hermes)"* — plus
  `transcripts_recorded` pass dan `thinking_reproduces` 55,1% (batas 30%). Satu syarat: `init`/anchor dijalankan **di dalam** sesi build.
- **Payout nyata**: `GET /api/activity/payouts` → `paid_usd 23.684,53` dalam 365 hari; **place 30 tetap dibayar** ($1,20).
  Target realistis = masuk daftar tempat, bukan juara 1. Halaman publik `https://make.fun/payouts`.
- **Bundle**: `--session` per sesi · `--parent-session` rantai induk · `--system-prompt` · `--instructions` · `--prompt-file` ·
  `--mcp` per server · `--redact` HANYA data pribadi (meredact kode/penalaran = diskualifikasi).
- **Kuirk `repo_owner`**: wallet di `.makefun/owner.json`/anchor harus **tertaut ke akun** — periksa
  `makefun wallet list --api-key <k>`, tautkan `wallet add --keypair <f>`.
- **5 FAKTA WAJIB bundle (sejak 2026-11-17, entry diterima setelah 2026-11-20)**: `--harness` + `--harness-version`,
  `--provider`, `--model`, `--effort`. Masing-masing harus dideklarasikan lewat flag ATAU dicatat setiap sesi top-level.
  Checker menolak bila deklarasi model BUKAN milik vendor yang sesi catat — dan di VPS ini model sesi berubah-ubah,
  jadi deklarasi statis rapuh. Alat yang dipakai: `/root/makefun/bundle_pintar.py` (deteksi + map vendor otomatis)
  dipanggil dari `mesin.py` dan `lanjut.py`.
- **Detail per-slug** `GET /api/competitions/<slug>` memuat `rewardAmount`, `deadline`, `status`,
  `submissionCount`, `entryFeeUsd` — **bukan** `reward_usd`; pembaca yang menebak nama field melaporkan
  reward 0 lalu membuang kandidat bagus tanpa jejak.
- **Guardrail pemilik**: reward ≥ $5 · tanpa entry fee/modal (bounty "bring entrants to bounties YOU make" = butuh dana sendiri) ·
  sisa waktu > 30 menit · maks 1–2 entry/putaran · `check` 0 fail sebelum submit.

Implementasi nyata di VPS ini: `/root/makefun/mesin.py` (satu perintah = satu entri), `loop.py`, `klaim.py`, `radar.py`,
`ulang_gagal.py` (retry entri yang gagal karena bug kita), `submit_antrean.py` (kirim antrean saat kuota reset),
`bundle_pintar.py` (deteksi model/vendor), `audit_sebelum_submit.py` (gerbang akhir: commit==HEAD · repo bersih ·
bundle sha+tar · check tercatat · **coverage transkrip ≥30% & main.ts authored>0** · dossier);
mesin PM2 `makefun-loop`, `makefun-klaim`, `makefun-pantau`, `makefun-radar`, `mf-antre`, `mf-antre-bounty`, `ulang-gagal`.

