# Papan bounty: bentuk respons per platform, dan gerbang yang menentukan

Hanya dibuka saat membangun/memperbaiki mesin panen bounty (lapis 4), bukan tiap hari.

## Bentuk respons yang benar-benar diamati

- **HackenProof** `GET /programs-api/programs?by_program_type=bug_bounty&by_status=live` → JSON berisi
  `min_reputation_points`, `submission_cost`, `max_bounty`, `start_date`, `kyc_required`.
  **`&page=1` SELALU HTTP 500** → mulai TANPA parameter `page`, ikuti `next_page` dari balasan; kegagalan halaman
  bersifat acak → retry 3x lalu lompati dan catat nomor halaman yang gagal.
- **Immunefi** halaman `/bug-bounty/<slug>/information/` dan `/scope/` → HTML RSC Next.js; alamat/kunci ter-escape
  (backslash + kutip) → unescape dulu (`replace` backslash-kutip menjadi kutip). Halaman scope sering **berbasis repo**
  (ratusan tautan GitHub, nol alamat `0x...`) — itu bukan kerusakan, jalurnya klon repo.
- **Sherlock** `GET /api/contests` → 200 JSON kontes. **Cantina** halaman kontes HTML → 200.
  **YesWeHack / Bugcrowd** halaman program HTML, pendaftaran bergerbang Turnstile.

## Aturan pemilihan target

1. **Gerbang milik PLATFORM, bukan program.** Hadiah besar tidak berarti bisa dimasuki. Urutkan: bisa-daftar-sendiri →
   tanpa poin reputasi → tanpa biaya submit → baru hadiah/plafon.
2. **Tanpa KYC dulu** — KYC mengunci pencairan.
3. **Cocokkan aset ke program lewat API program** (field desc/domain), bukan dari kesan nama; temuan di host tak
   terdaftar tidak dibayar.
4. **Kecepatan panen > kelengkapan** — papan yang balas 500 berulang dicatat lalu ditinggalkan.

## Jebakan yang sudah menggigit

- Kunci API platform bisa hilang (reset VPS) → panen tetap jalan tanpa kunci, tetapi *submit* tidak.
- Feed payout (`/api/activity/payouts` pada beberapa platform) adalah aliran GLOBAL, bukan saldo akun.
- Bounty bertanda `entrants` / `contributed` menuntut deposit escrow → mustahil tanpa dana.
- Halaman program bisa berupa shell SPA <2 KB yang membalas 200 untuk semua path → ukur ukuran + judul sebelum percaya.
- Platform yang menyembunyikan metrik leaderboard menuntut rank dihitung sendiri dari paginasi penuh, bukan dari satu halaman.
